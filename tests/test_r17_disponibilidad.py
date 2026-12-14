"""Pruebas de r17.disponibilidad(), la función de BR-R17-16 (spec 012, US-111, T020).

disponibilidad() dice si el R-17 de una carga sale y, si no, por qué, sin cargar la plantilla ni armar el libro, y
r17.generar() la llama antes de armarlo, así que la ruta 7, la ruta 17 y la ruta 19 dicen lo mismo. Cada prueba nombra
la regla que comprueba, con lo que debe pasar y lo que no debe pasar (AGENTS.md, regla 8). Las bases son desechables
(tests/base_desechable.py), parten de los datos sintéticos de la 410 y nunca tocan localhost:5432.
"""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest

from abet_carga import r17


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
PIS_410 = ("5.1", "5.2", "5.3")
LISTO = r17.Disponibilidad(True, None)
SIN_CARGA = r17.Disponibilidad(False, "SIN_CARGA_PUBLICADA")
SUPERA = r17.Disponibilidad(False, "SUPERA_PLANTILLA")
PENDIENTE = r17.Disponibilidad(False, "DECLARACION_PENDIENTE")


class _CursorQueAnota(psycopg.Cursor):
    """Cursor que anota cada sentencia de la conexión, para ver que disponibilidad() solo lee."""

    anotadas: list[str] = []

    def execute(self, query: Any, params: Any = None, **opciones: Any) -> Any:  # type: ignore[override]
        _CursorQueAnota.anotadas.append(str(query).strip())
        return super().execute(query, params, **opciones)


@pytest.fixture(scope="module")
def base_disponible(base_desechable: ModuleType) -> Iterator[tuple[Any, dict[str, int]]]:
    """Base con una carga PUBLICADA en cada estado que decide la disponibilidad y una RECHAZADA."""
    with base_desechable.abierta(datos_2026_2=False, despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as base:
        with psycopg.connect(base.conexion) as conexion:
            ids = {"lista": CARGAS.preparar_410(conexion)}
            CARGAS.declarar(conexion, ids["lista"])

            def publicar(numero: str, desde: int) -> int:
                return CARGAS.publicar(
                    conexion, asignatura="450002", numero=numero, pis=list(PIS_410),
                    nombre_archivo=f"export_450002_{numero}.xlsx", hoja=f"gc_SINTETICO_20262_450002_{numero}_f",
                    filas=CARGAS.filas_inventadas(3, desde=desde, niveles=(2, 2, 2)))

            # Sin ninguna declaración.
            ids["sin_nada"] = publicar("411", 99000951)
            # Con un borrador de la causa y la acción, pero sin declararlo.
            ids["solo_borrador"] = publicar("412", 99000961)
            conexion.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) "
                             "SELECT carga_id, 1, subida_por FROM abet.carga WHERE carga_id = %s",
                             (ids["solo_borrador"],))
            conexion.execute("INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion) "
                             "SELECT carga_id, pi_id, 'Una causa inventada.', 'Una acción inventada.' "
                             "FROM abet.carga_columna WHERE carga_id = %s", (ids["solo_borrador"],))
            # Declarada con dos de sus tres PI.
            ids["incompleta"] = publicar("413", 99000971)
            CARGAS.declarar(conexion, ids["incompleta"], pis=["5.1", "5.2"])
            # Una declaración completa seguida de otra vigente a la que le falta un PI.
            ids["vigente_incompleta"] = publicar("415", 99000981)
            CARGAS.declarar(conexion, ids["vigente_incompleta"])
            CARGAS.declarar(conexion, ids["vigente_incompleta"], pis=["5.1"])
            # Una carga rechazada de la 410, que no es la PUBLICADA.
            ids["rechazada"] = CARGAS.rechazar(
                conexion, motivo="PI_DEL_PLAN_AUSENTE", pi="5.2", nombre_archivo="sin_5_2_410.xlsx")
            # Con tres PI, 142 y 143 mediciones salen, porque desde BR-R17-08 (2026-12-06) la tabla se amplía hacia abajo.
            # El plan de 450012 tiene cuatro PI, que caben desde la ampliación del R-17 a cinco PI (2026-12-03).
            ids["142"] = CARGAS.publicar(
                conexion, asignatura="450020", numero="302", pis=["1.1"], nombre_archivo="export_450020_302.xlsx",
                hoja="gc_SINTETICO_20262_450020_302_f", filas=CARGAS.filas_inventadas(142, desde=99000501, niveles=(3,)))
            ids["143"] = CARGAS.publicar(
                conexion, asignatura="450020", numero="303", pis=["1.1"], nombre_archivo="export_450020_303.xlsx",
                hoja="gc_SINTETICO_20262_450020_303_f", filas=CARGAS.filas_inventadas(143, desde=99000701, niveles=(3,)))
            CARGAS.plan(conexion, "450012", ["2.1", "2.2", "7.1", "7.2"])
            ids["cuatro_pi"] = CARGAS.publicar(
                conexion, asignatura="450012", numero="401", pis=["2.1", "2.2", "7.1", "7.2"],
                nombre_archivo="export_450012_401.xlsx", hoja="gc_SINTETICO_20262_450012_401_f",
                filas=CARGAS.filas_inventadas(1, desde=99000421, niveles=(3, 3, 3, 3)))
            # Una de seis PI, que cabe desde BR-R17-08 (2026-12-07), y una de siete, que la plantilla no admite, sin
            # declaración, para ver qué motivo manda. 450024 tributa los SO 1 y 7, y la base desechable le suma el SO 2.
            pis_6 = ["2.1", "2.2", "3.1", "3.2", "6.1", "6.2"]
            CARGAS.plan(conexion, "450026", pis_6)
            ids["seis_pi"] = CARGAS.publicar(
                conexion, asignatura="450026", numero="401", pis=pis_6, nombre_archivo="export_450026_401.xlsx",
                hoja="gc_SINTETICO_20262_450026_401_f", filas=CARGAS.filas_inventadas(3, desde=99000901, niveles=(3,) * 6))
            conexion.execute(
                "INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id, instrumento_id) "
                "SELECT o.catalogo_version_id, d.asignatura_id, o.so_id, o.instrumento_id "
                "FROM abet.asignatura_so o JOIN abet.asignatura x ON x.asignatura_id = o.asignatura_id "
                "AND x.codigo = '450026' JOIN abet.so s ON s.so_id = o.so_id AND s.numero = 2, abet.asignatura d "
                "WHERE d.codigo = '450024' ON CONFLICT DO NOTHING")
            pis_7 = ["1.1", "1.2", "1.3", "2.1", "2.2", "7.1", "7.2"]
            CARGAS.plan(conexion, "450024", pis_7)
            ids["supera_sin_declaracion"] = CARGAS.publicar(
                conexion, asignatura="450024", numero="401", pis=pis_7, nombre_archivo="export_450024_401.xlsx",
                hoja="gc_SINTETICO_20262_450024_401_f", filas=CARGAS.filas_inventadas(3, desde=99000911, niveles=(3,) * 7))
            for clave in ("142", "143", "cuatro_pi", "seis_pi"):
                CARGAS.declarar(conexion, ids[clave])
        yield base, ids


