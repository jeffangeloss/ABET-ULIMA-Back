"""GET /api/resumen-curso?periodo=2026-1&asignatura=5643, la ruta 20, GET /api/resumen-curso/cursos, la ruta 21 del contrato
(spec 009, US-91 y US-93, T021 y T022), y GET /api/resumen-curso/r17.zip?periodo=2026-1&asignatura=5643, la ruta 19 (spec 012,
US-109, T023).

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
   mensaje, también para un curso fuera del alcance o sin secciones, y nunca un .zip vacío. Las entradas, el nombre del .zip (en filename*, UTF-8) y el .zip en
   memoria los da abet_carga/r17_zip.py. Un .zip de más de TOPE_DEL_ZIP bytes responde 413, por debajo del tope del cuerpo de
   una respuesta de Vercel. Cada descarga entregada deja una línea en el registro abet.api con evento=descarga_r17, el
   usuario_id, el periodo, la asignatura y los números de las secciones incluidas y omitidas, sin correos, nombres ni
   códigos de estudiantes (FR-007). La ruta no escribe nada en la base. Con so (spec 024), el .zip trae además el R-18 del SO, y
   desde la enmienda del 2026-12-15 (J-196, FR-263 a FR-266) no sale sin él. Si la ruta 22 no entregaría ese R-18, la respuesta lleva
   su estado HTTP y su motivo detrás de NECESITA_EL_R18, con el código en X-ABET-R18 y sin línea en el registro, y un R-18 del SO
   vacío responde el 422 de SO_NO_MEDIDO. El orden es el 409 de ninguna sección lista, el rechazo del R-18 y el 413.
7. La ruta 22 (spec 022, BR-R18-01 a BR-R18-07) entrega en un libro de Excel el R-18 oficial del curso, con el mismo guardián y el
   mismo orden 401, 403 y 422 que la ruta 20. Las secciones salen solo de app/permisos.secciones_visibles() filtradas por la
   asignatura, y el estado, la vigencia y el análisis salen de abet_carga/analisis_curso.py, la misma función que la ruta 29. Después
   van los 409 de un curso sin secciones a su cargo, de varias carreras, de reglas distintas, de R-17 pendientes, de análisis sin
   declarar y de análisis desactualizado, y los 422 de más de 44 secciones y de más de seis PI. Nunca entrega un libro incompleto.
   abet_carga.r18.armar() arma el libro en una sola transacción REPEATABLE READ de lectura y escritura, y desde la spec 025 (FR-303) la
   ruta escribe en ella la fila de abet.descarga con la declaración vigente del análisis y el SO pedido, antes de responder 200, y responde
   500 sin libro si el INSERT falla. Un 409 o un 422 no dejan fila. La ruta 19 sigue en READ ONLY y no escribe. Cada descarga entregada
   deja una línea WARNING con evento=descarga_r18, el usuario_id, el periodo, la asignatura, las secciones incluidas y omitidas y
   analisis=curso, sin correos, nombres ni textos.
"""

from __future__ import annotations

import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

import psycopg
from fastapi import APIRouter, Depends, Request, Response
from fastapi.responses import JSONResponse

from abet_carga import analisis_curso, avance, descargas, r17, r17_zip, r18, resultados, rubrica
from abet_carga.constancia import HORA_DE_LIMA
from app import permisos, sesion
from app.configuracion import (
    ASIGNATURA,
    ASIGNATURA_MAL_FORMADA,
    PERIODO,
    PERIODO_MAL_FORMADO,
    REGISTRO,
    SO,
    SO_MAL_FORMADO,
    ajustes_de,
    conexion,
    error,
)
from app.rutas import analisis_curso as analisis_del_curso

# BR-ACCESO-10. El router exige la sesión, así que ninguna ruta suya responde sin ella aunque la olvide.
router = APIRouter(dependencies=[Depends(sesion.usuario_actual)])

