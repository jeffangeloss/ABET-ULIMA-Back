"""Rutas 39 a 42 de la spec 028, la conversación entre la coordinación de un curso y cada uno de sus docentes (T984 y T985).

Las reglas BR-MENSAJES-01 a BR-MENSAJES-08 viven en specs/features/mensajes/mensajes.spec.md y la forma de cada respuesta en la sección
27 de docs/03-api/contrato.md del Front.

1. Quién es parte sale solo de app/permisos.py, en cada petición. Toda cuenta que no lo es recibe el mismo 403.
2. El orden de los errores es 401, 422 de la consulta, 403, 422 del cuerpo, 409 y 429.
3. El nombre y el identificador del docente van solo a la coordinación, y nada de la coordinación va al docente.
4. El texto de un mensaje sale solo en las respuestas correctas. Las líneas del registro llevan el usuario_id de la sesión, el curso y
   conteos o motivos.
5. Cada envío toma el bloqueo de su autor y después el de su conversación, y recién entonces mira el permiso, la clave y el cupo e
   inserta (AD-501). El primero ordena la clave y el cupo, y el segundo hace que el orden de los identificadores sea el de confirmación,
   sin el cual desde puede saltarse un mensaje. Corre en READ COMMITTED, así que cada consulta ve lo confirmado durante la espera.
"""

from __future__ import annotations

import re
from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response
from psycopg.rows import dict_row

from abet_carga import avisos
from app import permisos, sesion
from app.configuracion import FORMA_INESPERADA, PERIODO, PERIODO_MAL_FORMADO, REGISTRO, ajustes_de, conexion, error
from app.rutas.analisis_curso import _consulta
from app.rutas.mejora import CON_CONTROL, SOLO_LECTURA, Rechazo, _cuerpo_json, normalizar
from app.rutas.tablero import _CARRERA, _CARRERA_MAL_FORMADA

router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

LARGO = "Escriba un mensaje de 1 a 1000 caracteres."
CON_CODIGOS = "El mensaje no puede llevar códigos ni correos. Escríbalo sin datos de estudiantes."
CLAVE_USADA = "Ese envío ya se usó con otro mensaje. Escriba el mensaje otra vez."
PERIODO_CERRADO = "La conversación es de un periodo anterior y solo se puede leer."
SIN_DOCENTE = "El docente ya no dicta este curso en el periodo."
SIN_CARRERA = "La carrera no tiene otra coordinación activa."
SIN_COORDINACION = "El curso no tiene coordinación en este periodo."
CUPO_AGOTADO = "Envió muchos mensajes seguidos. Espere un minuto."
# El motivo que va al registro en lugar del texto de cada rechazo de la ruta 41.
MOTIVOS = {permisos.CONVERSACION_AJENA: "SIN_ACCESO", FORMA_INESPERADA: "FORMA", LARGO: "LARGO", CON_CONTROL: "CARACTER",
           CON_CODIGOS: "CODIGO_O_CORREO", CLAVE_USADA: "CLAVE_USADA", PERIODO_CERRADO: "PERIODO_CERRADO", SIN_DOCENTE: "SIN_DOCENTE",
           SIN_COORDINACION: "SIN_COORDINACION", SIN_CARRERA: "SIN_COORDINACION", CUPO_AGOTADO: "CUPO"}
TOPE_DE_CARACTERES = 1000
MENSAJES_POR_MINUTO = 10
MENSAJES_POR_PAGINA = 50
# Lo que no se ve en pantalla: los 29 blancos de str.isspace(), los Default_Ignorable_Code_Point de Unicode y el braille en blanco
# U+2800. Es la misma lista, escrita igual, de ck_mensaje_texto en V1_26, y una prueba compara las dos.
INVISIBLES = (r"\u0009-\u000D\u001C-\u0020\u0085\u00A0\u00AD\u034F\u061C\u115F\u1160\u1680\u17B4\u17B5\u180B-\u180F"
              r"\u2000-\u200F\u2028-\u202F\u205F-\u206F"
              r"\u2800\u3000\u3164\uFE00-\uFE0F\uFEFF\uFFA0\uFFF0-\uFFF8\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A\U000E0000-\U000E0FFF")
