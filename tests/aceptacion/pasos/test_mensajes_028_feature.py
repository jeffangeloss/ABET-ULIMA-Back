"""Pasos de los seis .feature de la entrega 2 de la spec 028 que prueba el Back, con pytest-bdd en español (T987, US-392, US-393 y US-395 a
US-398).

Los .feature mandan. Cada «Entonces» se comprueba contra la API real con el rol de la aplicación, el registro y la base desechable, con
esperados escritos a mano desde el .feature. El mundo es el de tests/mensajes_de_prueba.py, con datos inventados.

- Los dos mensajes de los Antecedentes son de hace una hora, así que no gastan el cupo del minuto.
- Los envíos y las lecturas a la vez son transacciones reales. Una tabla cerrada o una transacción abierta fuerza su orden, y la prueba
  sigue cuando pg_stat_activity muestra que los demás esperan.
- Los escenarios @delegado_a_vitest y @playwright de estos archivos, y los de pantalla_mensajes, los prueba el Front.
"""

from __future__ import annotations

import logging
import re
import runpy
import subprocess
import uuid
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from pytest_bdd import given, parsers, scenario, then, when

from app import configuracion
from app.rutas import mensajes

RAIZ = Path(__file__).resolve().parents[3]
_modulo = runpy.run_path(str(RAIZ / "tests" / "avisos_de_prueba.py"))["_modulo"]
M, B, RUTAS = _modulo("mensajes_de_prueba"), _modulo("base_028_de_prueba"), _modulo("rutas_registradas")
V, A, C = M.V, M.A, M.C
P901, P902, P903, COORD = M.P901, M.P902, M.P903, M.COORD
sembrada, plantilla, mundo, base, api = V.sembrada, V.plantilla, V.mundo, A.base, A.api
pytestmark = pytest.mark.base
DIR = "specs/028-avisos-y-mensajes/aceptacion/"
FE = DIR + "enviar_mensaje.feature"
FL = DIR + "leer_la_conversacion.feature"
FC = DIR + "cambio_de_personas.feature"
FS = DIR + "mensajes_sin_leer.feature"
FG = DIR + "conservacion_de_mensajes.feature"
FP = DIR + "consulta_periodica.feature"
CUENTAS = {"nadie con sesión": None, "la coordinación de 999002": V.COORD_OTRO_CURSO}
OTRA_COORDINACION = V.COORD_999003
DOCENTE_NUEVO = V.PROFESOR_999002
SECRETO = "un texto que nadie debe ver"


# --- Los escenarios, uno por título del .feature ---

@scenario(FE, "El primer mensaje abre la conversación")
def test_fe_1_el_primer_mensaje_abre_la_conversacion() -> None:
    """US-393, escenario 1."""


@scenario(FE, "El largo del mensaje tiene límites")
def test_fe_2_el_largo_del_mensaje_tiene_limites() -> None:
    """US-393, escenario 2."""


@scenario(FE, "Un código o un correo rechaza el mensaje sin repetir el valor")
def test_fe_3_un_codigo_o_un_correo_rechaza_el_mensaje_sin_repetir_el_valor() -> None:
    """US-393, escenario 3."""


@scenario(FE, "Un número que no es un código se acepta")
def test_fe_4_un_numero_que_no_es_un_codigo_se_acepta() -> None:
    """US-393, escenario 4."""


@scenario(FE, "La base rechaza un código aunque la API se salte la validación")
def test_fe_5_la_base_rechaza_un_codigo_aunque_la_api_se_salte_la_validacion() -> None:
    """US-393, escenario 5."""


@scenario(FE, "Un reintento no duplica el mensaje")
def test_fe_6_un_reintento_no_duplica_el_mensaje() -> None:
    """US-393, escenario 6."""


@scenario(FE, "Nadie escribe en una conversación ajena")
def test_fe_7_nadie_escribe_en_una_conversacion_ajena() -> None:
    """US-393, escenario 7."""


@scenario(FE, "Demasiados mensajes seguidos esperan")
def test_fe_8_demasiados_mensajes_seguidos_esperan() -> None:
    """US-393, escenario 8."""


@scenario(FE, "Un mensaje enviado no se edita ni se borra")
def test_fe_9_un_mensaje_enviado_no_se_edita_ni_se_borra() -> None:
    """US-393, escenario 9."""


@scenario(FE, "Una clave ya usada con otro envío se rechaza sin devolver el mensaje")
def test_fe_10_una_clave_ya_usada_con_otro_envio_se_rechaza_sin_devolver_el_mensaje() -> None:
    """US-393, escenario 10."""


@scenario(FE, "Los envíos a la vez no pasan del cupo")
def test_fe_11_los_envios_a_la_vez_no_pasan_del_cupo() -> None:
    """US-393, escenario 11."""


@scenario(FE, "Dos primeros mensajes a la vez abren una sola conversación")
def test_fe_12_dos_primeros_mensajes_a_la_vez_abren_una_sola_conversacion() -> None:
    """US-393, escenario 12."""


@scenario(FE, "La API y la base juzgan igual cada texto")
def test_fe_13_la_api_y_la_base_juzgan_igual_cada_texto() -> None:
    """US-393, escenario 13."""


@scenario(FE, "Lo que el filtro no reconoce se guarda")
def test_fe_14_lo_que_el_filtro_no_reconoce_se_guarda() -> None:
    """US-393, escenario 14."""


@scenario(FL, "Cada parte lee los mismos mensajes en orden")
def test_fl_1_cada_parte_lee_los_mismos_mensajes_en_orden() -> None:
    """US-392, escenario 1."""


@scenario(FL, "Nadie más lee la conversación")
def test_fl_2_nadie_mas_lee_la_conversacion() -> None:
    """US-392, escenario 2."""


@scenario(FL, "Una conversación ajena y una que no existe responden lo mismo")
def test_fl_3_una_conversacion_ajena_y_una_que_no_existe_responden_lo_mismo() -> None:
    """US-392, escenario 3."""


@scenario(FL, "El Director que dicta una sección lee solo su propia conversación")
def test_fl_4_el_director_que_dicta_una_seccion_lee_solo_su_propia_conversacion() -> None:
    """US-392, escenario 4."""


@scenario(FL, "La coordinación que dicta en su curso no conversa consigo misma")
def test_fl_5_la_coordinacion_que_dicta_en_su_curso_no_conversa_consigo_misma() -> None:
    """US-392, escenario 5."""


@scenario(FL, "La lista de la coordinación trae a cada docente de su curso una vez")
def test_fl_6_la_lista_de_la_coordinacion_trae_a_cada_docente_de_su_curso_una_vez() -> None:
    """US-392, escenario 6."""


@scenario(FL, "La lista nombra al docente solo ante la coordinación y nunca con su correo")
def test_fl_7_la_lista_nombra_al_docente_solo_ante_la_coordinacion_y_nunca_con_su_correo() -> None:
    """US-392, escenario 7."""


@scenario(FL, "Una pareja sin mensajes abre una conversación vacía")
def test_fl_8_una_pareja_sin_mensajes_abre_una_conversacion_vacia() -> None:
    """US-392, escenario 8."""


@scenario(FL, "Los mensajes llegan de 50 en 50")
def test_fl_9_los_mensajes_llegan_de_50_en_50() -> None:
    """US-392, escenario 9."""


@scenario(FL, "Una fila docente fuera del alcance de la coordinación no abre conversaciones")
def test_fl_10_una_fila_docente_fuera_del_alcance_de_la_coordinacion_no_abre_conversaciones() -> None:
    """US-392, escenario 10."""


@scenario(FL, "Ninguna ruta del chat dice al docente quién es la coordinación")
def test_fl_11_ninguna_ruta_del_chat_dice_al_docente_quien_es_la_coordinacion() -> None:
    """US-392, escenario 11."""


@scenario(FC, "La coordinación nueva recibe las conversaciones del curso")
def test_fc_1_la_coordinacion_nueva_recibe_las_conversaciones_del_curso() -> None:
    """US-397, escenario 1."""


@scenario(FC, "La coordinación anterior pierde el acceso en su siguiente petición")
def test_fc_2_la_coordinacion_anterior_pierde_el_acceso_en_su_siguiente_peticion() -> None:
    """US-397, escenario 2."""


@scenario(FC, "El docente que deja el curso pierde el acceso y la coordinación conserva el hilo")
def test_fc_3_el_docente_que_deja_el_curso_pierde_el_acceso_y_la_coordinacion_conserva_el_hilo() -> None:
    """US-397, escenario 3."""