def _disponibilidad(base: Any, carga_id: int | None, **opciones: Any) -> r17.Disponibilidad:
    with psycopg.connect(base.conexion_app) as conexion:
        return r17.disponibilidad(conexion, carga_id, **opciones)


CASOS = {
    "lista": LISTO, "142": LISTO, "sin_nada": PENDIENTE, "solo_borrador": PENDIENTE, "incompleta": PENDIENTE,
    "vigente_incompleta": PENDIENTE, "rechazada": SIN_CARGA, "143": LISTO, "cuatro_pi": LISTO, "seis_pi": LISTO,
    "supera_sin_declaracion": SUPERA,
}


# BR-R17-16: qué dice la función de cada carga.

@pytest.mark.parametrize("caso", sorted(CASOS))
def test_br_r17_16_cada_carga_trae_su_listo_y_su_motivo(base_disponible: tuple[Any, dict[str, int]], caso: str) -> None:
    base, ids = base_disponible
    resultado = _disponibilidad(base, ids[caso])
    assert resultado == CASOS[caso]
    # Listo y motivo no se contradicen, y un motivo nunca sale con listo verdadero.
    assert resultado.listo == (resultado.motivo is None)


def test_br_r17_16_mas_de_142_estudiantes_ya_no_dan_supera_plantilla(base_disponible: tuple[Any, dict[str, int]]) -> None:
    """BR-R17-08 (2026-12-06 y matriz del 2026-12-14). La tabla mide lo que trae la carga, así que 143 salen igual que 142."""
    base, ids = base_disponible
    assert _disponibilidad(base, ids["142"]) == LISTO
    assert _disponibilidad(base, ids["143"]) == LISTO
    assert not hasattr(r17, "MEDICIONES_DE_LA_PLANTILLA") and not hasattr(r17, "ampliar_tabla")