_SOLO_LECTURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
# La ruta 22 anota su fila en abet.descarga en la misma transacción (spec 025, FR-303 y AD-483), así que no es de solo lectura.
_ESCRITURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ"
# Ruta 19 (spec 012). El tope de FR-006 va por debajo de los 4,5 MB que Vercel admite como cuerpo de una respuesta, y las
# pruebas lo bajan para no armar 130 secciones. Los dos mensajes son propuestas de la sección 18.2 del contrato.
ZIP = "application/zip"
TOPE_DEL_ZIP = 4_000_000
SIN_R17_LISTO = "Ninguna sección del curso tiene R-17 listo en el periodo."
# Ruta 22 (spec 022). Los textos de sección, carreras, reglas, R-17 pendientes y tope de secciones son los de la ruta 29, que vive en
# app/rutas/analisis_curso.py. Los otros tres son propuestas que pasan por specs/020-textos-sin-ia/textos.md.
XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
SIN_DECLARAR = "Falta declarar el análisis del curso. Declárelo en la página del R-18 antes de descargar."
DESACTUALIZADO = "El análisis del curso quedó desactualizado. Declárelo de nuevo antes de descargar el R-18."
MAS_DE_SEIS_PI = "El curso mide {total} PI y el R-18 admite hasta 6."
ZIP_DEMASIADO_GRANDE = ("El .zip del curso supera el tamaño que el servidor puede entregar. "
                        "Descargue los R-17 de cada sección en Cargas.")
# Spec 024 (FR-226, FR-228, FR-242, FR-248). Los textos nuevos son propuestas que pasan por specs/020-textos-sin-ia/textos.md.
SO_NO_MEDIDO = "El curso no mide el SO {so} en el periodo."
ZIP_DEL_SO_DEMASIADO_GRANDE = ("El .zip del SO {so} supera el tamaño que el servidor puede entregar. "
                               "Descargue los R-17 de cada sección en Cargas.")
R18_INCLUIDO = "INCLUIDO"
CABECERA_R18 = "X-ABET-R18"
# Enmienda del 2026-12-15 (FR-263, AD-408). Va antes del motivo de la ruta 22, que no se reescribe. Pasa por specs/020-textos-sin-ia/textos.md.
NECESITA_EL_R18 = "El .zip del SO {so} necesita el R-18 del curso. "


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


def _so_pedido(so: str | None) -> int | None:
    """El SO pedido como número, o None si no vino. Con una forma que no es de 1 a 20 lanza ValueError (FR-225, AD-394)."""
    if so is None:
        return None
    if not SO.fullmatch(so):
        raise ValueError(so)
    return int(so)