@scenario(FC, "No se escribe a quien ya no dicta el curso")
def test_fc_4_no_se_escribe_a_quien_ya_no_dicta_el_curso() -> None:
    """US-397, escenario 4."""


@scenario(FC, "El docente nuevo de la sección empieza con su conversación vacía")
def test_fc_5_el_docente_nuevo_de_la_seccion_empieza_con_su_conversacion_vacia() -> None:
    """US-397, escenario 5."""


@scenario(FC, "Un curso sin coordinación activa no recibe mensajes")
def test_fc_6_un_curso_sin_coordinacion_activa_no_recibe_mensajes() -> None:
    """US-397, escenario 6."""


@scenario(FC, "Un periodo cerrado se lee y no se escribe")
def test_fc_7_un_periodo_cerrado_se_lee_y_no_se_escribe() -> None:
    """US-397, escenario 7."""


@scenario(FC, "La coordinación nueva empieza con el historial leído")
def test_fc_9_la_coordinacion_nueva_empieza_con_el_historial_leido() -> None:
    """US-397, escenario 9."""


@scenario(FC, "El docente que llega a otra sección conserva su propia conversación")
def test_fc_10_el_docente_que_llega_a_otra_seccion_conserva_su_propia_conversacion() -> None:
    """US-397, escenario 10."""


@scenario(FC, "La coordinación encuentra la conversación de quien dejó el curso")
def test_fc_11_la_coordinacion_encuentra_la_conversacion_de_quien_dejo_el_curso() -> None:
    """US-397, escenario 11."""


@scenario(FC, "El docente que pasa a coordinar el curso no conserva una conversación consigo mismo")
def test_fc_12_el_docente_que_pasa_a_coordinar_el_curso_no_conserva_una_conversacion_consigo_mismo() -> None:
    """US-397, escenario 12."""


@scenario(FC, "Un docente retirado que nunca conversó responde como una conversación ajena")
def test_fc_13_un_docente_retirado_que_nunca_converso_responde_como_una_conversacion_ajena() -> None:
    """US-397, escenario 13."""


@scenario(FC, "El docente conserva su conversación en la lista cuando el curso queda sin coordinación")
def test_fc_14_el_docente_conserva_su_conversacion_en_la_lista_cuando_el_curso_queda_sin_coordinacion() -> None:
    """US-397, escenario 14."""


@scenario(FS, "La campana suma conversaciones y no mensajes")
def test_fs_1_la_campana_suma_conversaciones_y_no_mensajes() -> None:
    """US-396, escenario 1."""


@scenario(FS, "El mensaje propio no cuenta como sin leer")
def test_fs_2_el_mensaje_propio_no_cuenta_como_sin_leer() -> None:
    """US-396, escenario 2."""


@scenario(FS, "Abrir la conversación la marca leída hasta el último mensaje visto")
def test_fs_7_abrir_la_conversacion_la_marca_leida_hasta_el_ultimo_mensaje_visto() -> None:
    """US-396, escenario 7."""


@scenario(FS, "Nadie marca leída una conversación ajena")
def test_fs_8_nadie_marca_leida_una_conversacion_ajena() -> None:
    """US-396, escenario 8."""


@scenario(FS, "La otra parte no ve si su mensaje se leyó")
def test_fs_9_la_otra_parte_no_ve_si_su_mensaje_se_leyo() -> None:
    """US-396, escenario 9."""


@scenario(FS, "Un mensaje de otra conversación no sirve para marcar la lectura")
def test_fs_10_un_mensaje_de_otra_conversacion_no_sirve_para_marcar_la_lectura() -> None:
    """US-396, escenario 10."""


@scenario(FS, "Dos lecturas a la vez conservan la más avanzada")
def test_fs_11_dos_lecturas_a_la_vez_conservan_la_mas_avanzada() -> None:
    """US-396, escenario 11."""


@scenario(FG, "Los roles de los reportes no leen los mensajes")
def test_fg_1_los_roles_de_los_reportes_no_leen_los_mensajes() -> None:
    """US-398, escenario 1."""


@scenario(FG, "El respaldo lleva la tabla sin sus mensajes")
def test_fg_2_el_respaldo_lleva_la_tabla_sin_sus_mensajes() -> None:
    """US-398, escenario 2."""


@scenario(FG, "Ningún registro lleva el texto de un mensaje")
def test_fg_3_ningun_registro_lleva_el_texto_de_un_mensaje() -> None:
    """US-398, escenario 3."""


@scenario(FG, "Mientras la carrera no fije un plazo no se borra ningún mensaje")
def test_fg_4_mientras_la_carrera_no_fije_un_plazo_no_se_borra_ningun_mensaje() -> None:
    """US-398, escenario 4."""


@scenario(FG, "La consulta de control encuentra un código en un mensaje")
def test_fg_5_la_consulta_de_control_encuentra_un_codigo_en_un_mensaje() -> None:
    """US-398, escenario 5."""


@scenario(FP, "La consulta trae solo lo nuevo")
def test_fp_6_la_consulta_trae_solo_lo_nuevo() -> None:
    """US-395, escenario 6."""


@scenario(FP, "Dos mensajes a la vez no dejan un hueco")
def test_fp_7_dos_mensajes_a_la_vez_no_dejan_un_hueco() -> None:
    """US-395, escenario 7."""


# --- Estado y ayudas ---

@dataclass
class Caso:
    """Lo que pasa en un escenario. rutas guarda la última respuesta de cada ruta y extras, lo que un paso deja al siguiente."""

    api: Any
    mundo: dict[str, Any]
    caplog: pytest.LogCaptureFixture
    previos: list[int] = field(default_factory=list)
    clientes: dict[str | None, Any] = field(default_factory=dict)
    rutas: dict[int, Any] = field(default_factory=dict)
    extras: dict[str, Any] = field(default_factory=dict)

    @property
    def dueno(self) -> psycopg.Connection[Any]:
        return self.api.dueno  # type: ignore[no-any-return]

    def cliente(self, correo: str | None) -> Any:
        """El cliente de la cuenta, con la misma sesión en todo el escenario."""
        if correo not in self.clientes:
            self.clientes[correo] = self.api.cliente() if correo is None else self.api.sesion(correo)
        return self.clientes[correo]

    def pedir(self, ruta: int, correo: str | None, docente: str = P902, *, cuerpo: Any = None, **cambios: Any) -> Any:
        """Pide una de las rutas 34 y 39 a 42 y guarda su respuesta."""
        metodo, camino = {34: ("GET", "avisos"), 39: ("GET", "conversaciones"), 40: ("GET", "conversaciones/mensajes"),
                          41: ("POST", "conversaciones/mensajes"), 42: ("POST", "conversaciones/lectura")}[ruta]
        parametros = M.consulta(self.mundo, correo, docente, **cambios) if ruta >= 40 else {}
        self.rutas[ruta] = self.cliente(correo).request(metodo, f"/api/{camino}", params=parametros, json=cuerpo)
        self.extras["ultima"] = self.rutas[ruta]
        return self.rutas[ruta]

    def enviar(self, correo: str | None, texto: str = "Mensaje inventado", docente: str = P902, clave: str | None = None,
               **cambios: Any) -> Any:
        self.extras["antes"] = M.conteos(self.api)
        return self.pedir(41, correo, docente, cuerpo={"texto": texto, "clave_envio": clave or str(uuid.uuid4())}, **cambios)

    def lista(self, correo: str) -> list[dict[str, Any]]:
        return self.pedir(39, correo).json()["conversaciones"]  # type: ignore[no-any-return]

    def sin_leer(self, correo: str) -> int:
        return sum(c["sin_leer"] for c in self.lista(correo))

    def textos(self, correo: str, docente: str = P902, **cambios: Any) -> list[str]:
        return [m["texto"] for m in self.pedir(40, correo, docente, **cambios).json()["mensajes"]]


@pytest.fixture
def caso(api: Any, mundo: dict[str, Any], caplog: pytest.LogCaptureFixture) -> Caso:
    caplog.set_level(logging.DEBUG)
    return Caso(api, mundo, caplog)


def _correo(cuenta: str) -> str | None:
    return CUENTAS[cuenta] if cuenta in CUENTAS else f"{cuenta}@example.invalid"


def _registro(caso: Caso) -> str:
    """Todo lo registrado con sus errores, sin las líneas de pytest-bdd, que traen los datos del propio paso."""
    formato = logging.Formatter("%(name)s %(message)s")
    return "\n".join(formato.format(r) for r in caso.caplog.records if not r.name.startswith("pytest_bdd"))


def _es_403(respuesta: Any) -> bool:
    return (respuesta.status_code, respuesta.json()) == (403, M.AJENA)


