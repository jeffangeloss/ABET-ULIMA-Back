"""R-18 propuesto de un curso en un periodo, un libro de seis hojas armado desde la base (spec 016, BR-R18-01 a BR-R18-07, y spec 017, BR-R18-08 a BR-R18-15).

Las reglas viven en specs/features/r18/r18.spec.md. Este módulo no conoce FastAPI. armar() lee con la conexión y la transacción
que recibe, sin escribir en la base ni confirmar o deshacer, y devuelve el libro en bytes junto con los números de las
secciones incluidas y omitidas, para la línea de registro de la ruta 22 GET /api/resumen-curso/r18.xlsx.

1. Mientras no llegue la plantilla oficial del R-18 de la carrera (D-72), el libro es una propuesta armada con openpyxl, sin
   plantilla, con las hojas «Curso», «Indicadores del curso», «Por sección», «Acciones de mejora», «Síntesis por PI» y
   «Constancia», en ese orden. La celda A1 de cada hoja dice MARCA, las cabeceras de cada tabla empiezan en la fila 2, salvo
   en «Síntesis por PI», que abre con los totales del curso, y el título y el asunto de las propiedades del libro dicen
   «R-18 propuesto».
2. Las cifras salen de resultados.cifras_del_curso(), la función que comparten la ruta 20 y este libro (AD-177), y los conteos
   de secciones, los porcentajes y la meta del curso de resultados.resumen_sobre(), así que las dos salidas coinciden. Una
   cifra nula queda como celda vacía y nunca como 0 (D-73).
3. Las acciones salen solo de la declaración vigente de cada carga, la de mayor declaracion_id, y nunca del borrador. Un PI sin
   calificados no lleva fila (BR-MEJORA-04), y una sección con carga publicada y sin declaración completa aparece con una sola
   fila Pendiente, sin causa ni acción, mientras sus cifras entran (D-74). La hoja suma al final las columnas «Categorías de
   la causa» y «Categorías de la acción», con los nombres del catálogo de abet_carga/categorias.py unidos por «; » y
   «Sin clasificar» si la lista está vacía (BR-R18-08).
4. El libro no lleva códigos de estudiante, correos, nombres de profesores ni declarada_por. Todo texto pasa por
   abet_carga/celdas.py, que lo guarda como texto, con prefijo de comilla si empieza por «=», «+», «-» o «@».
5. «Constancia» dice el periodo, la asignatura, el origen de las cifras, la versión de la API y, por cada sección, su carga, la
   carrera de la carga, el código del conjunto de reglas y el motivo de la omisión o de la declaración pendiente
   (SIN_CARGA_PUBLICADA o DECLARACION_PENDIENTE, sin el tope de la plantilla del R-17).
6. «Síntesis por PI» abre con los totales del curso y sigue con un bloque por PI del plan, que sigue la sección III del R-18
   oficial de Industrial: el instrumento, el porcentaje que cumple y la meta de las cifras del curso, el «Plan de acción»
   (R18_LOGRADO o R18_NO_LOGRADO), qué cuadros llenar, la cobertura de secciones, el cuadro de conteos por categoría, los
   textos declarados una fila por texto y los cuadros A y B vacíos como rangos combinados. Sale de la declaración vigente
   de cada carga y no escribe en la base (BR-R18-09 a BR-R18-15). Un texto con varias categorías cuenta una vez en cada una.
7. Un curso con cargas PUBLICADA de más de una carrera lanza CursoDeVariasCarreras, y uno sin ninguna carga publicada, SinR18Listo.
   Dos libros armados sin cambios en la base traen las mismas celdas, salvo «Generado en» de la hoja «Curso».
"""

from __future__ import annotations

import io
import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import psycopg
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.worksheet.worksheet import Worksheet
from psycopg.rows import dict_row

import abet_carga
from abet_carga import categorias, celdas, resultados
from abet_carga.constancia import HORA_DE_LIMA

