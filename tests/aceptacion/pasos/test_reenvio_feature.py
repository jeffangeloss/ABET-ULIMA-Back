"""Pasos de reenvio.feature (spec 018, T036, US-170, SC-048), con pytest-bdd en español.

El .feature manda. db/herramientas/generar_enlaces.py corre en este proceso, en su modo local (--local), contra la copia del
escenario del clúster desechable, y escribe en una carpeta temporal fuera de cualquier repositorio. Nunca toca
localhost:5432, Neon ni el Windows de Jefferson. Las cuentas y los enlaces del mundo los arma tests/activacion_de_prueba.py y
los pasos comunes viven en tests/enlaces_de_prueba.py. Los datos son inventados, y ningún mensaje de falla repite un token.
"""

from __future__ import annotations

import importlib.util
import re
import sys
import threading
import time
from pathlib import Path
from typing import Any

import psycopg
import pytest
from pytest_bdd import given, parsers, scenario, then, when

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
FEATURE = "specs/018-activacion-por-enlace/aceptacion/reenvio.feature"
A = "docente410@example.invalid"
SALIDA = f"generar_enlaces.py --local --correos {A} --aplicar --salida RAIZ_DE_SALIDA"


@scenario(FEATURE, "Reenviar un enlace vencido anula el anterior y deja uno solo pendiente")
def test_reenviar_un_enlace_vencido_anula_el_anterior() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "Reenviar un enlace vigente que se perdió también anula el anterior")
def test_reenviar_un_enlace_vigente_tambien_anula_el_anterior() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "El enlace anterior deja de servir y el nuevo sirve")
def test_el_enlace_anterior_deja_de_servir_y_el_nuevo_sirve() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "Anular el enlace anterior no toca la credencial ni las sesiones")
def test_anular_el_anterior_no_toca_la_credencial_ni_las_sesiones() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "Dos corridas seguidas dejan un solo enlace pendiente")
def test_dos_corridas_seguidas_dejan_un_solo_pendiente() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "Quien ya activó no recibe un enlace de reenvío sin --incluir-con-clave")
def test_quien_ya_activo_no_recibe_un_enlace_sin_incluir_con_clave() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "Quien activa mientras corre el reenvío tampoco recibe un enlace sin --incluir-con-clave")
def test_quien_activa_mientras_corre_el_reenvio_no_recibe_un_enlace_sin_incluir_con_clave() -> None:
    """US-170, SC-048. Hallazgo de la revisión de Copilot del 2026-12-09."""


@scenario(FEATURE, "Si un correo de la lista se rechaza ningún enlace anterior se anula")
def test_si_un_correo_se_rechaza_ningun_enlace_anterior_se_anula() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "La corrida en seco no anula el enlace pendiente")
def test_la_corrida_en_seco_no_anula_el_pendiente() -> None:
    """US-170, SC-048."""


@scenario(FEATURE, "Un error a medias deshace la anulación y el enlace anterior sigue pendiente")
def test_un_error_a_medias_deshace_la_anulacion() -> None:
    """US-170, SC-048."""


E.instalar_pasos_comunes()


# Dado

@given("la herramienta con un error forzado después de anular el pendiente y antes de insertar el nuevo")
def _error_forzado(ctx: Escenario) -> None:
    """Un disparador BEFORE INSERT que falla, así que el UPDATE de la anulación ya corrió cuando el INSERT revienta."""
    ctx.api.dueno.execute(
        "CREATE FUNCTION acceso.fallar_a_proposito() RETURNS trigger LANGUAGE plpgsql AS"
        " $$ BEGIN RAISE EXCEPTION 'error forzado por la prueba'; END $$")
    ctx.api.dueno.execute("CREATE TRIGGER fallar_a_proposito BEFORE INSERT ON acceso.enlace_activacion"
                          " FOR EACH ROW EXECUTE FUNCTION acceso.fallar_a_proposito()")


@given("la conexión A con la transacción abierta después de ejecutar acceso.activar_cuenta con T1 y HC1, sin confirmar")
def _a_sin_confirmar(ctx: Escenario) -> None:
    """A gasta T1 y escribe la credencial sin confirmar, así que retiene la fila de T1 y la credencial no se ve afuera."""
    a = E.activacion()
    conexion = ctx.pila.enter_context(psycopg.connect(ctx.api.base.conexion, autocommit=False))
    assert a.activar(conexion, a.token(ctx, "T1"), a.hc(ctx, "HC1")) == a.usuario_id(ctx, A)
    ctx.extras["A"] = conexion


# Cuando

@when(parsers.re(r'Jefferson corre "(?P<comando>[^"]+)" y A confirma mientras la corrida espera el enlace de T1'))
def _corre_mientras_a_confirma(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str],
                               monkeypatch: pytest.MonkeyPatch, comando: str) -> None:
    """La corrida va en un hilo. Su psql ya leyó que la cuenta no tiene credencial, porque la de A no está confirmada, y
    queda esperando el bloqueo de la fila de T1. Recién entonces A confirma, así que la activación termina entre la
    comprobación de la contraseña y la anulación de los pendientes."""
    errores: list[BaseException] = []

    def correr() -> None:
        try:
            E.correr_frase(ctx, tmp_path, capfd, comando, monkeypatch)
        except BaseException as error:  # noqa: BLE001, la falla del hilo se informa abajo
            errores.append(error)

    hilo = threading.Thread(target=correr)
    esperando = False
    with psycopg.connect(ctx.api.base.conexion, autocommit=True) as mirador:
        hilo.start()
        limite = time.monotonic() + 30
        while hilo.is_alive() and not esperando and time.monotonic() < limite:
            esperando = mirador.execute(
                "SELECT count(*) > 0 FROM pg_stat_activity WHERE datname = current_database()"
                " AND wait_event_type = 'Lock' AND pid <> pg_backend_pid()").fetchone()[0]
            if not esperando:
                time.sleep(0.05)
        ctx.extras["A"].commit()
        hilo.join(timeout=60)
    assert not hilo.is_alive(), "la corrida no terminó"
    assert not errores, errores
    assert esperando, "la corrida no llegó a esperar el bloqueo que A tiene sobre la fila de T1"


