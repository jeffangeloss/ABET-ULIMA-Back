"""GET /api/tablero?carrera=AMB, la ruta 28 del contrato (spec 011, US-187 a US-189, AD-240 y AD-247 a AD-251).

Las reglas de negocio (business rules, BR) BR-RESULTADOS-16 a BR-RESULTADOS-18 viven en
specs/features/resultados/resultados.spec.md, y la forma de la respuesta en la sección 17 de docs/03-api/contrato.md del
Front. La ruta da a la coordinación una fila por PI de cada carga PUBLICADA de su alcance, en todos sus periodos visibles,
para que P8, P9 y P10 filtren y sumen en el navegador. Reemplaza a las rutas 23 a 25, retiradas antes de publicarse.

1. Responde en el orden 401, 403 y 422. El router exige la sesión (BR-ACCESO-10) y app/permisos.puede_ver_tablero() deja pasar
   a una cuenta activa con rol PROFESOR o COORDINADOR (spec 026, AD-436). Una cuenta que no pasa recibe 403 con «Esta página es de
   la Coordinación.» también con una carrera mal formada, y las rutas 17, 19 a 22 y 29 siguen con puede_ver_avance(), en 403 para el
   profesor. Una carrera que no es un código de 2 a 10 letras mayúsculas responde 422 antes de leer el alcance, las secciones o
   las cifras.
2. El alcance sale de permisos.alcance_de(). Con alcance CARRERA, la ruta toma la carrera pedida si está en su alcance y, sin
   ella, la primera. Una carrera fuera del alcance responde 200 con carrera en null, secciones y filas vacías y carreras con
   las del alcance, lo mismo que una carrera que no existe, así que no revela si existe. Con alcance CURSO, o SECCIONES del
   PROFESOR, la ruta entrega las filas de las carreras de las cargas de sus cursos o de sus secciones, carrera vale null y el
   parámetro solo filtra la carrera de la carga.
3. Las secciones salen de permisos.secciones_visibles_en_periodos() sobre permisos.periodos_visibles(), sin condición de
   alcance propia (AD-250). Solo entran a la respuesta las secciones con al menos una fila, en orden de periodo, de código de
   asignatura y de número, y cada fila nombra la suya por su posición (AD-249).
4. Todo lo que da la respuesta se lee en una sola transacción READ ONLY con REPEATABLE READ, así que alcance, periodos, secciones,
   filas, profesores y carreras ven la misma instantánea, y la ruta no escribe nada. La comprobación de la cuenta y la de la carrera
   van antes, sin abrirla. Con un cuerpo serializado de más de TOPE_DE_BYTES responde 413, y las pruebas bajan ese tope (spec 026,
   AD-439). Como cada fila pesa más de 100 bytes, la consulta lee a lo más TOPE_DE_BYTES // 100 + 1 filas, y con más responde 413 sin
   armar el cuerpo.
5. La respuesta trae solo las claves de la lista cerrada de las secciones 17.2 y 17.5 del contrato, sin correos, códigos ni nombres de
   estudiantes, seccion_id, carga_id ni sha256. Los nombres de los profesores viajan solo en secciones[].profesores (AD-251), que
   va vacía para el PROFESOR y de la que ni se lee el nombre de nadie (AD-437). `indicadores` trae cada SO y cada PI una sola vez
   con su descripción, y cada fila lo nombra por su posición en `indicador` (AD-438). Lleva Cache-Control: no-store, y cada
   consulta que responde 200 deja una línea WARNING en abet.api con evento=consulta_tablero, el usuario_id, la carrera y el número
   de filas, sin nombres ni correos. Es WARNING porque el logger abet.api trae ese nivel
   efectivo y ningún manejador propio, como evento=descarga_r18 de la spec 016 (AD-179), y una línea INFO no se emitiría.
"""

from __future__ import annotations

import re
from typing import Any

import psycopg
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse

from abet_carga import resultados
from app import evolucion, permisos, sesion
from app.configuracion import REGISTRO, conexion, error

# BR-ACCESO-10. El router exige la sesión, así que ninguna ruta suya responde sin ella aunque la olvide.
router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