_ALGO_VISIBLE = re.compile(f"[^{INVISIBLES}]")
_CLAVE_DE_ENVIO = re.compile(r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}")
_POSITIVO = re.compile(r"0*([1-9][0-9]*)")
_MAYOR_IDENTIFICADOR = 2**31 - 1

# Los sin leer de una conversación: los del otro lado, después del último leído y, para la coordinación, desde su asignación (FR-379).
_MENSAJES_SIN_LEER = """
FROM acceso.mensaje m
WHERE m.conversacion_id = p.conversacion_id AND m.lado <> p.lado AND (p.asignado_en IS NULL OR m.enviado_en >= p.asignado_en)
  AND m.mensaje_id > coalesce((SELECT l.hasta_mensaje_id FROM acceso.conversacion_lectura l
                               WHERE l.conversacion_id = p.conversacion_id AND l.usuario_id = %(usuario)s), 0)
"""
_SIN_LEER = f"SELECT count(*) {_MENSAJES_SIN_LEER}"
# Un docente sin coordinación conserva solo la conversación que ya existe.
_LISTA = f"""
SELECT * FROM (
    SELECT p.*, u.nombre AS docente, ({_SIN_LEER}) AS sin_leer,
           (SELECT m.enviado_en FROM acceso.mensaje m WHERE m.conversacion_id = p.conversacion_id
            ORDER BY m.mensaje_id DESC LIMIT 1) AS ultimo_en
    FROM ({permisos.PAREJAS}) p
    JOIN acceso.usuario_autorizado u ON u.usuario_id = p.profesor_id) l
WHERE l.con_coordinacion OR l.ultimo_en IS NOT NULL
ORDER BY l.asignatura, {permisos.orden_de_seccion("l.secciones[1]")} NULLS LAST, l.profesor_id
"""
_LISTA_CARRERA = f"""
SELECT p.*, ({_SIN_LEER}) AS sin_leer,
       (SELECT m.enviado_en FROM acceso.mensaje m WHERE m.conversacion_id = p.conversacion_id
        ORDER BY m.mensaje_id DESC LIMIT 1) AS ultimo_en
FROM ({permisos.HILOS_CON_LA_CARRERA}) p
ORDER BY p.asignatura, p.carrera
"""
_HILOS_SIN_LEER = f"""
SELECT count(*) FROM ({permisos.HILOS_CON_LA_CARRERA}) p
WHERE EXISTS (SELECT 1 {_MENSAJES_SIN_LEER})
"""
_QUEDAN = f"""
SELECT ({_SIN_LEER}) FROM (SELECT %(conversacion)s::integer AS conversacion_id, %(lado)s::text AS lado,
                                  %(asignado_en)s::timestamptz AS asignado_en) p
"""
_HILO = "SELECT mensaje_id, lado, texto, enviado_en FROM acceso.mensaje WHERE conversacion_id = %(conversacion)s"
_ULTIMOS = _HILO + " AND mensaje_id < %(antes)s::bigint ORDER BY mensaje_id DESC LIMIT %(tope)s"
_SIGUIENTES = _HILO + " AND mensaje_id > %(desde)s::bigint ORDER BY mensaje_id LIMIT %(tope)s"
# Una sola orden, así que de dos lecturas a la vez queda la más avanzada. Sin fila, el mensaje no es de esa conversación.
_MARCAR = """
INSERT INTO acceso.conversacion_lectura AS l (conversacion_id, usuario_id, hasta_mensaje_id)
SELECT m.conversacion_id, %s, m.mensaje_id FROM acceso.mensaje m WHERE m.conversacion_id = %s AND m.mensaje_id = %s
ON CONFLICT (conversacion_id, usuario_id)
DO UPDATE SET hasta_mensaje_id = greatest(l.hasta_mensaje_id, EXCLUDED.hasta_mensaje_id)
"""
_BLOQUEO = "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))"
# Dos primeros mensajes a la vez esperan en uq_conversacion_pareja, y el segundo usa la conversación del primero.
_ABRIR = """
INSERT INTO acceso.conversacion (periodo_id, asignatura_id, profesor_id)
SELECT pe.periodo_id, a.asignatura_id, u.usuario_id
FROM abet.periodo pe, abet.asignatura a, acceso.usuario_autorizado u
WHERE pe.codigo = %(periodo)s AND a.codigo = %(asignatura)s AND u.usuario_id = %(docente)s
ON CONFLICT DO NOTHING
"""
_LA_CONVERSACION = """
SELECT c.conversacion_id
FROM acceso.conversacion c
JOIN abet.periodo pe   ON pe.periodo_id = c.periodo_id
JOIN abet.asignatura a ON a.asignatura_id = c.asignatura_id
WHERE pe.codigo = %(periodo)s AND a.codigo = %(asignatura)s AND c.profesor_id = %(docente)s
"""
_ABRIR_CON_LA_CARRERA = """
INSERT INTO acceso.conversacion (periodo_id, asignatura_id, carrera_id)
SELECT pe.periodo_id, a.asignatura_id, c.carrera_id
FROM abet.periodo pe, abet.asignatura a, abet.carrera c
WHERE pe.codigo = %(periodo)s AND a.codigo = %(asignatura)s AND c.codigo = %(carrera)s
ON CONFLICT DO NOTHING
"""
_LA_CONVERSACION_CON_LA_CARRERA = """
SELECT h.conversacion_id
FROM acceso.conversacion h
JOIN abet.periodo pe USING (periodo_id)
JOIN abet.asignatura a USING (asignatura_id)
JOIN abet.carrera c USING (carrera_id)
WHERE pe.codigo = %(periodo)s AND a.codigo = %(asignatura)s AND c.codigo = %(carrera)s
"""
_YA_ENVIADO = """
SELECT mensaje_id, lado, texto, enviado_en, conversacion_id FROM acceso.mensaje WHERE autor_id = %s AND clave_envio = %s::uuid
"""
# clock_timestamp() y no now(), porque la transacción puede empezar antes de esperar los bloqueos.
_EN_EL_ULTIMO_MINUTO = """
SELECT count(*) AS enviados FROM acceso.mensaje WHERE autor_id = %s AND enviado_en > clock_timestamp() - interval '1 minute'
"""
_GUARDAR = """
INSERT INTO acceso.mensaje (conversacion_id, autor_id, lado, texto, clave_envio)
VALUES (%s, %s, %s, %s, %s) RETURNING mensaje_id, lado, texto, enviado_en
"""


