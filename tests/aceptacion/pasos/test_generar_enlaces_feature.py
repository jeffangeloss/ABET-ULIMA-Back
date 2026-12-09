"""Pasos de generar_enlaces.feature (spec 018, T035 y T036, US-167, SC-045), con pytest-bdd en español.

El .feature manda. db/herramientas/generar_enlaces.py corre en este proceso, en su modo local (--local), contra la copia del
escenario del clúster desechable de tests/cluster_desechable.py, con DATABASE_URL de esa copia, y nunca contra
localhost:5432, Neon ni el Windows de Jefferson. Los pasos que comparten varios .feature de la 018 viven en
tests/enlaces_de_prueba.py y las cuentas y los enlaces del mundo en tests/activacion_de_prueba.py. Los datos son
inventados, y ningún mensaje de falla repite un token.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenario, then

RAIZ = Path(__file__).resolve().parents[3]


def _ayudas() -> Any:
    """tests/enlaces_de_prueba.py cargado por su ruta, porque tests/ no es un paquete."""
    if "enlaces_de_prueba" not in sys.modules:
        especificacion = importlib.util.spec_from_file_location("enlaces_de_prueba", RAIZ / "tests" / "enlaces_de_prueba.py")
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules["enlaces_de_prueba"] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules["enlaces_de_prueba"]


E = _ayudas()
Escenario = Any
FEATURE = "specs/018-activacion-por-enlace/aceptacion/generar_enlaces.feature"


@scenario(FEATURE, "Sin --aplicar la herramienta no escribe nada")
def test_sin_aplicar_no_escribe_nada() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "La corrida en seco dice el estado de cada cuenta")
def test_la_corrida_en_seco_dice_el_estado_de_cada_cuenta() -> None:
    """US-167, SC-045, con seis estados."""


@scenario(FEATURE, "La corrida en seco no se detiene por una cuenta que --aplicar rechazaría")
def test_la_corrida_en_seco_no_se_detiene_por_una_cuenta_rechazable() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "Con --aplicar cada cuenta sin contraseña recibe su enlace")
def test_con_aplicar_cada_cuenta_sin_contrasena_recibe_su_enlace() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "Una cuenta COORDINADOR recibe enlace como una cuenta PROFESOR")
def test_una_cuenta_coordinador_recibe_enlace() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "Una cuenta dada de baja o inexistente rechaza toda la corrida sin escribir")
def test_una_cuenta_de_baja_rechaza_toda_la_corrida() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "Un correo que no existe se rechaza igual y no crea la cuenta")
def test_un_correo_que_no_existe_se_rechaza_y_no_crea_la_cuenta() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "Una cuenta con contraseña se rechaza sin la bandera --incluir-con-clave")
def test_una_cuenta_con_contrasena_se_rechaza_sin_incluir_con_clave() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "Con --incluir-con-clave la cuenta recibe enlace y conserva su contraseña y su sesión hasta usarlo")
def test_con_incluir_con_clave_conserva_la_contrasena_y_la_sesion() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "Un argumento inválido se rechaza antes de abrir ninguna conexión")
def test_un_argumento_invalido_se_rechaza_antes_de_abrir_ninguna_conexion() -> None:
    """US-167, SC-045, con siete argumentos."""


@scenario(FEATURE, "La herramienta exige una sola fuente de conexión y una lista de correos")
def test_la_herramienta_exige_una_sola_fuente_y_una_lista() -> None:
    """US-167, SC-045."""


@scenario(FEATURE, "La herramienta no ofrece fuentes de cuentas distintas de la lista")
def test_la_herramienta_no_ofrece_otras_fuentes_de_cuentas() -> None:
    """US-167, SC-045, con --programacion y --periodo."""


@scenario(FEATURE, "--dias fija la vigencia entre 1 y 14 días")
def test_dias_fija_la_vigencia_entre_1_y_14() -> None:
    """US-167, SC-045, con 1 y 14."""


@scenario(FEATURE, "La herramienta no crea cuentas ni reactiva las dadas de baja")
def test_la_herramienta_no_crea_cuentas_ni_reactiva_las_dadas_de_baja() -> None:
    """US-167, SC-045."""


E.instalar_pasos_comunes()


# Dado

@given(parsers.re(r'"(?P<correo>[^"]+@example\.invalid)" con activo igual a false'))
def _de_baja(ctx: Escenario, correo: str) -> None:
    E.activacion().poner_activo(ctx, correo, False)


@given(parsers.re(r'"(?P<correo>[^"]+@example\.invalid)" con una sesión vigente'))
def _con_sesion(ctx: Escenario, correo: str) -> None:
    E.activacion().sesiones(ctx, correo, 1)


# Entonces

@then("la salida no contiene ningún token ni ninguna dirección con \"#/activar\"")
def _sin_token_ni_direccion(ctx: Escenario) -> None:
    assert "#/activar" not in ctx.extras["corrida"].salida
    assert not re.search(r"[A-Za-z0-9_-]{43}", ctx.extras["corrida"].salida)


@then("el hash_token de cada fila es el SHA-256 del token de su archivo")
def _hash_del_token_del_archivo(ctx: Escenario) -> None:
    for correo, texto in E.archivos_de_la_corrida(ctx).items():
        token = E.token_del_texto(texto)
        assert E.activacion().hash_de(token) in [fila[0] for fila in E.filas_de_enlace(ctx, correo)]
        assert len(token) == 43


@then("ninguna fila de acceso.credencial ni de acceso.sesion cambia")
def _credenciales_y_sesiones_intactas(ctx: Escenario) -> None:
    antes, ahora = ctx.extras["antes_018"], ctx.conteos()
    assert ahora["acceso.credencial"] == antes["acceso.credencial"]
    assert ahora["acceso.sesion"] == antes["acceso.sesion"]


@then("el enlace activa la cuenta con el rol COORDINADOR")
def _activa_como_coordinador(ctx: Escenario) -> None:
    correo = "coordinacion@example.invalid"
    token = E.token_del_texto(E.archivos_de_la_corrida(ctx)[correo])
    a = E.activacion()
    assert a.consultar(ctx.api.dueno, token) == correo
    assert a.activar(ctx.api.dueno, token, a.hc(ctx, "HC_activar")) == a.usuario_id(ctx, correo)
    assert ctx.uno("SELECT rol FROM acceso.usuario_autorizado WHERE correo = %s", correo) == "COORDINADOR"


@then("acceso.usuario_autorizado no cambia de conteo")
def _cuentas_sin_cambio(ctx: Escenario) -> None:
    assert ctx.conteos()["acceso.usuario_autorizado"] == ctx.extras["antes_018"]["acceso.usuario_autorizado"]


@then(parsers.re(r'la credencial de "(?P<correo>[^"]+)" no cambia'))
def _credencial_sin_cambio(ctx: Escenario, correo: str) -> None:
    antes = ctx.extras["credenciales_antes"][correo]
    ahora = ctx.filas("SELECT c.hash_clave, c.actualizado_en FROM acceso.credencial c JOIN acceso.usuario_autorizado u"
                      " USING (usuario_id) WHERE u.correo = %s", correo)
    assert ahora == [antes]


@then("la credencial conserva su hash y su actualizado_en")
def _credencial_conservada(ctx: Escenario) -> None:
    ahora = {fila[0]: fila[1:] for fila in ctx.filas(
        "SELECT u.correo, c.hash_clave, c.actualizado_en FROM acceso.credencial c JOIN acceso.usuario_autorizado u"
        " USING (usuario_id)")}
    assert ahora == ctx.extras["credenciales_antes"]


@then("la sesión vigente sigue abierta hasta que el enlace se use")
def _sesion_abierta(ctx: Escenario) -> None:
    assert E.activacion().vigentes(ctx, "docente411@example.invalid") == 1


@then(parsers.re(r'el error dice "(?P<texto>[^"]+)"'))
def _error_dice(ctx: Escenario, texto: str) -> None:
    assert texto in ctx.extras["corrida"].err


@then(parsers.re(r'expira_en de la fila es creado_en más (?P<dias>[0-9]+) días'))
def _vigencia(ctx: Escenario, dias: str) -> None:
    [(creado, expira)] = ctx.filas("SELECT creado_en, expira_en FROM acceso.enlace_activacion")
    assert (expira - creado).days == int(dias) and (expira - creado).seconds == 0


@then(parsers.re(r'"(?P<correo>[^"]+)" sigue con activo igual a false'))
def _sigue_de_baja(ctx: Escenario, correo: str) -> None:
    assert ctx.uno("SELECT activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) is False
