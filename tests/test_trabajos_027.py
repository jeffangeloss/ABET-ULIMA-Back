"""Pruebas de abet_carga/trabajos.py, los evaluados, la plantilla vigente, la última revisión y el estado de la ruta 17 (spec 027, T865).

Cubren FR-325, AD-456 y AD-465 con lo que debe pasar y lo que no debe pasar (AGENTS.md, regla 8). Los niveles de cada evaluado se
comparan celda por celda con la matriz del R-17 de la misma carga (SC-171), y la cuenta de evaluados con la de la consulta de control
Q27 (tests/test_q27_027.py). La base es desechable, del clúster de tests/cluster_desechable.py, con la 410 de 13 filas, la 412 anterior
a la regla 3 y las semillas de tests/cargas_de_prueba.py. Todos los códigos son inventados.
"""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import openpyxl
import psycopg
import pytest

from abet_carga import r17, trabajos

RAIZ = Path(__file__).resolve().parent.parent
VARIAS = RAIZ / "db" / "datos" / "varias_secciones_2026_2_inventado.sql"


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


C = _modulo("cargas_de_prueba")


@pytest.fixture(scope="module")
def base(base_desechable: ModuleType) -> Iterator[tuple[Any, dict[str, int]]]:
    """Base con las semillas de la spec 027 ya confirmadas, solo para leer."""
    with base_desechable.abierta(datos_2026_2=False, despues=[C.SINTETICOS, base_desechable.DATOS_2026_2, VARIAS]) as base:
        with psycopg.connect(base.conexion) as conexion:
            ids = C.sembrar_trabajos_027(conexion)
            conexion.commit()
        yield base, ids


@pytest.fixture
def conexion(base: tuple[Any, dict[str, int]]) -> Iterator[psycopg.Connection]:
    """Conexión de la aplicación en una transacción que se deshace, para las pruebas que escriben con SET ROLE al dueño."""
    with psycopg.connect(base[0].conexion_app) as abierta:
        yield abierta
        abierta.rollback()


@pytest.fixture
def dueno(base: tuple[Any, dict[str, int]]) -> Iterator[psycopg.Connection]:
    with psycopg.connect(base[0].conexion) as abierta:
        yield abierta
        abierta.rollback()


def _uno(conexion: psycopg.Connection, consulta: str, *parametros: object) -> Any:
    fila = conexion.execute(consulta, parametros or None).fetchone()
    assert fila is not None, consulta
    return fila[0]


def _ids(dueno: psycopg.Connection, asignatura: str = "450002", periodo: str = "2026-2") -> tuple[int, int]:
    return (int(_uno(dueno, "SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s", asignatura)),
            int(_uno(dueno, "SELECT periodo_id FROM abet.periodo WHERE codigo = %s", periodo)))


def _plantilla(dueno: psycopg.Connection, asignatura: str | None, periodo: str | None, version: int, pieza: str) -> int:
    plantilla_id = int(_uno(
        dueno,
        "INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)"
        " VALUES ((SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s),"
        " (SELECT periodo_id FROM abet.periodo WHERE codigo = %s), %s) RETURNING plantilla_id", asignatura, periodo, version))
    dueno.execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo)"
                  " VALUES (%s, 1, %s, %s, ARRAY['pdf'], true, 'ALUMNO')", (plantilla_id, pieza, pieza))
    return plantilla_id


def _revision(dueno: psycopg.Connection, carga_id: int, plantilla_id: int, *, evaluados: int, ligados: int, trabajos_: int,
              completa: bool, cuentas: dict[int, int] | None = None) -> int:
    revision_id = int(_uno(
        dueno,
        "INSERT INTO abet.revision_trabajos (carga_id, plantilla_id, evaluados, ligados, trabajos, completa, guardada_por)"
        " VALUES (%s, %s, %s, %s, %s, %s, (SELECT usuario_id FROM acceso.usuario_autorizado"
        " WHERE correo = 'docente410@example.invalid')) RETURNING revision_id",
        carga_id, plantilla_id, evaluados, ligados, trabajos_, completa))
    for orden, cuenta in (cuentas or {}).items():
        dueno.execute("INSERT INTO abet.revision_trabajos_pieza (revision_id, plantilla_id, orden, cuenta) VALUES (%s, %s, %s, %s)",
                      (revision_id, plantilla_id, orden, cuenta))
    return revision_id