CUENTA = r"(?P<cuenta>profesor\.90\d|coordinacion\.curso|direccion\.amb|nadie con sesión|la coordinación de 999002)"


# --- Antecedentes ---

@given("el curso inventado 999001 de 2026-2 con las secciones 901, 902 y 903 y su coordinación coordinacion.curso")
def _curso(caso: Caso) -> None:
    assert [(c["secciones"], c["profesor"]) for c in caso.lista(COORD)] == [
        ([numero], caso.mundo["usuario"][V.PROFESOR[numero]]) for numero in ("901", "902", "903")]


@given("una conversación del curso con profesor.902 que tiene dos mensajes inventados")
def _conversacion(caso: Caso) -> None:
    hace_una_hora = caso.api.uno("SELECT clock_timestamp()") - timedelta(hours=1)
    caso.previos = M.conversar(caso.dueno, caso.mundo, P902, [(P902, M.DOS[0]), (COORD, M.DOS[1])], enviado_en=hace_una_hora)


# --- Respuestas que comparten varios escenarios ---

@then(parsers.re(r"la ruta (?P<ruta>\d+) responde (?P<estado>\d+)"))
def _responde(caso: Caso, ruta: str, estado: str) -> None:
    assert caso.rutas[int(ruta)].status_code == int(estado), caso.rutas[int(ruta)].text


@then(parsers.re(r"la ruta (?P<ruta>\d+) responde (?P<estado>\d+) con «(?P<texto>.+)»"))
def _responde_con(caso: Caso, ruta: str, estado: str, texto: str) -> None:
    respuesta = caso.rutas[int(ruta)]
    assert (respuesta.status_code, respuesta.json()) == (int(estado), {"detail": texto})


@then("la respuesta es 403")
def _es_403_a_secas(caso: Caso) -> None:
    assert _es_403(caso.extras["ultima"])


@then("la respuesta es 403 con «La conversación no está a su cargo.»")
def _es_403_con_texto(caso: Caso) -> None:
    assert _es_403(caso.extras["ultima"])


@then("la base no guarda el mensaje")
def _no_guarda(caso: Caso) -> None:
    assert M.conteos(caso.api) == caso.extras["antes"] == (1, 2)


@when(parsers.re(CUENTA + r" pide la ruta (?P<ruta>34|39|40|41)(?: de la conversación con profesor\.902)?"))
def _pide(caso: Caso, cuenta: str, ruta: str) -> None:
    correo = _correo(cuenta)
    caso.enviar(correo) if ruta == "41" else caso.pedir(int(ruta), correo)


# --- Leer la conversación (US-392) ---

@then("la respuesta trae los dos mensajes en orden y dice de qué lado es cada uno")
def _los_dos(caso: Caso) -> None:
    cuerpo = caso.rutas[40].json()
    assert [(m["mensaje_id"], m["lado"], m["texto"]) for m in cuerpo["mensajes"]] == [
        (caso.previos[0], "PROFESOR", M.DOS[0]), (caso.previos[1], "COORDINACION", M.DOS[1])]


@then("la respuesta no dice si la conversación existe")
def _no_dice(caso: Caso) -> None:
    ajena = caso.rutas[40]
    correo = next(reversed(caso.clientes))
    inexistente = caso.pedir(40, correo, profesor=10**6)
    assert (ajena.status_code, ajena.content) == (inexistente.status_code, inexistente.content)


@when(parsers.re(r"profesor\.901 pide la conversación de (?P<parte>.+)"))
def _pide_la_de(caso: Caso, parte: str) -> None:
    if parte == "una cuenta retirada sin mensajes":
        V.dejar_de_dictar(caso.dueno, caso.mundo, P903, "903")
    profesor = {"profesor.902": caso.mundo["usuario"][P902], "una cuenta que no existe": 10**6,
                "una cuenta que no dicta el curso": caso.mundo["usuario"][DOCENTE_NUEVO],
                "una cuenta retirada sin mensajes": caso.mundo["usuario"][P903]}[parte]
    caso.pedir(40, P901, profesor=profesor)


@given("direccion.amb como docente de la 903")
def _director_docente(caso: Caso) -> None:
    V.dictar(caso.dueno, caso.mundo, V.DIRECCION, "903")


@then("la lista trae solo su conversación, del lado del profesor")
def _solo_la_suya(caso: Caso) -> None:
    [suya] = caso.rutas[39].json()["conversaciones"]
    assert (suya["asignatura"], suya["lado"], suya["secciones"]) == (V.CURSO, "PROFESOR", ["903"]) and "profesor" not in suya


@then("la ruta 40 de la conversación con profesor.902 le responde 403")
def _la_40_al_director(caso: Caso) -> None:
    assert _es_403(caso.pedir(40, V.DIRECCION))


@given("coordinacion.curso como docente de la 902")
def _coordinacion_docente(caso: Caso) -> None:
    V.dictar(caso.dueno, caso.mundo, COORD, "902")


@when("pide la ruta 39")
def _pide_la_39(caso: Caso) -> None:
    caso.pedir(39, COORD)


@then("la lista no trae una conversación consigo misma")
def _sin_si_misma(caso: Caso) -> None:
    lista = caso.rutas[39].json()["conversaciones"]
    assert {c["lado"] for c in lista} == {"COORDINACION"}
    assert sorted(c["profesor"] for c in lista) == sorted(caso.mundo["usuario"][docente] for docente in (P901, P902, P903))


@given("profesor.903 como docente también de la 901")
def _dos_secciones(caso: Caso) -> None:
    V.dictar(caso.dueno, caso.mundo, P903, "901")


@then("profesor.903 sale una sola vez con sus secciones 901 y 903")
def _una_sola_vez(caso: Caso) -> None:
    lista = caso.rutas[39].json()["conversaciones"]
    assert [c["secciones"] for c in lista if c["profesor"] == caso.mundo["usuario"][P903]] == [["901", "903"]]


@then("la lista trae también a quien todavía no tiene mensajes")
def _tambien_sin_mensajes(caso: Caso) -> None:
    lista = caso.rutas[39].json()["conversaciones"]
    assert {c["profesor"] for c in lista if c["ultimo_en"] is None} == {caso.mundo["usuario"][d] for d in (P901, P903)}


@given("profesor.902 con nombre y profesor.903 sin nombre")
def _nombres(caso: Caso) -> None:
    M.nombrar(caso.dueno)


@then("trae el nombre inventado de profesor.902 y null en el de profesor.903")
def _nombre_y_null(caso: Caso) -> None:
    nombres = {c["profesor"]: c["docente"] for c in caso.rutas[39].json()["conversaciones"]}
    assert nombres[caso.mundo["usuario"][P902]] == M.NOMBRES[P902] and nombres[caso.mundo["usuario"][P903]] is None


@then("ninguna respuesta trae correos, y al profesor no se le da el nombre de la coordinación")
def _sin_correos(caso: Caso) -> None:
    respuestas = [caso.rutas[39], caso.pedir(40, COORD), caso.pedir(39, P902), caso.pedir(40, P902)]
    assert all(r.status_code == 200 and "@" not in r.text and M.NOMBRES[COORD] not in r.text for r in respuestas)


@given("profesor.901 sin mensajes con la coordinación")
def _sin_mensajes(caso: Caso) -> None:
    assert caso.api.uno("SELECT count(*) FROM acceso.conversacion WHERE profesor_id = %s", caso.mundo["usuario"][P901]) == 0


@when(parsers.re(CUENTA + r" pide la ruta 40 de esa conversación"))
def _pide_la_vacia(caso: Caso, cuenta: str) -> None:
    caso.pedir(40, _correo(cuenta), P901)


@then("la ruta 40 responde 200 sin mensajes y la base no crea ninguna conversación")
def _vacia_sin_crear(caso: Caso) -> None:
    assert caso.rutas[40].status_code == 200
    assert caso.rutas[40].json() == {"mensajes": [], "hay_mas": False, "puede_escribir": True} and M.conteos(caso.api) == (1, 2)


@given("una conversación con 120 mensajes inventados")
def _ciento_veinte(caso: Caso) -> None:
    caso.previos += M.conversar(caso.dueno, caso.mundo, P902, [(P902, f"Mensaje {n}") for n in range(118)])


@when("profesor.902 pide la ruta 40 y después dos veces los anteriores")
def _tres_paginas(caso: Caso) -> None:
    paginas = [caso.pedir(40, P902).json()]
    for _ in range(2):
        paginas.append(caso.pedir(40, P902, antes=paginas[-1]["mensajes"][0]["mensaje_id"]).json())
    caso.extras["paginas"] = paginas


