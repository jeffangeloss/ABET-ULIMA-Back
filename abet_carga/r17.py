"""R-17, el reporte de medición de una sección, desde la carga publicada en la base (T035).

generar(conexion, carga_id, carpeta) escribe en carpeta el R-17 de una carga PUBLICADA y devuelve su
ruta. Cumple las reglas de negocio (business rules, BR) BR-R17-01 a BR-R17-09, BR-R17-11 a BR-R17-14 y BR-R17-16 de
specs/features/r17/r17.spec.md sobre plantillas/R017_ambiental_general.xlsx, con el mapa de celdas
de plantillas/README.md, y sirve a cualquier asignatura y sección del plan de medición. Lee con la
conexión que recibe, sin escribir en la base ni confirmar o deshacer su transacción.

1. Solo una carga PUBLICADA tiene R-17 (BR-R17-01). Una carga que no existe lanza
   constancia.CargaInexistente, y una que no está publicada lanza CargaNoPublicada, el 409 de la
   interfaz de programación de aplicaciones (application programming interface, API), antes de
   escribir ningún archivo.
2. Las cifras salen solo de abet.v_r17_por_pi (BR-R17-02). La cifra «7 de 11» divide
   n_esperado_o_superior entre n_total - n_sin_evidencia, porque la vista no expone los calificados
   (BR-R17-03). La descripción de cada indicador de desempeño (performance indicator, PI) sale de
   abet.pi, su instrumento del plan de medición y la tabla de estudiantes de abet.medicion de la
   carga, por PI y por fila de origen (BR-R17-08). La descripción del instrumento de cada PI sale de
   abet.plan_medicion.descripcion_instrumento y queda vacía si no la hay (BR-R17-11). Cada celda G
   del bloque I ajusta el texto con la letra y la alineación de G17, y alto_de_fila_del_bloque_i()
   agranda su fila si una de las dos descripciones no cabe (cambio del 2026-12-09). Nada se
   recalcula del archivo subido, que la base no conserva.
3. Cada celda recibe un valor y nunca una fórmula (BR-R17-04). Un texto que llega de la petición,
   como el nombre del archivo o de la hoja, queda como texto aunque empiece por «=», y lo que XML 1.0
   no admite (un carácter de control, un sustituto suelto, U+FFFE o U+FFFF) pasa a U+FFFD, el carácter de reemplazo. El
   logotipo vuelve desde plantillas/R017_logotipo.png con el ancla de la hoja original, y sin Pillow
   openpyxl lanza ImportError antes de escribir el archivo. Tres formatos condicionales de E24:F26
   perdieron patternType="none" al vaciar la plantilla, y su relleno automático se ve negro bajo la
   fuente roja en cuanto la celda tiene un porcentaje, así que r17.py lo pinta de blanco.
4. La franja PROVISIONAL, el sufijo _PROVISIONAL del nombre y «PROVISIONAL» en el título de las
   propiedades van si y solo si la vista lo dice (BR-R17-05 y BR-R17-06). La franja usa el texto que
   propone la spec y, si el conjunto está APROBADO pero le falta definir un parámetro de la vista,
   uno que no lo da por pendiente de aprobación (propuesta).
5. El autor y el último autor dicen «ABET_SIS_MED», y la fecha de creación es la de la generación
   (BR-R17-07). El correo de quien sube la carga va solo en la hoja «Constancia» (valor provisional
   de D-12).
6. El libro amplía los bloques y las frecuencias cuando la carga tiene de cuatro a seis PI. La tabla de estudiantes
   (Tabla26) es una matriz desde el 2026-12-14 (BR-R17-08): una fila por estudiante, en el orden de su primera
   aparición en la carga, con el código en la columna B una sola vez y, de la C en adelante, una columna por PI de la
   carga con el encabezado «PI 4.1» y el nivel de cada estudiante, vacía si el PI no tiene evidencia. Ya no lleva las
   columnas SO ni PROFESOR. _matriz() borra la Tabla26 de la plantilla (B42:F184, 142 filas vacías), crea otra del
   tamaño exacto con el mismo nombre y estilo, y deja sin valor ni formato lo que la tabla vieja ocupaba y la matriz no.
   Con seis PI llega a la columna H, que cabe bajo B38:I38. Solo una carga con más de seis PI lanza
   SeccionSuperaPlantilla, el 422 de la API, para evitar un reporte truncado. Ningún tope de estudiantes corta la
   consulta, porque el lector ya limita cada archivo a 5 000 filas de datos (J-20), un tamaño que Excel y LibreOffice
   abren sin problema. La hoja de la plantilla no tiene otro objeto que apunte a las filas de la tabla, que es el
   último bloque de la hoja, y plantillas/README.md lo documenta.
7. B6 dice «Carrera de» más abet.carrera.nombre de la carrera de la carga, leída por abet.carga.carrera_id, y es
   la única celda de la plantilla que nombra una carrera (BR-R17-13, spec 008).
8. La hoja «Constancia» va al final y repite la constancia de constancia.armar(), con la frase fija
   de BR-R17-09 al cierre. Las líneas de avisos y rechazos tienen la forma «PUNTAJE_MAXIMO_DISTINTO
   en el PI 5.3» y «Fila 3, PI 5.2, NIVEL_FUERA_DE_ESCALA, RECHAZA_FILA», con el mensaje al lado y
   sin el valor leído. La hoja se imprime en una página de ancho, con los rótulos junto a sus valores.
   La fila «Hoja» de un export de texto, cuya hoja es nula, muestra «Sin hoja (export de texto)»,
   un texto de presentación que no se guarda en la base (spec 003, US-34).

9. Solo una carga con su declaración vigente completa tiene R-17 (BR-R17-12, spec 005, US-49). La vigente es la de
   mayor declaracion_id de abet.mejora_declaracion, y debe tener una fila de abet.mejora_declaracion_pi por cada PI de
   abet.carga_columna con al menos una medición CALIFICADO, la regla del control Q17. Sin declaración, con solo un
   borrador o con la vigente incompleta, generar() lanza DeclaracionPendiente, el 409 de la API, sin escribir
   ningún archivo. El 409 de una carga no PUBLICADA manda sobre ese, y el 422 de la sección que no cabe también.
   generar() lee la constancia, las cifras y la declaración en una sola transacción READ ONLY y REPEATABLE READ,
   así que el libro y su análisis salen de la misma instantánea. Si la conexión ya está dentro de una transacción,
   lee en esa, que es la de quien llama.
10. Los recuadros B29:I31 y B34:I36 los arman componer_recuadros() (un bloque por PI, con «PI 5.2: Oportunidad de
   mejora» en su propia línea y el texto debajo, sin cifras, BR-R17-04, US-50, y una línea vacía entre bloques),
   lineas_del_recuadro() y alto_de_fila_final() (cabida determinista, tope de 409 puntos) y aplicar_recuadros(). El
   tipo de cada bloque sale de la foto de la declaración y no del semáforo de hoy, y un PI sin calificaciones lleva
   la línea «PI 5.3: Sin calificaciones en esta carga.» (J-40, D-40).
11. Con menos de 3 PI, se ocultan las filas sin uso del bloque I. En el bloque II se retira el recuadro de B:I de
   cada fila sin PI, ya que K25:M26 comparte esas filas y contiene los totales del conteo (BR-R17-02).

12. D10, el valor de «Profesor:», lleva los nombres de los profesores asignados a la sección en acceso.docente_seccion
   (BR-R17-14, spec 010). Son las cuentas con nombre, sea cual sea su rol, activas o dadas de baja y sin corte temporal (J-67 y, desde la spec 016,
   J-103: una cuenta COORDINADOR que dicta la sección sale como cualquier profesor),
   leídos en la misma transacción READ ONLY del libro. profesores_de_d10(), una función aislada para revertir el valor
   provisional de D-12 sin tocar el resto de la cabecera, los ordena en Python por clave_de_orden() (NFD sin marcas
   diacríticas y casefold(), con usuario_id de desempate), los une con «, » y devuelve None si ninguno tiene nombre,
   así que D10 queda vacía. Un profesor sin nombre se omite y su correo no lo reemplaza, porque el correo va solo en la
   hoja «Constancia». D10:I10 lleva ajuste de texto y alto_de_la_fila_10() calcula el alto de la fila 10 por líneas, sin
   pasar de 409 puntos, sin mover la fila 9 ni la 11.

13. disponibilidad() dice si el R-17 de una carga sale y, si no, por qué (BR-R17-16, spec 012, US-111), sin cargar la
   plantilla ni armar el libro. _generar() la llama antes de armar el libro y traduce su motivo a la excepción de siempre
   con RAZONES, así que la ruta 7 no cambia ningún mensaje ni código, y la ruta 17 usa la misma función para el campo r17
   de cada sección.

El conteo por nivel, la cifra entre paréntesis y el porcentaje sobre el total van en K28:Q31 en la
distribución de tres PI, y M24 a M26 repiten los conteos originales. La ampliación desplaza esos rangos.
"""

