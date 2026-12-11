"""Rutas 29 a 31 de la spec 022, el análisis del curso para el R-18 oficial (T334, AD-340 a AD-344 y AD-351 a AD-353).

GET /api/r18 responde el estado del curso y de su análisis, PUT /api/r18/borrador guarda el borrador con una sola versión por
curso y periodo, y POST /api/r18/declaracion declara una versión exacta de ese borrador. Las tres llevan el curso en la consulta,
con periodo y asignatura obligatorios y sin periodo por omisión (AD-342), porque el curso no tiene un identificador propio. Las
reglas del estado, de la foto y de la vigencia viven en abet_carga/analisis_curso.py y las de la escritura, copiadas de las
rutas 15 y 16, en app/rutas/mejora.py.

1. El orden es el de las rutas 15 y 16. 401 del router, 403 con SOLO_COORDINACION si la cuenta no es COORDINADOR, y 422 del periodo y
   de la asignatura, sin leer ni una sección. En la ruta 29 sigue el 409 de un curso sin secciones a su cargo, que es el mismo de
   un curso ajeno (J-106). En las rutas 30 y 31 sigue el 403 «El curso no está a su cargo.» de puede_analizar_curso() antes de leer el
   cuerpo (AD-23 y AD-343), y después los 422 del cuerpo, los 409 del curso en el orden de 22.3 del plan (una sola sección, R-17
   pendientes, reglas distintas, varias carreras y más de 44 secciones), los 422 del contenido y el 409 de la versión. La escritura
   repite ese 403 dentro de su transacción (_revisar_el_alcance), porque la cuenta puede perder el curso mientras la petición lee el
   cuerpo. La ruta 31 suma un 422 si el análisis de un PI no cabe en su renglón del R-18 (r18.cabe_en_el_renglon), como la ruta 16.
2. El estado sale de una sola transacción REPEATABLE READ. La ruta 29 la abre READ ONLY. Las rutas 30 y 31 la abren de escritura, y
   la ruta 31 toma la foto de las secciones y de sus R-17 vigentes con el borrador bloqueado con SELECT … FOR UPDATE, como la ruta 16
   (AD-342), así que dos declaraciones simultáneas se serializan y la foto nunca es más nueva que lo que se comparó. Las dos
   repiten una vez ante el SQLSTATE 40001 (mejora._una_vez_mas).
3. El tipo de cada PI lo fija la meta del curso, sin el corte rojo (AD-344). El cuerpo de la ruta 30 puede traer «tipo» y, si lo trae,
   tiene que ser ese. Un PI ajeno al plan del curso o sin calificados no entra al borrador, y un texto pasa por mejora.normalizar().
4. La violación de un CHECK sale como 422 y nunca como 500 (AD-353). El registro guarda solo el evento, el SQLSTATE y la restricción,
   sin el texto del cuerpo.
5. Enmienda del 2026-12-11 (J-173, K2 a K4). El análisis del curso lleva las dos listas de categorías de cada PI, con las cuatro categorías
   y las reglas del R-17 (V1_19_1). La ruta 30 las valida con mejora._revisar_categorias y las guarda en el orden del catálogo. La
   ruta 31 las copia del borrador a la declaración, y con EXIGIR_CLASIFICACION en 1 exige al menos una categoría en cada lista de cada
   PI, y con 0 las dos listas llenas o las dos vacías (mejora._revisar_clasificacion, después de los dos «Complete...» y antes de los
   422 de cabida). La ruta 29 devuelve las listas del borrador y de la declaración, y en un curso de una sección las del R-17 de esa
   sección. Las categorías no entran a la foto y no desactualizan la declaración (BR-R18-21).
6. La ruta 29 no devuelve el plan de acción (AD-352). Devuelve por PI lo que declaró cada sección en su R-17, con sus conteos por
   categoría, y nunca el nombre ni el correo de quien declaró (BR-ACCESO-15). El borrador solo se lo da a quien puede escribir el
   curso, como la ruta 14, y un curso de una sección no tiene borrador: su análisis es la declaración vigente del R-17 (J-172).
"""

from __future__ import annotations