MARCA = "PROPUESTA. Este formato no es la plantilla oficial del R-18 de la carrera."
TITULO = "R-18 propuesto"
AUTOR = "ABET_SIS_MED"
FUENTE = "Calibri"
HOJA_SINTESIS = "Síntesis por PI"
HOJAS = ("Curso", "Indicadores del curso", "Por sección", "Acciones de mejora", HOJA_SINTESIS, "Constancia")
ORIGEN = "R-17 de la carga publicada de cada sección"
TIPOS = {"OPORTUNIDAD_MEJORA": "Oportunidad de mejora", "BUENA_PRACTICA": "Buena práctica"}
ENCABEZADOS_DEL_CURSO = ("SO", "PI", "Nivel esperado", "Meta (%)", "Nivel 1", "Nivel 2", "Nivel 3", "Nivel 4", "Sin evidencia",
                         "Total", "Calificados", "Logrados", "Logro sobre calificados (%)", "En la meta",
                         "Secciones en la meta", "Secciones debajo de la meta", "Secciones sin dato", "Provisional")
ENCABEZADOS_POR_SECCION = ("SO", "PI", "Sección", "Estado", "Nivel esperado", "Meta (%)", "Nivel 1", "Nivel 2", "Nivel 3",
                           "Nivel 4", "Sin evidencia", "Calificados", "Logrados", "Logro sobre calificados (%)", "En la meta")
ENCABEZADOS_DE_ACCIONES = ("SO", "PI", "Sección", "Tipo", "Causa", "Acción", "Logro declarado (%)", "Meta declarada (%)",
                           "Semáforo", "Declarada en", "Estado de la declaración", "Categorías de la causa",
                           "Categorías de la acción")
ENCABEZADOS_DE_LA_CONSTANCIA = ("Sección", "Carga", "Carrera", "Conjunto de reglas", "Motivo")
SIN_CARGA_PUBLICADA = "SIN_CARGA_PUBLICADA"
DECLARACION_PENDIENTE = "DECLARACION_PENDIENTE"
# La hoja Constancia escribe el texto de cada motivo y no su clave, que sigue como clave interna (spec 020, AD-300).
MOTIVOS = {SIN_CARGA_PUBLICADA: "Sin carga publicada.", DECLARACION_PENDIENTE: "Declaración pendiente."}

# «Plan de acción» de «Síntesis por PI» (spec 017, D-79, propuesta). R18_LOGRADO copia el texto oficial de logro del R-18 de
# Industrial y R18_NO_LOGRADO copia el oficial hasta «inicie el proceso de mejora», sin la lista de talleres. Las constantes
# LOGRADO y NO_LOGRADO de abet_carga/r17.py no cambian, y R18_NO_LOGRADO es NO_LOGRADO más «, inicie el proceso de mejora.».
R18_LOGRADO = "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."
R18_NO_LOGRADO = ("El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar, inicie el proceso de "
                  "mejora.")
SIN_CLASIFICAR = "Sin clasificar"
SIN_INSTRUMENTO = "Sin instrumento registrado"
METAS_DISTINTAS = "Metas distintas entre secciones"
SIN_CARGAS = "Sin cargas publicadas que midan este indicador"
SIN_CALIFICADOS = "Sin calificados o con niveles esperados distintos"
SIN_CIFRA = "Sin cifra del curso para decidir el plan de acción."
LLENE_AB = "Llene los cuadros A y B"
LLENE_B = "Llene solo el cuadro B"
NOTA_OPORTUNIDAD = "Hay secciones con oportunidad de mejora en este indicador"
INSTRUCCION = "Llene ambos cuadros (A y B) cuando el indicador sale menor a la meta; de superarse, llene solo el segundo (B)"
NOTA_CONTEO = ("Un texto con varias categorías cuenta una vez en cada una de ellas y una sola vez en «Textos», así que la suma "
               "por categoría puede superar el número de textos.")
NOTA_DEL_PLAN = ("El «Plan de acción» usa textos propuestos, sin la lista de talleres de Industrial. Los cuadros A y B salen "
                 "vacíos y la síntesis no se guarda en la app.")