from __future__ import annotations

import io
import unicodedata
from copy import copy
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

import psycopg
from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, TwoCellAnchor
from openpyxl.styles import Alignment, Border, Font, PatternFill
from openpyxl.styles.cell_style import StyleArray
from openpyxl.utils import get_column_letter, range_boundaries
from openpyxl.worksheet.cell_range import CellRange
from openpyxl.worksheet.filters import AutoFilter
from openpyxl.worksheet.table import Table, TableColumn
from openpyxl.worksheet.worksheet import Worksheet
from psycopg.pq import TransactionStatus
from psycopg.rows import dict_row

from abet_carga import celdas, constancia, forma_r18, resultados

RAIZ = Path(__file__).resolve().parent.parent
PLANTILLA = RAIZ / "plantillas" / "R017_ambiental_general.xlsx"
LOGOTIPO = RAIZ / "plantillas" / "R017_logotipo.png"
HOJA = "Cursos de Carrera"
AUTOR = "ABET_SIS_MED"
FILAS_DEL_BLOQUE_I = (17, 18, 19)
FILAS_DEL_BLOQUE_II = (24, 25, 26)
FILAS_DE_FRECUENCIAS = (29, 30, 31)
TABLA = "Tabla26"
TOPE_DE_PI = 6
ALTO_DEL_ENCABEZADO_DE_LA_TABLA = 30
# Lo que la fila «Hoja» de la hoja «Constancia» muestra para un export de texto, que no tiene hoja (spec 003, US-34).
SIN_HOJA = "Sin hoja (export de texto)"
FRASE_FINAL = ("Los números de este R-17 los calcula el sistema desde la carga registrada, "
               "no desde fórmulas.")
# Los dos textos fijos que la fórmula de H24 a H26 de la hoja original elige (plantillas/README.md).
LOGRADO = "¡Felicidades! Logró alcanzar el indicador. Lo animamos a seguir mejorando con nuevas iniciativas."
NO_LOGRADO = "El indicador aún no alcanza lo esperado, pero es una buena oportunidad para mejorar"
ENCABEZADOS_DE_FRECUENCIAS = (
    "PI", "Nivel 1", "Nivel 2", "Nivel 3", "Nivel 4",
    "Alumnos que obtuvieron el nivel esperado o más, de los calificados", "% sobre el total de alumnos",
)
# Ancho, en caracteres, de M a Q en la tabla ampliada, el de hoy: 10 en M a O, 23 en P y 19 en Q (spec 020, FR-108).
ANCHOS_DE_FRECUENCIAS = {"M": 10.0, "N": 10.0, "O": 10.0, "P": 23.0, "Q": 19.0}
# La fuente de la plantilla, que también nombran las celdas que r17.py resalta.
FUENTE = "Calibri"
BLANCO = "FFFFFFFF"
# Ancho, en caracteres, con que se estima cuántas líneas ocupa D10:I10. Las columnas D a I suman 158,2, pero se toman
# 120, porque los nombres propios llevan mayúsculas, Excel y LibreOffice no ajustan el texto igual, y sobrar una línea
# cuesta menos que cortar el nombre de un profesor (BR-R17-14).
ANCHO_DE_D10_I10 = 120.0
ALTO_DE_LINEA = 15.0
TOPE_DE_ALTO = 409.0
# BR-R17-11, cambio del 2026-12-09. Ancho en caracteres y tamaño de letra de C17:D17 (13 + 33,43 = 46,43, que queda en
# 46 hacia abajo, con letra de 10 puntos) y de G17:I17 (25,14 + 13 + 26,86 = 64,996, que queda en 64, con letra de 9) en
# la plantilla, con los que alto_de_fila_del_bloque_i() estima las líneas de la descripción del PI y de la del instrumento.
MEDIDAS_DEL_BLOQUE_I = ((46.0, 10), (64.0, 9))
# La misma instantánea para la constancia, las cifras y la declaración (BR-R17-12).
SOLO_LECTURA = "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"

_VISTA = """
SELECT periodo, codigo_asignatura, asignatura, seccion, carga_id, provisional, so, pi, n_nivel_1, n_nivel_2,
       n_nivel_3, n_nivel_4, n_esperado_o_superior, n_sin_evidencia, n_total, pct_logro_sobre_calificados,
       pct_logro_sobre_total_con_sin_evidencia, meta_logro_pct
FROM abet.v_r17_por_pi
WHERE carga_id = %s AND (%s::smallint IS NULL OR so = %s)
ORDER BY so, CAST(split_part(pi, '.', 2) AS smallint)
"""

_PLAN = """
SELECT p.pi_id, p.codigo, p.descripcion, i.nombre AS instrumento, pm.descripcion_instrumento
FROM abet.carga c
JOIN abet.seccion s        ON s.seccion_id = c.seccion_id
JOIN abet.plan_medicion pm ON pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id
                          AND pm.carrera_id = c.carrera_id
JOIN abet.pi p             ON p.pi_id = pm.pi_id
LEFT JOIN abet.instrumento i ON i.instrumento_id = pm.instrumento_id
WHERE c.carga_id = %s
"""

# BR-R17-13. La carrera de la carga, que B6 nombra en lugar de la de la plantilla.
_CARRERA = """
SELECT cr.nombre
FROM abet.carga c
JOIN abet.carrera cr ON cr.carrera_id = c.carrera_id
WHERE c.carga_id = %s
"""