from collections import Counter
from typing import Any

import psycopg
from fastapi import APIRouter, Depends, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, Response
from psycopg.rows import dict_row

from abet_carga import analisis_curso, categorias, r17, r18, resultados
from abet_carga.analisis_curso import EstadoDelCurso
from app import permisos, sesion
from app.configuracion import (
    ASIGNATURA,
    ASIGNATURA_MAL_FORMADA,
    PERIODO,
    PERIODO_MAL_FORMADO,
    FORMA_INESPERADA,
    ajustes_de,
    conexion,
    error,
    registrar_falla,
)
from app.rutas import mejora
from app.rutas.mejora import Rechazo

# BR-ACCESO-10. El router exige la sesión, así que ninguna ruta suya responde sin ella aunque la olvide.
router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

# Textos nuevos de la spec 022, propuesta que entra a specs/020-textos-sin-ia/textos.md antes de construirse (AD-355).
SIN_SECCIONES = "Ninguna sección del curso está a su cargo en el periodo."
UNA_SECCION = "El curso tiene una sola sección y toma el análisis del R-17 de esa sección."
R17_PENDIENTES = "Faltan R-17 del curso en el periodo (completos {listos} de {total}). El R-18 se arma cuando todos están completos."
REGLAS_DISTINTAS = ("Las secciones del curso usan reglas distintas de meta o de nivel esperado. "
                    "El R-18 espera a que todas usen las mismas.")
VARIAS_CARRERAS = "El curso tiene cargas de más de una carrera en el periodo, y el sistema no las mezcla en un R-18."
MAS_DE_44 = "El curso tiene {total} secciones y el R-18 admite hasta 44."
FUERA_DEL_PLAN = "El indicador {pi} no pertenece a este curso."
SIN_DATO = "El indicador {pi} no lleva registro porque su semáforo no tiene dato."
NO_CABE_EN_EL_RENGLON = ("El análisis del PI {pi} no cabe en su renglón del R-18, porque cada salto de línea ocupa un renglón. "
                         "Acorte su causa o su acción.")
_CLAVES_DEL_BORRADOR = frozenset({"version", "indicadores"})
_CLAVES_DEL_INDICADOR = frozenset({"pi", "tipo", "causa", "accion", *mejora._LISTAS})
ESCRITURA = mejora.ESCRITURA
SOLO_LECTURA = mejora.SOLO_LECTURA
_TIPOS = (analisis_curso.OPORTUNIDAD_MEJORA, analisis_curso.BUENA_PRACTICA)

_CABECERA_DEL_BORRADOR = """
SELECT version, actualizado_en FROM abet.r18_borrador WHERE periodo_id = %s AND asignatura_id = %s
"""
_REGISTROS_DEL_BORRADOR = """
SELECT p.codigo AS pi, b.causa, b.accion, b.categorias_causa, b.categorias_accion
FROM abet.r18_borrador_pi b JOIN abet.pi p ON p.pi_id = b.pi_id
WHERE b.periodo_id = %s AND b.asignatura_id = %s
ORDER BY p.so_numero, p.numero
"""
_PRIMER_BORRADOR = """
INSERT INTO abet.r18_borrador (periodo_id, asignatura_id, version, actualizado_por) VALUES (%s, %s, 1, %s)
ON CONFLICT (periodo_id, asignatura_id) DO NOTHING RETURNING version, actualizado_en
"""
_SIGUIENTE_BORRADOR = """
UPDATE abet.r18_borrador SET version = version + 1, actualizado_en = now(), actualizado_por = %s
WHERE periodo_id = %s AND asignatura_id = %s AND version = %s RETURNING version, actualizado_en
"""
_GUARDAR_REGISTRO = """
INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, causa, accion, categorias_causa, categorias_accion)
VALUES (%s, %s, %s, %s, %s, CAST(%s AS text[]), CAST(%s AS text[]))
ON CONFLICT (periodo_id, asignatura_id, pi_id) DO UPDATE SET causa = EXCLUDED.causa, accion = EXCLUDED.accion,
    categorias_causa = EXCLUDED.categorias_causa, categorias_accion = EXCLUDED.categorias_accion
"""
_VACIAR_LOS_DEMAS = """
UPDATE abet.r18_borrador_pi SET causa = NULL, accion = NULL, categorias_causa = '{}', categorias_accion = '{}'
WHERE periodo_id = %s AND asignatura_id = %s AND NOT (pi_id = ANY(CAST(%s AS smallint[])))
"""
_BORRADOR_PARA_DECLARAR = """
SELECT version FROM abet.r18_borrador WHERE periodo_id = %s AND asignatura_id = %s FOR UPDATE
"""
# El plan de medición es por carrera, y el curso mide los PI del plan de la carrera de sus cargas, no los de otra carrera que comparta
# asignatura y periodo (corrección D7 del PR 129, como _PI_DEL_PLAN de abet_carga/analisis_curso.py).
_PI_DEL_PLAN = """
SELECT p.codigo AS pi, p.pi_id
FROM abet.plan_medicion pm JOIN abet.pi p ON p.pi_id = pm.pi_id
WHERE pm.periodo_id = %s AND pm.asignatura_id = %s AND pm.carrera_id = ANY(CAST(%s AS int[]))
"""

