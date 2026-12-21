"""Pasos de ruta_4_con_r17.feature (US-320 de la spec 025, T632 y T635), con pytest-bdd en español.

El .feature manda. Cada «Entonces» se comprueba con la respuesta de la ruta 4 o de la ruta 17, y los esperados van escritos a mano
desde el .feature, nunca calculados con abet_carga/avance.py. El mundo es el de tests/cargas_de_prueba.mundo_022(), con datos
inventados (cursos 999001 y 999002, estudiantes desde 99200000 y cuentas de example.invalid), en una base del clúster desechable.
"""

from __future__ import annotations

import re
import sys
from typing import Any

from pytest_bdd import given, parsers, scenario, then, when

Escenario = Any
FEATURE = "specs/025-mi-siguiente-paso/aceptacion/ruta_4_con_r17.feature"
C = sys.modules["cargas_de_prueba"]
DOMINIO = "@example.invalid"
SIETE_PI = ("1.1", "1.2", "1.3", "2.1", "2.2", "3.1", "3.2")
CLAVES_DE_LA_SECCION_5 = {"seccion_id", "asignatura", "numero", "periodo", "pi", "tiene_plan", "estado", "carga_id",
                          "filas_leidas", "filas_aceptadas", "puede_subir"}
CLAVES_DE_LA_SECCION_24_2 = {"r17", "cambios_sin_declarar"}
VALOR = {"verdadero": True, "falso": False}


# ---------------------------------------------------------------------------------------------------------------------
# Escenarios
# ---------------------------------------------------------------------------------------------------------------------

@scenario(FEATURE, "Una sección declarada trae su R-17 listo y sin cambios")
def test_una_seccion_declarada_trae_su_r17_listo_y_sin_cambios() -> None:
    """US-320, escenario 1."""


@scenario(FEATURE, "Un borrador guardado después de declarar enciende los cambios sin declarar")
def test_un_borrador_guardado_despues_de_declarar_enciende_los_cambios() -> None:
    """US-320, escenario 2."""


@scenario(FEATURE, "Un borrador sin ninguna declaración trae la declaración pendiente")
def test_un_borrador_sin_ninguna_declaracion_trae_la_declaracion_pendiente() -> None:
    """US-320, escenario 3."""


@scenario(FEATURE, "Una carga publicada sin borrador ni declaración no trae cambios sin declarar")
def test_una_carga_sin_borrador_ni_declaracion_no_trae_cambios() -> None:
    """US-320, escenario 4."""


@scenario(FEATURE, "Una sección sin carga publicada no trae R-17 ni cambios sin declarar")
def test_una_seccion_sin_carga_publicada_no_trae_r17_ni_cambios() -> None:
    """US-320, escenario 5."""


@scenario(FEATURE, "Una carga con más PI que la plantilla trae SUPERA_PLANTILLA en la ruta 4")
def test_una_carga_con_mas_pi_que_la_plantilla_trae_supera_plantilla() -> None:
    """US-320, escenario 6."""


@scenario(FEATURE, "En la sección que dicta la coordinación, la ruta 4 y la ruta 17 dicen lo mismo del R-17")
def test_en_la_seccion_que_dicta_la_coordinacion_las_rutas_4_y_17_coinciden() -> None:
    """US-320, escenario 7."""


@scenario(FEATURE, "Las secciones donde la cuenta no sube traen los dos campos nulos")
def test_las_secciones_donde_la_cuenta_no_sube_traen_los_dos_campos_nulos() -> None:
    """US-320, escenario 8."""


@scenario(FEATURE, "Sin sesión la ruta 4 con los campos nuevos responde 401")
def test_sin_sesion_la_ruta_4_responde_401() -> None:
    """US-320, escenario 9."""


@scenario(FEATURE, "La ruta 4 no trae textos del análisis ni datos de personas")
def test_la_ruta_4_no_trae_textos_del_analisis_ni_datos_de_personas() -> None:
    """US-320, escenario 10."""