@then("recibe 50, 50 y 20 mensajes, sin repetir ni saltar ninguno")
def _sin_saltos(caso: Caso) -> None:
    paginas = [[m["mensaje_id"] for m in pagina["mensajes"]] for pagina in caso.extras["paginas"]]
    assert [len(p) for p in paginas] == [50, 50, 20] and paginas[2] + paginas[1] + paginas[0] == caso.previos


@then("solo la última respuesta dice que no hay más")
def _no_hay_mas(caso: Caso) -> None:
    assert [p["hay_mas"] for p in caso.extras["paginas"]] == [True, True, False]


@given("una cuenta COORDINADOR de otro curso con una fila de docente en la 902")
def _fila_fuera_del_alcance(caso: Caso) -> None:
    V.dictar(caso.dueno, caso.mundo, V.COORD_OTRO_CURSO, "902")


@when("esa cuenta pide las rutas 39 y 40 del curso 999001")
def _pide_las_dos(caso: Caso) -> None:
    caso.pedir(39, V.COORD_OTRO_CURSO)
    caso.pedir(40, V.COORD_OTRO_CURSO, V.COORD_OTRO_CURSO)


@then("la lista no trae el curso y la ruta 40 responde 403")
def _sin_el_curso(caso: Caso) -> None:
    assert {c["asignatura"] for c in caso.rutas[39].json()["conversaciones"]} == {V.OTRO_CURSO}
    assert _es_403(caso.rutas[40]) and _es_403(caso.pedir(40, V.COORD_OTRO_CURSO))


@given("coordinacion.curso con un nombre inventado y un mensaje suyo sin leer")
def _coordinacion_con_nombre(caso: Caso) -> None:
    M.nombrar(caso.dueno)
    assert caso.sin_leer(P902) == 1


def _claves(valor: Any) -> set[str]:
    """Todas las claves de una respuesta, también las anidadas."""
    if isinstance(valor, dict):
        return set(valor).union(*(_claves(v) for v in valor.values()))
    return set().union(*(_claves(v) for v in valor)) if isinstance(valor, list) else set()


MENSAJE = {"mensaje_id", "lado", "texto", "enviado_en"}
CLAVES_DEL_DOCENTE = {
    "34": {"periodo", "sin_leer", "conversaciones_sin_leer", "sin_leer_con_la_carrera", "fechas_limite", "recordatorios"},
    "39": {"conversaciones", "con_la_carrera", "asignatura", "lado", "secciones", "sin_leer", "ultimo_en", "puede_escribir"},
    "40": {"mensajes", "hay_mas", "puede_escribir"} | MENSAJE, "41": MENSAJE}


@then("la respuesta no trae el nombre, el correo ni el identificador de cuenta de la coordinación")
def _sin_la_coordinacion(caso: Caso) -> None:
    [(ruta, respuesta)] = [(r, v) for r, v in caso.rutas.items() if v is caso.extras["ultima"]]
    assert respuesta.status_code in (200, 201) and M.NOMBRES[COORD] not in respuesta.text and "@" not in respuesta.text
    # El identificador es un número pequeño que puede coincidir con otro, así que se mira que ninguna clave lo lleve.
    assert _claves(respuesta.json()) == CLAVES_DEL_DOCENTE[str(ruta)]


# --- Enviar un mensaje (US-393) ---

@when(parsers.re(CUENTA + r" envía «(?P<texto>.+)» en la conversación con profesor\.901"))
def _envia_el_primero(caso: Caso, cuenta: str, texto: str) -> None:
    caso.extras["lado"] = "PROFESOR" if cuenta == "profesor.901" else "COORDINACION"
    caso.extras["texto"] = texto
    caso.enviar(_correo(cuenta), texto, P901)


@then("la ruta 41 responde 201 con el mensaje")
def _201_con_el_mensaje(caso: Caso) -> None:
    cuerpo = caso.rutas[41].json()
    assert caso.rutas[41].status_code == 201 and set(cuerpo) == MENSAJE
    assert (cuerpo["lado"], cuerpo["texto"]) == (caso.extras["lado"], caso.extras["texto"])


def _de_la_901(caso: Caso) -> tuple[int, int]:
    [fila] = caso.dueno.execute("SELECT count(DISTINCT c.conversacion_id), count(m.mensaje_id) FROM acceso.conversacion c"
                                " LEFT JOIN acceso.mensaje m USING (conversacion_id) WHERE c.profesor_id = %s",
                                (caso.mundo["usuario"][P901],)).fetchall()
    return fila  # type: ignore[no-any-return]


@then("la base guarda una conversación y un mensaje")
def _una_y_uno(caso: Caso) -> None:
    assert _de_la_901(caso) == (1, 1)


@when(parsers.re(r"profesor\.902 envía un texto de (?P<largo>.+)"))
def _envia_de_largo(caso: Caso, largo: str) -> None:
    caso.enviar(P902, "   " if largo == "solo espacios" else "a" * int(largo.split()[0]))


VALORES = {"el código inventado 99000001": "99000001", "el código 99000001 pegado a una letra": "a99000001",
           "un correo de example.invalid": "persona.inventada@example.invalid"}


@when(parsers.re(r"profesor\.902 envía un texto con (?P<dato>.+)"))
def _envia_con_dato(caso: Caso, dato: str) -> None:
    caso.extras["valor"] = VALORES[dato]
    caso.enviar(P902, f"Revise esto {VALORES[dato]} por favor")


@then("ni la respuesta ni el registro contienen el valor")
def _sin_el_valor(caso: Caso) -> None:
    assert M.lineas(caso.caplog, "mensaje_rechazado") and caso.extras["valor"] not in caso.rutas[41].text + _registro(caso)


@when(parsers.re(r"profesor\.902 envía «(?P<texto>.+)»"))
def _envia_el_texto(caso: Caso, texto: str) -> None:
    assert caso.enviar(P902, texto).json()["texto"] == texto


def _insertar(caso: Caso, texto: str) -> psycopg.Error | None:
    try:
        M.conversar(caso.dueno, caso.mundo, P902, [(P902, texto)])
    except psycopg.Error as falla:
        return falla
    return None


@when("se inserta en la base un mensaje con el código inventado 99000001")
def _inserta_un_codigo(caso: Caso) -> None:
    caso.extras["falla"] = _insertar(caso, "Revise esto 99000001")


@then("la base lo rechaza por su restricción")
def _lo_rechaza_la_base(caso: Caso) -> None:
    falla = caso.extras["falla"]
    assert (falla.sqlstate, falla.diag.constraint_name) == ("23514", "ck_mensaje_sin_codigos")


@given("un mensaje de profesor.902 enviado con una clave de envío")
def _enviado_con_clave(caso: Caso) -> None:
    caso.extras["clave"] = str(uuid.uuid4())
    caso.extras["primero"] = caso.enviar(P902, SECRETO, clave=caso.extras["clave"])
    assert caso.extras["primero"].status_code == 201


@when("el mismo pedido llega otra vez con la misma clave")
def _llega_otra_vez(caso: Caso) -> None:
    M.conversar(caso.dueno, caso.mundo, P902, [(P902, f"Mensaje {n}") for n in range(9)])
    assert caso.enviar(P902, "Otro mensaje").status_code == 429
    caso.enviar(P902, SECRETO, clave=caso.extras["clave"])


@then("la ruta 41 responde 200 con el mensaje ya guardado, también con el cupo del minuto agotado")
def _200_con_el_mismo(caso: Caso) -> None:
    assert (caso.rutas[41].status_code, caso.rutas[41].json()) == (200, caso.extras["primero"].json())


@then("la base conserva un solo mensaje")
def _uno_solo(caso: Caso) -> None:
    assert caso.api.uno("SELECT count(*) FROM acceso.mensaje WHERE clave_envio = %s::uuid OR texto = %s",
                        caso.extras["clave"], SECRETO) == 1


@when(parsers.re(CUENTA + r" envía un mensaje(?: en (?:la conversación con profesor\.902|su conversación))?"))
def _envia_en_la_902(caso: Caso, cuenta: str) -> None:
    caso.enviar(_correo(cuenta))


@given("10 mensajes de profesor.902 en el último minuto")
def _diez(caso: Caso) -> None:
    M.conversar(caso.dueno, caso.mundo, P902, [(P902, f"Mensaje {n}") for n in range(10)])


@when("envía otro")
def _envia_otro(caso: Caso) -> None:
    caso.enviar(P902)


