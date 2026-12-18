"""Pasos de los cinco .feature del Back de la spec 027, con pytest-bdd en español (T871, US-362 a US-366).

Los .feature mandan. Cada «Entonces» se comprueba contra la API real con el rol de la aplicación, la base desechable de
tests/cluster_desechable.py (la de la spec 011, que trae 2026-1) y esperados escritos a mano desde el .feature, sin dobles del sistema
bajo prueba. Todo es inventado: cuentas de example.invalid, alumnos de 99000001 a 99000024 y el curso 999201.

- ruta_32_de_los_evaluados, quien_cuenta_como_evaluado, plantilla_del_curso y ruta_33_guardar_el_avance parten de los mismos Antecedentes:
  la 410 de 450002 con 13 filas y 11 aceptadas. Cada paso Dado arma lo suyo en la base del escenario, que se borra al terminar.
- trabajos_en_la_ruta_17 arma las secciones 410, 416, 417 y 418, cada una con la carga y la revisión que dice su Antecedente.
- Los 78 escenarios @delegado_a_vitest de los otros trece .feature no se enlazan aquí: los prueba Vitest en el Front.
"""

from __future__ import annotations

import logging
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

import openpyxl
import psycopg
import pytest
from psycopg import errors
from psycopg.conninfo import make_conninfo
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import r17, trabajos

pytestmark = pytest.mark.base
A = sys.modules["api_de_prueba"]
C = sys.modules["cargas_de_prueba"]
# Las fixtures de la base y de la API de tests/api_de_prueba.py: los datos de 2026-2 y los de varias secciones, sin semillas de la spec 027.
plantilla, base, api = A.plantilla, A.base, A.api
RAIZ = Path(__file__).resolve().parents[3]
DIR = "specs/027-trabajos-de-los-alumnos/aceptacion/"
F32 = DIR + "ruta_32_de_los_evaluados.feature"
FQ = DIR + "quien_cuenta_como_evaluado.feature"
FP = DIR + "plantilla_del_curso.feature"
F33 = DIR + "ruta_33_guardar_el_avance.feature"
F17 = DIR + "trabajos_en_la_ruta_17.feature"
PERIODO = "2026-2"
PIS = ("5.1", "5.2", "5.3")
# Los niveles de las 11 aceptadas de la 410, de 99000001 a 99000011. 99000001 trae 4, 3 y 3 y 99000004 trae 2, 3 y 4, como dice el .feature.
NIVELES_410 = [(4, 3, 3), (3, 2, 1), (2, 4, 3), (2, 3, 4), (1, 1, 2), (3, 3, 3), (4, 4, 4), (2, 2, 1), (1, 3, 2), (4, 2, 3), (3, 1, 4)]
# La 412 anterior a la regla 3: cinco con los tres niveles, 99000006 con 3 y 2 y sin evidencia en 5.3, y 99000007 sin evidencia en los tres.
FILAS_412 = [(3, 3, 3), (2, 4, 3), (4, 4, 2), (1, 2, 3), (3, 1, 4), (3, 2, None), (None, None, None)]
CODIGO_AJENO = re.compile(r"990000(?:0[1-9]|1[0-3])")
DETALLE_403 = "La sección no está a su cargo."


# --- Los escenarios, uno por título del .feature ---

@scenario(F32, "El profesor recibe sus 11 evaluados en el orden del R-17 y sin los 2 rechazados")
def test_f32_1_el_profesor_recibe_sus_11_evaluados_en_el_orden_del_r_17_y_sin_los_2_rechazados() -> None:
    """US-362, escenario 1."""


@scenario(F32, "El nivel de cada evaluado es el de su R-17")
def test_f32_2_el_nivel_de_cada_evaluado_es_el_de_su_r_17() -> None:
    """US-362, escenario 2."""


@scenario(F32, "La coordinación que dicta la sección recibe la lista")
def test_f32_3_la_coordinacion_que_dicta_la_seccion_recibe_la_lista() -> None:
    """US-362, escenario 3."""


@scenario(F32, "Sin la sección a su cargo la ruta 32 responde 403")
def test_f32_4_sin_la_seccion_a_su_cargo_la_ruta_32_responde_403() -> None:
    """US-362, escenario 4."""


@scenario(F32, "La sección sin carga publicada responde 409")
def test_f32_5_la_seccion_sin_carga_publicada_responde_409() -> None:
    """US-362, escenario 5."""


@scenario(F32, "La respuesta trae solo las claves de su lista cerrada y la plantilla vigente")
def test_f32_6_la_respuesta_trae_solo_las_claves_de_su_lista_cerrada_y_la_plantilla_vigente() -> None:
    """US-362, escenario 6."""


@scenario(F32, "Cada PI trae su descripción, su instrumento y sus descriptores de la rúbrica general")
def test_f32_8_cada_pi_trae_su_descripcion_su_instrumento_y_sus_descriptores() -> None:
    """US-362, escenario 8 (enmienda del 2026-12-18)."""


@scenario(F32, "Un PI sin estadío en la malla trae estadio null")
def test_f32_9_un_pi_sin_estadio_en_la_malla_trae_estadio_null() -> None:
    """US-362, escenario 9 (AD-469 enmendada)."""


@scenario(F32, "El registro anota la lectura sin ningún código")
def test_f32_7_el_registro_anota_la_lectura_sin_ningun_codigo() -> None:
    """US-362, escenario 7."""


@scenario(FQ, "Un alumno con nivel en 2 de 3 PI es evaluado y su tercer nivel va vacío")
def test_fq_1_un_alumno_con_nivel_en_2_de_3_pi_es_evaluado_y_su_tercer_nivel_va_vacio() -> None:
    """US-363, escenario 1."""


@scenario(FQ, "Un alumno sin ningún CALIFICADO no es evaluado")
def test_fq_2_un_alumno_sin_ningun_calificado_no_es_evaluado() -> None:
    """US-363, escenario 2."""


@scenario(FQ, "Con la regla 3 los evaluados son todos los aceptados")
def test_fq_3_con_la_regla_3_los_evaluados_son_todos_los_aceptados() -> None:
    """US-363, escenario 3."""


@scenario(FQ, "Una carga sin evaluados responde 200 con la lista vacía")
def test_fq_4_una_carga_sin_evaluados_responde_200_con_la_lista_vacia() -> None:
    """US-363, escenario 4."""


@scenario(FQ, "La cuenta de la función de evaluados es la de Q27")
def test_fq_5_la_cuenta_de_la_funcion_de_evaluados_es_la_de_q27() -> None:
    """US-363, escenario 5."""


@scenario(FP, "Un curso sin plantilla usa la general")
def test_fp_1_un_curso_sin_plantilla_usa_la_general() -> None:
    """US-364, escenario 1."""


@scenario(FP, "Un curso con plantilla propia en el periodo usa la suya en su orden")
def test_fp_2_un_curso_con_plantilla_propia_en_el_periodo_usa_la_suya_en_su_orden() -> None:
    """US-364, escenario 2."""


@scenario(FP, "La plantilla del curso sin periodo vale para todos sus periodos")
def test_fp_3_la_plantilla_del_curso_sin_periodo_vale_para_todos_sus_periodos() -> None:
    """US-364, escenario 3."""


@scenario(FP, "La versión más alta de la plantilla manda")
def test_fp_4_la_version_mas_alta_de_la_plantilla_manda() -> None:
    """US-364, escenario 4."""


@scenario(FP, "Una pieza con un tipo fuera de la lista se rechaza al cargarla")
def test_fp_5_una_pieza_con_un_tipo_fuera_de_la_lista_se_rechaza_al_cargarla() -> None:
    """US-364, escenario 5."""


@scenario(FP, "Una pieza cuyo nombre empieza con Rubrica se rechaza")
def test_fp_8_una_pieza_cuyo_nombre_empieza_con_rubrica_se_rechaza() -> None:
    """US-364, escenario 8 (enmienda del 2026-12-18)."""


@scenario(FP, "Una pieza con un nombre de ocho cifras se rechaza")
def test_fp_6_una_pieza_con_un_nombre_de_ocho_cifras_se_rechaza() -> None:
    """US-364, escenario 6."""


@scenario(FP, "El rol de la aplicación no escribe plantillas")
def test_fp_7_el_rol_de_la_aplicacion_no_escribe_plantillas() -> None:
    """US-364, escenario 7."""