# ---------------------------------------------------------------------------------------------------------------------
# Ayudas
# ---------------------------------------------------------------------------------------------------------------------

def _seccion(ctx: Escenario, clave: str, respuesta: Any = None) -> dict[str, Any]:
    """La sección «asignatura/número» de la respuesta de la ruta 4 (o de la dada)."""
    asignatura, numero = clave.split("/")
    cuerpo = (respuesta or ctx.extras["ruta_4"]).json()
    [seccion] = [s for s in cuerpo if (s["asignatura"]["codigo"], s["numero"]) == (asignatura, numero)]
    return seccion


def _sin_borrador(ctx: Escenario, rotulo: int) -> None:
    carga = C.mundo_de(ctx)["carga"][rotulo]
    ctx.api.dueno.execute("DELETE FROM abet.mejora_borrador_pi WHERE carga_id = %s", (carga,))
    ctx.api.dueno.execute("DELETE FROM abet.mejora_borrador WHERE carga_id = %s", (carga,))


def _guardar_borrador_nuevo(ctx: Escenario, correo: str, rotulo: int) -> None:
    """La cuenta lee la ruta 14 y guarda con la ruta 15 otros textos sobre la versión que leyó."""
    cliente = ctx.sesion(correo)
    carga = C.mundo_de(ctx)["carga"][rotulo]
    leida = cliente.get(f"/api/cargas/{carga}/mejora").json()
    indicadores = [{"pi": i["pi"], "tipo": i["tipo"], "causa": f"Causa del borrador nuevo de {i['pi']}.",
                    "accion": f"Acción del borrador nuevo de {i['pi']}.", "categorias_causa": i.get("categorias_causa", []),
                    "categorias_accion": i.get("categorias_accion", [])}
                   for i in leida["declaracion"]["indicadores"]]
    guardado = cliente.put(f"/api/cargas/{carga}/mejora/borrador",
                           json={"version": leida["borrador"]["version"], "indicadores": indicadores})
    assert guardado.status_code == 200, guardado.text
    ctx.extras["textos_del_borrador"] = [texto for i in indicadores for texto in (i["causa"], i["accion"])]


# ---------------------------------------------------------------------------------------------------------------------
# Dado
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA de la (?P<clave>\d{6}/\d{3}) con su declaración vigente"
                  r"(?P<borrador> y un borrador nuevo)?$"))
def _carga_declarada(ctx: Escenario, rotulo: str, clave: str, borrador: str | None) -> None:
    mundo = C.mundo_de(ctx)
    assert mundo["carga"][int(rotulo)] and int(rotulo) == C.CARGAS_022[tuple(clave.split("/"))]
    if borrador:
        _guardar_borrador_nuevo(ctx, C.PROFESORES_022[tuple(clave.split("/"))], int(rotulo))


@given(parsers.re(r"(?P<cuenta>[a-z0-9.]+) guarda un borrador nuevo de la carga (?P<rotulo>\d+) con la ruta 15"))
def _guarda_un_borrador_nuevo(ctx: Escenario, cuenta: str, rotulo: str) -> None:
    _guardar_borrador_nuevo(ctx, cuenta + DOMINIO, int(rotulo))


@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA de la (?P<clave>\d{6}/\d{3}) con un borrador y sin declaración"))
def _carga_con_borrador_sin_declaracion(ctx: Escenario, rotulo: str, clave: str) -> None:
    mundo = C.mundo_de(ctx)
    C.quitar_declaracion_r17_022(ctx.api.dueno, mundo, C.R17_022[int(rotulo)])
    assert ctx.uno("SELECT count(*) FROM abet.mejora_borrador WHERE carga_id = %s", mundo["carga"][int(rotulo)]) == 1