@when(parsers.re(r"el rol de la aplicación intenta (?P<accion>editar|borrar) un mensaje guardado"))
def _el_rol_intenta(caso: Caso, accion: str) -> None:
    sentencia = {"editar": "UPDATE acceso.mensaje SET texto = 'otro'", "borrar": "DELETE FROM acceso.mensaje"}[accion]
    with psycopg.connect(caso.api.ajustes.database_url, autocommit=True) as app, pytest.raises(psycopg.Error) as falla:
        app.execute(sentencia)
    caso.extras["falla"] = falla.value


@then("la base responde el SQLSTATE 42501")
def _sin_permiso(caso: Caso) -> None:
    assert caso.extras["falla"].sqlstate == "42501"


@then("la API no tiene una ruta para hacerlo")
def _sin_ruta(caso: Caso) -> None:
    del_chat = {o for o in RUTAS.operaciones(caso.cliente(P902)) if o[1].startswith("/api/conversaciones")}
    assert del_chat == {("GET", "/api/conversaciones"), ("GET", "/api/conversaciones/mensajes"),
                        ("POST", "/api/conversaciones/mensajes"), ("POST", "/api/conversaciones/lectura")}


@when(parsers.re(r"esa cuenta usa la misma clave con (?P<cambio>otro texto|otra conversación)"))
def _misma_clave(caso: Caso, cambio: str) -> None:
    if cambio == "otro texto":
        caso.enviar(P902, "Otro texto", clave=caso.extras["clave"])
    else:
        V.dictar(caso.dueno, caso.mundo, P902, "901", V.OTRO_CURSO)
        caso.enviar(P902, SECRETO, clave=caso.extras["clave"], asignatura=V.OTRO_CURSO)


@then("la respuesta no trae ningún mensaje y la base no cambia")
def _sin_mensaje(caso: Caso) -> None:
    assert set(caso.rutas[41].json()) == {"detail"} and SECRETO not in caso.rutas[41].text
    assert M.conteos(caso.api) == caso.extras["antes"] == (1, 3)


@given("una coordinación con 9 mensajes en el último minuto")
def _nueve(caso: Caso) -> None:
    M.conversar(caso.dueno, caso.mundo, P902, [(COORD, f"Mensaje {n}") for n in range(9)])


@when("envía a la vez un mensaje a dos docentes distintos")
def _a_dos_docentes(caso: Caso) -> None:
    caso.extras["a_la_vez"] = M.enviar_a_la_vez(caso.api, [
        M.preparar(caso.api, caso.mundo, COORD, "Mensaje inventado", docente) for docente in (P901, P903)])


@then("uno responde 201 y el otro 429")
def _uno_y_otro(caso: Caso) -> None:
    assert sorted(r.status_code for r in caso.extras["a_la_vez"]) == [201, 429]


@when("las dos partes envían a la vez su primer mensaje")
def _las_dos_partes(caso: Caso) -> None:
    caso.extras["a_la_vez"] = M.enviar_a_la_vez(caso.api, [
        M.preparar(caso.api, caso.mundo, cuenta, "Mensaje inventado", P901) for cuenta in (P901, COORD)])


@then("la base guarda una conversación con dos mensajes")
def _una_con_dos(caso: Caso) -> None:
    assert [r.status_code for r in caso.extras["a_la_vez"]] == [201, 201] and _de_la_901(caso) == (1, 2)


# Cada texto como llega a la ruta y como queda ya normalizado, escrito a mano.
TEXTOS = {"una palabra con la tilde en dos caracteres": ("revisio\u0301n", "revisi\u00f3n"),
          "un texto con salto de línea y tabulación": ("uno\r\n\tdos", "uno\n\tdos"),
          "solo espacios duros": ("\u00a0\u00a0", "\u00a0\u00a0"),
          "una fecha escrita con 8 cifras seguidas": ("El 10000004", "El 10000004"),
          "un teléfono de 9 cifras": ("Llame al 900000001", "Llame al 900000001"),
          "una referencia de tres letras y 8 cifras": ("ABC99000001", "ABC99000001"),
          "solo un espacio de ancho cero": ("\u200b", "\u200b"),
          "solo un relleno coreano": ("\u3164", "\u3164"),
          "solo un braille en blanco": ("\u2800", "\u2800"),
          "un espacio de ancho cero junto a una letra": ("a\u200b", "a\u200b"),
          "un emoji compuesto con U+200D": ("\U0001f469\u200d\U0001f467", "\U0001f469\u200d\U0001f467")}


@when(parsers.re(r"(?P<texto>.+) se envía por la ruta 41 y se inserta en la base ya normalizado"))
def _por_las_dos(caso: Caso, texto: str) -> None:
    enviado, normalizado = TEXTOS[texto]
    respuesta = caso.enviar(P902, enviado)
    assert respuesta.status_code != 201 or respuesta.json()["texto"] == normalizado
    caso.extras["aceptan"] = (respuesta.status_code, _insertar(caso, normalizado) is None)


@then(parsers.re(r"las dos (?P<resultado>lo aceptan|lo rechazan)"))
def _las_dos(caso: Caso, resultado: str) -> None:
    assert caso.extras["aceptan"] == ((201, True) if resultado == "lo aceptan" else (422, False))


@when(parsers.re(r"profesor\.902 envía (?P<texto>un código inventado con un espacio en medio|un nombre inventado)"))
def _lo_que_no_reconoce(caso: Caso, texto: str) -> None:
    caso.enviar(P902, "Revise 9900 0001" if texto.startswith("un código") else "Revise lo de Persona Inventada")


@then("la ruta 41 responde 201, porque el filtro reconoce solo 8 cifras seguidas y correos")
def _se_guarda(caso: Caso) -> None:
    assert caso.rutas[41].status_code == 201 and M.conteos(caso.api) == (1, 3)


# --- Cambio de personas (US-397) ---

@given("el curso 999001 que pasa de coordinacion.curso a otra cuenta de coordinación")
def _cambia_la_coordinacion(caso: Caso) -> None:
    assert caso.pedir(40, COORD).status_code == 200
    M.coordinar(caso.dueno, caso.mundo, OTRA_COORDINACION)


@when("la cuenta nueva pide la conversación con profesor.902")
def _la_nueva_pide(caso: Caso) -> None:
    caso.pedir(40, OTRA_COORDINACION)


@then("la ruta 40 responde 200 con los dos mensajes anteriores")
def _los_anteriores(caso: Caso) -> None:
    assert caso.rutas[40].status_code == 200
    assert [m["mensaje_id"] for m in caso.rutas[40].json()["mensajes"]] == caso.previos


def _pedir_o_escribir(caso: Caso, ruta: int, correo: str, docente: str) -> None:
    caso.enviar(correo, docente=docente) if ruta == 41 else caso.pedir(
        ruta, correo, docente, cuerpo={"hasta": caso.previos[-1]} if ruta == 42 else None)


@when(parsers.re(r"coordinacion\.curso pide la ruta (?P<ruta>4[012]) de la conversación con profesor\.902 con la sesión que ya tenía"
                 r" abierta"))
def _con_la_sesion_abierta(caso: Caso, ruta: str) -> None:
    assert COORD in caso.clientes
    _pedir_o_escribir(caso, int(ruta), COORD, P902)


@given(parsers.re(r"profesor\.902 (?P<situacion>sin ninguna sección del curso(?: 999001)?|con su cuenta dada de baja)"))
def _retirado(caso: Caso, situacion: str) -> None:
    if situacion.startswith("sin"):
        V.dejar_de_dictar(caso.dueno, caso.mundo, P902, "902")
    else:
        V.dar_de_baja(caso.dueno, P902)


@when("cada parte pide la ruta 40")
def _cada_parte(caso: Caso) -> None:
    caso.extras["docente"], caso.extras["coordinacion"] = caso.pedir(40, P902), caso.pedir(40, COORD)


@then("profesor.902 recibe 403")
def _recibe_403(caso: Caso) -> None:
    assert _es_403(caso.extras["docente"])


@then("coordinacion.curso recibe 200 con puede_escribir falso")
def _recibe_200(caso: Caso) -> None:
    respuesta = caso.extras["coordinacion"]
    assert respuesta.status_code == 200 and respuesta.json()["puede_escribir"] is False and len(respuesta.json()["mensajes"]) == 2


@given("la 902 que pasa de profesor.902 a una cuenta docente nueva en el curso")
def _docente_nuevo(caso: Caso) -> None:
    V.dejar_de_dictar(caso.dueno, caso.mundo, P902, "902")
    V.dictar(caso.dueno, caso.mundo, DOCENTE_NUEVO, "902")


@when("la cuenta nueva pide su conversación del curso")
def _pide_la_suya(caso: Caso) -> None:
    caso.pedir(40, DOCENTE_NUEVO, DOCENTE_NUEVO)