@when(parsers.re(r'Jefferson corre dos veces "(?P<comando>[^"]+)"'))
def _dos_veces(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
               comando: str) -> None:
    for _ in range(2):
        E.correr_frase(ctx, tmp_path, capfd, comando, monkeypatch)
        assert ctx.extras["corrida"].codigo == 0, ctx.extras["corrida"].salida
        ctx.extras.setdefault("tokens_por_corrida", []).append(
            E.token_del_texto(E.archivos_de_la_corrida(ctx)[A]))


@when(parsers.re(r'se envía POST /api/activacion/consulta con T1 y con T2'))
def _consulta(ctx: Escenario) -> None:
    a = E.activacion()
    cliente = ctx.api.cliente()
    t2 = E.token_del_texto(E.archivos_de_la_corrida(ctx)[A])
    ctx.extras["consultas"] = {nombre: cliente.post("/api/activacion/consulta", json={"token": token})
                               for nombre, token in (("T1", a.token(ctx, "T1")), ("T2", t2))}


# Entonces

@then("el enlace anterior queda con anulado_en distinto de nulo")
def _anterior_anulado(ctx: Escenario) -> None:
    assert E.activacion().fila_del_enlace(ctx, "T1")[3] is not None


@then("existe una fila nueva con usado_en nulo, anulado_en nulo y expira_en posterior a la hora de la base")
def _fila_nueva(ctx: Escenario) -> None:
    filas = E.filas_de_enlace(ctx, A)
    anterior = E.activacion().hash_de(E.activacion().token(ctx, "T1"))
    [nueva] = [f for f in filas if f[0] != anterior]
    assert nueva[3] is None and nueva[4] is None
    assert ctx.uno("SELECT %s > clock_timestamp()", nueva[2])


@then("la cuenta tiene 1 enlace pendiente")
def _un_pendiente(ctx: Escenario) -> None:
    assert E.pendientes(ctx, A) == 1


@then(parsers.re(r'la consulta con T1 responde 410 con el mensaje "ENLACE_NO_SIRVE"'))
def _t1_no_sirve(ctx: Escenario) -> None:
    respuesta = ctx.extras["consultas"]["T1"]
    assert respuesta.status_code == 410 and respuesta.json() == {"detail": E.activacion().ENLACE_NO_SIRVE}


@then(parsers.re(r'la consulta con T2 responde 200 con \{"correo": "docente410@example.invalid"\}'))
def _t2_sirve(ctx: Escenario) -> None:
    respuesta = ctx.extras["consultas"]["T2"]
    assert respuesta.status_code == 200 and respuesta.json() == {"correo": A}


@then("acceso.credencial sigue sin fila de esa cuenta")
def _sin_credencial(ctx: Escenario) -> None:
    assert not E.tiene_credencial(ctx, A)


@then("la sesión vigente sigue abierta")
def _sesion_abierta(ctx: Escenario) -> None:
    assert E.activacion().vigentes(ctx, A) == 1


@then("la cuenta tiene 2 filas de enlace, la primera con anulado_en distinto de nulo y la segunda pendiente")
def _dos_filas(ctx: Escenario) -> None:
    primera, segunda = E.filas_de_enlace(ctx, A)
    assert primera[4] is not None and segunda[3] is None and segunda[4] is None


@then("la primera dirección ya no sirve y la segunda sí")
def _primera_no_segunda_si(ctx: Escenario) -> None:
    a = E.activacion()
    primero, segundo = ctx.extras["tokens_por_corrida"]
    assert a.consultar(ctx.api.dueno, primero) is None and a.consultar(ctx.api.dueno, segundo) == A


@then("el enlace usado conserva usado_en y no recibe anulado_en")
def _usado_intacto(ctx: Escenario) -> None:
    [(hash_token, creado, expira, usado, anulado)] = E.filas_de_enlace(ctx, A)
    assert usado is not None and anulado is None


@then("el enlace de T1 sigue pendiente con anulado_en nulo")
def _t1_pendiente(ctx: Escenario) -> None:
    creado, expira, usado, anulado = E.activacion().fila_del_enlace(ctx, "T1")
    assert usado is None and anulado is None


@then("la transacción se deshace y el enlace de T1 sigue pendiente con anulado_en nulo")
def _se_deshace(ctx: Escenario) -> None:
    corrida = ctx.extras["corrida"]
    assert corrida.codigo != 0 and "error forzado" not in corrida.out, corrida.salida
    creado, expira, usado, anulado = E.activacion().fila_del_enlace(ctx, "T1")
    assert usado is None and anulado is None
    assert len(E.filas_de_enlace(ctx, A)) == 1
