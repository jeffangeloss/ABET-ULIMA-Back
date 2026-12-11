"""Pasos de r18_curso_listo.feature (US-260 y US-261 de la spec 022, T330 y T331), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la API o con una consulta a la base de la copia del
escenario, y los esperados están escritos a mano desde el .feature, nunca calculados con abet_carga/analisis_curso.py. Las bases son
las del clúster desechable de tests/cluster_desechable.py y los datos son inventados (cursos 999001 y 999002, estudiantes desde
99200000 y cuentas de example.invalid), que arma tests/cargas_de_prueba.mundo_022().

Los pasos que repiten los tres .feature de la API del análisis del curso (campos de la respuesta y el detail de un error) viven en
tests/aceptacion/pasos/conftest.py. Aquí van los de la siembra de cada escenario y los de las secciones y los indicadores de la
respuesta. Un paso que repite uno del conftest lo reemplaza solo para este módulo, porque una base de esta spec se crea con el
primer paso del escenario.
"""

from __future__ import annotations

import json
import sys
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/022-r18-oficial/aceptacion/r18_curso_listo.feature"
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
COORD = "coordinacion.curso@example.invalid"
DIRECCION = "direccion.amb@example.invalid"
SIETE_PI = ("1.1", "1.2", "1.3", "2.1", "2.2", "3.1", "3.2")
TABLAS_DEL_ANALISIS = ("r18_borrador", "r18_borrador_pi", "r18_declaracion", "r18_declaracion_pi", "r18_declaracion_seccion")
DETAIL_SIN_SECCIONES = "Ninguna sección del curso está a su cargo en el periodo."


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "Un curso con sus tres R-17 completos queda listo")
def test_un_curso_con_sus_tres_r17_completos_queda_listo() -> None:
    """US-260, escenario 1."""


@scenario(FEATURE, "Una sección sin R-17 completo deja el curso pendiente y dice el motivo")
def test_una_seccion_sin_r17_completo_deja_el_curso_pendiente() -> None:
    """US-260, escenario 2, con dos casos."""


@scenario(FEATURE, "Una sección sin profesor suma al total y cuenta como faltante")
def test_una_seccion_sin_profesor_suma_al_total() -> None:
    """US-260, escenario 3."""


@scenario(FEATURE, "Ninguna sección completa deja el curso en cero de tres")
def test_ninguna_seccion_completa_deja_el_curso_en_cero_de_tres() -> None:
    """US-260, escenario 4."""


@scenario(FEATURE, "Un plan de siete PI deja todas las secciones sin R-17 completo")
def test_un_plan_de_siete_pi_deja_todas_las_secciones_sin_r17() -> None:
    """US-260, escenario 5."""


@scenario(FEATURE, "La ruta 29 trae por PI el logro del curso, la meta y el tipo que fija la meta")
def test_la_ruta_29_trae_por_pi_el_logro_la_meta_y_el_tipo() -> None:
    """US-260, escenario 6."""


@scenario(FEATURE, "Un PI sin calificados en el curso no lleva fila")
def test_un_pi_sin_calificados_no_lleva_fila() -> None:
    """US-260, escenario 7."""


@scenario(FEATURE, "Reglas distintas entre las cargas dejan el curso sin cifras del curso")
def test_reglas_distintas_dejan_el_curso_sin_cifras() -> None:
    """US-260, escenario 8, con dos casos."""


@scenario(FEATURE, "Cargas de más de una carrera dejan el curso bloqueado")
def test_cargas_de_mas_de_una_carrera_dejan_el_curso_bloqueado() -> None:
    """US-260, escenario 9."""


@scenario(FEATURE, "Un curso con 45 secciones queda bloqueado porque el libro admite 44 por indicador")
def test_un_curso_con_45_secciones_queda_bloqueado() -> None:
    """US-260, escenario 10."""


@scenario(FEATURE, "Un curso fuera del alcance y uno sin secciones responden 409 con el mismo detail")
def test_un_curso_fuera_del_alcance_y_uno_sin_secciones_responden_409() -> None:
    """US-260, escenario 11."""


@scenario(FEATURE, "El profesor recibe 403 en la ruta 29")
def test_el_profesor_recibe_403_en_la_ruta_29() -> None:
    """US-260, escenario 12."""