@then("la ruta 40 responde 200 sin mensajes")
def _sin_ninguno(caso: Caso) -> None:
    assert (caso.rutas[40].status_code, caso.rutas[40].json()["mensajes"]) == (200, [])


@then("la conversación de profesor.902 le responde 403")
def _la_anterior_403(caso: Caso) -> None:
    assert _es_403(caso.pedir(40, DOCENTE_NUEVO, P902))


@given("el curso 999001 sin una cuenta de coordinación activa")
def _sin_coordinacion(caso: Caso) -> None:
    V.dar_de_baja(caso.dueno, COORD)


@then("profesor.902 sigue leyendo su conversación")
def _sigue_leyendo(caso: Caso) -> None:
    assert caso.textos(P902) == list(M.DOS)


@given("una conversación de 2026-1 con las filas de sus dos partes en ese periodo")
def _de_otro_periodo(caso: Caso) -> None:
    seccion = C.seccion(caso.dueno, V.CURSO, "902", "2026-1")
    caso.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)", (caso.mundo["usuario"][P902], seccion))
    caso.dueno.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
                       " SELECT %s, s.asignatura_id, s.periodo_id FROM abet.seccion s WHERE s.seccion_id = %s",
                       (caso.mundo["usuario"][COORD], seccion))
    M.conversar(caso.dueno, caso.mundo, P902, [(COORD, "Mensaje de 2026-1")], periodo="2026-1", enviado_en="2026-05-04 10:00-05")


@when("profesor.902 la lee y después envía un mensaje")
def _lee_y_envia(caso: Caso) -> None:
    leida = caso.pedir(40, P902, periodo="2026-1").json()
    assert ([m["texto"] for m in leida["mensajes"]], leida["puede_escribir"]) == (["Mensaje de 2026-1"], False)
    caso.enviar(P902, periodo="2026-1")


@given("dos mensajes de profesor.902 que la coordinación anterior no leyó")
def _sin_leer_por_la_anterior(caso: Caso) -> None:
    M.conversar(caso.dueno, caso.mundo, P902, [(P902, "Uno"), (P902, "Dos")])
    assert caso.pedir(34, COORD).json()["conversaciones_sin_leer"] == 1


@when("otra cuenta recibe la coordinación del curso y pide la ruta 34")
def _la_nueva_y_la_34(caso: Caso) -> None:
    M.coordinar(caso.dueno, caso.mundo, OTRA_COORDINACION)
    caso.pedir(34, OTRA_COORDINACION)


@then("conversaciones_sin_leer vale 0")
def _en_cero(caso: Caso) -> None:
    assert caso.rutas[34].json()["conversaciones_sin_leer"] == 0


@then("un mensaje posterior de profesor.902 lo sube a 1")
def _sube_a_uno(caso: Caso) -> None:
    assert caso.enviar(P902).status_code == 201
    assert caso.pedir(34, OTRA_COORDINACION).json()["conversaciones_sin_leer"] == 1


@given("profesor.901 con mensajes con la coordinación")
def _la_901_con_mensajes(caso: Caso) -> None:
    M.conversar(caso.dueno, caso.mundo, P901, [(P901, "De la 901"), (COORD, "Para la 901")])


@when("recibe también la 902")
def _recibe_la_902(caso: Caso) -> None:
    V.dictar(caso.dueno, caso.mundo, P901, "902")


@then("su conversación del curso sigue siendo una sola y conserva sus mensajes")
def _una_sola(caso: Caso) -> None:
    assert [c["secciones"] for c in caso.lista(P901)] == [["901", "902"]]
    assert caso.textos(P901, P901) == ["De la 901", "Para la 901"]


def _de_la_902(caso: Caso) -> list[dict[str, Any]]:
    return [c for c in caso.rutas[39].json()["conversaciones"] if c["profesor"] == caso.mundo["usuario"][P902]]


@then("la lista trae esa conversación sin secciones y con puede_escribir falso")
def _sin_secciones(caso: Caso) -> None:
    [suya] = _de_la_902(caso)
    assert (suya["secciones"], suya["puede_escribir"]) == ([], False)


@then("no trae a una cuenta retirada que nunca tuvo mensajes")
def _sin_la_retirada(caso: Caso) -> None:
    V.dejar_de_dictar(caso.dueno, caso.mundo, P903, "903")
    assert {c["profesor"] for c in caso.lista(COORD)} == {caso.mundo["usuario"][d] for d in (P901, P902)}


@given("profesor.902 con mensajes, cuya cuenta pasa a ser la coordinación del curso 999001")
def _pasa_a_coordinar(caso: Caso) -> None:
    M.coordinar(caso.dueno, caso.mundo, P902)


@when("pide las rutas 39 y 40 de su conversación anterior")
def _pide_la_anterior(caso: Caso) -> None:
    caso.pedir(39, P902)
    caso.extras["consigo"] = caso.pedir(40, P902, profesor=caso.mundo["usuario"][P902])
    caso.pedir(40, P902)


@then("la lista no la trae y la ruta 40 responde 403")
def _no_la_trae(caso: Caso) -> None:
    assert len(caso.rutas[39].json()["conversaciones"]) == 2 and _de_la_902(caso) == []
    assert _es_403(caso.rutas[40]) and _es_403(caso.extras["consigo"])


@given("profesor.901 sin mensajes y sin ninguna sección del curso 999001")
def _la_901_retirada(caso: Caso) -> None:
    V.dejar_de_dictar(caso.dueno, caso.mundo, P901, "901")


@when(parsers.re(r"coordinacion\.curso pide la ruta (?P<ruta>4[012]) con profesor\.901"))
def _pide_con_la_901(caso: Caso, ruta: str) -> None:
    _pedir_o_escribir(caso, int(ruta), COORD, P901)


@then("la lista trae su conversación del curso con puede_escribir falso")
def _la_suya_sin_escribir(caso: Caso) -> None:
    [suya] = caso.rutas[39].json()["conversaciones"]
    assert (suya["asignatura"], suya["secciones"], suya["puede_escribir"]) == (V.CURSO, ["902"], False)


# --- Los sin leer (US-396) ---

@given("dos mensajes de profesor.902 y uno de profesor.903 sin leer")
def _tres_sin_leer(caso: Caso) -> None:
    M.nombrar(caso.dueno)
    M.conversar(caso.dueno, caso.mundo, P902, [(P902, SECRETO), (P902, SECRETO)])
    M.conversar(caso.dueno, caso.mundo, P903, [(P903, SECRETO)])


@then("conversaciones_sin_leer vale 2, con un recordatorio sin leer sin_leer vale 3")
def _dos_y_tres(caso: Caso) -> None:
    cuerpo = caso.rutas[34].json()
    assert (cuerpo["conversaciones_sin_leer"], cuerpo["sin_leer"]) == (2, 2)
    # La coordinación recibe un recordatorio si también dicta la 902, que espera su carga.
    V.dictar(caso.dueno, caso.mundo, COORD, "902")
    V.recordar(caso.dueno, caso.mundo, "902", correos=[COORD])
    cuerpo = caso.pedir(34, COORD).json()
    assert (cuerpo["conversaciones_sin_leer"], cuerpo["sin_leer"], len(cuerpo["recordatorios"])) == (2, 3, 1)


@then("la respuesta no trae nombres, identificadores de cuenta ni textos")
def _la_34_sin_personas(caso: Caso) -> None:
    respuesta = caso.rutas[34]
    assert _claves(respuesta.json()) == CLAVES_DEL_DOCENTE["34"] | {"recordatorio_id", "seccion_id", "enviado_en", "leido"}
    assert "@" not in respuesta.text and SECRETO not in respuesta.text
    assert not any(nombre in respuesta.text for nombre in M.NOMBRES.values())


@when("profesor.902 envía un mensaje y pide la ruta 34")
def _envia_y_pide(caso: Caso) -> None:
    caso.extras["antes_34"] = caso.pedir(34, P902).json()
    assert caso.enviar(P902).status_code == 201
    caso.pedir(34, P902)


@then("sin_leer no sube por su propio mensaje")
def _no_sube(caso: Caso) -> None:
    assert caso.rutas[34].json() == caso.extras["antes_34"] and caso.extras["antes_34"]["conversaciones_sin_leer"] == 1


@given("dos mensajes sin leer de los que profesor.902 vio el primero")
def _vio_el_primero(caso: Caso) -> None:
    caso.extras["nuevos"] = M.conversar(caso.dueno, caso.mundo, P902, [(COORD, "Uno"), (COORD, "Dos")])


