"""Pasos de los seis .feature de la entrega 1 de la spec 028 que prueba el Back, con pytest-bdd en español (T969, US-386 a US-391).

Los .feature mandan. Cada «Entonces» se comprueba contra la API real con el rol de la aplicación, el registro y la base desechable, con
esperados escritos a mano desde el .feature. El mundo es el de tests/avisos_de_prueba.py, con datos inventados.

- La base pone la hora de cada envío con now(), así que «hoy a las 20:00» se envía con la hora real, y los recordatorios anteriores los
  siembra el dueño contra el día real de Lima. Las fechas límite usan una hora fija, que sustituye a abet_carga.avisos.ahora().
- Los escenarios @delegado_a_vitest y @playwright de estos archivos, y los de campana_en_la_cabecera y panel_con_los_pasos, no se
  enlazan aquí, porque los prueba el Front.
"""

from __future__ import annotations

import importlib.util
import logging
import re
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import avisos

RAIZ = Path(__file__).resolve().parents[3]


def _modulo(nombre: str, ruta: Path) -> ModuleType:
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, ruta)
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


V = _modulo("avisos_de_prueba", RAIZ / "tests" / "avisos_de_prueba.py")
A, C = V.A, V.C
sembrada, plantilla, mundo, base, api = V.sembrada, V.plantilla, V.mundo, A.base, A.api
pytestmark = pytest.mark.base
DIR = "specs/028-avisos-y-mensajes/aceptacion/"
FE = DIR + "enviar_recordatorio.feature"
FR = DIR + "recibir_recordatorio.feature"
F7 = DIR + "recordar_desde_p7.feature"
FL = DIR + "fijar_fecha_limite.feature"
FT = DIR + "tono_por_fecha.feature"
FP = DIR + "privacidad_de_los_avisos.feature"
DOMINIO = "@example.invalid"
CUENTAS = {"nadie con sesión": None, "la coordinación de 999002": V.COORD_OTRO_CURSO,
           "la coordinación de la carrera IND": V.DIRECCION_IND,
           "una cuenta COORDINADOR sin ninguna fila de alcance": V.SIN_FILAS,
           "direccion.amb, que acaba de perder su fila de AMB": V.DIRECCION}
CUENTA_DE_BAJA = "docente.baja@example.invalid"
DOCENTE_AJENO = V.COORD_999003


# --- Los escenarios, uno por título del .feature ---

@scenario(FE, "El recordatorio de una sección llega a quien la dicta")
def test_fe_1_el_recordatorio_de_una_seccion_llega_a_quien_la_dicta() -> None:
    """US-386, escenario 1."""


@scenario(FE, "El envío a todas alcanza solo a las secciones con pasos pendientes")
def test_fe_2_el_envio_a_todas_alcanza_solo_a_las_secciones_con_pasos_pendientes() -> None:
    """US-386, escenario 2."""


@scenario(FE, "Una sección compartida llega a cada docente activo")
def test_fe_3_una_seccion_compartida_llega_a_cada_docente_activo() -> None:
    """US-386, escenario 3."""


@scenario(FE, "Quien envía no se recuerda a sí mismo")
def test_fe_4_quien_envia_no_se_recuerda_a_si_mismo() -> None:
    """US-386, escenario 4."""


@scenario(FE, "Una sección que no espera al profesor no recibe recordatorio")
def test_fe_5_una_seccion_que_no_espera_al_profesor_no_recibe_recordatorio() -> None:
    """US-386, escenario 5."""


@scenario(FE, "Los cambios sin declarar no se revelan a la coordinación")
def test_fe_6_los_cambios_sin_declarar_no_se_revelan_a_la_coordinacion() -> None:
    """US-386, escenario 6."""


@scenario(FE, "Una sección recibe un recordatorio por día como máximo")
def test_fe_7_una_seccion_recibe_un_recordatorio_por_dia_como_maximo() -> None:
    """US-386, escenario 7."""


@scenario(FE, "Al día siguiente se puede recordar otra vez")
def test_fe_8_al_dia_siguiente_se_puede_recordar_otra_vez() -> None:
    """US-386, escenario 8."""


@scenario(FE, "Dos envíos a la vez dejan un solo recordatorio")
def test_fe_9_dos_envios_a_la_vez_dejan_un_solo_recordatorio() -> None:
    """US-386, escenario 9."""


@scenario(FE, "Solo la coordinación del curso envía recordatorios")
def test_fe_10_solo_la_coordinacion_del_curso_envia_recordatorios() -> None:
    """US-386, escenario 10."""


@scenario(FE, "Una sección de otro curso rechaza el envío entero")
def test_fe_11_una_seccion_de_otro_curso_rechaza_el_envio_entero() -> None:
    """US-386, escenario 11."""


@scenario(FE, "Un cuerpo mal formado se rechaza antes de mirar de quién es la sección")
def test_fe_12_un_cuerpo_mal_formado_se_rechaza_antes_de_mirar_de_quien_es_la_seccion() -> None:
    """US-386, escenario 12."""


@scenario(FE, "Un periodo que no es el vigente no recibe recordatorios")
def test_fe_13_un_periodo_que_no_es_el_vigente_no_recibe_recordatorios() -> None:
    """US-386, escenario 13."""


@scenario(FE, "Una carga publicada sin docente activo no tiene a quién recordar")
def test_fe_14_una_carga_publicada_sin_docente_activo_no_tiene_a_quien_recordar() -> None:
    """US-386, escenario 14."""


@scenario(FE, "Una falla a mitad del envío no deja nada guardado")
def test_fe_15_una_falla_a_mitad_del_envio_no_deja_nada_guardado() -> None:
    """US-386, escenario 15."""


@scenario(FE, "Una lista de secciones mal formada no envía nada")
def test_fe_16_una_lista_de_secciones_mal_formada_no_envia_nada() -> None:
    """US-386, escenario 16."""


@scenario(FE, "La coordinación anterior pierde el envío en su petición siguiente")
def test_fe_17_la_coordinacion_anterior_pierde_el_envio_en_su_peticion_siguiente() -> None:
    """US-386, escenario 17."""


@scenario(FR, "La ruta 34 trae solo los recordatorios de la cuenta")
def test_fr_1_la_ruta_34_trae_solo_los_recordatorios_de_la_cuenta() -> None:
    """US-387, escenario 1."""


@scenario(FR, "Leer dos veces conserva la primera hora")
def test_fr_5_leer_dos_veces_conserva_la_primera_hora() -> None:
    """US-387, escenario 5."""


@scenario(FR, "Nadie anota la lectura de otra persona")
def test_fr_6_nadie_anota_la_lectura_de_otra_persona() -> None:
    """US-387, escenario 6."""


@scenario(FR, "Una lista de recordatorios mal formada no anota ninguna lectura")
def test_fr_7_una_lista_de_recordatorios_mal_formada_no_anota_ninguna_lectura() -> None:
    """US-387, escenario 7."""


@scenario(FR, "El recordatorio se retira cuando la sección ya no lo necesita")
def test_fr_8_el_recordatorio_se_retira_cuando_la_seccion_ya_no_lo_necesita() -> None:
    """US-387, escenario 8."""


@scenario(FR, "Quien deja la sección deja de recibir y de anotar su recordatorio")
def test_fr_9_quien_deja_la_seccion_deja_de_recibir_y_de_anotar_su_recordatorio() -> None:
    """US-387, escenario 9."""


@scenario(FR, "Sin sesión no se leen ni se anotan avisos")
def test_fr_10_sin_sesion_no_se_leen_ni_se_anotan_avisos() -> None:
    """US-387, escenario 10."""


@scenario(FR, "Un aviso resuelto entre las dos peticiones se anota igual")
def test_fr_11_un_aviso_resuelto_entre_las_dos_peticiones_se_anota_igual() -> None:
    """US-387, escenario 11."""


@scenario(FR, "Un pedido con un aviso ajeno no anota ninguno")
def test_fr_12_un_pedido_con_un_aviso_ajeno_no_anota_ninguno() -> None:
    """US-387, escenario 12."""


@scenario(FR, "Una fila docente fuera del alcance de la coordinación no da avisos")
def test_fr_13_una_fila_docente_fuera_del_alcance_de_la_coordinacion_no_da_avisos() -> None:
    """US-387, escenario 13."""


@scenario(F7, "La ruta 36 no nombra a los docentes ni trae correos")
def test_f7_5_la_ruta_36_no_nombra_a_los_docentes_ni_trae_correos() -> None:
    """US-388, escenario 5."""


@scenario(F7, "Una sección que nunca se recordó trae su último recordatorio en null")
def test_f7_6_una_seccion_que_nunca_se_recordo_trae_su_ultimo_recordatorio_en_null() -> None:
    """US-388, escenario 6."""


@scenario(F7, "El estado de los recordatorios es solo de la coordinación del curso")
def test_f7_7_el_estado_de_los_recordatorios_es_solo_de_la_coordinacion_del_curso() -> None:
    """US-388, escenario 7."""