@scenario(F33, "Guardar 11 de 11 deja la revisión con su fecha, sus cuentas y su usuario")
def test_f33_1_guardar_11_de_11_deja_la_revision_con_su_fecha_sus_cuentas_y_su_usuario() -> None:
    """US-365, escenario 1."""


@scenario(F33, "El servidor calcula los evaluados y si la revisión está completa")
def test_f33_2_el_servidor_calcula_los_evaluados_y_si_la_revision_esta_completa() -> None:
    """US-365, escenario 2."""


@scenario(F33, "Una pieza obligatoria sin cubrir a todos deja la revisión incompleta")
def test_f33_3_una_pieza_obligatoria_sin_cubrir_a_todos_deja_la_revision_incompleta() -> None:
    """US-365, escenario 3."""


@scenario(F33, "Un cuerpo fuera de la lista cerrada da 422 y no guarda nada")
def test_f33_4_un_cuerpo_fuera_de_la_lista_cerrada_da_422_y_no_guarda_nada() -> None:
    """US-365, escenario 4."""


@scenario(F33, "Una carga que dejó de ser la publicada da 409 con reemplazada_por")
def test_f33_5_una_carga_que_dejo_de_ser_la_publicada_da_409_con_reemplazada_por() -> None:
    """US-365, escenario 5."""


@scenario(F33, "Una plantilla cambiada da 409")
def test_f33_6_una_plantilla_cambiada_da_409() -> None:
    """US-365, escenario 6."""


@scenario(F33, "Una sección sin evaluados da 409")
def test_f33_7_una_seccion_sin_evaluados_da_409() -> None:
    """US-365, escenario 7."""


@scenario(F33, "La coordinación sin fila en la sección recibe 403")
def test_f33_8_la_coordinacion_sin_fila_en_la_seccion_recibe_403() -> None:
    """US-365, escenario 8."""


@scenario(F33, "La respuesta y el registro no traen ningún código")
def test_f33_9_la_respuesta_y_el_registro_no_traen_ningun_codigo() -> None:
    """US-365, escenario 9."""


@scenario(F17, "Una sección sin carga publicada lleva trabajos nulo")
def test_f17_1_una_seccion_sin_carga_publicada_lleva_trabajos_nulo() -> None:
    """US-366, escenario 1."""


@scenario(F17, "Una sección publicada sin revisión dice SIN_REVISAR con sus evaluados")
def test_f17_2_una_seccion_publicada_sin_revision_dice_sin_revisar_con_sus_evaluados() -> None:
    """US-366, escenario 2."""


@scenario(F17, "La última revisión manda")
def test_f17_3_la_ultima_revision_manda() -> None:
    """US-366, escenario 3."""


@scenario(F17, "Un reemplazo de la carga deja REVISAR_DE_NUEVO")
def test_f17_4_un_reemplazo_de_la_carga_deja_revisar_de_nuevo() -> None:
    """US-366, escenario 4."""


@scenario(F17, "Una plantilla nueva deja REVISAR_DE_NUEVO")
def test_f17_5_una_plantilla_nueva_deja_revisar_de_nuevo() -> None:
    """US-366, escenario 5."""


@scenario(F17, "Las claves de cada sección son las de hoy más trabajos")
def test_f17_6_las_claves_de_cada_seccion_son_las_de_hoy_mas_trabajos() -> None:
    """US-366, escenario 6."""


@scenario(F17, "La respuesta de la ruta 17 no trae códigos")
def test_f17_7_la_respuesta_de_la_ruta_17_no_trae_codigos() -> None:
    """US-366, escenario 7."""


# --- Fixture y ayudas ---

@pytest.fixture
def caso(api, caplog):
    caplog.set_level(logging.DEBUG)
    return {"api": api, "d": api.dueno, "clientes": {}, "respuesta": None, "caplog": caplog, "cuerpo": None, "antes": None}


def _d(caso):
    return caso["d"]


def _cliente(caso, correo):
    if correo not in caso["clientes"]:
        caso["clientes"][correo] = caso["api"].sesion(correo)
    return caso["clientes"][correo]


def _seccion(caso, numero, asignatura="450002", periodo=PERIODO):
    return C.seccion(_d(caso), asignatura, numero, periodo)


def _carga_publicada(caso, numero, asignatura="450002", periodo=PERIODO):
    return int(C.uno(_d(caso), "SELECT carga_id FROM abet.carga WHERE seccion_id = %s AND estado = 'PUBLICADA'",
                     (_seccion(caso, numero, asignatura, periodo),)))


def _profesor(caso, correo, numero, asignatura="450002", periodo=PERIODO, rol="PROFESOR"):
    """Cuenta inventada activa con su fila en acceso.docente_seccion de la sección."""
    usuario = C.uno(_d(caso), "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, %s)"
                              " ON CONFLICT (correo) DO UPDATE SET activo = true RETURNING usuario_id", (correo, rol))
    _d(caso).execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                     (usuario, _seccion(caso, numero, asignatura, periodo)))
    return int(usuario)


def _publicar_410(caso, *, reemplaza=None, nombre="trabajos_027_410.xlsx"):
    """La 410 de 13 filas: 11 aceptadas con los niveles de NIVELES_410 y 2 rechazadas, que no dejan alumno ni medición.

    Sin `reemplaza`, la carga PUBLICADA que ya traen los datos sintéticos de la 410 pasa a REEMPLAZADA, como en un reemplazo real.
    """
    C.plan(_d(caso), "450002", PIS)
    if reemplaza is None:
        fila = _d(caso).execute("SELECT carga_id FROM abet.carga WHERE seccion_id = %s AND estado = 'PUBLICADA'", (_seccion(caso, "410"),)).fetchone()
        reemplaza = None if fila is None else int(fila[0])
    filas = [C.Fila(2 + i, str(99000001 + i), niveles) for i, niveles in enumerate(NIVELES_410)]
    return C.publicar(_d(caso), asignatura="450002", numero="410", pis=PIS, filas=filas, nombre_archivo=nombre, reemplaza=reemplaza,
                      rechazos_de_fila=[(13, "5.1", "NIVEL_FUERA_DE_ESCALA"), (14, None, "CODIGO_INVALIDO")])


def _publicar_filas(caso, numero, filas, *, correo, nombre, estado="PUBLICADA", reemplaza=None):
    C.plan(_d(caso), "450002", PIS)
    return C.publicar(_d(caso), asignatura="450002", numero=numero, pis=PIS, subida_por=correo, nombre_archivo=nombre,
                      filas=[C.Fila(2 + i, str(99000001 + i), niveles) for i, niveles in enumerate(filas)], estado=estado,
                      reemplaza=reemplaza)


def _general(caso):
    return int(C.uno(_d(caso), "SELECT plantilla_id FROM abet.plantilla_trabajos WHERE asignatura_id IS NULL AND periodo_id IS NULL"))


def _sin_acento(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def _plantilla(caso, asignatura, periodo, version, piezas):
    """Plantilla propia del curso (periodo None vale para todos), con piezas (orden, rótulo, tipos, obligatoria, modo)."""
    plantilla_id = int(C.uno(_d(caso), "INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)"
                                       " SELECT a.asignatura_id, p.periodo_id, %s FROM abet.asignatura a"
                                       " LEFT JOIN abet.periodo p ON p.codigo = %s WHERE a.codigo = %s RETURNING plantilla_id",
                             (version, periodo, asignatura)))
    for orden, rotulo, tipos, obligatoria, modo in piezas:
        _d(caso).execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                         " VALUES (%s, %s, %s, %s, %s, %s, %s)",
                         (plantilla_id, orden, _sin_acento(rotulo), rotulo, tipos, obligatoria, modo))
    return plantilla_id


def _revision(caso, carga_id, plantilla_id, evaluados, ligados, trabajos_, cuentas, correo):
    """Revisión guardada por el dueño, como la que dejó la ruta 33 en el pasado del escenario."""
    revision_id = int(C.uno(_d(caso), "INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos,"
                                      " completa, guardada_por) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING revision_id",
                            (carga_id, plantilla_id, evaluados, ligados, trabajos_, ligados == evaluados and cuentas[0] == evaluados,
                             C.usuario(_d(caso), correo))))
    for orden, cuenta in enumerate(cuentas, 1):
        _d(caso).execute("INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta) VALUES (%s, %s, %s, %s)",
                         (revision_id, plantilla_id, orden, cuenta))
    return revision_id