MARCA_DE_BLOQUE = "PROPUESTA. Este bloque sigue la sección III del R-18 oficial de Industrial y no es la plantilla oficial."
# Redacción completa copiada de la sección III del R-18 oficial de Industrial (carpeta «R-18 Pruebas»).
TITULO_A = ("A. Identifique las causas principales que pudieron influir en no alcanzar el indicador (por ejemplo: planificación, "
            "participación, recursos, tiempos, entre otros).")
TITULO_B = "B. Proponga acciones concretas que permitan superar las causas identificadas y/o mejorar el resultado del indicador"
FILAS_DE_CONTEO = (("OPORTUNIDAD_MEJORA", "causa"), ("OPORTUNIDAD_MEJORA", "accion"),
                   ("BUENA_PRACTICA", "causa"), ("BUENA_PRACTICA", "accion"))
CAMPOS = {"causa": "Causas", "accion": "Acciones"}
CAMPO_UNO = {"causa": "Causa", "accion": "Acción"}
COLUMNAS_DE_CONTEO = [c.nombre for c in categorias.CATALOGO] + [SIN_CLASIFICAR, "Textos"]
ANCHO_UTIL = 8  # columnas A a H de «Síntesis por PI»

# Las cargas PUBLICADA de las secciones dadas, con su carrera y el código de su conjunto de reglas.
_CARGAS = """
SELECT c.seccion_id, c.carga_id, c.carrera_id, ca.codigo AS carrera, ca.nombre AS carrera_nombre, cr.version AS conjunto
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
       d.categorias_causa, d.categorias_accion,
       EXISTS (SELECT 1 FROM abet.medicion m
               WHERE m.carga_columna_id = cc.carga_columna_id AND m.estado_evidencia = 'CALIFICADO') AS con_calificados
FROM abet.carga_columna cc
JOIN abet.pi p ON p.pi_id = cc.pi_id
LEFT JOIN abet.mejora_declaracion_pi d ON d.pi_id = cc.pi_id AND d.declaracion_id = %(vigente)s
WHERE cc.carga_id = %(carga)s
ORDER BY p.so_numero, p.numero
"""
# El instrumento y la descripción de cada PI del plan del curso, unidos como en r17._PLAN: por el periodo y la asignatura de
# las secciones y la carrera de las cargas.
_PLAN = """
SELECT DISTINCT p.so_numero AS so, p.codigo AS pi, p.descripcion, i.nombre AS instrumento, pm.descripcion_instrumento
FROM abet.seccion s
JOIN abet.plan_medicion pm ON pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id
                          AND pm.carrera_id = %(carrera)s
JOIN abet.pi p             ON p.pi_id = pm.pi_id
LEFT JOIN abet.instrumento i ON i.instrumento_id = pm.instrumento_id
WHERE s.seccion_id = ANY(CAST(%(secciones)s AS int[]))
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
    _hoja_sintesis(hojas[HOJA_SINTESIS], _bloques(conexion, secciones, cargas, acciones, indicadores))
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
    # Cada PI que la carga mide, con (so, pi) como clave y si tiene calificados como valor, aunque la declaración falte.
    cobertura: dict[tuple[int, str], bool] = field(default_factory=dict)


def _acciones(conexion: psycopg.Connection, carga_id: int) -> _Acciones:
    with conexion.cursor(row_factory=dict_row) as cursor:
        vigente = cursor.execute(_VIGENTE, (carga_id,)).fetchone()
        # Sin declaración vigente el LEFT JOIN no trae ninguna, y la consulta sigue dando los PI que la carga mide.
        pis = cursor.execute(_ANALISIS, {"vigente": vigente["declaracion_id"] if vigente else None, "carga": carga_id}).fetchall()
    cobertura = {(pi["so"], pi["pi"]): pi["con_calificados"] for pi in pis}
    if vigente is None or any(pi["con_calificados"] and pi["tipo"] is None for pi in pis):
        return _Acciones(None, None, cobertura)
    fecha = vigente["declarada_en"].astimezone(HORA_DE_LIMA).date().isoformat()
    return _Acciones([pi for pi in pis if pi["con_calificados"] and pi["tipo"] is not None], fecha, cobertura)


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
            _fila(hoja, numero, [None, None, de_la_seccion, *([None] * 7), "Pendiente", None, None])
            numero += 1
            continue
        for fila in declaracion.filas:
            _fila(hoja, numero, [fila["so"], fila["pi"], de_la_seccion, TIPOS[fila["tipo"]], fila["causa"], fila["accion"],
                                 _cifra(fila["logro_pct"]), _cifra(fila["meta_pct"]), fila["semaforo"],
                                 declaracion.declarada_en, "Vigente", _nombres(fila["categorias_causa"]),
                                 _nombres(fila["categorias_accion"])], {7: "0.0", 8: "0.0"})
            numero += 1
    for fila in hoja.iter_rows(min_row=3, min_col=5, max_col=6):
        for celda in fila:
            celda.alignment = Alignment(wrap_text=True, vertical="top")
    _anchos(hoja, [6, 8, 10, 22, 50, 50, 12, 12, 10, 13, 18, 30, 30])


def _nombres(codigos: Sequence[str] | None) -> str:
    """Los nombres de las categorías, unidos por «; » y en el orden del catálogo, o «Sin clasificar» si no hay ninguna."""
    ordenados = [c.nombre for c in categorias.CATALOGO if c.codigo in (codigos or ())]
    return "; ".join(ordenados) if ordenados else SIN_CLASIFICAR


# «Síntesis por PI» (spec 017, BR-R18-09 a BR-R18-15)

@dataclass
class _Bloque:
    """Lo que dice la hoja de un PI, ya decidido, antes de escribirlo en celdas."""

    so: int
    pi: str
    descripcion: str | None
    instrumento: str
    pct: float | None
    pct_texto: str | None
    meta: float | None
    meta_texto: str | None
    provisional: bool
    plan: str
    indicacion: str
    nota: str | None
    instruccion: str
    cargadas: list[str]
    declaradas: list[str]
    pendientes: list[str]
    sin_calificados: list[str]
    textos: list[dict[str, Any]]
    conteo: dict[tuple[str, str], list[int]]


def _meta_texto(meta: float) -> str:
    return f"{meta:g}".replace(".", ",") + " %"


def _numero_de_seccion(numero: str) -> tuple[int, str]:
    return (int(numero), numero) if numero.isdigit() else (10 ** 9, numero)


def _instrumento(plan: dict[str, Any] | None) -> str:
    """«{nombre}. {descripción}», solo la descripción si no hay nombre, y «Sin instrumento registrado» si no hay descripción."""
    if plan is None or plan["descripcion_instrumento"] is None:
        return SIN_INSTRUMENTO
    nombre = plan["instrumento"]
    return f"{nombre}. {plan['descripcion_instrumento']}" if nombre else plan["descripcion_instrumento"]


def _bloques(conexion: psycopg.Connection, secciones: Sequence[tuple[int, str]], cargas: dict[int, dict[str, Any]],
             acciones: dict[int, _Acciones], indicadores: list[dict[str, Any]]) -> list[_Bloque]:
    """Un bloque por PI del plan, en el orden de SO y PI de los indicadores, con los datos de las cargas PUBLICADA."""
    with conexion.cursor(row_factory=dict_row) as cursor:
        carrera_id = next(iter(cargas.values()))["carrera_id"]
        plan = {(f["so"], f["pi"]): f for f in cursor.execute(
            _PLAN, {"carrera": carrera_id, "secciones": [seccion_id for seccion_id, _ in secciones]}).fetchall()}
    publicadas = [(seccion_id, numero) for seccion_id, numero in secciones if seccion_id in cargas]
    bloques = []
    for i in indicadores:
        so, pi, meta, curso = i["so"], i["pi"], i["meta_pct"], i["curso"]
        miden = [(s, n) for s, n in publicadas if (so, pi) in acciones[s].cobertura]
        con_calificados = [(s, n) for s, n in miden if acciones[s].cobertura[(so, pi)]]
        cargadas = [n for _, n in miden]
        sin_calificados = [n for s, n in miden if not acciones[s].cobertura[(so, pi)]]
        declaradas = [n for s, n in con_calificados if acciones[s].filas is not None]
        pendientes = [n for s, n in con_calificados if acciones[s].filas is None]
        meta_texto = None if meta is not None else (METAS_DISTINTAS if miden else SIN_CARGAS)
        pct = curso["pct_sobre_calificados"]
        pct_texto = None if pct is not None else (SIN_CALIFICADOS if miden else SIN_CARGAS)
        en_meta = curso["en_meta"]
        textos: list[dict[str, Any]] = []
        conteo = {fila: [0] * len(COLUMNAS_DE_CONTEO) for fila in FILAS_DE_CONTEO}
        for seccion_id, numero in publicadas:
            for f in acciones[seccion_id].filas or ():
                if (f["so"], f["pi"]) != (so, pi):
                    continue
                for campo in ("causa", "accion"):
                    codigos = f[f"categorias_{campo}"] or []
                    textos.append({"seccion": numero, "tipo": f["tipo"], "campo": campo, "categorias": _nombres(codigos),
                                   "texto": f[campo]})
                    cuenta = conteo[(f["tipo"], campo)]
                    for k, c in enumerate(categorias.CATALOGO):
                        cuenta[k] += c.codigo in codigos
                    cuenta[len(categorias.CATALOGO)] += not any(c in codigos for c in categorias.CODIGOS)
                    cuenta[-1] += 1
        textos.sort(key=lambda t: (t["tipo"] != "OPORTUNIDAD_MEJORA", t["campo"] != "causa", _numero_de_seccion(t["seccion"])))
        con_oportunidad = any(t["tipo"] == "OPORTUNIDAD_MEJORA" for t in textos)
        bloques.append(_Bloque(
            so, pi, plan[(so, pi)]["descripcion"] if (so, pi) in plan else None, _instrumento(plan.get((so, pi))), pct, pct_texto,
            meta, meta_texto, i["provisional"], SIN_CIFRA if en_meta is None else (R18_LOGRADO if en_meta else R18_NO_LOGRADO),
            LLENE_B if en_meta else LLENE_AB, NOTA_OPORTUNIDAD if en_meta and con_oportunidad else None,
            INSTRUCCION if meta is None else INSTRUCCION.replace("la meta", _meta_texto(meta)),
            cargadas, declaradas, pendientes, sin_calificados, textos, conteo))
    return bloques


NEGRITA = Font(name=FUENTE, bold=True)
NORMAL = Font(name=FUENTE)
GRIS = PatternFill("solid", fgColor="D9D9D9")
LINEA = Side(style="thin", color="808080")
BORDE = Border(left=LINEA, right=LINEA, top=LINEA, bottom=LINEA)
ENVOLVER = Alignment(wrap_text=True, vertical="top")


def _texto(hoja: Worksheet, fila: int, columna: int, valor: object, negrita: bool = False, formato: str | None = None,
           relleno: PatternFill | None = None, borde: bool = False, envolver: bool = False) -> None:
    referencia = f"{get_column_letter(columna)}{fila}"
    celdas.escribir(hoja, referencia, valor, formato)
    celda = hoja[referencia]
    celda.font = NEGRITA if negrita else NORMAL
    if relleno is not None:
        celda.fill = relleno
    if borde:
        celda.border = BORDE
    celda.alignment = ENVOLVER if envolver else Alignment(vertical="top")


def _a_la_izquierda(hoja: Worksheet, fila: int, columna: int) -> None:
    hoja.cell(row=fila, column=columna).alignment = Alignment(horizontal="left", vertical="top")


def _tabla_de_conteo(hoja: Worksheet, fila: int, titulo: str, filas: dict[tuple[str, str], list[int]]) -> int:
    """Cabecera con el título y las columnas de categorías en la misma fila y cuatro filas de conteo. Devuelve la fila siguiente."""
    _texto(hoja, fila, 1, titulo, negrita=True, relleno=GRIS, borde=True)
    for k, nombre in enumerate(COLUMNAS_DE_CONTEO, start=2):
        _texto(hoja, fila, k, nombre, negrita=True, relleno=GRIS, borde=True, envolver=True)
    for numero, clave in enumerate(FILAS_DE_CONTEO, start=fila + 1):
        _texto(hoja, numero, 1, f"{TIPOS[clave[0]]} · {CAMPOS[clave[1]]}", borde=True)
        for k, valor in enumerate(filas[clave], start=2):
            _texto(hoja, numero, k, valor, borde=True)
    return fila + 1 + len(FILAS_DE_CONTEO)


def _cuadro(hoja: Worksheet, fila: int, titulo: str, alto: int = 6) -> int:
    """Título y un rango combinado con borde, vacío, para que la coordinación escriba. Devuelve la fila siguiente al cuadro."""
    _texto(hoja, fila, 1, titulo, negrita=True)
    primera, ultima = fila + 1, fila + alto
    for f in range(primera, ultima + 1):
        for c in range(1, ANCHO_UTIL + 1):
            hoja.cell(row=f, column=c).border = BORDE
        hoja.row_dimensions[f].height = 18
    hoja.merge_cells(start_row=primera, start_column=1, end_row=ultima, end_column=ANCHO_UTIL)
    return ultima + 2


def _hoja_sintesis(hoja: Worksheet, bloques: list[_Bloque]) -> None:
    celdas.escribir(hoja, "A1", MARCA)
    hoja["A1"].font = NEGRITA
    fila = 2
    _texto(hoja, fila, 1, "Totales del curso", negrita=True)
    totales = {clave: [sum(b.conteo[clave][k] for b in bloques) for k in range(len(COLUMNAS_DE_CONTEO))]
               for clave in FILAS_DE_CONTEO}
    fila = _tabla_de_conteo(hoja, fila + 1, "Tipo y campo", totales)
    _texto(hoja, fila, 1, NOTA_CONTEO)
    _texto(hoja, fila + 1, 1, NOTA_DEL_PLAN)
    fila += 3
    for b in bloques:
        for c in range(1, ANCHO_UTIL + 1):
            hoja.cell(row=fila, column=c).fill = GRIS
        _texto(hoja, fila, 1, f"SO {b.so} · PI {b.pi}", negrita=True, relleno=GRIS)
        _texto(hoja, fila, 2, MARCA_DE_BLOQUE, negrita=True, relleno=GRIS)
        fila += 1
        for etiqueta, valor in (("Instrumento", b.instrumento), ("Descripción del PI", b.descripcion)):
            _texto(hoja, fila, 1, etiqueta, negrita=True)
            _texto(hoja, fila, 2, valor)
            fila += 1
        _texto(hoja, fila, 1, "Porcentaje que cumple (%)", negrita=True)
        _texto(hoja, fila, 2, b.pct if b.pct is not None else b.pct_texto, formato="0.0")
        _a_la_izquierda(hoja, fila, 2)
        fila += 1
        _texto(hoja, fila, 1, "Meta (%)", negrita=True)
        _texto(hoja, fila, 2, b.meta if b.meta is not None else b.meta_texto, formato="0.0")
        _a_la_izquierda(hoja, fila, 2)
        fila += 1
        if b.provisional:
            _texto(hoja, fila, 1, "Aviso", negrita=True)
            _texto(hoja, fila, 2, "Indicador provisional")
            fila += 1
        for etiqueta, valor in (("Plan de acción", b.plan), ("Cuadros por llenar", b.indicacion)):
            _texto(hoja, fila, 1, etiqueta, negrita=True)
            _texto(hoja, fila, 2, valor)
            fila += 1
        if b.nota:
            _texto(hoja, fila, 1, "Nota", negrita=True)
            _texto(hoja, fila, 2, b.nota)
            fila += 1
        _texto(hoja, fila, 1, "Instrucción", negrita=True)
        _texto(hoja, fila, 2, b.instruccion)
        fila += 2
        # Cobertura de secciones, nombradas por su número.
        for etiqueta, secciones in (("Secciones con carga publicada", b.cargadas),
                                    ("Secciones con declaración vigente", b.declaradas), ("Secciones pendientes", b.pendientes),
                                    ("Secciones sin calificados en este indicador", b.sin_calificados)):
            _texto(hoja, fila, 1, etiqueta, negrita=True)
            _texto(hoja, fila, 2, len(secciones))
            _a_la_izquierda(hoja, fila, 2)
            _texto(hoja, fila, 3, ", ".join(secciones) if secciones else None)
            fila += 1
        fila += 1
        fila = _tabla_de_conteo(hoja, fila, f"Conteo por categoría del PI {b.pi}", b.conteo)
        _texto(hoja, fila, 1, NOTA_CONTEO)
        fila += 2
        _texto(hoja, fila, 1, "Textos declarados", negrita=True)
        fila += 1
        if not b.textos:
            _texto(hoja, fila, 1, "Sin textos declarados en este indicador.")
            fila += 2
        else:
            for k, nombre in ((1, "Sección"), (2, "Tipo"), (3, "Campo"), (4, "Categorías"), (6, "Texto")):
                _texto(hoja, fila, k, nombre, negrita=True, relleno=GRIS, borde=True)
            for c in range(1, ANCHO_UTIL + 1):
                hoja.cell(row=fila, column=c).fill = GRIS
                hoja.cell(row=fila, column=c).border = BORDE
            hoja.merge_cells(start_row=fila, start_column=4, end_row=fila, end_column=5)
            hoja.merge_cells(start_row=fila, start_column=6, end_row=fila, end_column=ANCHO_UTIL)
            fila += 1
            for t in b.textos:
                valores = {1: t["seccion"], 2: TIPOS[t["tipo"]], 3: CAMPO_UNO[t["campo"]], 4: t["categorias"], 6: t["texto"]}
                for c in range(1, ANCHO_UTIL + 1):
                    hoja.cell(row=fila, column=c).border = BORDE
                for k, valor in valores.items():
                    _texto(hoja, fila, k, valor, borde=True, envolver=True)
                hoja.merge_cells(start_row=fila, start_column=4, end_row=fila, end_column=5)
                hoja.merge_cells(start_row=fila, start_column=6, end_row=fila, end_column=ANCHO_UTIL)
                lineas = max(math.ceil(len(t["texto"]) / 70), math.ceil(len(t["categorias"]) / 28), 2)
                hoja.row_dimensions[fila].height = 15 * lineas
                fila += 1
            fila += 1
        fila = _cuadro(hoja, fila, TITULO_A)
        fila = _cuadro(hoja, fila, TITULO_B)
        fila += 1
    for columna, ancho in zip("ABCDEFGH", (40, 20, 14, 16, 16, 16, 16, 26), strict=True):
        hoja.column_dimensions[columna].width = ancho
    hoja.page_setup.orientation = "landscape"
    hoja.page_setup.fitToWidth = 1
    hoja.page_setup.fitToHeight = 0
    hoja.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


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
            _fila(hoja, numero, [de_la_seccion, None, None, None, MOTIVOS[SIN_CARGA_PUBLICADA]])
        else:
            motivo = MOTIVOS[DECLARACION_PENDIENTE] if acciones[seccion_id].filas is None else None
            _fila(hoja, numero, [de_la_seccion, carga["carga_id"], carga["carrera"], carga["conjunto"], motivo])
    _anchos(hoja, (34, 60, 12, 24, 26))


def _propiedades(libro: Workbook, ahora: datetime) -> None:
    libro.properties.title = TITULO
    libro.properties.subject = TITULO
    libro.properties.creator = AUTOR
    libro.properties.lastModifiedBy = AUTOR
    # openpyxl guarda las fechas de las propiedades en hora universal y sin huso.
    libro.properties.created = ahora.astimezone(timezone.utc).replace(tzinfo=None)