def test_br_r17_16_seis_pi_caben_y_siete_siguen_en_supera_plantilla(base_disponible: tuple[Any, dict[str, int]]) -> None:
    base, ids = base_disponible
    assert r17.TOPE_DE_PI == 6
    assert _disponibilidad(base, ids["seis_pi"]) == LISTO
    assert _disponibilidad(base, ids["supera_sin_declaracion"]) == SUPERA


def test_br_r17_16_cuatro_pi_caben_y_mas_pi_que_el_tope_no_caben(
    base_disponible: tuple[Any, dict[str, int]], monkeypatch: pytest.MonkeyPatch,
) -> None:
    """El R-17 amplía sus bloques hasta seis PI (BR-R17-08, 2026-12-07), así que una carga de cuatro sale lista."""
    base, ids = base_disponible
    assert r17.TOPE_DE_PI == 6
    assert _disponibilidad(base, ids["cuatro_pi"]) == LISTO
    # Con el tope bajado a tres, la misma carga ya no cabe, como una de siete PI con el tope real.
    monkeypatch.setattr(r17, "TOPE_DE_PI", 3)
    assert _disponibilidad(base, ids["cuatro_pi"]) == SUPERA


def test_br_r17_16_sin_carga_publicada_el_motivo_es_sin_carga_y_no_lee_la_base(
    base_disponible: tuple[Any, dict[str, int]],
) -> None:
    base, _ = base_disponible
    _CursorQueAnota.anotadas = []
    with psycopg.connect(base.conexion_app, cursor_factory=_CursorQueAnota) as conexion:
        assert r17.disponibilidad(conexion, None) == SIN_CARGA
    assert _CursorQueAnota.anotadas == []


def test_br_r17_16_una_carga_que_no_existe_no_tiene_r17_listo(base_disponible: tuple[Any, dict[str, int]]) -> None:
    base, ids = base_disponible
    assert _disponibilidad(base, max(ids.values()) + 1000) == SIN_CARGA


def test_br_r17_16_un_motivo_anterior_manda_sobre_uno_posterior(base_disponible: tuple[Any, dict[str, int]]) -> None:
    """La carga que no cabe y no está declarada dice SUPERA_PLANTILLA, como el 422 de la ruta 7, y no la declaración."""
    base, ids = base_disponible
    assert _disponibilidad(base, ids["supera_sin_declaracion"]) == SUPERA
    # Una carga rechazada tampoco tiene declaración y dice SIN_CARGA_PUBLICADA, como el 409 de la ruta 7.
    assert _disponibilidad(base, ids["rechazada"]) == SIN_CARGA


def test_br_r17_16_sin_exigir_la_declaracion_la_carga_sin_declarar_sale_lista(
    base_disponible: tuple[Any, dict[str, int]],
) -> None:
    """exigir_declaracion=False es la opción del ensayo de la capacitación, y no cambia los demás motivos."""
    base, ids = base_disponible
    assert _disponibilidad(base, ids["sin_nada"], exigir_declaracion=False) == LISTO
    assert _disponibilidad(base, ids["supera_sin_declaracion"], exigir_declaracion=False) == SUPERA
    assert _disponibilidad(base, ids["rechazada"], exigir_declaracion=False) == SIN_CARGA
    # Por omisión la declaración se exige (BR-R17-12).
    assert _disponibilidad(base, ids["sin_nada"]) == PENDIENTE


def test_br_r17_16_una_base_anterior_a_v1_15_dice_declaracion_pendiente_y_no_falla(
    base_desechable: ModuleType,
) -> None:
    with base_desechable.abierta(hasta=(1, 14), datos_2026_2=False,
                                 despues=[CARGAS.SINTETICOS, base_desechable.DATOS_2026_2]) as anterior:
        with psycopg.connect(anterior.conexion) as conexion:
            carga_id = CARGAS.preparar_410(conexion)
            assert conexion.execute("SELECT to_regclass('abet.mejora_declaracion')").fetchone() == (None,)
        assert _disponibilidad(anterior, carga_id) == PENDIENTE


# BR-R17-16: la comprobación no arma ningún libro, no escribe y no lee datos de personas.

