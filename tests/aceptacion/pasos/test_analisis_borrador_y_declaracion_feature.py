"""Pasos de analisis_borrador_y_declaracion.feature (US-263 a US-265 de la spec 022, T333, T331 y T334), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la API o con una consulta a la base de la copia del escenario,
y los esperados están escritos a mano desde el .feature, nunca calculados con abet_carga/analisis_curso.py. Los cuerpos de las
rutas 30 y 31 se arman aquí a mano y se envían por HTTP con el rol de la aplicación, y lo que cambia el dueño de la base (soltar
un CHECK, borrar una fila, una declaración del R-17) lo hace su propia conexión. Los datos son inventados (cursos 999001 y 999002,
estudiantes desde 99200000 y cuentas de example.invalid) y los arma tests/cargas_de_prueba.mundo_022().

Los pasos que repiten los otros dos .feature de la 022 (la ruta 29, los campos de su respuesta y los Antecedentes de las tres
secciones con el R-17 completo) viven en tests/aceptacion/pasos/conftest.py.
"""

from __future__ import annotations

import io
import json
import logging
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from typing import Any

import openpyxl
import psycopg
from psycopg.conninfo import make_conninfo
from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/analisis_borrador_y_declaracion.feature"
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
COORD = "coordinacion.curso@example.invalid"
APLICACION = "abet_prueba_022_borrador"
TABLAS = ("r18_borrador", "r18_borrador_pi", "r18_declaracion", "r18_declaracion_pi", "r18_declaracion_seccion")
TIPOS = {"1.1": "BUENA_PRACTICA", "2.1": "OPORTUNIDAD_MEJORA"}
DETAIL_CODIGOS = ("La declaración no puede llevar códigos ni correos. Describa las causas y las acciones sin datos de "
                  "estudiantes.")
RUTAS = {"la ruta 30": ("PUT", A.RUTA_30), "la ruta 31": ("POST", A.RUTA_31)}
RUTA_22 = "/api/resumen-curso/r18.xlsx"
# Enmienda del 2026-12-11 (K2 a K4). Las categorías de cada PI del borrador clasificado, en el orden del catálogo. El PI 1.1 es buena
# práctica y el 2.1 oportunidad de mejora, y los dos llevan las dos listas llenas.
CLASIFICADO = {"1.1": (["METODOLOGIA"], ["CONTENIDO", "METODOLOGIA"]), "2.1": (["ALUMNOS"], ["METODOLOGIA"])}
CODIGOS_DE_CATEGORIA = ("CONTENIDO", "METODOLOGIA", "ALUMNOS", "ARTICULACION_CURRICULAR", "OTRA", "alumnos")


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "La coordinación guarda el primer borrador con la versión 0")
def test_primer_borrador() -> None:
    """US-263, escenario 1."""


@scenario(FEATURE, "El guardado siguiente sube la versión y vacía el PI que ya no viaja")
def test_guardado_siguiente() -> None:
    """US-263, escenario 2."""


@scenario(FEATURE, "La coordinación del curso lee su borrador en la ruta 29")
def test_la_coordinacion_lee_su_borrador() -> None:
    """US-263, escenario 3, enmendado por J-191 (2026-12-15)."""


@scenario(FEATURE, "La coordinación de la carrera de las cargas no recibe el borrador del curso")
def test_la_carrera_no_recibe_el_borrador() -> None:
    """US-265, J-191 (2026-12-15)."""


@scenario(FEATURE, "Un guardado con una versión vieja responde 409 con el borrador vigente")
def test_version_vieja() -> None:
    """US-263, escenario 4."""


@scenario(FEATURE, "Dos guardados simultáneos con la misma versión terminan en un 200 y un 409")
def test_dos_guardados_a_la_vez() -> None:
    """US-263, escenario 5."""


@scenario(FEATURE, "Un código de estudiante o un correo en el texto se rechaza con 422")
def test_codigo_o_correo_en_el_texto() -> None:
    """US-263, escenario 6, con dos casos."""


@scenario(FEATURE, "El tope de 800 caracteres vale por campo y se mide después de normalizar")
def test_tope_de_800_caracteres() -> None:
    """US-263, escenario 7, con tres casos."""


@scenario(FEATURE, "El texto se guarda en NFC y con saltos de línea \\n")
def test_texto_en_nfc() -> None:
    """US-263, escenario 8."""


@scenario(FEATURE, "El tipo del cuerpo tiene que ser el que fija la meta del curso")
def test_tipo_del_cuerpo() -> None:
    """US-263, escenario 9."""


@scenario(FEATURE, "Un indicador ajeno al plan o sin calificados no entra al borrador")
def test_indicador_ajeno_o_sin_calificados() -> None:
    """US-263, escenario 10, con dos casos."""


@scenario(FEATURE, "Un cuerpo con claves que la ruta no admite o un PI repetido responde 422")
def test_cuerpo_con_claves_ajenas() -> None:
    """US-263, escenario 11, con cuatro casos."""


@scenario(FEATURE, "Con un R-17 pendiente, reglas distintas o cargas de varias carreras la coordinación no guarda borrador")
def test_borrador_con_el_curso_bloqueado() -> None:
    """US-263, escenario 12, con tres casos."""


@scenario(FEATURE, "Un pedido sin periodo o con una consulta mal formada no escribe en ningún periodo")
def test_consulta_mal_formada() -> None:
    """US-263, escenario 13, con dos casos."""


@scenario(FEATURE, "Una restricción de la base que la ruta deja pasar sale como 422 y no como 500")
def test_restriccion_de_la_base_en_el_borrador() -> None:
    """US-263, escenario 14."""


@scenario(FEATURE, "La coordinación declara el análisis completo del curso")
def test_declara_el_analisis() -> None:
    """US-264, escenario 1."""


@scenario(FEATURE, "Declarar guarda la foto de las tres secciones y de sus R-17 vigentes")
def test_declarar_guarda_la_foto() -> None:
    """US-264, escenario 2."""


@scenario(FEATURE, "Un indicador sin causa o sin acción no se declara")
def test_indicador_sin_causa_o_accion() -> None:
    """US-264, escenario 3, con cinco casos."""


@scenario(FEATURE, "Una versión distinta de la del borrador responde 409 con el borrador vigente")
def test_declarar_con_otra_version() -> None:
    """US-264, escenario 4."""


@scenario(FEATURE, "Una declaración nueva reemplaza a la anterior y no la borra")
def test_declaracion_nueva_reemplaza_a_la_anterior() -> None:
    """US-264, escenario 5."""


@scenario(FEATURE, "La ruta 31 responde 409 mientras el curso no esté listo")
def test_declarar_con_el_curso_bloqueado() -> None:
    """US-264, escenario 6, con tres casos."""


@scenario(FEATURE, "Con seis PI y 800 caracteres por campo la declaración cabe en el R-18 oficial")
def test_seis_pi_con_800_caracteres() -> None:
    """US-264, escenario 7."""


@scenario(FEATURE, "Un PI sin calificados en el curso no lleva fila en la declaración")
def test_pi_sin_calificados_sin_fila() -> None:
    """US-264, escenario 8."""


@scenario(FEATURE, "La respuesta no trae el nombre ni el correo de quien declaró")
def test_sin_nombre_ni_correo() -> None:
    """US-264, escenario 9, con dos casos."""


@scenario(FEATURE, "Una declaración que la API deja pasar y el CHECK rechaza sale como 422 con un registro sin datos")
def test_restriccion_de_la_base_en_la_declaracion() -> None:
    """US-264, escenario 10."""


@scenario(FEATURE, "La coordinación del curso guarda el borrador y declara")
def test_la_coordinacion_con_alcance_escribe() -> None:
    """US-265, escenario 1, con cuatro casos."""


@scenario(FEATURE, "El profesor recibe 403 aunque su cuerpo no sea JSON")
def test_el_profesor_recibe_403() -> None:
    """US-265, escenario 2, con dos casos."""


@scenario(FEATURE, "Una coordinación sin el curso en su alcance recibe 403 antes de leer el cuerpo")
def test_sin_alcance_recibe_403() -> None:
    """US-265, escenario 3, con dos casos."""


@scenario(FEATURE, "La coordinación de una carrera no firma el análisis del curso, aunque sea la carrera de sus cargas")
def test_otra_carrera_no_firma() -> None:
    """US-265, escenario 4, con dos casos."""


@scenario(FEATURE, "La coordinación de una carrera ve el curso en la ruta 29 y no lo edita")
def test_otra_carrera_lee_y_no_edita() -> None:
    """US-265, escenario 5."""


@scenario(FEATURE, "Sin sesión las rutas del análisis del curso responden 401")
def test_sin_sesion() -> None:
    """US-265, escenario 6, con dos casos."""


# Correcciones del PR 129 (2026-12-11).

@scenario(FEATURE, "Un indicador que solo mide otra carrera no pertenece a este curso")
def test_indicador_de_otra_carrera() -> None:
    """US-263, corrección D7."""