def _positivo(valor: str | None) -> int | None:
    """El entero positivo de un parámetro de la consulta, o None si no viene. Uno más largo que un bigint se recorta a 18 cifras,
    que ya pasa de todo identificador."""
    if valor is None:
        return None
    if (cifras := _POSITIVO.fullmatch(valor)) is None:
        raise Rechazo(422, FORMA_INESPERADA)
    return int(cifras[1][:18])


def _contraparte(profesor: str | None, carrera: str | None) -> int | str | None:
    if carrera is None:
        return _positivo(profesor)
    if profesor is not None:
        raise Rechazo(422, FORMA_INESPERADA)
    if not _CARRERA.fullmatch(carrera):
        raise Rechazo(422, _CARRERA_MAL_FORMADA)
    return carrera


def _exigir_coordinacion(usuario: sesion.Usuario, carrera: str | None) -> None:
    if carrera is not None and usuario.rol != "COORDINADOR":
        raise Rechazo(403, permisos.CONVERSACION_AJENA)


def _parte(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str,
           contraparte: int | str | None) -> permisos.Parte | permisos.ParteDelHilo:
    if isinstance(contraparte, str):
        parte = permisos.parte_del_hilo_con_la_carrera(abierta, usuario_id, periodo, asignatura, contraparte)
    else:
        parte = permisos.parte_de_la_conversacion(abierta, usuario_id, periodo, asignatura, contraparte)
    if parte is None:
        raise Rechazo(403, permisos.CONVERSACION_AJENA)
    return parte