# BR-R17-14. Las cuentas con nombre asignadas a la sección de la carga, activas o dadas de baja, sin corte temporal (J-67) y
# sin filtrar por rol, así que una cuenta COORDINADOR que dicta la sección sale como cualquier profesor (spec 016, J-103).
# Una cuenta sin nombre no sale.
_PROFESORES = """
SELECT u.usuario_id, u.nombre
FROM abet.carga c
JOIN acceso.docente_seccion d      ON d.seccion_id = c.seccion_id
JOIN acceso.usuario_autorizado u   ON u.usuario_id = d.usuario_id
WHERE c.carga_id = %s AND u.nombre IS NOT NULL
"""
# Una base anterior a V1_16 no tiene la columna nombre, así que su R-17 sale con D10 vacía en lugar de un 500.
_TIENE_NOMBRE = """
SELECT EXISTS (SELECT 1 FROM pg_attribute WHERE attrelid = 'acceso.usuario_autorizado'::regclass
                  AND attname = 'nombre' AND NOT attisdropped) AS existe
"""

# BR-R17-12. Cada PI de la carga, con su registro en la declaración vigente, si lo tiene, y si tiene calificados.
_ANALISIS = """
SELECT p.codigo AS pi, d.tipo, d.causa, d.accion,
       EXISTS (SELECT 1 FROM abet.medicion m
               WHERE m.carga_columna_id = cc.carga_columna_id AND m.estado_evidencia = 'CALIFICADO') AS con_calificados
FROM abet.carga_columna cc
JOIN abet.pi p ON p.pi_id = cc.pi_id
LEFT JOIN abet.mejora_declaracion_pi d ON d.pi_id = cc.pi_id AND d.declaracion_id = %(vigente)s
WHERE cc.carga_id = %(carga)s AND (%(so)s::smallint IS NULL OR p.so_numero = %(so)s)
ORDER BY p.so_numero, p.numero
"""
_VIGENTE = "SELECT max(declaracion_id) AS declaracion_id FROM abet.mejora_declaracion WHERE carga_id = %s"

# BR-R17-16. El estado de la carga y cuántos PI da la vista, sin leer cifras, nombres ni correos. Una carga que no existe
# no trae fila, y una que no está PUBLICADA no trae PI en la vista.
_ESTADO_Y_PI = """
SELECT c.estado, (SELECT count(*) FROM abet.v_r17_por_pi v WHERE v.carga_id = c.carga_id) AS pi
FROM abet.carga c
WHERE c.carga_id = %s
"""
# BR-R17-08. Todas las mediciones de la carga, sin tope, que _matriz() pasa a una fila por estudiante y una columna por PI.
_MEDICIONES = """
SELECT p.so_numero, p.codigo AS pi, e.codigo AS estudiante, m.nivel_original
FROM abet.medicion m
JOIN abet.pi p         ON p.pi_id = m.pi_id
JOIN abet.estudiante e ON e.estudiante_id = m.estudiante_id
WHERE m.carga_id = %s AND (%s::smallint IS NULL OR p.so_numero = %s)
ORDER BY p.so_numero, p.numero, m.fila_origen
"""


class R17NoDisponible(Exception):
    """La carga no da R-17, con el mensaje y el código de la respuesta que fija el contrato de la API."""

    mensaje = ""
    codigo_http = 500

    def __init__(self) -> None:
        super().__init__(self.mensaje)


class CargaNoPublicada(R17NoDisponible):
    """La carga no está PUBLICADA (BR-R17-01, con el código 409 como propuesta)."""

    mensaje = "La carga no está publicada y no tiene R-17."
    codigo_http = 409


class SeccionSuperaPlantilla(R17NoDisponible):
    """La carga supera la capacidad del R-17 (BR-R17-08)."""

    mensaje = "La sección supera las filas de la plantilla del R-17."
    codigo_http = 422


class DeclaracionPendiente(R17NoDisponible):
    """La carga no tiene la declaración vigente completa de su análisis por indicador (BR-R17-12, propuesta)."""

    mensaje = "Complete la causa y la acción de cada indicador en la página de la carga antes de descargar el R-17."
    codigo_http = 409


class SoNoMedido(R17NoDisponible):
    """La carga no tiene PI del SO pedido (BR-R17-18, FR-229). Sin este filtro la lista de filas queda vacía y filas[0] fallaría."""

    mensaje = "La carga no mide el SO {so}."
    codigo_http = 422

    def __init__(self, so: int) -> None:
        super().__init__()
        self.so = so
        # La ruta 7 responde `motivo.mensaje`, así que el texto con el SO va en la instancia y la clase conserva la plantilla.
        self.mensaje = self.mensaje.format(so=so)
        self.args = (self.mensaje,)


# BR-R17-16. Cada motivo de disponibilidad() y la excepción que _generar() lanza por él, la misma de siempre.
RAZONES: dict[str, type[R17NoDisponible]] = {
    "SIN_CARGA_PUBLICADA": CargaNoPublicada,
    "SUPERA_PLANTILLA": SeccionSuperaPlantilla,
    "DECLARACION_PENDIENTE": DeclaracionPendiente,
}


@dataclass(frozen=True)
class Disponibilidad:
    """Si el R-17 de una carga sale y, si no, por qué (BR-R17-16). motivo es None cuando listo es verdadero."""

    listo: bool
    motivo: str | None


def disponibilidad(conexion: psycopg.Connection, carga_id: int | None, *,
                   exigir_declaracion: bool = True) -> Disponibilidad:
    """Dice si el R-17 de la carga sale, sin cargar la plantilla ni armar el libro (BR-R17-16, spec 012, US-111).

    carga_id es el de la carga PUBLICADA de una sección, o None si no la tiene. Comprueba en el orden de _generar() que
    la carga está PUBLICADA y tiene PI (SIN_CARGA_PUBLICADA), que cabe en la plantilla (SUPERA_PLANTILLA, BR-R17-08, solo
    por tener más de seis PI, porque la tabla de mediciones se amplía) y que su declaración vigente está completa (DECLARACION_PENDIENTE, BR-R17-12), y un motivo anterior manda sobre uno
    posterior. exigir_declaracion falso no lee la declaración, como en generar(). Solo lee, sin nombres ni correos, con
    la conexión y la transacción de quien llama, así que la ruta 17 y la ruta 19 la corren dentro de su transacción READ
    ONLY con REPEATABLE READ.
    """
    if carga_id is None:
        return Disponibilidad(False, "SIN_CARGA_PUBLICADA")
    carga = _leer(conexion, _ESTADO_Y_PI, carga_id)
    if not carga or carga[0]["estado"] != "PUBLICADA" or not carga[0]["pi"]:
        return Disponibilidad(False, "SIN_CARGA_PUBLICADA")
    if carga[0]["pi"] > TOPE_DE_PI:
        return Disponibilidad(False, "SUPERA_PLANTILLA")
    if exigir_declaracion and _analisis_vigente(conexion, carga_id) is None:
        return Disponibilidad(False, "DECLARACION_PENDIENTE")
    return Disponibilidad(True, None)


