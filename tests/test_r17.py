"""Pruebas del R-17, el reporte de medición de la sección, y de su hoja «Constancia» (T035).

r17.generar() arma el R-17 de una carga PUBLICADA desde abet.v_r17_por_pi y las tablas de la carga,
sobre plantillas/R017_ambiental_general.xlsx, con el rol de la aplicación, como la ruta
GET /api/cargas/{carga_id}/r17.xlsx. Las bases son desechables (tests/base_desechable.py) y parten de
db/pruebas/datos_sinteticos.sql, con las cargas que arma tests/cargas_de_prueba.py, porque la carga
real (T033) se escribe en otra etapa. Cada regla de negocio (business rule, BR) de BR-R17-01 a
BR-R17-09 tiene pruebas de lo que debe pasar y de lo que no debe pasar (AGENTS.md, regla 8), con
valores esperados que salen de los escenarios de r17_constancia.feature o de la cuenta a mano sobre
los niveles de los datos sintéticos. Los indicadores de desempeño (performance indicators, PI) y el
resultado del estudiante (student outcome, SO) ocupan las filas fijas del mapa de plantillas/README.md.
"""

from __future__ import annotations

import importlib.util
import io
import re
import shutil
import subprocess
import sys
import zipfile
from collections import Counter
from collections.abc import Iterator
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from types import ModuleType
from typing import Any

import openpyxl
import openpyxl.drawing.image
import psycopg
import pytest
from openpyxl.worksheet.cell_range import CellRange
from openpyxl.worksheet.worksheet import Worksheet

from abet_carga import constancia, forma_r18, r17


def _modulo(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, Path(__file__).with_name(f"{nombre}.py"))
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


CARGAS = _modulo("cargas_de_prueba")
RAIZ = Path(__file__).resolve().parent.parent
LOGOTIPO = RAIZ / "plantillas" / "R017_logotipo.png"
EXPORT_CON_ERROR = RAIZ / "tests" / "datos_inventados" / "export_inventado_410_con_error.xlsx"
HOJA = "Cursos de Carrera"
HUELLA_CORRECTO = "c92c5056de54d0bb3500ce84bf3f991027741f32ec0e0432dc697ecabee5578f"
HUELLA_CON_ERROR = "2b94db8d8abfd5ff24425584172de7942383c480f25ee0a8cacf927e17df2d15"
PIS_410 = ("5.1", "5.2", "5.3")
PIS_5 = ("2.1", "2.2", "5.1", "5.2", "5.3")
PIS_6 = ("2.1", "2.2", "3.1", "3.2", "6.1", "6.2")
PIS_7 = ("1.1", "1.2", "1.3", "2.1", "2.2", "7.1", "7.2")
# Fila del archivo y niveles en 5.1, 5.2 y 5.3 de cada estudiante de la 410, de db/pruebas/datos_sinteticos.sql.
NIVELES_410 = {
    "99000001": (2, 3, 4, 3), "99000002": (3, 4, 3, 4), "99000003": (4, 2, 3, 3), "99000004": (5, 3, 2, 3),
    "99000005": (6, 1, 2, 2), "99000006": (7, 4, 3, 4), "99000007": (8, 3, 4, 3), "99000008": (9, 2, 1, 1),
    "99000009": (10, 4, 3, 4), "99000010": (11, 3, 4, 3), "99000011": (12, 2, 2, 2),
}
FRASE_FINAL = ("Los números de este R-17 los calcula el sistema desde la carga registrada, "
               "no desde fórmulas.")
FRANJA_BORRADOR = "R-17 PROVISIONAL. Las reglas de la carrera aún no están aprobadas."
FRANJA_INCOMPLETA = ("R-17 PROVISIONAL. Las reglas de la carrera están aprobadas, pero no definen todos los "
                     "parámetros que usa el R-17.")
HUELLA = "Huella del archivo (SHA-256)"
NO_LOGRADO = "El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar"
LOGRADO = "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."
AVISO_5_3 = "PI 5.3. La columna declara 20 puntos y sus niveles están entre 1 y 4. Se cargó igual."


# Ayudas

def _generar(base: Any, carga_id: int, carpeta: Path) -> Path:
    carpeta.mkdir(parents=True, exist_ok=True)
    with psycopg.connect(base.conexion_app) as conexion:
        return r17.generar(conexion, carga_id, carpeta)


def _consulta(base: Any, consulta: str, parametros: tuple[object, ...]) -> list[tuple[Any, ...]]:
    with psycopg.connect(base.conexion) as conexion:
        return conexion.execute(consulta, parametros).fetchall()


def _vista(base: Any, carga_id: int) -> list[tuple[Any, ...]]:
    """Filas de v_r17_por_pi de la carga, por PI, con el porcentaje, la meta y los conteos por nivel."""
    return _consulta(
        base,
        "SELECT pi, pct_logro_sobre_calificados, meta_logro_pct, n_nivel_1, n_nivel_2, n_nivel_3, n_nivel_4, "
        "provisional, carga_id FROM abet.v_r17_por_pi WHERE carga_id = %s ORDER BY so, pi",
        (carga_id,),
    )


def _libro(ruta: Path) -> openpyxl.Workbook:
    return openpyxl.load_workbook(ruta)


def _matriz(hoja: Worksheet) -> tuple[list[str], list[tuple[Any, ...]]]:
    """Encabezados de la tabla de estudiantes, de B en adelante, y sus filas hasta el primer código vacío de B."""
    encabezado = next(fila for fila in range(1, hoja.max_row + 1) if hoja.cell(fila, 2).value == "CÓDIGO DEL ESTUDIANTE")
    columnas = 0
    while hoja.cell(encabezado, 2 + columnas).value is not None:
        columnas += 1
    encabezados = [hoja.cell(encabezado, 2 + columna).value for columna in range(columnas)]
    filas = []
    fila = encabezado + 1
    while hoja.cell(fila, 2).value is not None:
        filas.append(tuple(hoja.cell(fila, 2 + columna).value for columna in range(columnas)))
        fila += 1
    return encabezados, filas


def _sin_so_ni_profesor(hoja: Worksheet) -> None:
    """La matriz no trae las columnas SO ni PROFESOR de la tabla larga: ninguna celda de la hoja las nombra."""
    assert [celda.coordinate for fila in hoja.iter_rows() for celda in fila
            if str(celda.value).strip().upper() in ("SO", "PROFESOR")] == []


def _vacio_fuera_de_la_matriz(hoja: Worksheet, referencia: str, *, hasta: int) -> None:
    """Desde el encabezado hasta la fila `hasta`, ninguna celda de A a N fuera de la tabla tiene valor ni formato."""
    tabla = CellRange(referencia)
    con_algo = [hoja.cell(fila, columna).coordinate for fila in range(tabla.min_row, hasta + 1) for columna in range(1, 15)
                if not (tabla.min_row <= fila <= tabla.max_row and tabla.min_col <= columna <= tabla.max_col)
                and (hoja.cell(fila, columna).value is not None or hoja.cell(fila, columna).has_style)]
    assert con_algo == []


def _tabla_esperada(sin: str | None = None) -> list[tuple[Any, ...]]:
    """La matriz de la 410 hecha a mano con los niveles de los datos sintéticos, un estudiante por fila de origen."""
    por_fila = sorted(NIVELES_410.items(), key=lambda par: par[1][0])
    return [(codigo, *niveles[1:]) for codigo, niveles in por_fila if codigo != sin]


def _textos(libro: openpyxl.Workbook) -> list[str]:
    return [str(celda.value) for hoja in libro.worksheets for fila in hoja.iter_rows() for celda in fila
            if celda.value is not None]


def _pares(hoja: Worksheet) -> dict[Any, Any]:
    """Rótulo de la columna A y valor de la columna B de cada fila de la hoja «Constancia» que trae los dos."""
    return {a.value: b.value for a, b in hoja.iter_rows(min_col=1, max_col=2)
            if a.value is not None and b.value is not None}


def _niveles(hoja: Worksheet) -> list[tuple[Any, ...]]:
    return [tuple(hoja.cell(fila, columna).value for columna in range(11, 18)) for fila in (29, 30, 31)]