@scenario(FL, "La coordinación fija, cambia y quita la fecha de su carrera")
def test_fl_1_la_coordinacion_fija_cambia_y_quita_la_fecha_de_su_carrera() -> None:
    """US-389, escenario 1."""


@scenario(FL, "Una fecha que no sirve se rechaza sin guardar nada")
def test_fl_2_una_fecha_que_no_sirve_se_rechaza_sin_guardar_nada() -> None:
    """US-389, escenario 2."""


@scenario(FL, "Hoy es el día de Lima y no el del servidor")
def test_fl_3_hoy_es_el_dia_de_lima_y_no_el_del_servidor() -> None:
    """US-389, escenario 3."""


@scenario(FL, "Solo la coordinación de la carrera fija y lee su fecha")
def test_fl_4_solo_la_coordinacion_de_la_carrera_fija_y_lee_su_fecha() -> None:
    """US-389, escenario 4."""


@scenario(FL, "Una carrera ausente o mal formada se rechaza al leer y al fijar")
def test_fl_5_una_carrera_ausente_o_mal_formada_se_rechaza_al_leer_y_al_fijar() -> None:
    """US-389, escenario 5."""


@scenario(FL, "Leer la fecha responde lo mismo que fijarla")
def test_fl_6_leer_la_fecha_responde_lo_mismo_que_fijarla() -> None:
    """US-389, escenario 6."""


@scenario(FL, "Una carrera ajena y una que no existe responden lo mismo")
def test_fl_7_una_carrera_ajena_y_una_que_no_existe_responden_lo_mismo() -> None:
    """US-389, escenario 7."""


@scenario(FL, "La fecha vale para todos los cursos de la carrera en ese periodo")
def test_fl_8_la_fecha_vale_para_todos_los_cursos_de_la_carrera_en_ese_periodo() -> None:
    """US-389, escenario 8."""


@scenario(FL, "Un curso de dos carreras toma la fecha más próxima")
def test_fl_9_un_curso_de_dos_carreras_toma_la_fecha_mas_proxima() -> None:
    """US-389, escenario 9."""


@scenario(FL, "Un curso fuera del plan vigente de la carrera no toma su fecha")
def test_fl_10_un_curso_fuera_del_plan_vigente_de_la_carrera_no_toma_su_fecha() -> None:
    """US-389, escenario 10."""


@scenario(FL, "Una cuenta con dos carreras fija la fecha de cada una por separado")
def test_fl_11_una_cuenta_con_dos_carreras_fija_la_fecha_de_cada_una_por_separado() -> None:
    """US-389, escenario 11."""


@scenario(FL, "Un periodo que no es el vigente no admite fecha")
def test_fl_12_un_periodo_que_no_es_el_vigente_no_admite_fecha() -> None:
    """US-389, escenario 12."""


@scenario(FL, "La fecha vencida no bloquea ninguna carga ni declaración")
def test_fl_13_la_fecha_vencida_no_bloquea_ninguna_carga_ni_declaracion() -> None:
    """US-389, escenario 13."""


@scenario(FL, "El último día permitido se acepta")
def test_fl_14_el_ultimo_dia_permitido_se_acepta() -> None:
    """US-389, escenario 14."""


@scenario(FL, "Dos cambios a la vez dejan el último confirmado")
def test_fl_15_dos_cambios_a_la_vez_dejan_el_ultimo_confirmado() -> None:
    """US-389, escenario 15."""


@scenario(FT, "La ruta 34 dice el estado de la fecha con el día de Lima")
def test_ft_1_la_ruta_34_dice_el_estado_de_la_fecha_con_el_dia_de_lima() -> None:
    """US-390, escenario 1."""


@scenario(FP, "Las respuestas de los avisos traen solo sus claves")
def test_fp_1_las_respuestas_de_los_avisos_traen_solo_sus_claves() -> None:
    """US-391, escenario 1."""


@scenario(FP, "La base no tiene dónde escribir un texto en el recordatorio")
def test_fp_2_la_base_no_tiene_donde_escribir_un_texto_en_el_recordatorio() -> None:
    """US-391, escenario 2."""


@scenario(FP, "El rol de la aplicación no borra ni reescribe avisos")
def test_fp_3_el_rol_de_la_aplicacion_no_borra_ni_reescribe_avisos() -> None:
    """US-391, escenario 3."""


@scenario(FP, "La línea del registro lleva solo identificadores y cuentas")
def test_fp_4_la_linea_del_registro_lleva_solo_identificadores_y_cuentas() -> None:
    """US-391, escenario 4."""


@scenario(FP, "La consulta de control encuentra un recordatorio imposible")
def test_fp_5_la_consulta_de_control_encuentra_un_recordatorio_imposible() -> None:
    """US-391, escenario 5."""


@scenario(FP, "El respaldo excluye los mensajes antes de que existan sus tablas")
def test_fp_6_el_respaldo_excluye_los_mensajes_antes_de_que_existan_sus_tablas() -> None:
    """US-391, escenario 6."""


# --- Estado y ayudas ---

@dataclass
class Caso:
    """Lo que pasa en un escenario, con las respuestas de la API en orden."""

    api: Any
    mundo: dict[str, Any]
    caplog: pytest.LogCaptureFixture
    monkeypatch: pytest.MonkeyPatch
    respuestas: list[Any] = field(default_factory=list)
    recordatorios: dict[str, int] = field(default_factory=dict)
    clientes: dict[str | None, Any] = field(default_factory=dict)
    extras: dict[str, Any] = field(default_factory=dict)

    @property
    def dueno(self) -> psycopg.Connection[Any]:
        return self.api.dueno  # type: ignore[no-any-return]

    @property
    def respuesta(self) -> Any:
        return self.respuestas[-1]

    def cliente(self, cuenta: str) -> Any:
        """Cliente de la cuenta que nombra el .feature, con su sesión, o sin ella para «nadie con sesión»."""
        correo = CUENTAS[cuenta] if cuenta in CUENTAS else cuenta + DOMINIO
        if correo not in self.clientes:
            self.clientes[correo] = self.api.cliente() if correo is None else self.api.sesion(correo)
        return self.clientes[correo]

    def seccion(self, numero: str, curso: str = V.CURSO) -> int:
        return int(self.mundo["seccion"][(curso, numero)])

    def pedir(self, cuenta: str, metodo: str, camino: str, **opciones: Any) -> Any:
        self.respuestas.append(self.cliente(cuenta).request(metodo, camino, **opciones))
        return self.respuesta

    def avisos(self, cuenta: str) -> Any:
        return self.pedir(cuenta, "GET", "/api/avisos")

    def leer(self, cuenta: str, ids: list[Any]) -> Any:
        return self.pedir(cuenta, "POST", "/api/avisos/lectura", json={"recordatorios": ids})

    def estado(self, cuenta: str, curso: str = V.CURSO, periodo: str = "2026-2") -> Any:
        return self.pedir(cuenta, "GET", "/api/recordatorios", params={"periodo": periodo, "asignatura": curso})

    def enviar(self, cuenta: str, ids: list[int], periodo: str = "2026-2") -> Any:
        return self.pedir(cuenta, "POST", "/api/recordatorios", params={"periodo": periodo, "asignatura": V.CURSO},
                          json={"secciones": ids})

    def fecha(self, cuenta: str, metodo: str = "GET", fecha: Any = None, carrera: str = "AMB", periodo: str = "2026-2") -> Any:
        opciones = {"json": {"fecha": fecha}} if metodo == "PUT" else {}
        return self.pedir(cuenta, metodo, "/api/fecha-limite", params={"periodo": periodo, "carrera": carrera}, **opciones)

    def guardados(self) -> tuple[int, int]:
        return (self.api.uno("SELECT count(*) FROM abet.recordatorio"),
                self.api.uno("SELECT count(*) FROM abet.recordatorio_destinatario"))

    def lectura(self, recordatorio: int) -> Any:
        return self.api.uno("SELECT leido_en FROM abet.recordatorio_destinatario WHERE recordatorio_id = %s", recordatorio)

    def fechas(self) -> list[tuple[str, Any]]:
        return self.dueno.execute("SELECT c.codigo, f.fecha::text FROM abet.fecha_limite_carrera f"
                                  " JOIN abet.carrera c USING (carrera_id) ORDER BY 1").fetchall()


@pytest.fixture
def caso(api: Any, mundo: dict[str, Any], caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch) -> Caso:
    caplog.set_level(logging.DEBUG)
    return Caso(api, mundo, caplog, monkeypatch)


def _hoy(caso: Caso) -> Any:
    return avisos.dia_de_lima(caso.api.uno("SELECT now()"))


def _declarar_903(caso: Caso) -> None:
    caso.mundo["r17"][703] = C.declarar(caso.dueno, caso.mundo["carga"][503], correo=V.PROFESOR["903"])