@scenario(FEATURE, "Una versión vieja manda sobre un campo en blanco del borrador")
def test_version_vieja_manda_sobre_el_blanco() -> None:
    """US-264, corrección D8."""


@scenario(FEATURE, "Un guardado que confirma mientras la declaración espera deja un 409 y no un 500")
def test_guardado_que_confirma_mientras_se_declara() -> None:
    """US-264, corrección D9."""


@scenario(FEATURE, "Un análisis que no cabe en su renglón del R-18 no se declara")
def test_analisis_que_no_cabe_en_su_renglon() -> None:
    """US-264, corrección D3, con cuatro casos."""


@scenario(FEATURE, "Un análisis de 27 líneas con el rótulo cabe en su renglón y el libro lo muestra entero")
def test_analisis_de_27_lineas_cabe() -> None:
    """US-264, corrección D3."""


@scenario(FEATURE, "La coordinación que pierde el curso mientras la ruta lee el cuerpo recibe 403 y no escribe nada")
def test_pierde_el_curso_mientras_lee_el_cuerpo() -> None:
    """US-265, corrección D1, con dos casos."""


@scenario(FEATURE, "La coordinación guarda las categorías de la causa y de la acción y la ruta 29 las devuelve")
def test_guarda_las_categorias() -> None:
    """US-263, enmienda del 2026-12-11."""


@scenario(FEATURE, "Las categorías se guardan en el orden del catálogo aunque lleguen desordenadas")
def test_categorias_en_orden_del_catalogo() -> None:
    """US-263, enmienda del 2026-12-11."""


@scenario(FEATURE, "El borrador del curso admite una sola lista llena y un PI sin categorías")
def test_borrador_con_una_sola_lista() -> None:
    """US-263, enmienda del 2026-12-11."""


@scenario(FEATURE, "El guardado siguiente vacía las categorías del PI que ya no viaja y las de un PI sin la clave")
def test_guardado_siguiente_vacia_las_categorias() -> None:
    """US-263, enmienda del 2026-12-11."""


@scenario(FEATURE, "Una lista inválida se rechaza con 422, sin repetir el valor y sin cambiar nada en el análisis del curso")
def test_lista_invalida() -> None:
    """US-263, enmienda del 2026-12-11, con seis casos."""


@scenario(FEATURE, "La validación de las categorías va antes del 409 de un R-17 pendiente")
def test_validacion_antes_del_409() -> None:
    """US-263, enmienda del 2026-12-11."""


@scenario(FEATURE, "Una categoría que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 en el análisis del curso")
def test_categoria_rechazada_por_el_check() -> None:
    """US-263, enmienda del 2026-12-11."""


@scenario(FEATURE, "Con la exigencia encendida, declarar con un PI sin clasificar responde 422 en el análisis del curso")
def test_exigencia_encendida_sin_clasificar() -> None:
    """US-264, enmienda del 2026-12-11, con dos casos."""


@scenario(FEATURE, "Con la exigencia encendida, la declaración guarda las categorías de cada PI, también en una buena práctica en el análisis del curso")
def test_exigencia_encendida_guarda_las_categorias() -> None:
    """US-264, enmienda del 2026-12-11."""


@scenario(FEATURE, "Con la exigencia apagada, declarar sin categorías se admite y deja las listas vacías en el análisis del curso")
def test_exigencia_apagada_sin_categorias() -> None:
    """US-264, enmienda del 2026-12-11."""


@scenario(FEATURE, "Con la exigencia apagada, un PI con una sola lista llena responde el mismo 422 en el análisis del curso")
def test_exigencia_apagada_una_sola_lista() -> None:
    """US-264, enmienda del 2026-12-11."""


@scenario(FEATURE, "El 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida en el análisis del curso")
def test_orden_de_los_422() -> None:
    """US-264, enmienda del 2026-12-11, con tres casos."""


@scenario(FEATURE, "Una declaración a medias que la API deja pasar y el CHECK rechaza sale como 422 y no como 500 en el análisis del curso")
def test_declaracion_a_medias_rechazada_por_el_check() -> None:
    """US-264, enmienda del 2026-12-11."""


@scenario(FEATURE, "La ruta 29 trae las categorías del borrador y de la declaración, y reclasificar el borrador no desactualiza la declaración")
def test_la_ruta_29_trae_las_categorias() -> None:
    """US-264, enmienda del 2026-12-11."""


@scenario(FEATURE, "En un curso de una sección la ruta 29 trae las categorías que el profesor declaró en su R-17")
def test_un_curso_de_una_seccion_trae_las_categorias_del_profesor() -> None:
    """US-264, enmienda del 2026-12-11, con dos casos."""


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def _mundo(ctx: Escenario, pis: tuple[str, ...] = ("1.1", "2.1")) -> dict[str, Any]:
    return C.mundo_de(ctx, pis)


def _asignatura(ctx: Escenario, codigo: str = "999001") -> int:
    return _mundo(ctx)["asignatura"][codigo]


def _indicador(pi: str, causa: str | None = None, accion: str | None = None, tipo: str | None = None, **extra: Any) -> dict[str, Any]:
    """Un elemento de «indicadores» del cuerpo de la ruta 30, con los textos del borrador completo si no se dan otros."""
    causa_base, accion_base = C.TEXTOS_BORRADOR_022.get(pi, (f"Causa del PI {pi}", f"Acción del PI {pi}"))
    return {"pi": pi, "tipo": tipo or TIPOS[pi], "causa": causa if causa is not None else causa_base,
            "accion": accion if accion is not None else accion_base, **extra}


def _completo() -> list[dict[str, Any]]:
    return [_indicador("1.1"), _indicador("2.1")]


def _version_guardada(ctx: Escenario, asignatura: str = "999001") -> int:
    """Versión del borrador del curso, 0 si no tiene."""
    filas = ctx.filas("SELECT version FROM abet.r18_borrador WHERE asignatura_id = %s", _asignatura(ctx, asignatura))
    return filas[0][0] if filas else 0


def _tablas(ctx: Escenario) -> dict[str, list[str]]:
    """Cada fila de las cinco tablas del análisis del curso como texto, para comparar antes y después de una petición."""
    return {t: sorted(f[0] for f in ctx.filas(f"SELECT x::text FROM abet.{t} x")) for t in TABLAS}


def _pedir(ctx: Escenario, correo: str | None, ruta: str, *, cuerpo: Any = A.SIN_CUERPO, texto: str | None = None,
           periodo: Any = "2026-2", asignatura: Any = "999001") -> Any:
    """Envía la ruta 30 o 31 con la cuenta dada, o con la de la sesión última, y guarda la respuesta y el estado previo."""
    correo = correo or ctx.extras["con_sesion"]
    ctx.extras["con_sesion"] = correo
    ctx.extras["tablas_antes"] = _tablas(ctx)
    metodo, camino = RUTAS[ruta]
    ctx.respuesta = A.pedir_r18(ctx.sesion(correo), metodo, camino, periodo=periodo, asignatura=asignatura, cuerpo=cuerpo,
                                texto=texto)
    return ctx.respuesta


def _consulta(tramo: str) -> tuple[Any, Any]:
    """(periodo, asignatura) de «con periodo "2026-2" y asignatura "999001"», «solo asignatura …» o «… y sin asignatura»."""
    if tramo.startswith("solo asignatura"):
        return A.SIN_CLAVE, re.search(r'"([^"]*)"', tramo)[1]
    if tramo.endswith("y sin asignatura"):
        return re.search(r'"([^"]*)"', tramo)[1], A.SIN_CLAVE
    periodo, asignatura = re.findall(r'"([^"]*)"', tramo)
    return periodo, asignatura