def _mensaje(fila: dict[str, Any]) -> dict[str, Any]:
    return {**fila, "enviado_en": avisos.hora(fila["enviado_en"])}


def conversaciones(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str) -> list[dict[str, Any]]:
    """Las conversaciones de la cuenta en el periodo, en una sola consulta y con el orden del contrato."""
    with abierta.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(_LISTA, {"usuario": usuario_id, "periodo": periodo, "asignatura": None}).fetchall()


def hilos_con_la_carrera(abierta: psycopg.Connection[Any], usuario: sesion.Usuario, periodo: str) -> list[dict[str, Any]]:
    if usuario.rol != "COORDINADOR":
        return []
    parametros = {"usuario": usuario.usuario_id, "periodo": periodo, "asignatura": None, "carrera": None}
    with abierta.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(_LISTA_CARRERA, parametros).fetchall()


def contar_hilos_sin_leer(abierta: psycopg.Connection[Any], usuario: sesion.Usuario, periodo: str) -> int:
    if usuario.rol != "COORDINADOR":
        return 0
    parametros = {"usuario": usuario.usuario_id, "periodo": periodo, "asignatura": None, "carrera": None}
    fila = abierta.execute(_HILOS_SIN_LEER, parametros).fetchone()
    assert fila is not None
    return fila[0]


# Ruta 39