def _curso_999201(caso):
    """El curso inventado 999201 de Ambiental, con plan de medición de 5.1 y 5.2 en 2026-1 y 2026-2, y sus secciones por pedido."""
    d = _d(caso)
    d.execute("INSERT INTO abet.asignatura (codigo, nombre) VALUES ('999201', 'Curso Inventado de Plantillas')")
    d.execute("INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
              " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
              " WHERE pe.codigo IN ('2026-1', '2026-2') AND cv.codigo = 'AMB-2026' ON CONFLICT DO NOTHING")
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
              " WHERE cv.codigo = 'AMB-2026' AND a.codigo = '999201'")
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero = 5"
              " JOIN abet.asignatura a ON a.codigo = '999201' WHERE cv.codigo = 'AMB-2026'")
    for periodo in ("2026-1", "2026-2"):
        d.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
                  " SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
                  " FROM abet.periodo pe JOIN abet.asignatura a ON a.codigo = '999201'"
                  " JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026'"
                  " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo IN ('5.1', '5.2')"
                  " WHERE pe.codigo = %s", (periodo,))


def _publicar_999201(caso, numero, periodo, correo, desde):
    _profesor_antes = C.uno(_d(caso), "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'PROFESOR')"
                                      " ON CONFLICT (correo) DO UPDATE SET activo = true RETURNING usuario_id", (correo,))
    assert _profesor_antes
    C.publicar(_d(caso), asignatura="999201", numero=numero, pis=("5.1", "5.2"), periodo=periodo, subida_por=correo,
               nombre_archivo=f"trabajos_027_999201_{periodo}_{numero}.xlsx",
               filas=[C.Fila(2 + i, str(desde + i), (3, 2 + i % 2)) for i in range(4)])
    _profesor(caso, correo, numero, "999201", periodo)


def _pedir(caso, correo, numero, asignatura="450002", periodo=PERIODO):
    caso["caplog"].clear()
    caso["respuesta"] = _cliente(caso, correo).get(f"/api/secciones/{_seccion(caso, numero, asignatura, periodo)}/trabajos")
    return caso["respuesta"]


def _json(caso, estado=200):
    assert caso["respuesta"].status_code == estado, caso["respuesta"].text
    return caso["respuesta"].json()


def _registro(caso):
    """Mensajes del registro de la API (logger abet.api), sin los del arnés ni los del cliente HTTP."""
    return [r.getMessage() for r in caso["caplog"].records if r.name == "abet.api"]


def _lineas(caso, evento):
    return [m for m in _registro(caso) if f"evento={evento}" in m]


# --- Antecedentes ---

@given("la asignatura 450002 con la sección 410 de 2026-2 y su carga PUBLICADA, con 13 filas en el export y 11 aceptadas")
def seccion_410_publicada(caso):
    carga_id = _publicar_410(caso)
    assert _d(caso).execute("SELECT filas_de_datos, filas_aceptadas, filas_rechazadas, estado FROM abet.carga WHERE carga_id = %s",
                            (carga_id,)).fetchone() == (13, 11, 2, "PUBLICADA")


@given("las aceptadas son 99000001 a 99000011, cada una con nivel en los PI 5.1, 5.2 y 5.3, y 99000012 y 99000013 fueron rechazadas")
def aceptadas_de_la_410(caso):
    filas = _d(caso).execute("SELECT e.codigo, count(*) FILTER (WHERE m.estado_evidencia = 'CALIFICADO') FROM abet.medicion m"
                             " JOIN abet.estudiante e USING (estudiante_id) WHERE m.carga_id = %s GROUP BY e.codigo ORDER BY e.codigo",
                             (_carga_publicada(caso, "410"),)).fetchall()
    assert filas == [(str(99000001 + i), 3) for i in range(11)]


@given("99000001 tiene los niveles 4, 3 y 3 y 99000004 tiene los niveles 2, 3 y 4")
def niveles_de_dos(caso):
    niveles = dict(_d(caso).execute(
        "SELECT e.codigo, array_agg(m.nivel_original ORDER BY p.numero) FROM abet.medicion m JOIN abet.estudiante e USING (estudiante_id)"
        " JOIN abet.pi p USING (pi_id) WHERE m.carga_id = %s GROUP BY e.codigo", (_carga_publicada(caso, "410"),)).fetchall())
    assert niveles["99000001"] == [4, 3, 3] and niveles["99000004"] == [2, 3, 4]


@given("profesor.410@example.invalid dicta la 410")
def profesor_410(caso):
    _profesor(caso, "profesor.410@example.invalid", "410")


@given("profesor.411@example.invalid dicta la 411 de 450002 en 2026-2")
def profesor_411(caso):
    _profesor(caso, "profesor.411@example.invalid", "411")


@given("coordinacion.dicta@example.invalid, COORDINADOR, dicta también la 410")
def coordinacion_que_dicta(caso):
    usuario = _profesor(caso, "coordinacion.dicta@example.invalid", "410", rol="COORDINADOR")
    _d(caso).execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id) SELECT %s, carrera_id FROM abet.carrera"
                     " WHERE codigo = 'AMB'", (usuario,))


@given(parsers.re(r"coordinacion\.ambiental@example\.invalid coordina 450002 en 2026-2(?: sin fila en la 410)?"))
def coordinacion_ambiental(caso):
    usuario = C.coordinar_en_026(_d(caso), "coordinacion.ambiental@example.invalid", "450002", periodo=PERIODO)
    assert _d(caso).execute("SELECT count(*) FROM acceso.docente_seccion WHERE usuario_id = %s", (usuario,)).fetchone()[0] == 0


@given("la 413 de 450002 en 2026-2 sin ninguna carga publicada, dictada por profesor.413@example.invalid")
def seccion_413(caso):
    _profesor(caso, "profesor.413@example.invalid", "413")
    assert _d(caso).execute("SELECT count(*) FROM abet.carga WHERE seccion_id = %s", (_seccion(caso, "413"),)).fetchone()[0] == 0


@given("la 412 de 450002 en 2026-2 con carga PUBLICADA anterior a la regla 3, dictada por profesor.412@example.invalid, con los PI 5.1, 5.2 y 5.3")
def seccion_412(caso):
    _profesor(caso, "profesor.412@example.invalid", "412")
    C.plan(_d(caso), "450002", PIS)


@given("en la 412 las filas 99000001 a 99000005 traen nivel en los tres PI, 99000006 está CALIFICADO en 5.1 y 5.2 con niveles 3 y 2 y "
       "SIN_EVIDENCIA en 5.3, y 99000007 está SIN_EVIDENCIA en los tres")
def filas_de_la_412(caso):
    _publicar_filas(caso, "412", FILAS_412, correo="profesor.412@example.invalid", nombre="trabajos_027_412_feature.xlsx")


@given(parsers.re(r"la 414 de 450002 en 2026-2 con carga PUBLICADA(?:,| y) (?:dictada por profesor\.414@example\.invalid, con 4 filas aceptadas y todas "
                  r"SIN_EVIDENCIA|4 filas todas SIN_EVIDENCIA, dictada por profesor\.414@example\.invalid)"))
def seccion_414(caso):
    _profesor(caso, "profesor.414@example.invalid", "414")
    _publicar_filas(caso, "414", [(None, None, None)] * 4, correo="profesor.414@example.invalid", nombre="trabajos_027_414.xlsx")


@given("una plantilla de prueba de 450002 en 2026-2, versión 1, con las piezas 1 «Trabajo» obligatoria y 2 «Bitácora» no obligatoria")
def plantilla_de_prueba(caso):
    caso["plantilla_v1"] = C.plantilla_de_prueba_027(_d(caso))
    plantilla = trabajos.plantilla_vigente(_d(caso), *_ids_de_450002(caso))
    assert (plantilla.plantilla_id, plantilla.version) == (caso["plantilla_v1"], 1)
    assert [(p.orden, p.pieza, p.rotulo, p.obligatoria) for p in plantilla.piezas] == [(1, "Trabajo", "Trabajo", True),
                                                                                         (2, "Bitacora", "Bitácora", False)]


@given("la versión 2 de la plantilla de prueba de 450002 en 2026-2, creada después de que el profesor abrió la pantalla")
def plantilla_de_prueba_dos(caso):
    caso["plantilla"] = C.plantilla_de_prueba_027(_d(caso), version=2)