def _claves(valor: Any) -> set[str]:
    """Todas las claves de una respuesta, también las anidadas."""
    if isinstance(valor, dict):
        return set(valor).union(*(_claves(v) for v in valor.values()))
    return set().union(*(_claves(v) for v in valor)) if isinstance(valor, list) else set()


def _sin_datos_de_personas(caso: Caso, texto: str) -> None:
    assert "@" not in texto and "usuario_id" not in texto and not re.search(r"(?<!\d)\d{8}(?!\d)", texto), texto
    nombres = [n for (n,) in caso.dueno.execute("SELECT nombre FROM acceso.usuario_autorizado WHERE nombre IS NOT NULL")]
    assert nombres and not any(nombre in texto for nombre in nombres)


def _dar_nombres(caso: Caso) -> None:
    caso.dueno.execute("UPDATE acceso.usuario_autorizado SET nombre = 'Persona Inventada '"
                       " || translate(usuario_id::text, '0123456789', 'ABCDEFGHIJ')")


# --- Antecedentes ---

@given("el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso")
def _curso(caso: Caso) -> None:
    secciones = caso.estado("coordinacion.curso").json()["secciones"]
    assert [s["numero"] for s in secciones] == ["901", "902", "903"]


@given("la 901 con su R-17 declarado, la 902 sin carga y la 903 con una carga publicada sin declarar")
def _estados(caso: Caso) -> None:
    estados = caso.dueno.execute(
        "SELECT s.numero, c.carga_id IS NOT NULL, EXISTS (SELECT 1 FROM abet.mejora_declaracion m WHERE m.carga_id = c.carga_id)"
        " FROM abet.seccion s LEFT JOIN abet.carga c ON c.seccion_id = s.seccion_id AND c.estado = 'PUBLICADA'"
        " WHERE s.asignatura_id = %s ORDER BY 1", (caso.mundo["asignatura"][V.CURSO],)).fetchall()
    assert estados == [("901", True, True), ("902", False, False), ("903", True, False)]


# --- Enviar el recordatorio (US-386) ---

@given("coordinacion.curso con la ruta 36 leída, que da como enviables la 902 y la 903")
def _enviables(caso: Caso) -> None:
    secciones = caso.estado("coordinacion.curso").json()["secciones"]
    assert [s["numero"] for s in secciones if s["pendiente"] and s["docentes"] and not s["recordada_hoy"]] == ["902", "903"]
    caso.extras["pendientes"] = {s["numero"]: s["pendiente"] for s in secciones}


@given("la 903 que declara su R-17 antes del envío")
def _declara_antes(caso: Caso) -> None:
    _declarar_903(caso)


@given("la 902 asignada también a profesor.903 y a una cuenta dada de baja")
def _compartida(caso: Caso) -> None:
    caso.mundo["usuario"][CUENTA_DE_BAJA] = int(caso.api.uno(
        "INSERT INTO acceso.usuario_autorizado (correo, rol, activo) VALUES (%s, 'PROFESOR', false) RETURNING usuario_id",
        CUENTA_DE_BAJA))
    for correo in (V.PROFESOR["903"], CUENTA_DE_BAJA):
        V.dictar(caso.dueno, caso.mundo, correo, "902")


@given("coordinacion.curso con la ruta 36 leída y la 902 que pasa a tenerla como única docente antes del envío")
def _unica_docente(caso: Caso) -> None:
    assert caso.estado("coordinacion.curso").json()["secciones"][1]["docentes"] == 1
    V.dejar_de_dictar(caso.dueno, caso.mundo, V.PROFESOR["902"], "902")
    V.dictar(caso.dueno, caso.mundo, V.COORD_CURSO, "902")


@given(parsers.re(r"la 902 en el estado (?P<estado>.+)"))
def _en_el_estado(caso: Caso, estado: str) -> None:
    if estado == "R-17 declarado":
        C.publicar_seccion_022(caso.dueno, caso.mundo, V.CURSO, "902", 502, 702, C.CIFRAS_022[(V.CURSO, "902")])
    elif estado == "sin plan de medición":
        # El plan es del curso y las cargas de la 901 y la 903 lo usan, así que se retira sin sus claves foráneas, solo en esta base.
        with caso.dueno.transaction():
            caso.dueno.execute("SET LOCAL session_replication_role = replica")
            caso.dueno.execute("DELETE FROM abet.plan_medicion WHERE asignatura_id = %s", (caso.mundo["asignatura"][V.CURSO],))
    elif estado == "sin profesor asignado":
        V.dejar_de_dictar(caso.dueno, caso.mundo, V.PROFESOR["902"], "902")
    else:
        assert estado == "más PI que la plantilla y declarada", estado
        pis = [pi for (pi,) in caso.dueno.execute(
            "SELECT p.codigo FROM abet.pi p JOIN abet.catalogo_version cv USING (catalogo_version_id)"
            " WHERE cv.codigo = 'AMB-2026' AND p.so_numero <= 4 ORDER BY p.so_numero, p.numero LIMIT 7")]
        assert len(pis) == 7, "la plantilla del R-17 admite seis"
        C.plan(caso.dueno, V.CURSO, pis)
        C.publicar_seccion_022(caso.dueno, caso.mundo, V.CURSO, "902", 502, 702, {pi: (6, 10) for pi in pis})


@given("la 901 declarada con un borrador posterior de su profesor")
def _borrador_posterior(caso: Caso) -> None:
    caso.dueno.execute("UPDATE abet.mejora_borrador SET version = version + 1, actualizado_en = now() WHERE carga_id = %s",
                       (caso.mundo["carga"][501],))
    assert caso.api.uno("SELECT b.version > d.version_borrador FROM abet.mejora_borrador b JOIN abet.mejora_declaracion d"
                        " USING (carga_id) WHERE b.carga_id = %s", caso.mundo["carga"][501]) is True


@given(parsers.re(r"un recordatorio de la 902 enviado (?P<dia>hoy|ayer) a las (?P<hora>\d\d:\d\d) de Lima"))
def _enviado_antes(caso: Caso, dia: str, hora: str) -> None:
    V.recordar(caso.dueno, caso.mundo, "902", enviado_en=f"{_hoy(caso) - timedelta(days=dia == 'ayer')} {hora}-05")


@given("coordinacion.curso con la fila del curso 999001 también en 2026-1")
def _fila_en_2026_1(caso: Caso) -> None:
    caso.dueno.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id) SELECT %s, %s, periodo_id"
                       " FROM abet.periodo WHERE codigo = '2026-1'",
                       (caso.mundo["usuario"][V.COORD_CURSO], caso.mundo["asignatura"][V.CURSO]))


@given("la 903 con su única cuenta docente dada de baja")
def _docente_de_baja(caso: Caso) -> None:
    V.dar_de_baja(caso.dueno, V.PROFESOR["903"])


@given("una falla provocada al guardar los destinatarios de la 903")
def _falla_provocada(caso: Caso) -> None:
    V.fallar_al_guardar_destinatarios(caso.dueno, caso.mundo, "903")


@given("el curso 999001 que pasa a otra cuenta de coordinación y coordinacion.curso como docente de la 902")
def _pasa_a_otra(caso: Caso) -> None:
    # La sesión ya está abierta cuando el curso cambia de manos.
    assert caso.estado("coordinacion.curso").status_code == 200
    caso.dueno.execute("UPDATE acceso.coordinacion_alcance SET usuario_id = %s WHERE usuario_id = %s AND asignatura_id = %s",
                       (caso.mundo["usuario"][V.SIN_FILAS], caso.mundo["usuario"][V.COORD_CURSO], caso.mundo["asignatura"][V.CURSO]))
    V.dictar(caso.dueno, caso.mundo, V.COORD_CURSO, "902")


@when(parsers.re(r"coordinacion\.curso envía el recordatorio de la (?P<una>\d{3})(?: y la (?P<otra>\d{3}))?"))
def _envia(caso: Caso, una: str, otra: str | None) -> None:
    caso.enviar("coordinacion.curso", [caso.seccion(numero) for numero in (una, otra) if numero])


@when(parsers.re(r"coordinacion\.curso envía otro de la 902 hoy a las \d\d:\d\d de Lima"))
def _envia_otro(caso: Caso) -> None:
    caso.enviar("coordinacion.curso", [caso.seccion("902")])


@when("llegan a la vez dos envíos de la 902 de coordinacion.curso")
def _dos_envios(caso: Caso) -> None:
    clientes = [caso.api.sesion(V.COORD_CURSO) for _ in range(2)]
    salida = threading.Barrier(2)

    def enviar(cliente: Any) -> Any:
        salida.wait()
        return cliente.post("/api/recordatorios", params={"periodo": "2026-2", "asignatura": V.CURSO},
                            json={"secciones": [caso.seccion("902")]})

    with ThreadPoolExecutor(2) as hilos:
        caso.respuestas.extend(hilos.map(enviar, clientes))


