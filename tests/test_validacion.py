"""Pruebas de la validación del export leído (T032 de specs/001-mvp-carga-r17/tasks.md).

Cada prueba nombra en su función la regla de negocio (business rule, BR) de
specs/features/carga-export/carga-export.spec.md que comprueba, con lo que debe pasar y lo que no
debe pasar (AGENTS.md, regla 8). Los libros salen de tests/datos_inventados/ o de copias que arma el
generador en tmp_path, y las copias con un código fuera de 99 nunca se escriben en esa carpeta. Los
motivos, las filas y los porcentajes esperados son literales de carga.feature y del contrato, y los
porcentajes se calculan aparte, sobre las filas aceptadas, con el redondeo de la vista del R-17.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import fields
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from types import ModuleType

import pytest

from abet_carga.lector import leer
from abet_carga.modelos import (
    CodigoNoInventado,
    ColumnaLeida,
    ContextoSeccion,
    Efecto,
    FilaAceptada,
    FilaLeida,
    LibroLeido,
    Motivo,
    PiDelPlan,
    Rechazo,
    SeccionDeclarada,
    SeccionSinDeclarar,
    TipoColumna,
    Validacion,
)
from abet_carga.validacion import guardia, normalizar_codigo, seccion_declarada, validar

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "tests" / "datos_inventados"

CORRECTO = "sintetico_20262_450002_410.xlsx"
CON_ERROR = "export_inventado_410_con_error.xlsx"
EXPORT_411 = "export_inventado_411.xlsx"
HOJA1 = "hoja1_sin_seccion.xlsx"
NOMBRE_411 = "gc_SINTETICO_20262_450002_411_fullgc_2026-10-20.xlsx"

PLAN = (PiDelPlan(51, "5.1"), PiDelPlan(52, "5.2"), PiDelPlan(53, "5.3"))
CONTEXTO_410 = ContextoSeccion(periodo="2026-2", curso_codigo="450002", seccion_codigo="410", plan=PLAN)

MENSAJE_GUARDIA_FILA_4 = (
    "El piloto solo admite códigos inventados, de 99000000 a 99999999. Revise la fila 4. No se guardó nada."
)
# Corte 2 (US-21, BR-CARGA-18): el 422 pregunta por la sección elegida en lugar de detener el archivo.
MENSAJE_SIN_SECCION = "El archivo no indica su sección. ¿Confirma que es de la sección 410 de 450002 en 2026-2?"

AVISO_5_3 = Rechazo(Motivo.PUNTAJE_MAXIMO_DISTINTO, Efecto.AVISO, None, "5.3")


# Ayudas de las pruebas

def _leido(nombre: str, nombre_archivo: str | None = None) -> LibroLeido:
    return leer((CARPETA / nombre).read_bytes(), nombre_archivo=nombre_archivo or nombre)


def _export(generador: ModuleType) -> object:
    plantilla, _ = generador.leer_plantilla()
    return generador.export_410(plantilla)


def _libro(generador: ModuleType, export: object, tmp_path: Path, nombre_archivo: str = CORRECTO) -> LibroLeido:
    """Escribe el export en tmp_path con el generador y lo lee con el lector."""
    return leer(generador.escribir(export, tmp_path / "copia.xlsx").read_bytes(), nombre_archivo=nombre_archivo)


def _con_celdas(generador: ModuleType, export: object, fila: int, cambios: dict[str, object]) -> object:
    for columna, valor in cambios.items():
        export = generador.con_celda(export, fila, columna, valor)
    return export


def _con_encabezado(generador: ModuleType, export: object, columna: str, nuevo: str) -> object:
    encabezado = list(export.encabezado)
    encabezado[export.indice(columna)] = nuevo
    return generador.Export(export.hoja, tuple(encabezado), export.filas)


def _validar(libro: LibroLeido) -> Validacion:
    return validar(libro, CONTEXTO_410)


def _porcentajes(validacion: Validacion) -> tuple[Decimal, ...]:
    """Porcentaje de calificados con nivel 3 o 4 en 5.1, 5.2 y 5.3, con un decimal."""
    resultado = []
    for pi in ("5.1", "5.2", "5.3"):
        niveles = [
            m.nivel
            for f in validacion.filas_aceptadas
            for m in f.mediciones
            if m.pi_codigo == pi and m.nivel is not None
        ]
        logro = Decimal(100 * sum(1 for n in niveles if n >= 3)) / Decimal(len(niveles))
        resultado.append(logro.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    return tuple(resultado)


def _cuentas(validacion: Validacion) -> tuple[int, int, int]:
    return validacion.filas_leidas, len(validacion.filas_aceptadas), validacion.filas_rechazadas


def _mediciones(validacion: Validacion) -> int:
    return sum(len(fila.mediciones) for fila in validacion.filas_aceptadas)


def _de_carga(motivo: Motivo, pi: str | None = None) -> Rechazo:
    return Rechazo(motivo, Efecto.RECHAZA_CARGA, None, pi)


def _sin_nada_mas(validacion: Validacion) -> bool:
    """Una carga rechazada entera no registra columnas, filas, mediciones ni avisos (BR-CARGA-13)."""
    return (validacion.columnas, validacion.filas_aceptadas, validacion.rechazos_de_fila, validacion.avisos) == (
        (),
        (),
        (),
        (),
    )


# BR-CARGA-07. Guardia de códigos inventados

def test_br_carga_07_el_export_correcto_pasa_la_guardia() -> None:
    assert guardia(_leido(CORRECTO)) is None


@pytest.mark.parametrize(
    ("codigo", "guardado"),
    [
        (99000000, "99000000"),
        (99999999, "99999999"),
        ("99000000", "99000000"),
        (" 99999999 ", "99999999"),
        (99000000.0, "99000000"),
    ],
)
def test_br_carga_07_los_extremos_del_rango_inventado_pasan_la_guardia(
    generador: ModuleType, tmp_path: Path, codigo: object, guardado: str
) -> None:
    libro = _libro(generador, generador.con_celda(_export(generador), 4, "Username", codigo), tmp_path)
    assert guardia(libro) is None
    validacion = _validar(libro)
    assert _cuentas(validacion) == (11, 11, 0)
    assert validacion.filas_aceptadas[2].codigo == guardado


def test_br_carga_07_el_export_de_la_guardia_se_detiene_en_la_fila_4(generador: ModuleType, tmp_path: Path) -> None:
    ruta = generador.escribir_export_guardia(tmp_path / "guardia.xlsx")
    with pytest.raises(CodigoNoInventado) as error:
        guardia(leer(ruta.read_bytes(), nombre_archivo=CORRECTO))
    assert error.value.fila_origen == 4
    assert error.value.mensaje == MENSAJE_GUARDIA_FILA_4
    assert str(generador.CODIGO_GUARDIA) not in f"{error.value} {error.value!r} {error.value.args}"


@pytest.mark.parametrize("codigo", [98999999, 9900001, "9900001", "99A00001", 10000004.0, "990000001"])
def test_br_carga_07_un_codigo_que_no_es_inventado_detiene_el_archivo(
    generador: ModuleType, tmp_path: Path, codigo: object
) -> None:
    libro = _libro(generador, generador.con_celda(_export(generador), 4, "Username", codigo), tmp_path)
    with pytest.raises(CodigoNoInventado) as error:
        guardia(libro)
    assert (error.value.fila_origen, error.value.mensaje) == (4, MENSAJE_GUARDIA_FILA_4)
    assert str(codigo).strip().removesuffix(".0") not in f"{error.value} {error.value!r} {error.value.args}"


def test_br_carga_07_la_guardia_nombra_la_primera_fila_que_falla(generador: ModuleType, tmp_path: Path) -> None:
    export = generador.con_celda(_export(generador), 9, "Username", 98999999)
    export = generador.con_celda(export, 6, "Username", 10000004)
    with pytest.raises(CodigoNoInventado) as error:
        guardia(_libro(generador, export, tmp_path))
    assert error.value.fila_origen == 6
    assert "Revise la fila 6." in error.value.mensaje


def test_br_carga_07_sin_username_la_guardia_revisa_student_id(generador: ModuleType, tmp_path: Path) -> None:
    export = _export(generador)
    for fila in range(2, 13):
        export = generador.con_celda(export, fila, "Student ID", 99000100 + fila)
    export = generador.con_celda(generador.sin_columnas(export, "Username"), 6, "Student ID", 10000004)
    with pytest.raises(CodigoNoInventado) as error:
        guardia(_libro(generador, export, tmp_path))
    assert error.value.fila_origen == 6


def test_br_carga_07_con_username_la_guardia_no_revisa_student_id(generador: ModuleType, tmp_path: Path) -> None:
    # El código sale de Username, y el lector descarta Student ID sin guardar sus valores.
    export = generador.con_celda(_export(generador), 4, "Student ID", 10000004)
    assert guardia(_libro(generador, export, tmp_path)) is None


def test_br_carga_07_un_username_vacio_no_detiene_la_guardia(generador: ModuleType, tmp_path: Path) -> None:
    libro = _libro(generador, generador.con_celda(_export(generador), 3, "Username", None), tmp_path)
    assert guardia(libro) is None
    assert _validar(libro).rechazos_de_fila == (Rechazo(Motivo.CODIGO_VACIO, Efecto.RECHAZA_FILA, 3, None),)


# BR-CARGA-11. Sección declarada por la hoja o por el nombre del archivo

def test_br_carga_11_la_hoja_de_la_410_declara_la_seccion_elegida() -> None:
    validacion = _validar(_leido(CORRECTO))
    assert validacion.rechazo_de_carga is None
    assert validacion.publicable


def test_br_carga_11_el_export_de_la_411_subido_en_la_410_se_rechaza() -> None:
    validacion = _validar(_leido(EXPORT_411))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.SECCION_NO_COINCIDE)
    assert (validacion.filas_de_datos, *_cuentas(validacion)) == (11, 0, 0, 0)
    assert _sin_nada_mas(validacion)
    assert not validacion.publicable


@pytest.mark.parametrize(
    "hoja",
    # Blackboard corta la hoja a 31 caracteres, así que la de la sección con cero lleva un prefijo corto.
    ["gc_SINTETICO_20262_450010_410_f", "gc_SINTETICO_20262_450002_411", "gc_SINT_20262_450002_0411_f"],
    ids=["otra_asignatura", "otra_seccion_truncada", "otra_seccion_con_cero"],
)
def test_br_carga_11_otra_asignatura_u_otra_seccion_en_la_hoja_rechaza_la_carga(
    generador: ModuleType, tmp_path: Path, hoja: str
) -> None:
    validacion = _validar(_libro(generador, generador.con_hoja(_export(generador), hoja), tmp_path))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.SECCION_NO_COINCIDE)
    assert _sin_nada_mas(validacion)


@pytest.mark.parametrize(
    ("nombre", "motivo"),
    [
        (NOMBRE_411, Motivo.SECCION_NO_COINCIDE),
        ("gc_SINTETICO_20261_450002_410_fullgc_2026-10-20.xlsx", Motivo.PERIODO_NO_COINCIDE),
        ("gc_SINTETICO_20262_450002_410_fullgc_2026-10-20 (1).xlsx", None),
    ],
    ids=["otra_seccion", "otro_periodo", "la_410"],
)
def test_br_carga_11_si_la_hoja_no_declara_la_seccion_se_coteja_el_nombre(nombre: str, motivo: Motivo | None) -> None:
    validacion = _validar(_leido(HOJA1, nombre))
    assert validacion.rechazo_de_carga == (None if motivo is None else _de_carga(motivo))


@pytest.mark.parametrize("hoja", ["gc_SINTETICO_20262_450002_410", "gc_SINTETICO_20262_450002_410_"])
def test_br_carga_11_una_hoja_truncada_a_31_caracteres_se_coteja_igual(
    generador: ModuleType, tmp_path: Path, hoja: str
) -> None:
    validacion = _validar(_libro(generador, generador.con_hoja(_export(generador), hoja), tmp_path))
    assert validacion.rechazo_de_carga is None
    assert _cuentas(validacion) == (11, 11, 0)


def test_br_carga_11_la_hoja_manda_sobre_el_nombre_del_archivo() -> None:
    assert _validar(_leido(CORRECTO, NOMBRE_411)).rechazo_de_carga is None


@pytest.mark.parametrize(
    "nombre", ["notas.xlsx", CORRECTO, "gc_SINTETICO_20262_450002_410.xlsx", "Notas_410_fullgc_2026.xlsx"]
)
def test_br_carga_11_un_export_que_no_declara_su_seccion_se_detiene(nombre: str) -> None:
    with pytest.raises(SeccionSinDeclarar) as error:
        _validar(_leido(HOJA1, nombre))
    assert error.value.mensaje == MENSAJE_SIN_SECCION


@pytest.mark.parametrize(
    ("hoja", "nombre", "esperada"),
    [
        ("gc_SINTETICO_20262_450002_410_f", "notas.xlsx", SeccionDeclarada("2026-2", "450002", "410")),
        ("gc_SINTETICO_20262_450002_410", "notas.xlsx", SeccionDeclarada("2026-2", "450002", "410")),
        ("gc_20260_4500_7_f", "notas.xlsx", SeccionDeclarada("2026-0", "4500", "7")),
        ("gc_SINTETICO_20262_450002_0410_f", "notas.xlsx", SeccionDeclarada("2026-2", "450002", "410")),
        ("Hoja1", NOMBRE_411, SeccionDeclarada("2026-2", "450002", "411")),
        ("Hoja1", "GC_SINTETICO_20262_450002_411_FULLGC_2026-10-20.XLSX", None),
        ("Hoja1", "notas.xlsx", None),
        ("gc_SINTETICO_20263_450002_410_f", "notas.xlsx", None),
        ("gc_SINTETICO_20262_45000_410_f", "notas.xlsx", None),
        ("gc_SINTETICO_20262_450002_f", "notas.xlsx", None),
        ("SINTETICO_20262_450002_410_f", "notas.xlsx", None),
    ],
    ids=[
        "hoja",
        "hoja_truncada",
        "verano_y_asignatura_de_4_cifras",
        "seccion_con_cero",
        "nombre_del_archivo",
        "nombre_en_mayusculas",
        "ninguno",
        "ciclo_que_no_existe",
        "asignatura_de_5_cifras",
        "sin_seccion",
        "sin_gc",
    ],
)
def test_br_carga_11_seccion_declarada_lee_periodo_asignatura_y_seccion(
    hoja: str, nombre: str, esperada: SeccionDeclarada | None
) -> None:
    assert seccion_declarada(hoja, nombre) == esperada


# BR-CARGA-12. Periodo declarado por el archivo

def test_br_carga_12_el_periodo_de_la_hoja_igual_al_de_la_seccion_no_rechaza_la_carga(
    generador: ModuleType, tmp_path: Path
) -> None:
    # El ciclo 0 es el de verano, que la hoja escribe 20260 y abet.periodo guarda como 2026-0.
    libro = _libro(generador, generador.con_hoja(_export(generador), "gc_SINTETICO_20260_450002_410_f"), tmp_path)
    verano = ContextoSeccion(periodo="2026-0", curso_codigo="450002", seccion_codigo="410", plan=PLAN)
    assert validar(libro, verano).rechazo_de_carga is None
    assert _cuentas(validar(libro, verano)) == (11, 11, 0)
    assert validar(libro, CONTEXTO_410).rechazo_de_carga == _de_carga(Motivo.PERIODO_NO_COINCIDE)


def test_br_carga_12_otro_periodo_en_la_hoja_rechaza_la_carga(generador: ModuleType, tmp_path: Path) -> None:
    export = generador.con_hoja(_export(generador), "gc_SINTETICO_20261_450002_410_f")
    validacion = _validar(_libro(generador, export, tmp_path))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.PERIODO_NO_COINCIDE)
    assert _sin_nada_mas(validacion)


def test_br_carga_12_si_difieren_el_periodo_y_la_seccion_manda_seccion_no_coincide(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = generador.con_hoja(_export(generador), "gc_SINTETICO_20261_450002_411_f")
    assert _validar(_libro(generador, export, tmp_path)).rechazo_de_carga == _de_carga(Motivo.SECCION_NO_COINCIDE)


# BR-CARGA-13. Rechazo por estructura

@pytest.mark.parametrize(
    ("archivo", "motivo", "pi", "filas_de_datos"),
    [
        ("vacio_410.xlsx", Motivo.ARCHIVO_SIN_FILAS, None, 0),
        ("sin_5_2_410.xlsx", Motivo.PI_DEL_PLAN_AUSENTE, "5.2", 11),
        ("sin_username_ni_student_id_410.xlsx", Motivo.COLUMNA_CODIGO_AUSENTE, None, 11),
    ],
)
def test_br_carga_13_un_defecto_de_estructura_rechaza_la_carga_entera(
    archivo: str, motivo: Motivo, pi: str | None, filas_de_datos: int
) -> None:
    validacion = _validar(_leido(archivo, CORRECTO))
    assert validacion.rechazo_de_carga == _de_carga(motivo, pi)
    assert (validacion.filas_de_datos, *_cuentas(validacion)) == (filas_de_datos, 0, 0, 0)
    assert _sin_nada_mas(validacion)
    assert not validacion.publicable


def test_br_carga_13_un_pi_en_dos_columnas_rechaza_la_carga(generador: ModuleType, tmp_path: Path) -> None:
    export = generador.con_columna(_export(generador), "5.1 [Total Pts: 4 Score]", [3] * 11)
    validacion = _validar(_libro(generador, export, tmp_path))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.PI_REPETIDO, "5.1")
    assert _sin_nada_mas(validacion)


def test_br_carga_13_una_carga_rechazada_por_estructura_no_deja_avisos() -> None:
    libro = _leido("sin_5_2_410.xlsx", CORRECTO)
    # La columna 5.3 sigue declarando 20 puntos, y aun así no queda el aviso PUNTAJE_MAXIMO_DISTINTO.
    assert [(c.pi_codigo, c.puntaje_maximo_declarado) for c in libro.columnas_pi] == [("5.1", 4), ("5.3", 20)]
    assert _validar(libro).avisos == ()


_SIN_CODIGO = ("Username", "Student ID")
_REPETIDA_5_1 = "5.1 [Total Pts: 4 Score]"
_REPETIDA_5_3 = "5.3 [Total Pts: 20 Score]"


@pytest.mark.parametrize(
    ("armar", "esperado"),
    [
        (lambda g, e: g.sin_filas(g.sin_columnas(e, *_SIN_CODIGO)), _de_carga(Motivo.ARCHIVO_SIN_FILAS)),
        (lambda g, e: g.sin_columnas(e, *_SIN_CODIGO, "5.2"), _de_carga(Motivo.COLUMNA_CODIGO_AUSENTE)),
        (
            lambda g, e: g.con_columna(g.sin_columnas(e, "5.2"), _REPETIDA_5_1, [3] * 11),
            _de_carga(Motivo.PI_DEL_PLAN_AUSENTE, "5.2"),
        ),
        (lambda g, e: g.sin_columnas(e, "5.3", "5.1"), _de_carga(Motivo.PI_DEL_PLAN_AUSENTE, "5.1")),
        (
            lambda g, e: g.con_columna(g.con_columna(e, _REPETIDA_5_3, [3] * 11), _REPETIDA_5_1, [3] * 11),
            _de_carga(Motivo.PI_REPETIDO, "5.1"),
        ),
        (
            lambda g, e: g.con_hoja(g.sin_columnas(e, "5.2"), "gc_SINTETICO_20262_450002_411_f"),
            _de_carga(Motivo.SECCION_NO_COINCIDE),
        ),
        (
            lambda g, e: g.con_hoja(g.sin_filas(e), "gc_SINTETICO_20261_450002_410_f"),
            _de_carga(Motivo.PERIODO_NO_COINCIDE),
        ),
    ],
    ids=[
        "sin_filas_antes_que_sin_codigo",
        "sin_codigo_antes_que_sin_pi",
        "pi_ausente_antes_que_pi_repetido",
        "el_primer_pi_ausente_del_plan",
        "el_primer_pi_repetido_del_plan",
        "seccion_antes_que_estructura",
        "periodo_antes_que_estructura",
    ],
)
def test_br_carga_13_con_varios_defectos_manda_el_primero(
    generador: ModuleType, tmp_path: Path, armar: Callable[[ModuleType, object], object], esperado: Rechazo
) -> None:
    validacion = _validar(_libro(generador, armar(generador, _export(generador)), tmp_path))
    assert validacion.rechazo_de_carga == esperado


def test_br_carga_03_un_export_sin_seccion_declarada_se_detiene_antes_que_su_estructura(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = generador.con_hoja(generador.sin_columnas(_export(generador), "5.2"), "Hoja1")
    with pytest.raises(SeccionSinDeclarar):
        _validar(_libro(generador, export, tmp_path, nombre_archivo="notas.xlsx"))


def test_br_carga_13_el_primer_pi_ausente_sigue_el_orden_natural_del_plan() -> None:
    # El plan llega desordenado y con 5.9 y 5.10, que el export no trae. El primero es 5.9, no 5.10.
    plan = (
        PiDelPlan(10, "5.10"), PiDelPlan(53, "5.3"), PiDelPlan(9, "5.9"), PiDelPlan(51, "5.1"), PiDelPlan(52, "5.2")
    )
    contexto = ContextoSeccion(periodo="2026-2", curso_codigo="450002", seccion_codigo="410", plan=plan)
    assert validar(_leido(CORRECTO), contexto).rechazo_de_carga == _de_carga(Motivo.PI_DEL_PLAN_AUSENTE, "5.9")


def test_br_carga_13_un_pi_fuera_del_plan_en_dos_columnas_no_rechaza_la_carga(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = generador.con_columna(_export(generador), "4.1 [Total Pts: 4 Score] |9000041", [3] * 11)
    export = generador.con_columna(export, "4.1 [Total Pts: 4 Score] |9000042", [3] * 11)
    validacion = _validar(_libro(generador, export, tmp_path))
    fuera = Rechazo(Motivo.COLUMNA_PI_FUERA_DEL_PLAN, Efecto.AVISO, None, "4.1")
    assert validacion.rechazo_de_carga is None
    assert validacion.avisos == (AVISO_5_3, fuera, fuera)
    assert validacion.publicable


def test_br_carga_01_el_contexto_exige_un_plan_con_pi_distintos() -> None:
    # cargar() responde 422 a una sección sin plan antes de validar (BR-CARGA-01), y el contexto lo exige igual.
    with pytest.raises(ValueError):
        ContextoSeccion(periodo="2026-2", curso_codigo="450002", seccion_codigo="410", plan=())
    with pytest.raises(ValueError):
        ContextoSeccion("2026-2", "450002", "410", (PiDelPlan(51, "5.1"), PiDelPlan(52, "5.1")))
    with pytest.raises(ValueError):
        ContextoSeccion("2026-2", "450002", "410", (PiDelPlan(51, "5.1"), PiDelPlan(50, "5")))
    contexto = ContextoSeccion("2026-2", "450002", "410", (PiDelPlan(51, "5.1"), PiDelPlan(70, "7.10")))
    assert contexto.plan[1].codigo == "7.10"


# BR-CARGA-14. Columnas del plan y avisos de columna

def test_br_carga_14_el_export_correcto_registra_las_columnas_5_1_5_2_y_5_3() -> None:
    validacion = _validar(_leido(CORRECTO))
    assert [
        (c.pi_id, c.pi_codigo, c.posicion, c.bb_columna_id, c.puntaje_maximo_declarado) for c in validacion.columnas
    ] == [
        (51, "5.1", 25, "9000051", Decimal(4)),
        (52, "5.2", 26, "9000052", Decimal(4)),
        (53, "5.3", 27, "9000053", Decimal(20)),
    ]
    assert validacion.columnas[0].encabezado.startswith("5.1 [Total Pts: 4 Score]")
    assert validacion.avisos == (AVISO_5_3,)


def test_br_carga_14_una_columna_de_pi_que_no_esta_en_el_plan_se_ignora_con_aviso(
    generador: ModuleType, tmp_path: Path
) -> None:
    # Un 5 en la columna 4.1 no rechaza ninguna fila, porque la columna no entra a la carga.
    export = generador.con_columna(_export(generador), "4.1 [Total Pts: 4 Score] |9000041", [5] * 11)
    validacion = _validar(_libro(generador, export, tmp_path))
    assert _cuentas(validacion) == (11, 11, 0)
    assert [c.pi_codigo for c in validacion.columnas] == ["5.1", "5.2", "5.3"]
    assert validacion.avisos == (AVISO_5_3, Rechazo(Motivo.COLUMNA_PI_FUERA_DEL_PLAN, Efecto.AVISO, None, "4.1"))
    assert _mediciones(validacion) == 33


def test_br_carga_14_un_encabezado_5_10_no_pasa_como_el_pi_5_1(generador: ModuleType, tmp_path: Path) -> None:
    export = _con_encabezado(generador, _export(generador), "5.1", "5.10 [Total Pts: 4 Score] |9000510")
    validacion = _validar(_libro(generador, export, tmp_path))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.PI_DEL_PLAN_AUSENTE, "5.1")


@pytest.mark.parametrize("total", ["0", "0.004", "9999.996", "10000"])
def test_br_carga_14_un_total_pts_que_la_base_no_guarda_deja_igual_el_aviso(
    generador: ModuleType, tmp_path: Path, total: str
) -> None:
    # Valor provisional de D-04. La columna entra sin puntaje, porque ck_carga_columna_puntaje exige más
    # de 0 en numeric(6, 2), y el aviso queda porque el encabezado declara un Total Pts distinto de 4.
    export = _con_encabezado(generador, _export(generador), "5.1", f"5.1 [Total Pts: {total} Score] |9000051")
    validacion = _validar(_libro(generador, export, tmp_path))
    assert validacion.avisos == (Rechazo(Motivo.PUNTAJE_MAXIMO_DISTINTO, Efecto.AVISO, None, "5.1"), AVISO_5_3)
    assert [(c.pi_codigo, c.puntaje_maximo_declarado) for c in validacion.columnas] == [
        ("5.1", None),
        ("5.2", Decimal(4)),
        ("5.3", Decimal(20)),
    ]
    assert _cuentas(validacion) == (11, 11, 0)


@pytest.mark.parametrize(
    "encabezado",
    [
        "5.3 [Total Pts: 4 Score] |9000053",
        "5.3 [Total Pts: 4.00 Score] |9000053",
        "5.3 [Total Pts: 4,004 Score] |9000053",
        "5.3 [Score]",
    ],
)
def test_br_carga_14_sin_un_total_pts_distinto_de_4_no_queda_aviso(
    generador: ModuleType, tmp_path: Path, encabezado: str
) -> None:
    export = _con_encabezado(generador, _export(generador), "5.3", encabezado)
    validacion = _validar(_libro(generador, export, tmp_path))
    assert validacion.avisos == ()
    assert validacion.publicable


# BR-CARGA-15. Rechazo de filas

def test_br_carga_15_el_export_correcto_acepta_las_11_filas() -> None:
    validacion = _validar(_leido(CORRECTO))
    assert _cuentas(validacion) == (11, 11, 0)
    assert validacion.rechazos_de_fila == ()
    assert [f.fila_origen for f in validacion.filas_aceptadas] == list(range(2, 13))
    assert [f.codigo for f in validacion.filas_aceptadas] == [str(c) for c in range(99000001, 99000012)]
    mediciones = [m for f in validacion.filas_aceptadas for m in f.mediciones]
    assert len(mediciones) == 33
    assert {m.estado_evidencia for m in mediciones} == {"CALIFICADO"}
    assert {m.nivel for m in mediciones} <= {1, 2, 3, 4}
    assert _porcentajes(validacion) == (Decimal("63.6"), Decimal("63.6"), Decimal("72.7"))


def test_br_carga_15_el_5_de_la_fila_3_impide_publicar_la_carga() -> None:
    validacion = _validar(_leido(CON_ERROR))
    assert _cuentas(validacion) == (11, 10, 1)
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 3, "5.2"),)
    assert validacion.avisos == ()
    assert 3 not in [f.fila_origen for f in validacion.filas_aceptadas]
    assert "99000002" not in [f.codigo for f in validacion.filas_aceptadas]
    assert _mediciones(validacion) == 30
    assert _porcentajes(validacion) == (Decimal("60.0"), Decimal("60.0"), Decimal("70.0"))
    assert not validacion.publicable


@pytest.mark.parametrize(
    ("valor", "motivo"),
    [
        (5, Motivo.NIVEL_FUERA_DE_ESCALA),
        (0, Motivo.NIVEL_FUERA_DE_ESCALA),
        (-1, Motivo.NIVEL_FUERA_DE_ESCALA),
        ("5", Motivo.NIVEL_FUERA_DE_ESCALA),
        ("-1", Motivo.NIVEL_FUERA_DE_ESCALA),
        (5.0, Motivo.NIVEL_FUERA_DE_ESCALA),
        ("3,5", Motivo.NIVEL_NO_NUMERICO),
        (3.5, Motivo.NIVEL_NO_NUMERICO),
        ("Needs Grading", Motivo.NIVEL_NO_NUMERICO),
        ("-", Motivo.NIVEL_NO_NUMERICO),
        ("NP", Motivo.NIVEL_NO_NUMERICO),
        (True, Motivo.NIVEL_NO_NUMERICO),
        (datetime(2026, 10, 28, 10, 15), Motivo.NIVEL_NO_NUMERICO),
        ("٣", Motivo.NIVEL_NO_NUMERICO),
    ],
)
def test_br_carga_15_una_celda_de_pi_invalida_en_la_fila_3_rechaza_esa_fila(
    generador: ModuleType, tmp_path: Path, valor: object, motivo: Motivo
) -> None:
    validacion = _validar(_libro(generador, generador.con_celda(_export(generador), 3, "5.2", valor), tmp_path))
    assert _cuentas(validacion) == (11, 10, 1)
    assert validacion.rechazos_de_fila == (Rechazo(motivo, Efecto.RECHAZA_FILA, 3, "5.2"),)
    assert validacion.publicable is (motivo is Motivo.NIVEL_NO_NUMERICO)
    assert _mediciones(validacion) == 30
    assert _porcentajes(validacion) == (Decimal("60.0"), Decimal("60.0"), Decimal("70.0"))


@pytest.mark.parametrize(("valor", "nivel"), [(1, 1), (2, 2), (3, 3), (4, 4), (3.0, 3), ("3", 3), (" 4 ", 4), ("+4", 4)])
def test_br_carga_15_un_nivel_entero_escrito_de_otra_forma_se_acepta(
    generador: ModuleType, tmp_path: Path, valor: object, nivel: int
) -> None:
    validacion = _validar(_libro(generador, generador.con_celda(_export(generador), 3, "5.2", valor), tmp_path))
    assert _cuentas(validacion) == (11, 11, 0)
    assert validacion.publicable
    fila_3 = validacion.filas_aceptadas[1]
    assert [(m.pi_codigo, m.nivel) for m in fila_3.mediciones] == [("5.1", 4), ("5.2", nivel), ("5.3", 4)]


@pytest.mark.parametrize("vacia", [None, "   "], ids=["sin_valor", "con_espacios"])
def test_br_carga_15_una_celda_de_pi_vacia_es_sin_evidencia_y_no_rechaza_la_fila(
    generador: ModuleType, tmp_path: Path, vacia: object
) -> None:
    validacion = _validar(_libro(generador, generador.con_celda(_export(generador), 3, "5.2", vacia), tmp_path))
    assert _cuentas(validacion) == (11, 11, 0)
    assert _mediciones(validacion) == 33
    medicion = validacion.filas_aceptadas[1].mediciones[1]
    assert (medicion.pi_codigo, medicion.nivel, medicion.estado_evidencia) == ("5.2", None, "SIN_EVIDENCIA")
    assert _porcentajes(validacion) == (Decimal("63.6"), Decimal("60.0"), Decimal("72.7"))


@pytest.mark.parametrize(
    ("fila", "codigo", "motivo", "porcentajes"),
    [
        (3, None, Motivo.CODIGO_VACIO, ("60.0", "60.0", "70.0")),
        (3, "  ", Motivo.CODIGO_VACIO, ("60.0", "60.0", "70.0")),
        (12, 99000001, Motivo.CODIGO_DUPLICADO, ("70.0", "70.0", "80.0")),
        (12, "99000001", Motivo.CODIGO_DUPLICADO, ("70.0", "70.0", "80.0")),
    ],
    ids=["vacio", "con_espacios", "repetido", "repetido_como_texto"],
)
def test_br_carga_15_un_codigo_vacio_o_repetido_rechaza_su_fila(
    generador: ModuleType, tmp_path: Path, fila: int, codigo: object, motivo: Motivo, porcentajes: tuple[str, ...]
) -> None:
    export = generador.con_celda(_export(generador), fila, "Username", codigo)
    validacion = _validar(_libro(generador, export, tmp_path))
    assert _cuentas(validacion) == (11, 10, 1)
    assert validacion.rechazos_de_fila == (Rechazo(motivo, Efecto.RECHAZA_FILA, fila, None),)
    assert _porcentajes(validacion) == tuple(Decimal(p) for p in porcentajes)


def test_br_carga_15_el_codigo_repetido_conserva_la_primera_aparicion(generador: ModuleType, tmp_path: Path) -> None:
    export = generador.con_celda(_export(generador), 12, "Username", 99000001)
    primera = _validar(_libro(generador, export, tmp_path)).filas_aceptadas[0]
    assert (primera.fila_origen, primera.codigo) == (2, "99000001")


@pytest.mark.parametrize(
    "codigo", [9900001, "990000011", "99A00001"], ids=["siete_cifras", "nueve_cifras", "con_letra"]
)
def test_br_carga_15_con_la_guardia_apagada_un_codigo_mal_formado_rechaza_solo_su_fila(
    generador: ModuleType, tmp_path: Path, codigo: object
) -> None:
    # validar() no aplica la guardia, que cargar() llama aparte solo con GUARDIA_DATOS_INVENTADOS=1.
    validacion = _validar(_libro(generador, generador.con_celda(_export(generador), 4, "Username", codigo), tmp_path))
    assert _cuentas(validacion) == (11, 10, 1)
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.CODIGO_INVALIDO, Efecto.RECHAZA_FILA, 4, None),)
    assert _porcentajes(validacion) == (Decimal("70.0"), Decimal("60.0"), Decimal("70.0"))


def test_br_carga_15_el_codigo_repetido_se_rechaza_aunque_su_primera_aparicion_quede_rechazada(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = generador.con_celda(_export(generador), 2, "5.2", 5)
    export = generador.con_celda(export, 12, "Username", 99000001)
    validacion = _validar(_libro(generador, export, tmp_path))
    assert validacion.rechazos_de_fila == (
        Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 2, "5.2"),
        Rechazo(Motivo.CODIGO_DUPLICADO, Efecto.RECHAZA_FILA, 12, None),
    )
    assert "99000001" not in [f.codigo for f in validacion.filas_aceptadas]


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        ({"Username": None, "5.2": 5}, Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 3, "5.2")),
        ({"5.1": 5, "5.2": "NP"}, Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 3, "5.1")),
        ({"5.1": "NP", "5.2": 5}, Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 3, "5.2")),
        ({"5.1": 5, "5.2": 0}, Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 3, "5.1")),
    ],
)
def test_br_carga_15_prioriza_el_primer_nivel_fuera_de_escala(
    generador: ModuleType, tmp_path: Path, cambios: dict[str, object], esperado: Rechazo
) -> None:
    validacion = _validar(_libro(generador, _con_celdas(generador, _export(generador), 3, cambios), tmp_path))
    assert validacion.rechazos_de_fila == (esperado,)
    assert not validacion.publicable


@pytest.mark.parametrize(
    ("valor", "codigo"),
    [
        (99000001, "99000001"),
        ("99000001", "99000001"),
        (" 99000001 ", "99000001"),
        (99000001.0, "99000001"),
        (99000001.5, "99000001.5"),
        (None, None),
        ("", None),
        ("   ", None),
    ],
)
def test_br_carga_15_el_codigo_se_normaliza_a_texto(valor: object, codigo: str | None) -> None:
    assert normalizar_codigo(valor) == codigo


# BR-CARGA-16. Conciliación y publicación

@pytest.mark.parametrize("archivo", [CORRECTO, CON_ERROR])
def test_br_carga_16_las_cuentas_de_la_validacion_cuadran(archivo: str) -> None:
    validacion = _validar(_leido(archivo))
    leidas, aceptadas, rechazadas = _cuentas(validacion)
    assert leidas == validacion.filas_de_datos == 11
    assert aceptadas + rechazadas == leidas
    assert len({r.fila_origen for r in validacion.rechazos_de_fila}) == rechazadas
    assert all(len(f.mediciones) == len(validacion.columnas) == 3 for f in validacion.filas_aceptadas)


def test_br_carga_16_si_todas_las_filas_se_rechazan_la_carga_no_es_publicable(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = _export(generador)
    for fila in range(2, 13):
        export = generador.con_celda(export, fila, "5.2", 5)
    validacion = _validar(_libro(generador, export, tmp_path))
    assert validacion.rechazo_de_carga is None
    assert _cuentas(validacion) == (11, 0, 11)
    assert validacion.rechazos_de_fila == tuple(
        Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, fila, "5.2") for fila in range(2, 13)
    )
    assert not validacion.publicable


def test_br_carga_16_una_fila_vacia_entre_filas_con_datos_queda_rechazada_por_codigo_vacio(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = _export(generador)
    export = generador.Export(export.hoja, export.encabezado, export.filas[:10] + ((None,) * 27,) + export.filas[10:])
    validacion = _validar(_libro(generador, export, tmp_path))
    assert (validacion.filas_de_datos, *_cuentas(validacion)) == (12, 12, 11, 1)
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.CODIGO_VACIO, Efecto.RECHAZA_FILA, 12, None),)
    assert validacion.filas_aceptadas[-1].fila_origen == 13


# BR-CARGA-17. Ni el valor leído ni los nombres salen de la validación

def test_br_carga_17_ningun_rechazo_trae_el_valor_leido(generador: ModuleType, tmp_path: Path) -> None:
    validacion = _validar(
        _libro(generador, generador.con_celda(_export(generador), 3, "5.2", "Needs Grading"), tmp_path)
    )
    assert [campo.name for campo in fields(Rechazo)] == ["motivo", "efecto", "fila_origen", "pi_codigo"]
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_NO_NUMERICO, Efecto.RECHAZA_FILA, 3, "5.2"),)
    assert "Needs Grading" not in repr(validacion)


def test_br_carga_17_la_validacion_no_muestra_codigos_ni_nombres() -> None:
    validacion = _validar(_leido(CON_ERROR))
    representacion = repr(validacion)
    assert not any(texto in representacion for texto in ("Inventado", "Estudiante", "99000001"))
    assert isinstance(validacion.filas_aceptadas[0], FilaAceptada)
    assert repr(validacion.filas_aceptadas[0]) == "FilaAceptada(fila_origen=2)"


# Spec 003. Exports de texto, niveles escritos como texto y carga sin calificaciones

CSV_410 = "gc_SINTETICO_20262_450002_410_fullgc_2026-11-04-10-00-00.csv"
ENCABEZADO_CSV = (
    "Last Name",
    "First Name",
    "Username",
    "ABET SO5.1 [Total Pts: 4 Score] |9000051",
    "ABET SO 5.2 [Total Pts: 4 Score] |9000052",
    "ABET SO 5.3 [Total Pts: 4 Score] |9000053",
)


def _csv(
    filas: tuple[tuple[str, ...], ...], nombre: str = CSV_410, encabezado: tuple[str, ...] = ENCABEZADO_CSV
) -> LibroLeido:
    """Export de texto inventado con la fila 2 en adelante, leído por el lector como un .csv con BOM."""
    lineas = [encabezado, *filas]
    texto = "".join(",".join(f'"{campo}"' for campo in fila) + "\r\n" for fila in lineas)
    return leer(b"\xef\xbb\xbf" + texto.encode("utf-8"), nombre_archivo=nombre)


def _fila(codigo: str, *niveles: str) -> tuple[str, ...]:
    return ("Inventado", "Estudiante", codigo, *niveles)


FILAS_CSV = tuple(_fila(f"990000{i:02d}", "4", "3", "2") for i in range(1, 4))


@pytest.mark.parametrize(
    ("valor", "nivel", "motivo"),
    [
        ("3.00", 3, None),
        ("3,00", 3, None),
        ("4.0", 4, None),
        (" 2,0 ", 2, None),
        ("+1.00", 1, None),
        ("0003", 3, None),
        ("5.00", None, Motivo.NIVEL_FUERA_DE_ESCALA),
        ("-0", None, Motivo.NIVEL_FUERA_DE_ESCALA),
        ("1,000", None, Motivo.NIVEL_NO_NUMERICO),
        ("3.000", None, Motivo.NIVEL_NO_NUMERICO),
        ("3.50", None, Motivo.NIVEL_NO_NUMERICO),
        ("3.", None, Motivo.NIVEL_NO_NUMERICO),
        ("3.0.0", None, Motivo.NIVEL_NO_NUMERICO),
        (".0", None, Motivo.NIVEL_NO_NUMERICO),
        ("Needs Grading", None, Motivo.NIVEL_NO_NUMERICO),
    ],
)
def test_br_carga_15_spec003_el_texto_de_un_nivel_con_decimales_nulos(
    generador: ModuleType, tmp_path: Path, valor: str, nivel: int | None, motivo: Motivo | None
) -> None:
    # La misma regla vale en un export de texto y en una celda de texto de un .xlsx (D-03).
    de_texto = _validar(_csv((FILAS_CSV[0], _fila("99000002", "4", valor, "2"), FILAS_CSV[2])))
    de_libro = _validar(_libro(generador, generador.con_celda(_export(generador), 3, "5.2", valor), tmp_path))
    for validacion in (de_texto, de_libro):
        assert validacion.publicable is (motivo is not Motivo.NIVEL_FUERA_DE_ESCALA)
        if motivo is None:
            assert validacion.rechazos_de_fila == ()
            assert validacion.filas_aceptadas[1].mediciones[1].nivel == nivel
        else:
            assert validacion.rechazos_de_fila == (Rechazo(motivo, Efecto.RECHAZA_FILA, 3, "5.2"),)


@pytest.mark.parametrize(
    "valor",
    ["1" * 5_000, "1" * 4_300 + ".00", "-" + "9" * 5_000, "1" * 5, "0" * 4_996 + "10000"],
    ids=["5000_cifras", "4300_cifras_con_decimales", "negativo_de_5000_cifras", "5_cifras", "ceros_y_5_cifras"],
)
def test_br_carga_15_spec003_un_nivel_con_miles_de_cifras_queda_fuera_de_escala(
    generador: ModuleType, tmp_path: Path, valor: str
) -> None:
    # int() lanza ValueError desde las 4 300 cifras, y eso dejaba la carga en 500 también con un .xlsx.
    de_texto = _validar(_csv((FILAS_CSV[0], _fila("99000002", "4", valor, "2"), FILAS_CSV[2])))
    de_libro = _validar(_libro(generador, generador.con_celda(_export(generador), 3, "5.2", valor), tmp_path))
    for validacion in (de_texto, de_libro):
        assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 3, "5.2"),)


def test_br_carga_15_spec003_los_ceros_a_la_izquierda_no_cuentan_como_cifras() -> None:
    validacion = _validar(_csv((_fila("99000001", "0" * 5_000 + "4", "00", "0002"),)))
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 2, "5.2"),)
    validacion = _validar(_csv((_fila("99000001", "0" * 5_000 + "4", "1", "0002"),)))
    assert [m.nivel for m in validacion.filas_aceptadas[0].mediciones] == [4, 1, 2]


@pytest.mark.parametrize(
    "nombre",
    [
        CSV_410,
        "gc_SINTETICO_20262_450002_410_fullgc_2026-11-04-10-00-00.xls",
        "gc_SINTETICO_20262_450002_410_fullgc_2026-11-04.CSV",
        "gc_SINTETICO_20262_450002_410_fullgc_2026-11-04.XLS",
    ],
)
def test_br_carga_11_spec003_la_seccion_sale_del_nombre_del_archivo_de_texto(nombre: str) -> None:
    libro = _csv(FILAS_CSV, nombre)
    assert libro.hoja is None
    validacion = _validar(libro)
    assert validacion.rechazo_de_carga is None
    assert _cuentas(validacion) == (3, 3, 0)


def test_br_carga_11_spec003_el_nombre_de_otra_seccion_rechaza_el_export_de_texto() -> None:
    validacion = _validar(_csv(FILAS_CSV, "gc_SINTETICO_20262_450002_411_fullgc_2026-11-04.csv"))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.SECCION_NO_COINCIDE)


@pytest.mark.parametrize(
    "nombre", ["notas.csv", "export.xls", "gc_SINTETICO_20262_450002_410.csv", "GC_SINTETICO_20262_450002_410_FULLGC_1.CSV"]
)
def test_br_carga_11_spec003_un_texto_sin_seccion_en_el_nombre_se_detiene_con_el_texto_nuevo(nombre: str) -> None:
    with pytest.raises(SeccionSinDeclarar) as error:
        _validar(_csv(FILAS_CSV, nombre))
    assert error.value.mensaje == MENSAJE_SIN_SECCION


def test_br_carga_11_spec003_seccion_declarada_admite_la_hoja_nula() -> None:
    assert seccion_declarada(None, CSV_410) == SeccionDeclarada("2026-2", "450002", "410")
    assert seccion_declarada(None, "gc_SINTETICO_20262_450002_410_fullgc_2026.xls") == SeccionDeclarada(
        "2026-2", "450002", "410"
    )
    # Lo que no debe pasar: una hoja nula con un nombre que no declara nada no lanza AttributeError.
    assert seccion_declarada(None, "notas.csv") is None
    assert seccion_declarada(None, "gc_SINTETICO_20262_450002_410_fullgc_2026.pdf") is None


def test_br_carga_16_spec003_filas_aceptadas_sin_ningun_nivel_rechazan_la_carga() -> None:
    filas = (_fila("99000001", "", "", ""), _fila("99000002", " ", "", ""), _fila("99000003", "", "", ""))
    validacion = _validar(_csv(filas))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.SIN_CALIFICACIONES)
    assert validacion.filas_de_datos == 3
    assert _cuentas(validacion) == (0, 0, 0)
    assert _sin_nada_mas(validacion)
    assert not validacion.publicable


def test_br_carga_16_spec003_un_nivel_fuera_de_escala_no_es_sin_calificaciones() -> None:
    # Cambio del 2026-12-07. La fila 3 trae un 5, que es un nivel del archivo fuera de la escala, y las aceptadas no
    # traen ninguno: la carga no se publica, pero con su rechazo de fila y no con SIN_CALIFICACIONES.
    filas = (_fila("99000001", "", "", ""), _fila("99000002", "5", "", ""), _fila("99000003", "", "", ""))
    validacion = _validar(_csv(filas))
    assert validacion.rechazo_de_carga is None
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_FUERA_DE_ESCALA, Efecto.RECHAZA_FILA, 3, "5.1"),)
    assert _cuentas(validacion) == (3, 2, 1)
    assert not validacion.publicable


ENCABEZADO_CSV_SOBRE_100 = tuple(encabezado.replace("Total Pts: 4 ", "Total Pts: 100 ") for encabezado in ENCABEZADO_CSV)


@pytest.mark.parametrize(
    ("valor", "motivo", "encabezado"),
    [
        ("75", Motivo.NIVEL_FUERA_DE_ESCALA, ENCABEZADO_CSV_SOBRE_100),
        ("3,5", Motivo.NIVEL_NO_NUMERICO, ENCABEZADO_CSV),
        ("Needs Grading", Motivo.NIVEL_NO_NUMERICO, ENCABEZADO_CSV),
    ],
)
def test_br_carga_16_niveles_invalidos_y_un_estudiante_sin_nota_dan_sus_rechazos_por_fila(
    valor: str, motivo: Motivo, encabezado: tuple[str, ...]
) -> None:
    # Diez estudiantes con un nivel que no vale y uno retirado con las celdas vacías (cambio del 2026-12-07).
    filas = (*(_fila(f"990000{i:02d}", valor, valor, valor) for i in range(1, 11)), _fila("99000011", "", "", ""))
    validacion = _validar(_csv(filas, encabezado=encabezado))
    assert validacion.rechazo_de_carga is None
    assert validacion.rechazos_de_fila == tuple(
        Rechazo(motivo, Efecto.RECHAZA_FILA, fila, "5.1") for fila in range(2, 12)
    )
    assert _cuentas(validacion) == (11, 1, 10)
    assert [columna.pi_codigo for columna in validacion.columnas] == ["5.1", "5.2", "5.3"]
    # La carga no se publica, y el aviso de puntaje diría que se cargó con notas entre 1 y 4: no se emite.
    assert validacion.avisos == ()
    # Lo que no debe pasar: la fila aceptada no trae niveles, así que la carga no se publica (D-31).
    assert not validacion.publicable


def _avisos_de_puntaje(validacion: Validacion) -> list[str | None]:
    return [aviso.pi_codigo for aviso in validacion.avisos if aviso.motivo == Motivo.PUNTAJE_MAXIMO_DISTINTO]


def test_br_carga_14_columna_de_100_con_notas_de_1_a_4_avisa_y_se_publica() -> None:
    # Lo que debe pasar (cambio del 2026-12-07): el aviso dice la verdad, así que sigue como antes.
    filas = (_fila("99000001", "4", "3", "2"), _fila("99000002", "1", "", "3"))
    validacion = _validar(_csv(filas, encabezado=ENCABEZADO_CSV_SOBRE_100))
    assert validacion.publicable
    assert _avisos_de_puntaje(validacion) == ["5.1", "5.2", "5.3"]


def test_br_carga_14_columna_de_100_con_notas_de_75_a_90_no_avisa_que_se_cargo() -> None:
    # Lo que no debe pasar: el aviso «sus niveles están entre 1 y 4. Se cargó igual» sobre una carga rechazada.
    filas = (*(_fila(f"990000{i:02d}", "75", "80", "90") for i in range(1, 11)), _fila("99000011", "", "", ""))
    validacion = _validar(_csv(filas, encabezado=ENCABEZADO_CSV_SOBRE_100))
    assert not validacion.publicable
    assert _avisos_de_puntaje(validacion) == []


def test_br_carga_14_el_pi_con_notas_no_numericas_no_avisa_al_publicar() -> None:
    # Mezcla: 5.2 trae un NP en la fila 3 y sus demás notas valen 1 a 4. La carga se publica, y el aviso queda
    # solo en los PI cuyas notas están entre 1 y 4.
    filas = (_fila("99000001", "4", "3", "2"), _fila("99000002", "3", "NP", "2"), _fila("99000003", "2", "1", "4"))
    validacion = _validar(_csv(filas, encabezado=ENCABEZADO_CSV_SOBRE_100))
    assert validacion.publicable
    assert [r.pi_codigo for r in validacion.rechazos_de_fila] == ["5.2"]
    assert _avisos_de_puntaje(validacion) == ["5.1", "5.3"]


def test_br_carga_16_un_rechazo_solo_por_codigo_sigue_en_sin_calificaciones() -> None:
    # Un código repetido no es un nivel del archivo: las aceptadas sin niveles siguen dando SIN_CALIFICACIONES.
    filas = (_fila("99000001", "", "", ""), _fila("99000001", "3", "", ""), _fila("99000003", "", "", ""))
    validacion = _validar(_csv(filas))
    assert validacion.rechazo_de_carga == _de_carga(Motivo.SIN_CALIFICACIONES)
    assert _sin_nada_mas(validacion)
    assert not validacion.publicable


def test_br_carga_16_spec003_un_solo_nivel_basta_para_publicar() -> None:
    filas = (_fila("99000001", "", "", ""), _fila("99000002", "", "3", ""), _fila("99000003", "", "", ""))
    validacion = _validar(_csv(filas))
    assert validacion.rechazo_de_carga is None
    assert _cuentas(validacion) == (3, 3, 0)
    assert validacion.publicable


def test_br_carga_16_spec003_si_ninguna_fila_se_acepta_sigue_el_rechazo_de_siempre() -> None:
    # Sin filas aceptadas manda «Ninguna fila se pudo aceptar», no SIN_CALIFICACIONES.
    filas = (_fila("", "", "", ""), _fila("99000002", "5", "", ""), _fila("99000002", "", "", ""))
    validacion = _validar(_csv(filas))
    assert validacion.rechazo_de_carga is None
    assert _cuentas(validacion) == (3, 0, 3)
    assert not validacion.publicable


def test_br_carga_16_spec003_un_nivel_fuera_del_plan_no_cuenta_como_calificacion() -> None:
    contexto = ContextoSeccion(periodo="2026-2", curso_codigo="450002", seccion_codigo="410",
                               plan=(PiDelPlan(51, "5.1"), PiDelPlan(52, "5.2")))
    filas = (_fila("99000001", "", "", "4"), _fila("99000002", "", "", "3"))
    validacion = validar(_csv(filas), contexto)
    assert validacion.rechazo_de_carga == _de_carga(Motivo.SIN_CALIFICACIONES)


# BR-CARGA-18 (corte 2): confirmación de la sección que el archivo no declara.

AVISO_SIN_SECCION = Rechazo(Motivo.SECCION_SIN_DECLARAR, Efecto.AVISO, None, None)


def test_br_carga_18_la_pregunta_nombra_la_seccion_la_asignatura_y_el_periodo_elegidos() -> None:
    otra = ContextoSeccion(periodo="2026-1", curso_codigo="450010", seccion_codigo="412", plan=PLAN)
    with pytest.raises(SeccionSinDeclarar) as error:
        validar(_leido(HOJA1, "notas.xlsx"), otra)
    assert error.value.mensaje == "El archivo no indica su sección. ¿Confirma que es de la sección 412 de 450010 en 2026-1?"


def test_br_carga_18_la_seccion_confirmada_valida_el_archivo_y_deja_el_aviso() -> None:
    validacion = validar(_leido(HOJA1, "notas.xlsx"), CONTEXTO_410, confirmar_seccion=True)

    assert validacion.rechazo_de_carga is None
    assert _cuentas(validacion) == (11, 11, 0)
    assert validacion.avisos.count(AVISO_SIN_SECCION) == 1
    # El aviso de la sección va después de los avisos de las columnas y no tiene fila ni PI.
    assert validacion.avisos[-1] == AVISO_SIN_SECCION
    assert AVISO_5_3 in validacion.avisos


def test_br_carga_18_spec003_un_texto_confirmado_tambien_deja_el_aviso() -> None:
    validacion = validar(_csv(FILAS_CSV, "notas 410.csv"), CONTEXTO_410, confirmar_seccion=True)
    assert validacion.rechazo_de_carga is None
    assert validacion.avisos == (AVISO_SIN_SECCION,)


def test_br_carga_18_la_confirmacion_no_pasa_por_encima_de_una_seccion_declarada_distinta() -> None:
    validacion = validar(_leido(EXPORT_411), CONTEXTO_410, confirmar_seccion=True)
    assert validacion.rechazo_de_carga == _de_carga(Motivo.SECCION_NO_COINCIDE)
    assert validacion.avisos == ()


def test_br_carga_18_en_un_archivo_que_declara_su_seccion_la_confirmacion_no_deja_aviso() -> None:
    confirmada = validar(_leido(CORRECTO), CONTEXTO_410, confirmar_seccion=True)
    assert confirmada == validar(_leido(CORRECTO), CONTEXTO_410)
    assert AVISO_SIN_SECCION not in confirmada.avisos


def test_br_carga_18_13_una_carga_confirmada_rechazada_por_su_estructura_no_guarda_el_aviso(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = generador.con_hoja(generador.sin_columnas(_export(generador), "5.2"), "Hoja1")
    validacion = validar(_libro(generador, export, tmp_path, nombre_archivo="notas.xlsx"), CONTEXTO_410,
                         confirmar_seccion=True)
    assert validacion.rechazo_de_carga == _de_carga(Motivo.PI_DEL_PLAN_AUSENTE, "5.2")
    assert validacion.avisos == ()


def test_br_carga_18_sin_confirmar_la_seccion_el_archivo_sigue_detenido() -> None:
    with pytest.raises(SeccionSinDeclarar):
        validar(_leido(HOJA1, "notas.xlsx"), CONTEXTO_410, confirmar_seccion=False)


# Spec 023, US-289, FR-190 a FR-192. Con el contexto que pide la regla, una celda de PI vacía rechaza la fila con NIVEL_VACIO.

SIN_CELDAS_VACIAS = ContextoSeccion(periodo="2026-2", curso_codigo="450002", seccion_codigo="410", plan=PLAN,
                                    celda_vacia_rechaza_la_fila=False)
CON_LA_REGLA_3 = ContextoSeccion(periodo="2026-2", curso_codigo="450002", seccion_codigo="410", plan=PLAN,
                                 celda_vacia_rechaza_la_fila=True)


@pytest.mark.parametrize("vacia", [None, "   "], ids=["sin_valor", "con_espacios"])
def test_fr_190_con_la_regla_3_una_celda_vacia_rechaza_la_fila_con_nivel_vacio(
    generador: ModuleType, tmp_path: Path, vacia: object
) -> None:
    libro = _libro(generador, generador.con_celda(_export(generador), 3, "5.2", vacia), tmp_path)
    validacion = validar(libro, CON_LA_REGLA_3)
    assert validacion.publicable
    assert _cuentas(validacion) == (11, 10, 1)
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_VACIO, Efecto.RECHAZA_FILA, 3, "5.2"),)
    assert all(fila.fila_origen != 3 for fila in validacion.filas_aceptadas)
    assert _mediciones(validacion) == 30
    assert not any(m.estado_evidencia == "SIN_EVIDENCIA" for f in validacion.filas_aceptadas for m in f.mediciones)


def test_fr_191_sin_la_regla_3_la_misma_celda_vacia_sigue_como_sin_evidencia(generador: ModuleType, tmp_path: Path) -> None:
    libro = _libro(generador, generador.con_celda(_export(generador), 3, "5.2", None), tmp_path)
    por_omision, falso = validar(libro, CONTEXTO_410), validar(libro, SIN_CELDAS_VACIAS)
    assert por_omision == falso and CONTEXTO_410.celda_vacia_rechaza_la_fila is False
    assert _cuentas(por_omision) == (11, 11, 0) and por_omision.rechazos_de_fila == ()


@pytest.mark.parametrize(
    ("primera", "segunda", "motivo", "pi"),
    [(None, "Needs Grading", Motivo.NIVEL_VACIO, "5.1"), ("Needs Grading", None, Motivo.NIVEL_NO_NUMERICO, "5.1"),
     (3, None, Motivo.NIVEL_VACIO, "5.2"), (None, None, Motivo.NIVEL_VACIO, "5.1"),
     (5, None, Motivo.NIVEL_FUERA_DE_ESCALA, "5.1"), (None, 0, Motivo.NIVEL_FUERA_DE_ESCALA, "5.2")],
)
def test_fr_189_manda_la_primera_celda_invalida_en_el_orden_del_plan(
    generador: ModuleType, tmp_path: Path, primera: object, segunda: object, motivo: Motivo, pi: str
) -> None:
    export = _con_celdas(generador, _export(generador), 3, {"5.1": primera, "5.2": segunda})
    validacion = validar(_libro(generador, export, tmp_path), CON_LA_REGLA_3)
    assert validacion.publicable is (motivo is not Motivo.NIVEL_FUERA_DE_ESCALA)
    assert validacion.rechazos_de_fila == (Rechazo(motivo, Efecto.RECHAZA_FILA, 3, pi),)


def test_fr_192_nivel_vacio_no_es_un_motivo_de_nivel_y_el_aviso_del_puntaje_sigue(generador: ModuleType, tmp_path: Path) -> None:
    from abet_carga.validacion import _MOTIVOS_DE_NIVEL

    assert _MOTIVOS_DE_NIVEL == {Motivo.NIVEL_FUERA_DE_ESCALA, Motivo.NIVEL_NO_NUMERICO}
    # El 5.3 declara 20 puntos en el export inventado. Una celda vacía en el 5.3 no deja un nivel fuera de 1 a 4.
    libro = _libro(generador, generador.con_celda(_export(generador), 3, "5.3", None), tmp_path)
    validacion = validar(libro, CON_LA_REGLA_3)
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_VACIO, Efecto.RECHAZA_FILA, 3, "5.3"),)
    assert AVISO_5_3 in validacion.avisos
    # Contraste, un nivel inválido en el mismo PI sí quita el aviso.
    invalido = validar(_libro(generador, generador.con_celda(_export(generador), 3, "5.3", 5), tmp_path), CON_LA_REGLA_3)
    assert AVISO_5_3 not in invalido.avisos


def test_fr_193_una_columna_vacia_en_todas_las_filas_rechaza_la_carga_sin_sin_calificaciones(
    generador: ModuleType, tmp_path: Path
) -> None:
    export = _export(generador)
    for fila in range(2, 13):
        export = generador.con_celda(export, fila, "5.3", None)
    validacion = validar(_libro(generador, export, tmp_path), CON_LA_REGLA_3)
    assert validacion.rechazo_de_carga is None
    assert _cuentas(validacion) == (11, 0, 11)
    assert {r.motivo for r in validacion.rechazos_de_fila} == {Motivo.NIVEL_VACIO}
    assert Motivo.SIN_CALIFICACIONES not in {r.motivo for r in validacion.rechazos_de_fila}


def test_fr_190_la_primera_celda_invalida_es_la_de_la_izquierda_del_archivo_y_no_la_del_plan() -> None:
    """Spec 023, FR-190. Con las columnas del archivo en el orden 5.2, 5.1, 5.3 y el plan en 5.1, 5.2, 5.3, la fila con 5.2 y 5.1
    vacías se rechaza una sola vez, con el PI 5.2, que es el primero de izquierda a derecha en el archivo."""
    columnas = (ColumnaLeida(1, "Username", TipoColumna.CODIGO), ColumnaLeida(2, "5.2", TipoColumna.PI, "5.2"),
                ColumnaLeida(3, "5.1", TipoColumna.PI, "5.1"), ColumnaLeida(4, "5.3", TipoColumna.PI, "5.3"))
    libro = LibroLeido("notas_450002_410.csv", None, columnas, (FilaLeida(2, "99000001", (None, None, 3)),))
    contexto = ContextoSeccion("2026-2", "450002", "410", PLAN, celda_vacia_rechaza_la_fila=True)
    validacion = validar(libro, contexto, confirmar_seccion=True)
    assert validacion.rechazos_de_fila == (Rechazo(Motivo.NIVEL_VACIO, Efecto.RECHAZA_FILA, 2, "5.2"),)
    assert validacion.filas_aceptadas == ()
