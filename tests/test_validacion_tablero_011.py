"""Validación de GET /api/tablero (ruta 28, spec 011) sin consultar el alcance ni las cifras."""

import pytest
from fastapi.testclient import TestClient

from abet_carga import resultados
from app import permisos, sesion
from app.configuracion import conexion
from app.main import crear_app

RUTA = "/api/tablero"
MENSAJE = "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."


@pytest.fixture
def cliente(monkeypatch):
    app = crear_app()
    app.dependency_overrides[conexion] = lambda: None
    app.dependency_overrides[sesion.usuario_actual] = lambda: sesion.Usuario(1, "coordinacion@example.invalid", "COORDINADOR")

    def sin_lectura(*args, **kwargs):
        pytest.fail("Una petición inválida no debe leer el alcance ni las cifras")

    for nombre in ("periodos_visibles", "secciones_visibles_en_periodos", "alcance_de"):
        monkeypatch.setattr(permisos, nombre, sin_lectura)
    monkeypatch.setattr(resultados, "filas_del_tablero", sin_lectura)
    monkeypatch.setattr(permisos, "puede_ver_tablero", lambda *_: True)
    return TestClient(app)


@pytest.mark.parametrize("carrera", ["", "amb", "A", "AM1", "ABCDEFGHIJK", "ÁMB", "AMB\n", "ＡＭＢ"])
def test_ruta_28_valida_la_carrera_antes_de_leer(cliente, carrera):
    respuesta = cliente.get(RUTA, params={"carrera": carrera})
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": MENSAJE}


def test_ruta_28_no_pasa_a_una_cuenta_sin_permiso_ni_lee_nada(cliente, monkeypatch):
    # Desde la spec 026 (AD-436) el guardián es puede_ver_tablero(), que deja pasar al PROFESOR activo, y 403 es para la cuenta inactiva.
    monkeypatch.setattr(permisos, "puede_ver_tablero", lambda *_: False)
    respuesta = cliente.get(RUTA, params={"carrera": "amb"})
    assert (respuesta.status_code, respuesta.json()) == (403, {"detail": "Esta página es de la Coordinación."})


def test_ruta_28_no_usa_puede_ver_avance_como_guardian(cliente, monkeypatch):
    # puede_ver_avance() sigue cerrado al profesor para las rutas 17, 19 a 22 y 29, y la ruta 28 ya no depende de él (AD-436).
    def no_consultar(*args, **kwargs):
        pytest.fail("La ruta 28 no debe preguntar por puede_ver_avance")

    monkeypatch.setattr(permisos, "puede_ver_avance", no_consultar)
    assert cliente.get(RUTA, params={"carrera": "amb"}).status_code == 422
    monkeypatch.setattr(permisos, "puede_ver_tablero", lambda *_: False)
    assert cliente.get(RUTA, params={"carrera": "amb"}).status_code == 403