@when(parsers.re(r"(?P<cuenta>.+) pide enviar el recordatorio de la 902 del curso 999001"))
def _pide_enviar(caso: Caso, cuenta: str) -> None:
    caso.enviar(cuenta, [caso.seccion("902")])


@when("coordinacion.curso envía a la vez el recordatorio de la 902 del curso 999001 y el de una sección del curso 999002")
def _envia_ajena(caso: Caso) -> None:
    caso.enviar("coordinacion.curso", [caso.seccion("902"), caso.seccion("901", V.OTRO_CURSO)])


@when("coordinacion.curso envía dos veces en la misma lista una sección del curso 999002")
def _envia_ajena_repetida(caso: Caso) -> None:
    caso.enviar("coordinacion.curso", [caso.seccion("901", V.OTRO_CURSO)] * 2)


@when("envía el recordatorio de la 902 de 2026-1")
def _envia_en_2026_1(caso: Caso) -> None:
    anterior = C.seccion(caso.dueno, V.CURSO, "902", "2026-1")
    caso.enviar("coordinacion.curso", [anterior], periodo="2026-1")


@when(parsers.re(r"coordinacion\.curso envía (?P<lista>una lista vacía|la 902 repetida|más de 100 secciones)"))
def _envia_lista(caso: Caso, lista: str) -> None:
    una = caso.seccion("902")
    caso.enviar("coordinacion.curso", {"una lista vacía": [], "la 902 repetida": [una, una],
                                       "más de 100 secciones": list(range(una, una + 101))}[lista])


@when(parsers.re(r"coordinacion\.curso pide la ruta (?P<ruta>36|37) del curso"))
def _pide_36_o_37(caso: Caso, ruta: str) -> None:
    if ruta == "36":
        caso.estado("coordinacion.curso")
    else:
        caso.enviar("coordinacion.curso", [caso.seccion("902")])


@then("la ruta 37 responde 201 con la 902 en enviados y 1 en destinatarios")
def _una_enviada(caso: Caso) -> None:
    assert caso.respuesta.status_code == 201
    assert caso.respuesta.json() == {"enviados": [{"seccion_id": caso.seccion("902"), "destinatarios": 1}], "omitidas": []}


def _destinatarios(caso: Caso) -> list[tuple[str, bool]]:
    return caso.dueno.execute(
        "SELECT u.correo, d.leido_en IS NOT NULL FROM abet.recordatorio r JOIN abet.recordatorio_destinatario d USING (recordatorio_id)"
        " JOIN acceso.usuario_autorizado u ON u.usuario_id = d.usuario_id WHERE r.seccion_id = %s ORDER BY 1",
        (caso.seccion("902"),)).fetchall()


@then("la base guarda un recordatorio de la 902 con profesor.902 como único destinatario y sin leer")
def _guarda_uno(caso: Caso) -> None:
    assert caso.guardados() == (1, 1) and _destinatarios(caso) == [(V.PROFESOR["902"], False)]
    assert caso.api.uno("SELECT enviado_por FROM abet.recordatorio") == caso.mundo["usuario"][V.COORD_CURSO]


@then("la ruta 37 responde 201 con la 902 en enviados y la 903 en omitidas con SIN_PENDIENTE")
def _una_y_una(caso: Caso) -> None:
    assert caso.respuesta.status_code == 201
    assert caso.respuesta.json() == {"enviados": [{"seccion_id": caso.seccion("902"), "destinatarios": 1}],
                                     "omitidas": [{"seccion_id": caso.seccion("903"), "motivo": "SIN_PENDIENTE"}]}


@then("la 901, que la ruta 36 da sin paso pendiente, no va en el pedido ni en la respuesta")
def _sin_la_901(caso: Caso) -> None:
    assert caso.extras["pendientes"]["901"] is False
    cuerpo = caso.respuesta.json()
    assert caso.seccion("901") not in {s["seccion_id"] for s in cuerpo["enviados"] + cuerpo["omitidas"]}


@then("la ruta 37 responde 201 con 2 en destinatarios")
def _dos_destinatarios(caso: Caso) -> None:
    assert caso.respuesta.status_code == 201 and caso.respuesta.json()["enviados"][0]["destinatarios"] == 2


@then("la base guarda como destinatarios a profesor.902 y profesor.903")
def _guarda_dos(caso: Caso) -> None:
    assert _destinatarios(caso) == [(V.PROFESOR["902"], False), (V.PROFESOR["903"], False)]


@then("la 902 sale en omitidas con SIN_DESTINATARIO")
def _sin_destinatario(caso: Caso) -> None:
    assert caso.respuesta.status_code == 201
    assert caso.respuesta.json()["omitidas"] == [{"seccion_id": caso.seccion("902"), "motivo": "SIN_DESTINATARIO"}]


@then("la base no guarda ningún recordatorio de la 902")
def _nada_de_la_902(caso: Caso) -> None:
    assert caso.api.uno("SELECT count(*) FROM abet.recordatorio WHERE seccion_id = %s", caso.seccion("902")) == 0


@then(parsers.re(r"la ruta (?P<ruta>35|37|38) responde (?P<codigo>\d{3}) con «(?P<detalle>.+)»(?P<resto> y no 403)?"))
def _responde_con(caso: Caso, ruta: str, codigo: str, detalle: str, resto: str | None) -> None:
    assert (caso.respuesta.status_code, caso.respuesta.json()) == (int(codigo), {"detail": detalle})


@then("la base no guarda ningún recordatorio")
@then("la base no guarda ningún recordatorio ni destinatario")
def _nada_guardado(caso: Caso) -> None:
    assert caso.guardados() == (0, 0)


@then("ninguna clave de la respuesta dice que hay un borrador")
def _sin_borrador(caso: Caso) -> None:
    assert _claves(caso.respuesta.json()) == {"detail"} and "borrador" not in caso.respuesta.text


@then("la base conserva un solo recordatorio de la 902 de hoy")
def _uno_de_hoy(caso: Caso) -> None:
    dias = [dia for (dia,) in caso.dueno.execute("SELECT (enviado_en AT TIME ZONE 'America/Lima')::date FROM abet.recordatorio"
                                                 " WHERE seccion_id = %s", (caso.seccion("902"),))]
    assert dias == [_hoy(caso)]


@then("la ruta 37 responde 201 con la 902 en enviados")
def _902_enviada(caso: Caso) -> None:
    assert caso.respuesta.status_code == 201
    assert [s["seccion_id"] for s in caso.respuesta.json()["enviados"]] == [caso.seccion("902")]


@then("uno responde 201 y el otro 409")
def _uno_y_otro(caso: Caso) -> None:
    assert sorted(r.status_code for r in caso.respuestas[-2:]) == [201, 409]


@then("la respuesta trae solo la clave detail")
def _solo_detail(caso: Caso) -> None:
    assert set(caso.respuesta.json()) == {"detail"}


@then("la ruta 37 responde 500")
def _responde_500(caso: Caso) -> None:
    assert (caso.respuesta.status_code, caso.respuesta.json()) == (500, {"detail": "Ocurrió un error interno. Intente de nuevo."})


@then("la respuesta es 403 y la base no cambia")
def _403_sin_cambio(caso: Caso) -> None:
    assert (caso.respuesta.status_code, caso.respuesta.json()) == (403, {"detail": "El curso no está a su cargo."})
    assert caso.guardados() == (0, 0)


# --- Recibir el recordatorio y anotar su lectura (US-387) ---

@given("un recordatorio de la 902")
@given("un recordatorio de la 902 sin leer")
def _recordatorio_902(caso: Caso) -> None:
    caso.recordatorios["902"] = V.recordar(caso.dueno, caso.mundo, "902")


@given("un recordatorio de la 903 sin leer")
def _recordatorio_903(caso: Caso) -> None:
    caso.recordatorios["903"] = V.recordar(caso.dueno, caso.mundo, "903")


@given("un recordatorio de la 902 y otro de la 903")
def _dos_recordatorios(caso: Caso) -> None:
    _recordatorio_902(caso)
    _recordatorio_903(caso)


@given("un recordatorio de la 902 leído por profesor.902 a las 09:00")
def _leido_a_las_9(caso: Caso) -> None:
    ayer = _hoy(caso) - timedelta(days=1)
    caso.recordatorios["902"] = V.recordar(caso.dueno, caso.mundo, "902", enviado_en=f"{ayer} 08:00-05", leido_en=f"{ayer} 09:00-05")


@given("profesor.902 sin su fila de docente en la 902")
def _sin_su_fila(caso: Caso) -> None:
    V.dejar_de_dictar(caso.dueno, caso.mundo, V.PROFESOR["902"], "902")


@given("profesor.903 con la respuesta de la ruta 34 que trae el recordatorio de la 903")
def _34_leida(caso: Caso) -> None:
    _recordatorio_903(caso)
    assert [r["recordatorio_id"] for r in caso.avisos("profesor.903").json()["recordatorios"]] == [caso.recordatorios["903"]]