def _ids_de_450002(caso, codigo="450002"):
    return (int(C.uno(_d(caso), "SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s", (codigo,))),
            int(C.uno(_d(caso), "SELECT periodo_id FROM abet.periodo WHERE codigo = %s", (PERIODO,))))


@given("ninguna revisión guardada")
def ninguna_revision(caso):
    assert _d(caso).execute("SELECT count(*) FROM abet.revision_trabajos").fetchone()[0] == 0


@given("el curso 999201 «Curso Inventado de Plantillas» con la sección 801 de 2026-2, carga PUBLICADA y 4 alumnos evaluados, "
       "dictada por profesor.801@example.invalid")
def curso_999201(caso):
    _curso_999201(caso)
    _publicar_999201(caso, "801", PERIODO, "profesor.801@example.invalid", 99000021)
    assert len(trabajos.evaluados(_d(caso), _carga_publicada(caso, "801", "999201")).filas) == 4


@given("ninguna plantilla propia para 450002 ni para 999201")
def sin_plantilla_propia(caso):
    assert _d(caso).execute("SELECT count(*) FROM abet.plantilla_trabajos WHERE asignatura_id IS NOT NULL").fetchone()[0] == 0


_PIEZA = re.compile(r"«(?P<rotulo>[^»]+)» en el (?:orden )?(?P<orden>\d) \((?P<obligatoria>no obligatoria|obligatoria), "
                    r"modo (?P<modo>[A-Z]+), tipos? (?P<tipos>[^)]+)\)")


@given(parsers.re(r"una plantilla de 999201 en 2026-2, versión 1, con (?P<piezas>«Informe» en el orden 1 .+)"))
def plantilla_de_999201_con_tres(caso, piezas):
    datos = [(int(m["orden"]), m["rotulo"], re.split(r", | y ", m["tipos"]), m["obligatoria"] == "obligatoria", m["modo"])
             for m in _PIEZA.finditer(piezas)]
    assert [d[0] for d in datos] == [1, 2, 3]
    caso["plantilla"] = _plantilla(caso, "999201", PERIODO, 1, datos)


@given("una plantilla de 999201 sin periodo, versión 1, con la pieza «Informe» obligatoria")
def plantilla_sin_periodo(caso):
    caso["plantilla"] = _plantilla(caso, "999201", None, 1, [(1, "Informe", ["pdf"], True, "LIBRE")])


@given("la sección 701 de 999201 en 2026-1 con carga PUBLICADA, dictada por profesor.701@example.invalid")
def seccion_701(caso):
    _publicar_999201(caso, "701", "2026-1", "profesor.701@example.invalid", 99000031)


@given("dos plantillas de 999201 en 2026-2, la versión 1 con la pieza «Informe» y la versión 2 con las piezas «Informe» y «Modelo»")
def dos_plantillas(caso):
    _plantilla(caso, "999201", PERIODO, 1, [(1, "Informe", ["pdf"], True, "LIBRE")])
    caso["plantilla"] = _plantilla(caso, "999201", PERIODO, 2, [(1, "Informe", ["pdf"], True, "LIBRE"), (2, "Modelo", ["zip"], True, "GRUPO")])


# --- Cuando de la ruta 32 ---

@when(parsers.re(r"(?P<correo>\S+@example\.invalid) pide la ruta 32 de la (?P<numero>\d+)"))
def pide_la_ruta_32(caso, correo, numero):
    _pedir(caso, correo, numero, "999201" if numero == "801" else "450002")


@when("profesor.801@example.invalid pide la ruta 32 de la 801 y profesor.701@example.invalid pide la de la 701")
def pide_las_dos(caso):
    caso["respuestas"] = [_pedir(caso, "profesor.801@example.invalid", "801", "999201"),
                          _pedir(caso, "profesor.701@example.invalid", "701", "999201", "2026-1")]


# --- Entonces de la ruta 32 ---

@then(parsers.re(r"la respuesta es (?P<estado>\d+)"))
def la_respuesta_es(caso, estado):
    assert caso["respuesta"].status_code == int(estado), caso["respuesta"].text


@then(parsers.re(r"la respuesta es (?P<estado>\d+) con el texto «(?P<texto>[^»]+)»"))
def la_respuesta_es_con_texto(caso, estado, texto):
    assert caso["respuesta"].status_code == int(estado), caso["respuesta"].text
    assert caso["respuesta"].json() == {"detail": texto}


@then(parsers.re(r"la respuesta es 409 con el código (?P<codigo>[A-Z_]+)(?: y el texto «(?P<texto>[^»]+)»)?"))
def la_respuesta_es_409(caso, codigo, texto):
    assert caso["respuesta"].status_code == 409, caso["respuesta"].text
    cuerpo = caso["respuesta"].json()
    assert cuerpo["codigo"] == codigo
    if texto is not None:
        assert cuerpo["detail"] == texto
    caso["409"] = cuerpo


@then(parsers.re(r"el texto es «(?P<texto>[^»]+)»"))
def el_texto_es(caso, texto):
    assert caso["409"]["detail"] == texto


@then("el cuerpo no trae ningún código de alumno")
def sin_codigo_de_alumno(caso):
    assert not re.search(r"\b99\d{6}\b", caso["respuesta"].text)


@then("«evaluados» trae 11 elementos con los códigos 99000001 a 99000011 en el orden de filas del R-17")
def once_evaluados(caso):
    assert [e["codigo"] for e in _json(caso)["evaluados"]] == [str(99000001 + i) for i in range(11)]


@then("no trae 99000012 ni 99000013")
def sin_los_rechazados(caso):
    assert not re.search(r"99000012|99000013", caso["respuesta"].text)


@then("«pi» trae 5.1, 5.2 y 5.3 en el orden del R-17")
def pi_en_orden(caso):
    assert [(p["so"], p["pi"]) for p in _json(caso)["pi"]] == [(5, "5.1"), (5, "5.2"), (5, "5.3")]


@then("los «niveles» de 99000001 son 4, 3 y 3 y los de 99000004 son 2, 3 y 4")
def niveles_de_dos_en_la_respuesta(caso):
    por_codigo = {e["codigo"]: e["niveles"] for e in _json(caso)["evaluados"]}
    assert por_codigo["99000001"] == [4, 3, 3] and por_codigo["99000004"] == [2, 3, 4]


@then("el nivel de cada uno de los 11 evaluados es igual a su celda del R-17 de la misma carga")
def niveles_como_el_r17(caso, tmp_path):
    cuerpo = _json(caso)
    libro = openpyxl.load_workbook(r17.generar(_d(caso), cuerpo["carga_id"], tmp_path, exigir_declaracion=False))
    hoja = libro[r17.HOJA]
    encabezado = next(f for f in range(1, hoja.max_row + 1) if hoja.cell(f, 2).value == "CÓDIGO DEL ESTUDIANTE")
    assert [hoja.cell(encabezado, 3 + i).value for i in range(3)] == [f"PI {pi}" for pi in PIS]
    matriz, fila = {}, encabezado + 1
    while hoja.cell(fila, 2).value is not None:
        matriz[hoja.cell(fila, 2).value] = [hoja.cell(fila, 3 + i).value for i in range(3)]
        fila += 1
    assert len(cuerpo["evaluados"]) == 11
    for evaluado in cuerpo["evaluados"]:
        assert evaluado["niveles"] == matriz[evaluado["codigo"]], evaluado["codigo"]


@then("«evaluados» trae los mismos 11 códigos que recibe profesor.410@example.invalid")
def mismos_codigos_que_el_profesor(caso):
    propios = [e["codigo"] for e in _json(caso)["evaluados"]]
    del_profesor = _cliente(caso, "profesor.410@example.invalid").get(f"/api/secciones/{_seccion(caso, '410')}/trabajos").json()
    assert propios == [e["codigo"] for e in del_profesor["evaluados"]] and len(propios) == 11


@then("la respuesta trae solo las claves «seccion_id», «periodo», «asignatura», «numero», «carga_id», «pi», «evaluados», «plantilla» y «revision»")
def claves_de_la_32(caso):
    assert list(_json(caso)) == ["seccion_id", "periodo", "asignatura", "numero", "carga_id", "pi", "evaluados", "plantilla", "revision"]


@then("«asignatura» trae solo «codigo» y «nombre» y cada evaluado trae solo «codigo» y «niveles»")
def claves_de_asignatura_y_evaluados(caso):
    cuerpo = _json(caso)
    assert list(cuerpo["asignatura"]) == ["codigo", "nombre"]
    assert cuerpo["evaluados"] and all(list(e) == ["codigo", "niveles"] for e in cuerpo["evaluados"])