@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA de la (?P<clave>\d{6}/\d{3}) sin borrador ni declaración"))
def _carga_sin_borrador_ni_declaracion(ctx: Escenario, rotulo: str, clave: str) -> None:
    mundo = C.mundo_de(ctx)
    C.quitar_declaracion_r17_022(ctx.api.dueno, mundo, C.R17_022[int(rotulo)])
    _sin_borrador(ctx, int(rotulo))


@given(parsers.re(r"la (?P<clave>\d{6}/\d{3}) sin ninguna carga"))
def _seccion_sin_ninguna_carga(ctx: Escenario, clave: str) -> None:
    mundo = C.mundo_de(ctx, sin_publicar=(tuple(clave.split("/")),))
    assert ctx.uno("SELECT count(*) FROM abet.carga WHERE seccion_id = %s", mundo["seccion"][tuple(clave.split("/"))]) == 0


@given(parsers.re(r"la carga (?P<rotulo>\d+) PUBLICADA de la (?P<clave>\d{6}/\d{3}) con 7 PI en su plan de medición"))
def _carga_con_siete_pi(ctx: Escenario, rotulo: str, clave: str) -> None:
    asignatura, numero = clave.split("/")
    mundo = C.mundo_de(ctx, sin_publicar=((asignatura, numero),))
    C.plan(ctx.api.dueno, asignatura, SIETE_PI)
    C.publicar_seccion_022(ctx.api.dueno, mundo, asignatura, numero, int(rotulo), None, {pi: (10, 12) for pi in SIETE_PI})
    assert ctx.uno("SELECT count(*) FROM abet.carga_columna WHERE carga_id = %s", mundo["carga"][int(rotulo)]) == 7


@given(parsers.re(r"coordinacion\.curso dicta la (?P<clave>\d{6}/\d{3})"))
def _la_coordinacion_dicta(ctx: Escenario, clave: str) -> None:
    mundo = C.mundo_de(ctx)
    ctx.api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                          (mundo["usuario"][C.COORD_CURSO_022], mundo["seccion"][tuple(clave.split("/"))]))


@given(parsers.re(r"las cargas 501, 502 y 503 PUBLICADAS con su declaración vigente"))
def _tres_cargas_declaradas(ctx: Escenario) -> None:
    mundo = C.mundo_de(ctx)
    assert all(mundo["r17"][rotulo] for rotulo in (701, 702, 703))


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide la ruta 4 del periodo (?P<periodo>\d{4}-\d)$"))
def _pide_la_ruta_4(ctx: Escenario, cuenta: str, periodo: str) -> None:
    ctx.extras["ruta_4"] = ctx.sesion(cuenta + DOMINIO).get("/api/secciones", params={"periodo": periodo})
    assert ctx.extras["ruta_4"].status_code == 200, ctx.extras["ruta_4"].text


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide la ruta 4 y la ruta 17 del periodo (?P<periodo>\d{4}-\d)"))
def _pide_las_rutas_4_y_17(ctx: Escenario, cuenta: str, periodo: str) -> None:
    cliente = ctx.sesion(cuenta + DOMINIO)
    ctx.extras["ruta_4"] = cliente.get("/api/secciones", params={"periodo": periodo})
    ctx.extras["ruta_17"] = cliente.get("/api/avance", params={"periodo": periodo})
    assert (ctx.extras["ruta_4"].status_code, ctx.extras["ruta_17"].status_code) == (200, 200)


@when(parsers.re(r"una petición sin cookie de sesión pide la ruta 4 del periodo (?P<periodo>\d{4}-\d)"))
def _pide_sin_sesion(ctx: Escenario, periodo: str) -> None:
    C.mundo_de(ctx)
    ctx.extras["ruta_4"] = ctx.api.cliente().get("/api/secciones", params={"periodo": periodo})


# ---------------------------------------------------------------------------------------------------------------------
# Entonces
# ---------------------------------------------------------------------------------------------------------------------