def test_br_r17_16_la_comprobacion_no_carga_la_plantilla_ni_arma_el_libro(
    base_disponible: tuple[Any, dict[str, int]], monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    base, ids = base_disponible

    def prohibido(*_: Any, **__: Any) -> None:
        raise AssertionError("disponibilidad() no arma libros ni abre la plantilla")

    for nombre in ("_libro", "load_workbook", "Workbook"):
        monkeypatch.setattr(r17, nombre, prohibido)
    monkeypatch.setattr(r17.constancia, "armar", prohibido)
    monkeypatch.setattr(r17, "PLANTILLA", tmp_path / "no_existe.xlsx")
    monkeypatch.chdir(tmp_path)
    for caso in CASOS:
        assert _disponibilidad(base, ids[caso]) == CASOS[caso]
    assert list(tmp_path.iterdir()) == []


def test_br_r17_16_la_comprobacion_solo_lee_y_no_pide_nombres_ni_correos(
    base_disponible: tuple[Any, dict[str, int]],
) -> None:
    base, ids = base_disponible
    _CursorQueAnota.anotadas = []
    with psycopg.connect(base.conexion_app, cursor_factory=_CursorQueAnota) as conexion:
        for caso in ("lista", "sin_nada", "143", "supera_sin_declaracion", "rechazada"):
            r17.disponibilidad(conexion, ids[caso])
    anotadas = _CursorQueAnota.anotadas
    assert anotadas, "la comprobación no leyó nada"
    assert all(sentencia.upper().startswith(("SELECT", "WITH")) for sentencia in anotadas), anotadas
    texto = " ".join(anotadas).lower()
    for prohibido in ("usuario_autorizado", "estudiante", "correo", "nombre", "insert", "update", "delete"):
        assert prohibido not in texto, prohibido


def test_br_r17_16_no_cierra_ni_deshace_la_transaccion_de_quien_la_llama(
    base_disponible: tuple[Any, dict[str, int]],
) -> None:
    base, ids = base_disponible
    with psycopg.connect(base.conexion_app) as conexion:
        conexion.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        r17.disponibilidad(conexion, ids["lista"])
        assert conexion.info.transaction_status == psycopg.pq.TransactionStatus.INTRANS
        assert conexion.execute("SHOW transaction_read_only").fetchone() == ("on",)


# BR-R17-16: la ruta 7 y la función dicen lo mismo, con los mismos mensajes y códigos.

@pytest.mark.parametrize("caso", sorted(CASOS))
def test_br_r17_16_generar_responde_lo_que_dice_disponibilidad(
    base_disponible: tuple[Any, dict[str, int]], tmp_path: Path, caso: str,
) -> None:
    base, ids = base_disponible
    esperado = CASOS[caso]
    with psycopg.connect(base.conexion_app) as conexion:
        if esperado.listo:
            assert r17.generar(conexion, ids[caso], tmp_path).exists()
            return
        with pytest.raises(r17.R17NoDisponible) as error:
            r17.generar(conexion, ids[caso], tmp_path)
    assert type(error.value) is r17.RAZONES[esperado.motivo]
    assert list(tmp_path.iterdir()) == []


def test_br_r17_16_los_motivos_conservan_los_mensajes_y_los_codigos_de_la_ruta_7() -> None:
    assert {motivo: (clase.mensaje, clase.codigo_http) for motivo, clase in r17.RAZONES.items()} == {
        "SIN_CARGA_PUBLICADA": ("La carga no está publicada y no tiene R-17.", 409),
        "SUPERA_PLANTILLA": ("La sección supera las filas de la plantilla del R-17.", 422),
        "DECLARACION_PENDIENTE": (
            "Complete la causa y la acción de cada indicador en la página de la carga antes de descargar el R-17.",
            409),
    }
    assert r17.RAZONES["SIN_CARGA_PUBLICADA"] is r17.CargaNoPublicada
    assert r17.RAZONES["SUPERA_PLANTILLA"] is r17.SeccionSuperaPlantilla
    assert r17.RAZONES["DECLARACION_PENDIENTE"] is r17.DeclaracionPendiente


def test_br_r17_16_el_objeto_es_inmutable_y_solo_trae_listo_y_motivo() -> None:
    disponible = r17.Disponibilidad(False, "SUPERA_PLANTILLA")
    assert (disponible.listo, disponible.motivo) == (False, "SUPERA_PLANTILLA")
    with pytest.raises(AttributeError):
        disponible.listo = True  # type: ignore[misc]
    assert set(vars(disponible)) == {"listo", "motivo"}
