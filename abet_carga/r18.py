"""R-18 propuesto de un curso en un periodo, un libro de cinco hojas armado desde la base (spec 016, BR-R18-01 a BR-R18-07).

Las reglas viven en specs/features/r18/r18.spec.md. Este módulo no conoce FastAPI. armar() lee con la conexión y la transacción
que recibe, sin escribir en la base ni confirmar o deshacer, y devuelve el libro en bytes junto con los números de las
secciones incluidas y omitidas, para la línea de registro de la ruta 22 GET /api/resumen-curso/r18.xlsx.

1. Mientras no llegue la plantilla oficial del R-18 de la carrera (D-72), el libro es una propuesta armada con openpyxl, sin
   plantilla, con las hojas «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora» y «Constancia», en ese
   orden. La celda A1 de cada hoja dice MARCA, las cabeceras de cada tabla empiezan en la fila 2, y el título y el asunto de
   las propiedades del libro dicen «R-18 propuesto».
2. Las cifras salen de resultados.cifras_del_curso(), la función que comparten la ruta 20 y este libro (AD-177), y los conteos
   de secciones, los porcentajes y la meta del curso de resultados.resumen_sobre(), así que las dos salidas coinciden. Una
   cifra nula queda como celda vacía y nunca como 0 (D-73).
3. Las acciones salen solo de la declaración vigente de cada carga, la de mayor declaracion_id, y nunca del borrador. Un PI sin
   calificados no lleva fila (BR-MEJORA-04), y una sección con carga publicada y sin declaración completa aparece con una sola
   fila Pendiente, sin causa ni acción, mientras sus cifras entran (D-74).
4. El libro no lleva códigos de estudiante, correos, nombres de profesores ni declarada_por. Todo texto pasa por
   abet_carga/celdas.py, que lo guarda como texto, con prefijo de comilla si empieza por «=», «+», «-» o «@».
5. «Constancia» dice el periodo, la asignatura, el origen de las cifras, la versión de la API y, por cada sección, su carga, la
   carrera de la carga, el código del conjunto de reglas y el motivo de la omisión o de la declaración pendiente
   (SIN_CARGA_PUBLICADA o DECLARACION_PENDIENTE, sin el tope de la plantilla del R-17).
6. Un curso con cargas PUBLICADA de más de una carrera lanza CursoDeVariasCarreras, y uno sin ninguna carga publicada, SinR18Listo.
   Dos libros armados sin cambios en la base traen las mismas celdas, salvo «Generado en» de la hoja «Curso».
"""

from __future__ import annotations

import io
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import psycopg
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet
from psycopg.rows import dict_row

import abet_carga
from abet_carga import celdas, resultados
from abet_carga.constancia import HORA_DE_LIMA

MARCA = "PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera."
TITULO = "R-18 propuesto"
AUTOR = "ABET_SIS_MED"
FUENTE = "Calibri"
HOJAS = ("Curso", "Indicadores del curso", "Por sección", "Acciones de mejora", "Constancia")
ORIGEN = "abet.v_r17_por_pi"
TIPOS = {"OPORTUNIDAD_MEJORA": "Oportunidad de mejora", "BUENA_PRACTICA": "Buena práctica"}
ENCABEZADOS_DEL_CURSO = ("SO", "PI", "Nivel esperado", "Meta (%)", "Nivel 1", "Nivel 2", "Nivel 3", "Nivel 4", "Sin evidencia",
                         "Total", "Calificados", "Logrados", "Logro sobre calificados (%)", "En la meta",
                         "Secciones en la meta", "Secciones debajo de la meta", "Secciones sin dato", "Provisional")
ENCABEZADOS_POR_SECCION = ("SO", "PI", "Sección", "Estado", "Nivel esperado", "Meta (%)", "Nivel 1", "Nivel 2", "Nivel 3",
                           "Nivel 4", "Sin evidencia", "Calificados", "Logrados", "Logro sobre calificados (%)", "En la meta")
ENCABEZADOS_DE_ACCIONES = ("SO", "PI", "Sección", "Tipo", "Causa", "Acción", "Logro declarado (%)", "Meta declarada (%)",
                           "Semáforo", "Declarada en", "Estado de la declaración")
ENCABEZADOS_DE_LA_CONSTANCIA = ("Sección", "Carga", "Carrera", "Conjunto de reglas", "Motivo")
SIN_CARGA_PUBLICADA = "SIN_CARGA_PUBLICADA"
DECLARACION_PENDIENTE = "DECLARACION_PENDIENTE"