@given("una cuenta COORDINADOR de otro curso con una fila de docente en la 902")
def _fila_fuera_del_alcance(caso: Caso) -> None:
    V.dictar(caso.dueno, caso.mundo, DOCENTE_AJENO, "902")
    V.fijar_fecha(caso.dueno, caso.mundo, "AMB", "2026-12-30")


@when(parsers.re(r"(?P<cuenta>profesor\.\d+) pide la ruta 34"))
def _pide_la_34(caso: Caso, cuenta: str) -> None:
    assert caso.avisos(cuenta).status_code == 200


@when("profesor.902 lo anota otra vez con la ruta 35")
def _anota_otra_vez(caso: Caso) -> None:
    caso.leer("profesor.902", [caso.recordatorios["902"]])


@when(parsers.re(r"(?P<cuenta>[a-z0-9.]+) pide la ruta 35 con (?P<cual>el de la 902|uno que no existe|los dos)"))
def _pide_la_35(caso: Caso, cuenta: str, cual: str) -> None:
    ids = {"el de la 902": [caso.recordatorios["902"]], "uno que no existe": [max(caso.recordatorios.values()) + 1000],
           "los dos": list(caso.recordatorios.values())}[cual]
    caso.leer(cuenta, ids)


@when(parsers.re(r"profesor\.902 pide la ruta 35 con (?P<lista>.+) en recordatorios"))
def _pide_la_35_mal(caso: Caso, lista: str) -> None:
    uno = caso.recordatorios["902"]
    caso.leer("profesor.902", {"una lista vacía": [], "el de la 902 repetido": [uno, uno],
                               "51 números distintos": list(range(uno, uno + 51)),
                               "un texto en lugar de un número entero": [str(uno)],
                               "un objeto con recordatorio_id": [{"recordatorio_id": uno}]}[lista])


@when("profesor.903 declara el R-17 y pide la ruta 34")
def _declara_y_pide(caso: Caso) -> None:
    _declarar_903(caso)
    assert caso.avisos("profesor.903").status_code == 200


@when(parsers.re(r"nadie con sesión pide la ruta (?P<ruta>34|35)"))
def _sin_sesion(caso: Caso, ruta: str) -> None:
    caso.avisos("nadie con sesión") if ruta == "34" else caso.leer("nadie con sesión", [1])


@when("declara el R-17 y después pide la ruta 35 con ese recordatorio")
def _declara_y_anota(caso: Caso) -> None:
    _declarar_903(caso)
    caso.leer("profesor.903", [caso.recordatorios["903"]])


@when("coordinacion.curso recuerda la 902 y esa cuenta pide la ruta 34")
def _recuerda_y_pide(caso: Caso) -> None:
    assert caso.enviar("coordinacion.curso", [caso.seccion("902")]).status_code == 201
    assert caso.avisos(DOCENTE_AJENO.removesuffix(DOMINIO)).status_code == 200


@then("la respuesta trae el recordatorio de la 902 sin leer y sin_leer vale 1")
def _trae_la_902(caso: Caso) -> None:
    cuerpo = caso.respuesta.json()
    assert [(r["recordatorio_id"], r["seccion_id"], r["leido"]) for r in cuerpo["recordatorios"]] == [
        (caso.recordatorios["902"], caso.seccion("902"), False)]
    assert cuerpo["sin_leer"] == 1


@then("no nombra la 903 ni dice quién lo envió")
def _sin_la_903(caso: Caso) -> None:
    [recordatorio] = caso.respuesta.json()["recordatorios"]
    assert set(recordatorio) == {"recordatorio_id", "seccion_id", "enviado_en", "leido"}
    assert recordatorio["seccion_id"] != caso.seccion("903") and "coordinacion" not in caso.respuesta.text


@then("la ruta 35 responde 204 con Cache-Control en no-store")
def _204_no_store(caso: Caso) -> None:
    assert (caso.respuesta.status_code, caso.respuesta.headers["cache-control"], caso.respuesta.content) == (204, "no-store", b"")


@then("la hora de lectura sigue siendo la de las 09:00")
def _sigue_a_las_9(caso: Caso) -> None:
    leido = caso.lectura(caso.recordatorios["902"]).astimezone(avisos.HORA_DE_LIMA)
    assert (leido.date(), f"{leido:%H:%M:%S}") == (_hoy(caso) - timedelta(days=1), "09:00:00")


@then("el recordatorio sigue sin leer")
def _sigue_sin_leer(caso: Caso) -> None:
    assert caso.lectura(caso.recordatorios["902"]) is None


@then("la respuesta no trae el recordatorio de la 903 y sin_leer vale 0")
@then("la respuesta no trae ningún recordatorio")
def _sin_recordatorios(caso: Caso) -> None:
    cuerpo = caso.respuesta.json()
    assert (cuerpo["recordatorios"], cuerpo["sin_leer"]) == ([], 0)


@then("la ruta 35 con ese recordatorio responde 403")
def _la_35_da_403(caso: Caso) -> None:
    respuesta = caso.leer("profesor.902", [caso.recordatorios["902"]])
    assert (respuesta.status_code, respuesta.json()) == (403, {"detail": "El aviso no está a su cargo."})
    assert caso.lectura(caso.recordatorios["902"]) is None


@then(parsers.re(r"la respuesta es (?P<codigo>401|403)"))
def _la_respuesta_es(caso: Caso, codigo: str) -> None:
    assert caso.respuesta.status_code == int(codigo)
    assert set(caso.respuesta.json()) == {"detail"}


@then("la ruta 35 responde 204")
def _responde_204(caso: Caso) -> None:
    assert caso.respuesta.status_code == 204
    assert caso.lectura(caso.recordatorios["903"]) is not None


@then("la ruta 35 responde 403 y los dos siguen sin leer")
def _403_y_sin_leer(caso: Caso) -> None:
    assert caso.respuesta.status_code == 403
    assert [caso.lectura(r) for r in caso.recordatorios.values()] == [None, None]


@then("la cuenta no es destinataria y su respuesta no trae el recordatorio ni la fecha del curso 999001")
def _no_es_destinataria(caso: Caso) -> None:
    assert _destinatarios(caso) == [(V.PROFESOR["902"], False)]
    cuerpo = caso.respuesta.json()
    assert (cuerpo["recordatorios"], cuerpo["fechas_limite"], cuerpo["sin_leer"]) == ([], [], 0)
    # La misma fecha sí llega a quien dicta la sección.
    assert [f["asignatura"] for f in caso.avisos("profesor.902").json()["fechas_limite"]] == [V.CURSO]


# --- Lo que ve la coordinación (US-388) ---

@given("la 902 con un recordatorio leído")
def _902_leida(caso: Caso) -> None:
    _dar_nombres(caso)
    ayer = _hoy(caso) - timedelta(days=1)
    V.recordar(caso.dueno, caso.mundo, "902", enviado_en=f"{ayer} 08:00-05", leido_en=f"{ayer} 09:00-05")


@given("la 902 sin ningún recordatorio y la 903 con uno")
def _solo_la_903(caso: Caso) -> None:
    _recordatorio_903(caso)


@when("coordinacion.curso pide la ruta 36")
def _pide_la_36(caso: Caso) -> None:
    assert caso.estado("coordinacion.curso").status_code == 200


@when(parsers.re(r"(?P<cuenta>.+) pide la ruta 36 del curso 999001"))
def _otra_pide_la_36(caso: Caso, cuenta: str) -> None:
    caso.estado(cuenta)


CLAVES_36 = {"seccion_id", "numero", "pendiente", "docentes", "recordada_hoy", "ultimo"}


@then("la respuesta trae solo las claves de su lista cerrada")
def _claves_de_la_36(caso: Caso) -> None:
    cuerpo = caso.respuesta.json()
    assert set(cuerpo) == {"fecha_limite", "secciones"} and all(set(s) == CLAVES_36 for s in cuerpo["secciones"])
    ultimo = cuerpo["secciones"][1]["ultimo"]
    assert set(ultimo) == {"enviado_en", "destinatarios", "leidos"} and (ultimo["destinatarios"], ultimo["leidos"]) == (1, 1)


@then("no trae nombres, correos, usuario_id ni datos de estudiantes")
def _sin_personas(caso: Caso) -> None:
    _sin_datos_de_personas(caso, caso.respuesta.text)


@then("las dos secciones traen la clave ultimo, en null la 902 y con sus datos la 903")
def _ultimo_null(caso: Caso) -> None:
    secciones = {s["numero"]: s for s in caso.respuesta.json()["secciones"]}
    assert "ultimo" in secciones["902"] and secciones["902"]["ultimo"] is None
    assert (secciones["903"]["ultimo"]["destinatarios"], secciones["903"]["ultimo"]["leidos"]) == (1, 0)


# --- La fecha límite de la carrera (US-389) ---