@router.get("/conversaciones")
def listar(
    request: Request,
    periodo: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    vigente = ajustes_de(request).periodo_vigente
    periodo = vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    respuesta = []
    for fila in conversaciones(abierta, usuario.usuario_id, periodo):
        conversacion = {
            "asignatura": fila["asignatura"], "lado": fila["lado"], "secciones": fila["secciones"], "sin_leer": fila["sin_leer"],
            "ultimo_en": avisos.hora(fila["ultimo_en"]) if fila["ultimo_en"] else None,
            "puede_escribir": periodo == vigente and bool(fila["secciones"]) and fila["con_coordinacion"]}
        if fila["lado"] == "COORDINACION":
            conversacion |= {"profesor": fila["profesor_id"], "docente": fila["docente"]}
        respuesta.append(conversacion)
    hilos = [
        {"asignatura": fila["asignatura"], "carrera": fila["carrera"], "carrera_nombre": fila["carrera_nombre"],
         "lado": fila["lado"], "sin_leer": fila["sin_leer"], "ultimo_en": avisos.hora(fila["ultimo_en"]) if fila["ultimo_en"] else None,
         "puede_escribir": periodo == vigente and fila["con_otra_parte"]}
        for fila in hilos_con_la_carrera(abierta, usuario, periodo)
    ]
    return JSONResponse({"conversaciones": respuesta, "con_la_carrera": hilos})


# Ruta 40

@router.get("/conversaciones/mensajes")
def leer(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    profesor: str | None = None,
    carrera: str | None = None,
    desde: str | None = None,
    antes: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> JSONResponse:
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    try:
        contraparte, primero, ultimo = _contraparte(profesor, carrera), _positivo(desde), _positivo(antes)
        if primero is not None and ultimo is not None:
            raise Rechazo(422, FORMA_INESPERADA)
        _exigir_coordinacion(usuario, carrera)
        with abierta.transaction(), abierta.cursor(row_factory=dict_row) as cursor:
            abierta.execute(SOLO_LECTURA)
            parte = _parte(abierta, usuario.usuario_id, periodo, asignatura, contraparte)
            filas = cursor.execute(_ULTIMOS if primero is None else _SIGUIENTES, {
                "conversacion": parte.conversacion_id, "desde": primero, "antes": ultimo or 2**62,
                "tope": MENSAJES_POR_PAGINA + 1}).fetchall()
    except Rechazo as ajena:
        return ajena.respuesta()
    pagina = filas[:MENSAJES_POR_PAGINA]
    if primero is None:
        pagina.reverse()
    return JSONResponse({
        "mensajes": [_mensaje(fila) for fila in pagina], "hay_mas": len(filas) > MENSAJES_POR_PAGINA,
        "puede_escribir": periodo == ajustes_de(request).periodo_vigente and parte.puede_escribir})


# Ruta 41

def _texto_y_clave(cuerpo: Any) -> tuple[str, str]:
    """El texto ya normalizado y la clave de envío, o Rechazo 422 sin repetir ningún valor (BR-MENSAJES-04 y BR-MENSAJES-05)."""
    if not isinstance(cuerpo, dict) or set(cuerpo) != {"texto", "clave_envio"}:
        raise Rechazo(422, FORMA_INESPERADA)
    texto, clave = cuerpo["texto"], cuerpo["clave_envio"]
    if not isinstance(texto, str) or not isinstance(clave, str) or not _CLAVE_DE_ENVIO.fullmatch(clave):
        raise Rechazo(422, FORMA_INESPERADA)
    # Un sustituto suelto no tiene forma en UTF-8, así que ni la base ni el registro lo admiten.
    if any("\ud800" <= caracter <= "\udfff" for caracter in texto):
        raise Rechazo(422, CON_CONTROL)
    if not _ALGO_VISIBLE.search(texto):
        raise Rechazo(422, LARGO)
    limpio = normalizar(texto, tope=TOPE_DE_CARACTERES, largo=LARGO, codigos=CON_CODIGOS)
    assert limpio is not None, "un texto con algo visible no queda vacío al normalizar"
    return limpio, clave


@router.post("/conversaciones/mensajes", status_code=201)
async def enviar(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    profesor: str | None = None,
    carrera: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    try:
        contraparte = _contraparte(profesor, carrera)
    except Rechazo as mal_formado:
        return mal_formado.respuesta()
    linea = f"usuario_id={usuario.usuario_id} periodo={periodo} asignatura={asignatura}"
    if carrera is not None:
        linea += f" carrera={carrera}"
    try:
        _exigir_coordinacion(usuario, carrera)
        await run_in_threadpool(_parte, abierta, usuario.usuario_id, periodo, asignatura, contraparte)
        texto, clave = _texto_y_clave(await _cuerpo_json(request))
        estado, mensaje = await run_in_threadpool(_enviar, abierta, usuario.usuario_id, periodo, asignatura, contraparte, texto, clave,
                                                  ajustes_de(request).periodo_vigente)
    except Rechazo as rechazo_del_envio:
        REGISTRO.warning(f"evento=mensaje_rechazado {linea} estado={rechazo_del_envio.codigo} motivo={MOTIVOS[rechazo_del_envio.mensaje]}")
        return rechazo_del_envio.respuesta()
    except Exception:
        # app/main.py responde el 500 y anota la falla sin su mensaje, que en PostgreSQL trae la fila entera.
        REGISTRO.warning(f"evento=mensaje_rechazado {linea} estado=500 motivo=ERROR_INTERNO")
        raise
    REGISTRO.warning(f"evento=mensaje_enviado {linea} estado={estado}")
    return JSONResponse(mensaje, status_code=estado)


def _enviar(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str, contraparte: int | str | None, texto: str,
            clave: str, vigente: str) -> tuple[int, dict[str, Any]]:
    """El envío en una transacción READ COMMITTED, con 201 si guarda y 200 si ese mensaje ya estaba. Un Rechazo la deshace entera, también
    la conversación recién creada."""
    pareja = {"periodo": periodo, "asignatura": asignatura}
    if isinstance(contraparte, str):
        insertar, buscar = _ABRIR_CON_LA_CARRERA, _LA_CONVERSACION_CON_LA_CARRERA
        pareja["carrera"] = contraparte
    else:
        insertar, buscar = _ABRIR, _LA_CONVERSACION
        pareja["docente"] = usuario_id if contraparte is None else contraparte
    with abierta.transaction(), abierta.cursor(row_factory=dict_row) as cursor:
        cursor.execute(_BLOQUEO, (f"mensaje-autor:{usuario_id}",))
        cursor.execute(insertar, pareja)
        conversacion = cursor.execute(buscar, pareja).fetchone()
        if conversacion is None:
            raise Rechazo(403, permisos.CONVERSACION_AJENA)
        conversacion_id = conversacion["conversacion_id"]
        cursor.execute(_BLOQUEO, (f"mensaje-conversacion:{conversacion_id}",))
        parte = _parte(abierta, usuario_id, periodo, asignatura, contraparte)
        if (anterior := cursor.execute(_YA_ENVIADO, (usuario_id, clave)).fetchone()) is not None:
            if (anterior.pop("conversacion_id"), anterior["texto"]) != (conversacion_id, texto):
                raise Rechazo(409, CLAVE_USADA)
            return 200, _mensaje(anterior)
        if periodo != vigente:
            raise Rechazo(409, PERIODO_CERRADO)
        if not parte.puede_escribir:
            if isinstance(parte, permisos.ParteDelHilo):
                detalle = SIN_CARRERA if parte.lado == "COORDINACION" else SIN_COORDINACION
            else:
                detalle = SIN_DOCENTE if not parte.secciones else SIN_COORDINACION
            raise Rechazo(409, detalle)
        enviados = cursor.execute(_EN_EL_ULTIMO_MINUTO, (usuario_id,)).fetchone()
        assert enviados is not None
        if enviados["enviados"] >= MENSAJES_POR_MINUTO:
            raise Rechazo(429, CUPO_AGOTADO)
        guardado = cursor.execute(_GUARDAR, (conversacion_id, usuario_id, parte.lado, texto, clave)).fetchone()
        assert guardado is not None
        return 201, _mensaje(guardado)


# Ruta 42

@router.post("/conversaciones/lectura", status_code=204)
async def marcar_leida(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    profesor: str | None = None,
    carrera: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    try:
        contraparte = _contraparte(profesor, carrera)
        _exigir_coordinacion(usuario, carrera)
        await run_in_threadpool(_parte, abierta, usuario.usuario_id, periodo, asignatura, contraparte)
        cuerpo = await _cuerpo_json(request)
        if not isinstance(cuerpo, dict) or set(cuerpo) != {"hasta"} or type(cuerpo["hasta"]) is not int:
            raise Rechazo(422, FORMA_INESPERADA)
        return await run_in_threadpool(_marcar, abierta, usuario.usuario_id, periodo, asignatura, contraparte, cuerpo["hasta"])
    except Rechazo as rechazo_de_la_lectura:
        return rechazo_de_la_lectura.respuesta()


def _marcar(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str, contraparte: int | str | None,
            hasta: int) -> Response:
    with abierta.transaction():
        parte = _parte(abierta, usuario_id, periodo, asignatura, contraparte)
        if not 0 < hasta <= _MAYOR_IDENTIFICADOR or not abierta.execute(_MARCAR, (usuario_id, parte.conversacion_id, hasta)).rowcount:
            raise Rechazo(422, FORMA_INESPERADA)
        quedan = abierta.execute(_QUEDAN, {"usuario": usuario_id, "conversacion": parte.conversacion_id, "lado": parte.lado,
                                           "asignado_en": parte.asignado_en}).fetchone()
        assert quedan is not None
    carrera = f" carrera={parte.carrera}" if isinstance(parte, permisos.ParteDelHilo) else ""
    REGISTRO.warning(f"evento=conversacion_leida usuario_id={usuario_id} periodo={periodo} asignatura={asignatura}{carrera} sin_leer={quedan[0]}")
    return Response(status_code=204)
