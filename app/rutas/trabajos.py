"""Rutas 32 y 33 de la spec 027, los trabajos de los alumnos de una sección (T867 y T868, FR-326 y FR-327, AD-455 a AD-460).

GET /api/secciones/{seccion_id}/trabajos entrega al profesor los evaluados de la carga PUBLICADA de su sección con su nivel por PI,
la plantilla de piezas del curso y la última revisión de esa carga. POST /api/secciones/{seccion_id}/trabajos/revision guarda el
avance que el navegador calculó como cuentas, sin códigos. Los archivos nunca viajan al servidor (ADR-016 del Front). Las reglas
viven en specs/027-trabajos-de-los-alumnos/spec.md y la forma de cada respuesta en la sección 25 de docs/03-api/contrato.md del Front.

1. El alcance sale solo de app/permisos.puede_ver_evaluados(), con el alcance de puede_subir(): el profesor asignado y la coordinación
   que dicta la sección. La coordinación sin fila en la sección, una sección ajena y una sección que no existe reciben el mismo 403
   (AD-455). El router exige la sesión (BR-ACCESO-10), y el orden es 401, 403, los 422 del cuerpo y los 409 (AD-459).
2. La ruta 32 lee en una sola transacción READ ONLY con REPEATABLE READ, así que la carga, los evaluados, la plantilla y la revisión salen
   de la misma instantánea. Es la única respuesta con códigos de estudiante, y solo para esta cuenta (AD-467). Su 200 lleva Cache-Control:
   no-store por el middleware y deja una línea WARNING evento=lectura_evaluados con el usuario_id, el seccion_id, el carga_id y la cuenta de
   evaluados, sin ningún código, y es WARNING porque abet.api no emite INFO (como evento=consulta_tablero).
3. La ruta 33 abre la transacción en REPEATABLE READ y bloquea la carga con SELECT estado … FOR SHARE antes de leer y de insertar
   (AD-460), así que una revisión no queda atada a una carga que otra transacción reemplaza en el mismo instante: el reemplazo espera, o
   esta ruta espera y su 40001 se repite una vez con mejora._una_vez_mas() y cae en el 409 CARGA_REEMPLAZADA. El cuerpo es cerrado
   (carga_id, plantilla_id, ligados, trabajos y piezas), cada cuenta es un entero de 0 a 5000, así que no cabe un código de ocho cifras,
   y las cuentas deben ser coherentes (trabajos no pasa de ligados y es 0 solo con ligados en 0, y ninguna cuenta pasa de ligados). Los
   evaluados no llegan en el cuerpo: los cuenta el servidor con abet_carga.trabajos.contar_evaluados(), la misma consulta de la ruta 32, y
   completa es verdadera cuando ligados es igual a los evaluados y cada pieza obligatoria cubre a todos.
4. Los 422 que dependen del estado, ligados mayor que los evaluados y piezas que no son una por cada pieza de la plantilla, se revisan
   después de los 409 de la carga y de la plantilla, porque con una carga o una plantilla que cambió la comparación no tiene sentido y el
   409 es lo que la pantalla necesita para volver a pedir la ruta 32. El resto de los 422 va antes de abrir la base.
5. Cada elemento de «pi» de la ruta 32 trae, desde la enmienda del 2026-12-18 (AD-469), «descripcion», «instrumento» y «descripcion_instrumento» de la
   misma consulta del R-17 de la carga (abet_carga/r17.plan_de_la_carga, null si el plan no los tiene) «estadio» (INICIAL, REFUERZO o LOGRADO de abet_carga/resultados.estadios_de_la_carga(), con la unión del tablero, y null si la malla no
   tiene ninguno o tiene más de uno distinto para ese SO, como Industrial, D-60) y «descriptores», los {nivel,
   descriptor} de abet.rubrica_nivel del pi_id de ESA carga (abet_carga/rubrica.descriptores_de), vacío sin filas. Un PI homónimo de otra
   carrera tiene otro pi_id y no aporta nada. Ninguno trae códigos de alumno.
6. Ni las respuestas de error ni el registro traen un código de estudiante: la línea evento=revision_trabajos lleva solo cuentas.
"""

from __future__ import annotations