# Las cargas PUBLICADA de las secciones dadas, con su carrera y el código de su conjunto de reglas.
_CARGAS = """
SELECT c.seccion_id, c.carga_id, ca.codigo AS carrera, ca.nombre AS carrera_nombre, cr.version AS conjunto
FROM abet.carga c
JOIN abet.carrera ca         ON ca.carrera_id = c.carrera_id
JOIN abet.conjunto_reglas cr ON cr.conjunto_reglas_id = c.conjunto_reglas_id
WHERE c.seccion_id = ANY(CAST(%s AS int[])) AND c.estado = 'PUBLICADA'
"""
# La declaración vigente de una carga y cuándo se declaró.
_VIGENTE = """
SELECT declaracion_id, declarada_en FROM abet.mejora_declaracion WHERE carga_id = %s ORDER BY declaracion_id DESC LIMIT 1
"""
# Cada PI de la carga con su registro en la declaración vigente, si lo tiene, y si tiene calificados.
_ANALISIS = """
SELECT p.so_numero AS so, p.codigo AS pi, d.tipo, d.causa, d.accion, d.logro_pct, d.meta_pct, d.semaforo,
       EXISTS (SELECT 1 FROM abet.medicion m
               WHERE m.carga_columna_id = cc.carga_columna_id AND m.estado_evidencia = 'CALIFICADO') AS con_calificados
FROM abet.carga_columna cc
JOIN abet.pi p ON p.pi_id = cc.pi_id
LEFT JOIN abet.mejora_declaracion_pi d ON d.pi_id = cc.pi_id AND d.declaracion_id = %(vigente)s
WHERE cc.carga_id = %(carga)s
ORDER BY p.so_numero, p.numero
"""


class R18NoDisponible(Exception):
    """El curso no tiene R-18 propuesto, y la ruta 22 lo responde con un 409."""


class SinR18Listo(R18NoDisponible):
    """Ninguna sección del curso tiene una carga PUBLICADA, o el curso no está al alcance de la cuenta."""


class CursoDeVariasCarreras(R18NoDisponible):
    """Las cargas PUBLICADA del curso en el periodo son de más de una carrera, y el R-18 propuesto no las mezcla (J-112)."""


@dataclass(frozen=True)
class R18:
    """El libro ya guardado en bytes y los números de las secciones que entraron y las que se omitieron."""

    contenido: bytes
    incluidas: list[str]
    omitidas: list[str]


def armar(conexion: psycopg.Connection, periodo: str, asignatura: str, asignatura_nombre: str,
          secciones: Sequence[tuple[int, str]], ahora: datetime | None = None) -> R18:
    """Arma el R-18 propuesto de las secciones dadas, que son las que la cuenta ve del curso en el periodo.

    secciones trae el seccion_id y el número de cada una, en el orden en que salen en el libro. Se llama dentro de la
    transacción READ ONLY y REPEATABLE READ de la ruta, y no escribe. Lanza SinR18Listo o CursoDeVariasCarreras.
    """
    ids = [seccion_id for seccion_id, _ in secciones]
    with conexion.cursor(row_factory=dict_row) as cursor:
        cargas = {f["seccion_id"]: f for f in cursor.execute(_CARGAS, (ids,)).fetchall()}
    if len({c["carrera"] for c in cargas.values()}) > 1:
        raise CursoDeVariasCarreras
    if not cargas:
        raise SinR18Listo
    cifras = resultados.cifras_del_curso(conexion, secciones)
    indicadores = resultados.resumen_sobre(cifras, secciones)
    acciones = {seccion_id: _acciones(conexion, carga["carga_id"]) for seccion_id, carga in cargas.items()}
    libro = Workbook()
    libro.remove(libro.active)
    hojas = {nombre: libro.create_sheet(nombre) for nombre in HOJAS}
    for hoja in hojas.values():
        celdas.escribir(hoja, "A1", MARCA)
    ahora = ahora or datetime.now(HORA_DE_LIMA)
    carrera = next(iter(cargas.values()))["carrera_nombre"]
    _hoja_curso(hojas["Curso"], periodo, asignatura, asignatura_nombre, carrera, len(secciones), len(cargas),
                any(i["provisional"] for i in indicadores), ahora)
    _hoja_indicadores(hojas["Indicadores del curso"], indicadores)
    _hoja_por_seccion(hojas["Por sección"], indicadores, cifras, secciones)
    _hoja_acciones(hojas["Acciones de mejora"], secciones, cargas, acciones)
    _hoja_constancia(hojas["Constancia"], periodo, asignatura, secciones, cargas, acciones)
    _propiedades(libro, ahora)
    salida = io.BytesIO()
    libro.save(salida)
    return R18(salida.getvalue(), [n for s, n in secciones if s in cargas], [n for s, n in secciones if s not in cargas])