_CUERPO_DEL_BORRADOR = {"requestBody": {"required": True, "content": {"application/json": {"schema": {
    "type": "object", "required": ["version", "indicadores"], "additionalProperties": False,
    "properties": {"version": {"type": "integer", "minimum": 0}, "indicadores": {"type": "array", "items": {
        "type": "object", "required": ["pi"], "additionalProperties": False,
        "properties": {"pi": {"type": "string"}, "tipo": {"type": ["string", "null"]},
                       "causa": {"type": ["string", "null"], "maxLength": mejora.TOPE_DE_CARACTERES},
                       "accion": {"type": ["string", "null"], "maxLength": mejora.TOPE_DE_CARACTERES},
                       "categorias_causa": {"type": "array", "items": {"type": "string", "enum": list(categorias.CODIGOS)}},
                       "categorias_accion": {"type": "array", "items": {"type": "string", "enum": list(categorias.CODIGOS)}}}}}}}}}}}
_CUERPO_DE_LA_DECLARACION = mejora._CUERPO_DE_LA_DECLARACION


# Consulta, cuerpo y lecturas comunes

def _consulta(periodo: str | None, asignatura: str | None) -> JSONResponse | None:
    """El 422 de la consulta, o None si el periodo y la asignatura traen la forma esperada. Ninguno lee nada."""
    if periodo is None or not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if asignatura is None or not ASIGNATURA.fullmatch(asignatura):
        return error(422, ASIGNATURA_MAL_FORMADA)
    return None


def _pedido_de_borrador(cuerpo: Any) -> tuple[int, list[dict[str, Any]]]:
    """Versión e indicadores de un PUT, con la forma revisada y sin PI repetidos, todavía sin mirar el curso."""
    if not isinstance(cuerpo, dict):
        raise Rechazo(422, FORMA_INESPERADA)
    indicadores = cuerpo.get("indicadores")
    elementos = indicadores if isinstance(indicadores, list) else []
    if set(cuerpo) - _CLAVES_DEL_BORRADOR or any(
            isinstance(elemento, dict) and set(elemento) - _CLAVES_DEL_INDICADOR for elemento in elementos):
        raise Rechazo(422, mejora.CLAVES_AJENAS)
    version = mejora._version(cuerpo)
    if not isinstance(indicadores, list):
        raise Rechazo(422, FORMA_INESPERADA)
    for elemento in elementos:
        if (not isinstance(elemento, dict) or not isinstance(elemento.get("pi"), str)
                or not all(isinstance(elemento.get(clave), (str, type(None))) for clave in ("tipo", "causa", "accion"))
                or not all(clave not in elemento or mejora._es_lista_de_textos(elemento[clave]) for clave in mejora._LISTAS)):
            raise Rechazo(422, FORMA_INESPERADA)
    pis = [elemento["pi"] for elemento in elementos]
    if len(set(pis)) != len(pis):
        raise Rechazo(422, mejora.PI_REPETIDO)
    mejora._revisar_categorias(elementos)
    return version, elementos