from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response

from abet_carga import r17, resultados, rubrica, trabajos
from abet_carga.constancia import HORA_DE_LIMA
from app import permisos, sesion
from app.configuracion import FORMA_INESPERADA, REGISTRO, conexion, error, registrar_falla
from app.rutas.mejora import ESCRITURA, Rechazo, _cuerpo_json, _una_vez_mas

# BR-ACCESO-10. El router exige la sesión, así que ninguna ruta suya responde sin ella aunque la olvide.
router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

_SOLO_LECTURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
SIN_CARGA_PUBLICADA = "La sección todavía no tiene un export publicado."
CARGA_REEMPLAZADA = "El export de la sección cambió. Vuelva a abrir la pantalla."
PLANTILLA_CAMBIADA = "La plantilla del curso cambió. Vuelva a abrir la pantalla."
SIN_EVALUADOS = "La sección no tiene alumnos evaluados."
TOPE_DE_CUENTA = 5000
_ENTERO_DE_LA_BASE = 2_147_483_647
_CLAVES_DEL_CUERPO = {"carga_id", "plantilla_id", "ligados", "trabajos", "piezas"}
_CLAVES_DE_PIEZA = {"orden", "cuenta"}
_BLOQUEAR_CARGA = "SELECT estado FROM abet.carga WHERE carga_id = %s AND seccion_id = %s FOR SHARE"
_CARGA_PUBLICADA = "SELECT carga_id FROM abet.carga WHERE seccion_id = %s AND estado = 'PUBLICADA'"
_INSERTAR_REVISION = """
INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_por)
VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING revision_id
"""
_INSERTAR_CUENTA = "INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta) VALUES (%s, %s, %s, %s)"


class _Conflicto(Rechazo):
    """409 con el campo `codigo` del contrato, que Rechazo no admite como argumento porque ya llama codigo a su estado."""

    def __init__(self, motivo: str, mensaje: str, **extra: Any) -> None:
        Exception.__init__(self, mensaje)
        self.codigo, self.mensaje, self.extra = 409, mensaje, {"codigo": motivo, **extra}


# Formas de la respuesta

def _hora(valor: Any) -> str:
    return str(valor.astimezone(HORA_DE_LIMA).isoformat(timespec="seconds"))


def _revision(revision: trabajos.Revision | None) -> dict[str, Any] | None:
    """La revisión con la forma de la sección 25 del contrato, sin quién la guardó, o None."""
    if revision is None:
        return None
    return {"revision_id": revision.revision_id, "carga_id": revision.carga_id, "plantilla_id": revision.plantilla_id,
            "evaluados": revision.evaluados, "ligados": revision.ligados, "trabajos": revision.trabajos,
            "completa": revision.completa, "guardada_en": _hora(revision.guardada_en),
            "piezas": [{"orden": orden, "cuenta": cuenta} for orden, cuenta in revision.piezas]}


def _plantilla(plantilla: trabajos.Plantilla) -> dict[str, Any]:
    return {"plantilla_id": plantilla.plantilla_id, "version": plantilla.version,
            "piezas": [{"orden": p.orden, "pieza": p.pieza, "rotulo": p.rotulo, "tipos": p.tipos,
                        "obligatoria": p.obligatoria, "modo": p.modo, "tope_bytes": p.tope_bytes} for p in plantilla.piezas]}


def _pi(so: int, pi: str, detalle: dict[str, Any] | None, descriptores: dict[int, list[tuple[int, str]]],
        estadio: str | None) -> dict[str, Any]:
    """El PI con los textos del R-17 de la carga (null si el plan no los tiene), su estadío en la malla (null sin uno claro) y los
    descriptores de su rúbrica general, en orden de nivel."""
    pedazos = [] if detalle is None else descriptores.get(int(detalle["pi_id"]), [])
    return {"so": so, "pi": pi, "descripcion": None if detalle is None else detalle["descripcion"],
            "instrumento": None if detalle is None else detalle["instrumento"],
            "descripcion_instrumento": None if detalle is None else detalle["descripcion_instrumento"],
            "estadio": estadio,
            "descriptores": [{"nivel": nivel, "descriptor": descriptor} for nivel, descriptor in pedazos]}


