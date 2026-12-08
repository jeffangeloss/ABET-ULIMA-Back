"""GET /api/resumen-curso?periodo=2026-1&asignatura=5643, la ruta 20, GET /api/resumen-curso/cursos, la ruta 21 del contrato
(spec 009, US-91 y US-93, T021 y T022), y GET /api/resumen-curso/r17.zip?periodo=2026-1&asignatura=5643, la ruta 19 (spec 012,
US-109, T023). La ruta 23 devuelve la evolución del curso con filtro de profesor (spec 011, US-100, T030).

Las reglas de negocio (business rules, BR) BR-RESULTADOS-12 a BR-RESULTADOS-14 viven en
specs/features/resultados/resultados.spec.md, las de la ruta 19 (BR-R17-15 y BR-R17-16) en specs/features/r17/r17.spec.md, y
la forma de las respuestas en las secciones 16 y 18 de docs/03-api/contrato.md del Front.

1. Responde en el orden 401, 403 y 422, como la ruta 17. El router exige la sesión (BR-ACCESO-10),
   app/permisos.puede_ver_avance() deja pasar solo a una cuenta activa con rol COORDINADOR, y el profesor recibe 403 con
   «Esta página es de la Coordinación.» también con un periodo o una asignatura mal formados (BR-ACCESO-12). Después, un
   periodo con otra forma que AAAA-C responde 422, y sin periodo la ruta usa PERIODO_VIGENTE. Una asignatura que no es un
   código de 4 o 6 cifras, o que falta, responde 422 con su propio mensaje (propuesta). Ningún 422 lee secciones ni cifras.
2. Las secciones salen solo de app/permisos.secciones_visibles(), filtradas por la asignatura pedida, sin una rama por
   rol ni una condición de alcance propia (BR-RESULTADOS-12). Una asignatura sin secciones al alcance, exista o no, responde
   200 con indicadores vacío y el nombre en null, así que la respuesta no revela si el curso existe.
3. Las cifras las arma abet_carga.resultados.resumen_del_curso() desde abet.v_r17_por_pi (BR-RESULTADOS-13 y
   BR-RESULTADOS-14). Las secciones, el plan y las cifras se leen en una sola transacción READ ONLY con REPEATABLE READ, así
   que salen de la misma instantánea, y la ruta no escribe nada.
4. La respuesta trae solo las claves de la lista cerrada de la sección 16.2 del contrato, sin correos, nombres, códigos de
   estudiantes, subida_por, nombre_archivo ni sha256.
5. La ruta 21 (propuesta, sección 16.3) da a la coordinación los cursos con plan de medición en el periodo dentro de su
   alcance, con su código y su nombre y en orden de código, para el selector de curso de P8. Usa el mismo guardián, el
   mismo orden 401, 403 y 422, el mismo periodo vigente por omisión y la misma transacción de solo lectura, y sale de
   app/permisos.secciones_visibles(), así que la coordinación del curso recibe solo su curso y una coordinación sin alcance, la
   lista vacía.
6. La ruta 19 (propuesta, sección 18.2, BR-R17-15) entrega en un solo .zip el R-17 de cada sección de la asignatura con su
   R-17 listo. Usa el mismo guardián y el mismo orden 401, 403 y 422 que la ruta 20, con los mismos dos mensajes de 422 y el
   mismo periodo vigente por omisión, y ningún 422 lee secciones ni cargas. Las secciones salen de
   app/permisos.secciones_visibles() filtradas por la asignatura, el carga_id PUBLICADO de cada una sale de
   abet_carga.avance.etapas(), y cada R-17 lo genera abet_carga.r17.generar(), la misma función de la ruta 7, en una sola
   transacción READ ONLY con REPEATABLE READ. Una sección sin carga PUBLICADA o cuya generación lanza R17NoDisponible, que
   es la misma razón de r17.disponibilidad(), queda fuera sin fallar el .zip, y cualquier otro error, como una falla de la
   base, responde el 500 de siempre sin un .zip parcial. Sin ninguna sección en el .zip la respuesta es un 409 con un solo
   mensaje, también para un curso fuera del alcance o sin secciones, y nunca un .zip vacío. Las entradas las nombra y arma
   abet_carga/r17_zip.py en memoria. Un .zip de más de TOPE_DEL_ZIP bytes responde 413, por debajo del tope del cuerpo de
   una respuesta de Vercel. Cada descarga entregada deja una línea en el registro abet.api con evento=descarga_r17, el
   usuario_id, el periodo, la asignatura y los números de las secciones incluidas y omitidas, sin correos, nombres ni
   códigos de estudiantes (FR-007). La ruta no escribe nada en la base.
7. La ruta 22 (propuesta, spec 016, BR-R18-01 a BR-R18-07) entrega en un libro de Excel el R-18 propuesto del curso, con el mismo
   guardián y el mismo orden 401, 403 y 422 que la ruta 20, y después los 409 CURSO_DE_VARIAS_CARRERAS y SIN_R18_LISTO. Las
   secciones salen solo de app/permisos.secciones_visibles() filtradas por la asignatura, y abet_carga.r18.armar() arma el
   libro en una sola transacción READ ONLY con REPEATABLE READ, sin escribir. Cada descarga entregada deja una línea WARNING con
   evento=descarga_r18, el usuario_id, el periodo, la asignatura y las secciones incluidas y omitidas, sin correos ni nombres.
"""