def _filas(abierta: psycopg.Connection[Any], consulta: str, *parametros: object) -> list[dict[str, Any]]:
    with abierta.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(consulta, parametros).fetchall()


def _visibles(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str) -> list[tuple[int, str]]:
    """(seccion_id, número) de las secciones del curso que la cuenta ve, solo de permisos.secciones_visibles()."""
    return [(v.seccion_id, v.numero) for v in permisos.secciones_visibles(abierta, usuario_id, periodo)
            if v.asignatura == asignatura]


def _borrador(abierta: psycopg.Connection[Any], estado: EstadoDelCurso) -> dict[str, Any] | None:
    """El borrador con la forma de la ruta 14, o None si el curso no tiene. Trae un elemento por PI con calificados, con su tipo y sus dos listas."""
    [cabecera] = _filas(abierta, _CABECERA_DEL_BORRADOR, estado.periodo_id, estado.asignatura_id) or [None]
    if cabecera is None:
        return None
    textos = {f["pi"]: f for f in _filas(abierta, _REGISTROS_DEL_BORRADOR, estado.periodo_id, estado.asignatura_id)}
    return {"version": cabecera["version"], "actualizado_en": mejora._hora(cabecera["actualizado_en"]),
            "indicadores": [{"pi": i.pi, "tipo": i.tipo, "causa": textos.get(i.pi, {}).get("causa"),
                             "accion": textos.get(i.pi, {}).get("accion"),
                             **{clave: list(textos.get(i.pi, {}).get(clave, [])) for clave in mejora._LISTAS}}
                            for i in estado.indicadores]}


def _conteos(entradas: list[dict[str, Any]]) -> dict[str, dict[str, dict[str, int]]]:
    """Cuántas secciones marcaron cada categoría en la causa y en la acción, por el tipo que declararon (AD-352)."""
    conteos: dict[str, dict[str, dict[str, int]]] = {tipo: {"causa": {}, "accion": {}} for tipo in _TIPOS}
    for tipo in _TIPOS:
        for campo in ("causa", "accion"):
            cuenta = Counter(c for e in entradas if e["tipo"] == tipo for c in e[f"categorias_{campo}"])
            conteos[tipo][campo] = {codigo: cuenta[codigo] for codigo in categorias.CODIGOS if cuenta[codigo]}
    return conteos


def _indicador_de_la_respuesta(indicador: analisis_curso.IndicadorDelCurso,
                               declarado: list[dict[str, Any]]) -> dict[str, Any]:
    return {"pi": indicador.pi, "tipo": indicador.tipo, "calificados": indicador.calificados, "logrados": indicador.logrados,
            "logro_pct": resultados.cifra(indicador.logro), "meta_pct": resultados.cifra(indicador.meta),
            "semaforo": indicador.semaforo, "secciones": declarado, "conteos": _conteos(declarado)}


def _declaracion_de_la_respuesta(analisis: analisis_curso.AnalisisVigente | None) -> dict[str, Any] | None:
    """La declaración vigente con la forma de la ruta 29, sin nombre ni correo de quien declaró (BR-ACCESO-15)."""
    if analisis is None:
        return None
    return {"declarada_en": mejora._hora(analisis.declarada_en),
            "indicadores": [{"pi": i.pi, "tipo": i.tipo, "causa": i.causa, "accion": i.accion,
                             "categorias_causa": list(i.categorias_causa), "categorias_accion": list(i.categorias_accion)}
                            for i in analisis.indicadores]}


# Ruta 29

