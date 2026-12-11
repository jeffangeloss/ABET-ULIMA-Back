"""Pasos compartidos de los .feature del libro del R-18 oficial (spec 022, T341 a T343 y T335), en español con pytest-bdd.

Los usan test_r18_hojas_oficiales_feature.py, test_r18_marcas_y_constancia_feature.py, test_r18_resumen_por_categorias_feature.py y
test_r18_plantilla_feature.py. Cada módulo los trae con «from .pasos_r18_oficial import *», porque un paso se registra en el módulo
que lo define y pytest-bdd lo busca en el módulo del escenario.

El .feature manda. Cada «Entonces» se comprueba leyendo el libro entregado con openpyxl, y los esperados están escritos a mano desde
el .feature, nunca calculados con abet_carga/r18.py. Los datos son inventados (cursos 999001 y 999002, estudiantes desde 99200000,
cuentas de example.invalid y periodo 2026-2) y el mundo de cada escenario lo materializa tests/r18_de_prueba.py en el primer
«Cuando», cuando ya se leyeron todos los «Dado».
"""

from __future__ import annotations

import re
import sys
from typing import Any

from pytest_bdd import given, parsers, then, when

Escenario = Any
R = sys.modules.get("r18_de_prueba")
if R is None:
    from importlib import util as _util
    from pathlib import Path as _Path

    _ruta = _Path(__file__).resolve().parents[2] / "r18_de_prueba.py"
    _especificacion = _util.spec_from_file_location("r18_de_prueba", _ruta)
    assert _especificacion is not None and _especificacion.loader is not None
    R = _util.module_from_spec(_especificacion)
    sys.modules["r18_de_prueba"] = R
    _especificacion.loader.exec_module(R)

COORD = R.COORD
HOJA_I, HOJA_III, HOJA_RESUMEN, HOJA_CONSTANCIA = "I_y_II", "III_y_IV", "Resumen por categorías", "Constancia"


def numeros(texto: str) -> list[str]:
    """Los números de sección de una enumeración como «901, 902 y 903» o «901 y 902»."""
    return re.findall(r"[0-9]{3}", texto)


# ---------------------------------------------------------------------------------------------------------------------
# Antecedentes
# ---------------------------------------------------------------------------------------------------------------------

@given(parsers.re(r'que la cuenta "(?P<correo>[^"]+)" es COORDINADOR (?:con nombre "(?P<nombre>[^"]+)" y )?(?:con )?'
                  r'fila de asignatura para 999001 y 999002 en 2026-2'))
def dado_cuenta_con_fila_de_asignatura(ctx: Escenario, correo: str, nombre: str | None) -> None:
    R.estado(ctx)["cuentas"][correo] = {"nombre": nombre, "asignaturas": [R.CURSO, R.UNA]}


@given(parsers.re(r'que la carrera AMB se llama "(?P<nombre>[^"]+)"'))
def dado_nombre_de_la_carrera(ctx: Escenario, nombre: str) -> None:
    R.estado(ctx)["carrera"] = nombre


@given(parsers.re(r'que 999001 se llama "(?P<uno>[^"]+)" y 999002 se llama "(?P<otro>[^"]+)"'))
def dado_nombres_de_los_cursos(ctx: Escenario, uno: str, otro: str) -> None:
    R.estado(ctx)["nombres"].update({R.CURSO: uno, R.UNA: otro})


@given(parsers.re(r'que el plan de 999001 describe el PI (?P<pi>[0-9.]+) como "(?P<descripcion>[^"]+)", con el instrumento '
                  r'"(?P<instrumento>[^"]+)" y la descripción del instrumento "(?P<de_instrumento>[^"]+)"'))
def dado_plan_con_descripcion(ctx: Escenario, pi: str, descripcion: str, instrumento: str, de_instrumento: str) -> None:
    R.curso(ctx, R.CURSO).plan_pi[pi] = (descripcion, instrumento, de_instrumento)


# ---------------------------------------------------------------------------------------------------------------------
# El curso y sus cifras
# ---------------------------------------------------------------------------------------------------------------------

def pis_de(texto: str) -> list[str]:
    return re.findall(r"[0-9]\.[0-9]", texto)


def _secciones_completas(ctx: Escenario, c: Any, lista: str) -> None:
    c.secciones = [R.Seccion(n, conjunto=c.conjunto) for n in numeros(lista)]