@when("pide la ruta 42 hasta el primero")
def _hasta_el_primero(caso: Caso) -> None:
    caso.pedir(42, P902, cuerpo={"hasta": caso.extras["nuevos"][0]})


@then("la ruta 42 responde 204 y queda 1 sin leer")
def _queda_uno(caso: Caso) -> None:
    assert (caso.rutas[42].status_code, caso.rutas[42].content, caso.sin_leer(P902)) == (204, b"", 1)


@then("pedirla otra vez hasta uno anterior no aumenta los sin leer")
def _no_aumenta(caso: Caso) -> None:
    assert caso.pedir(42, P902, cuerpo={"hasta": caso.previos[0]}).status_code == 204 and caso.sin_leer(P902) == 1


def _los_de_las_dos_partes(caso: Caso) -> tuple[int, int]:
    return caso.sin_leer(P902), caso.sin_leer(COORD)


@when(parsers.re(CUENTA + r" pide la ruta 42 de la conversación con profesor\.902"))
def _marca_la_ajena(caso: Caso, cuenta: str) -> None:
    M.conversar(caso.dueno, caso.mundo, P902, [(P902, "Sin leer")])
    caso.extras["partes"] = _los_de_las_dos_partes(caso)
    caso.pedir(42, _correo(cuenta), cuerpo={"hasta": caso.previos[-1]})


@then("los sin leer de sus dos partes no cambian")
def _no_cambian(caso: Caso) -> None:
    assert _los_de_las_dos_partes(caso) == caso.extras["partes"] == (1, 1)


@given("un mensaje de profesor.902 leído por coordinacion.curso")
def _leido_por_la_coordinacion(caso: Caso) -> None:
    mensaje = caso.enviar(P902).json()["mensaje_id"]
    caso.extras["antes_de_leer"] = (caso.pedir(39, P902).json(), caso.pedir(40, P902).json())
    assert caso.pedir(42, COORD, cuerpo={"hasta": mensaje}).status_code == 204 and caso.sin_leer(COORD) == 0


@when("profesor.902 pide las rutas 39 y 40")
def _pide_39_y_40(caso: Caso) -> None:
    caso.pedir(39, P902)
    caso.pedir(40, P902)


@then("ninguna trae la lectura de la otra parte")
def _sin_la_lectura(caso: Caso) -> None:
    assert (caso.rutas[39].json(), caso.rutas[40].json()) == caso.extras["antes_de_leer"]


@when(parsers.re(r"profesor\.902 pide la ruta 42 hasta (?P<mensaje>un mensaje de otra conversación|un mensaje que no existe)"))
def _hasta_uno_ajeno(caso: Caso, mensaje: str) -> None:
    [ajeno] = M.conversar(caso.dueno, caso.mundo, P901, [(COORD, "De otra conversación")])
    caso.pedir(42, P902, cuerpo={"hasta": ajeno if "otra" in mensaje else ajeno + 1000})


@then("la ruta 42 responde 422 y sus sin leer no cambian")
def _422_y_sin_cambios(caso: Caso) -> None:
    assert (caso.rutas[42].status_code, caso.rutas[42].json(), caso.sin_leer(P902)) == (422, M.FORMA, 1)


@when("llegan a la vez dos lecturas de profesor.902, hasta el primero y hasta el segundo mensaje")
def _dos_lecturas(caso: Caso) -> None:
    clientes = [caso.api.sesion(P902) for _ in range(2)]
    parametros = M.consulta(caso.mundo, P902, P902)
    # La más avanzada entra primero, que es el orden en que la otra podría hacerla retroceder.
    with ThreadPoolExecutor(2) as hilos, psycopg.connect(caso.api.base.conexion) as control:
        control.execute("LOCK TABLE acceso.conversacion_lectura IN EXCLUSIVE MODE")
        corridas = []
        for esperan, (cliente, hasta) in enumerate(zip(clientes, reversed(caso.previos), strict=True), start=1):
            corridas.append(hilos.submit(cliente.post, "/api/conversaciones/lectura", params=parametros, json={"hasta": hasta}))
            M.esperar_bloqueadas(caso.dueno, esperan)
        control.commit()
        caso.extras["a_la_vez"] = [corrida.result(timeout=30) for corrida in corridas]


@then("las dos responden 204 y queda leída hasta el segundo")
def _hasta_el_segundo(caso: Caso) -> None:
    assert [r.status_code for r in caso.extras["a_la_vez"]] == [204, 204]
    assert caso.api.uno("SELECT hasta_mensaje_id FROM acceso.conversacion_lectura") == caso.previos[1]


# --- Dónde quedan los mensajes (US-398) ---

@when(parsers.re(r"el rol (?P<rol>abet_lectura|powerbi_lectura) consulta la tabla de mensajes"))
def _consulta_el_rol(caso: Caso, rol: str, base_desechable: ModuleType) -> None:
    base_desechable._psql(caso.api.base.nombre, "-f", str(B.ROLES_LECTURA))
    with psycopg.connect(caso.api.base.conexion, autocommit=True) as conexion, pytest.raises(psycopg.Error) as falla:
        conexion.execute(f"SET ROLE {rol}")
        conexion.execute("SELECT texto FROM acceso.mensaje")
    caso.extras["falla"] = falla.value


@given("una base inventada con dos mensajes")
def _dos_mensajes(caso: Caso) -> None:
    assert M.conteos(caso.api) == (1, 2)
    assert caso.pedir(42, P902, cuerpo={"hasta": caso.previos[1]}).status_code == 204


@when("corre el respaldo")
def _corre_el_respaldo(caso: Caso, base_desechable: ModuleType, tmp_path: Path) -> None:
    caso.extras["carpeta"] = tmp_path
    hilo = C.uno(caso.dueno, "INSERT INTO acceso.conversacion (periodo_id, asignatura_id, carrera_id)"
                             " SELECT p.periodo_id, a.asignatura_id, c.carrera_id FROM abet.periodo p, abet.asignatura a, abet.carrera c"
                             " WHERE p.codigo = %s AND a.codigo = %s AND c.codigo = 'AMB' RETURNING conversacion_id",
                 (C.PERIODO, V.CURSO))
    caso.dueno.execute("INSERT INTO acceso.mensaje (conversacion_id, autor_id, lado, texto, clave_envio)"
                       " VALUES (%s, %s, 'CARRERA', 'Mensaje del hilo inventado', gen_random_uuid())",
                       (hilo, caso.mundo["usuario"][V.DIRECCION]))
    corrida = V.respaldar(caso.api, base_desechable, tmp_path / "respaldos", ("V1_18__enlace_de_activacion", "V1_26__mensajes", "V1_27__hilo_con_la_carrera"))
    assert corrida.returncode == 0, corrida.stderr[-1500:]
    [cifrado] = (tmp_path / "respaldos").glob("*.dump.gpg")
    abierto = subprocess.run(["gpg", "--batch", "--yes", "--quiet", "--pinentry-mode", "loopback", "--passphrase-fd", "0",
                              "--no-symkey-cache", "--decrypt", "--output", str(tmp_path / "abierto.dump"), str(cifrado)],
                             input=V.FRASE_INVENTADA + "\n", env=base_desechable._entorno(), capture_output=True, text=True, check=False)
    assert abierto.returncode == 0, abierto.stderr
    caso.extras["indice"] = subprocess.run(["pg_restore", "--list", str(tmp_path / "abierto.dump")], capture_output=True, text=True,
                                           check=True).stdout


TABLAS = ("conversacion", "mensaje", "conversacion_lectura")


@then("el archivo trae la definición de las tablas de mensajes")
def _trae_la_definicion(caso: Caso) -> None:
    assert all(f" TABLE acceso {tabla} " in caso.extras["indice"] for tabla in TABLAS)


@then("no trae ninguna fila de esas tablas")
def _sin_filas(caso: Caso) -> None:
    assert " TABLE DATA acceso usuario_autorizado " in caso.extras["indice"]
    assert not any(f" TABLE DATA acceso {tabla} " in caso.extras["indice"] for tabla in TABLAS)
    # Sin comprimir, ningún texto sembrado aparece en el volcado.
    volcado = subprocess.run(["pg_restore", "--file=-", str(caso.extras["carpeta"] / "abierto.dump")], capture_output=True, check=True)
    assert b"example.invalid" in volcado.stdout and not any(texto.encode() in volcado.stdout for texto in (*M.DOS, "Mensaje del hilo inventado"))