@router.get("/r18")
def leer_r18(
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    # Una sola instantánea de solo lectura para las secciones, las cifras, el borrador, la declaración y la vigencia.
    with abierta.transaction():
        abierta.execute(SOLO_LECTURA)
        visibles = _visibles(abierta, usuario.usuario_id, periodo, asignatura)
        if not visibles:
            return error(409, SIN_SECCIONES)
        estado = analisis_curso.estado_del_curso(abierta, periodo, asignatura, visibles)
        puede_escribir = permisos.puede_analizar_curso(abierta, usuario.usuario_id, periodo, asignatura)
        declarado = analisis_curso.declarado_por_seccion(abierta, estado)
        analisis = analisis_curso.analisis_vigente(abierta, estado)
        borrador = _borrador(abierta, estado) if puede_escribir and not estado.una_seccion else None
    return JSONResponse({
        "periodo": periodo, "asignatura": asignatura, "listo": estado.listo, "faltan": estado.faltan, "total": estado.total,
        "una_seccion": estado.una_seccion, "bloqueo": estado.bloqueo,
        "secciones": [{"numero": s.numero, "listo": s.motivo is None, "motivo": s.motivo} for s in estado.secciones],
        "indicadores": [_indicador_de_la_respuesta(i, declarado.get((i.so, i.pi), [])) for i in estado.indicadores],
        "categorias": categorias.como_json(), "borrador": borrador, "declaracion": _declaracion_de_la_respuesta(analisis),
        "desactualizada": analisis.desactualizada if analisis is not None else False,
        "puede_editar": puede_escribir and not estado.una_seccion and estado.listo,
        "tope_por_campo": mejora.TOPE_DE_CARACTERES})


# Rutas 30 y 31, con el alcance antes del cuerpo

def _revisar_el_curso(estado: EstadoDelCurso) -> None:
    """Rechazo 409 si el curso no se puede escribir, en el orden de 22.3: una sola sección, R-17 pendientes, reglas, carreras y tope."""
    if estado.una_seccion:
        raise Rechazo(409, UNA_SECCION)
    if estado.faltan:
        raise Rechazo(409, R17_PENDIENTES.format(listos=estado.total - estado.faltan, total=estado.total))
    if estado.bloqueo == analisis_curso.REGLAS_DISTINTAS:
        raise Rechazo(409, REGLAS_DISTINTAS)
    if estado.bloqueo == analisis_curso.CURSO_DE_VARIAS_CARRERAS:
        raise Rechazo(409, VARIAS_CARRERAS)
    if estado.bloqueo == analisis_curso.MAS_DE_44_SECCIONES:
        raise Rechazo(409, MAS_DE_44.format(total=estado.total))


def _estado_para_escribir(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str) -> EstadoDelCurso:
    """El estado del curso en la transacción de escritura, o Rechazo 409 si no se puede escribir."""
    visibles = _visibles(abierta, usuario_id, periodo, asignatura)
    if not visibles:
        raise Rechazo(409, SIN_SECCIONES)
    estado = analisis_curso.estado_del_curso(abierta, periodo, asignatura, visibles)
    _revisar_el_curso(estado)
    return estado


def _puede_escribir(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str) -> bool:
    return permisos.puede_analizar_curso(abierta, usuario_id, periodo, asignatura)


def _revisar_el_alcance(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str) -> None:
    """Rechazo 403 si la cuenta ya no escribe el curso, dentro de la transacción que escribe (corrección D1 del PR 129).

    El 403 de antes de leer el cuerpo (AD-23) puede quedar viejo si la coordinación de la cuenta cambia mientras la petición lee el
    cuerpo, y _visibles() deja pasar a una cuenta que todavía ve el curso por el plan de estudios de otra carrera. Por eso la
    escritura vuelve a preguntar con la misma puede_analizar_curso() antes de leer el estado del curso.
    """
    if not permisos.puede_analizar_curso(abierta, usuario_id, periodo, asignatura):
        raise Rechazo(403, permisos.SIN_ALCANCE_DEL_CURSO)


def _violacion(falla: psycopg.errors.CheckViolation) -> JSONResponse:
    """422 de un CHECK de V1_19 o V1_19_1, nunca un 500: el patrón de códigos, el texto en blanco, la coherencia del tipo y las listas de
    categorías (AD-353)."""
    restriccion = falla.diag.constraint_name or ""
    if restriccion.endswith("_sin_codigos"):
        return error(422, mejora.CON_CODIGOS)
    if restriccion == "ck_r18_borrador_pi_categorias":
        return error(422, mejora.CATEGORIA_AJENA)
    if restriccion in ("ck_r18_declaracion_pi_categorias", "ck_r18_declaracion_pi_clasificacion"):
        return error(422, mejora.SIN_CLASIFICAR)
    if restriccion == "ck_r18_declaracion_pi_texto":
        return error(422, mejora.INCOMPLETA)
    if restriccion == "ck_r18_declaracion_pi_coherencia":
        return error(422, mejora.TIPO_DEL_SEMAFORO)
    raise falla


@router.put("/r18/borrador", openapi_extra=_CUERPO_DEL_BORRADOR)
async def guardar_borrador(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if not await run_in_threadpool(permisos.puede_ver_avance, abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    if not await run_in_threadpool(_puede_escribir, abierta, usuario.usuario_id, periodo, asignatura):
        return error(403, permisos.SIN_ALCANCE_DEL_CURSO)
    try:
        version, elementos = _pedido_de_borrador(await mejora._cuerpo_json(request))
        return await run_in_threadpool(mejora._una_vez_mas, _guardar, abierta, usuario.usuario_id, periodo, asignatura,
                                       version, elementos)
    except Rechazo as rechazo:
        return rechazo.respuesta()


def _guardar(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str, version: int,
             elementos: list[dict[str, Any]]) -> Response:
    try:
        with abierta.transaction():
            abierta.execute(ESCRITURA)
            _revisar_el_alcance(abierta, usuario_id, periodo, asignatura)
            estado = _estado_para_escribir(abierta, usuario_id, periodo, asignatura)
            carreras = sorted({seccion.carrera_id for seccion in estado.secciones if seccion.carga_id is not None})
            plan = {f["pi"]: f["pi_id"] for f in _filas(abierta, _PI_DEL_PLAN, estado.periodo_id, estado.asignatura_id, carreras)}
            con_registro = {i.pi: i for i in estado.indicadores}
            for elemento in elementos:
                if elemento["pi"] not in plan:
                    raise Rechazo(422, FUERA_DEL_PLAN.format(pi=elemento["pi"]))
            for elemento in elementos:
                if elemento["pi"] not in con_registro:
                    raise Rechazo(422, SIN_DATO.format(pi=elemento["pi"]))
            if any(elemento.get("tipo") not in (None, con_registro[elemento["pi"]].tipo) for elemento in elementos):
                raise Rechazo(422, mejora.TIPO_DEL_SEMAFORO)
            textos = [(con_registro[e["pi"]].pi_id, mejora.normalizar(e.get("causa")), mejora.normalizar(e.get("accion")),
                       mejora._en_orden(e.get(mejora._LISTAS[0], [])), mejora._en_orden(e.get(mejora._LISTAS[1], [])))
                      for e in elementos]
            consulta, parametros = ((_PRIMER_BORRADOR, (estado.periodo_id, estado.asignatura_id, usuario_id)) if version == 0
                                    else (_SIGUIENTE_BORRADOR, (usuario_id, estado.periodo_id, estado.asignatura_id, version)))
            guardado = abierta.execute(consulta, parametros).fetchone()
            if guardado is None:
                raise Rechazo(409, mejora.OTRA_PESTANA, borrador=_borrador(abierta, estado))
            for pi_id, causa, accion, de_causa, de_accion in textos:
                abierta.execute(_GUARDAR_REGISTRO, (estado.periodo_id, estado.asignatura_id, pi_id, causa, accion, de_causa, de_accion))
            abierta.execute(_VACIAR_LOS_DEMAS, (estado.periodo_id, estado.asignatura_id, [registro[0] for registro in textos]))
    except psycopg.errors.CheckViolation as falla:
        # La segunda defensa de la base. El registro guarda solo el SQLSTATE y la restricción.
        registrar_falla("borrador_r18_rechazado", falla)
        return _violacion(falla)
    return JSONResponse({"version": guardado[0], "actualizado_en": mejora._hora(guardado[1])})


@router.post("/r18/declaracion", status_code=201, openapi_extra=_CUERPO_DE_LA_DECLARACION)
async def declarar_r18(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
) -> Response:
    if not await run_in_threadpool(permisos.puede_ver_avance, abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    if (rechazo := _consulta(periodo, asignatura)) is not None:
        return rechazo
    assert periodo is not None and asignatura is not None
    if not await run_in_threadpool(_puede_escribir, abierta, usuario.usuario_id, periodo, asignatura):
        return error(403, permisos.SIN_ALCANCE_DEL_CURSO)
    try:
        version = mejora._pedido_de_declaracion(await mejora._cuerpo_json(request))
        return await run_in_threadpool(mejora._una_vez_mas, _declarar, abierta, usuario.usuario_id, periodo, asignatura, version,
                                       ajustes_de(request).exigir_clasificacion)
    except Rechazo as rechazo:
        return rechazo.respuesta()


def _declarar(abierta: psycopg.Connection[Any], usuario_id: int, periodo: str, asignatura: str, version: int,
              exigir: bool = False) -> Response:
    try:
        with abierta.transaction():
            abierta.execute(ESCRITURA)
            _revisar_el_alcance(abierta, usuario_id, periodo, asignatura)
            # El bloqueo del borrador va primero: es la compuerta que serializa dos declaraciones y deja la foto en la misma
            # instantánea que el estado que se compara (AD-342).
            [ids] = _filas(abierta, "SELECT pe.periodo_id, a.asignatura_id FROM abet.periodo pe, abet.asignatura a"
                                    " WHERE pe.codigo = %s AND a.codigo = %s", periodo, asignatura)
            guardada = abierta.execute(_BORRADOR_PARA_DECLARAR, (ids["periodo_id"], ids["asignatura_id"])).fetchone()
            estado = _estado_para_escribir(abierta, usuario_id, periodo, asignatura)
            if guardada is None:
                raise Rechazo(422, mejora.INCOMPLETA)
            if guardada[0] != version:
                raise Rechazo(409, mejora.BORRADOR_CAMBIO, borrador=_borrador(abierta, estado))
            textos = {f["pi"]: f for f in _filas(abierta, _REGISTROS_DEL_BORRADOR, estado.periodo_id, estado.asignatura_id)}
            registros = [(i, textos.get(i.pi, {}).get("causa"), textos.get(i.pi, {}).get("accion")) for i in estado.indicadores]
            if any(mejora._en_blanco(causa) or mejora._en_blanco(accion) for _, causa, accion in registros):
                raise Rechazo(422, mejora.INCOMPLETA)
            # El 422 de la clasificación va después de los dos «Complete...», que el 409 de la versión separa, y antes de los 422 del
            # texto y de la cabida, como en la ruta 16 (K3).
            mejora._revisar_clasificacion([(i, textos.get(i.pi, {})) for i, _, _ in registros], exigir)
            for _, causa, accion in registros:
                mejora.normalizar(causa), mejora.normalizar(accion)
            # Cada PI tiene su renglón en los cuadros A y B y Excel corta sin avisar el que pasa de 409 puntos. Se mide el recuadro que
            # el libro escribe, con la función que el libro usa, como la ruta 16 con NO_CABE (corrección D3 del PR 129).
            for indicador, causa, accion in registros:
                recuadros = r17.componer_recuadros([(indicador.pi, indicador.tipo, causa, accion)])
                if not all(r18.cabe_en_el_renglon(recuadro) for recuadro in recuadros):
                    raise Rechazo(422, NO_CABE_EN_EL_RENGLON.format(pi=indicador.pi))
            _, declarada_en = analisis_curso.guardar_declaracion(
                abierta, estado, usuario_id, version, {i.pi: (causa, accion) for i, causa, accion in registros},
                {i.pi: tuple(textos.get(i.pi, {}).get(clave, []) for clave in mejora._LISTAS) for i, _, _ in registros})
    except psycopg.errors.CheckViolation as falla:
        registrar_falla("declaracion_r18_rechazada", falla)
        return _violacion(falla)
    return JSONResponse({"declarada_en": mejora._hora(declarada_en),
                         "indicadores": [{"pi": i.pi, "tipo": i.tipo, "causa": causa, "accion": accion,
                                          **{clave: list(textos.get(i.pi, {}).get(clave, [])) for clave in mejora._LISTAS}}
                                         for i, causa, accion in registros]}, status_code=201)