@given("hoy 2026-12-23 en Lima")
def _hoy_fijo(caso: Caso) -> None:
    V.fijar_ahora(caso.monkeypatch, "2026-12-23T10:00:00-05:00")


@given("un servidor en UTC con la hora 2026-12-24 02:00")
def _servidor_en_utc(caso: Caso) -> None:
    V.fijar_ahora(caso.monkeypatch, "2026-12-24T02:00:00+00:00")


@given("la carrera AMB con la fecha límite 2026-12-30")
@given("la carrera del curso 999001 con la fecha límite 2026-12-30")
def _amb_con_fecha(caso: Caso) -> None:
    V.fijar_fecha(caso.dueno, caso.mundo, "AMB", "2026-12-30")


@given("la carrera AMB con fecha límite en 2026-2 y ninguna en 2026-1")
def _amb_en_2026_2(caso: Caso) -> None:
    _amb_con_fecha(caso)
    _fila_en_2026_1(caso)
    C.seccion(caso.dueno, V.CURSO, "902", "2026-1")


@given(parsers.re(r"el curso 999001 en los planes vigentes de AMB, con (?P<amb>.+), y de IND, con (?P<ind>.+)"))
def _dos_carreras(caso: Caso, amb: str, ind: str) -> None:
    C.alcanzar_con_industrial_022(caso.dueno, caso.mundo)
    for carrera, texto in (("AMB", amb), ("IND", ind)):
        if texto != "ninguna fecha":
            V.fijar_fecha(caso.dueno, caso.mundo, carrera, texto.removeprefix("fecha "))


@given("la carrera AMB con fecha límite y el curso 999003, que ningún plan de estudios vigente trae")
def _999003_sin_plan(caso: Caso) -> None:
    _amb_con_fecha(caso)
    C.seccion(caso.dueno, "999003", "901")
    assert caso.api.uno("SELECT count(*) FROM abet.plan_estudios WHERE asignatura_id = %s", caso.mundo["asignatura"]["999003"]) == 0


@given("direccion.amb también con la fila de la carrera IND y las dos carreras con la fecha 2026-12-30")
def _dos_filas(caso: Caso) -> None:
    _hoy_fijo(caso)
    C.cuenta_coordinador(caso.dueno, V.DIRECCION, carrera="IND")
    for carrera in ("AMB", "IND"):
        V.fijar_fecha(caso.dueno, caso.mundo, carrera, "2026-12-30")


@given("la fecha límite de la carrera vencida ayer")
def _vencida_ayer(caso: Caso) -> None:
    V.fijar_fecha(caso.dueno, caso.mundo, "AMB", _hoy(caso) - timedelta(days=1))
    assert caso.avisos("profesor.902").json()["fechas_limite"][0]["estado"] == "VENCIDA"


@when("direccion.amb fija 2026-12-30, la cambia a 2026-12-31 y después la quita")
def _fija_cambia_y_quita(caso: Caso) -> None:
    for fecha in ("2026-12-30", "2026-12-31", None):
        caso.fecha("direccion.amb", "PUT", fecha)
        assert caso.fechas() == [("AMB", fecha)]


@when(parsers.re(r"direccion\.amb pide la fecha (?P<fecha>\S+)"))
def _pide_la_fecha(caso: Caso, fecha: str) -> None:
    # Una fecha vigente, para ver que un rechazo no la cambia.
    V.fijar_fecha(caso.dueno, caso.mundo, "AMB", "2026-12-28")
    caso.fecha("direccion.amb", "PUT", fecha)


@when(parsers.re(r"(?P<cuenta>.+) pide leer la fecha de AMB y después cambiarla"))
def _lee_y_cambia(caso: Caso, cuenta: str) -> None:
    if cuenta == "la coordinación de la carrera IND":
        C.cuenta_coordinador(caso.dueno, V.DIRECCION_IND, carrera="IND")
    if "acaba de perder" in cuenta:
        assert caso.fecha("direccion.amb").status_code == 200
        caso.dueno.execute("DELETE FROM acceso.coordinacion_alcance WHERE usuario_id = %s", (caso.mundo["usuario"][V.DIRECCION],))
    caso.fecha(cuenta)
    caso.fecha(cuenta, "PUT", str(_hoy(caso) + timedelta(days=1)))


@when(parsers.re(r"direccion\.amb pide leer y después fijar la fecha con (?P<cual>.+)"))
def _carrera_mal_formada(caso: Caso, cual: str) -> None:
    carrera = {"la consulta sin carrera": None, "la carrera amb en minúsculas": "amb", "la carrera A de una letra": "A",
               "la carrera AMB1 con una cifra": "AMB1"}[cual]
    consulta = {"periodo": "2026-2", **({} if carrera is None else {"carrera": carrera})}
    caso.pedir("direccion.amb", "GET", "/api/fecha-limite", params=consulta)
    caso.pedir("direccion.amb", "PUT", "/api/fecha-limite", params=consulta, json={"fecha": str(_hoy(caso))})


@when("direccion.amb fija 2026-12-30 y después la lee")
def _fija_y_lee(caso: Caso) -> None:
    caso.fecha("direccion.amb", "PUT", "2026-12-30")
    caso.fecha("direccion.amb")


@when("direccion.amb pide fijar la fecha de IND y la de una carrera que no existe")
def _ajena_y_ninguna(caso: Caso) -> None:
    for carrera in ("IND", "NOEXISTE"):
        caso.fecha("direccion.amb", "PUT", str(_hoy(caso)), carrera=carrera)


@when("profesor.902 y profesor.999002 piden la ruta 34")
def _dos_piden_la_34(caso: Caso) -> None:
    caso.avisos("profesor.902")
    caso.avisos("profesor.999002")


@when("profesor.902 pide la ruta 34 y coordinacion.curso la 36")
def _34_y_36(caso: Caso) -> None:
    caso.avisos("profesor.902")
    caso.estado("coordinacion.curso")


@when("la coordinación de 999003 pide la ruta 36")
def _999003_pide(caso: Caso) -> None:
    respuesta = caso.estado(V.COORD_999003.removesuffix(DOMINIO), curso="999003")
    assert respuesta.status_code == 200 and [s["numero"] for s in respuesta.json()["secciones"]] == ["901"]


@when("cambia la de IND a 2027-01-05")
def _cambia_ind(caso: Caso) -> None:
    assert caso.fecha("direccion.amb", "PUT", "2027-01-05", carrera="IND").status_code == 200


@when("direccion.amb pide fijar la fecha de 2026-1")
def _fija_2026_1(caso: Caso) -> None:
    caso.fecha("direccion.amb", "PUT", str(_hoy(caso)), periodo="2026-1")


def _export_902(caso: Caso, generador: ModuleType) -> bytes:
    """El export inventado de la 410 con la hoja de la 902 y sus dos primeros PI escritos como los del plan de 999001."""
    export = generador.sin_columnas(generador.leer_export(A.archivo(A.CORRECTO)), "5.3")
    encabezado = tuple(re.sub(r"^5\.1 ", "1.1 ", re.sub(r"^5\.2 ", "2.1 ", columna)) for columna in export.encabezado)
    return bytes(generador.a_bytes(generador.Export(export.hoja.replace("450002_410", "999001_902"), encabezado, export.filas)))


def _cargar_y_declarar(caso: Caso, generador: ModuleType) -> tuple[Any, Any]:
    """La subida del export de la 902 y la declaración de su R-17 por la API, con los estados que la base guarda."""
    cliente = caso.cliente("profesor.902")
    subida = A.subir(cliente, caso.seccion("902"), _export_902(caso, generador), "inventado_902.xlsx")
    assert (subida.status_code, subida.json()["estado"]) == (201, "PUBLICADA"), subida.text
    carga = subida.json()["carga_id"]
    indicadores = [{"pi": i["pi"], "tipo": i["tipo_registro"], "causa": f"Causa inventada de {i['pi']}.",
                    "accion": f"Acción inventada de {i['pi']}."}
                   for i in cliente.get(f"/api/cargas/{carga}/indicadores").json()["indicadores"] if i["tipo_registro"]]
    borrador = cliente.put(f"/api/cargas/{carga}/mejora/borrador", json={"version": 0, "indicadores": indicadores})
    assert borrador.status_code == 200, borrador.text
    declaracion = cliente.post(f"/api/cargas/{carga}/mejora/declaracion", json={"version": borrador.json()["version"]})
    return subida, declaracion


@when("profesor.902 sube el export de la 902 y después declara su R-17")
def _sube_y_declara(caso: Caso, generador: ModuleType) -> None:
    caso.respuestas.extend(_cargar_y_declarar(caso, generador))