def generar(conexion: psycopg.Connection, carga_id: int, carpeta: Path, *, exigir_declaracion: bool = True,
            so: int | None = None) -> Path:
    """Escribe el R-17 de la carga en carpeta y devuelve su ruta, o lanza la razón por la que no lo tiene.

    exigir_declaracion falso deja los recuadros A y B vacíos y no lee la declaración. Lo usa solo el ensayo de la
    capacitación (db/herramientas/ensayar_capacitacion.py), que compara las cifras con la tabla maestra en una base
    aparte antes de que ningún profesor declare, y la prueba que arma el R-17 de una base anterior a V1_15. La ruta 7
    y el comando python -m abet_carga r17 siempre la exigen (BR-R17-12).

    so (spec 024, BR-R17-18) deja en el libro solo los PI de ese SO, con las mismas cifras, y suma _SO{n} al nombre. La
    disponibilidad, el tope de PI y la declaración siguen siendo de la carga entera (FR-232), y una carga sin PI de ese SO lanza
    SoNoMedido antes de armar nada.
    """
    if conexion.info.transaction_status != TransactionStatus.IDLE:
        return _generar(conexion, carga_id, carpeta, exigir_declaracion, so)
    with conexion.transaction():
        conexion.execute(SOLO_LECTURA)
        return _generar(conexion, carga_id, carpeta, exigir_declaracion, so)


def _generar(conexion: psycopg.Connection, carga_id: int, carpeta: Path, exigir_declaracion: bool,
             so: int | None = None) -> Path:
    cuerpo = constancia.armar(conexion, carga_id)
    # BR-R17-16. La razón por la que la carga no tiene R-17 sale de disponibilidad(), antes de armar el libro, y llega a
    # la ruta 7 con la misma excepción, el mismo mensaje y el mismo código de siempre.
    razon = disponibilidad(conexion, carga_id, exigir_declaracion=exigir_declaracion).motivo
    if razon is not None:
        raise RAZONES[razon]()
    filas = _leer(conexion, _VISTA, carga_id, so, so)
    if so is not None and not filas:
        raise SoNoMedido(so)
    mediciones = _leer(conexion, _MEDICIONES, carga_id, so, so)
    recuadros = _recuadros(conexion, carga_id, so) if exigir_declaracion else None
    plan = {detalle["codigo"]: detalle for detalle in plan_de_la_carga(conexion, carga_id)}
    provisional = any(fila["provisional"] for fila in filas)
    [carrera] = _leer(conexion, _CARRERA, carga_id)
    profesores = _profesores(conexion, carga_id)
    libro = _libro(filas, plan, mediciones, cuerpo, provisional, carrera["nombre"], recuadros, profesores, so)
    ruta = carpeta / _nombre(filas[0], provisional, so)
    salida = io.BytesIO()
    libro.save(salida)
    # BR-R17-17. El recuadro del formato se reinyecta en memoria y el archivo se escribe solo si todo terminó bien.
    contenido = forma_r18.reinyectar_forma(salida.getvalue(), fragmento=forma_r18.FRAGMENTO_R17, hoja=forma_r18.HOJA_R17)
    ruta.write_bytes(contenido)
    return ruta


def plan_de_la_carga(conexion: psycopg.Connection, carga_id: int) -> list[dict[str, Any]]:
    """Los PI del plan de la carga, de su carrera y su periodo, con pi_id, codigo, descripcion, instrumento y descripcion_instrumento.

    Es la consulta del bloque I del R-17, que la ruta 32 de la spec 027 reusa para que sus PI digan lo mismo que el R-17 de la misma carga.
    """
    return _leer(conexion, _PLAN, carga_id)


def _leer(conexion: psycopg.Connection, consulta: str, *parametros: object) -> list[dict[str, Any]]:
    with conexion.cursor(row_factory=dict_row) as cursor:
        return cursor.execute(consulta, parametros).fetchall()


def _profesores(conexion: psycopg.Connection, carga_id: int) -> str | None:
    """Texto de D10 con los profesores con nombre de la sección de la carga, o None si ninguno lo tiene (BR-R17-14)."""
    [columna] = _leer(conexion, _TIENE_NOMBRE)
    if not columna["existe"]:
        return None
    return profesores_de_d10([(fila["usuario_id"], fila["nombre"]) for fila in _leer(conexion, _PROFESORES, carga_id)])


def clave_de_orden(nombre: str) -> str:
    """Clave de orden alfabético de un nombre, en NFD sin marcas diacríticas y con casefold(), así «Ángel» va con «A»."""
    descompuesto = unicodedata.normalize("NFD", nombre)
    return "".join(c for c in descompuesto if not unicodedata.combining(c)).casefold()


def profesores_de_d10(profesores: list[tuple[int, str]]) -> str | None:
    """Nombres de los profesores unidos con «, » en orden alfabético estable, o None si no hay ninguno (BR-R17-14).

    Cada profesor es (usuario_id, nombre). El orden usa clave_de_orden() y el usuario_id desempata a los homónimos, que
    salen los dos. Es el valor provisional de D-12 (D10 con los nombres de la sección), aislado en esta función y en
    _profesores() para revertirlo sin tocar el resto de la cabecera.
    """
    if not profesores:
        return None
    return ", ".join(nombre for _, nombre in sorted(profesores, key=lambda p: (clave_de_orden(p[1]), p[0])))


def alto_de_la_fila_10(lineas: int) -> float:
    """Alto de la fila 10 para las líneas de D10:I10, de 15 puntos por línea y sin pasar de 409, el tope de Excel."""
    return min(TOPE_DE_ALTO, max(ALTO_DE_LINEA, ALTO_DE_LINEA * lineas))


def alto_de_fila_del_bloque_i(descripcion_pi: str | None, descripcion_instrumento: str | None) -> float:
    """Alto con el que una fila del bloque I muestra entera la descripción del PI y la del instrumento (BR-R17-11).

    lineas_del_recuadro() cuenta caracteres de la letra de 11 puntos, así que el ancho de cada celda se escala a su
    letra, y cada línea mide los 15 puntos de ALTO_DE_LINEA escalados igual, más 4 de margen. Sin texto da 0, y nunca
    pasa de 409, el tope de Excel.
    """
    alto = 0.0
    for texto, (ancho, letra) in zip((descripcion_pi, descripcion_instrumento), MEDIDAS_DEL_BLOQUE_I, strict=True):
        if texto:
            lineas = lineas_del_recuadro(texto, ancho * 11 / letra)
            alto = max(alto, lineas * ALTO_DE_LINEA * letra / 11 + 4.0)
    return min(TOPE_DE_ALTO, alto)


def _analisis_vigente(conexion: psycopg.Connection, carga_id: int, so: int | None = None) -> list[dict[str, Any]] | None:
    """Cada PI de la carga con su registro en la declaración vigente, o None si falta la declaración o le falta un PI.

    Una base anterior a V1_15 no tiene dónde guardar la declaración, así que su carga tampoco la tiene y recibe el
    mismo resultado, en lugar de un 500 por la tabla que falta.
    """
    [tabla] = _leer(conexion, "SELECT to_regclass('abet.mejora_declaracion') IS NOT NULL AS existe")
    if not tabla["existe"]:
        return None
    [vigente] = _leer(conexion, _VIGENTE, carga_id)
    if vigente["declaracion_id"] is None:
        return None
    with conexion.cursor(row_factory=dict_row) as cursor:
        pis = cursor.execute(_ANALISIS, {"vigente": vigente["declaracion_id"], "carga": carga_id, "so": so}).fetchall()
    if any(pi["con_calificados"] and pi["tipo"] is None for pi in pis):
        return None
    return pis


