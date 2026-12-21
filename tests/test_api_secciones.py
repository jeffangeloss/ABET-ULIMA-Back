"""Pruebas de GET /api/secciones (T037), con los escenarios de US-06 de acceso.feature y varias_secciones.feature.

Cada prueba nombra la regla de negocio (business rule, BR) que comprueba, de
specs/features/acceso/acceso.spec.md o de specs/features/periodo/periodo.spec.md, con lo que debe
pasar y lo que no debe pasar. La regla de visibilidad vive en app/permisos.py, y estas pruebas
comprueban que la ruta la usa y arma el cuerpo del contrato.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

from app import permisos


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo("api_de_prueba")
C = _modulo("cargas_de_prueba")
plantilla, base, api = A.plantilla, A.base, A.api
TODAS = {("450002", "410"), ("450002", "411"), ("450002", "412"), ("450010", "410"), ("450010", "412")}


def _secciones(cliente: object, **parametros: str) -> list[dict]:
    respuesta = cliente.get("/api/secciones", params=parametros or {"periodo": A.PERIODO})
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def test_br_acceso_07_el_profesor_ve_unicamente_su_seccion_sin_carga(api: object) -> None:
    secciones = _secciones(api.sesion(A.DOCENTE_410))
    assert secciones == [{
        "seccion_id": api.seccion("410"),
        "asignatura": {"codigo": "450002", "nombre": "Principios de Ingeniería Sostenible"},
        "numero": "410",
        "periodo": "2026-2",
        "pi": ["5.1", "5.2", "5.3"],
        "tiene_plan": True,
        "estado": "SIN_CARGA",
        "carga_id": None,
        "filas_leidas": None,
        "filas_aceptadas": None,
        "puede_subir": True,
        # Spec 025 (FR-273 y FR-274): una sección propia sin carga publicada.
        "r17": {"listo": False, "motivo": "SIN_CARGA_PUBLICADA", "provisional": None, "declarada": False, "descargado": False},
        "cambios_sin_declarar": False,
    }]


def test_br_acceso_07_el_coordinador_ve_todas_las_secciones_sin_filas_propias(api: object) -> None:
    secciones = _secciones(api.sesion(A.COORDINACION))
    assert {(s["asignatura"]["codigo"], s["numero"]) for s in secciones} == TODAS
    assert api.uno("SELECT count(*) FROM acceso.docente_seccion d JOIN acceso.usuario_autorizado u"
                   " USING (usuario_id) WHERE u.correo = %s", A.COORDINACION) == 0


def test_br_acceso_07_el_profesor_de_varias_secciones_ve_sus_tres_y_ninguna_otra(api: object) -> None:
    secciones = _secciones(api.sesion(A.VARIAS_CORREO))
    assert [(s["asignatura"]["codigo"], s["numero"]) for s in secciones] == [
        ("450002", "412"), ("450010", "410"), ("450010", "412")]
    assert {tuple(s["pi"]) for s in secciones} == {("5.1", "5.2", "5.3"), ("2.1", "2.2", "5.1")}


def test_br_periodo_01_el_estado_refleja_la_carga_publicada(api: object) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    subida = A.subir(cliente, api.seccion("410"), A.archivo(A.CORRECTO), A.CORRECTO)
    assert subida.status_code == 201
    [seccion] = _secciones(cliente)
    assert (seccion["estado"], seccion["carga_id"], seccion["filas_leidas"], seccion["filas_aceptadas"]) == (
        "PUBLICADA", subida.json()["carga_id"], 11, 11)


def test_br_periodo_01_una_seccion_con_solo_cargas_rechazadas_sigue_sin_carga(api: object) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    subida = A.subir(cliente, api.seccion("410"), A.archivo("sin_5_2_410.xlsx"), "sin_5_2_410.xlsx")
    assert subida.status_code == 201 and subida.json()["estado"] == "RECHAZADA"
    [seccion] = _secciones(cliente)
    assert seccion["estado"] == "SIN_CARGA" and seccion["carga_id"] is None


def test_br_periodo_04_una_seccion_sin_plan_sale_con_tiene_plan_falso_y_sin_pi(api: object) -> None:
    api.dueno.execute("DELETE FROM abet.plan_medicion pm USING abet.asignatura a"
                      " WHERE a.asignatura_id = pm.asignatura_id AND a.codigo = '450010'")
    secciones = {(s["asignatura"]["codigo"], s["numero"]): s for s in _secciones(api.sesion(A.VARIAS_CORREO))}
    assert (secciones[("450010", "410")]["tiene_plan"], secciones[("450010", "410")]["pi"]) == (False, [])
    assert secciones[("450002", "412")]["tiene_plan"] is True


def test_br_periodo_01_sin_periodo_la_api_usa_el_periodo_vigente(api: object) -> None:
    cliente = api.sesion(A.DOCENTE_410)
    assert cliente.get("/api/secciones").json() == _secciones(cliente)


def test_br_periodo_01_un_periodo_sin_secciones_da_una_lista_vacia(api: object) -> None:
    assert _secciones(api.sesion(A.DOCENTE_410), periodo="2025-1") == []


@pytest.mark.parametrize("periodo", ["2026-3", "2026", "26-2", "2026-2; DROP"])
def test_br_periodo_01_un_periodo_mal_formado_responde_422(api: object, periodo: str) -> None:
    respuesta = api.sesion(A.DOCENTE_410).get("/api/secciones", params={"periodo": periodo})
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "El periodo no tiene la forma AAAA-C."}


def test_br_acceso_06_sin_sesion_no_hay_lista(api: object) -> None:
    respuesta = api.cliente().get("/api/secciones", params={"periodo": A.PERIODO})
    assert respuesta.status_code == 401 and "seccion_id" not in respuesta.text


# BR-ACCESO-17 (spec 016, T037, US-135). puede_subir sale de la misma regla de permisos.puede_subir().

def test_br_acceso_17_la_ruta_4_marca_puede_subir_solo_en_la_seccion_que_dicta_la_coordinacion(api: object) -> None:
    C.base_de_direccion(api.dueno)
    secciones = {(s["asignatura"]["codigo"], s["numero"]): s for s in _secciones(api.sesion(C.DIRECCION))}
    assert secciones[("450004", "410")]["puede_subir"] is True
    assert {clave for clave, s in secciones.items() if s["puede_subir"]} == {("450004", "410")}
    assert {("450002", "410"), ("450002", "411")} <= set(secciones)


def test_br_acceso_17_el_profesor_trae_puede_subir_verdadero_y_ninguna_clave_fuera_de_la_lista_cerrada(api: object) -> None:
    for correo in (A.DOCENTE_410, A.VARIAS_CORREO):
        secciones = _secciones(api.sesion(correo))
        assert secciones and all(s["puede_subir"] is True for s in secciones)
        assert all(set(s) == {"seccion_id", "asignatura", "numero", "periodo", "pi", "tiene_plan", "estado", "carga_id",
                              "filas_leidas", "filas_aceptadas", "puede_subir", "r17", "cambios_sin_declarar"} for s in secciones)


def test_br_acceso_17_puede_subir_coincide_con_permisos_puede_subir_en_cada_seccion(api: object) -> None:
    C.base_de_direccion(api.dueno)
    for correo in (C.DIRECCION, C.COORD_450010, A.COORDINACION, A.DOCENTE_410):
        usuario_id = C.usuario(api.dueno, correo)
        for s in _secciones(api.sesion(correo)):
            assert s["puede_subir"] is permisos.puede_subir(api.dueno, usuario_id, s["seccion_id"]), (correo, s["numero"])


def test_br_acceso_17_una_fila_de_docente_fuera_del_alcance_no_trae_la_seccion_ni_puede_subir(api: object) -> None:
    C.base_de_direccion(api.dueno)
    C.cuenta_coordinador(api.dueno, C.COORD_450010, dicta=("450004", "410"))
    secciones = _secciones(api.sesion(C.COORD_450010))
    assert {(s["asignatura"]["codigo"], s["numero"]) for s in secciones} == {("450010", "410"), ("450010", "412")}
    assert not any(s["puede_subir"] for s in secciones)


# Spec 025 (T632, US-320, FR-273 a FR-275, AD-416 y BR-PERIODO-09). La ruta 4 suma r17 y cambios_sin_declarar donde la cuenta
# sube, con la forma del r17 de la ruta 17, y null en las demás. Los esperados van escritos a mano desde el .feature.

PROFESOR_901 = C.PROFESORES_022[("999001", "901")]
PROFESOR_902 = C.PROFESORES_022[("999001", "902")]
PROFESOR_903 = C.PROFESORES_022[("999001", "903")]
PROFESOR_999002 = C.PROFESORES_022[("999002", "901")]
# Spec 025 (FR-304 y FR-351): r17 suma declarada y descargado, que aquí es falso porque ninguna prueba descarga.
LISTO = {"listo": True, "motivo": None, "provisional": False, "declarada": True, "descargado": False}
PENDIENTE = {"listo": False, "motivo": "DECLARACION_PENDIENTE", "provisional": None, "declarada": False, "descargado": False}
SIN_CARGA = {"listo": False, "motivo": "SIN_CARGA_PUBLICADA", "provisional": None, "declarada": False, "descargado": False}


def _de(secciones: list[dict], asignatura: str, numero: str) -> dict:
    [seccion] = [s for s in secciones if (s["asignatura"]["codigo"], s["numero"]) == (asignatura, numero)]
    return seccion


def _sin_borrador(api: object, mundo: dict, rotulo: int) -> None:
    carga = mundo["carga"][rotulo]
    api.dueno.execute("DELETE FROM abet.mejora_borrador_pi WHERE carga_id = %s", (carga,))
    api.dueno.execute("DELETE FROM abet.mejora_borrador WHERE carga_id = %s", (carga,))


def _mundo_025(api: object) -> dict:
    """mundo_022 con 902 en borrador sin declaración, 903 sin borrador ni declaración y 999002/901 sin carga publicada."""
    mundo = C.mundo_022(api.dueno)
    C.quitar_declaracion_r17_022(api.dueno, mundo, 702)
    C.quitar_declaracion_r17_022(api.dueno, mundo, 703)
    _sin_borrador(api, mundo, 503)
    C.retirar_carga_022(api.dueno, mundo, 601)
    return mundo


def test_br_periodo_09_cada_profesor_trae_el_r17_y_los_cambios_de_su_seccion(api: object) -> None:
    _mundo_025(api)
    esperados = {
        (PROFESOR_901, "999001", "901"): (LISTO, False),
        (PROFESOR_902, "999001", "902"): (PENDIENTE, True),
        (PROFESOR_903, "999001", "903"): (PENDIENTE, False),
        (PROFESOR_999002, "999002", "901"): (SIN_CARGA, False),
    }
    for (correo, asignatura, numero), (r17, cambios) in esperados.items():
        secciones = _secciones(api.sesion(correo))
        seccion = _de(secciones, asignatura, numero)
        assert (seccion["r17"], seccion["cambios_sin_declarar"]) == (r17, cambios), (asignatura, numero)


def test_br_periodo_09_un_borrador_guardado_despues_de_declarar_enciende_los_cambios(api: object) -> None:
    mundo = C.mundo_022(api.dueno)
    cliente = api.sesion(PROFESOR_901)
    carga = mundo["carga"][501]
    antes = _de(_secciones(cliente), "999001", "901")
    assert (antes["r17"], antes["cambios_sin_declarar"]) == (LISTO, False)
    leida = cliente.get(f"/api/cargas/{carga}/mejora").json()
    indicadores = [{"pi": i["pi"], "tipo": i["tipo"], "causa": f"Causa nueva de {i['pi']}.", "accion": f"Acción nueva de {i['pi']}.",
                    "categorias_causa": i.get("categorias_causa", []), "categorias_accion": i.get("categorias_accion", [])}
                   for i in leida["declaracion"]["indicadores"]]
    guardado = cliente.put(f"/api/cargas/{carga}/mejora/borrador",
                           json={"version": leida["borrador"]["version"], "indicadores": indicadores})
    assert guardado.status_code == 200, guardado.text
    despues = _de(_secciones(cliente), "999001", "901")
    assert (despues["r17"], despues["cambios_sin_declarar"]) == (LISTO, True)
    # Los textos del borrador nunca salen en la ruta 4 (FR-275).
    assert "Causa nueva" not in cliente.get("/api/secciones", params={"periodo": A.PERIODO}).text


def test_br_periodo_09_donde_la_cuenta_no_sube_los_dos_campos_son_nulos(api: object) -> None:
    _mundo_025(api)
    secciones = _secciones(api.sesion(C.DIRECCION))
    assert len(secciones) >= 4
    assert all(s["puede_subir"] is False and s["r17"] is None and s["cambios_sin_declarar"] is None for s in secciones)


def test_br_periodo_09_en_la_seccion_que_dicta_la_coordinacion_el_r17_es_el_de_la_ruta_17(api: object) -> None:
    mundo = _mundo_025(api)
    api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                      (mundo["usuario"][C.COORD_CURSO_022], mundo["seccion"][("999001", "902")]))
    cliente = api.sesion(C.COORD_CURSO_022)
    secciones = {(s["asignatura"]["codigo"], s["numero"]): s for s in _secciones(cliente)}
    avance = {(s["asignatura"]["codigo"], s["numero"]): s
              for s in cliente.get("/api/avance", params={"periodo": A.PERIODO}).json()["secciones"]}
    assert secciones[("999001", "902")]["puede_subir"] is True
    assert secciones[("999001", "902")]["r17"] == avance[("999001", "902")]["r17"] == PENDIENTE
    assert secciones[("999001", "902")]["cambios_sin_declarar"] is True
    otras = [s for clave, s in secciones.items() if clave != ("999001", "902")]
    assert otras and all(s["r17"] is None and s["cambios_sin_declarar"] is None for s in otras)


def test_br_periodo_09_el_r17_de_la_ruta_4_coincide_con_r17_disponibilidad(api: object) -> None:
    mundo = _mundo_025(api)
    from abet_carga import r17
    for (asignatura, numero), correo in C.PROFESORES_022.items():
        seccion = _de(_secciones(api.sesion(correo)), asignatura, numero)
        disponible = r17.disponibilidad(api.dueno, seccion["carga_id"])
        assert (seccion["r17"]["listo"], seccion["r17"]["motivo"]) == (disponible.listo, disponible.motivo), (asignatura, numero)
    assert mundo["carga"][501]


def test_br_periodo_09_el_r17_listo_lleva_la_marca_provisional_de_la_ruta_17(api: object) -> None:
    C.mundo_022(api.dueno)
    profesor, coordinacion = api.sesion(PROFESOR_901), api.sesion(C.COORD_CURSO_022)

    def r17_de_las_dos_rutas() -> tuple[dict, dict]:
        # La ruta 4 del profesor de la 901 y la ruta 17 de la coordinación del curso, sobre la misma sección.
        avance = {(s["asignatura"]["codigo"], s["numero"]): s
                  for s in coordinacion.get("/api/avance", params={"periodo": A.PERIODO}).json()["secciones"]}
        return _de(_secciones(profesor), "999001", "901")["r17"], avance[("999001", "901")]["r17"]

    assert r17_de_las_dos_rutas() == ({"listo": True, "motivo": None, "provisional": False, "declarada": True, "descargado": False},) * 2
    # Con TRATO_SIN_EVIDENCIA en PENDIENTE el conjunto ya no está completo y la vista marca el R-17 como provisional.
    cambiadas = api.dueno.execute(
        "UPDATE abet.parametro_valor pv SET estado = 'PENDIENTE', valor_texto = NULL FROM abet.conjunto_reglas cr"
        " JOIN abet.carrera c USING (carrera_id) WHERE pv.conjunto_reglas_id = cr.conjunto_reglas_id AND cr.version = %s"
        " AND c.codigo = 'AMB' AND pv.clave = 'TRATO_SIN_EVIDENCIA'", (C.CONJUNTO_022,)).rowcount
    assert cambiadas == 1
    assert r17_de_las_dos_rutas() == ({"listo": True, "motivo": None, "provisional": True, "declarada": True, "descargado": False},) * 2


def test_br_periodo_09_la_ruta_4_lee_en_una_instantanea_de_solo_lectura(api: object, monkeypatch: pytest.MonkeyPatch) -> None:
    from app.rutas import secciones as ruta
    C.mundo_022(api.dueno)
    vistos: list[tuple[str, str, str]] = []

    def espiar(modulo: ModuleType, nombre: str) -> None:
        original = getattr(modulo, nombre)

        def espia(conexion: object, *argumentos: object) -> object:
            vistos.append((nombre, conexion.execute("SHOW transaction_isolation").fetchone()[0],
                           conexion.execute("SHOW transaction_read_only").fetchone()[0]))
            return original(conexion, *argumentos)

        monkeypatch.setattr(modulo, nombre, espia)

    espiar(ruta.permisos, "secciones_visibles")
    espiar(ruta.permisos, "secciones_donde_sube")
    espiar(ruta.avance, "disponibilidades")
    # La consulta de los cambios devuelve todas las secciones que recibe solo si corre en la misma instantánea de solo lectura.
    monkeypatch.setattr(ruta, "_CON_CAMBIOS_SIN_DECLARAR",
                        "SELECT unnest(%s::integer[]) WHERE current_setting('transaction_isolation') = 'repeatable read'"
                        " AND current_setting('transaction_read_only') = 'on'")
    secciones = _secciones(api.sesion(PROFESOR_901))
    assert vistos == [(nombre, "repeatable read", "on")
                      for nombre in ("secciones_visibles", "secciones_donde_sube", "disponibilidades")]
    assert [(s["numero"], s["puede_subir"], s["cambios_sin_declarar"]) for s in secciones] == [("901", True, True)]
