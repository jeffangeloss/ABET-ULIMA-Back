"""Validación de la spec 011 en la API, sin consultar el alcance ni los resultados."""

import pytest
from fastapi.testclient import TestClient

from app import permisos, sesion
from app.configuracion import conexion
from app.main import crear_app

CURSO = "/api/resumen-curso/evolucion"


@pytest.fixture
def cliente(monkeypatch):
    app = crear_app()
    app.dependency_overrides[conexion] = lambda: None
    app.dependency_overrides[sesion.usuario_actual] = lambda: sesion.Usuario(1, "coordinacion@example.invalid", "COORDINADOR")

    def sin_lectura(*args):
        pytest.fail("Una petición inválida no debe leer el alcance ni los resultados")

    monkeypatch.setattr(permisos, "periodos_visibles", sin_lectura)
    monkeypatch.setattr(permisos, "secciones_visibles", sin_lectura)
    monkeypatch.setattr(permisos, "alcance_de", sin_lectura)
    monkeypatch.setattr(permisos, "puede_ver_avance", lambda *_: True)
    return TestClient(app)


@pytest.mark.parametrize("parametros", [{}, {"asignatura": "56A3"}, {"asignatura": "５６４３"}])
def test_ruta_23_valida_asignatura(cliente, parametros):
    respuesta = cliente.get(CURSO, params=parametros)
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La asignatura no tiene la forma de un código de 4 o 6 cifras."}


@pytest.mark.parametrize("nombre", ["", "x" * 121, "filtro@example.invalid", "Profesor  Inventado",
                                    " Profesor Inventado", "Profesor Inventado, Docente", "Profesor Inventado 2",
                                    "Profesor\u200b Inventado", "Profesor Inventado\u2028", "Profesora Mari\u0301a"])
def test_ruta_23_valida_el_nombre_exacto_sin_repetirlo(cliente, nombre):
    respuesta = cliente.get(CURSO, params={"asignatura": "5643", "profesor": nombre})
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "El nombre del profesor no es válido."}


CARRERA = "/api/resumen-carrera/competencias"


@pytest.mark.parametrize(("parametros", "mensaje"), [
    ({"periodo": "2026/2", "carrera": "amb"}, "El periodo no tiene la forma AAAA-C."),
    ({"periodo": "", "carrera": "AMB"}, "El periodo no tiene la forma AAAA-C."),
    ({"periodo": "2026-2", "carrera": "amb"}, "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."),
    ({"periodo": "2026-2", "carrera": "A"}, "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."),
    ({"periodo": "2026-2", "profesor": ""}, "El nombre del profesor no es válido."),
])
def test_ruta_24_valida_antes_de_leer(cliente, parametros, mensaje):
    respuesta = cliente.get(CARRERA, params=parametros)
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": mensaje}


EVOLUCION = CARRERA + "/evolucion"


@pytest.mark.parametrize(("parametros", "mensaje"), [
    ({}, "La competencia no tiene la forma de una letra G o E seguida de su número."),
    ({"competencia": "X4"}, "La competencia no tiene la forma de una letra G o E seguida de su número."),
    ({"competencia": "G01"}, "La competencia no tiene la forma de una letra G o E seguida de su número."),
    ({"competencia": "E100"}, "La competencia no tiene la forma de una letra G o E seguida de su número."),
    ({"competencia": "G4", "carrera": "amb"}, "La carrera no tiene la forma de un código de 2 a 10 letras mayúsculas."),
    ({"competencia": "G4", "profesor": ""}, "El nombre del profesor no es válido."),
])
def test_ruta_25_valida_antes_de_leer(cliente, parametros, mensaje):
    respuesta = cliente.get(EVOLUCION, params=parametros)
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": mensaje}


@pytest.mark.parametrize("ruta", [CURSO, CARRERA, EVOLUCION])
def test_rutas_de_la_spec_011_registradas_y_protegidas(ruta):
    app = crear_app()
    app.dependency_overrides[conexion] = lambda: None
    cliente = TestClient(app)
    assert ruta in app.openapi()["paths"]
    respuesta = cliente.get(ruta)
    assert respuesta.status_code == 401
    assert respuesta.json() == {"detail": "La sesión venció. Ingrese otra vez."}
    assert respuesta.headers["cache-control"] == "no-store"