@router.get("/resumen-curso/r17.zip", response_class=Response, responses={200: {"content": {ZIP: {}}}})
def r17_del_curso(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
    so: str | None = None,
) -> Response:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    periodo = ajustes_de(request).periodo_vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if asignatura is None or not ASIGNATURA.fullmatch(asignatura):
        return error(422, ASIGNATURA_MAL_FORMADA)
    try:
        numero_so = _so_pedido(so)
    except ValueError:
        return error(422, SO_MAL_FORMADO)
    incluidas: list[r17_zip.R17DeSeccion] = []
    omitidas: list[str] = []
    extras: list[tuple[str, bytes]] = []
    sin_r18: JSONResponse | None = None
    with tempfile.TemporaryDirectory(prefix="abet_r17_zip_") as carpeta, abierta.transaction():
        abierta.execute(_SOLO_LECTURA)
        visibles = [v for v in permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
                    if v.asignatura == asignatura]
        # Con secciones visibles y un SO que el curso no mide, un 422 propio sin armar nada. Sin secciones, el 409 de hoy (AD-395).
        if numero_so is not None and visibles and numero_so not in avance.sos_por_asignatura(abierta, periodo, [asignatura])[asignatura]:
            return error(422, SO_NO_MEDIDO.format(so=numero_so))
        etapas = avance.etapas(abierta, [v.seccion_id for v in visibles])
        for visible in visibles:
            carga_id = etapas[visible.seccion_id].carga_id
            if carga_id is None:
                omitidas.append(visible.numero)
                continue
            try:
                ruta = r17.generar(abierta, carga_id, Path(carpeta), so=numero_so)
            except r17.R17NoDisponible:
                # Las razones de disponibilidad() (BR-R17-16), que FR-002 nombra como DeclaracionPendiente y
                # SeccionSuperaPlantilla. Una carga PUBLICADA sin PI da CargaNoPublicada, y la ruta 17 la llama
                # SIN_CARGA_PUBLICADA y no la lista como R-17 listo, así que el .zip tampoco la trae. Con so, una carga sin
                # PI de ese SO (SoNoMedido) queda fuera igual y se anota entre las omitidas (FR-241).
                omitidas.append(visible.numero)
                continue
            incluidas.append(r17_zip.R17DeSeccion(visible.periodo, visible.asignatura, visible.asignatura_nombre,
                                                  visible.numero, ruta.name, ruta.read_bytes()))
        if incluidas and numero_so is not None:
            # El R-18 y la rúbrica salen de la misma instantánea, con todas las secciones visibles del curso y no solo con las
            # que entran al .zip (FR-247, AD-399).
            extras, sin_r18 = _entregables_del_so(abierta, periodo, asignatura, numero_so,
                                                  [(v.seccion_id, v.numero) for v in visibles])
    # El mismo mensaje para un curso fuera del alcance, sin secciones o sin ningún R-17 listo (FR-003), antes que el R-18 (FR-264).
    if not incluidas:
        return error(409, SIN_R17_LISTO)
    # Enmienda del 2026-12-15 (J-196, FR-263 y FR-265). El .zip del SO nunca sale sin su R-18, y un rechazo no deja línea (FR-266).
    if sin_r18 is not None:
        return sin_r18
    contenido = r17_zip.armar_zip([*incluidas, *extras])
    if len(contenido) > TOPE_DEL_ZIP:
        return error(413, ZIP_DEMASIADO_GRANDE if numero_so is None else ZIP_DEL_SO_DEMASIADO_GRANDE.format(so=numero_so))
    _registrar(usuario.usuario_id, periodo, asignatura, [r.seccion for r in incluidas], omitidas,
               None if numero_so is None else (numero_so, R18_INCLUIDO))
    # filename queda en ASCII como respaldo, y filename* trae el nombre del curso en UTF-8 (RFC 5987), porque Starlette
    # escribe las cabeceras en latin-1 y una letra fuera de latin-1 daría un 500 (J-193, AD-390).
    nombre = r17_zip.nombre_del_zip(incluidas[0].codigo_asignatura, incluidas[0].nombre_asignatura, numero_so)
    sufijo = "" if numero_so is None else f"_SO{numero_so}"
    cabeceras = {
        "Content-Disposition": (f'attachment; filename="R017_{asignatura}_{periodo}{sufijo}.zip"; '
                                f"filename*=UTF-8''{quote(nombre, safe='')}"),
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    }
    if numero_so is not None:
        cabeceras[CABECERA_R18] = R18_INCLUIDO
    return Response(contenido, media_type=ZIP, headers=cabeceras)


def _rechazo_del_zip(so: int, codigo: str, estado_http: int, motivo: str) -> JSONResponse:
    """El rechazo de la ruta 19 con so cuando la ruta 22 no entregaría el R-18 (FR-263, AD-408 y AD-409).

    Lleva el estado HTTP de la ruta 22 para ese código, el motivo de la ruta 22 sin reescribirlo después de NECESITA_EL_R18, y el código
    en X-ABET-R18, para que P7 elija su camino sin leer el texto.
    """
    respuesta = error(estado_http, NECESITA_EL_R18.format(so=so) + motivo)
    respuesta.headers[CABECERA_R18] = codigo
    return respuesta