@then("cada elemento de «pi» trae solo «so», «pi», «descripcion», «instrumento», «descripcion_instrumento», «estadio» y «descriptores», "
      "y cada descriptor trae solo «nivel» y «descriptor»")
def claves_de_pi(caso):
    pis = _json(caso)["pi"]
    assert pis and all(list(p) == ["so", "pi", "descripcion", "instrumento", "descripcion_instrumento", "estadio", "descriptores"] for p in pis)
    assert all(list(d) == ["nivel", "descriptor"] for p in pis for d in p["descriptores"])


@then("«plantilla» trae «plantilla_id», «version» y «piezas», y cada pieza trae «orden», «pieza», «rotulo», «tipos», «obligatoria», «modo» y «tope_bytes»")
def claves_de_la_plantilla(caso):
    plantilla = _json(caso)["plantilla"]
    assert list(plantilla) == ["plantilla_id", "version", "piezas"]
    assert plantilla["piezas"] and all(
        list(p) == ["orden", "pieza", "rotulo", "tipos", "obligatoria", "modo", "tope_bytes"] for p in plantilla["piezas"])


@then("«revision» va en null porque la 410 no tiene revisión")
def revision_nula(caso):
    assert _json(caso)["revision"] is None
    assert _d(caso).execute("SELECT count(*) FROM abet.revision_trabajos").fetchone()[0] == 0


@then("el registro trae una línea con evento=lectura_evaluados, usuario_id, seccion_id, carga_id y la cuenta de 11 evaluados")
def linea_de_lectura(caso):
    lineas = _lineas(caso, "lectura_evaluados")
    usuario = C.usuario(_d(caso), "profesor.410@example.invalid")
    assert lineas == [f"evento=lectura_evaluados usuario_id={usuario} seccion_id={_seccion(caso, '410')} "
                      f"carga_id={_carga_publicada(caso, '410')} evaluados=11"]


@then("ninguna línea del registro contiene un código de 99000001 a 99000013")
def registro_sin_codigos(caso):
    assert _registro(caso) and not any(CODIGO_AJENO.search(m) for m in _registro(caso))


# --- Los PI con su descripción, su instrumento y sus descriptores (enmienda del 2026-12-18, AD-469) ---

@given("la rúbrica general con descriptores en los niveles 1 a 4 del PI 5.1 de Ambiental y ninguno en los PI 5.2 y 5.3 de Ambiental")
def rubrica_general_de_ambiental(caso):
    _d(caso).execute("DELETE FROM abet.rubrica_nivel WHERE pi_id IN (SELECT p.pi_id FROM abet.pi p"
                     " JOIN abet.catalogo_version c USING (catalogo_version_id) WHERE c.codigo = 'AMB-2026' AND p.codigo IN ('5.1', '5.2', '5.3'))")
    for nivel in (3, 1, 4, 2):
        _d(caso).execute("INSERT INTO abet.rubrica_nivel (pi_id, nivel, descriptor) SELECT p.pi_id, %s, %s FROM abet.pi p"
                         " JOIN abet.catalogo_version c USING (catalogo_version_id) WHERE c.codigo = 'AMB-2026' AND p.codigo = '5.1'",
                         (nivel, f"Descriptor inventado del nivel {nivel}"))


@given("descriptores inventados en el PI 5.2 de Industrial, que tiene el mismo código")
def descriptores_de_industrial(caso):
    filas = _d(caso).execute("INSERT INTO abet.rubrica_nivel (pi_id, nivel, descriptor) SELECT p.pi_id, n.nivel, 'Descriptor inventado de Industrial'"
                             " FROM abet.pi p JOIN abet.catalogo_version c USING (catalogo_version_id), (VALUES (1), (2), (3)) AS n (nivel)"
                             " WHERE c.codigo = 'IND-2026' AND p.codigo = '5.2' RETURNING pi_id").fetchall()
    assert len(filas) == 3


@given("el plan de 450002 en 2026-2 sin descripción del instrumento en el PI 5.3")
def plan_sin_descripcion_del_instrumento(caso):
    _d(caso).execute("UPDATE abet.plan_medicion pm SET descripcion_instrumento = CASE p.codigo WHEN '5.3' THEN NULL"
                     " ELSE 'Instrumento inventado de ' || p.codigo END FROM abet.pi p, abet.asignatura a, abet.periodo pe"
                     " WHERE p.pi_id = pm.pi_id AND a.asignatura_id = pm.asignatura_id AND a.codigo = '450002'"
                     " AND pe.periodo_id = pm.periodo_id AND pe.codigo = '2026-2' AND p.codigo IN ('5.1', '5.2', '5.3')")


@then("la descripción, el instrumento y la descripción del instrumento de cada PI son los del R-17 de la misma carga")
def pi_como_el_r17(caso, tmp_path):
    cuerpo = _json(caso)
    plan = {codigo: (descripcion, instrumento, texto) for codigo, descripcion, instrumento, texto in _d(caso).execute(
        "SELECT p.codigo, p.descripcion, i.nombre, pm.descripcion_instrumento FROM abet.plan_medicion pm"
        " JOIN abet.pi p ON p.pi_id = pm.pi_id JOIN abet.carga c ON c.carga_id = %s"
        " JOIN abet.seccion s ON s.seccion_id = c.seccion_id AND s.periodo_id = pm.periodo_id AND s.asignatura_id = pm.asignatura_id"
        " AND pm.carrera_id = c.carrera_id LEFT JOIN abet.instrumento i ON i.instrumento_id = pm.instrumento_id", (cuerpo["carga_id"],)).fetchall()}
    assert [p["pi"] for p in cuerpo["pi"]] == ["5.1", "5.2", "5.3"]
    assert all((p["descripcion"], p["instrumento"], p["descripcion_instrumento"]) == plan[p["pi"]] for p in cuerpo["pi"])
    # Y el libro del R-17 de la misma carga trae esos textos en su bloque I.
    libro = openpyxl.load_workbook(r17.generar(_d(caso), cuerpo["carga_id"], tmp_path, exigir_declaracion=False))
    celdas = {str(c.value) for fila in libro[r17.HOJA].iter_rows() for c in fila if c.value is not None}
    for p in cuerpo["pi"]:
        for texto in (p["descripcion"], p["instrumento"], p["descripcion_instrumento"]):
            assert texto is None or any(texto in celda for celda in celdas), texto


@then("el PI 5.1 trae 4 descriptores en el orden de los niveles 1, 2, 3 y 4")
def descriptores_de_5_1(caso):
    por_pi = {p["pi"]: p for p in _json(caso)["pi"]}
    assert por_pi["5.1"]["descriptores"] == [{"nivel": n, "descriptor": f"Descriptor inventado del nivel {n}"} for n in (1, 2, 3, 4)]


@then("los PI 5.2 y 5.3 traen «descriptores» vacío")
def sin_descriptores(caso):
    por_pi = {p["pi"]: p for p in _json(caso)["pi"]}
    assert por_pi["5.2"]["descriptores"] == [] and por_pi["5.3"]["descriptores"] == []
    assert "Industrial" not in caso["respuesta"].text


@then("cada PI trae «estadio» REFUERZO, el de 450002 con el SO 5 en la malla de Ambiental")
def estadio_de_la_malla(caso):
    esperado = {fila[0] for fila in _d(caso).execute(
        "SELECT ac.estadio FROM abet.asignatura_competencia ac JOIN abet.asignatura a ON a.asignatura_id = ac.asignatura_id AND a.codigo = '450002'"
        " JOIN abet.competencia_so cs ON cs.competencia_id = ac.competencia_id JOIN abet.so s ON s.so_id = cs.so_id AND s.numero = 5"
        " JOIN abet.catalogo_version cv ON cv.catalogo_version_id = s.catalogo_version_id AND cv.codigo = 'AMB-2026'").fetchall()}
    assert esperado == {"REFUERZO"}
    pis = _json(caso)["pi"]
    assert [p["pi"] for p in pis] == ["5.1", "5.2", "5.3"] and [p["estadio"] for p in pis] == ["REFUERZO"] * 3