def _recuadros(conexion: psycopg.Connection, carga_id: int, so: int | None = None) -> tuple[str, str]:
    """Textos de B29 y B34 desde la declaración vigente, o DeclaracionPendiente si falta o le falta un PI.

    Con so solo entran los PI de ese SO, y la completitud de la declaración ya se comprobó sobre la carga entera en disponibilidad().
    """
    pis = _analisis_vigente(conexion, carga_id, so)
    if pis is None:
        raise DeclaracionPendiente()
    return componer_recuadros([
        (pi["pi"], pi["tipo"], pi["causa"], pi["accion"]) if pi["con_calificados"] else (pi["pi"], None, "", "")
        for pi in pis])


def _nombre(fila: dict[str, Any], provisional: bool, so: int | None = None) -> str:
    # ck_asignatura_codigo, ck_seccion_numero y ck_periodo_codigo dejan solo cifras y guiones en el nombre.
    sufijo = "_PROVISIONAL" if provisional else ""
    del_so = "" if so is None else f"_SO{so}"
    return f"R017_{fila['codigo_asignatura']}_{fila['seccion']}_{fila['periodo']}{del_so}{sufijo}.xlsx"


def _libro(
    filas: list[dict[str, Any]],
    plan: dict[str, dict[str, Any]],
    mediciones: list[dict[str, Any]],
    cuerpo: dict[str, Any],
    provisional: bool,
    carrera: str,
    recuadros: tuple[str, str] | None,
    profesores: str | None,
    so: int | None = None,
) -> Workbook:
    libro = load_workbook(PLANTILLA)
    hoja = libro[HOJA]
    filas_extra = max(0, len(filas) - len(FILAS_DEL_BLOQUE_I))
    if filas_extra:
        _ampliar_plantilla(hoja, filas_extra)
    _sin_rellenos_automaticos(hoja)
    _logotipo(hoja)
    _cabecera(hoja, filas, carrera)
    _profesores_en_d10(hoja, profesores)
    if provisional:
        _franja(hoja, cuerpo)
    _bloques(hoja, filas, plan, filas_extra)
    _frecuencias(hoja, filas, filas_extra)
    for rango in (f"B15:I{19 + filas_extra}", f"B{23 + filas_extra}:I{26 + 2 * filas_extra}",
                  f"K{23 + filas_extra}:M{26 + filas_extra}", f"K{28 + filas_extra}:Q{28 + filas_extra + len(filas)}"):
        celdas.centrar_tabla(hoja, rango)
    encabezado_ii = FILAS_DEL_BLOQUE_II[0] + filas_extra - 1
    rotulo_pi = hoja[f"B{encabezado_ii}"]
    alineacion = copy(rotulo_pi.alignment)
    alineacion.wrap_text = True
    rotulo_pi.alignment = alineacion
    dimension = hoja.row_dimensions[encabezado_ii]
    dimension.height = max(dimension.height or 0.0, 2 * ALTO_DE_LINEA)
    if recuadros is not None:
        aplicar_recuadros(hoja, *recuadros, desplazamiento=2 * filas_extra)
    _matriz(hoja, mediciones)
    _hoja_constancia(libro.create_sheet("Constancia"), cuerpo, provisional, so)
    _propiedades(libro, filas[0], provisional)
    return libro


def _ampliar_plantilla(hoja: Worksheet, cantidad: int) -> None:
    """Da una fila por PI adicional en cada bloque sin modificar el archivo base."""
    fin_i = FILAS_DEL_BLOQUE_I[-1]
    fin_ii = FILAS_DEL_BLOQUE_II[-1] + cantidad
    _insertar_filas(hoja, fin_i + 1, cantidad)
    _insertar_filas(hoja, fin_ii + 1, cantidad)

    for origen in (fin_i, fin_ii):
        combinadas = [rango for rango in hoja.merged_cells.ranges if rango.min_row == rango.max_row == origen
                       and rango.max_col <= 9]
        for destino in range(origen + 1, origen + cantidad + 1):
            hoja.row_dimensions[destino].height = hoja.row_dimensions[origen].height
            for columna in range(2, 10):
                hoja.cell(destino, columna)._style = copy(hoja.cell(origen, columna)._style)
            for rango in combinadas:
                hoja.merge_cells(start_row=destino, start_column=rango.min_col,
                                 end_row=destino, end_column=rango.max_col)

    comienzo_ii = FILAS_DEL_BLOQUE_II[0] + cantidad
    formatos = hoja.conditional_formatting
    rango_original = f"E{comienzo_ii}:F{fin_ii}"
    reglas = formatos[rango_original]
    del formatos[rango_original]
    for regla in reglas:
        formatos.add(f"E{comienzo_ii}:F{fin_ii + cantidad}", regla)


def _insertar_filas(hoja: Worksheet, inicio: int, cantidad: int) -> None:
    """Desplaza también la geometría de la plantilla que insert_rows no mueve."""
    hoja.insert_rows(inicio, cantidad)
    rangos = hoja.merged_cells.ranges
    originales = tuple(rangos)
    rangos.clear()
    for rango in originales:
        if rango.min_row >= inicio:
            rango.shift(row_shift=cantidad)
        rangos.add(rango)
    for numero in sorted(hoja.row_dimensions, reverse=True):
        if numero >= inicio:
            dimension = hoja.row_dimensions.pop(numero)
            dimension.index = numero + cantidad
            hoja.row_dimensions[dimension.index] = dimension
    formatos = hoja.conditional_formatting
    for formato in list(formatos):
        reglas = formato.rules
        del formatos[str(formato.sqref)]
        destinos = [_rango_desplazado(str(rango), inicio, cantidad) for rango in formato.sqref.ranges]
        for regla in reglas:
            formatos.add(" ".join(destinos), regla)
    tabla = hoja.tables[TABLA]
    tabla.ref = _rango_desplazado(tabla.ref, inicio, cantidad)
    if tabla.autoFilter is not None:
        tabla.autoFilter.ref = tabla.ref