@when(parsers.re(r"profesor\.902 envía un mensaje (?P<mensaje>que se acepta|con el código inventado 99000001|que falla con 500)"))
def _envia_y_registra(caso: Caso, mensaje: str) -> None:
    M.nombrar(caso.dueno)
    if mensaje == "que falla con 500":
        # Una restricción de prueba que solo mira la base, para que la falla llegue desde PostgreSQL con la fila entera.
        caso.dueno.execute("ALTER TABLE acceso.mensaje ADD CONSTRAINT ck_de_prueba CHECK (texto <> 'un texto que nadie debe ver')")
    texto, estado = {"que se acepta": (SECRETO, 201), "con el código inventado 99000001": (SECRETO + " 99000001", 422),
                     "que falla con 500": (SECRETO, 500)}[mensaje]
    caso.caplog.clear()
    assert caso.enviar(P902, texto).status_code == estado
    caso.extras["estado"] = estado


@then("el registro trae el evento, el usuario_id y el estado")
def _trae_el_evento(caso: Caso) -> None:
    estado = caso.extras["estado"]
    evento = "mensaje_enviado" if estado == 201 else "mensaje_rechazado"
    motivo = {201: "", 422: " motivo=CODIGO_O_CORREO", 500: " motivo=ERROR_INTERNO"}[estado]
    assert M.lineas(caso.caplog, evento) == [
        f"evento={evento} usuario_id={caso.mundo['usuario'][P902]} periodo=2026-2 asignatura=999001 estado={estado}{motivo}"]
    assert len(M.lineas(caso.caplog, "error_interno")) == (estado == 500)


@then("no trae el texto, un nombre ni un correo")
def _sin_el_texto(caso: Caso) -> None:
    for prohibido in (SECRETO, "99000001", "@", *M.NOMBRES.values()):
        assert prohibido not in _registro(caso), prohibido


@given("un mensaje de un periodo anterior")
def _mensaje_viejo(caso: Caso) -> None:
    [caso.extras["viejo"]] = M.conversar(caso.dueno, caso.mundo, P902, [(P902, "De hace años")], periodo="2026-1",
                                         enviado_en="2020-05-04 10:00-05")


@when("corren las migraciones y las rutas de esta spec")
def _corren(caso: Caso) -> None:
    for ruta in (34, 39, 40):
        assert caso.pedir(ruta, COORD).status_code == 200
    assert caso.enviar(COORD).status_code == 201
    assert caso.pedir(42, COORD, cuerpo={"hasta": caso.previos[1]}).status_code == 204


@then("el mensaje sigue en la base")
def _sigue(caso: Caso) -> None:
    assert caso.api.uno("SELECT texto FROM acceso.mensaje WHERE mensaje_id = %s", caso.extras["viejo"]) == "De hace años"


@then("ninguna tarea programada borra mensajes")
def _nada_los_borra(caso: Caso) -> None:
    # Las migraciones ya corrieron al armar la base, así que se mira que ninguna, ni el código ni un flujo, borre o vacíe las tablas.
    archivos = [archivo for carpeta, patron in (("db/migration", "*.sql"), ("db/callbacks", "*.sql"), ("db/herramientas", "*"),
                                                ("app", "*.py"), ("abet_carga", "*.py"), (".github/workflows", "*.yml"))
                for archivo in (RAIZ / carpeta).rglob(patron) if archivo.is_file() and "__pycache__" not in archivo.parts]
    assert len(archivos) > 50
    borra = re.compile(r"(DELETE\s+FROM|TRUNCATE(\s+TABLE)?|DROP\s+TABLE(\s+IF\s+EXISTS)?)\s+(acceso\.)?(conversacion|mensaje)", re.I)
    assert [str(a) for a in archivos if borra.search(a.read_text(encoding="utf-8", errors="replace"))] == []
    assert "crons" not in (RAIZ / "vercel.json").read_text(encoding="utf-8")


@given("un mensaje con un código inventado sembrado sin la restricción")
def _codigo_sembrado(caso: Caso) -> None:
    caso.dueno.execute("ALTER TABLE acceso.mensaje DROP CONSTRAINT ck_mensaje_sin_codigos")
    [caso.extras["danado"]] = M.conversar(caso.dueno, caso.mundo, P902, [(P902, "Revise esto 99000001")])


def _q30(caso: Caso) -> list[tuple[Any, ...]]:
    return caso.dueno.execute(B.consulta_de_control("30")).fetchall()


@when("corre la consulta de control de los mensajes")
def _corre_q30(caso: Caso) -> None:
    caso.extras["q30"] = _q30(caso)


@then("devuelve su identificador sin el texto")
def _su_identificador(caso: Caso) -> None:
    [fila] = caso.extras["q30"]
    assert caso.extras["danado"] in fila and "Revise" not in str(fila) and "99000001" not in str(fila)


@then("sin esa siembra devuelve 0 filas, también después de cambiar la coordinación y el docente")
def _q30_en_cero(caso: Caso) -> None:
    caso.dueno.execute("DELETE FROM acceso.mensaje WHERE mensaje_id = %s", (caso.extras["danado"],))
    assert _q30(caso) == []
    M.coordinar(caso.dueno, caso.mundo, P902)
    V.dejar_de_dictar(caso.dueno, caso.mundo, P902, "902")
    V.dictar(caso.dueno, caso.mundo, DOCENTE_NUEVO, "902")
    assert _q30(caso) == []


# --- La consulta periódica (US-395) ---

@when("profesor.902 pide la ruta 40 desde el primer mensaje")
def _desde_el_primero(caso: Caso) -> None:
    caso.pedir(40, P902, desde=caso.previos[0])


@then("la respuesta trae solo el segundo mensaje")
def _solo_el_segundo(caso: Caso) -> None:
    cuerpo = caso.rutas[40].json()
    assert ([m["mensaje_id"] for m in cuerpo["mensajes"]], cuerpo["hay_mas"]) == ([caso.previos[1]], False)


@then("desde el segundo trae una lista vacía con 200")
def _lista_vacia(caso: Caso) -> None:
    respuesta = caso.pedir(40, P902, desde=caso.previos[1])
    assert (respuesta.status_code, respuesta.json()["mensajes"], respuesta.json()["hay_mas"]) == (200, [], False)


@then("con más de 50 nuevos trae los 50 primeros y dice que hay más")
def _mas_de_cincuenta(caso: Caso) -> None:
    nuevos = M.conversar(caso.dueno, caso.mundo, P902, [(COORD, f"Mensaje {n}") for n in range(53)])
    cuerpo = caso.pedir(40, P902, desde=caso.previos[1]).json()
    assert ([m["mensaje_id"] for m in cuerpo["mensajes"]], cuerpo["hay_mas"]) == (nuevos[:50], True)


@pytest.fixture
def conexion_abierta(caso: Caso) -> Iterator[psycopg.Connection[Any]]:
    """Otra conexión de la aplicación con su transacción ya empezada, que deja abierto lo que envía."""
    with configuracion.conectar(caso.api.ajustes) as conexion:
        conexion.execute("BEGIN")
        yield conexion


@given("un mensaje de profesor.902 cuya transacción sigue abierta")
def _transaccion_abierta(caso: Caso, conexion_abierta: psycopg.Connection[Any]) -> None:
    estado, mensaje = mensajes._enviar(conexion_abierta, caso.mundo["usuario"][P902], C.PERIODO, V.CURSO, None, "Abierto",
                                       str(uuid.uuid4()), C.PERIODO)
    assert estado == 201
    caso.extras["abierto"] = mensaje["mensaje_id"]


@when("coordinacion.curso envía otro y profesor.902 consulta desde el último que vio")
def _envia_y_consulta(caso: Caso, conexion_abierta: psycopg.Connection[Any]) -> None:
    envio = M.preparar(caso.api, caso.mundo, COORD, "Posterior")
    with ThreadPoolExecutor(1) as hilo:
        corrida = hilo.submit(envio)
        M.esperar_bloqueadas(caso.dueno, 1)
        vistos = [caso.previos[1]]
        vistos += [m["mensaje_id"] for m in caso.pedir(40, P902, desde=vistos[-1]).json()["mensajes"]]
        conexion_abierta.execute("COMMIT")
        assert corrida.result(timeout=30).status_code == 201
    vistos += [m["mensaje_id"] for m in caso.pedir(40, P902, desde=vistos[-1]).json()["mensajes"]]
    caso.extras["vistos"] = vistos


@then("ningún mensaje guardado queda sin aparecer en las consultas siguientes")
def _sin_huecos(caso: Caso) -> None:
    guardados = [m for (m,) in caso.dueno.execute("SELECT mensaje_id FROM acceso.mensaje ORDER BY 1")]
    assert len(guardados) == 4 and caso.extras["abierto"] in caso.extras["vistos"]
    assert caso.previos[:1] + caso.extras["vistos"] == guardados