def _cuerpo_de_la_ruta_30(ctx: Escenario, resto: str) -> Any:
    """El cuerpo que dice la frase de un «envía la ruta 30 con …», tal como el .feature la escribe."""
    version = 0
    if (m := re.search(r"versión (?P<v>[0-9]+)", resto)):
        version = int(m["v"])
    elif "una versión y un cuerpo válidos" in resto:
        version = _version_guardada(ctx)
    pi_unico = re.search(r"el PI (?P<pi>[0-9.]+) con tipo (?P<tipo>[A-Z_]+)(?:, causa y acción)?$", resto)
    if (m := re.search(r"el PI (?P<pi>[0-9.]+) con categorias_causa (?P<c>.+) y categorias_accion (?P<a>.+)$", resto)):
        indicadores = [_indicador(m["pi"], categorias_causa=json.loads(m["c"]), categorias_accion=json.loads(m["a"]))]
    elif "los textos del borrador completo" in resto:
        indicadores = _completo()
    elif "solo el PI 1.1 con su causa y su acción" in resto or resto.endswith("y el PI 1.1") or "una versión y un cuerpo válidos" in resto:
        indicadores = [_indicador("1.1")]
    elif "un texto distinto en la causa del PI 2.1" in resto:
        indicadores = [_indicador("2.1", causa="Otra causa del PI 2.1, distinta de la guardada en la versión vigente.")]
    elif (m := re.search(r"la (?P<campo>causa|acción) «(?P<texto>[^»]+)» en el PI 2\.1$", resto)):
        indicadores = [_indicador("2.1", **{"causa" if m["campo"] == "causa" else "accion": m["texto"]})]
    elif (m := re.search(r"un texto (?P<cual>de 800 caracteres|de 801 caracteres|con un carácter de control) como causa del PI 2\.1", resto)):
        texto = {"de 800 caracteres": "a" * 800, "de 801 caracteres": "a" * 801,
                 "con un carácter de control": "Texto con un carácter\x07 de control"}[m["cual"]]
        indicadores = [_indicador("2.1", causa=texto)]
    elif "con la o seguida del acento combinado U+0301" in resto:
        indicadores = [_indicador("2.1", causa="Evaluación sin criterio\r\n")]
    elif pi_unico:
        indicadores = [_indicador(pi_unico["pi"], tipo=pi_unico["tipo"])]
    elif "el PI 2.1 con una clave estado" in resto:
        indicadores = [_indicador("2.1", estado="ABIERTO")]
    elif "el PI 2.1 dos veces" in resto:
        indicadores = [_indicador("2.1"), _indicador("2.1")]
    elif "una clave carga_id en la raíz del cuerpo" in resto:
        return {"version": 0, "carga_id": 1, "indicadores": [_indicador("2.1")]}
    else:
        raise AssertionError(f"el arnés no conoce el cuerpo «{resto}»")
    return {"version": version, "indicadores": indicadores}


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r"que (?P<estado>la 903 de 999001 tiene su carga 503 sin declaración vigente del R-17, y las otras tienen R-17 completo"
                  r"|la 903 tiene su carga 503 sin declaración vigente, y la 901 y la 902 tienen R-17 completo"
                  r"|las tres secciones tienen R-17 completo y la carga 502 usa una meta de 75,0 %"
                  r"|las tres tienen R-17 completo y la carga 502 usa un nivel esperado de 2"
                  r"|las tres secciones tienen R-17 completo y la 902 tiene una carga PUBLICADA de IND"
                  r"|las tres tienen R-17 completo y la 902 tiene una carga PUBLICADA de IND)"))
def _el_curso_no_esta_listo(ctx: Escenario, estado: str) -> None:
    mundo = _mundo(ctx)
    d = ctx.api.dueno
    if "sin declaración vigente" in estado:
        C.quitar_declaracion_r17_022(d, mundo, 703)
    elif "IND" in estado:
        C.sembrar_industrial_022(d, mundo)
        C.pasar_seccion_a_industrial_022(d, mundo, "902", 582, 782)
    else:
        meta, nivel = (0.75, 3) if "meta" in estado else (0.70, 2)
        C.conjunto_con_022(d, "R-PRUEBA-022-DISTINTO", meta=meta, nivel=nivel)
        d.execute("UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas"
                  " WHERE version = 'R-PRUEBA-022-DISTINTO') WHERE carga_id = %s", (mundo["carga"][502],))


@given("que el plan de 999001 mide seis PI con calificados en las tres secciones, todas con el R-17 completo")
def _seis_pi(ctx: Escenario) -> None:
    mundo = _mundo(ctx, ("1.1", "1.2", "1.3", "2.1", "2.2", "3.1"))
    assert ctx.uno("SELECT count(*) FROM abet.plan_medicion WHERE asignatura_id = %s", mundo["asignatura"]["999001"]) == 6
    assert ctx.uno("SELECT count(DISTINCT pi_id) FROM abet.medicion WHERE estado_evidencia = 'CALIFICADO' AND carga_id = ANY(%s)",
                   [mundo["carga"][r] for r in (501, 502, 503)]) == 6


@given("que el borrador completo trae 800 caracteres en la causa y en la acción de cada uno de los seis PI")
def _borrador_de_800(ctx: Escenario) -> None:
    textos = {pi: (f"{pi} " + "c" * 796, f"{pi} " + "a" * 796) for pi in ("1.1", "1.2", "1.3", "2.1", "2.2", "3.1")}
    assert all(len(causa) == 800 and len(accion) == 800 for causa, accion in textos.values())
    mundo = _mundo(ctx)
    C.guardar_borrador_022(ctx.api.dueno, mundo, 1, textos)
    ctx.extras["textos_de_800"] = textos


@given(parsers.re(r'que "(?P<correo>profesor\.901@example\.invalid)" tiene la sesión iniciada con rol "PROFESOR" y dicta la 901 de 999001'))
def _profesor_que_dicta(ctx: Escenario, correo: str) -> None:
    mundo = _mundo(ctx)
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("PROFESOR", True)]
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE usuario_id = %s AND seccion_id = %s",
                   mundo["usuario"][correo], mundo["seccion"][("999001", "901")]) == 1
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given("que el borrador trae causa y acción solo del PI 1.1")
def _borrador_solo_con_el_pi_1_1(ctx: Escenario) -> None:
    C.guardar_borrador_022(ctx.api.dueno, _mundo(ctx), 1, {"1.1": C.TEXTOS_BORRADOR_022["1.1"]})


@given(parsers.re(r'que "(?P<correo>direccion\.ind@example\.invalid|direccion\.amb@example\.invalid)" tiene una fila de carrera '
                  r'(?P<carrera>IND|AMB), y las cargas de 999001 en 2026-2 son de AMB'))
def _direccion_de_carrera(ctx: Escenario, correo: str, carrera: str) -> None:
    """direccion.ind recibe aquí su fila de IND. direccion.amb ya trae la de AMB en los datos de la 022 (cargas_de_prueba.py)."""
    mundo = _mundo(ctx)
    if carrera == "IND":
        C.alcanzar_con_industrial_022(ctx.api.dueno, mundo)
    assert ctx.filas("SELECT c.codigo FROM acceso.coordinacion_alcance ca JOIN abet.carrera c USING (carrera_id)"
                     " WHERE ca.usuario_id = %s", mundo["usuario"][correo]) == [(carrera,)]
    assert ctx.filas("SELECT DISTINCT ca.codigo FROM abet.carga c JOIN abet.carrera ca USING (carrera_id) JOIN abet.seccion s USING (seccion_id)"
                     " WHERE s.asignatura_id = %s", mundo["asignatura"]["999001"]) == [("AMB",)]
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given(parsers.re(r'que "(?P<correo>[^"]+)" declara el análisis completo de 999001 en 2026-2'))
def _declara_el_analisis_completo(ctx: Escenario, correo: str) -> None:
    mundo = _mundo(ctx)
    C.guardar_borrador_022(ctx.api.dueno, mundo, 1, correo=correo)
    ctx.extras["con_sesion"] = correo
    respuesta = A.pedir_r18(ctx.sesion(correo), "POST", A.RUTA_31, cuerpo={"version": 1})
    assert respuesta.status_code == 201, respuesta.text
    ctx.extras["respuesta_31"] = respuesta


@given(parsers.re(r"que 999001 tiene la declaración 1 del análisis del curso con la causa del PI 2\.1 «(?P<causa>[^»]+)»"))
def _declaracion_1(ctx: Escenario, causa: str) -> None:
    mundo = _mundo(ctx)
    assert causa == C.TEXTOS_BORRADOR_022["2.1"][0]
    C.guardar_borrador_022(ctx.api.dueno, mundo, 1)
    C.declarar_curso_022(ctx.api.dueno, mundo, [("901", 501, 701), ("902", 502, 702), ("903", 503, 703)], version=1)
    ctx.extras["declaracion_1"] = ctx.filas("SELECT d::text FROM abet.r18_declaracion_pi d ORDER BY pi_id")
    ctx.extras["con_sesion"] = COORD


@given(parsers.re(r"que el dueño de la base soltó ck_r18_borrador_pi_sin_codigos y dejó en el borrador la causa «Falta del alumno 99000001», "
                  r"y la revisión de códigos de la API está desactivada en la prueba"))
def _suelta_el_check_del_borrador(ctx: Escenario) -> None:
    from app.rutas import mejora

    mundo = _mundo(ctx)
    ctx.api.dueno.execute("ALTER TABLE abet.r18_borrador_pi DROP CONSTRAINT ck_r18_borrador_pi_sin_codigos")
    C.guardar_borrador_022(ctx.api.dueno, mundo, 1, {"1.1": C.TEXTOS_BORRADOR_022["1.1"],
                                                    "2.1": ("Falta del alumno 99000001", C.TEXTOS_BORRADOR_022["2.1"][1])})
    ctx.request.getfixturevalue("monkeypatch").setattr(mejora, "CODIGO_O_CORREO", re.compile(r"(?!x)x"))
    ctx.request.getfixturevalue("caplog").set_level(logging.ERROR, logger="abet.api")


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r'(?:"(?P<correo>[^"]+)" )?envía (?P<ruta>la ruta 30) con (?P<tramo>periodo "[^"]*" y asignatura "[^"]*", )?'
                 r'(?P<resto>(?:versión|los textos|solo|el PI|una clave|el texto|la causa|la acción|un texto).*)'))