_SOLO_LECTURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
_CARRERA = re.compile(r"[A-Z]{2,10}")
_CARRERA_MAL_FORMADA = "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."
# Por debajo de los 4,5 MB del cuerpo de una respuesta de Vercel (spec 026, AD-439). Es el tamaño en bytes del cuerpo serializado y
# no un número de filas, porque con las descripciones reales 10 000 filas pesan unos 5,8 MB. Las pruebas lo bajan.
TOPE_DE_BYTES = 4_000_000
# Una fila serializada pesa más de 100 bytes, así que un cuerpo con más de TOPE_DE_BYTES // 100 filas pasa del tope sin armarlo.
_BYTES_MINIMOS_POR_FILA = 100
DEMASIADAS_FILAS = "El tablero supera el tamaño que el servidor puede entregar."
_SIN_CARRERA = {"codigo": None, "nombre": None}


@router.get("/tablero")
def leer(
    carrera: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_tablero(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if carrera is not None and not _CARRERA.fullmatch(carrera):
        return error(422, _CARRERA_MAL_FORMADA)
    with abierta.transaction():
        abierta.execute(_SOLO_LECTURA)
        alcance = permisos.alcance_de(abierta, usuario.usuario_id)
        carreras: list[dict[str, str]] = []
        elegida: dict[str, str | None] = _SIN_CARRERA
        filtro = carrera
        if alcance.tipo == "CARRERA":
            carreras = resultados.carreras_por_codigo(abierta, alcance.carreras)
            if carrera is None:
                filtro = alcance.carreras[0] if alcance.carreras else None
            elif carrera not in alcance.carreras:
                filtro = None
            if filtro is None:
                return _responder(usuario.usuario_id, carreras, elegida, [], [], [], None)
            elegida = next(c for c in carreras if c["codigo"] == filtro)
        visibles = permisos.secciones_visibles_en_periodos(
            abierta, usuario.usuario_id, permisos.periodos_visibles(abierta, usuario.usuario_id))
        ids = [v.seccion_id for v in visibles]
        if alcance.tipo != "CARRERA":
            carreras = resultados.carreras_de_las_cargas(abierta, ids)
            if filtro is not None and filtro not in {c["codigo"] for c in carreras}:
                return _responder(usuario.usuario_id, carreras, elegida, [], [], [], None)
        limite = TOPE_DE_BYTES // _BYTES_MINIMOS_POR_FILA
        filas = resultados.filas_del_tablero(abierta, ids, filtro, limite + 1)
        if len(filas) > limite:
            return error(413, DEMASIADAS_FILAS)
        con_filas = {f["seccion_id"] for f in filas}
        # AD-437. Al PROFESOR no se le leen ni se le vacían los nombres: no se piden, así que no pueden viajar.
        nombres = {} if alcance.tipo == "SECCIONES" else evolucion.profesores_por_seccion(abierta, con_filas)
    secciones = [v for v in visibles if v.seccion_id in con_filas]
    posicion = {v.seccion_id: i for i, v in enumerate(secciones)}
    filas.sort(key=lambda f: (posicion[f["seccion_id"]], resultados.orden_de_pi(f["pi"])))
    indicadores = resultados.armar_indicadores(filas)
    return _responder(
        usuario.usuario_id, carreras, elegida,
        [{"periodo": v.periodo, "asignatura": v.asignatura, "asignatura_nombre": v.asignatura_nombre,
          "numero": v.numero, "profesores": nombres.get(v.seccion_id, [])} for v in secciones],
        indicadores, [{"seccion": posicion[f.pop("seccion_id")], **f} for f in filas], filtro)


def _responder(usuario_id: int, carreras: list[dict[str, str]], carrera: dict[str, str | None],
               secciones: list[dict[str, Any]], indicadores: list[dict[str, Any]], filas: list[dict[str, Any]],
               filtro: str | None) -> JSONResponse:
    """Respuesta 200, o 413 si el cuerpo serializado pasa de TOPE_DE_BYTES, con la línea del registro solo en el 200.

    La línea lleva solo el identificador de la cuenta, la carrera y las filas. El 413 no deja línea de consulta.
    """
    respuesta = JSONResponse({"carrera": carrera, "carreras": carreras, "secciones": secciones, "indicadores": indicadores,
                              "filas": filas}, headers={"Cache-Control": "no-store"})
    if len(respuesta.body) > TOPE_DE_BYTES:
        return error(413, DEMASIADAS_FILAS)
    REGISTRO.warning(f"evento=consulta_tablero usuario_id={usuario_id} carrera={filtro or '-'} filas={len(filas)}")
    return respuesta