def _partes(ruta: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(ruta) as libro:
        return {nombre: libro.read(nombre) for nombre in libro.namelist()}


# Bases y R-17 de cada caso

@pytest.fixture(scope="module")
def base_410(base_desechable: ModuleType) -> Iterator[tuple[Any, dict[str, int]]]:
    """Base con la 410 de los datos sintéticos publicada y cargas de otras asignaturas y secciones del plan."""
    with base_desechable.abierta(datos_2026_2=False, despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as base:
        with psycopg.connect(base.conexion) as conexion:
            ids = _cargas_de_la_410(conexion)
        yield base, ids


def _cargas_de_la_410(conexion: psycopg.Connection) -> dict[str, int]:
    publicar, fila = CARGAS.publicar, CARGAS.Fila
    ids = {"correcta": CARGAS.preparar_410(conexion)}
    ids["sin_5_2"] = CARGAS.rechazar(
        conexion, motivo="PI_DEL_PLAN_AUSENTE", pi="5.2", nombre_archivo="sin_5_2_410.xlsx")
    # 450020 mide solo el PI 1.1 del SO 1, y la fila 5 trae la celda vacía (SIN_EVIDENCIA).
    ids["un_pi"] = publicar(
        conexion, asignatura="450020", numero="301", pis=["1.1"], nombre_archivo="export_450020_301.xlsx",
        hoja="gc_SINTETICO_20262_450020_301_f",
        filas=[fila(2, "99000401", (3,)), fila(3, "99000402", (4,)), fila(4, "99000403", (2,)),
               fila(5, "99000404", (None,))],
    )
    CARGAS.plan(conexion, "450001", ["2.1", "2.2", "7.1"])
    ids["dos_so"] = publicar(
        conexion, asignatura="450001", numero="401", pis=["2.1", "2.2", "7.1"], nombre_archivo="export_450001_401.xlsx",
        hoja="gc_SINTETICO_20262_450001_401_f", filas=[fila(2, "99000411", (4, 3, 2)), fila(3, "99000412", (1, 2, 3))],
    )
    CARGAS.plan(conexion, "450012", ["2.1", "2.2", "7.1", "7.2"])
    ids["cuatro_pi"] = publicar(
        conexion, asignatura="450012", numero="401", pis=["2.1", "2.2", "7.1", "7.2"],
        nombre_archivo="export_450012_401.xlsx", hoja="gc_SINTETICO_20262_450012_401_f",
        filas=[fila(2, "99000421", (3, 3, 3, 3))],
    )
    ids["142"] = publicar(
        conexion, asignatura="450020", numero="302", pis=["1.1"], nombre_archivo="export_450020_302.xlsx",
        hoja="gc_SINTETICO_20262_450020_302_f", filas=CARGAS.filas_inventadas(142, desde=99000501, niveles=(3,)),
    )
    ids["143"] = publicar(
        conexion, asignatura="450020", numero="303", pis=["1.1"], nombre_archivo="export_450020_303.xlsx",
        hoja="gc_SINTETICO_20262_450020_303_f", filas=CARGAS.filas_inventadas(143, desde=99000701, niveles=(3,)),
    )
    # BR-R17-08, 2026-12-06 y 2026-12-07. Más de 142 mediciones amplían la tabla. 450010 mide cinco PI (SO 2 y 5) con 40
    # estudiantes, 450020 mide uno con 300, 450026 mide seis PI (SO 2, 3 y 6) con 40 estudiantes, y 450024 mide siete (SO
    # 1, 2 y 7, con el SO 2 agregado al catálogo de esta base desechable), que la plantilla no admite.
    CARGAS.plan(conexion, "450010", PIS_5)
    ids["cinco_pi_40"] = publicar(
        conexion, asignatura="450010", numero="490", pis=list(PIS_5), nombre_archivo="export_450010_490.xlsx",
        hoja="gc_SINTETICO_20262_450010_490_f",
        filas=[fila(2 + i, str(99001401 + i), tuple(1 + (i + j) % 4 for j in range(5))) for i in range(40)],
    )
    ids["un_pi_300"] = publicar(
        conexion, asignatura="450020", numero="308", pis=["1.1"], nombre_archivo="export_450020_308.xlsx",
        hoja="gc_SINTETICO_20262_450020_308_f",
        filas=[fila(2 + i, str(99001001 + i), (1 + i % 4,)) for i in range(300)],
    )
    CARGAS.plan(conexion, "450026", PIS_6)
    ids["seis_pi"] = publicar(
        conexion, asignatura="450026", numero="401", pis=list(PIS_6), nombre_archivo="export_450026_401.xlsx",
        hoja="gc_SINTETICO_20262_450026_401_f",
        filas=[fila(2 + i, str(99001451 + i), tuple(1 + (i + j) % 4 for j in range(6))) for i in range(40)],
    )
    conexion.execute(
        "INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id, instrumento_id) "
        "SELECT o.catalogo_version_id, d.asignatura_id, o.so_id, o.instrumento_id "
        "FROM abet.asignatura_so o JOIN abet.asignatura x ON x.asignatura_id = o.asignatura_id AND x.codigo = '450026' "
        "JOIN abet.so s ON s.so_id = o.so_id AND s.numero = 2, abet.asignatura d WHERE d.codigo = '450024' "
        "ON CONFLICT DO NOTHING")
    CARGAS.plan(conexion, "450024", PIS_7)
    ids["siete_pi"] = publicar(
        conexion, asignatura="450024", numero="401", pis=list(PIS_7), nombre_archivo="export_450024_401.xlsx",
        hoja="gc_SINTETICO_20262_450024_401_f", filas=[fila(2, "99001551", (3, 3, 3, 3, 3, 3, 3))],
    )
    # Un PI con todas sus mediciones SIN_EVIDENCIA y otro con un conjunto sin nivel esperado ni meta.
    ids["sin_evidencia"] = publicar(
        conexion, asignatura="450020", numero="304", pis=["1.1"], nombre_archivo="export_450020_304.xlsx",
        hoja="gc_SINTETICO_20262_450020_304_f", filas=CARGAS.filas_inventadas(2, desde=99000431, niveles=(None,)),
    )
    CARGAS.conjunto_pendiente(conexion, "R-PRUEBA-PENDIENTE")
    ids["sin_reglas"] = publicar(
        conexion, asignatura="450020", numero="305", pis=["1.1"], nombre_archivo="export_450020_305.xlsx",
        hoja="gc_SINTETICO_20262_450020_305_f", conjunto="R-PRUEBA-PENDIENTE",
        filas=[fila(2, "99000441", (3,)), fila(3, "99000442", (4,))],
    )
    # 4 de 5 con nivel 3 o más dan 80,0 %, justo la meta de R-2026-BORRADOR.
    ids["en_la_meta"] = publicar(
        conexion, asignatura="450020", numero="306", pis=["1.1"], nombre_archivo="export_450020_306.xlsx",
        hoja="gc_SINTETICO_20262_450020_306_f",
        filas=[fila(2 + i, f"9900045{i}", (nivel,)) for i, nivel in enumerate((3, 3, 4, 3, 2))],
    )
    # Un nombre de archivo que empieza por «=» y trae un carácter de control, que llega de la petición.
    ids["hostil"] = publicar(
        conexion, asignatura="450002", numero="411", pis=list(PIS_410), nombre_archivo="=1+1\x01.xlsx",
        hoja="gc_SINTETICO_20262_450002_411_f", filas=[fila(2, "99000901", (3, 3, 3))],
    )
    # Spec 003. Un .csv no tiene hoja, así que archivo_origen.hoja queda nula (US-34).
    ids["texto"] = publicar(
        conexion, asignatura="450020", numero="307", pis=["1.1"], hoja=None,
        nombre_archivo="gc_SINTETICO_20262_450020_307_fullgc_2026-11-04.csv",
        filas=[fila(2, "99000461", (3,)), fila(3, "99000462", (4,))],
    )
    # Desde US-49 el R-17 sale solo con la declaración vigente completa (T037).
    for clave in ("correcta", "un_pi", "dos_so", "cuatro_pi", "142", "143", "cinco_pi_40", "un_pi_300", "seis_pi",
                  "siete_pi",
                  "sin_evidencia", "sin_reglas", "en_la_meta",
                  "hostil", "texto"):
        CARGAS.declarar(conexion, ids[clave])
    return ids


@pytest.fixture(scope="module")
def r17_correcto(base_410: tuple[Any, dict[str, int]], tmp_path_factory: pytest.TempPathFactory) -> Path:
    base, ids = base_410
    return _generar(base, ids["correcta"], tmp_path_factory.mktemp("r17_correcto"))


@pytest.fixture(scope="module")
def base_con_error(base_desechable: ModuleType) -> Iterator[tuple[Any, dict[str, int]]]:
    """Base de los datos sintéticos con la 410 reemplazada por la carga del export con el 5 en la fila 3."""
    with base_desechable.abierta(datos_2026_2=False, despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as base:
        with psycopg.connect(base.conexion) as conexion:
            reemplazada = CARGAS.preparar_410(conexion)
            ids = {"reemplazada": reemplazada, "con_error": CARGAS.con_error(conexion, reemplazada)}
            CARGAS.declarar(conexion, ids["con_error"])
        yield base, ids


@pytest.fixture(scope="module")
def r17_con_error(base_con_error: tuple[Any, dict[str, int]], tmp_path_factory: pytest.TempPathFactory) -> Path:
    base, ids = base_con_error
    return _generar(base, ids["con_error"], tmp_path_factory.mktemp("r17_con_error"))


@pytest.fixture(scope="module")
def base_aprobada(base_desechable: ModuleType) -> Iterator[tuple[Any, dict[str, int]]]:
    """Base con la 410 reprocesada con R-PRUEBA-APROBADO y la 411 con un conjunto aprobado e incompleto.

    Al conjunto de la 411 le falta definir TRATO_SIN_EVIDENCIA, y su archivo es el export de la 411, que
    esta base no usa en otra carga.
    """
    with base_desechable.abierta(datos_2026_2=False, despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as base:
        with psycopg.connect(base.conexion) as conexion:
            ids = {"aprobada": CARGAS.aprobar(conexion, CARGAS.preparar_410(conexion))}
            CARGAS.conjunto_aprobado(conexion, "R-PRUEBA-INCOMPLETO", completo=False)
            ids["incompleta"] = CARGAS.publicar(
                conexion, asignatura="450002", numero="411", pis=list(PIS_410),
                nombre_archivo="export_inventado_411.xlsx", hoja="gc_SINTETICO_20262_450002_411_f",
                conjunto="R-PRUEBA-INCOMPLETO",
                filas=CARGAS.filas_inventadas(3, desde=99000012, niveles=(3, 3, 3)),
            )
            for carga_id in ids.values():
                CARGAS.declarar(conexion, carga_id)
        yield base, ids


@pytest.fixture(scope="module")
def base_mutada(base_desechable: ModuleType) -> Iterator[tuple[Any, int]]:
    """Base de la 410 con dos mediciones cambiadas a mano después de publicarse.

    99000001 pasa del 3 al 1 en el PI 5.1, y 99000002 queda SIN_EVIDENCIA en el PI 5.2, así que la
    base ya no dice lo mismo que el export correcto.
    """
    with base_desechable.abierta(datos_2026_2=False, despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as base:
        with psycopg.connect(base.conexion) as conexion:
            carga_id = CARGAS.preparar_410(conexion)
            cambio = ("UPDATE abet.medicion m SET estado_evidencia = %s, nivel_original = %s "
                      "FROM abet.estudiante e, abet.pi p WHERE m.carga_id = %s AND e.estudiante_id = m.estudiante_id "
                      "AND p.pi_id = m.pi_id AND e.codigo = %s AND p.codigo = %s")
            conexion.execute(cambio, ("CALIFICADO", 1, carga_id, "99000001", "5.1"))
            conexion.execute(cambio, ("SIN_EVIDENCIA", None, carga_id, "99000002", "5.2"))
            CARGAS.declarar(conexion, carga_id)
        yield base, carga_id


# BR-R17-01: R-17 solo de una carga PUBLICADA.

def test_br_r17_01_el_r17_de_una_carga_publicada_abre_con_openpyxl_con_sus_dos_hojas(r17_correcto: Path) -> None:
    assert r17_correcto.is_file()
    assert _libro(r17_correcto).sheetnames == [HOJA, "Constancia"]
    solo_lectura = openpyxl.load_workbook(r17_correcto, read_only=True, data_only=True)
    assert solo_lectura.sheetnames == [HOJA, "Constancia"]
    solo_lectura.close()


def test_br_r17_01_una_carga_rechazada_no_tiene_r17_y_no_deja_archivo(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    with pytest.raises(r17.CargaNoPublicada) as error:
        _generar(base, ids["sin_5_2"], tmp_path)
    assert (error.value.mensaje, error.value.codigo_http) == ("La carga no está publicada y no tiene R-17.", 409)
    assert list(tmp_path.iterdir()) == []
    assert _vista(base, ids["sin_5_2"]) == []


def test_br_r17_01_una_carga_reemplazada_no_tiene_r17(
    base_con_error: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_con_error
    with pytest.raises(r17.CargaNoPublicada):
        _generar(base, ids["reemplazada"], tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_br_r17_01_una_carga_que_no_existe_no_tiene_r17(base_410: tuple[Any, dict[str, int]], tmp_path: Path) -> None:
    base, ids = base_410
    with pytest.raises(constancia.CargaInexistente):
        _generar(base, max(ids.values()) + 1000, tmp_path)
    assert list(tmp_path.iterdir()) == []


# BR-R17-02: la vista abet.v_r17_por_pi como única fuente de las cifras.

def test_br_r17_02_la_cabecera_y_el_bloque_ii_muestran_las_cifras_de_la_vista(
    r17_correcto: Path, base_410: tuple[Any, dict[str, int]],
) -> None:
    base, ids = base_410
    hoja = _libro(r17_correcto)[HOJA]
    # Cambio del 2026-11-25 (spec 010, BR-R17-14). D10 lleva el nombre inventado del profesor de la 410 y ya no queda vacía.
    assert [hoja[ref].value for ref in ("D8", "D10", "D11", "I11")] == [
        "450002", "Profesor Inventado Cuatrocientos Diez", "410", "2026-2"]
    nombre = _consulta(base, "SELECT nombre FROM abet.asignatura WHERE codigo = %s", ("450002",))[0][0]
    assert hoja["D9"].value == nombre
    assert [hoja[f"B{fila}"].value for fila in (24, 25, 26)] == list(PIS_410)
    assert [hoja[f"E{fila}"].value for fila in (24, 25, 26)] == pytest.approx([0.636, 0.636, 0.727])
    assert {hoja[f"E{fila}"].number_format for fila in (24, 25, 26)} == {"0.0%"}
    assert [hoja[f"G{fila}"].value for fila in (24, 25, 26)] == pytest.approx([0.8, 0.8, 0.8])
    assert _niveles(hoja) == [("5.1", 1, 3, 4, 3, "7 de 11", pytest.approx(0.636)),
                              ("5.2", 1, 3, 4, 3, "7 de 11", pytest.approx(0.636)),
                              ("5.3", 1, 2, 5, 3, "8 de 11", pytest.approx(0.727))]
    vista = _vista(base, ids["correcta"])
    for fila, (pi, pct, meta, *conteos, _provisional, _carga) in zip((24, 25, 26), vista, strict=True):
        assert hoja[f"B{fila}"].value == pi
        assert hoja[f"E{fila}"].value == pytest.approx(float(pct) / 100)
        assert hoja[f"G{fila}"].value == pytest.approx(float(meta) / 100)
        assert list(_niveles(hoja)[fila - 24][1:5]) == conteos
    assert [hoja[ref].value for ref in ("M24", "M25")] == [11, 22]
    assert hoja["M26"].value == pytest.approx(2 / 3)
    assert hoja["M26"].value == pytest.approx(22 / 33)
    assert [hoja[f"H{fila}"].value for fila in (24, 25, 26)] == [NO_LOGRADO] * 3


def test_br_r17_02_el_bloque_i_muestra_el_so_y_los_pi_del_plan(
    r17_correcto: Path, base_410: tuple[Any, dict[str, int]],
) -> None:
    base, _ids = base_410
    hoja = _libro(r17_correcto)[HOJA]
    descripciones = dict(
        _consulta(base, "SELECT p.codigo, p.descripcion FROM abet.pi p JOIN abet.catalogo_version cv"
                        " USING (catalogo_version_id) WHERE cv.codigo = 'AMB-2026' AND p.codigo = ANY(%s)",
                  (list(PIS_410),)))
    assert hoja["B15"].value == "Student Outcome (SO) 5"
    assert [hoja[f"B{fila}"].value for fila in (17, 18, 19)] == list(PIS_410)
    assert [hoja[f"C{fila}"].value for fila in (17, 18, 19)] == [descripciones[pi] for pi in PIS_410]
    assert [hoja[f"E{fila}"].value for fila in (17, 18, 19)] == ["Trabajo Integrador"] * 3
    assert [hoja[f"C{fila}"].value for fila in (24, 25, 26)] == ["Trabajo Integrador"] * 3
    assert [hoja[f"G{fila}"].value for fila in (17, 18, 19)] == [None] * 3


def test_br_r17_02_con_el_export_con_error_el_bloque_ii_muestra_60_60_y_70(r17_con_error: Path) -> None:
    hoja = _libro(r17_con_error)[HOJA]
    assert [hoja[f"E{fila}"].value for fila in (24, 25, 26)] == pytest.approx([0.6, 0.6, 0.7])
    assert _niveles(hoja) == [("5.1", 1, 3, 4, 2, "6 de 10", pytest.approx(0.6)),
                              ("5.2", 1, 3, 3, 3, "6 de 10", pytest.approx(0.6)),
                              ("5.3", 1, 2, 5, 2, "7 de 10", pytest.approx(0.7))]
    assert [hoja[ref].value for ref in ("M24", "M25")] == [11, 19]


def test_br_r17_02_el_r17_sigue_a_la_base_y_no_al_archivo_subido(base_mutada: tuple[Any, int], tmp_path: Path) -> None:
    base, carga_id = base_mutada
    hoja = _libro(_generar(base, carga_id, tmp_path))[HOJA]
    # El export correcto daría 63,6 % en 5.1; la base, con el 1 de 99000001, da 6 de 11.
    assert hoja["E24"].value == pytest.approx(0.545)
    assert _niveles(hoja)[0][:6] == ("5.1", 2, 3, 3, 3, "6 de 11")
    assert [fila[0] for fila in _vista(base, carga_id)] == list(PIS_410)


def test_br_r17_02_un_porcentaje_igual_a_la_meta_alcanza_el_indicador(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["en_la_meta"], tmp_path))[HOJA]
    assert [hoja[ref].value for ref in ("E24", "G24")] == pytest.approx([0.8, 0.8])
    assert hoja["H24"].value == LOGRADO


def test_br_r17_02_un_pi_sin_mediciones_calificadas_queda_sin_porcentaje_y_nunca_logrado(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["sin_evidencia"], tmp_path))[HOJA]
    # La vista da el porcentaje nulo sin calificados (H80), y el R-17 no lo convierte en 0 ni en logrado.
    assert [hoja[ref].value for ref in ("E24", "H24", "M24", "M25", "M26")] == [None, None, 0, 0, None]
    assert hoja["G24"].value == pytest.approx(0.8)
    assert _niveles(hoja)[0] == ("1.1", 0, 0, 0, 0, None, None)
    assert _matriz(hoja)[1] == [("99000431", None), ("99000432", None)]


def test_br_r17_02_sin_nivel_esperado_ni_meta_el_r17_no_inventa_cifras(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["sin_reglas"], tmp_path))[HOJA]
    assert [hoja[ref].value for ref in ("E24", "G24", "H24")] == [None, None, None]
    assert _niveles(hoja)[0] == ("1.1", 0, 0, 1, 1, None, None)
    assert [hoja[ref].value for ref in ("M24", "M25", "M26")] == [0, 2, 1.0]
    assert hoja["B7"].value == FRANJA_BORRADOR and "R-PRUEBA-PENDIENTE" not in hoja["B7"].value


def test_br_r17_02_m24_a_m26_siguen_el_corte_fijo_con_reglas_aprobadas(
    base_aprobada: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_aprobada
    hoja = _libro(_generar(base, ids["aprobada"], tmp_path))[HOJA]
    # Los rótulos de la plantilla fijan el corte de M24 y M25 en los niveles de la escala (plantillas/README.md).
    assert [hoja[ref].value for ref in ("K24", "K25")] == [
        "Número de alumnos que obtuvieron 1 y 2", "Número de alumnos que obtuvieron 3 y 4"]
    # Con NIVEL_ESPERADO 2 el bloque II da 10 de 11 en cada PI, y M24 a M26 siguen en 11, 22 y 22 / 33.
    assert [hoja[f"E{fila}"].value for fila in (24, 25, 26)] == pytest.approx([0.909] * 3)
    assert [hoja[ref].value for ref in ("M24", "M25")] == [11, 22]
    assert hoja["M26"].value == pytest.approx(2 / 3)
    assert hoja["M26"].value == pytest.approx(22 / 33)
    # Lo que no debe pasar: que M24 y M25 tomen los conteos contra el nivel esperado que la vista expone.
    contra_el_esperado = _consulta(
        base, "SELECT sum(n_debajo_del_esperado), sum(n_esperado_o_superior) FROM abet.v_r17_por_pi "
              "WHERE carga_id = %s", (ids["aprobada"],))
    assert contra_el_esperado == [(3, 30)]
    assert [hoja[ref].value for ref in ("M24", "M25")] != [3, 30]


def test_br_r17_02_sirve_para_otra_asignatura_con_un_solo_pi(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    ruta = _generar(base, ids["un_pi"], tmp_path)
    hoja = _libro(ruta)[HOJA]
    assert ruta.name == "R017_450020_301_2026-2_PROVISIONAL.xlsx"
    assert [hoja[ref].value for ref in ("D8", "D11", "I11", "B15")] == [
        "450020", "301", "2026-2", "Student Outcome (SO) 1"]
    assert [hoja[f"B{fila}"].value for fila in (17, 18, 19, 24, 25, 26)] == ["1.1", None, None, "1.1", None, None]
    assert hoja["E24"].value == pytest.approx(0.667) and hoja["E25"].value is None
    assert _niveles(hoja) == [("1.1", 0, 1, 1, 1, "2 de 3", pytest.approx(0.5)), (None,) * 7, (None,) * 7]
    assert _matriz(hoja) == (["CÓDIGO DEL ESTUDIANTE", "PI 1.1"],
                             [("99000401", 3), ("99000402", 4), ("99000403", 2), ("99000404", None)])


def test_br_r17_02_un_plan_con_pi_de_dos_so_nombra_los_dos(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["dos_so"], tmp_path))[HOJA]
    assert hoja["B15"].value == "Student Outcome (SO) 2 y 7"
    assert [hoja[f"B{fila}"].value for fila in (17, 18, 19)] == ["2.1", "2.2", "7.1"]
    assert _matriz(hoja) == (["CÓDIGO DEL ESTUDIANTE", "PI 2.1", "PI 2.2", "PI 7.1"],
                             [("99000411", 4, 3, 2), ("99000412", 1, 2, 3)])


# BR-R17-03: denominador de calificados.

def test_br_r17_03_la_cifra_entre_parentesis_usa_los_calificados(r17_correcto: Path) -> None:
    assert [fila[5] for fila in _niveles(_libro(r17_correcto)[HOJA])] == ["7 de 11", "7 de 11", "8 de 11"]


def test_br_r17_03_una_medicion_sin_evidencia_sale_del_denominador_y_no_del_total(
    base_mutada: tuple[Any, int], tmp_path: Path,
) -> None:
    base, carga_id = base_mutada
    hoja = _libro(_generar(base, carga_id, tmp_path))[HOJA]
    # 5.2 sin la evidencia de 99000002: 6 de 10 calificados (60,0 %) y 6 de 11 sobre el total (54,5 %).
    assert hoja["E25"].value == pytest.approx(0.6)
    assert _niveles(hoja)[1] == ("5.2", 1, 3, 3, 3, "6 de 10", pytest.approx(0.545))
    # Su fila sigue en la matriz, con la celda del 5.2 vacía y las de 5.1 y 5.3 con su nivel.
    assert [fila for fila in _matriz(hoja)[1] if fila[0] == "99000002"] == [("99000002", 4, None, 4)]


# BR-R17-04: valores sin fórmulas en las filas fijas de la plantilla, con el logotipo.

def test_br_r17_04_ninguna_celda_del_libro_es_una_formula_ni_trae_ref_y_los_recuadros_salen_de_la_declaracion(
    r17_correcto: Path,
) -> None:
    # Desde la spec 005 (US-50) el invariante es «ninguna celda del libro es una fórmula», porque un texto del profesor
    # que empieza por «=» queda como cadena detrás de su prefijo.
    libro = _libro(r17_correcto)
    celdas = [celda for hoja in libro.worksheets for fila in hoja.iter_rows() for celda in fila]
    assert not [celda.coordinate for celda in celdas if celda.data_type == "f"]
    assert not [texto for texto in _textos(libro) if "#REF!" in texto]
    assert not [nombre for nombre, datos in _partes(r17_correcto).items() if b"<f>" in datos or b"#REF!" in datos]
    hoja = libro[HOJA]
    assert hoja["B29"].value.split("\n\n") == [f"PI {pi}: Oportunidad de mejora\nCausa de prueba del PI {pi}." for pi in PIS_410]
    assert hoja["B34"].value.split("\n\n") == [f"PI {pi}: Oportunidad de mejora\nAcción de prueba del PI {pi}." for pi in PIS_410]
    for rango in ("B29:I31", "B34:I36"):
        assert all(celda.value is None for fila in hoja[rango] for celda in fila if celda.coordinate not in ("B29", "B34"))


def test_br_r17_04_el_porcentaje_del_bloque_ii_no_queda_sobre_un_relleno_automatico(r17_correcto: Path) -> None:
    # Tres estilos de los formatos condicionales perdieron patternType="none" al vaciar la plantilla, y un
    # relleno sin patrón con el color automático se ve negro bajo la fuente roja cuando la celda tiene valor.
    reglas = {regla.priority: regla for formato in _libro(r17_correcto)[HOJA].conditional_formatting
              for regla in formato.rules}
    assert sorted(reglas) == [1, 2, 3, 4, 5, 6, 7]
    # Color guarda un solo tipo, así que el color automático se reconoce por type y no por auto.
    automaticos = [prioridad for prioridad, regla in reglas.items()
                   if regla.dxf is not None and regla.dxf.fill is not None
                   and regla.dxf.fill.patternType is None and regla.dxf.fill.bgColor.type == "auto"]
    assert automaticos == []
    # La regla de prioridad 3, «menor que 0,8», conserva su fuente roja en negrita sobre blanco, como la hoja
    # original.
    assert (reglas[3].dxf.font.b, reglas[3].dxf.font.color.rgb, reglas[3].dxf.fill.bgColor.rgb) == (
        True, "FF9C0006", "FFFFFFFF")


# Spec 020, US-223, FR-108 y SC-082. Los encabezados nuevos de P y Q se ajustan en varias líneas sin ensanchar las columnas.
CIFRAS_410 = [("5.1", 1, 3, 4, 3, "7 de 11", 0.636), ("5.2", 1, 3, 4, 3, "7 de 11", 0.636),
              ("5.3", 1, 2, 5, 3, "8 de 11", 0.727)]
ENCABEZADOS_NUEVOS = {"P": "Alumnos que obtuvieron el nivel esperado o más, de los calificados",
                      "Q": "% sobre el total de alumnos"}


def test_la_tabla_ampliada_lleva_los_encabezados_nuevos_sin_ensanchar_sus_columnas(r17_correcto: Path) -> None:
    hoja = _libro(r17_correcto)[HOJA]
    assert [hoja[f"{c}28"].value for c in "KLMNOPQ"] == [
        "PI", "Nivel 1", "Nivel 2", "Nivel 3", "Nivel 4", ENCABEZADOS_NUEVOS["P"], ENCABEZADOS_NUEVOS["Q"]]
    assert [hoja.column_dimensions[c].width for c in "MNOPQ"] == [10, 10, 10, 23, 19]
    # Los encabezados de M a Q se ajustan en varias líneas y la fila crece para mostrarlos enteros: el encabezado más
    # largo, de 66 caracteres, ocupa al menos cuatro líneas de 15 puntos en una columna de 23 caracteres.
    assert all(hoja[f"{c}28"].alignment.wrap_text for c in "MNOPQ")
    assert hoja.row_dimensions[28].height is not None and hoja.row_dimensions[28].height >= 4 * 15
    # Lo que no debe pasar: los rótulos de antes ni una columna más ancha que su ancho de hoy.
    assert "Logran / calificados" not in {c.value for fila in hoja["K28:Q28"] for c in fila}
    assert hoja["Q28"].value != "% sobre el total"


def test_la_tabla_ampliada_conserva_sus_cifras_celda_por_celda(r17_correcto: Path) -> None:
    hoja = _libro(r17_correcto)[HOJA]
    for obtenido, esperado in zip(_niveles(hoja), CIFRAS_410, strict=True):
        assert obtenido[:6] == esperado[:6]
        assert obtenido[6] == pytest.approx(esperado[6], abs=0.0005)
    assert [hoja[ref].value for ref in ("M24", "M25")] == [11, 22]
    assert hoja["M26"].value == pytest.approx(2 / 3)


def test_br_r17_09_la_hoja_constancia_se_imprime_en_el_ancho_de_una_pagina(r17_correcto: Path) -> None:
    hoja = _libro(r17_correcto)["Constancia"]
    assert hoja.sheet_properties.pageSetUpPr.fitToPage
    assert (hoja.page_setup.fitToWidth, hoja.page_setup.fitToHeight) == (1, 0)
    # El título, el autor y la frase final ocupan las dos columnas para no cortarse en la impresión.
    fusionadas = {str(rango) for rango in hoja.merged_cells.ranges}
    autor = next(c.row for fila in hoja.iter_rows() for c in fila if str(c.value or "").startswith("Subido por"))
    assert {"A1:B1", f"A{autor}:B{autor}", f"A{hoja.max_row}:B{hoja.max_row}"} <= fusionadas


def test_br_r17_04_el_libro_conserva_el_logotipo_de_la_plantilla(r17_correcto: Path) -> None:
    libro = _libro(r17_correcto)
    imagenes = libro[HOJA]._images
    assert len(imagenes) == 1 and not libro["Constancia"]._images
    assert imagenes[0]._data() == LOGOTIPO.read_bytes()
    ancla = imagenes[0].anchor
    assert (ancla._from.col, ancla._from.colOff, ancla._from.row, ancla._from.rowOff) == (1, 19050, 0, 0)
    assert (ancla.to.col, ancla.to.colOff, ancla.to.row, ancla.to.rowOff) == (1, 744818, 3, 140297)
    medios = [datos for nombre, datos in _partes(r17_correcto).items() if nombre.startswith("xl/media/")]
    assert medios == [LOGOTIPO.read_bytes()]


def test_br_r17_04_pillow_esta_instalado_y_openpyxl_lo_ve() -> None:
    import PIL

    assert PIL.__version__ and openpyxl.drawing.image.PILImage


def test_br_r17_04_sin_pillow_no_sale_un_r17_sin_logotipo(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    base, ids = base_410
    # Así se ve openpyxl en un entorno sin Pillow, que descarta las imágenes sin aviso.
    monkeypatch.setattr(openpyxl.drawing.image, "PILImage", False)
    with pytest.raises(ImportError):
        _generar(base, ids["correcta"], tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_us_301_el_r17_trae_en_su_dibujo_el_logotipo_y_una_sola_forma_con_el_recuadro_de_la_version_3(
    r17_correcto: Path,
) -> None:
    partes = _partes(r17_correcto)
    dibujo = partes["xl/drawings/drawing1.xml"].decode("utf-8")
    assert dibujo.count("<xdr:sp ") == 1 and dibujo.count("<pic>") == 1
    assert re.findall(r"<a:t>([^<]*)</a:t>", dibujo) == ["Código: SIG-01-3-FI-R-17", "Fecha: 11/12/2026", "Versión: N° 3"]
    assert "10/062025" not in dibujo and "Versión: N° 2" not in dibujo
    ancla = re.search(r"<xdr:from><xdr:col>(\d+)</xdr:col>.*?<xdr:row>(\d+)</xdr:row>.*?<xdr:to><xdr:col>(\d+)</xdr:col>"
                      r".*?<xdr:row>(\d+)</xdr:row>.*?</xdr:to><xdr:sp ", dibujo)
    assert ancla and ancla.groups() == ("7", "0", "8", "3")
    libro = _libro(r17_correcto)
    assert len(libro[HOJA]._images) == 1 and not libro["Constancia"]._images
    # Solo la hoja del reporte tiene dibujo, y ningún nombre de parte se repite.
    asociados = [n for n in partes if n.startswith("xl/worksheets/_rels/") and b"drawing" in partes[n]]
    assert asociados == ["xl/worksheets/_rels/sheet1.xml.rels"]
    assert len(partes) == len(zipfile.ZipFile(r17_correcto).namelist())


def test_us_301_un_fragmento_sin_id_hace_fallar_la_generacion_y_no_deja_libro(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    base, ids = base_410
    sin_id = tmp_path / "fragmentos" / "sin_id.xml"
    sin_id.parent.mkdir()
    sin_id.write_text(forma_r18.FRAGMENTO_R17.read_text(encoding="utf-8").replace('<xdr:cNvPr id="3" ', "<xdr:cNvPr "),
                      encoding="utf-8")
    monkeypatch.setattr(forma_r18, "FRAGMENTO_R17", sin_id)
    carpeta = tmp_path / "salida"
    with pytest.raises(ValueError, match="no trae xdr:cNvPr con su id"):
        _generar(base, ids["correcta"], carpeta)
    assert list(carpeta.iterdir()) == []


def test_br_r17_04_un_texto_de_la_peticion_que_empieza_por_igual_queda_como_texto(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    ruta = _generar(base, ids["hostil"], tmp_path)
    archivo = next(celda for fila in _libro(ruta)["Constancia"].iter_rows() for celda in fila
                   if isinstance(celda.value, str) and celda.value.startswith("=1+1"))
    assert archivo.value == "=1+1\ufffd.xlsx" and archivo.data_type == "s"
    # Con el prefijo de comillas, Excel lo sigue mostrando como texto aunque alguien edite la celda.
    assert archivo.quotePrefix
    assert not [nombre for nombre, datos in _partes(ruta).items() if b"<f>" in datos]


def test_br_r17_04_lo_que_xml_no_admite_pasa_a_u_fffd_y_el_libro_abre(tmp_path: Path) -> None:
    # Un texto pegado de un PDF puede traer U+FFFE, U+FFFF o un sustituto suelto, que XML 1.0 no admite.
    hoja = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    normal = "Ñandú y acción con tildes, un emoji 😀, U+FDD0 ﷐, U+007F \x7f y un � ya presente."
    r17.aplicar_recuadros(hoja, "a￿b￾c\ud800d\udfffe\x01f", normal)
    ruta = tmp_path / "r17.xlsx"
    hoja.parent.save(ruta)
    releida = openpyxl.load_workbook(ruta)[HOJA]
    assert releida["B29"].value == "a�b�c�d�e�f"
    # Lo que XML sí admite no cambia.
    assert releida["B34"].value == normal
    assert not [nombre for nombre, datos in _partes(ruta).items() if b"\xef\xbf\xbf" in datos or b"\xef\xbf\xbe" in datos]


# BR-R17-05: franja PROVISIONAL si y solo si la vista lo dice.

def test_br_r17_05_con_reglas_en_borrador_el_r17_lleva_la_franja_el_sufijo_y_el_titulo(
    r17_correcto: Path, base_410: tuple[Any, dict[str, int]],
) -> None:
    base, ids = base_410
    assert {fila[7] for fila in _vista(base, ids["correcta"])} == {True}
    libro = _libro(r17_correcto)
    hoja = libro[HOJA]
    assert hoja["B7"].value == FRANJA_BORRADOR
    assert "B7:I7" in {str(rango) for rango in hoja.merged_cells.ranges}
    assert r17_correcto.name.endswith("_PROVISIONAL.xlsx")
    assert "PROVISIONAL" in (libro.properties.title or "")


def test_br_r17_05_con_reglas_aprobadas_ninguna_hoja_lleva_la_franja(
    base_aprobada: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_aprobada
    assert [(fila[0], fila[1], fila[2], fila[7]) for fila in _vista(base, ids["aprobada"])] == [
        (pi, Decimal("90.9"), Decimal("70.0"), False) for pi in PIS_410]
    ruta = _generar(base, ids["aprobada"], tmp_path)
    libro = _libro(ruta)
    hoja = libro[HOJA]
    assert not [texto for texto in _textos(libro) if "PROVISIONAL" in texto.upper()]
    assert hoja["B7"].value is None and not [r for r in hoja.merged_cells.ranges if r.min_row == 7]
    assert "PROVISIONAL" not in (libro.properties.title or "").upper()
    assert [hoja[f"E{fila}"].value for fila in (24, 25, 26)] == pytest.approx([0.909] * 3)
    assert [hoja[f"G{fila}"].value for fila in (24, 25, 26)] == pytest.approx([0.7] * 3)
    assert [fila[5] for fila in _niveles(hoja)] == ["10 de 11"] * 3
    assert [hoja[f"H{fila}"].value for fila in (24, 25, 26)] == [LOGRADO] * 3


def test_br_r17_05_un_conjunto_aprobado_al_que_le_falta_un_parametro_sigue_provisional(
    base_aprobada: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_aprobada
    ruta = _generar(base, ids["incompleta"], tmp_path)
    franja = _libro(ruta)[HOJA]["B7"].value
    assert franja == FRANJA_INCOMPLETA
    # Lo que no debe pasar: el código del conjunto, la orden de no usar y la frase de las reglas sin aprobar.
    assert "R-PRUEBA-INCOMPLETO" not in franja and "No usar como evidencia oficial" not in franja
    assert "aún no están aprobadas" not in franja
    assert ruta.name == "R017_450002_411_2026-2_PROVISIONAL.xlsx"


# BR-R17-06: nombre del archivo.

def test_br_r17_06_el_nombre_lleva_asignatura_seccion_periodo_y_el_sufijo_provisional(r17_correcto: Path) -> None:
    assert r17_correcto.name == "R017_450002_410_2026-2_PROVISIONAL.xlsx"
    assert r17_correcto.parent.name.startswith("r17_correcto")


def test_br_r17_06_sin_franja_el_nombre_no_lleva_el_sufijo_ni_personas(
    base_aprobada: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_aprobada
    ruta = _generar(base, ids["aprobada"], tmp_path)
    assert ruta.name == "R017_450002_410_2026-2.xlsx"
    assert "@" not in ruta.name and "docente" not in ruta.name.lower()


# BR-R17-07: libro sin personas.

def test_br_r17_07_el_autor_y_el_ultimo_autor_dicen_abet_sis_med(r17_correcto: Path) -> None:
    propiedades = _libro(r17_correcto).properties
    assert (propiedades.creator, propiedades.lastModifiedBy) == ("ABET_SIS_MED", "ABET_SIS_MED")
    # La creación es la de la generación y no la fecha fija de la plantilla, el 2026-10-28 a las 00:00.
    assert datetime(2026, 10, 28) < propiedades.created <= propiedades.modified
    for parte in ("docProps/core.xml", "docProps/app.xml"):
        assert b"@" not in _partes(r17_correcto)[parte] and b"docente" not in _partes(r17_correcto)[parte]


def test_br_r17_07_el_correo_de_quien_sube_va_solo_en_la_hoja_constancia(r17_correcto: Path) -> None:
    libro = _libro(r17_correcto)
    correo = "docente410@example.invalid"
    en_constancia = [str(c.value) for fila in libro["Constancia"].iter_rows() for c in fila
                     if correo in str(c.value or "")]
    assert en_constancia == [f"Subido por {correo}"]
    assert not [c for fila in libro[HOJA].iter_rows() for c in fila if "@" in str(c.value or "")]
    hoja = libro[HOJA]
    # Cambio del 2026-11-25 (spec 010). D10 lleva el nombre del profesor, y desde la matriz del 2026-12-14 la tabla de
    # estudiantes no tiene columna PROFESOR, así que el nombre queda solo en D10 (BR-R17-07 y BR-R17-14).
    assert hoja["D10"].value == "Profesor Inventado Cuatrocientos Diez"
    _sin_so_ni_profesor(hoja)
    assert [celda.coordinate for fila in hoja.iter_rows(min_row=42) for celda in fila
            if isinstance(celda.value, str) and "Profesor" in celda.value] == []
    # Ni la hoja del reporte ni las propiedades ni otra parte del zip, salvo la hoja «Constancia» (sheet2.xml).
    fuera_de_la_constancia = b"".join(datos for nombre, datos in _partes(r17_correcto).items()
                                      if nombre != "xl/worksheets/sheet2.xml")
    assert correo.encode() not in fuera_de_la_constancia


def test_br_r17_07_ninguna_hoja_trae_nombres_del_export(r17_con_error: Path) -> None:
    export = openpyxl.load_workbook(EXPORT_CON_ERROR, read_only=True)
    filas = list(export.worksheets[0].iter_rows(values_only=True))
    export.close()
    columnas = [filas[0].index("Last Name"), filas[0].index("First Name")]
    nombres = {str(fila[i]) for fila in filas[1:] for i in columnas if fila[i]}
    assert nombres, "el export inventado trae nombres para comparar"
    textos = _textos(_libro(r17_con_error))
    assert not [nombre for nombre in nombres for texto in textos if nombre in texto]


def _estilo(celda: Any) -> tuple[Any, ...]:
    """Formato de una celda como texto, porque los estilos de openpyxl no se comparan entre sí con ==."""
    return tuple(repr(parte) for parte in (celda.number_format, celda.font, celda.fill, celda.border, celda.alignment,
                                           celda.protection))


# BR-R17-08: tabla de estudiantes como matriz (2026-12-14), del tamaño exacto de la carga.

def test_br_r17_08_la_tabla_es_una_matriz_con_una_fila_por_estudiante_y_una_columna_por_pi(r17_correcto: Path) -> None:
    hoja = _libro(r17_correcto)[HOJA]
    encabezados, filas = _matriz(hoja)
    assert encabezados == ["CÓDIGO DEL ESTUDIANTE", "PI 5.1", "PI 5.2", "PI 5.3"]
    assert filas == _tabla_esperada()
    # Lo que no debe pasar: un código repetido, las columnas SO y PROFESOR, filas de más con borde ni columnas sobrantes.
    codigos = [fila[0] for fila in filas]
    assert len(codigos) == len(set(codigos)) == 11
    _sin_so_ni_profesor(hoja)
    tabla = hoja.tables["Tabla26"]
    assert (tabla.ref, tabla.autoFilter.ref) == ("B42:E53", "B42:E53")
    assert [columna.name for columna in tabla.tableColumns] == encabezados
    assert list(hoja.tables) == ["Tabla26"] and tabla.tableStyleInfo.name == "TableStyleLight10"
    _vacio_fuera_de_la_matriz(hoja, "B42:E53", hasta=185)


def test_br_r17_08_la_matriz_conserva_el_formato_de_la_plantilla_con_encabezados_ajustados(
    r17_correcto: Path,
) -> None:
    hoja = _libro(r17_correcto)[HOJA]
    plantilla = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    assert hoja.row_dimensions[42].height == 30
    for columna in "BCDE":
        alineacion = hoja[f"{columna}42"].alignment
        assert alineacion.wrap_text and alineacion.vertical == "center" and alineacion.horizontal == "center"
    # Los bordes y la letra salen de B42 (código) y de F42 (cada PI) de la plantilla. Se comparan como texto porque los
    # estilos de openpyxl no se comparan entre sí con ==.
    assert repr(hoja["B42"].border) == repr(plantilla["B42"].border) and repr(hoja["C42"].border) == repr(plantilla["F42"].border)
    assert repr(hoja["B42"].font) == repr(plantilla["B42"].font) and repr(hoja["E42"].font) == repr(plantilla["F42"].font)
    for fila in range(43, 54):
        assert repr(hoja[f"B{fila}"].border) == repr(plantilla["B43"].border)
        for columna in "CDE":
            assert repr(hoja[f"{columna}{fila}"].border) == repr(plantilla["F43"].border)
            assert hoja[f"{columna}{fila}"].alignment.horizontal == "center"
    # No se tocan los anchos de las columnas.
    assert {c: hoja.column_dimensions[c].width for c in "BDEF"} == {c: plantilla.column_dimensions[c].width for c in "BDEF"}


def test_br_r17_08_con_el_export_con_error_la_tabla_trae_10_filas_sin_99000002(r17_con_error: Path) -> None:
    hoja = _libro(r17_con_error)[HOJA]
    encabezados, filas = _matriz(hoja)
    assert encabezados == ["CÓDIGO DEL ESTUDIANTE", "PI 5.1", "PI 5.2", "PI 5.3"]
    assert len(filas) == 10 and filas == _tabla_esperada(sin="99000002")
    assert "99000002" not in [fila[0] for fila in filas]
    _sin_so_ni_profesor(hoja)
    _vacio_fuera_de_la_matriz(hoja, "B42:E52", hasta=185)


def test_br_r17_08_la_matriz_trae_los_mismos_pares_de_v_tabla_maestra_pi(
    r17_con_error: Path, base_con_error: tuple[Any, dict[str, int]],
) -> None:
    base, _ids = base_con_error
    maestra = _consulta(
        base,
        'SELECT "PI", "CÓDIGO DEL ESTUDIANTE", "CALIFICACIÓN" FROM abet.v_tabla_maestra_pi '
        'WHERE "CÓDIGO DEL CURSO" = %s AND "SECCIÓN" = %s',
        ("450002", "410"),
    )
    encabezados, filas = _matriz(_libro(r17_con_error)[HOJA])
    pares = [(encabezado.removeprefix("PI "), fila[0], nivel) for fila in filas
             for encabezado, nivel in zip(encabezados[1:], fila[1:], strict=True)]
    assert len(maestra) == 30
    assert Counter(pares) == Counter(maestra)


def test_br_r17_08_142_estudiantes_llenan_la_tabla_hasta_la_fila_184(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["142"], tmp_path))[HOJA]
    _, filas = _matriz(hoja)
    assert len(filas) == 142 and all(fila[1] == 3 for fila in filas)
    assert (hoja["B43"].value, hoja["B184"].value) == ("99000501", "99000642")
    assert (hoja.tables["Tabla26"].ref, hoja.tables["Tabla26"].autoFilter.ref) == ("B42:C184", "B42:C184")
    _vacio_fuera_de_la_matriz(hoja, "B42:C184", hasta=190)


def test_br_r17_08_143_estudiantes_amplian_la_tabla_una_fila_hacia_abajo(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["143"], tmp_path))[HOJA]
    _, filas = _matriz(hoja)
    assert len(filas) == 143
    assert (hoja["B43"].value, hoja["B185"].value, hoja["B186"].value) == ("99000701", "99000843", None)
    assert (hoja.tables["Tabla26"].ref, hoja.tables["Tabla26"].autoFilter.ref) == ("B42:C185", "B42:C185")
    _vacio_fuera_de_la_matriz(hoja, "B42:C185", hasta=190)


def test_br_r17_08_cinco_pi_con_40_estudiantes_dan_40_filas_y_cinco_columnas_de_pi(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    ruta = _generar(base, ids["cinco_pi_40"], tmp_path)
    libro = _libro(ruta)
    hoja = libro[HOJA]
    # Con cinco PI, la tabla de la plantilla baja cuatro filas: el encabezado queda en la 46 y los estudiantes van hasta la 86.
    tabla = hoja.tables["Tabla26"]
    assert (tabla.ref, tabla.autoFilter.ref) == ("B46:G86", "B46:G86")
    encabezados, filas = _matriz(hoja)
    assert encabezados == ["CÓDIGO DEL ESTUDIANTE", *(f"PI {pi}" for pi in PIS_5)]
    assert filas == [(str(99001401 + i), *(1 + (i + j) % 4 for j in range(5))) for i in range(40)]
    assert [columna.name for columna in tabla.tableColumns] == encabezados
    _sin_so_ni_profesor(hoja)
    # La zona vieja de la tabla, hasta la fila 188, queda sin valor ni formato fuera de la matriz.
    _vacio_fuera_de_la_matriz(hoja, "B46:G86", hasta=190)
    assert hoja.row_dimensions[46].height == 30 and hoja["B86"].border.bottom.style == "thin"
    assert _estilo(hoja["B47"]) == _estilo(hoja["B86"]) and _estilo(hoja["C47"]) == _estilo(hoja["G86"])
    # El libro vuelve a guardarse y a abrirse sin error.
    libro.save(tmp_path / "otra_vez.xlsx")
    otra_vez = openpyxl.load_workbook(tmp_path / "otra_vez.xlsx")
    assert otra_vez[HOJA].tables["Tabla26"].ref == "B46:G86" and libro.sheetnames[-1] == "Constancia"
    assert _matriz(otra_vez[HOJA]) == (encabezados, filas)


def test_br_r17_08_un_pi_con_300_estudiantes_dan_300_filas_en_orden(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["un_pi_300"], tmp_path))[HOJA]
    assert (hoja.tables["Tabla26"].ref, hoja.tables["Tabla26"].autoFilter.ref) == ("B42:C342", "B42:C342")
    encabezados, filas = _matriz(hoja)
    assert encabezados == ["CÓDIGO DEL ESTUDIANTE", "PI 1.1"]
    assert filas == [(str(99001001 + i), 1 + i % 4) for i in range(300)]
    _vacio_fuera_de_la_matriz(hoja, "B42:C342", hasta=350)
    for fila in (185, 342):
        for columna in range(2, 4):
            assert _estilo(hoja.cell(fila, columna)) == _estilo(hoja.cell(43, columna)), (fila, columna)


def test_br_r17_08_mas_de_seis_pi_no_caben_y_el_r17_no_se_trunca(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    assert r17.TOPE_DE_PI == 6
    with pytest.raises(r17.SeccionSuperaPlantilla) as error:
        _generar(base, ids["siete_pi"], tmp_path)
    assert (error.value.mensaje, error.value.codigo_http) == (
        "La sección supera las filas de la plantilla del R-17.", 422)
    assert list(tmp_path.iterdir()) == []


def test_br_r17_08_seis_pi_con_40_estudiantes_amplian_bloques_frecuencias_y_dan_40_filas_hasta_la_columna_h(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    """BR-R17-08 (2026-12-07 y matriz del 2026-12-14). El 450002 de Ambiental mide seis PI (4.1 a 5.3) y el libro los trae completos."""
    base, ids = base_410
    ruta = _generar(base, ids["seis_pi"], tmp_path)
    libro = _libro(ruta)
    hoja = libro[HOJA]
    assert tuple(hoja[f"B{fila}"].value for fila in range(17, 23)) == PIS_6
    assert tuple(hoja[f"B{fila}"].value for fila in range(27, 33)) == PIS_6
    assert tuple(hoja[f"K{fila}"].value for fila in range(32, 38)) == PIS_6
    assert not any(hoja.row_dimensions[fila].hidden for fila in range(17, 23))
    assert {str(rango.sqref) for rango in hoja.conditional_formatting} == {"E27:F32", "M29"}
    # La tabla de la plantilla baja seis filas: el encabezado queda en la 48, los estudiantes van hasta la 88 y la
    # última columna es la H, que cabe bajo B38:I38.
    tabla = hoja.tables["Tabla26"]
    assert (tabla.ref, tabla.autoFilter.ref) == ("B48:H88", "B48:H88")
    encabezados, filas = _matriz(hoja)
    assert encabezados == ["CÓDIGO DEL ESTUDIANTE", *(f"PI {pi}" for pi in PIS_6)]
    assert filas == [(str(99001451 + i), *(1 + (i + j) % 4 for j in range(6))) for i in range(40)]
    _sin_so_ni_profesor(hoja)
    _vacio_fuera_de_la_matriz(hoja, "B48:H88", hasta=195)
    assert hoja.row_dimensions[48].height == 30
    # Los recuadros de causas y de acciones bajan seis filas y siguen alineados con las frecuencias, que acaban en la 37.
    assert str(hoja["B35"].value).startswith("PI 2.1:") and str(hoja["B40"].value).startswith("PI 2.1:")
    libro.save(tmp_path / "otra_vez.xlsx")
    assert openpyxl.load_workbook(tmp_path / "otra_vez.xlsx")[HOJA].tables["Tabla26"].ref == "B48:H88"
    assert libro.sheetnames[-1] == "Constancia"


@pytest.mark.skipif(shutil.which("soffice") is None, reason="LibreOffice no está instalado")
def test_br_r17_08_libreoffice_abre_y_convierte_un_libro_con_la_matriz(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    ruta = _generar(base, ids["cinco_pi_40"], tmp_path)
    salida = tmp_path / "convertido"
    comando = ["soffice", f"-env:UserInstallation={(tmp_path / 'perfil').as_uri()}", "--headless", "--convert-to",
               "xlsx", "--outdir", str(salida), str(ruta)]
    resultado = subprocess.run(comando, capture_output=True, text=True, timeout=180, check=False)
    assert resultado.returncode == 0, resultado.stderr
    convertido = openpyxl.load_workbook(salida / ruta.name)[HOJA]
    assert [convertido.cell(fila, 2).value for fila in (47, 86)] == ["99001401", "99001440"]
    assert [convertido.cell(46, columna).value for columna in range(2, 8)] == [
        "CÓDIGO DEL ESTUDIANTE", *(f"PI {pi}" for pi in PIS_5)]


def test_br_r17_08_un_plan_de_cuatro_pi_amplia_los_bloques_y_la_tabla(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    hoja = _libro(_generar(base, ids["cuatro_pi"], tmp_path))[HOJA]
    pis = ("2.1", "2.2", "7.1", "7.2")
    assert tuple(hoja[f"B{fila}"].value for fila in range(17, 21)) == pis
    assert tuple(hoja[f"B{fila}"].value for fila in range(25, 29)) == pis
    assert tuple(hoja[f"K{fila}"].value for fila in range(30, 34)) == pis
    assert {str(rango.sqref) for rango in hoja.conditional_formatting} == {"E25:F28", "M27"}
    # Un estudiante con cuatro PI: el encabezado en la fila 44, una fila de datos y las columnas B a F.
    assert hoja.tables["Tabla26"].ref == "B44:F45"
    assert _matriz(hoja) == (["CÓDIGO DEL ESTUDIANTE", *(f"PI {pi}" for pi in pis)], [("99000421", 3, 3, 3, 3)])
    _vacio_fuera_de_la_matriz(hoja, "B44:F45", hasta=190)


def _mediciones(*filas: tuple[str, str, int | None]) -> list[dict[str, Any]]:
    return [{"so_numero": int(pi[0]), "pi": pi, "estudiante": estudiante, "nivel_original": nivel}
            for pi, estudiante, nivel in filas]


def test_br_r17_08_matriz_ordena_por_primera_aparicion_deja_vacia_la_celda_sin_nivel_y_borra_la_tabla_vieja() -> None:
    hoja = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    # Los estudiantes van en el orden de su primera aparición: 99000012 abre la lista aunque 99000011 sea el menor.
    r17._matriz(hoja, _mediciones(
        ("2.1", "99000012", 4), ("2.1", "99000011", None), ("2.1", "99000013", 2),
        ("2.2", "99000011", 3), ("2.2", "99000012", 1), ("2.2", "99000013", None)))
    encabezados, filas = _matriz(hoja)
    assert encabezados == ["CÓDIGO DEL ESTUDIANTE", "PI 2.1", "PI 2.2"]
    assert filas == [("99000012", 4, 1), ("99000011", None, 3), ("99000013", 2, None)]
    assert (hoja.tables["Tabla26"].ref, hoja.tables["Tabla26"].autoFilter.ref) == ("B42:D45", "B42:D45")
    assert [columna.name for columna in hoja.tables["Tabla26"].tableColumns] == encabezados
    assert [columna.id for columna in hoja.tables["Tabla26"].tableColumns] == [1, 2, 3]
    assert hoja["C44"].value is None and hoja["C44"].has_style and hoja["C44"].data_type != "f"
    _sin_so_ni_profesor(hoja)
    _vacio_fuera_de_la_matriz(hoja, "B42:D45", hasta=184)
    # Una sola tabla en la hoja, y el libro sale y vuelve a abrirse con ella.
    libro = hoja.parent
    libro.save(io.BytesIO())
    assert list(hoja.tables) == ["Tabla26"]


def test_br_r17_08_matriz_con_un_codigo_hostil_lo_guarda_como_texto_y_sin_cargas_deja_solo_el_encabezado() -> None:
    hoja = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    r17._matriz(hoja, _mediciones(("1.1", "=1+1", 3)))
    assert hoja["B43"].data_type == "s" and hoja["B43"].value == "=1+1" and hoja["B43"].quotePrefix
    vacia = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    r17._matriz(vacia, [])
    assert _matriz(vacia) == (["CÓDIGO DEL ESTUDIANTE"], [])
    assert vacia.tables["Tabla26"].ref == "B42:B43"
    _sin_so_ni_profesor(vacia)
    _vacio_fuera_de_la_matriz(vacia, "B42:B43", hasta=184)


# BR-R17-09: hoja «Constancia».

def test_br_r17_09_la_hoja_constancia_muestra_la_carga_el_archivo_y_sus_cifras(
    r17_correcto: Path, base_410: tuple[Any, dict[str, int]],
) -> None:
    base, ids = base_410
    libro = _libro(r17_correcto)
    assert libro.sheetnames[-1] == "Constancia"
    hoja = libro["Constancia"]
    pares = _pares(hoja)
    assert pares["Carga"] == ids["correcta"] == _vista(base, ids["correcta"])[0][8]
    assert pares["Archivo"] == "sintetico_20262_450002_410.xlsx"
    assert pares["Hoja"] == "gc_SINTETICO_20262_450002_410_f"
    assert pares["Filas de datos / leídas / aceptadas / rechazadas"] == "11 / 11 / 11 / 0"
    assert pares[HUELLA] == HUELLA_CORRECTO
    assert (pares["Estado"], pares["Versión del programa"]) == ("PUBLICADA", "v0.0.0-prueba")
    assert pares["Conjunto de reglas"] == "R-2026-BORRADOR (BORRADOR)"
    assert pares["Parámetros pendientes"] == "TRATO_SIN_EVIDENCIA, CORTE_ROJO y CONVERSION_NIVEL_0_1"
    avisos_y_rechazos = (pares["Avisos"], pares["PUNTAJE_MAXIMO_DISTINTO en el PI 5.3"], pares["Rechazos de fila"])
    assert avisos_y_rechazos == (1, AVISO_5_3, 0)
    textos = [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None]
    assert "Subido por docente410@example.invalid" in textos and textos[-1] == FRASE_FINAL
    iniciada, terminada = _consulta(base, "SELECT iniciada_en, terminada_en FROM abet.carga WHERE carga_id = %s",
                                    (ids["correcta"],))[0]
    inicio, fin = (datetime.fromisoformat(pares[r]) for r in ("Inicio (hora de Lima)", "Fin (hora de Lima)"))
    assert (inicio, fin) == (iniciada, terminada) and fin > inicio
    assert pares["Inicio (hora de Lima)"].endswith("-05:00")


def test_br_r17_09_spec003_la_constancia_de_un_export_de_texto_dice_sin_hoja(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    pares = _pares(_libro(_generar(base, ids["texto"], tmp_path))["Constancia"])
    assert pares["Hoja"] == "Sin hoja (export de texto)"
    assert pares["Archivo"] == "gc_SINTETICO_20262_450020_307_fullgc_2026-11-04.csv"
    # Lo que no debe pasar: el texto de presentación no se guarda en la base.
    assert _consulta(base, "SELECT ao.hoja FROM abet.archivo_origen ao JOIN abet.carga c USING (archivo_id) "
                           "WHERE c.carga_id = %s", (ids["texto"],)) == [(None,)]


def test_br_r17_09_con_el_export_con_error_la_constancia_trae_el_rechazo_de_la_fila_3(r17_con_error: Path) -> None:
    pares = _pares(_libro(r17_con_error)["Constancia"])
    assert pares["Archivo"] == "export_inventado_410_con_error.xlsx" and pares[HUELLA] == HUELLA_CON_ERROR
    assert pares["Filas de datos / leídas / aceptadas / rechazadas"] == "11 / 11 / 10 / 1"
    assert pares["Rechazos de fila"] == 1
    assert pares["Fila 3, PI 5.2, NIVEL_FUERA_DE_ESCALA, RECHAZA_FILA"] == (
        "Fila 3, PI 5.2, nivel fuera de la escala 1 a 4. La fila completa queda fuera, también de 5.1 y 5.3.")
    assert pares["PUNTAJE_MAXIMO_DISTINTO en el PI 5.3"] == AVISO_5_3


def test_br_r17_09_la_fila_del_rechazo_no_muestra_el_valor_leido(r17_con_error: Path) -> None:
    hoja = _libro(r17_con_error)["Constancia"]
    fila = next(f for f in hoja.iter_rows() if f[0].value == "Fila 3, PI 5.2, NIVEL_FUERA_DE_ESCALA, RECHAZA_FILA")
    ocupadas = [celda.value for celda in fila if celda.value is not None]
    assert len(ocupadas) == 2
    # El 5 leído en la celda no aparece suelto, solo dentro de los códigos de PI y de la escala 1 a 4.
    assert not [texto for texto in ocupadas if re.search(r"(?<![\d.])5(?![\d.])", str(texto))]


def test_br_r17_09_la_hoja_constancia_dice_lo_mismo_que_la_constancia_en_json(
    r17_con_error: Path, base_con_error: tuple[Any, dict[str, int]],
) -> None:
    base, ids = base_con_error
    with psycopg.connect(base.conexion_app) as conexion:
        cuerpo = constancia.armar(conexion, ids["con_error"])
    pares = _pares(_libro(r17_con_error)["Constancia"])
    assert (pares["Carga"], pares["Archivo"], pares["Hoja"], pares[HUELLA], pares["Estado"]) == (
        cuerpo["carga_id"], cuerpo["nombre_archivo"], cuerpo["hoja"], cuerpo["sha256"], cuerpo["estado"])
    cuentas = " / ".join(str(cuerpo[c])
                         for c in ("filas_de_datos", "filas_leidas", "filas_aceptadas", "filas_rechazadas"))
    assert pares["Filas de datos / leídas / aceptadas / rechazadas"] == cuentas
    assert (pares["Inicio (hora de Lima)"], pares["Fin (hora de Lima)"]) == (
        cuerpo["iniciada_en"], cuerpo["terminada_en"])
    assert pares["Conjunto de reglas"] == f"{cuerpo['conjunto_reglas']} ({cuerpo['conjunto_reglas_estado']})"
    mensajes = {mensaje for clave, mensaje in pares.items()
                if isinstance(clave, str) and clave.startswith(("Fila ", "PUNTAJE"))}
    assert mensajes == {elemento["mensaje"] for elemento in cuerpo["rechazos"] + cuerpo["avisos"]}


# BR-R17-11: Descripción del instrumento desde la base (spec 005, US-51).

DESCRIPCION_5_1 = "Texto de prueba. Informe del trabajo integrador con el diagnóstico ambiental del caso."
FORMULA_5_2 = "=SUMA(1;2)"


@pytest.fixture(scope="module")
def r17_con_descripciones(base_desechable: ModuleType, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """R-17 de la 410 con una descripción en 5.1, un texto que parece fórmula en 5.2 y ninguna en 5.3."""
    with base_desechable.abierta(datos_2026_2=False, despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as base:
        with psycopg.connect(base.conexion) as conexion:
            carga_id = CARGAS.preparar_410(conexion)
            for pi, texto in (("5.1", DESCRIPCION_5_1), ("5.2", FORMULA_5_2)):
                conexion.execute(
                    "UPDATE abet.plan_medicion pm SET descripcion_instrumento = %s FROM abet.pi p, abet.asignatura a, "
                    "abet.periodo pe WHERE p.pi_id = pm.pi_id AND a.asignatura_id = pm.asignatura_id "
                    "AND pe.periodo_id = pm.periodo_id AND p.codigo = %s AND a.codigo = '450002' AND pe.codigo = '2026-2'",
                    (texto, pi))
            CARGAS.declarar(conexion, carga_id)
        return _generar(base, carga_id, tmp_path_factory.mktemp("r17_descripciones"))


def test_br_r17_11_g17_trae_la_descripcion_del_pi_5_1_desde_la_base(r17_con_descripciones: Path) -> None:
    hoja = _libro(r17_con_descripciones)[HOJA]
    assert hoja["G17"].value == DESCRIPCION_5_1
    assert hoja["E17"].value == "Trabajo Integrador"


def test_br_r17_11_un_pi_sin_descripcion_deja_su_celda_vacia_junto_a_otro_que_la_tiene(
    r17_con_descripciones: Path,
) -> None:
    hoja = _libro(r17_con_descripciones)[HOJA]
    assert hoja["G19"].value is None
    assert [hoja[f"{columna}19"].value for columna in "HI"] == [None, None]


def test_br_r17_11_una_descripcion_que_parece_formula_queda_como_cadena(r17_con_descripciones: Path) -> None:
    hoja = _libro(r17_con_descripciones)[HOJA]
    assert hoja["G18"].value == FORMULA_5_2
    assert hoja["G18"].data_type == "s"
    assert not [nombre for nombre, datos in _partes(r17_con_descripciones).items() if b"<f>" in datos]


# BR-R17-12 y BR-R17-04: R-17 solo con la declaración vigente completa, con los recuadros desde ella (spec 005,
# US-49 y US-50, T033).

PENDIENTE = "Complete la causa y la acción de cada indicador en la página de la carga antes de descargar el R-17."
TEXTOS_415 = {
    "5.1": ("La entrega coincidió con la semana de parciales.", "Mover la entrega a la semana 10."),
    "5.2": ("=SUMA(1;2)", "Publicar la rúbrica en la semana 8."),
    "5.3": ("El trabajo en equipo se evaluó solo al final.", "Revisar el trabajo en equipo en dos avances."),
}


class _CursorQueAnota(psycopg.Cursor):
    """Cursor que anota cada sentencia de la conexión, para ver la transacción con que lee r17.generar()."""

    anotadas: list[str] = []

    def execute(self, query: Any, params: Any = None, **opciones: Any) -> Any:  # type: ignore[override]
        _CursorQueAnota.anotadas.append(str(query).strip())
        return super().execute(query, params, **opciones)


@pytest.fixture(scope="module")
def base_pendiente(base_desechable: ModuleType) -> Iterator[tuple[Any, dict[str, int]]]:
    """Base con cargas PUBLICADAS en cada estado de la declaración: sin nada, con borrador, incompleta y completa."""
    with base_desechable.abierta(datos_2026_2=False, despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as base:
        with psycopg.connect(base.conexion) as conexion:
            ids = {"sin_nada": CARGAS.preparar_410(conexion)}

            def publicar(numero: str, niveles: tuple[int | None, ...], desde: int) -> int:
                return CARGAS.publicar(
                    conexion, asignatura="450002", numero=numero, pis=list(PIS_410),
                    nombre_archivo=f"export_450002_{numero}.xlsx", hoja=f"gc_SINTETICO_20262_450002_{numero}_f",
                    filas=CARGAS.filas_inventadas(3, desde=desde, niveles=niveles))

            ids["solo_borrador"] = publicar("411", (2, 2, 2), 99000951)
            conexion.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) "
                             "SELECT carga_id, 1, subida_por FROM abet.carga WHERE carga_id = %s",
                             (ids["solo_borrador"],))
            conexion.execute("INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion) "
                             "SELECT carga_id, pi_id, 'Una causa inventada.', 'Una acción inventada.' "
                             "FROM abet.carga_columna WHERE carga_id = %s", (ids["solo_borrador"],))
            ids["incompleta"] = publicar("412", (2, 2, 2), 99000961)
            CARGAS.declarar(conexion, ids["incompleta"], pis=["5.1", "5.2"])
            ids["vigente_incompleta"] = publicar("413", (2, 2, 2), 99000971)
            CARGAS.declarar(conexion, ids["vigente_incompleta"])
            CARGAS.declarar(conexion, ids["vigente_incompleta"], pis=["5.1"])
            ids["completa"] = publicar("415", (2, 2, 2), 99000981)
            CARGAS.declarar(conexion, ids["completa"], TEXTOS_415)
            # J-40. La foto de 5.3 dice VERDE y BUENA_PRACTICA aunque la vista lo dé hoy en ROJO, como tras bajar la meta.
            conexion.execute(
                "UPDATE abet.mejora_declaracion_pi d SET tipo = 'BUENA_PRACTICA', semaforo = 'VERDE' "
                "FROM abet.carga_columna cc WHERE cc.carga_id = d.carga_id AND cc.pi_id = d.pi_id "
                "AND d.carga_id = %s AND cc.pi_codigo = '5.3'", (ids["completa"],))
            ids["sin_notas_en_5_3"] = publicar("416", (3, 3, None), 99000991)
            CARGAS.declarar(conexion, ids["sin_notas_en_5_3"])
            ids["sin_calificados"] = CARGAS.publicar(
                conexion, asignatura="450020", numero="308", pis=["1.1"], nombre_archivo="export_450020_308.xlsx",
                hoja="gc_SINTETICO_20262_450020_308_f", filas=CARGAS.filas_inventadas(2, desde=99000471, niveles=(None,)))
            CARGAS.declarar(conexion, ids["sin_calificados"])
        yield base, ids


@pytest.mark.parametrize("caso", ["sin_nada", "solo_borrador", "incompleta", "vigente_incompleta"])
def test_br_r17_12_sin_la_declaracion_vigente_completa_no_hay_r17_ni_archivo(
    base_pendiente: tuple[Any, dict[str, int]], tmp_path: Path, caso: str,
) -> None:
    base, ids = base_pendiente
    with pytest.raises(r17.DeclaracionPendiente) as error:
        _generar(base, ids[caso], tmp_path)
    assert isinstance(error.value, r17.R17NoDisponible)
    assert (error.value.mensaje, error.value.codigo_http) == (PENDIENTE, 409)
    assert list(tmp_path.iterdir()) == []


def test_br_r17_12_una_base_anterior_a_v1_15_da_el_409_de_la_declaracion_y_no_un_500(
    base_desechable: ModuleType, tmp_path: Path,
) -> None:
    """Sin abet.mejora_declaracion la carga no puede tener declaración: DeclaracionPendiente, no UndefinedTable."""
    with base_desechable.abierta(hasta=(1, 14), datos_2026_2=False,
                                 despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as anterior:
        with psycopg.connect(anterior.conexion) as conexion:
            carga_id = CARGAS.preparar_410(conexion)
            assert conexion.execute("SELECT to_regclass('abet.mejora_declaracion')").fetchone() == (None,)
        with pytest.raises(r17.DeclaracionPendiente) as error:
            _generar(anterior, carga_id, tmp_path)
    assert (error.value.mensaje, error.value.codigo_http) == (PENDIENTE, 409)
    assert list(tmp_path.iterdir()) == []


def test_br_r17_12_una_carga_rechazada_sin_declaracion_da_el_409_de_no_publicada(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    assert _consulta(base, "SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = %s", (ids["sin_5_2"],)) == [(0,)]
    with pytest.raises(r17.CargaNoPublicada):
        _generar(base, ids["sin_5_2"], tmp_path)


def test_br_r17_12_una_carga_sin_ningun_pi_calificado_sale_con_la_declaracion_sin_filas(
    base_pendiente: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_pendiente
    assert _consulta(base, "SELECT count(*) FROM abet.mejora_declaracion_pi WHERE carga_id = %s",
                     (ids["sin_calificados"],)) == [(0,)]
    hoja = _libro(_generar(base, ids["sin_calificados"], tmp_path))[HOJA]
    assert (hoja["B29"].value, hoja["B34"].value) == ("PI 1.1: Sin calificaciones en esta carga.",) * 2


def test_br_r17_04_los_recuadros_traen_un_parrafo_por_pi_con_el_tipo_de_la_foto(
    base_pendiente: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_pendiente
    hoja = _libro(_generar(base, ids["completa"], tmp_path))[HOJA]
    assert hoja["B29"].value.split("\n\n") == [
        "PI 5.1: Oportunidad de mejora\nLa entrega coincidió con la semana de parciales.",
        "PI 5.2: Oportunidad de mejora\n=SUMA(1;2)",
        "PI 5.3: Buena práctica\nEl trabajo en equipo se evaluó solo al final.",
    ]
    assert hoja["B34"].value.split("\n\n") == [
        "PI 5.1: Oportunidad de mejora\nMover la entrega a la semana 10.",
        "PI 5.2: Oportunidad de mejora\nPublicar la rúbrica en la semana 8.",
        "PI 5.3: Buena práctica\nRevisar el trabajo en equipo en dos avances.",
    ]
    # Las cifras siguen saliendo de la vista, que da 5.3 en 0 %, y el prefijo no las repite (J-40).
    assert hoja["E26"].value == 0 and hoja["H26"].value == NO_LOGRADO
    for celda in ("B29", "B34"):
        assert hoja[celda].data_type == "s"
        alineacion = hoja[celda].alignment
        assert (alineacion.wrap_text, alineacion.vertical, alineacion.horizontal) == (True, "top", "left")
    assert hoja.row_dimensions[31].height == r17.alto_de_fila_final(r17.lineas_del_recuadro(hoja["B29"].value))
    assert hoja.row_dimensions[36].height == r17.alto_de_fila_final(r17.lineas_del_recuadro(hoja["B34"].value))


def test_br_r17_04_un_pi_sin_calificaciones_se_nombra_sin_analisis(
    base_pendiente: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_pendiente
    hoja = _libro(_generar(base, ids["sin_notas_en_5_3"], tmp_path))[HOJA]
    for celda in ("B29", "B34"):
        assert hoja[celda].value.split("\n\n")[-1] == "PI 5.3: Sin calificaciones en esta carga."
        assert "del PI 5.3" not in hoja[celda].value


def test_br_r17_04_ninguna_celda_del_libro_es_una_formula_aunque_el_profesor_escriba_una(
    base_pendiente: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_pendiente
    ruta = _generar(base, ids["completa"], tmp_path)
    libro = _libro(ruta)
    assert not [celda.coordinate for hoja in libro.worksheets for fila in hoja.iter_rows() for celda in fila
                if celda.data_type == "f"]
    assert not [nombre for nombre, datos in _partes(ruta).items() if b"<f>" in datos]


def test_br_r17_12_generar_lee_en_una_sola_transaccion_read_only_y_repeatable_read(
    base_pendiente: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_pendiente
    _CursorQueAnota.anotadas = []
    with psycopg.connect(base.conexion_app, cursor_factory=_CursorQueAnota) as conexion:
        r17.generar(conexion, ids["completa"], tmp_path)
        assert conexion.info.transaction_status == psycopg.pq.TransactionStatus.IDLE
    anotadas = _CursorQueAnota.anotadas
    assert anotadas[0] == "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
    assert any("abet.mejora_declaracion" in sentencia for sentencia in anotadas[1:])


def _ocultas(hoja: Worksheet, filas: tuple[int, ...]) -> list[int]:
    return [fila for fila in filas if hoja.row_dimensions[fila].hidden]


def test_br_r17_02_con_un_solo_pi_se_ocultan_las_filas_de_pi_que_sobran_del_bloque_i(
    base_pendiente: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_pendiente
    hoja = _libro(_generar(base, ids["sin_calificados"], tmp_path))[HOJA]
    assert hoja["B17"].value == "1.1" and hoja["B24"].value == "1.1"
    # Desde el 2026-12-07 solo se ocultan las del bloque I: las filas 25 y 26 llevan el conteo de K25:M26.
    assert _ocultas(hoja, (17, 18, 19, 24, 25, 26)) == [18, 19]
    # No se borran filas ni se ocultan las de las frecuencias, que comparten filas con el recuadro A.
    assert _ocultas(hoja, (29, 30, 31, 34, 35, 36)) == []
    assert hoja["B18"].value is None and hoja["B25"].value is None


def test_br_r17_02_con_tres_pi_ninguna_fila_de_los_bloques_queda_oculta(r17_correcto: Path) -> None:
    hoja = _libro(r17_correcto)[HOJA]
    assert _ocultas(hoja, (17, 18, 19, 24, 25, 26)) == []
    assert _ocultas(hoja, (29, 30, 31, 34, 35, 36)) == []


def _libro_inventado(cantidad_de_pi: int, mediciones: int, *, descripcion_pi: str | None = None,
                     descripcion_instrumento: str | dict[str, str | None] | None = None) -> openpyxl.Workbook:
    """Un R-17 armado con r17._libro() y datos inventados, sin base: los PI 5.1 en adelante y niveles de 1 a 4.

    Sin descripcion_pi, cada PI se describe como «PI 5.1 inventado». Sin descripcion_instrumento, G queda vacía, un texto
    va a todos los PI y un diccionario da el de cada PI por su código.
    """
    pis = [f"5.{i + 1}" for i in range(cantidad_de_pi)]
    medidas = [{"so_numero": 5, "pi": pis[k % cantidad_de_pi], "estudiante": str(99000000 + k),
                "nivel_original": 1 + k % 4} for k in range(mediciones)]
    filas = []
    for pi in pis:
        niveles = [m["nivel_original"] for m in medidas if m["pi"] == pi]
        cuenta = [niveles.count(nivel) for nivel in (1, 2, 3, 4)]
        logro = Decimal(100 * (cuenta[2] + cuenta[3])) / len(niveles)
        filas.append({"periodo": "2026-2", "codigo_asignatura": "450002", "asignatura": "Asignatura Inventada",
                      "seccion": "410", "carga_id": 1, "provisional": False, "so": 5, "pi": pi,
                      "n_nivel_1": cuenta[0], "n_nivel_2": cuenta[1], "n_nivel_3": cuenta[2], "n_nivel_4": cuenta[3],
                      "n_esperado_o_superior": cuenta[2] + cuenta[3], "n_sin_evidencia": 0, "n_total": len(niveles),
                      "pct_logro_sobre_calificados": logro, "pct_logro_sobre_total_con_sin_evidencia": logro,
                      "meta_logro_pct": Decimal("70.00")})
    instrumentos = (descripcion_instrumento if isinstance(descripcion_instrumento, dict)
                    else dict.fromkeys(pis, descripcion_instrumento))
    plan = {pi: {"codigo": pi, "descripcion": descripcion_pi or f"PI {pi} inventado", "instrumento": "Examen",
                 "descripcion_instrumento": instrumentos.get(pi)} for pi in pis}
    cuerpo = {"carga_id": 1, "seccion": {"numero": "410", "asignatura": "Asignatura Inventada", "periodo": "2026-2"},
              "nombre_archivo": "export.xlsx", "hoja": "Hoja1", "filas_de_datos": mediciones,
              "filas_leidas": mediciones, "filas_aceptadas": mediciones, "filas_rechazadas": 0, "sha256": "ab" * 32,
              "estado": "PUBLICADA", "programa_version": "0.4.1", "conjunto_reglas": "R-2026-BORRADOR",
              "conjunto_reglas_estado": "BORRADOR", "parametros_pendientes": [],
              "columnas": [{"pi": pi, "puntaje_maximo_declarado": Decimal("4.0")} for pi in pis],
              "iniciada_en": "2026-12-07 10:00", "terminada_en": "2026-12-07 10:01",
              "subida_por": "profesor@example.com", "avisos": [], "rechazos": []}
    recuadros = r17.componer_recuadros([(pi, "OPORTUNIDAD_MEJORA", "causa", "acción") for pi in pis])
    return r17._libro(filas, plan, medidas, cuerpo, False, "Ingeniería Ambiental", recuadros, None)


def test_la_constancia_centra_sus_celdas_y_los_recuadros_conservan_su_alineacion(tmp_path: Path) -> None:
    ruta = tmp_path / "r17.xlsx"
    _libro_inventado(3, 12).save(ruta)
    libro = _libro(ruta)
    hoja = libro["Constancia"]
    assert hoja["A1"].value == "Constancia de la carga"
    assert "A1:B1" in hoja.merged_cells
    assert _pares(hoja)[HUELLA] == "ab" * 32
    for fila in hoja.iter_rows():
        for celda in fila:
            if celda.value is not None:
                alineacion = celda.alignment
                assert (alineacion.horizontal, alineacion.vertical, alineacion.wrap_text) == (
                    "center", "center", True,
                ), celda.coordinate
    for referencia in ("B29", "B34"):
        alineacion = libro[HOJA][referencia].alignment
        assert (alineacion.horizontal, alineacion.vertical, alineacion.wrap_text) == ("left", "top", True), referencia


@pytest.mark.parametrize("mediciones", [40, 300])
@pytest.mark.parametrize("cantidad_de_pi", [1, 2, 3])
def test_br_r17_02_ninguna_fila_oculta_lleva_valores_en_k_a_q_y_el_conteo_se_ve(
    cantidad_de_pi: int, mediciones: int, tmp_path: Path,
) -> None:
    ruta = tmp_path / "r17.xlsx"
    _libro_inventado(cantidad_de_pi, mediciones).save(ruta)
    hoja = _libro(ruta)[HOJA]
    ocultas = sorted(fila for fila, datos in hoja.row_dimensions.items() if datos.hidden)
    assert not [fila for fila in ocultas if any(hoja.cell(fila, columna).value is not None for columna in range(11, 18))]
    # El conteo de frecuencias, K24:M26, se ve entero con su rótulo y su valor.
    assert hoja["K25"].value == "Número de alumnos que obtuvieron 3 y 4"
    assert hoja["K26"].value == "Porcentaje de cumplimiento del PI"
    assert hoja["M25"].value == mediciones // 2 and hoja["M26"].value == 0.5
    assert _ocultas(hoja, (24, 25, 26)) == []
    for fila in range(24, 24 + cantidad_de_pi):
        for columna in "BCEGH":
            celda = hoja[f"{columna}{fila}"]
            assert (celda.alignment.horizontal, celda.alignment.vertical) == ("center", "center"), celda.coordinate
            assert celda.border.bottom.style == "thin", celda.coordinate
    for fila in hoja.iter_rows(min_row=24 + cantidad_de_pi, max_row=26, min_col=2, max_col=9):
        for celda in fila:
            assert celda.value is None
            assert all(getattr(celda.border, lado) is None or getattr(celda.border, lado).style is None
                       for lado in ("top", "bottom", "left", "right")), celda.coordinate
    for referencia in ("C17", "E17", "B42", "C43"):
        alineacion = hoja[referencia].alignment
        assert (alineacion.horizontal, alineacion.vertical) == ("center", "center"), referencia
    assert hoja["B23"].alignment.wrap_text and hoja.row_dimensions[23].height >= 30
    assert hoja["B29"].value.startswith("PI 5.1: Oportunidad de mejora\n")
    # Lo que no debe pasar: las filas de PI sin uso del bloque I siguen ocultas, y nada más.
    assert ocultas == [17 + i for i in range(cantidad_de_pi, 3)]


# Textos inventados del largo máximo que admite la base, varchar(300) en abet.pi.descripcion y varchar(400) en
# abet.plan_medicion.descripcion_instrumento (BR-R17-11).
PI_MAS_LARGO = ("Texto de prueba del indicador con palabras de largo común. " * 6)[:300].rstrip()
INSTRUMENTO_MAS_LARGO = ("Texto de prueba del instrumento con palabras de largo común. " * 7)[:400].rstrip()
# Altos calculados a mano con las medidas de la plantilla, sin alto_de_fila_del_bloque_i(). C17:D17 mide 46 caracteres de
# 11 puntos, que con letra de 10 son 50,6, y el 90 % deja 45 por línea, así que los 300 caracteres del PI ocupan 7 líneas
# de 15 × 10/11 puntos. G17:I17 mide 64, que con letra de 9 son 78,2, y el 90 % deja 70 por línea, así que los 400 del
# instrumento ocupan 6 líneas de 15 × 9/11 puntos. Cada alto suma 4 puntos de margen.
ALTO_CON_EL_PI_MAS_LARGO = 7 * 15 * 10 / 11 + 4  # 99,45 puntos
ALTO_CON_EL_INSTRUMENTO_MAS_LARGO = 6 * 15 * 9 / 11 + 4  # 77,64 puntos


def _letra(celda: Any) -> tuple[Any, ...]:
    """Nombre, tamaño, negrita, cursiva y color de la letra de una celda."""
    letra = celda.font
    return (letra.name, letra.sz, letra.b, letra.i, getattr(letra.color, "theme", None),
            getattr(letra.color, "tint", None))


@pytest.mark.parametrize("cantidad_de_pi", [1, 3, 6])
@pytest.mark.parametrize(("descripcion_pi", "esperado"),
                         [(PI_MAS_LARGO, ALTO_CON_EL_PI_MAS_LARGO), (None, ALTO_CON_EL_INSTRUMENTO_MAS_LARGO)],
                         ids=["pi_e_instrumento_largos", "solo_el_instrumento_largo"])
def test_br_r17_11_cada_descripcion_del_instrumento_ajusta_su_texto_como_g17_y_su_fila_la_muestra_entera(
    cantidad_de_pi: int, descripcion_pi: str | None, esperado: float, tmp_path: Path,
) -> None:
    _libro_inventado(cantidad_de_pi, 40, descripcion_pi=descripcion_pi,
                     descripcion_instrumento=INSTRUMENTO_MAS_LARGO).save(tmp_path / "largo.xlsx")
    _libro_inventado(cantidad_de_pi, 40).save(tmp_path / "corto.xlsx")
    hoja, corta = _libro(tmp_path / "largo.xlsx")[HOJA], _libro(tmp_path / "corto.xlsx")[HOJA]
    plantilla = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    modelo = plantilla["G17"]
    # Los textos de prueba no caben en el alto de la plantilla, así que la fila tiene que crecer. Con el PI corto, el alto
    # lo pone solo la descripción del instrumento, que es la que salía cortada en la 0.6.0.
    assert esperado > max(plantilla.row_dimensions[fila].height for fila in (17, 18, 19))
    filas_de_pi = range(17, 17 + cantidad_de_pi)
    for fila in filas_de_pi:
        celda = hoja[f"G{fila}"]
        assert celda.value == INSTRUMENTO_MAS_LARGO
        # Hasta la 0.6.0 solo G17 ajustaba el texto, y de G18 en adelante la descripción salía en una línea, cortada.
        assert celda.alignment.wrap_text is True
        assert (celda.alignment.horizontal, celda.alignment.vertical) == ("center", "center")
        assert _letra(celda) == _letra(modelo)
        # Premisa y no parte del arreglo: la plantilla ya ajusta el texto en C, así que el PI solo necesita el alto.
        assert hoja[f"C{fila}"].alignment.wrap_text is True
        assert hoja.row_dimensions[fila].height == pytest.approx(esperado)
    # Lo que no debe pasar: fuera de las filas de PI del bloque I, ni la fila que lo separa del bloque II ni las del
    # bloque II cambian de alto.
    otras = [fila for fila in range(1, max(hoja.max_row, corta.max_row) + 1) if fila not in filas_de_pi]
    assert [hoja.row_dimensions[fila].height for fila in otras] == [corta.row_dimensions[fila].height for fila in otras]


def test_br_r17_11_el_alto_de_una_fila_del_bloque_i_sale_de_las_medidas_de_la_plantilla_y_no_pasa_de_409() -> None:
    plantilla = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    ancho = {columna: plantilla.column_dimensions[columna].width for columna in "CDGHI"}
    # El ancho de C17:D17 y de G17:I17, hacia abajo, y la letra de C17 y de G17 salen de la plantilla.
    assert r17.MEDIDAS_DEL_BLOQUE_I == ((int(ancho["C"] + ancho["D"]), plantilla["C17"].font.sz),
                                        (int(ancho["G"] + ancho["H"] + ancho["I"]), plantilla["G17"].font.sz))
    # Cada texto cuenta por sí mismo, el del PI en C:D y el del instrumento en G:I, y la fila toma el mayor.
    assert r17.alto_de_fila_del_bloque_i(PI_MAS_LARGO, None) == pytest.approx(ALTO_CON_EL_PI_MAS_LARGO)
    assert r17.alto_de_fila_del_bloque_i(None, INSTRUMENTO_MAS_LARGO) == pytest.approx(ALTO_CON_EL_INSTRUMENTO_MAS_LARGO)
    assert r17.alto_de_fila_del_bloque_i(PI_MAS_LARGO, INSTRUMENTO_MAS_LARGO) == pytest.approx(ALTO_CON_EL_PI_MAS_LARGO)
    assert r17.alto_de_fila_del_bloque_i(None, None) == 0.0
    # Lo que no debe pasar: ni un texto que la base no admite lleva la fila más allá del tope de Excel.
    assert r17.alto_de_fila_del_bloque_i("x" * 5000, "x" * 5000) == 409.0


def test_br_r17_11_cada_fila_del_bloque_i_toma_el_alto_y_el_estilo_de_sus_propios_textos(tmp_path: Path) -> None:
    ruta = tmp_path / "r17.xlsx"
    _libro_inventado(3, 40, descripcion_instrumento={"5.1": "Texto de prueba corto.", "5.2": INSTRUMENTO_MAS_LARGO,
                                                     "5.3": None}).save(ruta)
    hoja = _libro(ruta)[HOJA]
    plantilla = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    # Solo crece la fila de 5.2, cuya descripción del instrumento no cabe. Lo que no debe pasar: que su alto llegue a la
    # fila de 5.1, que cabe, o a la de 5.3, que no tiene descripción.
    assert [hoja.row_dimensions[fila].height for fila in (17, 18, 19)] == pytest.approx(
        [plantilla.row_dimensions[17].height, ALTO_CON_EL_INSTRUMENTO_MAS_LARGO, plantilla.row_dimensions[19].height])
    # G19 queda vacía, pero con la letra y el ajuste de G17, como las demás G del bloque I.
    assert hoja["G19"].value is None
    for fila in (17, 18, 19):
        assert hoja[f"G{fila}"].alignment.wrap_text is True
        assert _letra(hoja[f"G{fila}"]) == _letra(plantilla["G17"])


def test_br_r17_11_con_textos_que_caben_ninguna_fila_cambia_de_alto(tmp_path: Path) -> None:
    ruta = tmp_path / "r17.xlsx"
    _libro_inventado(6, 40, descripcion_instrumento="Texto de prueba corto.").save(ruta)
    hoja = _libro(ruta)[HOJA]
    plantilla = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    alto = {fila: plantilla.row_dimensions[fila].height for fila in (17, 18, 19, 24, 25, 26)}
    # Lo que no debe pasar: una descripción que cabe no agranda su fila. Las filas 20 a 22 copian el alto de la 19, y el
    # bloque II, desplazado tres filas por los PI 5.4 a 5.6, conserva el suyo.
    assert [hoja.row_dimensions[fila].height for fila in range(17, 23)] == [alto[17], alto[18]] + [alto[19]] * 4
    # La fila 31 lleva el encabezado de la tabla ampliada, que crece para mostrarlo entero (spec 020, FR-108).
    assert [hoja.row_dimensions[fila].height for fila in (27, 28, 29, 30, 32)] == [alto[24], alto[25]] + [alto[26]] * 3
    assert hoja.row_dimensions[31].height >= 4 * 15
    assert all(hoja[f"G{fila}"].alignment.wrap_text for fila in range(17, 23))


def test_br_r17_04_los_bloques_se_separan_con_una_linea_vacia_y_un_solo_pi_no_la_lleva() -> None:
    a, b = r17.componer_recuadros([("5.1", "OPORTUNIDAD_MEJORA", "c1", "a1"), ("5.2", None, "", ""),
                                   ("5.3", "BUENA_PRACTICA", "c3", "a3")])
    assert a == "PI 5.1: Oportunidad de mejora\nc1\n\nPI 5.2: Sin calificaciones en esta carga.\n\nPI 5.3: Buena práctica\nc3"
    assert b == a.replace("c1", "a1").replace("c3", "a3")
    assert r17.componer_recuadros([("6.1", "OPORTUNIDAD_MEJORA", "=x", "y")]) == (
        "PI 6.1: Oportunidad de mejora\n=x", "PI 6.1: Oportunidad de mejora\ny")
    assert "\n\n" not in r17.componer_recuadros([("6.1", None, "", "")])[0]
    with pytest.raises(ValueError):
        r17.componer_recuadros([("6.1", "OTRO", "c", "a")])


# BR-R17-14: los profesores de la sección en D10 (spec 010, US-97 y US-98).

PROFESORES = r17.profesores_de_d10


@pytest.mark.parametrize(("nombre", "clave"), [
    ("Ángel", "angel"), ("ÁNGEL", "angel"), ("Ñandú", "nandu"), ("Müller", "muller"), ("Beto", "beto"),
    ("A\u0301ngel", "angel"), ("Ça va", "ca va"), ("", ""),
])
def test_br_r17_14_la_clave_de_orden_quita_las_tildes_y_las_mayusculas(nombre: str, clave: str) -> None:
    assert r17.clave_de_orden(nombre) == clave


def test_br_r17_14_los_profesores_salen_en_orden_alfabetico_sin_tildes_ni_mayusculas_y_separados_por_coma() -> None:
    assert PROFESORES([(3, "Profesor Inventado Beto"), (1, "Profesor Inventado Ángel"),
                       (2, "profesor Inventado Carlos")]) == (
        "Profesor Inventado Ángel, Profesor Inventado Beto, profesor Inventado Carlos")
    # Sin la clave, el orden de bytes pondría «Ángel» al final, y con la tilde sola «Zeta» iría antes que «Ángel».
    assert PROFESORES([(1, "Zeta"), (2, "Ángel"), (3, "ángela")]) == "Ángel, ángela, Zeta"
    assert sorted(["Zeta", "Ángel"]) == ["Zeta", "Ángel"]


def test_br_r17_14_dos_profesores_homonimos_salen_los_dos_en_el_orden_de_su_usuario_id() -> None:
    assert PROFESORES([(9, "Profesor Inventado Uno"), (4, "Profesor Inventado Uno"), (7, "Profesor Inventado Cero")]) == (
        "Profesor Inventado Cero, Profesor Inventado Uno, Profesor Inventado Uno")
    # El orden no depende del de entrada.
    assert PROFESORES([(4, "A"), (9, "A")]) == PROFESORES([(9, "A"), (4, "A")]) == "A, A"


def test_br_r17_14_sin_profesores_con_nombre_d10_queda_sin_valor() -> None:
    assert PROFESORES([]) is None


@pytest.mark.parametrize(("lineas", "alto"), [(1, 15.0), (2, 30.0), (3, 45.0), (0, 15.0), (27, 405.0), (28, 409.0),
                                              (500, 409.0)])
def test_br_r17_14_el_alto_de_la_fila_10_crece_por_lineas_y_no_pasa_de_409(lineas: int, alto: float) -> None:
    assert r17.alto_de_la_fila_10(lineas) == alto


def _hoja_con_d10(tmp_path: Path, nombres: str | None) -> Worksheet:
    hoja = openpyxl.load_workbook(r17.PLANTILLA)[HOJA]
    r17._profesores_en_d10(hoja, nombres)
    return hoja


def test_br_r17_14_con_un_nombre_d10_trae_ajuste_de_texto_y_la_fila_10_no_cambia(tmp_path: Path) -> None:
    hoja = _hoja_con_d10(tmp_path, "Profesor Inventado Setecientos Uno")
    assert hoja["D10"].value == "Profesor Inventado Setecientos Uno"
    assert hoja["D10"].alignment.wrap_text is True and hoja["D10"].alignment.vertical == "top"
    assert hoja.row_dimensions[10].height is None
    assert hoja["B10"].value == "Profesor:"


def test_br_r17_14_con_tres_nombres_largos_la_fila_10_pasa_a_dos_lineas(tmp_path: Path) -> None:
    nombres = PROFESORES([(1, "Profesor Inventado Bartolomé Cuatrecasas Villanueva"),
                          (2, "Profesor Inventado Ángel Echeverría Santisteban"), (3, "Profesor Inventado Setecientos Tres")])
    hoja = _hoja_con_d10(tmp_path, nombres)
    assert hoja.row_dimensions[10].height == 30.0
    # Ninguna otra fila de la cabecera cambia de alto.
    assert [hoja.row_dimensions[fila].height for fila in (8, 9, 11)] == [None, None, None]


def test_br_r17_14_un_texto_enorme_no_pasa_de_409_puntos(tmp_path: Path) -> None:
    hoja = _hoja_con_d10(tmp_path, ", ".join(f"Profesor Inventado Número {'Largo' * 20}{n}" for n in range(60)))
    assert hoja.row_dimensions[10].height == 409.0


def test_br_r17_14_sin_nombres_la_celda_y_la_fila_quedan_como_en_la_plantilla(tmp_path: Path) -> None:
    hoja = _hoja_con_d10(tmp_path, None)
    assert hoja["D10"].value is None and hoja.row_dimensions[10].height is None
    assert str(next(r for r in hoja.merged_cells.ranges if r.min_row == 10 and r.min_col == 4)) == "D10:I10"


def test_br_r17_14_un_nombre_que_empieza_por_igual_queda_como_texto_con_prefijo_de_cita(tmp_path: Path) -> None:
    hoja = _hoja_con_d10(tmp_path, "=Profesor Inventado Fórmula")
    assert hoja["D10"].data_type == "s" and hoja["D10"].quotePrefix is True


def test_br_r17_14_salen_las_cuentas_de_la_seccion_con_nombre_sea_cual_sea_su_rol_y_sin_filtro_de_baja(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    with psycopg.connect(base.conexion, autocommit=True) as dueno:
        dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo, nombre) VALUES"
                      " ('docente740@example.invalid', 'PROFESOR', false, 'Profesor Inventado Ángel'),"
                      " ('docente741@example.invalid', 'PROFESOR', true, NULL),"
                      " ('coordinador.anterior@example.invalid', 'COORDINADOR', true, 'Profesor Inventado Coordinador'),"
                      " ('docente742@example.invalid', 'PROFESOR', true, 'Profesor Inventado De Otra Seccion')")
        dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id)"
                      " SELECT u.usuario_id, s.seccion_id FROM acceso.usuario_autorizado u, abet.seccion s"
                      " JOIN abet.asignatura a USING (asignatura_id)"
                      " WHERE a.codigo = '450002' AND ((u.correo IN ('docente740@example.invalid', 'docente741@example.invalid',"
                      " 'coordinador.anterior@example.invalid') AND s.numero = '410')"
                      " OR (u.correo = 'docente742@example.invalid' AND s.numero = '411'))")
    try:
        ruta = _generar(base, ids["correcta"], tmp_path)
        # Spec 016 (T038, BR-R17-14, J-103). La cuenta COORDINADOR con nombre y fila en docente_seccion sale como cualquier
        # otra, y la cuenta sin nombre y la de otra sección siguen sin salir.
        assert _libro(ruta)[HOJA]["D10"].value == (
            "Profesor Inventado Ángel, Profesor Inventado Coordinador, Profesor Inventado Cuatrocientos Diez")
        todo = " ".join(_textos(_libro(ruta)))
        assert "docente74" not in todo and "coordinador.anterior" not in todo and "De Otra Seccion" not in todo
    finally:
        with psycopg.connect(base.conexion, autocommit=True) as dueno:
            dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id IN (SELECT usuario_id"
                          " FROM acceso.usuario_autorizado WHERE correo LIKE 'docente74%' OR correo = 'coordinador.anterior@example.invalid')")
            dueno.execute("DELETE FROM acceso.usuario_autorizado WHERE correo LIKE 'docente74%'"
                          " OR correo = 'coordinador.anterior@example.invalid'")


def test_br_r17_14_una_base_sin_la_columna_nombre_da_d10_vacia_en_lugar_de_un_error(
    base_410: tuple[Any, dict[str, int]], tmp_path: Path,
) -> None:
    base, ids = base_410
    with psycopg.connect(base.conexion, autocommit=True) as dueno:
        dueno.execute("ALTER TABLE acceso.usuario_autorizado RENAME COLUMN nombre TO nombre_oculto")
    try:
        ruta = _generar(base, ids["correcta"], tmp_path)
        assert _libro(ruta)[HOJA]["D10"].value is None
    finally:
        with psycopg.connect(base.conexion, autocommit=True) as dueno:
            dueno.execute("ALTER TABLE acceso.usuario_autorizado RENAME COLUMN nombre_oculto TO nombre")


# Spec 020, US-227, FR-102. La hoja Constancia dice la huella del archivo, la unidad de cada columna y el origen sin la base.

@pytest.mark.parametrize(("puntaje", "texto"), [
    (4, "5.1 (4 puntos)"), (4.5, "5.1 (4,5 puntos)"), (1, "5.1 (1 punto)"), (1.0, "5.1 (1 punto)"),
    (None, "5.1 (sin puntaje máximo registrado)"),
])
def test_la_fila_columnas_de_pi_dice_el_puntaje_maximo_con_su_unidad(puntaje: float | None, texto: str) -> None:
    columna = r17._columna({"pi": "5.1", "puntaje_maximo_declarado": puntaje})
    assert columna == texto
    # Lo que no debe pasar: el rótulo del export, «Total Pts», ni «en la base».
    assert "Total Pts" not in columna and "en la base" not in columna and "1 puntos" not in columna


def test_la_hoja_constancia_no_trae_los_textos_retirados(r17_correcto: Path) -> None:
    hoja = _libro(r17_correcto)["Constancia"]
    pares = _pares(hoja)
    assert pares[HUELLA] == HUELLA_CORRECTO
    assert pares["Columnas de PI"] == "5.1 (4 puntos), 5.2 (4 puntos) y 5.3 (20 puntos)"
    assert pares["Conjunto de reglas"] == "R-2026-BORRADOR (BORRADOR)"
    textos = [str(c.value) for fila in hoja.iter_rows() for c in fila if c.value is not None]
    assert textos[-1] == FRASE_FINAL
    for retirado in ("Huella SHA-256", "registrada en la base", "Total Pts"):
        assert not [t for t in textos if retirado in t], retirado