def _envia_la_ruta_30(ctx: Escenario, correo: str | None, ruta: str, tramo: str | None, resto: str) -> None:
    periodo, asignatura = ("2026-2", "999001")
    if tramo:
        periodo, asignatura = re.findall(r'"([^"]*)"', tramo)
    resto = resto.strip()
    if resto == "el texto «no es json»":
        _pedir(ctx, correo, ruta, texto="no es json", periodo=periodo, asignatura=asignatura)
        return
    _pedir(ctx, correo, ruta, cuerpo=_cuerpo_de_la_ruta_30(ctx, resto), periodo=periodo, asignatura=asignatura)


@when(parsers.re(r'(?:"(?P<correo>[^"]+)" )?envía (?P<ruta>la ruta 30) con (?P<tramo>solo asignatura "[^"]*"|periodo "[^"]*" y sin asignatura) y '
                 r'versión 0 con los textos del borrador completo'))
def _envia_la_ruta_30_mal_formada(ctx: Escenario, correo: str | None, ruta: str, tramo: str) -> None:
    periodo, asignatura = _consulta(tramo)
    _pedir(ctx, correo, ruta, cuerpo={"version": 0, "indicadores": _completo()}, periodo=periodo, asignatura=asignatura)


@when(parsers.re(r'"(?P<correo>[^"]+)" envía (?P<ruta>la ruta 30|la ruta 31) con periodo "(?P<periodo>[^"]*)", asignatura '
                 r'"(?P<asignatura>[^"]*)" y versión (?P<version>[0-9]+)'))
def _envia_con_periodo_y_asignatura(ctx: Escenario, correo: str, ruta: str, periodo: str, asignatura: str, version: str) -> None:
    _pedir(ctx, correo, ruta, cuerpo={"version": int(version)}, periodo=periodo, asignatura=asignatura)


@when(parsers.re(r'"(?P<correo>[^"]+)" (?:envía la ruta 31|declara con la ruta 31) con (?:la )?(?P<cual>versión vigente|versión [0-9]+)'))
def _declara_con_la_version(ctx: Escenario, correo: str, cual: str) -> None:
    version = max(_version_guardada(ctx), 1) if cual == "versión vigente" else int(cual.split()[1])
    _pedir(ctx, correo, "la ruta 31", cuerpo={"version": version})


@when(parsers.re(r'"(?P<correo>[^"]+)" declara con la ruta 31 y (?:versión|la versión) (?P<version>[0-9]+)'))
def _declara_con_versión(ctx: Escenario, correo: str, version: str) -> None:
    _pedir(ctx, correo, "la ruta 31", cuerpo={"version": int(version)})


@when(parsers.re(r'"(?P<correo>[^"]+)" declara con la ruta 31'))
def _declara_sin_version(ctx: Escenario, correo: str) -> None:
    _pedir(ctx, correo, "la ruta 31", cuerpo={"version": max(_version_guardada(ctx), 1)})


@when(parsers.re(r"envía (?P<ruta>la ruta 30|la ruta 31) con el cuerpo «no es json»"))
def _envia_sin_json(ctx: Escenario, ruta: str) -> None:
    _pedir(ctx, None, ruta, texto="no es json")


@when(parsers.re(r"envía (?P<ruta>la ruta 30|la ruta 31) para 999001 en 2026-2 con el cuerpo «no es json»"))
def _envia_sin_json_para_999001(ctx: Escenario, ruta: str) -> None:
    _pedir(ctx, None, ruta, texto="no es json")


@when(parsers.re(r"envía (?P<ruta>la ruta 30|la ruta 31) para 999001 en 2026-2 con una versión y un cuerpo válidos"))
def _envia_valido(ctx: Escenario, ruta: str) -> None:
    version = _version_guardada(ctx)
    cuerpo = {"version": version, "indicadores": [_indicador("1.1")]} if ruta == "la ruta 30" else {"version": version}
    _pedir(ctx, None, ruta, cuerpo=cuerpo)


@when(parsers.re(r"la coordinación cambia la acción del PI 2\.1 en el borrador y declara de nuevo con la ruta 31"))
def _cambia_la_accion_y_declara(ctx: Escenario) -> None:
    cuerpo = {"version": 1, "indicadores": [_indicador("1.1"), _indicador("2.1", accion="Entregar la rúbrica común antes del primer informe.")]}
    guardado = _pedir(ctx, COORD, "la ruta 30", cuerpo=cuerpo)
    assert guardado.status_code == 200, guardado.text
    _pedir(ctx, COORD, "la ruta 31", cuerpo={"version": guardado.json()["version"]})
    ctx.extras["accion_nueva"] = "Entregar la rúbrica común antes del primer informe."


@when(parsers.re(r"una petición sin cookie de sesión pide (?P<ruta>la ruta 30|la ruta 31) con periodo \"2026-2\" y asignatura \"999001\""))
def _pide_sin_cookie(ctx: Escenario, ruta: str) -> None:
    _mundo(ctx)
    consultas: list[str] = []
    # Las lecturas de la ruta pasan por cursor.execute (_filas) y por Connection.execute; el espía vigila las dos, porque Connection.execute
    # abre un cursor aparte y no pasa por Cursor.execute en todas las versiones (revisión del 2026-12-10).
    original_execute = psycopg.Connection.execute
    original_cursor = psycopg.Cursor.execute

    def espia(self: Any, consulta: Any, *argumentos: Any, **opciones: Any) -> Any:
        consultas.append(str(consulta))
        return original_execute(self, consulta, *argumentos, **opciones)

    def espia_del_cursor(self: Any, consulta: Any, *argumentos: Any, **opciones: Any) -> Any:
        consultas.append(str(consulta))
        return original_cursor(self, consulta, *argumentos, **opciones)

    monkeypatch = ctx.request.getfixturevalue("monkeypatch")
    monkeypatch.setattr(psycopg.Connection, "execute", espia)
    monkeypatch.setattr(psycopg.Cursor, "execute", espia_del_cursor)
    metodo, camino = RUTAS[ruta]
    ctx.respuesta = A.pedir_r18(ctx.api.cliente(), metodo, camino, cuerpo={"version": 0, "indicadores": []})
    ctx.extras["consultas_de_la_api"] = consultas


@when(parsers.re(r"dos peticiones de la ruta 30 con versión 1 llegan a la vez"))
def _dos_guardados_a_la_vez(ctx: Escenario) -> None:
    """Dos pestañas de la coordinación del curso esperan el mismo bloqueo del borrador, que un control suelta cuando ambas lo esperan.

    Desde J-191 (2026-12-15) solo la coordinación del curso escribe, así que las dos peticiones son dos sesiones de la misma cuenta.
    """
    api, mundo = ctx.api, _mundo(ctx)
    opciones = f"-c lock_timeout=30s -c application_name={APLICACION}"
    ajustes = replace(api.ajustes, database_url=make_conninfo(api.ajustes.database_url, options=opciones))
    clientes = []
    for correo in (COORD, COORD):
        cliente = api.cliente(ajustes)
        acceso = cliente.post("/api/sesion", json={"correo": correo, "contrasena": api.claves.get(correo) or api.asignar(correo)})
        assert acceso.status_code == 200
        clientes.append(cliente)
    ctx.extras["tablas_antes"] = _tablas(ctx)
    cuerpos = [{"version": 1, "indicadores": [_indicador("1.1", causa=f"Texto de la pestaña {i} para el PI 1.1")]} for i in (1, 2)]
    with psycopg.connect(api.base.conexion, autocommit=False) as control, ThreadPoolExecutor(max_workers=2) as hilos:
        control.execute("SELECT 1 FROM abet.r18_borrador WHERE asignatura_id = %s FOR UPDATE", (mundo["asignatura"]["999001"],))
        futuros = [hilos.submit(A.pedir_r18, cliente, "PUT", A.RUTA_30, asignatura="999001", cuerpo=cuerpo)
                   for cliente, cuerpo in zip(clientes, cuerpos, strict=True)]
        limite = time.monotonic() + 30
        # pg_stat_activity no deja ver las sesiones de otro rol, así que se cuentan los pid con un bloqueo sin conceder.
        while control.execute("SELECT count(DISTINCT pid) FROM pg_locks WHERE NOT granted").fetchone()[0] < 2:
            assert time.monotonic() < limite, "las dos peticiones no llegaron al bloqueo"
            time.sleep(0.05)
        control.commit()
        ctx.extras["respuestas"] = [futuro.result(timeout=60) for futuro in futuros]


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, la respuesta
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"la respuesta es 200 con versión (?P<version>[0-9]+)(?P<hora> y actualizado_en en hora de Lima)?"))
def _responde_200_con_version(ctx: Escenario, version: str, hora: str | None) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    cuerpo = ctx.respuesta.json()
    assert set(cuerpo) == {"version", "actualizado_en"} and cuerpo["version"] == int(version)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?-05:00", cuerpo["actualizado_en"]), cuerpo