def _tail_secciones(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    _secciones_completas(ctx, c, m["lista"])


def _tail_n_secciones(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    total = int(m["n"])
    c.secciones = [R.Seccion(str(900 + k), conjunto=c.conjunto) for k in range(1, total + 1)]
    assert c.secciones[-1].numero == m["ultima"], (c.secciones[-1].numero, m["ultima"])


def _tail_explicita(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    """«con la sección 901 de 4 y 16, la 902 de 6 y 14 y la 903 con 5 estudiantes»."""
    c.secciones = [R.Seccion(n, conjunto=c.conjunto) for n in ("901", "902", "903")]
    pi = c.pis[0]
    R.seccion(c, "901").cifras[pi] = R.niveles(int(m["a1"]), int(m["a2"]))
    R.seccion(c, "902").cifras[pi] = R.niveles(int(m["b1"]), int(m["b2"]))
    R.seccion(c, "903").cifras[pi] = R.niveles(0, 0, int(m["cinco"]))


def _tail_nivel(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    R.con_conjunto(c, nivel=int(m["n"]))


def _tail_meta(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    R.con_conjunto(c, meta=int(m["m"]) / 100)


def _tail_logra_58(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    """«el PI 5.1 con 58 de 80 calificados logrados» describe las cifras por omisión, y se comprueba contra ellas."""
    _comprobar_logrados(c, m["pi"], int(m["logrados"]), int(m["calificados"]))


def _tail_analisis(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    c.declara_analisis = True


# Lo que declararon las secciones de 999001 en el PI 5.1, con las categorías en el orden del catálogo (vocabulario de
# r18_resumen_por_categorias.feature), y en el PI 4.1 cuando las tres declaran oportunidad de mejora.
VOCABULARIO_5_1 = {
    "901": (("La rúbrica se compartió con tiempo.", ["METODOLOGIA"]),
            ("Mantener la rúbrica y ampliar el tema de muestreo.", ["CONTENIDO", "METODOLOGIA"])),
    "902": (("La entrega coincidió con la semana de parciales.", ["ALUMNOS"]),
            ("Agregar una sesión de práctica guiada.", ["METODOLOGIA"])),
    "903": (("El tema de muestreo se vio tarde y pocos asistieron a la práctica.", ["CONTENIDO", "ALUMNOS"]),
            ("Adelantar el tema de muestreo dos semanas.", ["CONTENIDO"])),
}
VOCABULARIO_4_1 = {
    "901": (("Causa de la 901 en el PI 4.1.", ["ALUMNOS"]), ("Acción de la 901 en el PI 4.1.", ["METODOLOGIA"])),
    "902": (("Causa de la 902 en el PI 4.1.", ["ALUMNOS"]), ("Acción de la 902 en el PI 4.1.", ["METODOLOGIA"])),
    "903": (("Causa de la 903 en el PI 4.1.", ["METODOLOGIA"]), ("Acción de la 903 en el PI 4.1.", ["CONTENIDO"])),
}


def declarar_vocabulario(c: Any, pi: str, vocabulario: dict[str, Any]) -> None:
    for s in c.secciones:
        (causa, de_causa), (accion, de_accion) = vocabulario[s.numero]
        s.textos[pi] = (causa, accion)
        s.categorias[pi] = (list(de_causa), list(de_accion))


def _tail_todos_sin_evidencia(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    for s in c.secciones:
        s.cifras[m["pi"]] = R.niveles(0, 0, 5)


def _tail_oportunidad_de_mejora(ctx: Escenario, c: Any, m: re.Match[str]) -> None:
    """Las tres secciones quedan debajo de la meta en el PI (60 %) y declaran con las categorías del vocabulario de 4.1."""
    for s in c.secciones:
        s.cifras[m["pi"]] = R.niveles(8, 12)
    declarar_vocabulario(c, m["pi"], VOCABULARIO_4_1)


CLAUSULAS_DEL_CURSO = [
    (r"el análisis del curso declarado después de la última declaración de las secciones", _tail_analisis),
    (r"en el PI (?P<pi>[0-9.]+) los estudiantes de las tres secciones están todos SIN_EVIDENCIA", _tail_todos_sin_evidencia),
    (r"las tres secciones declaran el PI (?P<pi>[0-9.]+) como oportunidad de mejora con esas categorías", _tail_oportunidad_de_mejora),
    (r"las secciones (?P<lista>[0-9]{3}(?:, [0-9]{3})*(?: y [0-9]{3})?) (?:completas|de los conteos anteriores)", _tail_secciones),
    (r"(?P<n>[0-9]+) secciones, de la 901 a la (?P<ultima>[0-9]+)", _tail_n_secciones),
    (r"la sección 901 de (?P<a1>[0-9]+) y (?P<a2>[0-9]+), la 902 de (?P<b1>[0-9]+) y (?P<b2>[0-9]+) y la 903 con "
     r"(?P<cinco>[0-9]+) estudiantes", _tail_explicita),
    (r"el nivel esperado (?P<n>[0-9])", _tail_nivel),
    (r"(?:el conjunto de reglas con )?META_LOGRO (?P<m>[0-9]+)", _tail_meta),
    (r"el PI (?P<pi>[0-9.]+) con (?P<logrados>[0-9]+) de (?P<calificados>[0-9]+) calificados logrados", _tail_logra_58),
    (r"el análisis del curso declarado", _tail_analisis),
]
CONECTOR = re.compile(r"^(?:,\s*)?(?:y |con )?")


def aplicar_clausulas(ctx: Escenario, c: Any, resto: str) -> None:
    """Aplica en orden las cláusulas que siguen a «en 2026-2», y falla si alguna no es de las que conoce el arnés."""
    resto = CONECTOR.sub("", resto.strip())
    while resto:
        for patron, aplicar in CLAUSULAS_DEL_CURSO:
            if (m := re.match(patron, resto)):
                aplicar(ctx, c, m)
                resto = CONECTOR.sub("", resto[m.end():].strip())
                break
        else:
            raise AssertionError(f"el arnés no conoce la cláusula «{resto}»")


def _comprobar_logrados(c: Any, pi: str, logrados: int, calificados: int) -> None:
    secciones = c.secciones or [R.Seccion(n) for n in ("901", "902", "903")]
    total_logrados = total_calificados = 0
    for s in secciones:
        _, bajos, altos, _, _ = R.cifras_de(c, s, pi)
        total_logrados += altos
        total_calificados += bajos + altos
    assert (total_logrados, total_calificados) == (logrados, calificados), (pi, total_logrados, total_calificados)


@given(parsers.re(r"que 999001 mide (?:solo el PI|los PI) (?P<pis>[0-9.]+(?:, [0-9.]+)*(?: y [0-9.]+)?) en 2026-2(?P<resto>.*)"))
def dado_el_curso_mide(ctx: Escenario, pis: str, resto: str) -> None:
    c = R.curso(ctx, R.CURSO)
    c.pis = pis_de(pis)
    if not c.secciones:
        c.secciones = [R.Seccion(n, conjunto=c.conjunto) for n in ("901", "902", "903")]
    aplicar_clausulas(ctx, c, resto)


@given(parsers.re(r"que 999001 tiene en 2026-2 las secciones (?P<lista>[0-9, y]+) completas y el análisis del curso declarado"))
def dado_el_curso_tiene_secciones(ctx: Escenario, lista: str) -> None:
    c = R.curso(ctx, R.CURSO)
    _secciones_completas(ctx, c, lista)
    c.declara_analisis = True


@given(parsers.re(r"que 999001 tiene en 2026-2 las secciones (?P<lista>901 y 902) con su R-17 completo y el análisis del curso declarado"))
def dado_el_curso_tiene_dos_secciones(ctx: Escenario, lista: str) -> None:
    dado_el_curso_tiene_secciones(ctx, lista)


@given(parsers.re(r"que (?:las tres(?: secciones)?|las (?P<n>44|45) secciones) tienen su R-17 completo y el análisis del curso declarado"))
def dado_las_secciones_tienen_r17(ctx: Escenario, n: str | None) -> None:
    c = R.curso(ctx, R.CURSO)
    assert len(c.secciones) == (int(n) if n else 3) and all(s.declara for s in c.secciones)
    c.declara_analisis = True


@given(parsers.re(r"que (?:la )?sección (?P<numero>[0-9]{3}) tiene (?P<bajos>[0-9]+) calificados en los niveles 1 y 2 y "
                  r"(?P<altos>[0-9]+) en los niveles 3 y 4"))
def dado_seccion_con_conteos(ctx: Escenario, numero: str, bajos: str, altos: str) -> None:
    c = R.curso(ctx, R.CURSO)
    R.seccion_de(c, numero).cifras[c.pis[0]] = R.niveles(int(bajos), int(altos))


@given(parsers.re(r"que cada sección tiene (?P<bajos>[0-9]+) calificados en los niveles 1 y 2 y (?P<altos>[0-9]+) en los niveles 3 y 4"))
def dado_cada_seccion_con_conteos(ctx: Escenario, bajos: str, altos: str) -> None:
    c = R.curso(ctx, R.CURSO)
    for s in c.secciones:
        s.cifras[c.pis[0]] = R.niveles(int(bajos), int(altos))


@given("que la sección 903 subió su carga primero y la 901 la última")
def dado_orden_de_subida(ctx: Escenario) -> None:
    R.curso(ctx, R.CURSO).orden_de_subida = ["903", "902", "901"]


@given(parsers.re(r"que la sección 901 tiene 3, 5, 7 y 5 calificados en los niveles 1, 2, 3 y 4"))
def dado_cuatro_niveles(ctx: Escenario) -> None:
    c = R.curso(ctx, R.UNA)
    R.seccion_de(c, "901").cifras[c.pis[0]] = (3, 5, 7, 5, 0)


@given(parsers.re(r"que 999002 tiene en 2026-2 solo la sección 901, con su R-17 completo, y mide el PI 5\.1 con el nivel esperado "
                  r"(?P<n>[0-9])"))
def dado_una_seccion_con_nivel(ctx: Escenario, n: str) -> None:
    c = R.curso(ctx, R.UNA)
    c.pis = ["5.1"]
    c.secciones = [R.Seccion("901", conjunto=c.conjunto)]
    R.con_conjunto(c, nivel=int(n))


@given(parsers.re(r"que los 5 estudiantes de la 903 están todos SIN_EVIDENCIA en el PI 5\.1"))
def dado_903_sin_evidencia(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    assert R.seccion(c, "903").cifras["5.1"] == R.niveles(0, 0, 5)


@given(parsers.re(r"que en el PI (?P<pi>[0-9.]+) los estudiantes de las tres secciones están todos SIN_EVIDENCIA"))
def dado_pi_sin_evidencia(ctx: Escenario, pi: str) -> None:
    c = R.curso(ctx, R.CURSO)
    for s in c.secciones:
        s.cifras[pi] = R.niveles(0, 0, 5)


@given(parsers.re(r"que el plan de 999001 deja sin descripción del instrumento el PI 5\.1, que sigue con el instrumento "
                  r'"(?P<instrumento>[^"]+)"'))
def dado_sin_descripcion_del_instrumento(ctx: Escenario, instrumento: str) -> None:
    R.curso(ctx, R.CURSO).plan_pi["5.1"] = (None, instrumento, None)


@given(parsers.re(r'que la descripción del instrumento del PI 5\.1 de 999001 es "(?P<texto>[^"]+)"'))
def dado_descripcion_con_signo(ctx: Escenario, texto: str) -> None:
    c = R.curso(ctx, R.CURSO)
    descripcion, instrumento, _ = c.plan_pi.get("5.1", (None, "Informe de laboratorio", None))
    c.plan_pi["5.1"] = (descripcion, instrumento, texto)
    ctx.extras["texto_con_signo"] = texto


@given(parsers.re(r"que el PI (?P<pi>[0-9.]+) tiene (?P<a1>[0-9]+) y (?P<a2>[0-9]+) en la 901 y (?P<b1>[0-9]+) y (?P<b2>[0-9]+) en la 902"
                  r"(?: y (?P<c1>[0-9]+) y (?P<c2>[0-9]+) en la 903)?"))
def dado_pi_con_dos_secciones(ctx: Escenario, pi: str, a1: str, a2: str, b1: str, b2: str, c1: str | None, c2: str | None) -> None:
    c = R.curso(ctx, R.CURSO)
    R.seccion_de(c, "901").cifras[pi] = R.niveles(int(a1), int(a2))
    R.seccion_de(c, "902").cifras[pi] = R.niveles(int(b1), int(b2))
    if c1 is not None:
        R.seccion_de(c, "903").cifras[pi] = R.niveles(int(c1), int(c2))


@given(parsers.re(r"que el PI (?P<pi>[0-9.]+) tiene (?P<a1>[0-9]+) y (?P<a2>[0-9]+) en la 901, (?P<b1>[0-9]+) y (?P<b2>[0-9]+) en la 902 "
                  r"y (?P<c1>[0-9]+) y (?P<c2>[0-9]+) en la 903"))
def dado_pi_con_tres_secciones(ctx: Escenario, pi: str, a1: str, a2: str, b1: str, b2: str, c1: str, c2: str) -> None:
    dado_pi_con_dos_secciones(ctx, pi, a1, a2, b1, b2, c1, c2)


@given(parsers.re(r"que el conjunto de reglas (?:de las tres secciones )?tiene META_LOGRO (?P<m>[0-9]+)"))
def dado_conjunto_con_meta(ctx: Escenario, m: str) -> None:
    R.con_conjunto(R.curso(ctx, R.CURSO), meta=int(m) / 100)


@given(parsers.re(r"que el PI (?P<pi>[0-9.]+) logra (?P<l1>[0-9]+) de (?P<c1>[0-9]+) calificados y el PI (?P<pj>[0-9.]+) logra "
                  r"(?P<l2>[0-9]+) de (?P<c2>[0-9]+)"))
def dado_pi_logra(ctx: Escenario, pi: str, l1: str, c1: str, pj: str, l2: str, c2: str) -> None:
    c = R.curso(ctx, R.CURSO)
    _comprobar_logrados(c, pi, int(l1), int(c1))
    _comprobar_logrados(c, pj, int(l2), int(c2))


@given(parsers.re(r'que el análisis del curso declara (?:para el PI (?P<pi>[0-9.]+) )?la causa "(?P<causa>[^"]+)" y la acción "(?P<accion>[^"]+)"'))
def dado_analisis_con_textos(ctx: Escenario, pi: str | None, causa: str, accion: str) -> None:
    c = R.curso(ctx, R.CURSO)
    c.analisis[pi or c.pis[0]] = (causa, accion)


@given(parsers.re(r'que el análisis del curso declara para el PI (?P<pi>[0-9.]+) la causa "(?P<causa>[^"]+)" \[(?P<de_causa>[A-Z_]+(?:, [A-Z_]+)*)\] y la '
                  r'acción "(?P<accion>[^"]+)" \[(?P<de_accion>[A-Z_]+(?:, [A-Z_]+)*)\]'))
def dado_analisis_con_categorias(ctx: Escenario, pi: str, causa: str, de_causa: str, accion: str, de_accion: str) -> None:
    """Enmienda del 2026-12-11 (K5). El análisis del curso declara sus textos y las categorías de cada uno."""
    c = R.curso(ctx, R.CURSO)
    c.analisis[pi] = (causa, accion)
    c.categorias_analisis[pi] = (de_causa.split(", "), de_accion.split(", "))


@given(parsers.re(r'que declara para el PI (?P<pi>[0-9.]+) la causa "(?P<causa>[^"]+)" y la acción "(?P<accion>[^"]+)"'))
def dado_declara_para_el_pi(ctx: Escenario, pi: str, causa: str, accion: str) -> None:
    R.curso(ctx, R.CURSO).analisis[pi] = (causa, accion)


@given("que el análisis del curso declara en cada PI una causa y una acción de exactamente 800 caracteres")
def dado_analisis_de_800(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    for k, pi in enumerate(c.pis):
        c.analisis[pi] = (f"Causa {pi} " + "c" * (800 - len(f"Causa {pi} ")), f"Acción {pi} " + "a" * (800 - len(f"Acción {pi} ")))
        assert all(len(t) == 800 for t in c.analisis[pi])


@given(parsers.re(r"que la 901 declara en su R-17 la causa \"(?P<causa>[^\"]+)\""))
def dado_la_901_declara(ctx: Escenario, causa: str) -> None:
    c = R.curso(ctx, R.CURSO)
    R.seccion(c, "901").textos[c.pis[0]] = (causa, "Acción de la sección 901.")


@given(parsers.re(r'que la sección 901 declaró su R-17 como "Buena práctica", porque 16 de 20 llegan a la meta'))
def dado_la_901_buena_practica(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    assert R.cifras_de(c, R.seccion(c, "901"), "5.1")[2] == 16 and c.conjunto.meta == 0.8


# Un curso de una sección de 999002 (III_y_IV)

@given(parsers.re(r"que 999002 tiene en 2026-2 solo la sección 901, con (?P<bajos>[0-9]+) calificados en los niveles 1 y 2 y "
                  r"(?P<altos>[0-9]+) en los niveles 3 y 4, y META_LOGRO (?P<m>[0-9]+)"))
def dado_999002_con_cifras(ctx: Escenario, bajos: str, altos: str, m: str) -> None:
    c = R.curso(ctx, R.UNA)
    c.pis = ["5.1"]
    c.secciones = [R.Seccion("901", conjunto=c.conjunto)]
    R.con_conjunto(c, meta=int(m) / 100)
    c.secciones[0].cifras["5.1"] = R.niveles(int(bajos), int(altos))


@given(parsers.re(r'que su R-17 declara para el PI 5\.1 la causa "(?P<causa>[^"]+)" y la acción "(?P<accion>[^"]+)"'))
def dado_su_r17_declara(ctx: Escenario, causa: str, accion: str) -> None:
    c = R.curso(ctx, R.UNA)
    c.secciones[0].textos["5.1"] = (causa, accion)


# El plan de siete PI

@given("que el plan de 999001 en 2026-2 tiene los PI 4.1, 4.2, 4.3, 5.1, 5.2, 5.3 y 6.1")
def dado_plan_de_siete(ctx: Escenario) -> None:
    c = R.curso(ctx, R.CURSO)
    c.plan_pis = ["4.1", "4.2", "4.3", "5.1", "5.2", "5.3", "6.1"]
    c.pis = list(c.plan_pis)


@given(parsers.re(r"que las secciones (?P<lista>[0-9]{3} y [0-9]{3}) tienen una carga PUBLICADA y su declaración completa"))
def dado_secciones_con_su_carga(ctx: Escenario, lista: str) -> None:
    """Cada carga mide todos los PI del plan, que es lo que cuenta r17.disponibilidad() (abet.v_r17_por_pi trae una fila por PI del plan)."""
    c = R.curso(ctx, R.CURSO)
    assert c.plan_pis is not None, "el plan de siete PI se declara antes"
    for numero in numeros(lista):
        R.seccion_de(c, numero).pis = list(c.plan_pis)
    c.pis = list(c.plan_pis)


@given("que la lectura del plan del curso trae además el PI 6.1")
def dado_la_lectura_del_plan_trae_siete(ctx: Escenario) -> None:
    """La guarda de siete PI de la ruta 22 (AD-351) no se alcanza con datos, así que se fuerza lo que lee estado_del_curso().

    Con un plan por carrera, cada carga cuenta todos los PI del plan y un plan de siete PI ya da SUPERA_PLANTILLA en cada sección
    (409). Solo se amplía el plan que lee el estado, sin tocar r17.disponibilidad() ni ninguna otra función de producción.
    """
    from dataclasses import replace

    from abet_carga import analisis_curso

    original = analisis_curso.estado_del_curso

    def con_siete(*argumentos: Any, **opciones: Any) -> Any:
        estado = original(*argumentos, **opciones)
        plan = [*estado.cifras.plan, {"so": 6, "numero": 1, "pi": "6.1"}]
        return replace(estado, cifras=replace(estado.cifras, plan=plan))

    ctx.request.getfixturevalue("monkeypatch").setattr(analisis_curso, "estado_del_curso", con_siete)


def _plan_de_industrial(d: Any, mundo: dict[str, Any]) -> None:
    """999001 con los PI 1.1 y 2.1 del catálogo de Industrial en el plan de 2026-2, sin cargas de IND."""
    d.execute("INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
              " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
              " WHERE pe.codigo = '2026-2' AND cv.codigo = 'IND-2026' ON CONFLICT DO NOTHING")
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
              " WHERE cv.codigo = 'IND-2026' AND a.codigo = '999001' ON CONFLICT DO NOTHING")
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero IN (1, 2),"
              " abet.asignatura a WHERE cv.codigo = 'IND-2026' AND a.codigo = '999001' ON CONFLICT DO NOTHING")
    d.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
              " SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
              " FROM abet.periodo pe JOIN abet.catalogo_version cv ON cv.codigo = 'IND-2026' JOIN abet.asignatura a ON a.codigo = '999001'"
              " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo IN ('1.1', '2.1')"
              " WHERE pe.codigo = '2026-2'")


@given("que el plan de 999001 en 2026-2 trae además los PI 1.1 y 2.1 de la carrera IND, sin cargas de esa carrera")
def dado_el_plan_de_otra_carrera(ctx: Escenario) -> None:
    R.estado(ctx)["despues"].append(_plan_de_industrial)


@given("que el análisis del curso está declarado")
def dado_el_analisis_esta_declarado(ctx: Escenario) -> None:
    R.curso(ctx, R.CURSO).declara_analisis = True


@given(parsers.re(r"que el conjunto de reglas con META_LOGRO (?P<m>[0-9]+)"))
def dado_conjunto_con_meta_corto(ctx: Escenario, m: str) -> None:
    R.con_conjunto(R.curso(ctx, R.CURSO), meta=int(m) / 100)


# ---------------------------------------------------------------------------------------------------------------------
# Cuando
# ---------------------------------------------------------------------------------------------------------------------

@when(parsers.re(r"la coordinación (?:descarga|pide) el R-18 de (?P<codigo>[0-9]+)"))
def cuando_descarga_el_r18(ctx: Escenario, codigo: str) -> None:
    R.descargar(ctx, codigo)


@when("la coordinación descarga el R-18 de 999001 y el R-17 de cada una de sus tres secciones")
def cuando_descarga_con_los_r17(ctx: Escenario) -> None:
    R.descargar(ctx, R.CURSO)
    ctx.extras["r17"] = {n: R.r17_de(ctx, R.CURSO, n) for n in ("901", "902", "903")}


# ---------------------------------------------------------------------------------------------------------------------
# Lectura de celdas
# ---------------------------------------------------------------------------------------------------------------------

def hoja(ctx: Escenario, nombre: str | None = None) -> Any:
    """La hoja del libro entregado. Sin nombre usa la última que un paso nombró, I_y_II la primera vez."""
    nombre = nombre or ctx.extras.get("hoja_actual", HOJA_I)
    ctx.extras["hoja_actual"] = nombre
    return R.libro(ctx)[nombre]


def valor(ctx: Escenario, referencia: str, nombre: str | None = None) -> Any:
    celda = hoja(ctx, nombre)[referencia]
    ctx.extras["ultima_celda"] = (hoja(ctx, nombre).title, referencia)
    return celda.value


def esperado(texto: str) -> Any:
    """Un número del .feature como número, entero o decimal, y cualquier otro texto como texto."""
    if re.fullmatch(r"[0-9]+", texto):
        return int(texto)
    if re.fullmatch(r"[0-9]+\.[0-9]+", texto):
        return float(texto)
    return texto


def comparar(obtenido: Any, esperada: Any, donde: str) -> None:
    if isinstance(esperada, float):
        assert isinstance(obtenido, (int, float)) and not isinstance(obtenido, bool), f"{donde} vale {obtenido!r}"
        assert abs(float(obtenido) - esperada) < 1e-9, f"{donde} vale {obtenido!r} y se esperaba {esperada!r}"
    elif isinstance(esperada, int):
        assert isinstance(obtenido, int) and not isinstance(obtenido, bool), f"{donde} vale {obtenido!r}"
        assert obtenido == esperada, f"{donde} vale {obtenido!r} y se esperaba {esperada!r}"
    else:
        assert obtenido == esperada, f"{donde} vale {obtenido!r} y se esperaba {esperada!r}"


def sin_valor(ctx: Escenario, referencia: str, nombre: str | None = None) -> None:
    obtenido = valor(ctx, referencia, nombre)
    assert obtenido in (None, ""), f"{referencia} trae {obtenido!r} y se esperaba una celda vacía"


# Los «Entonces» que empiezan por la referencia de una celda («B7 de "I_y_II" dice…», «H28 e I28 están vacías…») pasan por un solo paso,
# que busca entre los manejadores el primero cuyo patrón cubre todo el texto. Así dos frases parecidas nunca compiten por el mismo texto.
MANEJADORES: list[tuple[re.Pattern[str], Any]] = []
REF = r"[A-Z]{1,2}[0-9]+"
DE_HOJA = r'(?: de "(?P<hoja>[^"]+)")?'


def manejador(patron: str) -> Any:
    """Registra la función como manejadora de los textos que cubre el patrón completo."""
    def registrar(funcion: Any) -> Any:
        MANEJADORES.append((re.compile(patron, re.S), funcion))
        return funcion
    return registrar


@then(parsers.re(rf"(?P<texto>{REF}(?::{REF})?(?:,| ).*)"))
def entonces_empieza_con_una_celda(ctx: Escenario, texto: str) -> None:
    for patron, funcion in MANEJADORES:
        if (m := patron.fullmatch(texto)):
            funcion(ctx, **m.groupdict())
            return
    raise AssertionError(f"ningún manejador cubre «{texto}»")


_CLAUSULA = rf'{REF}(?: de "[^"]+")?(?: dice "[^"]*"| guarda (?:"[^"]*" como texto|[0-9.]+(?: con formato "[^"]+")?))'
_UNA = re.compile(rf'(?P<ref>{REF})(?: de "(?P<hoja>[^"]+)")?(?P<verbo> dice | guarda )(?P<resto>"[^"]*"(?: como texto)?|[0-9.]+(?: con formato "[^"]+")?)')


@manejador(rf"(?P<cadena>{_CLAUSULA}(?:(?:, | y ){_CLAUSULA})*)(?:, porque .*| \(propuesta\))?")
def manejador_de_clausulas(ctx: Escenario, cadena: str) -> None:
    """Cada «REF dice "t"», «REF guarda n con formato "f"» o «REF guarda "t" como texto» de la cadena."""
    dichas = 0
    for m in _UNA.finditer(cadena):
        dichas += 1
        nombre = m["hoja"]
        ref, resto = m["ref"], m["resto"]
        celda = hoja(ctx, nombre)[ref]
        ctx.extras["ultima_celda"] = (celda.parent.title, ref)
        if m["verbo"] == " dice ":
            comparar(celda.value, re.match(r'"([^"]*)"', resto)[1], ref)
        elif resto.startswith('"'):
            assert celda.value == re.match(r'"([^"]*)"', resto)[1], (ref, celda.value)
            assert celda.data_type == "s", (ref, celda.data_type)
        else:
            numero = re.match(r"[0-9.]+", resto)[0]
            comparar(celda.value, esperado(numero), ref)
            if (f := re.search(r'con formato "([^"]+)"', resto)) is not None:
                assert celda.number_format == f[1], f"{ref} tiene el formato {celda.number_format!r} y se esperaba {f[1]!r}"
    assert dichas >= 1


@manejador(rf'(?P<ref>{REF}){DE_HOJA} tiene el tipo de dato texto y el mismo texto')
def manejador_texto_con_signo(ctx: Escenario, ref: str, hoja: str | None) -> None:
    celda = globals()["hoja"](ctx, hoja)[ref]
    ctx.extras["ultima_celda"] = (celda.parent.title, ref)
    assert celda.value == ctx.extras["texto_con_signo"] and celda.data_type == "s", (celda.value, celda.data_type)


@manejador(rf'(?P<ref>{REF}){DE_HOJA} está vacía y no dice "None" ni "Sin descripción"')
def manejador_vacia_sin_none(ctx: Escenario, ref: str, hoja: str | None) -> None:
    sin_valor(ctx, ref, hoja)


@then("openpyxl no la lee como fórmula")
def entonces_no_es_formula(ctx: Escenario) -> None:
    nombre, ref = ctx.extras["ultima_celda"]
    celda = R.libro(ctx)[nombre][ref]
    assert celda.data_type == "s" and celda.data_type != "f", (celda.value, celda.data_type)


@then(parsers.re(r'ninguna celda de "(?P<hoja>[^"]+)" dice "(?P<texto>[^"]+)"'))
def entonces_ninguna_celda_dice(ctx: Escenario, hoja: str, texto: str) -> None:
    ctx.extras["hoja_actual"] = hoja
    for celda in R.todas_las_celdas(R.libro(ctx)[hoja]):
        assert texto not in str(celda.value), f"{hoja}!{celda.coordinate} dice {celda.value!r}"


@then(parsers.re(r"la respuesta es (?P<codigo>[0-9]+) con el detail \"(?P<detail>[^\"]+)\"(?: \(propuesta\))?"))
def entonces_respuesta_con_detail(ctx: Escenario, codigo: str, detail: str) -> None:
    assert ctx.respuesta.status_code == int(codigo), (ctx.respuesta.status_code, ctx.respuesta.text)
    assert ctx.respuesta.json() == {"detail": detail}


@then(parsers.re(r"la respuesta no es un archivo \.xlsx(?P<resto> y no trae Content-Disposition)?"))
def entonces_no_es_un_xlsx(ctx: Escenario, resto: str | None) -> None:
    assert not ctx.respuesta.headers.get("content-type", "").startswith("application/vnd.openxmlformats")
    assert ctx.respuesta.content[:2] != b"PK"
    if resto:
        assert "content-disposition" not in {k.lower() for k in ctx.respuesta.headers}


def texto_de(celda: Any) -> str:
    return "" if celda.value is None else str(celda.value)