@scenario(FEATURE, "Un pedido mal formado responde 422 con el mismo texto de la ruta 22")
def test_un_pedido_mal_formado_responde_422() -> None:
    """US-260, escenario 13, con cuatro casos."""


@scenario(FEATURE, "Sin sesión la ruta 29 responde 401 y no lee nada")
def test_sin_sesion_la_ruta_29_responde_401() -> None:
    """US-260, escenario 14."""


@scenario(FEATURE, "El curso de una sección queda completo con su R-17")
def test_el_curso_de_una_seccion_queda_completo_con_su_r17() -> None:
    """US-261, escenario 15."""


@scenario(FEATURE, "La ruta 29 trae la declaración vigente del R-17 como análisis del curso de una sección")
def test_la_ruta_29_trae_la_declaracion_vigente_del_r17() -> None:
    """US-261, escenario 16."""


@scenario(FEATURE, "Sin la declaración del profesor la sección única del curso no está completa")
def test_sin_la_declaracion_del_profesor_el_curso_no_esta_completo() -> None:
    """US-261, escenario 17."""


@scenario(FEATURE, "Una declaración nueva del profesor reemplaza al análisis anterior del curso de una sección")
def test_una_declaracion_nueva_del_profesor_reemplaza_al_analisis_anterior() -> None:
    """US-261, escenario 18."""


@scenario(FEATURE, "La coordinación no escribe un análisis del curso en un curso de una sección")
def test_la_coordinacion_no_escribe_en_un_curso_de_una_seccion() -> None:
    """US-261, escenario 19, con dos casos."""


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

def _mundo(ctx: Escenario, pis: tuple[str, ...] = ("1.1", "2.1")) -> dict[str, Any]:
    return C.mundo_de(ctx, pis)