def _entregables_del_so(abierta: psycopg.Connection[Any], periodo: str, asignatura: str, so: int,
                        visibles: list[tuple[int, str]]) -> tuple[list[tuple[str, bytes]], JSONResponse | None]:
    """Las entradas del .zip del SO que no son R-17 (el R-18, la rúbrica y los avisos), o el rechazo si el R-18 no sale (US-313, US-315).

    El R-18 entra solo si la ruta 22 lo entregaría, con las mismas guardias sobre el curso entero y en el mismo orden. Desde la
    enmienda del 2026-12-15 (J-196, «No, es necesario declarar»), si no lo entregaría, el .zip no sale y la función devuelve la
    respuesta del rechazo (FR-263), o el 422 del SO no medido si el R-18 del SO quedaría vacío, como la ruta 22 (FR-265). Corre dentro
    de la transacción de la ruta 19, así que lee la misma instantánea que los R-17.
    """
    estado = analisis_curso.estado_del_curso(abierta, periodo, asignatura, visibles)
    if (rechazo := _codigo_de_rechazo(estado)) is not None:
        return [], _rechazo_del_zip(so, *rechazo)
    analisis = analisis_curso.analisis_vigente(abierta, estado)
    if analisis is None:
        return [], _rechazo_del_zip(so, "SIN_DECLARAR", 409, SIN_DECLARAR)
    if analisis.desactualizada:
        return [], _rechazo_del_zip(so, "DESACTUALIZADO", 409, DESACTUALIZADO)
    del_estado, del_analisis = analisis_curso.del_so(estado, analisis, so)
    if not del_estado.cifras.plan:
        return [], error(422, SO_NO_MEDIDO.format(so=so))
    libro = r18.armar(abierta, del_estado, del_analisis, so=so)
    extras: list[tuple[str, bytes]] = [(r17_zip.ruta_en_carpeta(r17_zip.CARPETA_R18, libro.nombre), libro.contenido)]
    libro_rubrica = rubrica.armar(abierta, periodo, asignatura, so)
    if libro_rubrica is None:
        extras.append(r17_zip.leame_de_rubricas())
    else:
        extras.append((r17_zip.ruta_en_carpeta(r17_zip.CARPETA_RUBRICAS, rubrica.nombre_del_archivo(asignatura, periodo, so)),
                       libro_rubrica))
    extras.extend(r17_zip.avisos())
    return extras, None