# Lectura de la declaración vigente

@dataclass(frozen=True)
class _Acciones:
    """La declaración vigente de una carga, o None en filas si falta o está incompleta (estado Pendiente)."""

    filas: list[dict[str, Any]] | None
    declarada_en: str | None


def _acciones(conexion: psycopg.Connection, carga_id: int) -> _Acciones:
    with conexion.cursor(row_factory=dict_row) as cursor:
        vigente = cursor.execute(_VIGENTE, (carga_id,)).fetchone()
        if vigente is None:
            return _Acciones(None, None)
        pis = cursor.execute(_ANALISIS, {"vigente": vigente["declaracion_id"], "carga": carga_id}).fetchall()
    if any(pi["con_calificados"] and pi["tipo"] is None for pi in pis):
        return _Acciones(None, None)
    fecha = vigente["declarada_en"].astimezone(HORA_DE_LIMA).date().isoformat()
    return _Acciones([pi for pi in pis if pi["con_calificados"] and pi["tipo"] is not None], fecha)


# Hojas

def _cifra(valor: Any) -> float | None:
    return float(valor) if valor is not None else None


def _si_no(valor: bool | None) -> str | None:
    return None if valor is None else ("Sí" if valor else "No")


def _encabezado(hoja: Worksheet, fila: int, nombres: Sequence[str]) -> None:
    for columna, nombre in enumerate(nombres, start=1):
        celdas.escribir(hoja, f"{get_column_letter(columna)}{fila}", nombre)
        hoja.cell(row=fila, column=columna).font = Font(name=FUENTE, bold=True)
        hoja.cell(row=fila, column=columna).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)


def _fila(hoja: Worksheet, fila: int, valores: Sequence[object], formatos: dict[int, str] | None = None) -> None:
    for columna, valor in enumerate(valores, start=1):
        celdas.escribir(hoja, f"{get_column_letter(columna)}{fila}", valor, (formatos or {}).get(columna))


def _anchos(hoja: Worksheet, anchos: Sequence[float]) -> None:
    for columna, ancho in enumerate(anchos, start=1):
        hoja.column_dimensions[get_column_letter(columna)].width = ancho
    hoja["A1"].font = Font(name=FUENTE, bold=True)


def _hoja_curso(hoja: Worksheet, periodo: str, asignatura: str, nombre: str, carrera: str, secciones: int, publicadas: int,
                provisional: bool, ahora: datetime) -> None:
    _encabezado(hoja, 2, ("Campo", "Valor"))
    datos = [("Documento", "R-18 por asignatura (propuesta)"), ("Carrera", carrera), ("Periodo", periodo),
             ("Código", asignatura), ("Asignatura", nombre), ("Secciones del curso", secciones),
             ("Secciones con carga publicada", publicadas), ("Indicadores provisionales", _si_no(provisional)),
             ("Generado en", ahora.strftime("%Y-%m-%d %H:%M:%S") + " (hora de Lima)")]
    for numero, par in enumerate(datos, start=3):
        _fila(hoja, numero, par)
    _anchos(hoja, (34, 60))


def _hoja_indicadores(hoja: Worksheet, indicadores: list[dict[str, Any]]) -> None:
    _encabezado(hoja, 2, ENCABEZADOS_DEL_CURSO)
    for numero, i in enumerate(indicadores, start=3):
        curso, conteo = i["curso"], i["conteo_secciones"]
        _fila(hoja, numero, [i["so"], i["pi"], i["nivel_esperado"], i["meta_pct"], *curso["estudiantes_por_nivel"],
                             curso["sin_evidencia"], curso["total"], curso["calificados"], curso["logrados"],
                             curso["pct_sobre_calificados"], _si_no(curso["en_meta"]), conteo["en_meta"],
                             conteo["debajo_de_la_meta"], conteo["sin_dato"], _si_no(i["provisional"])],
              {4: "0.0", 13: "0.0"})
    _anchos(hoja, [6, 8, 10, 10, *([9] * 4), 10, 8, 11, 10, 14, 10, 12, 14, 12, 12])