@then(parsers.re(r"la (?P<clave>\d{6}/\d{3}) trae r17 con listo (?P<listo>verdadero|falso) y motivo "
                 r"(?:nulo|«(?P<motivo>[A-Z_]+)»)"))
def _trae_r17(ctx: Escenario, clave: str, listo: str, motivo: str | None) -> None:
    r17 = _seccion(ctx, clave)["r17"]
    assert (r17["listo"], r17["motivo"]) == (VALOR[listo], motivo), r17
    # La marca provisional solo existe en un R-17 listo, como en la ruta 17 (BR-AVANCE-06).
    assert (r17["provisional"] is None) is (not VALOR[listo]), r17


@then(parsers.re(r"la (?P<clave>\d{6}/\d{3}) trae cambios_sin_declarar (?P<valor>verdadero|falso)"))
def _trae_cambios(ctx: Escenario, clave: str, valor: str) -> None:
    assert _seccion(ctx, clave)["cambios_sin_declarar"] is VALOR[valor]


@then(parsers.re(r"el r17 de la (?P<clave>\d{6}/\d{3}) es igual en las dos respuestas"))
def _r17_igual(ctx: Escenario, clave: str) -> None:
    asignatura, numero = clave.split("/")
    [en_17] = [s for s in ctx.extras["ruta_17"].json()["secciones"]
               if (s["asignatura"]["codigo"], s["numero"]) == (asignatura, numero)]
    # La carga 502 está PUBLICADA con su declaración vigente (declarada, spec 025 FR-351) y la cuenta no descargó nada (descargado).
    assert _seccion(ctx, clave)["r17"] == en_17["r17"] == {"listo": True, "motivo": None, "provisional": False,
                                                           "declarada": True, "descargado": False}


@then(parsers.re(r"la (?P<clave>\d{6}/\d{3}) trae puede_subir verdadero en la ruta 4"))
def _puede_subir(ctx: Escenario, clave: str) -> None:
    assert _seccion(ctx, clave)["puede_subir"] is True


@then("cada sección de la respuesta trae r17 nulo y cambios_sin_declarar nulo")
def _todo_nulo(ctx: Escenario) -> None:
    secciones = ctx.extras["ruta_4"].json()
    claves = {(s["asignatura"]["codigo"], s["numero"]) for s in secciones}
    assert set(C.CARGAS_022) <= claves, claves
    assert all(s["r17"] is None and s["cambios_sin_declarar"] is None and s["puede_subir"] is False for s in secciones)


@then("la respuesta es 401 sin lista de secciones")
def _es_401(ctx: Escenario) -> None:
    respuesta = ctx.extras["ruta_4"]
    assert respuesta.status_code == 401 and not isinstance(respuesta.json(), list)
    assert "r17" not in respuesta.text and "cambios_sin_declarar" not in respuesta.text


@then("cada sección trae solo las claves de la sección 5 del contrato y las de la sección 24.2")
def _claves_cerradas(ctx: Escenario) -> None:
    secciones = ctx.extras["ruta_4"].json()
    assert secciones and all(set(s) == CLAVES_DE_LA_SECCION_5 | CLAVES_DE_LA_SECCION_24_2 for s in secciones)
    assert all(set(s["r17"]) == {"listo", "motivo", "provisional", "declarada", "descargado"} for s in secciones)


@then("la respuesta no trae causa, acción, nombre, correo ni código de estudiante")
def _sin_textos_ni_personas(ctx: Escenario) -> None:
    texto = ctx.extras["ruta_4"].text
    declarados = [t for pi in ("1.1", "2.1") for t in C.textos_de_prueba(pi)]
    assert not [t for t in ctx.extras["textos_del_borrador"] + declarados if t in texto]
    assert not re.search(r"\b99\d{6}\b", texto) and "@" not in texto
    assert not {"causa", "accion", "nombre", "correo"} & {clave for s in ctx.extras["ruta_4"].json() for clave in s}