@router.get("/resumen-curso/r18.xlsx", response_class=Response, responses={200: {"content": {XLSX: {}}}})
def r18_del_curso(
    request: Request,
    periodo: str | None = None,
    asignatura: str | None = None,
    usuario: sesion.Usuario = Depends(sesion.usuario_actual),
    abierta: psycopg.Connection[Any] = Depends(conexion),
    so: str | None = None,
) -> Response:
    if not permisos.puede_ver_avance(abierta, usuario.usuario_id):
        return error(403, permisos.SOLO_COORDINACION)
    periodo = ajustes_de(request).periodo_vigente if periodo is None else periodo
    if not PERIODO.fullmatch(periodo):
        return error(422, PERIODO_MAL_FORMADO)
    if asignatura is None or not ASIGNATURA.fullmatch(asignatura):
        return error(422, ASIGNATURA_MAL_FORMADA)
    try:
        numero_so = _so_pedido(so)
    except ValueError:
        return error(422, SO_MAL_FORMADO)
    with abierta.transaction():
        abierta.execute(_ESCRITURA)
        visibles = [(v.seccion_id, v.numero) for v in permisos.secciones_visibles(abierta, usuario.usuario_id, periodo)
                    if v.asignatura == asignatura]
        # El mismo texto para un curso fuera del alcance y para uno sin secciones (J-106).
        if not visibles:
            return error(409, analisis_del_curso.SIN_SECCIONES)
        if numero_so is not None and numero_so not in avance.sos_por_asignatura(abierta, periodo, [asignatura])[asignatura]:
            return error(422, SO_NO_MEDIDO.format(so=numero_so))
        estado = analisis_curso.estado_del_curso(abierta, periodo, asignatura, visibles)
        if (rechazo := _codigo_de_rechazo(estado)) is not None:
            return error(rechazo[1], rechazo[2])
        # La misma función de vigencia que la ruta 29 (AD-341), así que el botón y la ruta no se contradicen.
        analisis = analisis_curso.analisis_vigente(abierta, estado)
        if analisis is None:
            return error(409, SIN_DECLARAR)
        if analisis.desactualizada:
            return error(409, DESACTUALIZADO)
        # Las guardias miran el curso entero (FR-244), y recién ahora se queda con los PI del SO.
        if numero_so is not None:
            estado, analisis = analisis_curso.del_so(estado, analisis, numero_so)
            # El SO puede venir solo de otra carrera del plan, y entonces ningún PI de las cargas lo mide: sin libro, nunca un 500.
            if not estado.cifras.plan:
                return error(422, SO_NO_MEDIDO.format(so=numero_so))
        libro = r18.armar(abierta, estado, analisis, so=numero_so)
        # La declaración vigente que usó el libro, en la misma instantánea, y la fila antes de responder (FR-303).
        descargas.registrar_r18(abierta, usuario.usuario_id, analisis.declaracion_id, numero_so)
    _registrar_r18(usuario.usuario_id, periodo, asignatura, libro.incluidas, libro.omitidas, numero_so)
    cabeceras = {
        "Content-Disposition": f'attachment; filename="{libro.nombre}"',
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(libro.contenido, media_type=XLSX, headers=cabeceras)


def _codigo_de_rechazo(estado: analisis_curso.EstadoDelCurso) -> tuple[str, int, str] | None:
    """(código, estado HTTP, mensaje) de un curso que no puede dar libro, en el orden de la spec 022: carreras, reglas, R-17
    pendientes y topes (AD-351). El código es el que la ruta 19 con so pone en X-ABET-R18 (FR-248)."""
    if estado.bloqueo == analisis_curso.CURSO_DE_VARIAS_CARRERAS:
        return "VARIAS_CARRERAS", 409, analisis_del_curso.VARIAS_CARRERAS
    if estado.bloqueo == analisis_curso.REGLAS_DISTINTAS:
        return "REGLAS_DISTINTAS", 409, analisis_del_curso.REGLAS_DISTINTAS
    # Un R-17 pendiente manda sobre el análisis sin declarar y sobre el desactualizado, y sobre los topes del libro.
    if estado.faltan:
        return ("R17_PENDIENTES", 409,
                analisis_del_curso.R17_PENDIENTES.format(listos=estado.total - estado.faltan, total=estado.total))
    if estado.total > r18.TOPE_DE_SECCIONES:
        return "MAS_DE_44", 422, analisis_del_curso.MAS_DE_44.format(total=estado.total)
    if len(estado.cifras.plan) > r18.TOPE_DE_PI:
        return "MAS_DE_SEIS_PI", 422, MAS_DE_SEIS_PI.format(total=len(estado.cifras.plan))
    return None


def _registrar_r18(usuario_id: int, periodo: str, asignatura: str, incluidas: list[str], omitidas: list[str],
                   so: int | None = None) -> None:
    """Línea de la descarga con el identificador de la cuenta y los números de sección, y con so= si se pidió (FR-251)."""
    sufijo = "" if so is None else f" so={so}"
    REGISTRO.warning(f"evento=descarga_r18 hora={datetime.now(HORA_DE_LIMA).isoformat()} usuario_id={usuario_id}"
                     f" periodo={periodo} asignatura={asignatura}{sufijo} incluidas={','.join(incluidas) or '-'}"
                     f" omitidas={','.join(omitidas) or '-'} analisis=curso")


def _registrar(usuario_id: int, periodo: str, asignatura: str, incluidas: list[str], omitidas: list[str],
               del_so: tuple[int, str] | None = None) -> None:
    """Línea de FR-007 con solo identificadores de la cuenta y números de sección, sin correos ni nombres de personas.

    Sale con el nivel WARNING, como las demás líneas con evento de abet.api, porque sin una configuración del registro solo
    ese nivel y los mayores llegan a los registros de Vercel, y una línea INFO de la descarga se perdería.

    Con so (del_so = (so, valor de X-ABET-R18)), la línea suma so= después de la asignatura y r18= al final (FR-251).
    """
    con_so = "" if del_so is None else f" so={del_so[0]}"
    r18 = "" if del_so is None else f" r18={del_so[1]}"
    REGISTRO.warning(f"evento=descarga_r17 hora={datetime.now(HORA_DE_LIMA).isoformat()} usuario_id={usuario_id}"
                     f" periodo={periodo} asignatura={asignatura}{con_so} incluidas={','.join(incluidas) or '-'}"
                     f" omitidas={','.join(omitidas) or '-'}{r18}")