@given("una sección inventada de Industrial con su carga publicada, cuya carrera no tiene estadíos en la malla")
def seccion_de_industrial(caso):
    """El curso 999202 de IND-2026 en 2026-2 con su plan de medición del PI 1.1, y una carga publicada de cuatro alumnos."""
    d = _d(caso)
    assert d.execute("SELECT count(*) FROM abet.asignatura_competencia ac JOIN abet.catalogo_version cv USING (catalogo_version_id)"
                     " WHERE cv.codigo = 'IND-2026'").fetchone()[0] == 0, "Industrial no tiene estadíos en la malla (D-60)"
    d.execute("INSERT INTO abet.asignatura (codigo, nombre) VALUES ('999202', 'Curso Inventado de Industrial')")
    d.execute("INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
              " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
              " WHERE pe.codigo = %s AND cv.codigo = 'IND-2026' ON CONFLICT DO NOTHING", (PERIODO,))
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
              " WHERE cv.codigo = 'IND-2026' AND a.codigo = '999202'")
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero = 1"
              " JOIN abet.asignatura a ON a.codigo = '999202' WHERE cv.codigo = 'IND-2026'")
    d.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
              " SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
              " FROM abet.periodo pe JOIN abet.asignatura a ON a.codigo = '999202' JOIN abet.catalogo_version cv ON cv.codigo = 'IND-2026'"
              " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = '1.1' WHERE pe.codigo = %s", (PERIODO,))
    correo = "profesor.901@example.invalid"
    _profesor(caso, correo, "901", "999202")
    C.publicar(d, asignatura="999202", numero="901", pis=("1.1",), carrera="IND", subida_por=correo,
               nombre_archivo="trabajos_027_999202_901.xlsx", filas=[C.Fila(2 + i, str(99000041 + i), (3,)) for i in range(4)])
    assert len(trabajos.evaluados(d, _carga_publicada(caso, "901", "999202")).filas) == 4


@when("su profesor pide la ruta 32 de esa sección")
def profesor_de_industrial_pide(caso):
    _pedir(caso, "profesor.901@example.invalid", "901", "999202")


@then("la respuesta es 200 y cada PI trae «estadio» en null")
def estadio_nulo(caso):
    pis = _json(caso)["pi"]
    assert [p["pi"] for p in pis] == ["1.1"] and [p["estadio"] for p in pis] == [None]


@then("el PI 5.3 trae «descripcion_instrumento» en null")
def sin_descripcion_del_instrumento(caso):
    por_pi = {p["pi"]: p for p in _json(caso)["pi"]}
    assert por_pi["5.3"]["descripcion_instrumento"] is None and por_pi["5.1"]["descripcion_instrumento"] == "Instrumento inventado de 5.1"


# --- Quién cuenta como evaluado ---

@then("«evaluados» trae a 99000006 con los «niveles» 3, 2 y null")
def evaluado_con_un_null(caso):
    assert {e["codigo"]: e["niveles"] for e in _json(caso)["evaluados"]}["99000006"] == [3, 2, None]


@then("«evaluados» trae 6 elementos, de 99000001 a 99000006")
def seis_evaluados(caso):
    assert [e["codigo"] for e in _json(caso)["evaluados"]] == [str(99000001 + i) for i in range(6)]


@then("no trae a 99000007")
def sin_el_sin_evidencia(caso):
    assert "99000007" not in caso["respuesta"].text


@then("«evaluados» trae los 11 aceptados, de 99000001 a 99000011")
def los_11_aceptados(caso):
    assert [e["codigo"] for e in _json(caso)["evaluados"]] == [str(99000001 + i) for i in range(11)]


@then("ningún «niveles» trae null")
def ningun_null(caso):
    assert all(None not in e["niveles"] for e in _json(caso)["evaluados"])


@then("«evaluados» va vacía y «carga_id» es el de la carga publicada")
def evaluados_vacia(caso):
    cuerpo = _json(caso)
    assert cuerpo["evaluados"] == [] and cuerpo["carga_id"] == _carga_publicada(caso, "414")


@when("se cuentan los evaluados de la 410 y de la 412 con la función de abet_carga/trabajos.py")
def se_cuentan(caso):
    cargas = {"410": _carga_publicada(caso, "410"), "412": _carga_publicada(caso, "412")}
    caso["cargas"] = cargas
    caso["cuentas"] = trabajos.contar_evaluados(_d(caso), list(cargas.values()))
    caso["listas"] = {n: len(trabajos.evaluados(_d(caso), c).filas) for n, c in cargas.items()}


@then("la cuenta de la 410 es 11 y la de la 412 es 6")
def cuentas_esperadas(caso):
    cargas = caso["cargas"]
    assert (caso["cuentas"][cargas["410"]], caso["cuentas"][cargas["412"]]) == (11, 6)
    assert (caso["listas"]["410"], caso["listas"]["412"]) == (11, 6)


def _consulta_q27() -> str:
    texto = (RAIZ / "db" / "pruebas" / "pruebas.sql").read_text(encoding="utf-8")
    coincidencia = re.search(r"\('Q27', '[^']*', \$q\$(.*?)\$q\$\)", texto, re.S)
    assert coincidencia is not None
    return coincidencia.group(1)


@then("son las mismas cuentas que da la consulta en SQL que repite Q27 para cada carga")
def mismas_que_q27(caso):
    """Una revisión con exactamente esos evaluados no da fila en Q27, y con uno más sí, en una transacción que se deshace."""
    general = _general(caso)
    usuario = C.usuario(_d(caso), "profesor.410@example.invalid")
    for numero, carga_id in caso["cargas"].items():
        cuenta = caso["cuentas"][carga_id]
        with _d(caso).transaction(force_rollback=True):
            for evaluados, filas in ((cuenta, 0), (cuenta + 1, 1)):
                revision_id = C.uno(_d(caso), "INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos,"
                                              " completa, guardada_por) VALUES (%s, %s, %s, 0, 0, false, %s) RETURNING revision_id",
                                    (carga_id, general, evaluados, usuario))
                for orden in (1,):
                    _d(caso).execute("INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta)"
                                     " VALUES (%s, %s, %s, 0)", (revision_id, general, orden))
                motivos = [f[2] for f in _d(caso).execute(_consulta_q27()).fetchall()]
                assert len(motivos) == filas, (numero, evaluados, motivos)
                assert motivos == (["REVISION_EVALUADOS_DISTINTOS"] if filas else [])
                _d(caso).execute("DELETE FROM abet.revision_trabajos_pieza WHERE revision_id = %s", (revision_id,))
                _d(caso).execute("DELETE FROM abet.revision_trabajos WHERE revision_id = %s", (revision_id,))


# --- La plantilla del curso ---

@then("«plantilla» trae la versión 1 con 1 pieza")
def plantilla_general(caso):
    plantilla = _json(caso)["plantilla"]
    assert (plantilla["plantilla_id"], plantilla["version"], len(plantilla["piezas"])) == (_general(caso), 1, 1)


@then("la pieza 1 es «Trabajo», obligatoria, de modo LIBRE y con los tipos pdf, doc y docx")
def pieza_uno_general(caso):
    assert _json(caso)["plantilla"]["piezas"][0] == {"orden": 1, "pieza": "Trabajo", "rotulo": "Trabajo", "tipos": ["pdf", "doc", "docx"],
                                                      "obligatoria": True, "modo": "LIBRE", "tope_bytes": None}


@then("ninguna pieza se llama «Rubrica», porque la rúbrica de medición la arma el sistema")
def ninguna_pieza_rubrica(caso):
    piezas = _json(caso)["plantilla"]["piezas"]
    assert piezas and not any(p["pieza"].startswith("Rubrica") or "úbrica" in p["rotulo"] for p in piezas)


@then("«plantilla» trae el plantilla_id de esa plantilla con 3 piezas, en el orden 1, 2 y 3")
def plantilla_propia_con_tres(caso):
    plantilla = _json(caso)["plantilla"]
    assert plantilla["plantilla_id"] == caso["plantilla"] and [p["orden"] for p in plantilla["piezas"]] == [1, 2, 3]
    assert [(p["modo"], p["obligatoria"], p["tipos"]) for p in plantilla["piezas"]] == [
        ("GRUPO", True, ["pdf", "docx"]), ("GRUPO", True, ["zip"]), ("ALUMNO", False, ["pdf"])]


@then("los rótulos son «Informe», «Modelo» y «Bitácora»")
def rotulos(caso):
    assert [(p["pieza"], p["rotulo"]) for p in _json(caso)["plantilla"]["piezas"]] == [
        ("Informe", "Informe"), ("Modelo", "Modelo"), ("Bitacora", "Bitácora")]