def _matriz(hoja: Worksheet, mediciones: list[dict[str, Any]]) -> None:
    """Reemplaza Tabla26 por la matriz de estudiantes por PI, del tamaño exacto de la carga (BR-R17-08).

    Encabezado en la fila de la tabla de la plantilla (42, más 2 por cada fila extra de los bloques): B dice «CÓDIGO DEL
    ESTUDIANTE» y de la C en adelante hay un encabezado «PI x.y» por PI, en el orden en que llegan las mediciones, que es
    el de (so_numero, numero). Cada estudiante tiene una fila, en el orden de su primera aparición, con su código en B y
    su nivel original en la columna de cada PI, o la celda vacía si no tiene evidencia. La tabla vieja se borra y se crea
    otra con el mismo nombre y estilo, con su filtro y sus columnas con los nombres exactos de los encabezados, porque si
    no Excel repara el libro. Los estilos se copian de la plantilla antes de vaciar su zona, que va de B a J desde el
    encabezado hasta la última fila de la plantilla (184 más lo que desplazan los bloques): lo que la matriz no ocupa
    queda sin valor ni formato, sin filas vacías con borde debajo ni columnas sobrantes.
    """
    vieja = hoja.tables[TABLA]
    _, encabezado, _, ultima_de_la_plantilla = range_boundaries(vieja.ref)
    estilo_de_la_tabla = copy(vieja.tableStyleInfo)
    estilo_del_encabezado_b, estilo_del_encabezado_pi = (copy(hoja.cell(encabezado, columna)._style) for columna in (2, 6))
    estilo_del_dato_b, estilo_del_dato_pi = (copy(hoja.cell(encabezado + 1, columna)._style) for columna in (2, 6))
    pis = list(dict.fromkeys(medicion["pi"] for medicion in mediciones))
    estudiantes = list(dict.fromkeys(medicion["estudiante"] for medicion in mediciones))
    fila_de = {estudiante: encabezado + 1 + indice for indice, estudiante in enumerate(estudiantes)}
    columna_de = {pi: 3 + indice for indice, pi in enumerate(pis)}
    ultima_fila = encabezado + max(1, len(estudiantes))
    ultima_columna = 2 + len(pis)

    del hoja.tables[TABLA]
    for fila in range(encabezado, max(ultima_de_la_plantilla, ultima_fila) + 1):
        for columna in range(2, max(10, ultima_columna) + 1):
            celda = hoja.cell(fila, columna)
            celda.value = None
            celda._style = StyleArray()

    encabezados = ["CÓDIGO DEL ESTUDIANTE", *(f"PI {pi}" for pi in pis)]
    for columna, texto in enumerate(encabezados, start=2):
        celda = hoja.cell(encabezado, columna)
        celda._style = copy(estilo_del_encabezado_b if columna == 2 else estilo_del_encabezado_pi)
        celda.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        _escribir(hoja, celda.coordinate, texto)
    hoja.row_dimensions[encabezado].height = ALTO_DEL_ENCABEZADO_DE_LA_TABLA
    for fila in range(encabezado + 1, ultima_fila + 1):
        for columna in range(2, ultima_columna + 1):
            celda = hoja.cell(fila, columna)
            celda._style = copy(estilo_del_dato_b if columna == 2 else estilo_del_dato_pi)
            celda.alignment = Alignment(horizontal="center", vertical="center")
    for estudiante, fila in fila_de.items():
        _escribir(hoja, f"B{fila}", estudiante)
    for medicion in mediciones:
        _escribir(hoja, f"{get_column_letter(columna_de[medicion['pi']])}{fila_de[medicion['estudiante']]}",
                  medicion["nivel_original"])

    referencia = f"B{encabezado}:{get_column_letter(ultima_columna)}{ultima_fila}"
    nueva = Table(displayName=TABLA, name=TABLA, ref=referencia, autoFilter=AutoFilter(ref=referencia),
                  tableStyleInfo=estilo_de_la_tabla)
    nueva.tableColumns = [TableColumn(id=numero, name=texto) for numero, texto in enumerate(encabezados, start=1)]
    hoja.add_table(nueva)


def _rango_desplazado(referencia: str, inicio: int, cantidad: int) -> str:
    rango = CellRange(referencia)
    if rango.min_row >= inicio:
        rango.shift(row_shift=cantidad)
    return str(rango)


# El escritor de celdas es el de abet_carga/celdas.py, que comparte con el R-18 propuesto (spec 016, BR-R18-05).
_escribir = celdas.escribir


def _sin_rellenos_automaticos(hoja: Worksheet) -> None:
    """Pinta de blanco el relleno automático que tres formatos condicionales de E24:F26 heredan de la plantilla.

    En la hoja original esos estilos traen patternType="none", que openpyxl lee como un valor vacío y
    no escribe, y sin él el relleno automático se ve negro bajo la fuente roja en cuanto la celda tiene
    un porcentaje. El blanco conserva la prioridad de cada regla y deja la celda como en la hoja
    original, que no tiene relleno propio.
    """
    for formato in hoja.conditional_formatting:
        for regla in formato.rules:
            relleno = regla.dxf.fill if regla.dxf is not None else None
            if relleno is not None and relleno.patternType is None and relleno.bgColor.type == "auto":
                regla.dxf.fill = PatternFill(bgColor=BLANCO)


def _logotipo(hoja: Worksheet) -> None:
    # El ancla de la hoja original, en unidades métricas inglesas (English Metric Units, EMU), de B1 a B4.
    imagen = Image(str(LOGOTIPO))
    imagen.anchor = TwoCellAnchor(editAs="oneCell", _from=AnchorMarker(col=1, colOff=19050, row=0, rowOff=0),
                                  to=AnchorMarker(col=1, colOff=744818, row=3, rowOff=140297))
    hoja.add_image(imagen)


def _cabecera(hoja: Worksheet, filas: list[dict[str, Any]], carrera: str) -> None:
    primera = filas[0]
    # BR-R17-13. B6 es la única celda de la plantilla que nombra una carrera, y dice la de la carga.
    _escribir(hoja, "B6", f"Carrera de {carrera}")
    cabecera = (("D8", "codigo_asignatura"), ("D9", "asignatura"), ("D11", "seccion"), ("I11", "periodo"))
    for referencia, clave in cabecera:
        _escribir(hoja, referencia, primera[clave])
    resultados = sorted({fila["so"] for fila in filas})
    _escribir(hoja, "B15", f"Student Outcome (SO) {constancia.lista([str(so) for so in resultados])}")


def _profesores_en_d10(hoja: Worksheet, profesores: str | None) -> None:
    """D10:I10 con ajuste de texto y la fila 10 tan alta como pide su texto. Sin nombres, la celda y la fila quedan como en la plantilla."""
    alineacion = hoja["D10"].alignment
    hoja["D10"].alignment = Alignment(horizontal=alineacion.horizontal or "left", vertical="top", wrap_text=True)
    if profesores is None:
        return
    _escribir(hoja, "D10", profesores)
    lineas = lineas_del_recuadro(profesores, ANCHO_DE_D10_I10)
    if lineas > 1:
        hoja.row_dimensions[10].height = alto_de_la_fila_10(lineas)


def componer_recuadros(pis: list[tuple[str, str | None, str, str]]) -> tuple[str, str]:
    """Compone un bloque por PI para el recuadro de causas y el de acciones.

    Un PI con tipo lleva «PI 5.2: Oportunidad de mejora», el rótulo en su propia línea y el texto debajo. Uno sin
    calificaciones lleva una sola línea. Una línea vacía separa los bloques.
    """
    causas = []
    acciones = []
    # El tipo usa el vocabulario de tipo_de_registro(), de la ruta 13 y de ck_mejora_declaracion_pi_tipo (BR-MEJORA-03).
    rotulos = {"OPORTUNIDAD_MEJORA": "Oportunidad de mejora", "BUENA_PRACTICA": "Buena práctica"}
    for pi, tipo, causa, accion in pis:
        if tipo is None:
            bloque = f"PI {pi}: Sin calificaciones en esta carga."
            causas.append(bloque)
            acciones.append(bloque)
        else:
            if tipo not in rotulos:
                raise ValueError(f"Tipo de registro desconocido para el PI {pi}: {tipo!r}.")
            encabezado = f"PI {pi}: {rotulos[tipo]}\n"
            causas.append(encabezado + causa)
            acciones.append(encabezado + accion)
    return "\n\n".join(causas), "\n\n".join(acciones)