from __future__ import annotations

import tempfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse

from abet_carga import avance, r17, r17_zip, r18, resultados
from abet_carga.constancia import HORA_DE_LIMA
from app import evolucion, permisos, sesion
from app.configuracion import (
    ASIGNATURA,
    ASIGNATURA_MAL_FORMADA,
    PERIODO,
    PERIODO_MAL_FORMADO,
    REGISTRO,
    ajustes_de,
    conexion,
    error,
)

# BR-ACCESO-10. El router exige la sesión, así que ninguna ruta suya responde sin ella aunque la olvide.
router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

_SOLO_LECTURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
# Ruta 19 (spec 012). El tope de FR-006 va por debajo de los 4,5 MB que Vercel admite como cuerpo de una respuesta, y las
# pruebas lo bajan para no armar 130 secciones. Los dos mensajes son propuestas de la sección 18.2 del contrato.
ZIP = "application/zip"
TOPE_DEL_ZIP = 4_000_000
SIN_R17_LISTO = "Ninguna sección del curso tiene R-17 listo en el periodo."
# Ruta 22 (spec 016). Los dos 409 son propuestas de la sección 19 del contrato, con el mismo detail para un curso fuera del
# alcance y para uno sin cargas publicadas.
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
SIN_R18_LISTO = "Ninguna sección del curso tiene una carga publicada para el R-18."
CURSO_DE_VARIAS_CARRERAS = "El curso tiene cargas de más de una carrera en el periodo, y el R-18 propuesto no las mezcla."
ZIP_DEMASIADO_GRANDE = ("El .zip del curso supera el tamaño que el servidor puede entregar. "
                        "Descargue los R-17 de cada sección en Cargas.")