def _hoja_por_seccion(hoja: Worksheet, indicadores: list[dict[str, Any]], cifras: resultados.CifrasDelCurso,
                      secciones: Sequence[tuple[int, str]]) -> None:
    _encabezado(hoja, 2, ENCABEZADOS_POR_SECCION)
    numero = 3
    for i in indicadores:
        for seccion_id, de_la_seccion in secciones:
            fila = cifras.por_seccion.get((seccion_id, i["so"], i["pi"]))
            if fila is None:
                valores: list[object] = [i["so"], i["pi"], de_la_seccion, "Sin carga", *([None] * 11)]
            else:
                logro = fila["pct_logro_sobre_calificados"]
                valores = [i["so"], i["pi"], de_la_seccion, "Publicada", fila["nivel_esperado"], _cifra(fila["meta_logro_pct"]),
                           fila["n_nivel_1"], fila["n_nivel_2"], fila["n_nivel_3"], fila["n_nivel_4"],
                           fila["n_sin_evidencia"], fila["n_total"] - fila["n_sin_evidencia"],
                           fila["n_esperado_o_superior"], _cifra(logro),
                           _si_no(resultados.en_meta(logro, fila["meta_logro_pct"]))]
            _fila(hoja, numero, valores, {6: "0.0", 14: "0.0"})
            numero += 1
    _anchos(hoja, [6, 8, 10, 12, 10, 10, 9, 9, 9, 9, 10, 11, 10, 14, 10])


def _hoja_acciones(hoja: Worksheet, secciones: Sequence[tuple[int, str]], cargas: dict[int, dict[str, Any]],
                   acciones: dict[int, _Acciones]) -> None:
    _encabezado(hoja, 2, ENCABEZADOS_DE_ACCIONES)
    numero = 3
    for seccion_id, de_la_seccion in secciones:
        if seccion_id not in cargas:
            continue
        declaracion = acciones[seccion_id]
        if declaracion.filas is None:
            _fila(hoja, numero, [None, None, de_la_seccion, *([None] * 7), "Pendiente"])
            numero += 1
            continue
        for fila in declaracion.filas:
            _fila(hoja, numero, [fila["so"], fila["pi"], de_la_seccion, TIPOS[fila["tipo"]], fila["causa"], fila["accion"],
                                 _cifra(fila["logro_pct"]), _cifra(fila["meta_pct"]), fila["semaforo"],
                                 declaracion.declarada_en, "Vigente"], {7: "0.0", 8: "0.0"})
            numero += 1
    for fila in hoja.iter_rows(min_row=3, min_col=5, max_col=6):
        for celda in fila:
            celda.alignment = Alignment(wrap_text=True, vertical="top")
    _anchos(hoja, [6, 8, 10, 22, 50, 50, 12, 12, 10, 13, 18])


def _hoja_constancia(hoja: Worksheet, periodo: str, asignatura: str, secciones: Sequence[tuple[int, str]],
                     cargas: dict[int, dict[str, Any]], acciones: dict[int, _Acciones]) -> None:
    _encabezado(hoja, 2, ("Campo", "Valor"))
    datos = [("Documento", "Constancia del R-18 propuesto"), ("Periodo", periodo), ("Asignatura", asignatura),
             ("Origen de las cifras", ORIGEN), ("Versión de la API", abet_carga.__version__), ("Aviso", MARCA)]
    for numero, par in enumerate(datos, start=3):
        _fila(hoja, numero, par)
    inicio = 3 + len(datos) + 1
    _encabezado(hoja, inicio, ENCABEZADOS_DE_LA_CONSTANCIA)
    for numero, (seccion_id, de_la_seccion) in enumerate(secciones, start=inicio + 1):
        carga = cargas.get(seccion_id)
        if carga is None:
            _fila(hoja, numero, [de_la_seccion, None, None, None, SIN_CARGA_PUBLICADA])
        else:
            motivo = DECLARACION_PENDIENTE if acciones[seccion_id].filas is None else None
            _fila(hoja, numero, [de_la_seccion, carga["carga_id"], carga["carrera"], carga["conjunto"], motivo])
    _anchos(hoja, (34, 60, 12, 24, 26))


def _propiedades(libro: Workbook, ahora: datetime) -> None:
    libro.properties.title = TITULO
    libro.properties.subject = TITULO
    libro.properties.creator = AUTOR
    libro.properties.lastModifiedBy = AUTOR
    # openpyxl guarda las fechas de las propiedades en hora universal y sin huso.
    libro.properties.created = ahora.astimezone(timezone.utc).replace(tzinfo=None)