@when("llegan a la vez dos fechas de direccion.amb para la carrera AMB")
def _dos_fechas(caso: Caso) -> None:
    clientes = [caso.api.sesion(V.DIRECCION) for _ in range(2)]
    fechas = [str(_hoy(caso) + timedelta(days=dias)) for dias in (10, 20)]
    salida = threading.Barrier(2)

    def fijar(cliente: Any, fecha: str) -> Any:
        salida.wait()
        return cliente.put("/api/fecha-limite", params={"periodo": "2026-2", "carrera": "AMB"}, json={"fecha": fecha})

    with ThreadPoolExecutor(2) as hilos:
        caso.respuestas.extend(hilos.map(fijar, clientes, fechas))
    caso.extras["fechas"] = fechas


@then("la ruta 38 responde 200 las tres veces")
def _200_tres_veces(caso: Caso) -> None:
    assert [r.status_code for r in caso.respuestas[-3:]] == [200, 200, 200]
    assert [r.json()["fecha_limite"] and r.json()["fecha_limite"]["fecha"] for r in caso.respuestas[-3:]] == [
        "2026-12-30", "2026-12-31", None]


@then("al quitarla las rutas 36 y 38 traen fecha_limite en null y la 34 no lista ningún curso de AMB")
def _sin_fecha_en_ninguna(caso: Caso) -> None:
    assert caso.fecha("direccion.amb").json() == {"fecha_limite": None}
    cuerpo = caso.estado("coordinacion.curso").json()
    assert "fecha_limite" in cuerpo and cuerpo["fecha_limite"] is None
    assert caso.avisos("profesor.902").json()["fechas_limite"] == []


@then("la base conserva una sola fila de la carrera en el periodo, sin fecha")
def _una_fila_sin_fecha(caso: Caso) -> None:
    assert caso.fechas() == [("AMB", None)]


@then("la fecha vigente de la carrera no cambia")
def _la_fecha_no_cambia(caso: Caso) -> None:
    assert caso.fechas() == [("AMB", "2026-12-28")]


@then("la ruta 38 responde 200")
def _la_38_da_200(caso: Caso) -> None:
    assert caso.respuesta.status_code == 200
    assert caso.fechas() == [("AMB", caso.respuesta.json()["fecha_limite"]["fecha"])] != [("AMB", "2026-12-28")]


@then(parsers.re(r"la ruta 38 responde (?P<codigo>\d{3}) con «(?P<detalle>.+)» las dos veces, sin decir la fecha"))
@then(parsers.re(r"la ruta 38 responde (?P<codigo>\d{3}) las dos veces con «(?P<detalle>.+)»"))
def _las_dos_veces(caso: Caso, codigo: str, detalle: str) -> None:
    assert [(r.status_code, r.json()) for r in caso.respuestas[-2:]] == [(int(codigo), {"detail": detalle})] * 2


@then("la base conserva 2026-12-30")
def _conserva_la_fecha(caso: Caso) -> None:
    assert caso.fechas() == [("AMB", "2026-12-30")]


@then("la base no guarda ninguna fecha")
def _ninguna_fecha(caso: Caso) -> None:
    assert caso.fechas() == []


@then("las dos respuestas son iguales, con la única clave fecha_limite y dentro fecha, estado y dias")
def _iguales(caso: Caso) -> None:
    fijada, leida = caso.respuestas[-2:]
    assert (fijada.status_code, leida.status_code) == (200, 200)
    assert fijada.json() == leida.json() == {"fecha_limite": {"fecha": "2026-12-30", "estado": "EN_PLAZO", "dias": 7}}


@then("cada uno recibe la misma fecha en su curso")
def _misma_fecha(caso: Caso) -> None:
    assert [[(f["asignatura"], f["fecha"]) for f in r.json()["fechas_limite"]] for r in caso.respuestas[-2:]] == [
        [("999001", "2026-12-30")], [("999002", "2026-12-30")]]


@then("la ruta 36 del curso 999001 en 2026-1 trae fecha_limite en null")
def _null_en_2026_1(caso: Caso) -> None:
    respuesta = caso.estado("coordinacion.curso", periodo="2026-1")
    assert respuesta.status_code == 200 and [s["numero"] for s in respuesta.json()["secciones"]] == ["902"]
    assert respuesta.json()["fecha_limite"] is None


@then(parsers.re(r"las dos dan la fecha (?P<fecha>\S+) para el curso 999001"))
def _las_dos_dan(caso: Caso, fecha: str) -> None:
    la_34, la_36 = (r.json() for r in caso.respuestas[-2:])
    assert [(f["asignatura"], f["fecha"]) for f in la_34["fechas_limite"]] == [("999001", fecha)]
    assert la_36["fecha_limite"]["fecha"] == fecha


@then("la respuesta trae fecha_limite en null")
def _fecha_null(caso: Caso) -> None:
    assert "fecha_limite" in caso.respuesta.json() and caso.respuesta.json()["fecha_limite"] is None


@then("la ruta 38 da 2027-01-05 para IND y 2026-12-30 para AMB")
def _una_por_carrera(caso: Caso) -> None:
    assert {c: caso.fecha("direccion.amb", carrera=c).json()["fecha_limite"]["fecha"] for c in ("IND", "AMB")} == {
        "IND": "2027-01-05", "AMB": "2026-12-30"}


@then("la carga se publica y la declaración se guarda como sin fecha límite")
def _se_publica_y_declara(caso: Caso) -> None:
    subida, declaracion = caso.respuestas[-2:]
    assert (subida.json()["estado"], declaracion.status_code) == ("PUBLICADA", 201), declaracion.text
    assert caso.api.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", subida.json()["carga_id"]) == 1
    # Ninguna de las dos respuestas nombra la fecha.
    assert not {"fecha_limite", "fechas_limite"} & (_claves(subida.json()) | _claves(declaracion.json()))


@then("las dos responden 200 y la base conserva una sola fila")
def _dos_200(caso: Caso) -> None:
    assert [r.status_code for r in caso.respuestas[-2:]] == [200, 200]
    assert len(caso.fechas()) == 1 and caso.fechas()[0][1] in caso.extras["fechas"]


@then("la ruta 34 y la ruta 36 dan la fecha del último cambio confirmado")
def _la_ultima(caso: Caso) -> None:
    # Con una sola fila, la que queda es la del último que confirma. El orden conocido lo prueba tests/test_api_avisos_028.py.
    ultima = caso.fechas()[0][1]
    assert caso.avisos("profesor.902").json()["fechas_limite"][0]["fecha"] == ultima
    assert caso.estado("coordinacion.curso").json()["fecha_limite"]["fecha"] == ultima


# --- El estado de la fecha (US-390) ---

@when(parsers.re(r"profesor\.902 pide la ruta 34 el (?P<hoy>\S+) en Lima"))
def _pide_la_34_el(caso: Caso, hoy: str) -> None:
    V.fijar_ahora(caso.monkeypatch, f"{hoy}T23:30:00-05:00")
    caso.avisos("profesor.902")


@then(parsers.re(r"la fecha del curso 999001 trae el estado (?P<estado>[A-Z_]+)"))
def _trae_el_estado(caso: Caso, estado: str) -> None:
    [fecha] = caso.respuesta.json()["fechas_limite"]
    assert (fecha["asignatura"], fecha["fecha"], fecha["estado"]) == ("999001", "2026-12-30", estado)


# --- Los avisos no llevan datos de personas (US-391) ---

@given("un recordatorio de la 902 y la fecha límite de la carrera AMB")
def _recordatorio_y_fecha(caso: Caso) -> None:
    _dar_nombres(caso)
    _recordatorio_902(caso)
    V.fijar_fecha(caso.dueno, caso.mundo, "AMB", _hoy(caso) + timedelta(days=5))


@when("se piden las rutas 34, 36, 37 y 38 con la cuenta que las usa")
def _se_piden(caso: Caso) -> None:
    caso.respuestas.clear()
    caso.avisos("profesor.902")
    caso.estado("coordinacion.curso")
    # La 902 ya se recordó hoy, así que la respuesta trae las dos listas.
    caso.enviar("coordinacion.curso", [caso.seccion("902"), caso.seccion("903")])
    caso.fecha("direccion.amb")
    caso.fecha("direccion.amb", "PUT", str(_hoy(caso)))


@then("cada respuesta trae solo las claves de su lista cerrada y Cache-Control no-store")
def _listas_cerradas(caso: Caso) -> None:
    fecha = {"fecha", "estado", "dias"}
    assert [r.status_code for r in caso.respuestas] == [200, 200, 201, 200, 200]
    assert {r.headers["cache-control"] for r in caso.respuestas} == {"no-store"}
    la_34, la_36, la_37, leida, fijada = (r.json() for r in caso.respuestas)
    assert set(la_34) == {"periodo", "sin_leer", "fechas_limite", "recordatorios"}
    assert [set(f) for f in la_34["fechas_limite"]] == [{"asignatura", *fecha}]
    assert [set(r) for r in la_34["recordatorios"]] == [{"recordatorio_id", "seccion_id", "enviado_en", "leido"}]
    assert set(la_36) == {"fecha_limite", "secciones"} and set(la_36["fecha_limite"]) == fecha
    assert all(set(s) == CLAVES_36 for s in la_36["secciones"])
    assert set(la_37) == {"enviados", "omitidas"}
    assert [set(e) for e in la_37["enviados"]] == [{"seccion_id", "destinatarios"}]
    assert [set(o) for o in la_37["omitidas"]] == [{"seccion_id", "motivo"}]
    assert all(set(r) == {"fecha_limite"} and set(r["fecha_limite"]) == fecha for r in (leida, fijada))