@router.get("/resumen-curso")
def leer(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    periodo = ajustes_de(request).periodo_vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if asignatura is None or not ASIGNATURA.fullmatch(asignatura):
        return error(422, ASIGNATURA_MAL_FORMADA)
    with abierta.transaction():
        abierta.execute(_SOLO_LECTURA)
        visibles = [v for v in permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
                    if v.asignatura == asignatura]
        indicadores = resultados.resumen_del_curso(abierta, [(v.seccion_id, v.numero) for v in visibles])
    nombre = visibles[0].asignatura_nombre if visibles else None
    return JSONResponse({"periodo": periodo, "asignatura": {"codigo": asignatura, "nombre": nombre},
                         "indicadores": indicadores})


@router.get("/resumen-curso/evolucion")
def evolucion_del_curso(
    asignatura: str | None = None,
    profesor: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if asignatura is None or not ASIGNATURA.fullmatch(asignatura):
        return error(422, ASIGNATURA_MAL_FORMADA)
    if not evolucion.profesor_valido(profesor):
        return error(422, evolucion.PROFESOR_MAL_FORMADO)

    nombre = None
    opciones: set[str] = set()
    por_indicador: dict[tuple[int, str], list[dict[str, Any]]] = defaultdict(list)
    with abierta.transaction():
        abierta.execute(evolucion.SOLO_LECTURA)
        for periodo in permisos.periodos_visibles(abierta, usuario.usuario_id):
            visibles = [v for v in permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
                        if v.asignatura == asignatura]
            if not visibles:
                continue
            if nombre is None:
                nombre = visibles[0].asignatura_nombre
            nombres = evolucion.profesores_por_seccion(abierta, (v.seccion_id for v in visibles))
            opciones.update(evolucion.opciones_de_profesor(nombres))
            secciones = [(v.seccion_id, v.numero) for v in visibles
                         if profesor is None or profesor in nombres.get(v.seccion_id, ())]
            if not secciones:
                continue
            for indicador in resultados.resumen_del_curso(abierta, secciones):
                so, pi = indicador.pop("so"), indicador.pop("pi")
                curso = indicador["curso"]
                curso["desaprobados"] = resultados.desaprobados(curso["calificados"], curso["logrados"])
                for seccion in indicador["secciones"]:
                    seccion["profesores"] = nombres.get(seccion["seccion_id"], [])
                indicador["secciones"].sort(
                    key=lambda s: (resultados.por_porcentaje(s["pct_sobre_calificados"]), int(s["numero"])))
                por_indicador[so, pi].append({"periodo": periodo, **indicador})

    indicadores = [
        {"so": so, "pi": pi, "periodos": sorted(periodos, key=lambda p: (
            resultados.por_porcentaje(p["curso"]["pct_sobre_calificados"]), p["periodo"]))}
        for (so, pi), periodos in sorted(por_indicador.items(), key=lambda item: resultados.orden_de_pi(item[0][1]))
    ]
    return JSONResponse({"asignatura": {"codigo": asignatura, "nombre": nombre},
                         "profesores": sorted(opciones), "indicadores": indicadores})


@router.get("/resumen-curso/cursos")
def cursos(
    request: Request,
    periodo: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    periodo = ajustes_de(request).periodo_vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    with abierta.transaction():
        abierta.execute(_SOLO_LECTURA)
        visibles = permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
        lista = resultados.cursos_con_plan(abierta, [v.seccion_id for v in visibles])
    return JSONResponse({"periodo": periodo, "cursos": lista})


@router.get("/resumen-curso/r17.zip", response_class=Response, responses={200: {"content": {ZIP: {}}}})
def r17_del_curso(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    periodo = ajustes_de(request).periodo_vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if asignatura is None or not ASIGNATURA.fullmatch(asignatura):
        return error(422, ASIGNATURA_MAL_FORMADA)
    incluidas: list[r17_zip.R17DeSeccion] = []
    omitidas: list[str] = []
    with tempfile.TemporaryDirectory(prefix="abet_r17_zip_") as carpeta, abierta.transaction():
        abierta.execute(_SOLO_LECTURA)
        visibles = [v for v in permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
                    if v.asignatura == asignatura]
        etapas = avance.etapas(abierta, [v.seccion_id for v in visibles])
        for visible in visibles:
            carga_id = etapas[visible.seccion_id].carga_id
            if carga_id is None:
                omitidas.append(visible.numero)
                continue
            try:
                ruta = r17.generar(abierta, carga_id, Path(carpeta))
            except r17.R17NoDisponible:
                # Las razones de disponibilidad() (BR-R17-16), que FR-002 nombra como DeclaracionPendiente y
                # SeccionSuperaPlantilla. Una carga PUBLICADA sin PI da CargaNoPublicada, y la ruta 17 la llama
                # SIN_CARGA_PUBLICADA y no la lista como R-17 listo, así que el .zip tampoco la trae.
                omitidas.append(visible.numero)
                continue
            incluidas.append(r17_zip.R17DeSeccion(visible.periodo, visible.asignatura, visible.asignatura_nombre,
                                                  visible.numero, ruta.name, ruta.read_bytes()))
    # El mismo mensaje para un curso fuera del alcance, sin secciones o sin ningún R-17 listo (FR-003).
    if not incluidas:
        return error(409, SIN_R17_LISTO)
    contenido = r17_zip.armar_zip(incluidas)
    if len(contenido) > TOPE_DEL_ZIP:
        return error(413, ZIP_DEMASIADO_GRANDE)
    _registrar(usuario.usuario_id, periodo, asignatura, [r.seccion for r in incluidas], omitidas)
    cabeceras = {
        "Content-Disposition": f'attachment; filename="R017_{asignatura}_{periodo}.zip"',
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(contenido, media_type=ZIP, headers=cabeceras)


@router.get("/resumen-curso/r18.xlsx", response_class=Response, responses={200: {"content": {XLSX: {}}}})
def r18_del_curso(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    periodo = ajustes_de(request).periodo_vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if asignatura is None or not ASIGNATURA.fullmatch(asignatura):
        return error(422, ASIGNATURA_MAL_FORMADA)
    try:
        with abierta.transaction():
            abierta.execute(_SOLO_LECTURA)
            visibles = [v for v in permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
                        if v.asignatura == asignatura]
            nombre = visibles[0].asignatura_nombre if visibles else ""
            libro = r18.armar(abierta, periodo, asignatura, nombre, [(v.seccion_id, v.numero) for v in visibles])
    except r18.CursoDeVariasCarreras:
        return error(409, CURSO_DE_VARIAS_CARRERAS)
    except r18.SinR18Listo:
        # El mismo mensaje para un curso fuera del alcance, sin secciones o sin ninguna carga publicada (J-106).
        return error(409, SIN_R18_LISTO)
    _registrar_r18(usuario.usuario_id, periodo, asignatura, libro.incluidas, libro.omitidas)
    cabeceras = {
        "Content-Disposition": f'attachment; filename="R018_{asignatura}_{periodo}_PROPUESTA.xlsx"',
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(libro.contenido, media_type=XLSX, headers=cabeceras)


def _registrar_r18(usuario_id: int, periodo: str, asignatura: str, incluidas: list[str], omitidas: list[str]) -> None:
    """Línea de la descarga del R-18, con solo el identificador de la cuenta y los números de sección, como descarga_r17."""
    REGISTRO.warning(f"evento=descarga_r18 hora={datetime.now(HORA_DE_LIMA).isoformat()} usuario_id={usuario_id}"
                     f" periodo={periodo} asignatura={asignatura} incluidas={','.join(incluidas) or '-'}"
                     f" omitidas={','.join(omitidas) or '-'}")


def _registrar(usuario_id: int, periodo: str, asignatura: str, incluidas: list[str], omitidas: list[str]) -> None:
    """Línea de FR-007 con solo identificadores de la cuenta y números de sección, sin correos ni nombres de personas.

    Sale con el nivel WARNING, como las demás líneas con evento de abet.api, porque sin una configuración del registro solo
    ese nivel y los mayores llegan a los registros de Vercel, y una línea INFO de la descarga se perdería.
    """
    REGISTRO.warning(f"evento=descarga_r17 hora={datetime.now(HORA_DE_LIMA).isoformat()} usuario_id={usuario_id}"
                     f" periodo={periodo} asignatura={asignatura} incluidas={','.join(incluidas) or '-'}"
                     f" omitidas={','.join(omitidas) or '-'}")