@then("las dos respuestas traen el mismo plantilla_id y la pieza «Informe»")
def mismo_plantilla_id(caso):
    plantillas = [r.json()["plantilla"] for r in caso["respuestas"]]
    assert all(r.status_code == 200 for r in caso["respuestas"])
    assert plantillas[0]["plantilla_id"] == plantillas[1]["plantilla_id"] == caso["plantilla"]
    assert all([p["pieza"] for p in plantilla["piezas"]] == ["Informe"] for plantilla in plantillas)


@then("«plantilla» trae «version» 2 con 2 piezas")
def version_dos(caso):
    plantilla = _json(caso)["plantilla"]
    assert (plantilla["plantilla_id"], plantilla["version"], len(plantilla["piezas"])) == (caso["plantilla"], 2, 2)


def _insertar_pieza(caso, nombre, tipo):
    """Inserta la pieza con el nombre y el tipo dados y devuelve la restricción CHECK que la base rechazó, o None si la aceptó."""
    try:
        with _d(caso).transaction():
            _d(caso).execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                             " VALUES (%s, 9, %s, 'Prueba', %s, false, 'LIBRE')", (_general(caso), nombre, [tipo]))
    except errors.CheckViolation as falla:
        return falla.diag.constraint_name
    return None


@when(parsers.re(r"el dueño inserta una pieza de plantilla con (?:el tipo «(?P<tipo>[^»]+)»|el nombre «(?P<nombre>[^»]+)»)"))
def inserta_pieza(caso, tipo, nombre):
    caso["restriccion"] = _insertar_pieza(caso, nombre or "Prueba", tipo or "pdf")


@when("el dueño inserta una pieza de plantilla con el nombre «Rubrica» y otra con el nombre «Rubrica_general»")
def inserta_dos_rubricas(caso):
    caso["restricciones"] = [_insertar_pieza(caso, nombre, "pdf") for nombre in ("Rubrica", "Rubrica_general")]


@then("la base rechaza la fila por la restricción CHECK de tipos")
def rechaza_por_tipos(caso):
    assert caso["restriccion"] == "ck_pieza_plantilla_tipos", caso["restriccion"]


@then("la base rechaza la fila por la restricción CHECK del nombre")
def rechaza_por_nombre(caso):
    assert caso["restriccion"] == "ck_pieza_plantilla_pieza", caso["restriccion"]


@then("la base rechaza las dos filas por la restricción CHECK del nombre")
def rechaza_las_dos(caso):
    assert caso["restricciones"] == ["ck_pieza_plantilla_pieza", "ck_pieza_plantilla_pieza"], caso["restricciones"]


@then(parsers.re(r"la plantilla no queda con (?:esa pieza|esas piezas)"))
def sin_la_pieza(caso):
    assert _d(caso).execute("SELECT orden, pieza FROM abet.pieza_plantilla WHERE plantilla_id = %s ORDER BY orden",
                            (_general(caso),)).fetchall() == [(1, "Trabajo")]


@when("el rol abet_app intenta un INSERT, un UPDATE y un DELETE en abet.plantilla_trabajos y en abet.pieza_plantilla")
def rol_intenta(caso):
    base_ = caso["api"].base
    caso["rechazos"] = []
    with psycopg.connect(make_conninfo(base_.conexion, user=base_.rol_app), autocommit=True) as conexion:
        for sentencia in ("INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version) VALUES (NULL, NULL, 9)",
                          "UPDATE abet.plantilla_trabajos SET version = 9",
                          "DELETE FROM abet.plantilla_trabajos",
                          "INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                          " VALUES (1, 9, 'Prueba', 'Prueba', ARRAY['pdf'], false, 'LIBRE')",
                          "UPDATE abet.pieza_plantilla SET rotulo = 'x'",
                          "DELETE FROM abet.pieza_plantilla"):
            try:
                conexion.execute(sentencia)
                caso["rechazos"].append((sentencia, None))
            except errors.InsufficientPrivilege as falla:
                caso["rechazos"].append((sentencia, falla.sqlstate))
        caso["lectura"] = [conexion.execute(f"SELECT count(*) FROM abet.{t}").fetchone()[0] for t in ("plantilla_trabajos", "pieza_plantilla")]


@then("cada intento falla con permiso denegado")
def permiso_denegado(caso):
    assert len(caso["rechazos"]) == 6 and all(estado == "42501" for _, estado in caso["rechazos"]), caso["rechazos"]


@then("el rol abet_app sí puede leer las dos tablas con SELECT")
def puede_leer(caso):
    assert caso["lectura"] == [1, 1]


# --- La ruta 33 ---

_PIEZAS = r"las piezas \(1, (?P<a>\d+)\) y \(2, (?P<b>\d+)\)"


def _cuerpo_de(caso, numero, resto):
    """Cuerpo del POST según la frase del .feature, con la carga publicada y la plantilla vigente salvo lo que el escenario cambia."""
    cuerpo = {"carga_id": _carga_publicada(caso, numero), "plantilla_id": trabajos.plantilla_vigente(_d(caso), *_ids_de_450002(caso)).plantilla_id,
              "ligados": 11, "trabajos": 3, "piezas": [{"orden": 1, "cuenta": 11}, {"orden": 2, "cuenta": 0}]}
    if resto == "un cuerpo válido":
        return cuerpo
    exacto = re.fullmatch(rf"(?:el (?P<id>carga_id de la carga anterior|plantilla_id de la versión 1), )?"
                          rf"los ligados en (?P<l>\d+), los trabajos en (?P<t>\d+) y {_PIEZAS}", resto)
    if exacto:
        cuerpo.update(ligados=int(exacto["l"]), trabajos=int(exacto["t"]),
                      piezas=[{"orden": 1, "cuenta": int(exacto["a"])}, {"orden": 2, "cuenta": int(exacto["b"])}])
        if exacto["id"] == "carga_id de la carga anterior":
            cuerpo["carga_id"] = caso["carga_anterior"]
        elif exacto["id"]:
            cuerpo["plantilla_id"] = caso["plantilla_v1"]
        return cuerpo
    if resto == "una clave extra «codigos»":
        cuerpo["codigos"] = ["99000001"]
    elif resto == "un «ligados» de 5001":
        cuerpo["ligados"] = 5001
    elif resto == "un «ligados» de 99000001, un entero de ocho cifras":
        cuerpo["ligados"] = 99000001
    elif resto == "un «ligados» de 12 con 11 evaluados":
        cuerpo["ligados"] = 12
    elif resto == "una cuenta de 8 en la pieza 1 con «ligados» de 5":
        cuerpo.update(ligados=5, trabajos=2, piezas=[{"orden": 1, "cuenta": 8}, {"orden": 2, "cuenta": 0}])
    elif resto == "una pieza con «orden» 9, que no es de la plantilla":
        cuerpo["piezas"] = [{"orden": 1, "cuenta": 11}, {"orden": 9, "cuenta": 0}]
    else:
        raise AssertionError(f"el paso no sabe armar «{resto}»")
    return cuerpo


@when(parsers.re(r"(?P<correo>\S+@example\.invalid) envía POST /api/secciones/\{seccion_id\}/trabajos/revision de la (?P<numero>\d+) con (?P<resto>.+)"))
def envia_la_revision(caso, correo, numero, resto):
    cuerpo = _cuerpo_de(caso, numero, resto)
    caso["cuerpo"] = cuerpo
    caso["antes"] = tuple(_d(caso).execute(f"SELECT count(*) FROM abet.{t}").fetchone()[0] for t in ("revision_trabajos", "revision_trabajos_pieza"))
    caso["caplog"].clear()
    caso["respuesta"] = _cliente(caso, correo).post(f"/api/secciones/{_seccion(caso, numero)}/trabajos/revision", json=cuerpo)


@given("una carga nueva PUBLICADA de la 410 que reemplaza a la del cuerpo")
def carga_nueva(caso):
    caso["carga_anterior"] = _carga_publicada(caso, "410")
    caso["carga_nueva"] = _publicar_410(caso, reemplaza=caso["carga_anterior"], nombre="trabajos_027_410_nueva.xlsx")


@given("una plantilla propia de 450002 en 2026-2, versión 1, creada después de que el profesor abrió la pantalla")
def plantilla_despues_de_abrir(caso):
    caso["plantilla"] = _plantilla(caso, "450002", PERIODO, 1, [(1, "Informe", ["pdf"], True, "GRUPO")])