def lineas_del_recuadro(texto: str, ancho: float = 208.6) -> int:
    """Estima las líneas de texto y cuenta cada renglón vacío como una línea."""
    capacidad = max(1, int(ancho * 0.9))
    return sum(
        max(1, (len(renglon) + capacidad - 1) // capacidad)
        for renglon in texto.split("\n")
    )


def alto_de_fila_final(lineas: int) -> float:
    """Descuenta los 30 puntos de las dos primeras filas y limita la altura final."""
    return min(409.0, max(15.0, 15.0 * lineas - 30.0))


def aplicar_recuadros(hoja: Worksheet, texto_a: str, texto_b: str, *, desplazamiento: int = 0) -> None:
    """Escribe ambos recuadros y ajusta la altura de su última fila."""
    alineacion = Alignment(horizontal="left", vertical="top", wrap_text=True)
    for inicio, texto in ((29 + desplazamiento, texto_a), (34 + desplazamiento, texto_b)):
        celda = f"B{inicio}"
        _escribir(hoja, celda, texto)
        hoja[celda].alignment = alineacion
        hoja.row_dimensions[inicio + 2].height = alto_de_fila_final(lineas_del_recuadro(texto))


def _franja(hoja: Worksheet, cuerpo: dict[str, Any]) -> None:
    if cuerpo["conjunto_reglas_estado"] == "APROBADO":
        texto = ("R-17 PROVISIONAL. Las reglas de la carrera están aprobadas, pero no definen todos los "
                 "parámetros que usa el R-17.")
    else:
        texto = "R-17 PROVISIONAL. Las reglas de la carrera aún no están aprobadas."
    hoja.merge_cells("B7:I7")
    _escribir(hoja, "B7", texto)
    hoja["B7"].font = Font(name=FUENTE, size=11, bold=True, color="FFC00000")
    hoja["B7"].fill = PatternFill(fill_type="solid", start_color="FFFFF2CC", end_color="FFFFF2CC")
    hoja["B7"].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    hoja.row_dimensions[7].height = 30


def _bloques(hoja: Worksheet, filas: list[dict[str, Any]], plan: dict[str, dict[str, Any]], filas_extra: int) -> None:
    # BR-R17-11, cambio del 2026-12-09. La plantilla solo ajusta el texto en G17, así que de G18 en adelante la
    # descripción del instrumento salía en una sola línea, cortada. Cada G del bloque I toma la letra de G17 (Calibri 9,
    # en negrita y del mismo azul que B, C y E) y su alineación, con ajuste de texto, y su fila crece si alguna de sus dos
    # descripciones no cabe en el alto que trae, sin achicarse nunca.
    modelo = hoja[f"G{FILAS_DEL_BLOQUE_I[0]}"]
    letra, alineacion = copy(modelo.font), copy(modelo.alignment)
    for indice, fila in enumerate(filas):
        detalle = plan[fila["pi"]]
        bloque_i = FILAS_DEL_BLOQUE_I[0] + indice
        bloque_ii = FILAS_DEL_BLOQUE_II[0] + filas_extra + indice
        _escribir(hoja, f"B{bloque_i}", fila["pi"])
        _escribir(hoja, f"C{bloque_i}", detalle["descripcion"])
        _escribir(hoja, f"E{bloque_i}", detalle["instrumento"])
        # BR-R17-11. La descripción del instrumento sale de la base, y un PI sin ella deja vacía su celda de G.
        _escribir(hoja, f"G{bloque_i}", detalle["descripcion_instrumento"])
        hoja[f"G{bloque_i}"].font = letra
        hoja[f"G{bloque_i}"].alignment = alineacion
        alto = alto_de_fila_del_bloque_i(detalle["descripcion"], detalle["descripcion_instrumento"])
        if alto > (hoja.row_dimensions[bloque_i].height or ALTO_DE_LINEA):
            hoja.row_dimensions[bloque_i].height = alto
        _escribir(hoja, f"B{bloque_ii}", fila["pi"])
        _escribir(hoja, f"C{bloque_ii}", detalle["instrumento"])
        _escribir(hoja, f"E{bloque_ii}", _fraccion(fila["pct_logro_sobre_calificados"]), "0.0%")
        _escribir(hoja, f"G{bloque_ii}", _fraccion(fila["meta_logro_pct"]))
        _escribir(hoja, f"H{bloque_ii}", _plan_de_accion(fila))
    for fila_i, fila_ii in zip(FILAS_DEL_BLOQUE_I[len(filas):], FILAS_DEL_BLOQUE_II[len(filas):], strict=True):
        hoja.row_dimensions[fila_i].hidden = True
        # K:M comparte las filas del bloque II. Se retira solo el recuadro vacío de B:I para mantener visibles los totales.
        for celda in hoja[f"B{fila_ii}:I{fila_ii}"][0]:
            celda.border = Border()
            celda.fill = PatternFill()


def _plan_de_accion(fila: dict[str, Any]) -> str | None:
    """Texto de la celda H con la regla de la meta de la ruta 12 (BR-RESULTADOS-06), o None sin logro o sin meta."""
    logrado = resultados.en_meta(fila["pct_logro_sobre_calificados"], fila["meta_logro_pct"])
    if logrado is None:
        return None
    return LOGRADO if logrado else NO_LOGRADO


def _frecuencias(hoja: Worksheet, filas: list[dict[str, Any]], filas_extra: int) -> None:
    primera = FILAS_DE_FRECUENCIAS[0] + filas_extra
    for columna, rotulo in zip("KLMNOPQ", ENCABEZADOS_DE_FRECUENCIAS, strict=True):
        encabezado = f"{columna}{primera - 1}"
        _escribir(hoja, encabezado, rotulo)
        hoja[encabezado].font = Font(name=FUENTE, size=11, bold=True)
        # K y L traen su ancho de la plantilla; de M a Q la hoja original no fija ninguno, y los anchos de hoy no cambian
        # aunque los encabezados sean más largos: se ajustan en varias líneas y la fila crece (spec 020, FR-108).
        if columna in ANCHOS_DE_FRECUENCIAS:
            hoja.column_dimensions[columna].width = ANCHOS_DE_FRECUENCIAS[columna]
            hoja[encabezado].alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    # openpyxl no calcula el alto de una fila, así que se fija el que muestra entero el encabezado más largo.
    lineas = max(lineas_del_recuadro(rotulo, ANCHOS_DE_FRECUENCIAS[columna])
                 for columna, rotulo in zip("KLMNOPQ", ENCABEZADOS_DE_FRECUENCIAS, strict=True)
                 if columna in ANCHOS_DE_FRECUENCIAS)
    hoja.row_dimensions[primera - 1].height = max(hoja.row_dimensions[primera - 1].height or 0.0,
                                                 ALTO_DE_LINEA * lineas + 4.0)
    for numero, fila in enumerate(filas, start=primera):
        # Un PI sin ninguna calificación deja vacías las columnas P y Q, que no tienen denominador (2026-12-08).
        sin_calificar = fila["n_total"] - fila["n_sin_evidencia"] == 0
        valores = (fila["pi"], fila["n_nivel_1"], fila["n_nivel_2"], fila["n_nivel_3"], fila["n_nivel_4"],
                   _logran(fila), None if sin_calificar else _fraccion(fila["pct_logro_sobre_total_con_sin_evidencia"]))
        for columna, valor in zip("KLMNOPQ", valores, strict=True):
            _escribir(hoja, f"{columna}{numero}", valor)
        hoja[f"Q{numero}"].number_format = "0.0%"
    bajos = sum(fila["n_nivel_1"] + fila["n_nivel_2"] for fila in filas)
    altos = sum(fila["n_nivel_3"] + fila["n_nivel_4"] for fila in filas)
    _escribir(hoja, f"M{24 + filas_extra}", bajos)
    _escribir(hoja, f"M{25 + filas_extra}", altos)
    _escribir(hoja, f"M{26 + filas_extra}", altos / (bajos + altos) if bajos + altos else None)


def _logran(fila: dict[str, Any]) -> str | None:
    """«7 de 11», con los calificados como n_total - n_sin_evidencia (BR-R17-03)."""
    if fila["n_esperado_o_superior"] is None or fila["n_total"] == fila["n_sin_evidencia"]:
        return None
    return f"{fila['n_esperado_o_superior']} de {fila['n_total'] - fila['n_sin_evidencia']}"


def _hoja_constancia(hoja: Worksheet, cuerpo: dict[str, Any], provisional: bool, so: int | None = None) -> None:
    autor = f"Subido por {cuerpo['subida_por']}" if cuerpo["subida_por"] else "Sin registro de quién subió la carga"
    # BR-R17-18 (J-195). Con so, la constancia describe la carga entera y una primera línea lo dice (FR-234).
    del_so = [] if so is None else [(f"Este R-17 muestra solo los PI del SO {so}. La constancia describe la carga completa.", None)]
    filas: list[tuple[object, object]] = [*del_so, ("Constancia de la carga", None), (None, None), *_datos(cuerpo, provisional)]
    filas += [(autor, None)]
    desplazamiento = len(del_so)
    oraciones = [*range(1, desplazamiento + 2), len(filas)]
    filas += [(None, None), ("Avisos", len(cuerpo["avisos"]))]
    filas += [(_linea_de_aviso(aviso), aviso["mensaje"]) for aviso in cuerpo["avisos"]]
    filas += [("Rechazos de fila", len(cuerpo["rechazos"]))]
    filas += [(_linea_de_rechazo(rechazo), rechazo["mensaje"]) for rechazo in cuerpo["rechazos"]]
    filas += [(None, None), (FRASE_FINAL, None)]
    oraciones.append(len(filas))
    for numero, (rotulo, valor) in enumerate(filas, start=1):
        _escribir(hoja, f"A{numero}", rotulo)
        _escribir(hoja, f"B{numero}", valor)
        for columna in "AB":
            hoja[f"{columna}{numero}"].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
    # El título, el autor y la frase final son oraciones que ocupan las dos columnas.
    for numero in oraciones:
        hoja.merge_cells(start_row=numero, start_column=1, end_row=numero, end_column=2)
    celdas.centrar_tabla(hoja, f"A1:B{len(filas)}")
    hoja[f"A{desplazamiento + 1}"].font = Font(name=FUENTE, size=14, bold=True)
    hoja.column_dimensions["A"].width = 48
    hoja.column_dimensions["B"].width = 75
    # Una página A4 de ancho y tantas de alto como haga falta, para que rótulos y valores no se separen.
    hoja.page_setup.paperSize = hoja.PAPERSIZE_A4
    hoja.page_setup.fitToWidth = 1
    hoja.page_setup.fitToHeight = 0
    hoja.sheet_properties.pageSetUpPr.fitToPage = True


def _datos(cuerpo: dict[str, Any], provisional: bool) -> list[tuple[object, object]]:
    seccion = cuerpo["seccion"]
    cuentas = " / ".join(str(cuerpo[clave]) for clave in
                         ("filas_de_datos", "filas_leidas", "filas_aceptadas", "filas_rechazadas"))
    return [
        ("Carga", cuerpo["carga_id"]),
        ("Sección", f"{seccion['numero']} de {seccion['asignatura']} en {seccion['periodo']}"),
        ("Archivo", cuerpo["nombre_archivo"]),
        ("Hoja", cuerpo["hoja"] if cuerpo["hoja"] is not None else SIN_HOJA),
        ("Filas de datos / leídas / aceptadas / rechazadas", cuentas),
        ("Huella del archivo (SHA-256)", cuerpo["sha256"]),
        ("Estado", cuerpo["estado"]),
        ("Versión del programa", cuerpo["programa_version"]),
        ("Conjunto de reglas", f"{cuerpo['conjunto_reglas']} ({cuerpo['conjunto_reglas_estado']})"),
        ("Parámetros pendientes", constancia.lista(cuerpo["parametros_pendientes"]) or "Ninguno"),
        ("Carácter del R-17", "PROVISIONAL" if provisional else "OFICIAL"),
        ("Columnas de PI", constancia.lista([_columna(columna) for columna in cuerpo["columnas"]])),
        ("Inicio (hora de Lima)", cuerpo["iniciada_en"]),
        ("Fin (hora de Lima)", cuerpo["terminada_en"]),
    ]


def _columna(columna: dict[str, Any]) -> str:
    puntaje = columna["puntaje_maximo_declarado"]
    total = constancia.puntos(puntaje) if puntaje is not None else "sin puntaje máximo registrado"
    return f"{columna['pi']} ({total})"


def _linea_de_aviso(aviso: dict[str, Any]) -> str:
    return f"{aviso['motivo']} en el PI {aviso['pi']}" if aviso["pi"] else aviso["motivo"]


def _linea_de_rechazo(rechazo: dict[str, Any]) -> str:
    partes = [f"Fila {rechazo['fila']}"] if rechazo["fila"] is not None else []
    partes += [f"PI {rechazo['pi']}"] if rechazo["pi"] else []
    return ", ".join([*partes, rechazo["motivo"], rechazo["efecto"]])


def _propiedades(libro: Workbook, fila: dict[str, Any], provisional: bool) -> None:
    titulo = f"R-17 {fila['codigo_asignatura']} {fila['seccion']} {fila['periodo']}"
    libro.properties.title = f"{titulo} PROVISIONAL" if provisional else titulo
    libro.properties.creator = AUTOR
    libro.properties.lastModifiedBy = AUTOR
    # openpyxl guarda las fechas de las propiedades en hora universal y sin huso.
    libro.properties.created = datetime.now(timezone.utc).replace(tzinfo=None)


def _fraccion(porcentaje: Decimal | None) -> float | None:
    """Porcentaje de la vista, como 63,6, en la fracción que muestra el formato de Excel, 0,636."""
    return float(porcentaje / 100) if porcentaje is not None else None