def _sin_carga() -> JSONResponse:
    return JSONResponse({"detail": SIN_CARGA_PUBLICADA, "codigo": "SIN_CARGA_PUBLICADA"}, status_code=409)


# Ruta 32

@router.get("/secciones/{seccion_id}/trabajos")
def leer(
    seccion_id: int,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if not permisos.puede_ver_evaluados(abierta, usuario.usuario_id, seccion_id):
        return error(403, permisos.SIN_ALCANCE)
    with abierta.transaction():
        abierta.execute(_SOLO_LECTURA)
        seccion = trabajos.seccion(abierta, seccion_id)
        if seccion is None or seccion.carga_id is None:
            return _sin_carga()
        lista = trabajos.evaluados(abierta, seccion.carga_id)
        plan = {detalle["codigo"]: detalle for detalle in r17.plan_de_la_carga(abierta, seccion.carga_id)}
        estadios = resultados.estadios_de_la_carga(abierta, seccion.carga_id)
        descriptores = rubrica.descriptores_de(abierta, [int(detalle["pi_id"]) for detalle in plan.values()])
        plantilla = trabajos.plantilla_vigente(abierta, seccion.asignatura_id, seccion.periodo_id)
        revision = trabajos.ultima_revision(abierta, seccion.carga_id)
    REGISTRO.warning(f"evento=lectura_evaluados usuario_id={usuario.usuario_id} seccion_id={seccion_id} "
                     f"carga_id={seccion.carga_id} evaluados={len(lista.filas)}")
    return JSONResponse({
        "seccion_id": seccion.seccion_id, "periodo": seccion.periodo,
        "asignatura": {"codigo": seccion.asignatura, "nombre": seccion.asignatura_nombre},
        "numero": seccion.numero, "carga_id": seccion.carga_id,
        "pi": [_pi(so, pi, plan.get(pi), descriptores, estadios.get(pi)) for so, pi in lista.pi],
        "evaluados": [{"codigo": codigo, "niveles": niveles} for codigo, niveles in lista.filas],
        "plantilla": _plantilla(plantilla), "revision": _revision(revision)})


# Ruta 33, la forma del cuerpo

def _entero(valor: Any, tope: int = TOPE_DE_CUENTA, minimo: int = 0) -> int:
    if not isinstance(valor, int) or isinstance(valor, bool) or not minimo <= valor <= tope:
        raise Rechazo(422, FORMA_INESPERADA)
    return valor


class _Pedido:
    """Cuerpo de la ruta 33 con la forma y las cuentas ya revisadas, todavía sin mirar la base."""

    def __init__(self, cuerpo: Any) -> None:
        if not isinstance(cuerpo, dict) or set(cuerpo) != _CLAVES_DEL_CUERPO or not isinstance(cuerpo["piezas"], list):
            raise Rechazo(422, FORMA_INESPERADA)
        self.carga_id = _entero(cuerpo["carga_id"], _ENTERO_DE_LA_BASE, 1)
        self.plantilla_id = _entero(cuerpo["plantilla_id"], _ENTERO_DE_LA_BASE, 1)
        self.ligados = _entero(cuerpo["ligados"])
        self.trabajos = _entero(cuerpo["trabajos"])
        self.cuentas: dict[int, int] = {}
        for pieza in cuerpo["piezas"]:
            if not isinstance(pieza, dict) or set(pieza) != _CLAVES_DE_PIEZA:
                raise Rechazo(422, FORMA_INESPERADA)
            orden = _entero(pieza["orden"], 20, 1)
            if orden in self.cuentas:
                raise Rechazo(422, FORMA_INESPERADA)
            self.cuentas[orden] = _entero(pieza["cuenta"])
        # trabajos no pasa de ligados y es 0 solo con ligados en 0 (AD-459), y ninguna cuenta pasa de ligados.
        if self.trabajos > self.ligados or (self.trabajos == 0) != (self.ligados == 0) \
                or any(cuenta > self.ligados for cuenta in self.cuentas.values()):
            raise Rechazo(422, FORMA_INESPERADA)


def _puede_ver(abierta: psycopg.Connection[Any], usuario_id: int, seccion_id: int) -> bool:
    return permisos.puede_ver_evaluados(abierta, usuario_id, seccion_id)


@router.post("/secciones/{seccion_id}/trabajos/revision", status_code=201)
async def guardar(
    seccion_id: int,
    request: Request,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if not await run_in_threadpool(_puede_ver, abierta, usuario.usuario_id, seccion_id):
        return error(403, permisos.SIN_ALCANCE)
    try:
        pedido = _Pedido(await _cuerpo_json(request))
        return await run_in_threadpool(_una_vez_mas, _guardar, abierta, usuario.usuario_id, seccion_id, pedido)
    except Rechazo as rechazo:
        return rechazo.respuesta()


def _guardar(abierta: psycopg.Connection[Any], usuario_id: int, seccion_id: int, pedido: _Pedido) -> Response:
    try:
        with abierta.transaction():
            abierta.execute(ESCRITURA)
            revision = _revisar_y_guardar(abierta, usuario_id, seccion_id, pedido)
    except psycopg.errors.CheckViolation as falla:
        # La segunda defensa de la base. El registro guarda solo el SQLSTATE y la restricción.
        registrar_falla("revision_trabajos_rechazada", falla)
        return error(422, FORMA_INESPERADA)
    REGISTRO.warning(f"evento=revision_trabajos usuario_id={usuario_id} seccion_id={seccion_id} carga_id={revision.carga_id} "
                     f"revision_id={revision.revision_id} evaluados={revision.evaluados} ligados={revision.ligados} "
                     f"trabajos={revision.trabajos} completa={str(revision.completa).lower()}")
    return JSONResponse(_revision(revision), status_code=201)


def _revisar_y_guardar(abierta: psycopg.Connection[Any], usuario_id: int, seccion_id: int, pedido: _Pedido) -> trabajos.Revision:
    # El bloqueo va primero: la instantánea de REPEATABLE READ nace aquí, y un reemplazo que confirme después hace fallar esta
    # consulta con 40001, que _una_vez_mas repite con una instantánea nueva (AD-460).
    bloqueada = abierta.execute(_BLOQUEAR_CARGA, (pedido.carga_id, seccion_id)).fetchone()
    publicada = abierta.execute(_CARGA_PUBLICADA, (seccion_id,)).fetchone()
    if bloqueada is None or publicada is None or int(publicada[0]) != pedido.carga_id:
        raise _Conflicto("CARGA_REEMPLAZADA", CARGA_REEMPLAZADA,
                         reemplazada_por=None if publicada is None else int(publicada[0]))
    seccion = trabajos.seccion(abierta, seccion_id)
    assert seccion is not None, "la carga PUBLICADA pertenece a una sección que existe"
    plantilla = trabajos.plantilla_vigente(abierta, seccion.asignatura_id, seccion.periodo_id)
    if plantilla.plantilla_id != pedido.plantilla_id:
        raise _Conflicto("PLANTILLA_CAMBIADA", PLANTILLA_CAMBIADA)
    evaluados = trabajos.contar_evaluados(abierta, [pedido.carga_id])[pedido.carga_id]
    if evaluados == 0:
        raise _Conflicto("SIN_EVALUADOS", SIN_EVALUADOS)
    if pedido.ligados > evaluados or set(pedido.cuentas) != {pieza.orden for pieza in plantilla.piezas}:
        raise Rechazo(422, FORMA_INESPERADA)
    completa = pedido.ligados == evaluados and all(
        pedido.cuentas[pieza.orden] == evaluados for pieza in plantilla.piezas if pieza.obligatoria)
    revision_id = int(abierta.execute(_INSERTAR_REVISION, (pedido.carga_id, pedido.plantilla_id, evaluados, pedido.ligados,
                                                          pedido.trabajos, completa, usuario_id)).fetchone()[0])  # type: ignore[index]
    for orden, cuenta in sorted(pedido.cuentas.items()):
        abierta.execute(_INSERTAR_CUENTA, (revision_id, pedido.plantilla_id, orden, cuenta))
    guardada = trabajos.ultima_revision(abierta, pedido.carga_id)
    assert guardada is not None and guardada.revision_id == revision_id
    return guardada