@then(parsers.re(r"la respuesta es 201 con declarada_en en hora de Lima y los indicadores 1\.1 y 2\.1 con su tipo, su causa, su acción y las dos listas de categorías vacías"))
def _responde_201_con_los_indicadores(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    cuerpo = ctx.respuesta.json()
    assert set(cuerpo) == {"declarada_en", "indicadores"}
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?-05:00", cuerpo["declarada_en"]), cuerpo
    assert cuerpo["indicadores"] == [
        {"pi": "1.1", "tipo": "BUENA_PRACTICA", "causa": C.TEXTOS_BORRADOR_022["1.1"][0], "accion": C.TEXTOS_BORRADOR_022["1.1"][1],
         "categorias_causa": [], "categorias_accion": []},
        {"pi": "2.1", "tipo": "OPORTUNIDAD_MEJORA", "causa": C.TEXTOS_BORRADOR_022["2.1"][0], "accion": C.TEXTOS_BORRADOR_022["2.1"][1],
         "categorias_causa": [], "categorias_accion": []}]


@then("la respuesta es 201 con seis indicadores")
def _responde_201_con_seis(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    assert [i["pi"] for i in ctx.respuesta.json()["indicadores"]] == ["1.1", "1.2", "1.3", "2.1", "2.2", "3.1"]
    assert all(len(i["causa"]) == 800 and len(i["accion"]) == 800 for i in ctx.respuesta.json()["indicadores"])


@then("la ruta no responde 422 de cabida, porque cada PI tiene su propio renglón en los cuadros A y B (cambio de diseño 6)")
def _sin_422_de_cabida(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code != 422, ctx.respuesta.text


@then("la respuesta es 201 con un solo indicador, el PI 1.1")
def _responde_201_con_uno(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    assert [i["pi"] for i in ctx.respuesta.json()["indicadores"]] == ["1.1"]


@then(parsers.re(r"la respuesta trae el borrador de la versión (?P<version>[0-9]+)"))
def _trae_el_borrador_vigente(ctx: Escenario, version: str) -> None:
    borrador = ctx.respuesta.json()["borrador"]
    assert borrador["version"] == int(version)
    assert sorted(i["pi"] for i in borrador["indicadores"]) == ["1.1", "2.1"]


@then(parsers.re(r"una responde 200 con versión 2 y la otra responde 409 con el detail «(?P<detail>[^»]+)»"))
def _una_200_y_una_409(ctx: Escenario, detail: str) -> None:
    respuestas = ctx.extras["respuestas"]
    assert sorted(r.status_code for r in respuestas) == [200, 409], [r.text for r in respuestas]
    [buena] = [r for r in respuestas if r.status_code == 200]
    [mala] = [r for r in respuestas if r.status_code == 409]
    assert buena.json()["version"] == 2 and mala.json()["detail"] == detail
    assert ctx.uno("SELECT version FROM abet.r18_borrador WHERE asignatura_id = %s", _asignatura(ctx)) == 2


@then("ninguna responde 500")
def _ninguna_responde_500(ctx: Escenario) -> None:
    assert all(r.status_code < 500 for r in ctx.extras["respuestas"])


@then(parsers.re(r"borrador trae la versión 1 y los textos guardados en los PI 1\.1 y 2\.1, con sus listas de categorías vacías"))
def _borrador_con_los_textos(ctx: Escenario) -> None:
    borrador = ctx.respuesta.json()["borrador"]
    assert borrador["version"] == 1
    # El tipo del PI (el que fija la meta, FR-148) llega también en el borrador: el Front lo declara obligatorio (hallazgo de la revisión del 2026-12-10).
    assert borrador["indicadores"] == [
        {"pi": "1.1", "tipo": "BUENA_PRACTICA", "causa": C.TEXTOS_BORRADOR_022["1.1"][0], "accion": C.TEXTOS_BORRADOR_022["1.1"][1],
         "categorias_causa": [], "categorias_accion": []},
        {"pi": "2.1", "tipo": "OPORTUNIDAD_MEJORA", "causa": C.TEXTOS_BORRADOR_022["2.1"][0], "accion": C.TEXTOS_BORRADOR_022["2.1"][1],
         "categorias_causa": [], "categorias_accion": []}]


@then("declaracion trae declarada_en y los indicadores, sin el nombre de la cuenta y sin su correo")
def _declaracion_sin_nombre_ni_correo(ctx: Escenario) -> None:
    declaracion = ctx.respuesta.json()["declaracion"]
    assert set(declaracion) == {"declarada_en", "indicadores"}
    assert all(set(i) == {"pi", "tipo", "causa", "accion", "categorias_causa", "categorias_accion"} for i in declaracion["indicadores"])
    assert "@" not in ctx.respuesta.text and "example.invalid" not in ctx.respuesta.text


@then("la respuesta de la ruta 31 tampoco los trae")
def _la_ruta_31_sin_nombre_ni_correo(ctx: Escenario) -> None:
    texto = ctx.extras["respuesta_31"].text
    assert "@" not in texto and "example.invalid" not in texto
    assert set(ctx.extras["respuesta_31"].json()) == {"declarada_en", "indicadores"}


@then("la API no lee ninguna fila de abet.r18_borrador")
def _no_lee_el_borrador(ctx: Escenario) -> None:
    leidas = [c for c in ctx.extras["consultas_de_la_api"] if "r18_" in c]
    assert leidas == [], leidas


# ---------------------------------------------------------------------------------------------------------------------
# Entonces, la base
# ---------------------------------------------------------------------------------------------------------------------

@then("abet.r18_borrador trae una fila de 999001 en 2026-2 con versión 1 y actualizado_por igual al usuario_id de la cuenta")
def _una_fila_de_borrador(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    assert ctx.filas("SELECT p.codigo, b.version, b.actualizado_por FROM abet.r18_borrador b JOIN abet.periodo p USING (periodo_id)"
                     " WHERE b.asignatura_id = %s", mundo["asignatura"]["999001"]) == [
        ("2026-2", 1, mundo["usuario"][ctx.extras["con_sesion"]])]


@then("abet.r18_borrador_pi trae dos filas, la del PI 1.1 y la del PI 2.1, con sus textos")
def _dos_filas_de_borrador_pi(ctx: Escenario) -> None:
    assert ctx.filas("SELECT p.codigo, b.causa, b.accion FROM abet.r18_borrador_pi b JOIN abet.pi p USING (pi_id)"
                     " WHERE b.asignatura_id = %s ORDER BY p.codigo", _asignatura(ctx)) == [
        ("1.1", *C.TEXTOS_BORRADOR_022["1.1"]), ("2.1", *C.TEXTOS_BORRADOR_022["2.1"])]


@then("la fila del PI 2.1 de abet.r18_borrador_pi queda con causa y acción nulas")
def _el_pi_2_1_queda_vacio(ctx: Escenario) -> None:
    assert ctx.filas("SELECT b.causa, b.accion FROM abet.r18_borrador_pi b JOIN abet.pi p USING (pi_id)"
                     " WHERE b.asignatura_id = %s AND p.codigo = '2.1'", _asignatura(ctx)) == [(None, None)]


@then(parsers.re(r"(?P<tablas>abet\.r18_borrador_pi|abet\.r18_borrador) no cambia"))
def _no_cambia(ctx: Escenario, tablas: str) -> None:
    assert _tablas(ctx)[tablas.split(".")[1]] == ctx.extras["tablas_antes"][tablas.split(".")[1]]


@then("abet.r18_borrador y abet.r18_declaracion no cambian")
def _borrador_y_declaracion_no_cambian(ctx: Escenario) -> None:
    ahora = _tablas(ctx)
    assert {t: ahora[t] for t in TABLAS} == ctx.extras["tablas_antes"]


@then(parsers.re(r"(?P<tabla>abet\.r18_borrador|abet\.r18_declaracion) no trae filas de 999001(?P<periodos> en ningún periodo)?"))
def _sin_filas_de_999001(ctx: Escenario, tabla: str, periodos: str | None) -> None:
    assert ctx.uno(f"SELECT count(*) FROM {tabla} WHERE asignatura_id = %s", _asignatura(ctx)) == 0


@then("abet.r18_borrador y abet.r18_declaracion no traen filas de 999001")
def _ninguna_fila_de_999001(ctx: Escenario) -> None:
    asignatura = _asignatura(ctx)
    assert [ctx.uno(f"SELECT count(*) FROM abet.{t} WHERE asignatura_id = %s", asignatura) for t in ("r18_borrador", "r18_declaracion")] == [0, 0]


@then("abet.r18_borrador_pi guarda la causa con la «ó» como un solo carácter (NFC) y con el salto \\n")
def _guarda_en_nfc(ctx: Escenario) -> None:
    [(causa,)] = ctx.filas("SELECT b.causa FROM abet.r18_borrador_pi b JOIN abet.pi p USING (pi_id) WHERE b.asignatura_id = %s"
                           " AND p.codigo = '2.1'", _asignatura(ctx))
    assert causa == "Evaluación sin criterio\n"
    assert "́" not in causa and "\r" not in causa


@then("la longitud guardada cuenta esa «ó» como un carácter")
def _la_longitud_cuenta_una_o(ctx: Escenario) -> None:
    assert ctx.uno("SELECT char_length(b.causa) FROM abet.r18_borrador_pi b JOIN abet.pi p USING (pi_id) WHERE b.asignatura_id = %s"
                   " AND p.codigo = '2.1'", _asignatura(ctx)) == 24


@then(parsers.re(r"el registro de abet\.api trae una línea ERROR con evento=(?P<evento>[a-z_0-9]+), sqlstate=23514 y restriccion=(?P<restriccion>[a-z_0-9]+)"))
def _registro_con_la_falla(ctx: Escenario, evento: str, restriccion: str) -> None:
    caplog = ctx.request.getfixturevalue("caplog")
    lineas = [r.getMessage() for r in caplog.records if r.name == "abet.api" and r.levelno == logging.ERROR]
    assert any(f"evento={evento}" in l and "sqlstate=23514" in l and f"restriccion={restriccion}" in l for l in lineas), lineas


@then("ninguna línea del registro trae «99000001» ni el texto de la causa")
def _registro_sin_datos(ctx: Escenario) -> None:
    caplog = ctx.request.getfixturevalue("caplog")
    assert "99000001" not in caplog.text and "Falta del alumno" not in caplog.text


@then("abet.r18_declaracion trae una fila de 999001 con version_borrador 3 y declarada_por igual al usuario_id de la cuenta")
def _una_declaracion(ctx: Escenario) -> None:
    assert ctx.filas("SELECT version_borrador, declarada_por FROM abet.r18_declaracion WHERE asignatura_id = %s", _asignatura(ctx)) == [
        (3, _mundo(ctx)["usuario"][ctx.extras["con_sesion"]])]


@then(parsers.re(r"(?:abet\.r18_declaracion_pi )?(?:trae|conserva) el PI (?P<pi>[0-9.]+) con tipo (?P<tipo>[A-Z_]+), logro_pct (?P<logro>[0-9.]+), "
                 r"meta_pct (?P<meta>[0-9.]+) y semáforo (?P<semaforo>[A-Z]+)"))
def _fila_del_pi(ctx: Escenario, pi: str, tipo: str, logro: str, meta: str, semaforo: str) -> None:
    [declaracion] = [f[0] for f in ctx.filas("SELECT declaracion_id FROM abet.r18_declaracion WHERE asignatura_id = %s", _asignatura(ctx))]
    assert ctx.filas("SELECT d.tipo, d.logro_pct, d.meta_pct, d.semaforo FROM abet.r18_declaracion_pi d JOIN abet.pi p USING (pi_id)"
                     " WHERE d.declaracion_id = %s AND p.codigo = %s", declaracion, pi) == [(tipo, float(logro), float(meta), semaforo)]


@then("abet.r18_declaracion_pi trae una fila de esa declaración y ninguna del PI 2.1")
def _una_fila_y_ninguna_del_2_1(ctx: Escenario) -> None:
    [declaracion] = [f[0] for f in ctx.filas("SELECT declaracion_id FROM abet.r18_declaracion WHERE asignatura_id = %s", _asignatura(ctx))]
    assert ctx.filas("SELECT p.codigo FROM abet.r18_declaracion_pi d JOIN abet.pi p USING (pi_id) WHERE d.declaracion_id = %s",
                     declaracion) == [("1.1",)]


@then("abet.r18_declaracion_seccion trae 3 filas de esa declaración")
def _tres_filas_de_seccion(ctx: Escenario) -> None:
    [declaracion] = [f[0] for f in ctx.filas("SELECT declaracion_id FROM abet.r18_declaracion WHERE asignatura_id = %s", _asignatura(ctx))]
    assert ctx.uno("SELECT count(*) FROM abet.r18_declaracion_seccion WHERE declaracion_id = %s", declaracion) == 3


@then("las filas son la 901 con la carga 501 y la declaración 701, la 902 con la carga 502 y la declaración 702, y la 903 con la carga 503 y la declaración 703")
def _las_filas_de_la_foto(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    assert ctx.filas("SELECT s.numero, d.carga_id, d.mejora_declaracion_id FROM abet.r18_declaracion_seccion d"
                     " JOIN abet.seccion s USING (seccion_id) WHERE d.asignatura_id = %s ORDER BY s.numero", _asignatura(ctx)) == [
        ("901", mundo["carga"][501], mundo["r17"][701]), ("902", mundo["carga"][502], mundo["r17"][702]),
        ("903", mundo["carga"][503], mundo["r17"][703])]


@then("cada fila trae la carrera AMB de su carga")
def _cada_fila_con_amb(ctx: Escenario) -> None:
    assert ctx.filas("SELECT DISTINCT ca.codigo FROM abet.r18_declaracion_seccion d JOIN abet.carrera ca USING (carrera_id)"
                     " WHERE d.asignatura_id = %s", _asignatura(ctx)) == [("AMB",)]


@then("abet.r18_declaracion trae 2 filas de 999001 y la vigente es la de mayor declaracion_id")
def _dos_declaraciones(ctx: Escenario) -> None:
    ids = [f[0] for f in ctx.filas("SELECT declaracion_id FROM abet.r18_declaracion WHERE asignatura_id = %s ORDER BY declaracion_id",
                                   _asignatura(ctx))]
    assert len(ids) == 2
    ctx.extras["ids_de_declaraciones"] = ids


@then("abet.r18_declaracion_pi conserva las dos filas de la declaración 1 sin cambios")
def _la_declaracion_1_sigue_igual(ctx: Escenario) -> None:
    primera = ctx.extras["ids_de_declaraciones"][0]
    ahora = ctx.filas("SELECT d::text FROM abet.r18_declaracion_pi d WHERE declaracion_id = %s ORDER BY pi_id", primera)
    assert len(ahora) == 2 and ahora == ctx.extras["declaracion_1"]


@then("la ruta 29 trae en declaracion la acción nueva")
def _la_ruta_29_trae_la_accion_nueva(ctx: Escenario) -> None:
    C.pedir_29(ctx, COORD)
    indicadores = {i["pi"]: i for i in ctx.respuesta.json()["declaracion"]["indicadores"]}
    assert indicadores["2.1"]["accion"] == ctx.extras["accion_nueva"]


@then(parsers.re(r"la tabla (?P<tabla>abet\.r18_borrador|abet\.r18_declaracion) trae la fila con el usuario_id de la cuenta en (?P<columna>actualizado_por|declarada_por)"))
def _la_fila_con_la_cuenta(ctx: Escenario, tabla: str, columna: str) -> None:
    orden = "declaracion_id DESC" if tabla.endswith("declaracion") else "actualizado_en DESC"
    assert ctx.filas(f"SELECT {columna} FROM {tabla} WHERE asignatura_id = %s ORDER BY {orden} LIMIT 1", _asignatura(ctx)) == [
        (_mundo(ctx)["usuario"][ctx.extras["con_sesion"]],)]


# ---------------------------------------------------------------------------------------------------------------------
# Enmienda del 2026-12-11 (J-173, K2 a K4): las categorías del análisis del curso
# ---------------------------------------------------------------------------------------------------------------------

def _lista(texto: str) -> list[str]:
    """La lista JSON que el .feature escribe como [\"CONTENIDO\", \"ALUMNOS\"]."""
    valor = json.loads(texto)
    assert isinstance(valor, list), texto
    return valor


def _poner_las_categorias_del_borrador(ctx: Escenario, categorias: dict[str, tuple[list[str], list[str]]]) -> None:
    """Escribe con la conexión del dueño las listas de cada PI en el borrador de 999001, y crea el borrador de la versión 1 si no existe."""
    mundo, d = _mundo(ctx), ctx.api.dueno
    if not ctx.filas("SELECT 1 FROM abet.r18_borrador WHERE asignatura_id = %s", mundo["asignatura"]["999001"]):
        C.guardar_borrador_022(d, mundo, 1)
    for pi, (causa, accion) in categorias.items():
        d.execute("UPDATE abet.r18_borrador_pi SET categorias_causa = %s, categorias_accion = %s WHERE asignatura_id = %s AND pi_id = %s",
                  (causa, accion, mundo["asignatura"]["999001"], mundo["pi"][pi]))


@given(parsers.re(r"que EXIGIR_CLASIFICACION vale (?P<valor>[01])(?P<desactivada> y la revisión de la clasificación de la API está "
                  r"desactivada en la prueba)?"))
def _exigir_clasificacion(ctx: Escenario, valor: str, desactivada: str | None) -> None:
    _mundo(ctx)
    ctx.reiniciar_api(exigir_clasificacion=valor == "1")
    if desactivada:
        from app.rutas import mejora

        ctx.request.getfixturevalue("monkeypatch").setattr(mejora, "_revisar_clasificacion", lambda registros, exigir: None)
        ctx.request.getfixturevalue("caplog").set_level(logging.ERROR, logger="abet.api")


@given(parsers.re(r"que la revisión de categorías de la API está desactivada en la prueba y las tres secciones de 999001 tienen el R-17 "
                  r"completo"))
def _sin_revision_de_categorias(ctx: Escenario) -> None:
    from app.rutas import mejora

    _mundo(ctx)
    ctx.request.getfixturevalue("monkeypatch").setattr(mejora, "_revisar_categorias", lambda elementos: None)
    ctx.request.getfixturevalue("caplog").set_level(logging.ERROR, logger="abet.api")


@given("que el borrador de 999001 trae los PI 1.1 y 2.1 clasificados")
def _borrador_clasificado(ctx: Escenario) -> None:
    _poner_las_categorias_del_borrador(ctx, CLASIFICADO)


@given(parsers.re(r'que el borrador de 999001 trae el PI 1\.1 clasificado y el PI 2\.1 (?P<como>sin categorías|solo con categorias_causa '
                  r'(?P<lista>\[[^\]]*\]))'))
def _borrador_con_el_2_1_incompleto(ctx: Escenario, como: str, lista: str | None) -> None:
    _poner_las_categorias_del_borrador(ctx, {"1.1": CLASIFICADO["1.1"], "2.1": (_lista(lista) if lista else [], [])})


@given(parsers.re(r"que el borrador de 999001 está en la versión 3 con (?P<resto>la causa del PI 2\.1 vacía|36 viñetas de una línea en la "
                  r"acción del PI 2\.1) y (?P<clasificacion>ninguna categoría|los dos PI clasificados)"))
def _borrador_con_texto_y_categorias(ctx: Escenario, resto: str, clasificacion: str) -> None:
    mundo = _mundo(ctx)
    causa, accion = C.TEXTOS_BORRADOR_022["2.1"]
    textos = {"1.1": C.TEXTOS_BORRADOR_022["1.1"],
              "2.1": ("", accion) if resto.startswith("la causa") else (causa, _vinietas(36, "Paso"))}
    C.guardar_borrador_022(ctx.api.dueno, mundo, 3, textos)
    if clasificacion.startswith("los dos"):
        _poner_las_categorias_del_borrador(ctx, CLASIFICADO)


@given("que 999001 tiene su análisis declarado con la versión 3 del borrador")
def _analisis_declarado_con_la_version_3(ctx: Escenario) -> None:
    respuesta = A.pedir_r18(ctx.sesion(COORD), "POST", A.RUTA_31, cuerpo={"version": 3})
    assert respuesta.status_code == 201, respuesta.text
    ctx.extras["con_sesion"] = COORD


@given(parsers.re(r'que después el borrador de 999001 pasa a la versión 4 con el PI 2\.1 en categorias_causa (?P<causa>\[[^\]]*\]) y '
                  r'categorias_accion (?P<accion>\[[^\]]*\])'))
def _el_borrador_pasa_a_la_version_4(ctx: Escenario, causa: str, accion: str) -> None:
    d, mundo = ctx.api.dueno, _mundo(ctx)
    d.execute("UPDATE abet.r18_borrador SET version = 4 WHERE asignatura_id = %s", (mundo["asignatura"]["999001"],))
    d.execute("UPDATE abet.r18_borrador_pi SET categorias_causa = %s, categorias_accion = %s WHERE asignatura_id = %s AND pi_id = %s",
              (_lista(causa), _lista(accion), mundo["asignatura"]["999001"], mundo["pi"]["2.1"]))


@given(parsers.re(r"que el profesor de 999002 (?P<como>clasificó el PI 2\.1 con ALUMNOS en la causa y CONTENIDO y METODOLOGIA en la acción"
                  r"|declaró el PI 2\.1 sin clasificar)"))
def _el_profesor_clasifico(ctx: Escenario, como: str) -> None:
    mundo = _mundo(ctx)
    causa, accion = (["ALUMNOS"], ["CONTENIDO", "METODOLOGIA"]) if como.startswith("clasificó") else ([], [])
    ctx.api.dueno.execute("UPDATE abet.mejora_declaracion_pi SET categorias_causa = %s, categorias_accion = %s"
                          " WHERE declaracion_id = %s AND pi_id = %s", (causa, accion, mundo["r17"][801], mundo["pi"]["2.1"]))
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion_pi WHERE declaracion_id = %s AND categorias_causa = %s",
                   mundo["r17"][801], causa) >= 1


def _listas_de_la_ruta_29(ctx: Escenario, parte: str, pi: str) -> tuple[list[str], list[str]]:
    cuerpo = ctx.respuesta.json()
    assert cuerpo[parte] is not None, f"la ruta 29 trae {parte} nulo"
    [indicador] = [i for i in cuerpo[parte]["indicadores"] if i["pi"] == pi]
    return indicador["categorias_causa"], indicador["categorias_accion"]


@then(parsers.re(r"la ruta 29 de 999001 trae en el borrador, para el PI (?P<pi>[0-9.]+), categorias_causa (?P<causa>\[[^\]]*\]) y "
                 r"categorias_accion (?P<accion>\[[^\]]*\])"))
def _la_ruta_29_trae_el_borrador(ctx: Escenario, pi: str, causa: str, accion: str) -> None:
    C.pedir_29(ctx, None, "2026-2", "999001")
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert _listas_de_la_ruta_29(ctx, "borrador", pi) == (_lista(causa), _lista(accion))


@then(parsers.re(r"(?P<parte>declaracion|borrador) trae en el PI (?P<pi>[0-9.]+) categorias_causa (?P<causa>\[[^\]]*\]) y "
                 r"categorias_accion (?P<accion>\[[^\]]*\])"))
def _la_ruta_29_trae_las_listas(ctx: Escenario, parte: str, pi: str, causa: str, accion: str) -> None:
    assert _listas_de_la_ruta_29(ctx, parte, pi) == (_lista(causa), _lista(accion))


@then(parsers.re(r"(?P<tabla>abet\.r18_borrador_pi|abet\.r18_declaracion_pi) guarda en el PI (?P<pi>[0-9.]+) categorias_causa "
                 r"(?P<causa>\[[^\]]*\]) y categorias_accion (?P<accion>\[[^\]]*\])"))
def _la_base_guarda_las_listas(ctx: Escenario, tabla: str, pi: str, causa: str, accion: str) -> None:
    mundo = _mundo(ctx)
    filas = ctx.filas(f"SELECT categorias_causa, categorias_accion FROM {tabla} WHERE asignatura_id = %s AND pi_id = %s"
                      " ORDER BY 1 DESC", mundo["asignatura"]["999001"], mundo["pi"][pi])
    assert filas == [(_lista(causa), _lista(accion))], filas


@then("la respuesta no repite ninguna categoría enviada")
def _la_respuesta_no_repite_categorias(ctx: Escenario) -> None:
    repetidas = [codigo for codigo in CODIGOS_DE_CATEGORIA if codigo in ctx.respuesta.text]
    assert repetidas == [], (repetidas, ctx.respuesta.text)


@then("la respuesta es 201 con las categorías de los PI 1.1 y 2.1")
def _201_con_las_categorias(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    assert {i["pi"]: (i["categorias_causa"], i["categorias_accion"]) for i in ctx.respuesta.json()["indicadores"]} == CLASIFICADO


@then("la respuesta es 201 con las listas de categorías vacías en los PI 1.1 y 2.1")
def _201_con_las_listas_vacias(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    assert {i["pi"]: (i["categorias_causa"], i["categorias_accion"]) for i in ctx.respuesta.json()["indicadores"]} == {
        "1.1": ([], []), "2.1": ([], [])}


@then(parsers.re(r"ninguna línea del registro trae «(?P<texto>[A-Z]+)»"))
def _el_registro_sin_la_categoria(ctx: Escenario, texto: str) -> None:
    assert texto not in ctx.request.getfixturevalue("caplog").text


# ---------------------------------------------------------------------------------------------------------------------
# Correcciones del PR 129 (2026-12-11): D1, D3, D7, D8 y D9
# ---------------------------------------------------------------------------------------------------------------------

def _vinietas(cuantas: int, palabra: str) -> str:
    """Un texto de viñetas de una línea cada una, «- Punto 01 del ciclo.», que mide 21 caracteres por viñeta con «Punto» y 20 con «Paso»."""
    return "\n".join(f"- {palabra} {numero:02d} del ciclo." for numero in range(1, cuantas + 1))


def _esperar_bloqueos(control: psycopg.Connection, cuantos: int) -> None:
    """Espera a que haya al menos cuantos procesos con un bloqueo sin conceder, porque pg_stat_activity no deja ver otros roles."""
    limite = time.monotonic() + 30
    while control.execute("SELECT count(DISTINCT pid) FROM pg_locks WHERE NOT granted").fetchone()[0] < cuantos:
        assert time.monotonic() < limite, f"no llegaron {cuantos} peticiones al bloqueo del borrador"
        time.sleep(0.05)


@given("que el plan de IND en 999001 trae además el PI 3.1, que el plan de AMB no trae")
def _el_plan_de_ind_trae_el_3_1(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    C.sumar_pi_de_industrial_022(ctx.api.dueno, mundo, "3.1")
    consulta = ("SELECT count(*) FROM abet.plan_medicion pm JOIN abet.carrera ca USING (carrera_id) JOIN abet.pi p USING (pi_id)"
                " WHERE ca.codigo = %s AND p.codigo = '3.1' AND pm.asignatura_id = %s")
    assert ctx.uno(consulta, "IND", mundo["asignatura"]["999001"]) == 1
    assert ctx.uno(consulta, "AMB", mundo["asignatura"]["999001"]) == 0


@given("que el borrador de 999001 está en la versión 3 con la acción del PI 2.1 vacía")
def _borrador_con_la_accion_vacia(ctx: Escenario) -> None:
    C.guardar_borrador_022(ctx.api.dueno, _mundo(ctx), 3, {"1.1": C.TEXTOS_BORRADOR_022["1.1"],
                                                           "2.1": (C.TEXTOS_BORRADOR_022["2.1"][0], "")})


@given(parsers.re(r"que el borrador de 999001 está en la versión 3 con (?P<cuantas>[0-9]+) viñetas de una línea en "
                  r"(?P<donde>la (?:causa|acción) del PI [0-9.]+(?: y en la (?:causa|acción) del PI [0-9.]+)?)"))
def _borrador_con_vinietas(ctx: Escenario, cuantas: str, donde: str) -> None:
    textos = {pi: list(C.TEXTOS_BORRADOR_022[pi]) for pi in ("1.1", "2.1")}
    for campo, pi in re.findall(r"la (causa|acción) del PI ([0-9.]+)", donde):
        textos[pi][0 if campo == "causa" else 1] = _vinietas(int(cuantas), "Punto" if campo == "causa" else "Paso")
    C.guardar_borrador_022(ctx.api.dueno, _mundo(ctx), 3, {pi: (causa, accion) for pi, (causa, accion) in textos.items()})


@when(parsers.re(r'"(?P<correo>[^"]+)" envía (?P<ruta>la ruta 30|la ruta 31) y, antes de que la ruta devuelva el cuerpo, el dueño de la base '
                 r'cambia su fila de asignatura 999001 por una fila de carrera IND'))
def _envia_y_pierde_el_curso(ctx: Escenario, correo: str, ruta: str) -> None:
    """Reemplaza la lectura del cuerpo por una que, antes de devolverlo, le quita a la cuenta su fila de asignatura y le da una de IND.

    Con la fila de IND la cuenta sigue viendo 999001 por el plan de estudios de IND y deja de escribirlo, porque una fila de carrera
    no firma el análisis del curso (J-191). El 403 de antes del cuerpo ya pasó, así que solo lo atrapa la comprobación de dentro de la escritura.
    """
    from app.rutas import mejora

    usuario = _mundo(ctx)["usuario"][correo]
    dueno, leer = ctx.api.dueno, mejora._cuerpo_json

    async def cuerpo_y_cambio_de_alcance(request: Any) -> Any:
        cuerpo = await leer(request)
        dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (usuario,))
        dueno.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)"
                      " SELECT %s, carrera_id FROM abet.carrera WHERE codigo = 'IND'", (usuario,))
        return cuerpo

    ctx.request.getfixturevalue("monkeypatch").setattr(mejora, "_cuerpo_json", cuerpo_y_cambio_de_alcance)
    cuerpo = ({"version": 1, "indicadores": [_indicador("1.1", causa="Texto que el 403 no debe dejar en el borrador del curso.")]}
              if ruta == "la ruta 30" else {"version": 1})
    _pedir(ctx, correo, ruta, cuerpo=cuerpo)
    assert ctx.filas("SELECT ca.codigo FROM acceso.coordinacion_alcance co JOIN abet.carrera ca USING (carrera_id)"
                     " WHERE co.usuario_id = %s", usuario) == [("IND",)]


@when(parsers.re(r'"(?P<correo>[^"]+)" declara con la ruta 31 y la versión 3 mientras otra pestaña suya guarda con la ruta 30 la versión 4'))
def _declara_mientras_otra_pestana_guarda(ctx: Escenario, correo: str) -> None:
    """La declaración y el guardado de otra pestaña de la misma cuenta esperan el mismo bloqueo del borrador, el guardado primero,
    y un control lo suelta. Desde J-191 (2026-12-15) solo la coordinación del curso escribe, así que son dos sesiones suyas.

    El guardado toma la fila y confirma la versión 4. La declaración, que ya tenía su instantánea con la versión 3, encuentra la fila
    cambiada y su SELECT … FOR UPDATE falla con el SQLSTATE 40001 (REPEATABLE READ), que mejora._una_vez_mas repite hasta el 409.
    """
    api, mundo = ctx.api, _mundo(ctx)
    opciones = f"-c lock_timeout=30s -c application_name={APLICACION}"
    ajustes = replace(api.ajustes, database_url=make_conninfo(api.ajustes.database_url, options=opciones))
    clientes = []
    for _pestana in ("guarda", "declara"):
        cliente = api.cliente(ajustes)
        acceso = cliente.post("/api/sesion", json={"correo": correo, "contrasena": api.claves.get(correo) or api.asignar(correo)})
        assert acceso.status_code == 200
        clientes.append(cliente)
    pestana_que_guarda, pestana_que_declara = clientes
    ctx.extras["tablas_antes"] = _tablas(ctx)
    guardado = {"version": 3, "indicadores": [_indicador("1.1", causa="Texto que la otra pestaña deja en la versión 4 del borrador.")]}
    with psycopg.connect(api.base.conexion, autocommit=False) as control, ThreadPoolExecutor(max_workers=2) as hilos:
        control.execute("SELECT 1 FROM abet.r18_borrador WHERE asignatura_id = %s FOR UPDATE", (mundo["asignatura"]["999001"],))
        guarda = hilos.submit(A.pedir_r18, pestana_que_guarda, "PUT", A.RUTA_30, asignatura="999001", cuerpo=guardado)
        _esperar_bloqueos(control, 1)
        declara = hilos.submit(A.pedir_r18, pestana_que_declara, "POST", A.RUTA_31, asignatura="999001", cuerpo={"version": 3})
        _esperar_bloqueos(control, 2)
        control.commit()
        respuesta_del_guardado = guarda.result(timeout=60)
        ctx.respuesta = declara.result(timeout=60)
    assert respuesta_del_guardado.status_code == 200 and respuesta_del_guardado.json()["version"] == 4, respuesta_del_guardado.text
    ctx.extras["con_sesion"] = correo


@then("la respuesta es 201")
def _responde_201(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text


@then("el libro de la ruta 22 deja los renglones de esos dos PI con 27 líneas, 405 puntos de alto y sus 26 viñetas completas")
def _el_libro_con_los_renglones_de_27_lineas(ctx: Escenario) -> None:
    descarga = A.pedir_r18(ctx.sesion(COORD), "GET", RUTA_22, asignatura="999001")
    assert descarga.status_code == 200, descarga.text
    hoja = openpyxl.load_workbook(io.BytesIO(descarga.content))["III_y_IV"]
    renglones = {fila: hoja.cell(fila, 2).value for fila in range(1, hoja.max_row + 1)
                 if isinstance(hoja.cell(fila, 2).value, str) and hoja.cell(fila, 2).value.startswith("PI ")}
    largos = {fila: texto for fila, texto in renglones.items() if texto.count("\n") == 26}
    assert sorted(texto.split("\n")[0] for texto in largos.values()) == ["PI 1.1 · Buena práctica", "PI 2.1 · Oportunidad de mejora"], renglones
    assert len(renglones) == 4, renglones
    esperados = {"PI 1.1 · Buena práctica": _vinietas(26, "Punto"), "PI 2.1 · Oportunidad de mejora": _vinietas(26, "Paso")}
    for fila, texto in largos.items():
        rotulo, cuerpo = texto.split("\n", 1)
        assert cuerpo == esperados[rotulo], (fila, texto)
        assert hoja.row_dimensions[fila].height == 405.0, (fila, hoja.row_dimensions[fila].height)
    assert all((hoja.row_dimensions[fila].height or 0) <= 409.0 for fila in range(1, hoja.max_row + 1))



@then(parsers.re(r"indicadores trae en el PI 2\.1 las categorías (?P<causa>\[[^\]]*\]) y (?P<accion>\[[^\]]*\]) del R-17 de la sección 901"))
def _categorias_del_r17_en_la_ayuda(ctx: Escenario, causa: str, accion: str) -> None:
    pi = next(i for i in ctx.respuesta.json()["indicadores"] if i["pi"] == "2.1")
    [seccion] = pi["secciones"]
    assert seccion["numero"] == "901"
    assert (seccion["categorias_causa"], seccion["categorias_accion"]) == (_lista(causa), _lista(accion))