@then("ninguna trae un código de estudiante, un correo ni un nombre de persona")
def _ninguna_con_personas(caso: Caso) -> None:
    for respuesta in caso.respuestas:
        _sin_datos_de_personas(caso, respuesta.text)


@when("se leen las columnas de las tablas nuevas de la entrega 1")
def _se_leen_las_columnas(caso: Caso) -> None:
    caso.extras["columnas"] = caso.dueno.execute(
        "SELECT table_name, column_name, data_type FROM information_schema.columns WHERE table_schema = 'abet'"
        " AND table_name IN ('recordatorio', 'recordatorio_destinatario', 'fecha_limite_carrera')").fetchall()


@then("ninguna guarda texto libre, nombres, correos ni datos de estudiantes")
def _sin_texto_libre(caso: Caso) -> None:
    columnas = caso.extras["columnas"]
    assert {tabla for tabla, _, _ in columnas} == {"recordatorio", "recordatorio_destinatario", "fecha_limite_carrera"}
    assert {tipo for *_, tipo in columnas} == {"integer", "smallint", "date", "timestamp with time zone"}
    assert not any(re.search("nombre|correo|estudiante|texto|nota", columna) for _, columna, _ in columnas)


@when(parsers.re(r"el rol de la aplicación intenta (?P<accion>.+)"))
def _el_rol_intenta(caso: Caso, accion: str) -> None:
    V.recordar(caso.dueno, caso.mundo, "902")
    V.fijar_fecha(caso.dueno, caso.mundo, "AMB", "2026-12-30")
    sentencia = {"borrar un recordatorio": "DELETE FROM abet.recordatorio",
                 "cambiar la sección de un recordatorio": "UPDATE abet.recordatorio SET seccion_id = seccion_id",
                 "borrar una fecha límite": "DELETE FROM abet.fecha_limite_carrera",
                 "vaciar la tabla de destinatarios": "TRUNCATE abet.recordatorio_destinatario"}[accion]
    with psycopg.connect(caso.api.ajustes.database_url, autocommit=True) as app, pytest.raises(psycopg.Error) as falla:
        app.execute(sentencia)
    caso.extras["sqlstate"] = falla.value.sqlstate


@then(parsers.re(r"la base responde el SQLSTATE (?P<codigo>\d{5})"))
def _sqlstate(caso: Caso, codigo: str) -> None:
    assert caso.extras["sqlstate"] == codigo
    assert caso.guardados() == (1, 1) and caso.fechas() == [("AMB", "2026-12-30")]


@then("el registro trae evento=recordatorio_enviado con el usuario_id, el curso y cuántas secciones")
def _la_linea(caso: Caso) -> None:
    caso.extras["lineas"] = [r.getMessage() for r in caso.caplog.records
                             if r.name == "abet.api" and "evento=recordatorio_enviado" in r.getMessage()]
    assert caso.extras["lineas"] == [
        f"evento=recordatorio_enviado usuario_id={caso.mundo['usuario'][V.COORD_CURSO]} periodo=2026-2 asignatura=999001"
        " enviados=2 omitidas=0 destinatarios=2"]


@then("no trae nombres ni correos")
def _la_linea_sin_personas(caso: Caso) -> None:
    correos = [c for (c,) in caso.dueno.execute("SELECT correo FROM acceso.usuario_autorizado")]
    [linea] = caso.extras["lineas"]
    assert "@" not in linea and not any(correo.split("@")[0] in linea for correo in correos)


def _q29(caso: Caso) -> list[tuple[Any, ...]]:
    texto = (RAIZ / "db" / "pruebas" / "pruebas.sql").read_text(encoding="utf-8")
    consulta = re.search(r"\('Q29', '[^']*', \$q\$(.*?)\$q\$\)", texto, re.S)
    assert consulta is not None
    return caso.dueno.execute(consulta.group(1)).fetchall()


@given(parsers.re(r"un recordatorio sembrado (?P<falla>.+)"))
def _imposible(caso: Caso, falla: str) -> None:
    _dar_nombres(caso)
    # Uno sano de la 903, que Q29 no debe devolver.
    V.recordar(caso.dueno, caso.mundo, "903")
    assert _q29(caso) == []
    ayer = _hoy(caso) - timedelta(days=1)
    caso.recordatorios["902"] = V.recordar(caso.dueno, caso.mundo, "902", enviado_en=f"{ayer} 09:00-05", **{
        "sin ningún destinatario": {"correos": []}, "con quien lo envía de destinatario": {"correos": [V.COORD_CURSO]},
        "leído antes de su envío": {"leido_en": f"{ayer} 08:00-05"}}[falla])


@when("corre la consulta de control de los avisos")
def _corre_q29(caso: Caso) -> None:
    caso.extras["q29"] = _q29(caso)


@then("devuelve una fila sin nombres ni correos")
def _una_fila(caso: Caso) -> None:
    [fila] = caso.extras["q29"]
    assert caso.recordatorios["902"] in fila
    assert "@" not in str(fila) and "Persona Inventada" not in str(fila)


@then("sin esa siembra devuelve 0 filas, también después de cambiar la coordinación y el docente")
def _cero_filas(caso: Caso) -> None:
    for tabla in ("recordatorio_destinatario", "recordatorio"):
        caso.dueno.execute(f"DELETE FROM abet.{tabla} WHERE recordatorio_id = %s", (caso.recordatorios["902"],))
    assert _q29(caso) == []
    # El docente de la 903 pasa a coordinar el curso, y quien coordinaba pasa a dictarla.
    caso.dueno.execute("UPDATE acceso.usuario_autorizado SET rol = 'COORDINADOR' WHERE correo = %s", (V.PROFESOR["903"],))
    caso.dueno.execute("UPDATE acceso.coordinacion_alcance SET usuario_id = %s WHERE usuario_id = %s",
                       (caso.mundo["usuario"][V.PROFESOR["903"]], caso.mundo["usuario"][V.COORD_CURSO]))
    V.dejar_de_dictar(caso.dueno, caso.mundo, V.PROFESOR["903"], "903")
    V.dictar(caso.dueno, caso.mundo, V.COORD_CURSO, "903")
    assert _q29(caso) == []


@given("una base inventada sin las tablas de mensajes de la entrega 2")
def _sin_mensajes(caso: Caso) -> None:
    # La base desechable del escenario trae ya V1_26, y sin sus tres tablas queda como la de la entrega 1.
    caso.dueno.execute("DROP TABLE acceso.conversacion_lectura, acceso.mensaje, acceso.conversacion")
    assert caso.api.uno("SELECT to_regclass('acceso.conversacion') IS NULL AND to_regclass('acceso.mensaje') IS NULL"
                        " AND to_regclass('acceso.conversacion_lectura') IS NULL") is True


@when("corre el respaldo publicado con la entrega 1")
def _corre_el_respaldo(caso: Caso, base_desechable: ModuleType, tmp_path: Path) -> None:
    # El historial de Flyway, que la base desechable no trae porque se arma con psql y el respaldo exige.
    caso.dueno.execute("CREATE TABLE abet.flyway_schema_history (script text NOT NULL)")
    caso.dueno.execute("INSERT INTO abet.flyway_schema_history VALUES ('V1_18__enlace_de_activacion.sql'), ('V1_25__avisos.sql')")
    entorno = base_desechable._entorno()
    entorno.update({"NEON_HOST": entorno["PGHOST"], "NEON_DB": caso.api.base.nombre, "NEON_DB_USER": entorno.get("PGUSER", "postgres"),
                    "NEON_DB_PASSWORD": "sin-clave-en-el-cluster-desechable", "RESPALDO_CLAVE": "clave inventada de la prueba",
                    "PGSSLMODE": "disable", "PGSSLROOTCERT": "/dev/null"})
    caso.extras["respaldo"] = subprocess.run(
        ["bash", str(RAIZ / "db" / "herramientas" / "respaldar_neon.sh"), str(tmp_path / "respaldos")], env=entorno,
        capture_output=True, text=True, check=False, timeout=600)


@then("el respaldo termina bien y nombra las tres tablas que todavía no exige")
def _termina_bien(caso: Caso) -> None:
    corrida = caso.extras["respaldo"]
    assert corrida.returncode == 0, corrida.stderr[-1500:]
    assert [linea for linea in corrida.stdout.splitlines() if "V1_26" in linea] == [
        f"ok acceso.{tabla} es de V1_26 y esta base todavía no la tiene, así que el respaldo no la exige"
        for tabla in ("conversacion", "mensaje", "conversacion_lectura")]
