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
    monkeypatch.setattr(permisos, "puede_ver_avance", lambda *_: True)
    return TestClient(app)


@pytest.mark.parametrize("carrera", ["", "amb", "A", "AM1", "ABCDEFGHIJK", "ÁMB", "AMB\n", "ＡＭＢ"])
def test_ruta_28_valida_la_carrera_antes_de_leer(cliente, carrera):
    respuesta = cliente.get(RUTA, params={"carrera": carrera})
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": MENSAJE}


def test_ruta_28_no_pasa_a_un_profesor_ni_lee_nada(cliente, monkeypatch):
    monkeypatch.setattr(permisos, "puede_ver_avance", lambda *_: False)
    respuesta = cliente.get(RUTA, params={"carrera": "amb"})
    assert (respuesta.status_code, respuesta.json()) == (403, {"detail": "Esta página es de la Coordinación."})