@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene la sesión iniciada con rol "(?P<rol>[A-Z_]+)"'))
def _sesion_con_rol(ctx: Escenario, correo: str, rol: str) -> None:
    """Reemplaza el paso del conftest: crea el mundo de la 022 antes de iniciar la sesión, porque este .feature la pide primero."""
    _mundo(ctx)
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [(rol, True)]
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo en 2026-2")
def _tres_completas(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    assert sorted(mundo["carga"]) == [501, 502, 503, 601] and sorted(mundo["r17"]) == [701, 702, 703, 801]


@given("que las secciones 901, 902 y 903 de 999001 tienen el R-17 completo con las cifras de los datos compartidos")
def _tres_completas_con_cifras(ctx: Escenario) -> None:
    _mundo(ctx)
    # 15 + 6 + 9 = 30 de 40 en el PI 1.1 y 10 + 5 + 5 = 20 de 40 en el PI 2.1, que el .feature fija a mano.
    assert ctx.filas("SELECT so, pi, sum(n_esperado_o_superior), sum(n_total - n_sin_evidencia) FROM abet.v_r17_por_pi v"
                     " JOIN abet.carga c USING (carga_id) JOIN abet.seccion s USING (seccion_id)"
                     " JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = '999001' AND c.estado = 'PUBLICADA'"
                     " GROUP BY so, pi ORDER BY pi") == [(1, "1.1", 30, 40), (2, "2.1", 20, 40)]


@given(parsers.re(r"que las secciones 901 y 902 de 999001 tienen el R-17 completo y la 903 tiene (?P<estado>.+)"))
def _dos_completas_y_una_no(ctx: Escenario, estado: str) -> None:
    mundo = _mundo(ctx)
    if estado == "su carga 503 PUBLICADA sin declaración vigente del R-17":
        C.quitar_declaracion_r17_022(ctx.api.dueno, mundo, 703)
    else:
        assert estado == "su carga 503 RECHAZADA y ninguna carga PUBLICADA", estado
        C.retirar_carga_022(ctx.api.dueno, mundo, 503)


@given("que 999001 suma la sección 904 sin fila en acceso.docente_seccion y sin carga")
def _suma_la_904(ctx: Escenario) -> None:
    seccion = C.seccion(ctx.api.dueno, "999001", "904")
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE seccion_id = %s", seccion) == 0
    assert ctx.uno("SELECT count(*) FROM abet.carga WHERE seccion_id = %s", seccion) == 0


@given("que ninguna de las tres secciones de 999001 tiene una carga PUBLICADA")
def _ninguna_publicada(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    for rotulo in (501, 502, 503):
        C.retirar_carga_022(ctx.api.dueno, mundo, rotulo)
    assert ctx.uno("SELECT count(*) FROM abet.carga c JOIN abet.seccion s USING (seccion_id) JOIN abet.asignatura a"
                   " USING (asignatura_id) WHERE a.codigo = '999001' AND c.estado = 'PUBLICADA'") == 0


@given("que el plan de medición de 999001 en 2026-2 mide siete PI y las tres secciones tienen carga PUBLICADA y declaración")
def _siete_pi(ctx: Escenario) -> None:
    _mundo(ctx, SIETE_PI)
    assert ctx.uno("SELECT count(*) FROM abet.plan_medicion pm JOIN abet.asignatura a USING (asignatura_id)"
                   " WHERE a.codigo = '999001'") == 7


@given(parsers.re(r"que las tres secciones de 999001 tienen el R-17 completo y la carga 502 de la 902 usa un conjunto de reglas "
                  r"de AMB con (?P<regla>una meta de logro de 75,0 %|un nivel esperado de 2)"))
def _reglas_distintas(ctx: Escenario, regla: str) -> None:
    mundo = _mundo(ctx)
    meta, nivel = (0.75, 3) if "meta" in regla else (0.70, 2)
    C.conjunto_con_022(ctx.api.dueno, "R-PRUEBA-022-DISTINTO", meta=meta, nivel=nivel)
    ctx.api.dueno.execute("UPDATE abet.carga SET conjunto_reglas_id = (SELECT conjunto_reglas_id FROM abet.conjunto_reglas"
                          " WHERE version = 'R-PRUEBA-022-DISTINTO') WHERE carga_id = %s", (mundo["carga"][502],))


@given("que la sección 902 de 999001 tiene una carga PUBLICADA de la carrera IND y las otras dos son de AMB")
def _una_de_ind(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    C.sembrar_industrial_022(ctx.api.dueno, mundo)
    C.pasar_seccion_a_industrial_022(ctx.api.dueno, mundo, "902", 582, 782)
    assert ctx.filas("SELECT s.numero, ca.codigo FROM abet.carga c JOIN abet.seccion s USING (seccion_id)"
                     " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.carrera ca ON ca.carrera_id = c.carrera_id"
                     " WHERE a.codigo = '999001' AND c.estado = 'PUBLICADA' ORDER BY s.numero") == [
        ("901", "AMB"), ("902", "IND"), ("903", "AMB")]


@given("que 999001 tiene 45 secciones en 2026-2, todas con el R-17 completo")
def _cuarenta_y_cinco(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    C.sumar_secciones_022(ctx.api.dueno, mundo, [str(n) for n in range(904, 946)])
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                   " WHERE a.codigo = '999001'") == 45


@given("que 999001 tiene tres secciones en 2026-2 y 999009 no tiene ninguna")
def _tres_y_ninguna(ctx: Escenario) -> None:
    _mundo(ctx)
    assert [ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id) WHERE a.codigo = %s", c)
            for c in ("999001", "999009")] == [3, 0]


@given('que "profesor.901@example.invalid" tiene la sesión iniciada con rol "PROFESOR"')
def _profesor_con_espia(ctx: Escenario) -> None:
    """El profesor inicia sesión y secciones_visibles() queda vigilada, para comprobar que la ruta 29 no la llama (AD-342)."""
    from app import permisos

    _mundo(ctx)
    original, llamadas = permisos.secciones_visibles, []

    def espia(*argumentos: Any, **opciones: Any) -> Any:
        llamadas.append(argumentos)
        return original(*argumentos, **opciones)

    ctx.request.getfixturevalue("monkeypatch").setattr(permisos, "secciones_visibles", espia)
    ctx.extras["llamadas_a_secciones_visibles"] = llamadas
    ctx.sesion("profesor.901@example.invalid")
    ctx.extras["con_sesion"] = "profesor.901@example.invalid"


@given(parsers.re(r"que la declaración vigente 801 de la carga 601 trae el PI (?P<pi>[0-9.]+) como (?P<tipo>[A-Z_]+) con la causa "
                  r"«(?P<causa>[^»]+)» y la acción «(?P<accion>[^»]+)»"))
def _declaracion_801_con_textos(ctx: Escenario, pi: str, tipo: str, causa: str, accion: str) -> None:
    mundo = _mundo(ctx)
    ctx.api.dueno.execute("UPDATE abet.mejora_declaracion_pi SET causa = %s, accion = %s WHERE declaracion_id = %s AND pi_id = %s",
                          (causa, accion, mundo["r17"][801], mundo["pi"][pi]))
    assert ctx.uno("SELECT tipo FROM abet.mejora_declaracion_pi WHERE declaracion_id = %s AND pi_id = %s",
                   mundo["r17"][801], mundo["pi"][pi]) == tipo


@given(parsers.re(r"que trae el PI (?P<pi>[0-9.]+) como (?P<tipo>[A-Z_]+) con la causa «(?P<causa>[^»]+)» y la acción «(?P<accion>[^»]+)»"))
def _y_trae_el_pi(ctx: Escenario, pi: str, tipo: str, causa: str, accion: str) -> None:
    _declaracion_801_con_textos(ctx, pi, tipo, causa, accion)


@given("que la sección 901 de 999002 tiene la carga 601 PUBLICADA y ninguna declaración")
def _una_seccion_sin_declaracion(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    C.quitar_declaracion_r17_022(ctx.api.dueno, mundo, 801)
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", mundo["carga"][601]) == 0


@given('que la carga 601 tiene la declaración 801 y "profesor.999002@example.invalid" declara de nuevo con otra acción en el PI 2.1')
def _declara_de_nuevo(ctx: Escenario) -> None:
    mundo = _mundo(ctx)
    d = ctx.api.dueno
    # La declaración 801 antes de la nueva, con sus filas, para comprobar que sigue igual.
    ctx.extras["801_antes"] = (d.execute("SELECT d::text FROM abet.mejora_declaracion d WHERE declaracion_id = %s",
                                         (mundo["r17"][801],)).fetchall(),
                               d.execute("SELECT p::text FROM abet.mejora_declaracion_pi p WHERE declaracion_id = %s ORDER BY pi_id",
                                         (mundo["r17"][801],)).fetchall())
    mundo["r17"][802] = C.declarar(d, mundo["carga"][601], {"2.1": ("Las rúbricas del informe final llegan tarde a los estudiantes.",
                                                                   "Publicar la rúbrica antes de la primera entrega.")},
                                   correo="profesor.999002@example.invalid")
    assert mundo["r17"][802] > mundo["r17"][801]


@given(parsers.re(r'que "direccion\.amb@example\.invalid" tiene la sesión iniciada con rol "COORDINADOR"'))
def _direccion_con_sesion(ctx: Escenario) -> None:
    _mundo(ctx)
    ctx.sesion(DIRECCION)
    ctx.extras["con_sesion"] = DIRECCION


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r'"(?P<correo>[^"]+)" pide la ruta 29 con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def _pide_con_periodo_y_asignatura(ctx: Escenario, correo: str, periodo: str, asignatura: str) -> None:
    C.pedir_29(ctx, correo, periodo, asignatura)


@when(parsers.re(r'pide la ruta 29 con periodo "(?P<periodo>[^"]*)" y asignatura "(?P<asignatura>[^"]*)"'))
def _pide_la_cuenta_en_sesion(ctx: Escenario, periodo: str, asignatura: str) -> None:
    C.pedir_29(ctx, None, periodo, asignatura)


@when(parsers.re(r'pide la ruta 29 con asignatura "(?P<uno>[0-9]+)" y después con asignatura "(?P<otro>[0-9]+)", los dos en 2026-2'))
def _pide_dos_cursos(ctx: Escenario, uno: str, otro: str) -> None:
    ctx.extras["respuestas"] = [C.pedir_29(ctx, None, "2026-2", asignatura) for asignatura in (uno, otro)]


@when(parsers.re(r'(?:"coordinacion\.curso@example\.invalid" )?pide la ruta 29 con (?P<consulta>solo asignatura "999001"'
                 r'|periodo "2026-3" y asignatura "999001"|solo periodo "2026-2"|periodo "2026-2" y asignatura "99900")'))
def _pide_mal_formado(ctx: Escenario, consulta: str) -> None:
    periodo = A.SIN_CLAVE if consulta.startswith("solo asignatura") else "2026-3" if "2026-3" in consulta else "2026-2"
    asignatura = A.SIN_CLAVE if consulta == 'solo periodo "2026-2"' else "99900" if "99900" in consulta else "999001"
    ctx.respuesta = A.pedir_r18(ctx.sesion(COORD), "GET", "/api/r18", periodo=periodo, asignatura=asignatura)


@when('una petición sin cookie de sesión pide la ruta 29 con periodo "2026-2" y asignatura "999001"')
def _pide_sin_cookie(ctx: Escenario) -> None:
    _mundo(ctx)
    ctx.respuesta = A.pedir_r18(ctx.api.cliente(), "GET", "/api/r18", periodo="2026-2", asignatura="999001")


@when(parsers.re(r"envía (?P<ruta>la ruta 30 con version 0 y el PI 1\.1 con tipo BUENA_PRACTICA y causa y acción"
                 r"|la ruta 31 con version 1) para 999002 en 2026-2"))
def _envia_a_la_de_una_seccion(ctx: Escenario, ruta: str) -> None:
    ctx.extras["antes"] = {t: ctx.uno(f"SELECT count(*) FROM abet.{t}") for t in TABLAS_DEL_ANALISIS}
    cliente = ctx.sesion(ctx.extras["con_sesion"])
    if ruta.startswith("la ruta 30"):
        cuerpo = {"version": 0, "indicadores": [{"pi": "1.1", "tipo": "BUENA_PRACTICA", "causa": "Causa del curso de una sección",
                                                 "accion": "Acción del curso de una sección"}]}
        ctx.respuesta = A.pedir_r18(cliente, "PUT", A.RUTA_30, asignatura="999002", cuerpo=cuerpo)
    else:
        ctx.respuesta = A.pedir_r18(cliente, "POST", A.RUTA_31, asignatura="999002", cuerpo={"version": 1})


# ---------------------------------------------------------------------------------------------------------------------
# Entonces
# ---------------------------------------------------------------------------------------------------------------------

@then("secciones trae la 901, la 902 y la 903, cada una con listo verdadero y motivo nulo")
def _secciones_listas(ctx: Escenario) -> None:
    secciones = ctx.respuesta.json()["secciones"]
    assert [s["numero"] for s in secciones] == ["901", "902", "903"]
    assert all(s["listo"] is True and s["motivo"] is None for s in secciones), secciones


@then(parsers.re(r"(?:indicadores )?trae el PI (?P<pi>[0-9.]+) con calificados (?P<calificados>[0-9]+), logrados (?P<logrados>[0-9]+), "
                 r"logro_pct (?P<logro>[0-9.]+), meta_pct (?P<meta>[0-9.]+), tipo (?P<tipo>[A-Z_]+) y semáforo (?P<semaforo>[A-Z]+)"))
def _indicador_completo(ctx: Escenario, pi: str, calificados: str, logrados: str, logro: str, meta: str, tipo: str,
                        semaforo: str) -> None:
    fila = {i["pi"]: i for i in ctx.respuesta.json()["indicadores"]}[pi]
    assert (fila["calificados"], fila["logrados"], fila["logro_pct"], fila["meta_pct"], fila["tipo"], fila["semaforo"]) == (
        int(calificados), int(logrados), float(logro), float(meta), tipo, semaforo)


@then("indicadores trae solo el PI 1.1 y ninguna fila del PI 2.1")
def _solo_el_pi_1_1(ctx: Escenario) -> None:
    assert [i["pi"] for i in ctx.respuesta.json()["indicadores"]] == ["1.1"]


@then("indicadores trae tipo nulo en los PI 1.1 y 2.1, porque falta la meta o el logro del curso")
def _tipo_nulo(ctx: Escenario) -> None:
    indicadores = ctx.respuesta.json()["indicadores"]
    assert [(i["pi"], i["tipo"]) for i in indicadores] == [("1.1", None), ("2.1", None)]
    # Con metas distintas la meta del curso queda nula y con niveles distintos, el logro (resultados._CIFRAS_DEL_CURSO).
    assert all(i["meta_pct"] is None or i["logro_pct"] is None for i in indicadores), indicadores


@then(parsers.re(r"las dos respuestas son 409 con el detail «(?P<detail>[^»]+)»"))
def _las_dos_409(ctx: Escenario, detail: str) -> None:
    respuestas = ctx.extras["respuestas"]
    assert [r.status_code for r in respuestas] == [409, 409], [r.text for r in respuestas]
    assert [r.json() for r in respuestas] == [{"detail": detail}] * 2
    assert detail == DETAIL_SIN_SECCIONES


@then("ninguna de las dos trae número de secciones ni la palabra «completos»")
def _sin_conteo_en_el_409(ctx: Escenario) -> None:
    for respuesta in ctx.extras["respuestas"]:
        assert set(respuesta.json()) == {"detail"} and "completos" not in respuesta.text


@then("la API no llama a permisos.secciones_visibles")
def _no_llama_a_secciones_visibles(ctx: Escenario) -> None:
    assert ctx.extras["llamadas_a_secciones_visibles"] == []


@then(parsers.re(r"declaracion trae esos dos indicadores con el mismo tipo, la misma causa y la misma acción"))
def _declaracion_con_los_dos_indicadores(ctx: Escenario) -> None:
    assert ctx.respuesta.json()["declaracion"]["indicadores"] == [
        {"pi": "1.1", "tipo": "BUENA_PRACTICA", "causa": "Los ejercicios guiados de cada clase sostienen el logro.",
         "accion": "Mantener los ejercicios guiados y compartirlos con las demás secciones.", "categorias_causa": [], "categorias_accion": []},
        {"pi": "2.1", "tipo": "OPORTUNIDAD_MEJORA", "causa": "Las rúbricas del informe final llegan tarde a los estudiantes.",
         "accion": "Entregar la rúbrica en la primera semana del ciclo.", "categorias_causa": [], "categorias_accion": []}]


@then("declaracion trae declarada_en «2026-12-05T10:15:00-05:00»")
def _declarada_en(ctx: Escenario) -> None:
    assert ctx.respuesta.json()["declaracion"]["declarada_en"] == "2026-12-05T10:15:00-05:00"


@then("la respuesta no trae el nombre ni el correo de quien declaró")
def _sin_nombre_ni_correo(ctx: Escenario) -> None:
    # El catálogo de categorías lleva «nombre» como rótulo de cada categoría, que no es el de ninguna cuenta.
    texto = json.dumps({k: v for k, v in ctx.respuesta.json().items() if k != "categorias"}, ensure_ascii=False)
    assert "@" not in texto and "example.invalid" not in texto
    assert not [clave for clave in ("nombre", "correo", "declarada_por", "usuario_id", "declarado_por") if f'"{clave}"' in texto]


@then("declaracion trae la acción nueva del PI 2.1")
def _declaracion_con_la_accion_nueva(ctx: Escenario) -> None:
    indicadores = {i["pi"]: i for i in ctx.respuesta.json()["declaracion"]["indicadores"]}
    assert indicadores["2.1"]["accion"] == "Publicar la rúbrica antes de la primera entrega."
    assert indicadores["1.1"]["accion"] != indicadores["2.1"]["accion"]


@then("abet.mejora_declaracion conserva la declaración 801 con sus filas sin cambios")
def _801_sigue_igual(ctx: Escenario) -> None:
    mundo = ctx.extras["mundo_022"]
    d = ctx.api.dueno
    despues = (d.execute("SELECT d::text FROM abet.mejora_declaracion d WHERE declaracion_id = %s", (mundo["r17"][801],)).fetchall(),
               d.execute("SELECT p::text FROM abet.mejora_declaracion_pi p WHERE declaracion_id = %s ORDER BY pi_id",
                         (mundo["r17"][801],)).fetchall())
    assert despues == ctx.extras["801_antes"] and len(despues[1]) == 2


@then("abet.r18_borrador, abet.r18_borrador_pi, abet.r18_declaracion, abet.r18_declaracion_pi y abet.r18_declaracion_seccion no traen filas de 999002")
def _sin_filas_de_999002(ctx: Escenario) -> None:
    asignatura = ctx.extras["mundo_022"]["asignatura"]["999002"]
    assert [ctx.uno(f"SELECT count(*) FROM abet.{t} WHERE asignatura_id = %s", asignatura) for t in TABLAS_DEL_ANALISIS] == [0] * 5