@then("la respuesta trae «evaluados» 11 y «completa» verdadera")
def evaluados_y_completa(caso):
    cuerpo = _json(caso, 201)
    assert (cuerpo["evaluados"], cuerpo["completa"]) == (11, True)


@then("el cuerpo enviado no incluía «evaluados» ni «completa»")
def cuerpo_sin_evaluados(caso):
    assert not {"evaluados", "completa"} & set(caso["cuerpo"])


@then("la respuesta es 201 con «completa» falsa y «evaluados» 11")
def incompleta(caso):
    cuerpo = _json(caso, 201)
    assert (cuerpo["completa"], cuerpo["evaluados"]) == (False, 11)


@then("la fila de abet.revision_trabajos queda con completa en falso")
def fila_incompleta(caso):
    assert _d(caso).execute("SELECT completa FROM abet.revision_trabajos").fetchall() == [(False,)]


@then("abet.revision_trabajos trae una fila nueva de la carga de la 410, con la fecha, el usuario de profesor.410@example.invalid, 11 ligados y 3 trabajos")
def fila_nueva(caso):
    assert _d(caso).execute("SELECT carga_id, guardada_en IS NOT NULL, guardada_por, ligados, trabajos FROM abet.revision_trabajos").fetchall() == [
        (_carga_publicada(caso, "410"), True, C.usuario(_d(caso), "profesor.410@example.invalid"), 11, 3)]


@then("abet.revision_trabajos_pieza trae las cuentas 11 para la pieza 1 y 0 para la pieza 2")
def cuentas_de_las_piezas(caso):
    assert _d(caso).execute("SELECT orden, cuenta FROM abet.revision_trabajos_pieza ORDER BY orden").fetchall() == [(1, 11), (2, 0)]


@then("abet.revision_trabajos y abet.revision_trabajos_pieza no tienen ninguna fila nueva")
@then("abet.revision_trabajos no tiene ninguna fila nueva")
def sin_filas_nuevas(caso):
    ahora = tuple(_d(caso).execute(f"SELECT count(*) FROM abet.{t}").fetchone()[0] for t in ("revision_trabajos", "revision_trabajos_pieza"))
    assert ahora == caso["antes"] == (0, 0)


@then("«reemplazada_por» es el carga_id de la carga nueva")
def reemplazada_por(caso):
    assert caso["409"]["reemplazada_por"] == caso["carga_nueva"] == _carga_publicada(caso, "410")


@then("la respuesta 201 no contiene ningún código de 99000001 a 99000013")
def respuesta_sin_codigos(caso):
    assert caso["respuesta"].status_code == 201 and not CODIGO_AJENO.search(caso["respuesta"].text)


@then("el registro trae una línea con evento=revision_trabajos, usuario_id, seccion_id, carga_id y las cuentas")
def linea_de_revision(caso):
    cuerpo = caso["respuesta"].json()
    usuario = C.usuario(_d(caso), "profesor.410@example.invalid")
    assert _lineas(caso, "revision_trabajos") == [
        f"evento=revision_trabajos usuario_id={usuario} seccion_id={_seccion(caso, '410')} carga_id={cuerpo['carga_id']} "
        f"revision_id={cuerpo['revision_id']} evaluados=11 ligados=11 trabajos=3 completa=true"]


# --- La ruta 17 ---

@given("la asignatura 450002 con las secciones 410, 416, 417 y 418 de 2026-2")
def secciones_de_la_17(caso):
    C.plan(_d(caso), "450002", PIS)
    for numero in ("410", "416", "417", "418"):
        _seccion(caso, numero)


@given("la 410 con carga PUBLICADA de 11 evaluados y una revisión de 11 de 11 sobre la plantilla general")
def seccion_410_con_revision(caso):
    carga_id = _publicar_410(caso)
    _profesor(caso, "profesor.410@example.invalid", "410")
    _revision(caso, carga_id, _general(caso), 11, 11, 3, [11], "profesor.410@example.invalid")


@given("la 416 con carga PUBLICADA de 6 evaluados y ninguna revisión")
def seccion_416(caso):
    _publicar_filas(caso, "416", FILAS_412[:5] + FILAS_412[5:6], correo=C.DOCENTE_410, nombre="trabajos_027_416.xlsx")
    assert len(trabajos.evaluados(_d(caso), _carga_publicada(caso, "416")).filas) == 6


@given("la 417 con su única carga EN_CURSO")
def seccion_417(caso):
    _publicar_filas(caso, "417", FILAS_412[:3], correo=C.DOCENTE_410, nombre="trabajos_027_417.xlsx", estado="EN_CURSO")


@given("la 418 con una revisión de 6 de 6 sobre su primera carga y una segunda carga PUBLICADA que la reemplazó")
def seccion_418(caso):
    primera = _publicar_filas(caso, "418", FILAS_412[:6], correo=C.DOCENTE_410, nombre="trabajos_027_418_a.xlsx")
    _profesor(caso, "profesor.410@example.invalid", "418")
    _revision(caso, primera, _general(caso), 6, 6, 2, [6], "profesor.410@example.invalid")
    _publicar_filas(caso, "418", FILAS_412[:6], correo=C.DOCENTE_410, nombre="trabajos_027_418_b.xlsx", reemplaza=primera)


@given("profesor.410@example.invalid guardó después otra revisión de 8 de 11 con la pieza «Trabajo» cubriendo a 8")
@given("que profesor.410@example.invalid guardó después otra revisión de 8 de 11 con la pieza «Trabajo» cubriendo a 8")
def otra_revision(caso):
    respuesta = _cliente(caso, "profesor.410@example.invalid").post(
        f"/api/secciones/{_seccion(caso, '410')}/trabajos/revision",
        json={"carga_id": _carga_publicada(caso, "410"), "plantilla_id": _general(caso), "ligados": 8, "trabajos": 3,
              "piezas": [{"orden": 1, "cuenta": 8}]})
    assert respuesta.status_code == 201, respuesta.text


@given("una plantilla propia de 450002 en 2026-2, versión 1, creada después de la revisión de la 410")
def plantilla_despues_de_la_revision(caso):
    caso["plantilla"] = _plantilla(caso, "450002", PERIODO, 1, [(1, "Informe", ["pdf"], True, "GRUPO")])


@when("coordinacion.ambiental@example.invalid pide GET /api/avance")
def pide_el_avance(caso):
    caso["respuesta"] = _cliente(caso, "coordinacion.ambiental@example.invalid").get("/api/avance")


def _seccion_del_avance(caso, numero):
    return next(s for s in _json(caso)["secciones"] if s["asignatura"]["codigo"] == "450002" and s["numero"] == numero)


@then(parsers.re(r"«trabajos» de la (?P<numero>\d+) va en null"))
def trabajos_nulo(caso, numero):
    assert _seccion_del_avance(caso, numero)["trabajos"] is None


@then(parsers.re(r"«trabajos» de la (?P<numero>\d+) es «estado» (?P<estado>[A-Z_]+), «evaluados» (?P<evaluados>\d+)(?: de la carga publicada)? "
                 r"y «ligados» (?P<ligados>null|\d+)"))
def trabajos_de_la_seccion(caso, numero, estado, evaluados, ligados):
    assert _seccion_del_avance(caso, numero)["trabajos"] == {
        "estado": estado, "evaluados": int(evaluados), "ligados": None if ligados == "null" else int(ligados)}


@then("cada sección trae solo «seccion_id», «asignatura», «numero», «etapa», «carga_id», «r17», «so» y «trabajos»")
def claves_de_seccion(caso):
    secciones = _json(caso)["secciones"]
    assert secciones and all(list(s) == ["seccion_id", "asignatura", "numero", "etapa", "carga_id", "r17", "so", "trabajos"] for s in secciones)


@then("«trabajos», cuando no es null, trae solo «estado», «evaluados» y «ligados»")
def claves_de_trabajos(caso):
    con_campo = [s["trabajos"] for s in _json(caso)["secciones"] if s["trabajos"] is not None]
    assert len(con_campo) >= 3 and all(list(t) == ["estado", "evaluados", "ligados"] for t in con_campo)


@then("el cuerpo serializado no contiene ningún código de 99000001 a 99000013")
def avance_sin_codigos(caso):
    assert caso["respuesta"].status_code == 200 and not CODIGO_AJENO.search(caso["respuesta"].text)