def _general(dueno: psycopg.Connection) -> int:
    return int(_uno(dueno, "SELECT plantilla_id FROM abet.plantilla_trabajos WHERE asignatura_id IS NULL AND periodo_id IS NULL"))


# --- Quién es evaluado y qué nivel trae (US-362, US-363, AD-456) ---

def test_la_410_trae_sus_11_evaluados_en_el_orden_del_r17_con_su_nivel_en_cada_pi(
    conexion: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    resultado = trabajos.evaluados(conexion, base[1]["410"])
    assert resultado.pi == [(5, "5.1"), (5, "5.2"), (5, "5.3")]
    esperados = [(codigo, list(C.niveles_027(i))) for i, codigo in enumerate(C.codigos_410_027())]
    assert resultado.filas == esperados
    # Lo que no debe pasar: ni la fila rechazada por nivel ni la de código inválido dejan un evaluado.
    assert len(resultado.filas) == 11


def test_un_alumno_con_nivel_en_2_de_3_pi_es_evaluado_con_su_tercer_nivel_vacio_y_quien_no_tiene_ninguno_no_lo_es(
    conexion: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    resultado = trabajos.evaluados(conexion, base[1]["412"])
    assert resultado.filas == [("99000005", [2, 3, 4]), ("99000006", [3, 4, None])]
    assert "99000007" not in [codigo for codigo, _ in resultado.filas]


def test_el_so_filtra_los_pi_y_los_evaluados_y_un_so_que_la_carga_no_mide_da_listas_vacias(
    conexion: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    assert trabajos.evaluados(conexion, base[1]["410"], so=5) == trabajos.evaluados(conexion, base[1]["410"])
    vacio = trabajos.evaluados(conexion, base[1]["410"], so=4)
    assert (vacio.pi, vacio.filas) == ([], [])


def test_con_el_filtro_de_so_un_evaluado_lo_es_por_los_pi_de_ese_so(dueno: psycopg.Connection) -> None:
    """Quien solo tiene CALIFICADO en un SO no es evaluado del otro (AD-456, el filtro que espera a D-126)."""
    C.plan(dueno, "450001", ["2.1", "2.2", "7.1"])
    carga_id = C.publicar(
        dueno, asignatura="450001", numero="401", pis=["2.1", "2.2", "7.1"], nombre_archivo="trabajos_027_450001_401.xlsx",
        filas=[C.Fila(2, "99000411", (3, 4, None)), C.Fila(3, "99000412", (None, None, 2)), C.Fila(4, "99000413", (None, None, None))])
    todos = trabajos.evaluados(dueno, carga_id)
    assert todos.pi == [(2, "2.1"), (2, "2.2"), (7, "7.1")]
    assert todos.filas == [("99000411", [3, 4, None]), ("99000412", [None, None, 2])]
    assert trabajos.evaluados(dueno, carga_id, so=2) == trabajos.Evaluados([(2, "2.1"), (2, "2.2")], [("99000411", [3, 4])])
    assert trabajos.evaluados(dueno, carga_id, so=7) == trabajos.Evaluados([(7, "7.1")], [("99000412", [2])])
    assert trabajos.evaluados(dueno, carga_id, so=4) == trabajos.Evaluados([], [])


def test_los_niveles_de_cada_evaluado_son_los_de_la_matriz_del_r17_de_la_misma_carga_celda_por_celda(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    for clave in ("410", "412"):
        carga_id = base[1][clave]
        libro = openpyxl.load_workbook(r17.generar(dueno, carga_id, tmp_path, exigir_declaracion=False))
        hoja = libro[r17.HOJA]
        encabezado = next(f for f in range(1, hoja.max_row + 1) if hoja.cell(f, 2).value == "CÓDIGO DEL ESTUDIANTE")
        pis = []
        while hoja.cell(encabezado, 3 + len(pis)).value is not None:
            pis.append(str(hoja.cell(encabezado, 3 + len(pis)).value).removeprefix("PI "))
        matriz = {}
        fila = encabezado + 1
        while hoja.cell(fila, 2).value is not None:
            matriz[hoja.cell(fila, 2).value] = [hoja.cell(fila, 3 + i).value for i in range(len(pis))]
            fila += 1
        resultado = trabajos.evaluados(dueno, carga_id)
        assert [pi for _, pi in resultado.pi] == pis, clave
        # Cada evaluado, en el orden de las filas del R-17, con el nivel de su celda.
        assert [codigo for codigo, _ in resultado.filas] == [c for c, niveles in matriz.items() if any(n is not None for n in niveles)], clave
        for codigo, niveles in resultado.filas:
            assert niveles == matriz[codigo], (clave, codigo)
        # Lo que no debe pasar: ningún alumno de la matriz sin evaluado trae un nivel.
        sin_evaluar = {c: n for c, n in matriz.items() if c not in {k for k, _ in resultado.filas}}
        assert all(n is None for niveles in sin_evaluar.values() for n in niveles), (clave, sin_evaluar)


def test_la_cuenta_de_evaluados_de_varias_cargas_es_la_de_su_lista(
    conexion: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    cargas = [base[1]["410"], base[1]["412"]]
    cuentas = trabajos.contar_evaluados(conexion, cargas)
    assert cuentas == {base[1]["410"]: 11, base[1]["412"]: 2}
    for carga_id in cargas:
        assert cuentas[carga_id] == len(trabajos.evaluados(conexion, carga_id).filas)
    # Una carga sin mediciones (o que no existe) no aparece con un cero inventado: la cuenta es 0 por omisión.
    assert trabajos.contar_evaluados(conexion, [2_000_000]) == {2_000_000: 0}
    assert trabajos.contar_evaluados(conexion, []) == {}



# --- La plantilla vigente (US-364) ---

def test_un_curso_sin_plantilla_propia_usa_la_general(conexion: psycopg.Connection, dueno: psycopg.Connection) -> None:
    asignatura_id, periodo_id = _ids(dueno)
    plantilla = trabajos.plantilla_vigente(conexion, asignatura_id, periodo_id)
    assert (plantilla.plantilla_id, plantilla.version) == (_general(dueno), 1)
    assert [(p.orden, p.pieza, p.rotulo, p.tipos, p.obligatoria, p.modo, p.tope_bytes) for p in plantilla.piezas] == [
        (1, "Trabajo", "Trabajo", ["pdf", "doc", "docx"], True, "LIBRE", None),
    ]
    # Lo que no debe pasar: la rúbrica de medición la arma el sistema, así que la general no trae ninguna pieza «Rubrica» (AD-471).
    assert not any(p.pieza.startswith("Rubrica") for p in plantilla.piezas)


def test_la_plantilla_del_curso_manda_sobre_la_general_la_del_periodo_sobre_la_del_curso_y_la_version_mas_alta_sobre_las_demas(
    dueno: psycopg.Connection,
) -> None:
    asignatura_id, periodo_id = _ids(dueno)
    otra_asignatura, _ = _ids(dueno, "450010")
    de_curso = _plantilla(dueno, "450002", None, 1, "DelCurso")
    assert trabajos.plantilla_vigente(dueno, asignatura_id, periodo_id).plantilla_id == de_curso
    # La del curso sin periodo vale para todos sus periodos, y no para otros cursos.
    assert trabajos.plantilla_vigente(dueno, asignatura_id, periodo_id + 1).plantilla_id == de_curso
    assert trabajos.plantilla_vigente(dueno, otra_asignatura, periodo_id).plantilla_id == _general(dueno)
    del_periodo = _plantilla(dueno, "450002", "2026-2", 1, "DelPeriodo")
    assert trabajos.plantilla_vigente(dueno, asignatura_id, periodo_id).plantilla_id == del_periodo
    # La versión más alta del par manda, aunque la del par más general tenga una versión mayor.
    _plantilla(dueno, "450002", None, 5, "CursoQuinta")
    assert trabajos.plantilla_vigente(dueno, asignatura_id, periodo_id).plantilla_id == del_periodo
    segunda = _plantilla(dueno, "450002", "2026-2", 2, "DelPeriodoDos")
    plantilla = trabajos.plantilla_vigente(dueno, asignatura_id, periodo_id)
    assert (plantilla.plantilla_id, plantilla.version, [p.pieza for p in plantilla.piezas]) == (segunda, 2, ["DelPeriodoDos"])


# --- La última revisión (US-365) ---

def test_una_carga_sin_revision_no_tiene_ultima_y_con_dos_manda_la_de_mayor_id_con_sus_cuentas_por_pieza(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    carga_id, general = base[1]["410"], C.plantilla_de_prueba_027(dueno)
    assert trabajos.ultima_revision(dueno, carga_id) is None
    _revision(dueno, carga_id, general, evaluados=11, ligados=4, trabajos_=2, completa=False, cuentas={1: 4, 2: 0})
    ultima = _revision(dueno, carga_id, general, evaluados=11, ligados=11, trabajos_=3, completa=True, cuentas={1: 11, 2: 5})
    revision = trabajos.ultima_revision(dueno, carga_id)
    assert revision is not None
    assert (revision.revision_id, revision.carga_id, revision.plantilla_id) == (ultima, carga_id, general)
    assert (revision.evaluados, revision.ligados, revision.trabajos, revision.completa) == (11, 11, 3, True)
    assert revision.piezas == [(1, 11), (2, 5)]
    assert revision.guardada_en is not None
    # Lo que no debe pasar: la revisión de otra carga no es la de esta.
    assert trabajos.ultima_revision(dueno, base[1]["412"]) is None


# --- El estado de la ruta 17 (US-366, AD-465) ---

def _estado(dueno: psycopg.Connection, **cargas: int | None) -> dict[str, dict[str, Any] | None]:
    secciones = {clave: int(_uno(dueno, "SELECT seccion_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                                        " WHERE a.codigo = '450002' AND s.numero = %s", clave)) for clave in cargas}
    estados = trabajos.estado_de_trabajos(dueno, {secciones[clave]: carga for clave, carga in cargas.items()})
    return {clave: estados[secciones[clave]] for clave in cargas}


def test_el_estado_de_trabajos_sin_carga_publicada_es_nulo_y_sin_revision_es_sin_revisar_con_sus_evaluados(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    estados = _estado(dueno, **{"411": None, "410": base[1]["410"], "412": base[1]["412"]})
    assert estados["411"] is None
    assert estados["410"] == {"estado": "SIN_REVISAR", "evaluados": 11, "ligados": None}
    assert estados["412"] == {"estado": "SIN_REVISAR", "evaluados": 2, "ligados": None}


def test_el_estado_de_trabajos_dice_completo_o_incompleto_segun_la_ultima_revision_de_la_carga_publicada(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    carga_id, general = base[1]["410"], C.plantilla_de_prueba_027(dueno)
    _revision(dueno, carga_id, general, evaluados=11, ligados=11, trabajos_=3, completa=True, cuentas={1: 11, 2: 0})
    assert _estado(dueno, **{"410": carga_id})["410"] == {"estado": "COMPLETO", "evaluados": 11, "ligados": 11}
    # La última revisión manda: un avance posterior incompleto cambia el estado.
    _revision(dueno, carga_id, general, evaluados=11, ligados=7, trabajos_=2, completa=False, cuentas={1: 7, 2: 0})
    assert _estado(dueno, **{"410": carga_id})["410"] == {"estado": "INCOMPLETO", "evaluados": 11, "ligados": 7}


def test_un_reemplazo_de_la_carga_o_una_plantilla_nueva_dejan_revisar_de_nuevo_y_ligados_nulo(
    dueno: psycopg.Connection, base: tuple[Any, dict[str, int]],
) -> None:
    carga_id, general = base[1]["410"], C.plantilla_de_prueba_027(dueno)
    _revision(dueno, carga_id, general, evaluados=11, ligados=11, trabajos_=3, completa=True, cuentas={1: 11, 2: 0})
    # La versión 2 de la plantilla del curso deja la revisión sobre la versión 1 fuera de la vigente.
    _plantilla(dueno, "450002", "2026-2", 2, "Nueva")
    assert _estado(dueno, **{"410": carga_id})["410"] == {"estado": "REVISAR_DE_NUEVO", "evaluados": 11, "ligados": None}
    dueno.rollback()
    # Un reemplazo de la carga: la revisión queda atada a la REEMPLAZADA y la nueva no tiene ninguna.
    general = C.plantilla_de_prueba_027(dueno)
    _revision(dueno, carga_id, general, evaluados=11, ligados=11, trabajos_=3, completa=True, cuentas={1: 11, 2: 0})
    nueva = C.publicar(dueno, asignatura="450002", numero="410", pis=C.PIS_027, nombre_archivo="trabajos_027_410_otra.xlsx",
                       filas=[C.Fila(2, "99000001", (3, 3, 3)), C.Fila(3, "99000002", (2, 2, 2))], reemplaza=carga_id)
    assert _estado(dueno, **{"410": nueva})["410"] == {"estado": "REVISAR_DE_NUEVO", "evaluados": 2, "ligados": None}
