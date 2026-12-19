"""Cargas de prueba para las pruebas del R-17 y de la constancia (T035).

La carga real la escribe abet_carga/carga.py (T033), así que estas ayudas preparan la base sin ella,
con la conexión del dueño de una base desechable de tests/base_desechable.py y siempre con
parámetros de psycopg. Parten de db/pruebas/datos_sinteticos.sql, que publica la 410 de 450002 con
63,6 / 63,6 / 72,7 y 33 mediciones, y de db/datos/periodo_2026_2_inventado.sql, que registra la 411
y los usuarios de prueba.

preparar_410() deja la carga de los datos sintéticos como la deja la subida del export correcto, con
la hoja de Blackboard, la huella SHA-256 (Secure Hash Algorithm de 256 bits) del archivo de
tests/datos_inventados/ y docente410 como autor. con_error() la reemplaza por la carga del export
con el 5 en la fila 3, sin las mediciones de 99000002 y con su rechazo NIVEL_FUERA_DE_ESCALA, que da
60,0 / 60,0 / 70,0 y 30 mediciones, como la sección 7 de db/pruebas/pruebas.sql. aprobar() la
reemplaza con el conjunto inventado R-PRUEBA-APROBADO del caso A03 de pruebas.sql. publicar() y
rechazar() registran cargas nuevas de cualquier asignatura y sección del plan. Los códigos son
inventados, de 99000000 a 99999999, y los correos terminan en @example.invalid.

Para la spec 005 (T037, FR-017), conjunto_semaforo() registra R-PRUEBA-SEMAFORO, APROBADO y completo, con
META_LOGRO 0,80, NIVEL_ESPERADO 3 y CORTE_ROJO 0,75, cada uno cambiable, y declarar() registra y declara la
causa y la acción de prueba de cada PI con calificados de una carga PUBLICADA, como la ruta 16, porque desde
US-49 el R-17 sale solo con la declaración vigente completa.

Para la spec 015 (T024), conjunto_sin_meta() registra R-PRUEBA-SIN-META, en BORRADOR, con NIVEL_ESPERADO 3 DEFINIDO y
META_LOGRO PENDIENTE, para que ningún indicador traiga las cifras de la meta.

Para la spec 006, base_de_partida_006() siembra la base de partida de la programación docente, sin
secciones ni profesores, y entorno_de_programacion() y correr_programacion() corren
db/herramientas/cargar_programacion.py como proceso aparte contra una base desechable, siempre con las
variables de libpq del clúster de tests/cluster_desechable.py.
"""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import psycopg

RAIZ = Path(__file__).resolve().parent.parent
SINTETICOS = RAIZ / "db" / "pruebas" / "datos_sinteticos.sql"
INVENTADOS = RAIZ / "tests" / "datos_inventados"
DOCENTE_410 = "docente410@example.invalid"
HOJA_410 = "gc_SINTETICO_20262_450002_410_f"
PERIODO = "2026-2"
BORRADOR = "R-2026-BORRADOR"
APROBADO = "R-PRUEBA-APROBADO"
SEMAFORO = "R-PRUEBA-SEMAFORO"
SIN_META = "R-PRUEBA-SIN-META"


@dataclass(frozen=True)
class Fila:
    """Fila aceptada de una carga de prueba, con un nivel por columna de PI (None es SIN_EVIDENCIA)."""

    fila_origen: int
    codigo: str
    niveles: tuple[int | None, ...]


def huella_de(nombre: str) -> str:
    """Huella del archivo de tests/datos_inventados/ con ese nombre, o la del nombre si el archivo no existe."""
    ruta = INVENTADOS / nombre
    datos = ruta.read_bytes() if ruta.is_file() else nombre.encode()
    return hashlib.sha256(datos).hexdigest()


def uno(conexion: psycopg.Connection, consulta: str, parametros: Sequence[object] = ()) -> object:
    fila = conexion.execute(consulta, parametros).fetchone()
    assert fila is not None, consulta
    return fila[0]


def usuario(conexion: psycopg.Connection, correo: str) -> int:
    return int(uno(conexion, "SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", (correo,)))


def seccion(conexion: psycopg.Connection, asignatura: str, numero: str, periodo: str = PERIODO) -> int:
    """seccion_id de la sección del periodo (2026-2 por omisión), que se registra si todavía no existe."""
    conexion.execute(
        "INSERT INTO abet.seccion (periodo_id, asignatura_id, numero) "
        "SELECT pe.periodo_id, a.asignatura_id, %s FROM abet.periodo pe, abet.asignatura a "
        "WHERE pe.codigo = %s AND a.codigo = %s ON CONFLICT DO NOTHING",
        (numero, periodo, asignatura),
    )
    return int(uno(
        conexion,
        "SELECT s.seccion_id FROM abet.seccion s JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id "
        "JOIN abet.asignatura a ON a.asignatura_id = s.asignatura_id "
        "WHERE pe.codigo = %s AND a.codigo = %s AND s.numero = %s",
        (periodo, asignatura, numero),
    ))


def plan(conexion: psycopg.Connection, asignatura: str, pis: Sequence[str]) -> None:
    """Plan de medición de la asignatura en 2026-2 con esos PI, con el instrumento del par asignatura y SO."""
    conexion.execute(
        "INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id, "
        "instrumento_id) "
        "SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id, "
        "aso.instrumento_id "
        "FROM abet.periodo pe JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026' "
        "JOIN abet.asignatura a ON a.codigo = %s "
        "JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = ANY(%s) "
        "JOIN abet.asignatura_so aso ON aso.catalogo_version_id = cv.catalogo_version_id "
        "AND aso.asignatura_id = a.asignatura_id AND aso.so_id = p.so_id "
        "WHERE pe.codigo = %s ON CONFLICT DO NOTHING",
        (asignatura, list(pis), PERIODO),
    )
    registrados = int(uno(
        conexion,
        "SELECT count(*) FROM abet.plan_medicion pm JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id "
        "JOIN abet.pi p ON p.pi_id = pm.pi_id WHERE a.codigo = %s AND p.codigo = ANY(%s)",
        (asignatura, list(pis)),
    ))
    assert registrados == len(pis), f"el catálogo no admite el plan {pis} para {asignatura}"


def carga_de(conexion: psycopg.Connection, nombre_archivo: str, estado: str = "PUBLICADA") -> int:
    return int(uno(
        conexion,
        "SELECT c.carga_id FROM abet.carga c JOIN abet.archivo_origen ao ON ao.archivo_id = c.archivo_id "
        "WHERE ao.nombre_archivo = %s AND c.estado = %s",
        (nombre_archivo, estado),
    ))


def preparar_410(conexion: psycopg.Connection) -> int:
    """Carga de datos_sinteticos.sql con la hoja, la huella y el autor que deja la subida del export correcto."""
    carga_id = carga_de(conexion, "sintetico_20262_450002_410.xlsx")
    conexion.execute(
        "UPDATE abet.archivo_origen ao SET hoja = %s, sha256 = %s FROM abet.carga c "
        "WHERE c.archivo_id = ao.archivo_id AND c.carga_id = %s",
        (HOJA_410, huella_de("sintetico_20262_450002_410.xlsx"), carga_id),
    )
    conexion.execute(
        "UPDATE abet.carga SET subida_por = %s WHERE carga_id = %s", (usuario(conexion, DOCENTE_410), carga_id)
    )
    return carga_id


def conjunto_aprobado(
    conexion: psycopg.Connection, version: str = APROBADO, *, completo: bool = True, aprobado: bool = True,
    meta_logro: float | None = 0.70, nivel_esperado: int | None = 2, corte_rojo: float | None = 0.50,
    carrera: str = "AMB",
) -> None:
    """Conjunto de reglas inventado con los valores del caso A03 de db/pruebas/pruebas.sql.

    Con completo falso deja TRATO_SIN_EVIDENCIA en PENDIENTE, así que el R-17 sigue provisional
    aunque el conjunto esté aprobado. Con aprobado falso el conjunto queda en BORRADOR con los cinco
    parámetros DEFINIDOS, y el R-17 también sigue provisional. meta_logro, nivel_esperado y corte_rojo
    cambian sus tres valores, y None deja ese parámetro en PENDIENTE (spec 005, R-PRUEBA-SEMAFORO con
    0,80, 3 y 0,75). carrera da la carrera del conjunto, AMB por omisión (IND para las secciones de 5643).
    """
    estado, por, fecha = ("APROBADO", "Comité de prueba", "2026-10-01") if aprobado else ("BORRADOR", None, None)
    conexion.execute(
        "INSERT INTO abet.conjunto_reglas (carrera_id, version, estado, aprobado_por, aprobado_en) "
        "SELECT carrera_id, %s, %s, %s, CAST(%s AS date) FROM abet.carrera WHERE codigo = %s",
        (version, estado, por, fecha, carrera),
    )
    trato = ("DEFINIDO", None, "SE_EXCLUYE_DEL_DENOMINADOR") if completo else ("PENDIENTE", None, None)
    def numero(valor: float | None) -> tuple[str, float | None, None]:
        return ("DEFINIDO" if valor is not None else "PENDIENTE", valor, None)

    valores = [
        ("META_LOGRO", *numero(meta_logro)),
        ("NIVEL_ESPERADO", *numero(nivel_esperado)),
        ("CORTE_ROJO", *numero(corte_rojo)),
        ("CONVERSION_NIVEL_0_1", "DEFINIDO", None, None),
        ("TRATO_SIN_EVIDENCIA", *trato),
    ]
    for clave, estado, numero, texto in valores:
        conexion.execute(
            "INSERT INTO abet.parametro_valor (conjunto_reglas_id, clave, estado, valor_numero, valor_texto) "
            "SELECT conjunto_reglas_id, %s, %s, %s, %s FROM abet.conjunto_reglas WHERE version = %s AND carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = %s)",
            (clave, estado, numero, texto, version, carrera),
        )
    for nivel, valor in ((1, 0.0), (2, 0.3333), (3, 0.6667), (4, 1.0)):
        conexion.execute(
            "INSERT INTO abet.conversion_nivel_0_1 (conjunto_reglas_id, nivel_original, valor_0_1) "
            "SELECT conjunto_reglas_id, %s, %s FROM abet.conjunto_reglas WHERE version = %s AND carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = %s)",
            (nivel, valor, version, carrera),
        )


def conjunto_semaforo(conexion: psycopg.Connection, version: str = SEMAFORO, **cambios: float | int | None) -> None:
    """R-PRUEBA-SEMAFORO de la spec 005, APROBADO y completo, con META_LOGRO 0,80, NIVEL_ESPERADO 3 y CORTE_ROJO 0,75.

    cambios reemplaza meta_logro, nivel_esperado o corte_rojo, y None deja ese parámetro en PENDIENTE.
    """
    valores: dict[str, Any] = {"meta_logro": 0.80, "nivel_esperado": 3, "corte_rojo": 0.75}
    desconocidos = set(cambios) - set(valores)
    assert not desconocidos, f"R-PRUEBA-SEMAFORO no tiene {sorted(desconocidos)}"
    conjunto_aprobado(conexion, version, **{**valores, **cambios})


def conjunto_sin_meta(conexion: psycopg.Connection, version: str = SIN_META) -> None:
    """R-PRUEBA-SIN-META de la spec 015, en BORRADOR, con NIVEL_ESPERADO 3 DEFINIDO y META_LOGRO PENDIENTE."""
    conjunto_aprobado(conexion, version, aprobado=False, meta_logro=None, nivel_esperado=3)


def conjunto_pendiente(conexion: psycopg.Connection, version: str) -> None:
    """Conjunto de reglas inventado en BORRADOR con sus cinco parámetros en PENDIENTE, sin nivel esperado ni meta."""
    conexion.execute(
        "INSERT INTO abet.conjunto_reglas (carrera_id, version) "
        "SELECT carrera_id, %s FROM abet.carrera WHERE codigo = 'AMB'",
        (version,),
    )
    conexion.execute(
        "INSERT INTO abet.parametro_valor (conjunto_reglas_id, clave, estado) "
        "SELECT cr.conjunto_reglas_id, p.clave, 'PENDIENTE' FROM abet.conjunto_reglas cr, abet.parametro p "
        "WHERE cr.version = %s AND cr.carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = 'AMB')",
        (version,),
    )


def reemplazar(
    conexion: psycopg.Connection,
    anterior: int,
    *,
    nombre_archivo: str | None = None,
    hoja: str = HOJA_410,
    sin_fila: int | None = None,
    rechazo: tuple[int, str, str] | None = None,
    conjunto: str | None = None,
) -> int:
    """Carga nueva que copia las columnas, los avisos, las filas y las mediciones de la anterior y la reemplaza.

    Con nombre_archivo registra otro archivo, y sin él reutiliza el de la anterior. sin_fila deja fuera
    las mediciones de esa fila, y rechazo es la fila, el PI y el motivo de su RECHAZA_FILA.
    """
    archivo_id = uno(conexion, "SELECT archivo_id FROM abet.carga WHERE carga_id = %s", (anterior,))
    if nombre_archivo is not None:
        archivo_id = uno(
            conexion,
            "INSERT INTO abet.archivo_origen (sha256, nombre_archivo, hoja, filas_de_datos) "
            "SELECT %s, %s, %s, filas_de_datos FROM abet.carga WHERE carga_id = %s RETURNING archivo_id",
            (huella_de(nombre_archivo), nombre_archivo, hoja, anterior),
        )
    nueva = int(uno(
        conexion,
        "INSERT INTO abet.carga (seccion_id, archivo_id, filas_de_datos, carrera_id, conjunto_reglas_id, "
        "programa_version, reemplaza_carga_id, subida_por) "
        "SELECT c.seccion_id, %s, c.filas_de_datos, c.carrera_id, "
        "coalesce((SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = %s AND carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = 'AMB')), c.conjunto_reglas_id), "
        "'v0.0.0-prueba', c.carga_id, c.subida_por FROM abet.carga c WHERE c.carga_id = %s RETURNING carga_id",
        (archivo_id, conjunto, anterior),
    ))
    conexion.execute(
        "INSERT INTO abet.carga_columna (carga_id, seccion_id, carrera_id, periodo_id, asignatura_id, "
        "plan_medicion_id, pi_id, pi_codigo, posicion, encabezado, bb_columna_id, puntaje_maximo_declarado) "
        "SELECT %s, seccion_id, carrera_id, periodo_id, asignatura_id, plan_medicion_id, pi_id, pi_codigo, posicion, "
        "encabezado, bb_columna_id, puntaje_maximo_declarado FROM abet.carga_columna WHERE carga_id = %s",
        (nueva, anterior),
    )
    conexion.execute(
        "INSERT INTO abet.rechazo_fila (carga_id, fila_origen, carga_columna_id, motivo, efecto) "
        "SELECT %s, NULL, nc.carga_columna_id, r.motivo, r.efecto FROM abet.rechazo_fila r "
        "JOIN abet.carga_columna ac ON ac.carga_columna_id = r.carga_columna_id "
        "JOIN abet.carga_columna nc ON nc.carga_id = %s AND nc.pi_id = ac.pi_id "
        "WHERE r.carga_id = %s AND r.efecto = 'AVISO'",
        (nueva, nueva, anterior),
    )
    excluida = -1 if sin_fila is None else sin_fila
    conexion.execute(
        "INSERT INTO abet.carga_fila (carga_id, fila_origen, estudiante_id) "
        "SELECT %s, fila_origen, estudiante_id FROM abet.carga_fila WHERE carga_id = %s AND fila_origen <> %s",
        (nueva, anterior, excluida),
    )
    conexion.execute(
        "INSERT INTO abet.medicion (carga_id, carga_columna_id, pi_id, estudiante_id, estado_evidencia, "
        "nivel_original, fila_origen) "
        "SELECT %s, nc.carga_columna_id, m.pi_id, m.estudiante_id, m.estado_evidencia, m.nivel_original, m.fila_origen "
        "FROM abet.medicion m JOIN abet.carga_columna nc ON nc.carga_id = %s AND nc.pi_id = m.pi_id "
        "WHERE m.carga_id = %s AND m.fila_origen <> %s",
        (nueva, nueva, anterior, excluida),
    )
    rechazadas = 0
    if rechazo is not None:
        fila, pi, motivo = rechazo
        conexion.execute(
            "INSERT INTO abet.rechazo_fila (carga_id, fila_origen, carga_columna_id, motivo, efecto) "
            "SELECT %s, %s, carga_columna_id, %s, 'RECHAZA_FILA' FROM abet.carga_columna "
            "WHERE carga_id = %s AND pi_codigo = %s",
            (nueva, fila, motivo, nueva, pi),
        )
        rechazadas = 1
    conexion.execute("UPDATE abet.carga SET estado = 'REEMPLAZADA' WHERE carga_id = %s", (anterior,))
    conexion.execute(
        "UPDATE abet.carga SET estado = 'PUBLICADA', filas_leidas = filas_de_datos, "
        "filas_aceptadas = filas_de_datos - %s, filas_rechazadas = %s, terminada_en = clock_timestamp() "
        "WHERE carga_id = %s",
        (rechazadas, rechazadas, nueva),
    )
    return nueva


def con_error(conexion: psycopg.Connection, anterior: int) -> int:
    """Reemplaza la carga correcta de la 410 por la del export con el 5 en el PI 5.2 de la fila 3."""
    return reemplazar(
        conexion, anterior, nombre_archivo="export_inventado_410_con_error.xlsx", sin_fila=3,
        rechazo=(3, "5.2", "NIVEL_FUERA_DE_ESCALA"),
    )


def aprobar(conexion: psycopg.Connection, anterior: int) -> int:
    """Reemplaza la carga con el mismo archivo y el conjunto R-PRUEBA-APROBADO, como el caso A03."""
    conjunto_aprobado(conexion)
    return reemplazar(conexion, anterior, conjunto=APROBADO)


# Los registros de prueba de declaracion.feature y r17_desde_la_base.feature, inventados y sin datos de estudiantes.
REGISTROS_DE_PRUEBA = {
    "410": {
        "5.1": ("La entrega coincidió con la semana de parciales.",
                "Mover la entrega a la semana 10 y revisar el avance en clase."),
        "5.2": ("Los grupos no recibieron la rúbrica antes de la entrega.", "Publicar la rúbrica en la semana 8."),
        "5.3": ("El trabajo en equipo se evaluó solo al final.", "Revisar el trabajo en equipo en dos avances."),
    },
    "412": {
        "5.1": ("Los grupos presentaron avances semanales en clase.", "Mantener las revisiones semanales del avance."),
        "5.2": ("La entrega coincidió con la semana de parciales.",
                "Mover la entrega a la semana 10 y revisar el avance en clase."),
        "5.3": ("Los roles del equipo rotaron en cada entrega.", "Compartir la rotación de roles con las otras secciones."),
    },
}


def textos_de_prueba(pi: str) -> tuple[str, str]:
    """Causa y acción inventadas del PI, sin códigos ni correos, que declarar() usa cuando no recibe otras."""
    return f"Causa de prueba del PI {pi}.", f"Acción de prueba del PI {pi}."


def clasificar(indicadores: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Copia de los elementos de indicadores del PUT de la ruta 15 con una categoría en la causa y otra en la acción.

    Son las dos primeras del catálogo, CONTENIDO y METODOLOGIA, que la ruta 16 pide en cada PI con calificados cuando
    EXIGIR_CLASIFICACION vale 1 (spec 017, T034 y FR-048). Una prueba que declara por las rutas 15 y 16 y no existe para
    probar la clasificación pasa sus elementos por aquí, y no cambia lo que afirma.
    """
    return [{**indicador, "categorias_causa": ["CONTENIDO"], "categorias_accion": ["METODOLOGIA"]}
            for indicador in indicadores]


def declarar(
    conexion: psycopg.Connection,
    carga_id: int,
    textos: dict[str, tuple[str, str]] | None = None,
    *,
    pis: Sequence[str] | None = None,
    correo: str | None = None,
    categorias: dict[str, tuple[Sequence[str], Sequence[str]]] | None = None,
) -> int:
    """Registra y declara la causa y la acción de cada PI con calificados de una carga PUBLICADA (T037, FR-017).

    Hace lo que harían las rutas 15 y 16 con la conexión del dueño de la base: sube la versión del borrador, guarda en él
    los textos de cada PI, escribe una declaración nueva, que pasa a ser la vigente, y una fila por PI con el tipo y la
    foto del logro, la meta y el semáforo de la ruta 13 (J-40). textos da (causa, acción) por PI, y un PI que no trae
    usa textos_de_prueba(). Un PI sin calificados no lleva fila aunque textos lo nombre (D-40). pis limita la declaración a esos PI, para probar una declaración incompleta. Un PI SIN_DATO
    con calificados, que la ruta 16 no deja declarar, queda como OPORTUNIDAD_MEJORA con la foto nula, que la base
    admite. categorias da (categorias_causa, categorias_accion) por PI (spec 017, T034), y un PI que no trae las deja
    vacías, que es una declaración sin clasificar. Devuelve el declaracion_id.
    """
    from app.rutas.resultados import indicadores_de_la_carga

    with conexion.transaction():
        cuerpo = indicadores_de_la_carga(conexion, carga_id)
        assert cuerpo is not None, f"la carga {carga_id} no está PUBLICADA"
        calificados = [i for i in cuerpo["indicadores"] if i["calificados"] > 0]
        if pis is not None:
            assert set(pis) <= {i["pi"] for i in calificados}, pis
            calificados = [i for i in calificados if i["pi"] in pis]
        textos = textos or {}
        categorias = categorias or {}
        # Una base anterior a V1_17 no tiene las columnas, y declarar() sigue sirviendo para sembrar la que migra (US-143).
        con_listas = bool(uno(conexion, "SELECT count(*) FROM information_schema.columns WHERE table_schema = 'abet'"
                              " AND table_name = 'mejora_borrador_pi' AND column_name = 'categorias_causa'", ()))
        assert con_listas or not categorias, "la base no tiene las listas de categorías (V1_17)"
        assert set(categorias) <= {i["pi"] for i in cuerpo["indicadores"]}, f"categorías de PI que la carga no mide: {sorted(categorias)}"
        assert set(textos) <= {i["pi"] for i in cuerpo["indicadores"]}, f"textos de PI que la carga no mide: {sorted(textos)}"
        autor = (usuario(conexion, correo) if correo else
                 int(uno(conexion, "SELECT coalesce(c.subida_por, (SELECT min(usuario_id) FROM acceso.usuario_autorizado))"
                         " FROM abet.carga c WHERE c.carga_id = %s", (carga_id,))))
        version = int(uno(
            conexion,
            "INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s) "
            "ON CONFLICT (carga_id) DO UPDATE SET version = abet.mejora_borrador.version + 1, actualizado_en = now(), "
            "actualizado_por = EXCLUDED.actualizado_por RETURNING version",
            (carga_id, autor),
        ))
        declaracion_id = int(uno(
            conexion,
            "INSERT INTO abet.mejora_declaracion (carga_id, version_borrador, declarada_por) VALUES (%s, %s, %s) "
            "RETURNING declaracion_id",
            (carga_id, version, autor),
        ))
        for indicador in calificados:
            causa, accion = textos.get(indicador["pi"]) or textos_de_prueba(indicador["pi"])
            categorias_causa, categorias_accion = (list(lista) for lista in categorias.get(indicador["pi"], ((), ())))
            pi_id = uno(conexion, "SELECT pi_id FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = %s",
                        (carga_id, indicador["pi"]))
            listas = ", categorias_causa, categorias_accion" if con_listas else ""
            conexion.execute(
                f"INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion{listas}) "
                f"VALUES (%s, %s, %s, %s{', %s, %s' if con_listas else ''}) "
                "ON CONFLICT (carga_id, pi_id) DO UPDATE SET causa = EXCLUDED.causa, accion = EXCLUDED.accion"
                + (", categorias_causa = EXCLUDED.categorias_causa, categorias_accion = EXCLUDED.categorias_accion"
                   if con_listas else ""),
                (carga_id, pi_id, causa, accion, *((categorias_causa, categorias_accion) if con_listas else ())),
            )
            semaforo = indicador["semaforo"] if indicador["semaforo"] in ("VERDE", "AMBAR", "ROJO") else None
            conexion.execute(
                "INSERT INTO abet.mejora_declaracion_pi (declaracion_id, pi_id, carga_id, tipo, causa, accion, "
                f"logro_pct, meta_pct, semaforo{listas}) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s"
                f"{', %s, %s' if con_listas else ''})",
                (declaracion_id, pi_id, carga_id, indicador["tipo_registro"] or "OPORTUNIDAD_MEJORA", causa, accion,
                 indicador["pct_sobre_calificados"] if semaforo else None,
                 indicador["meta_pct"] if semaforo else None, semaforo,
                 *((categorias_causa, categorias_accion) if con_listas else ())),
            )
    return declaracion_id


def publicar(
    conexion: psycopg.Connection,
    *,
    asignatura: str,
    numero: str,
    pis: Sequence[str],
    filas: Sequence[Fila],
    nombre_archivo: str,
    hoja: str | None = None,
    conjunto: str = BORRADOR,
    subida_por: str | None = DOCENTE_410,
    rechazos_de_fila: Sequence[tuple[int, str | None, str]] = (),
    avisos: Sequence[tuple[str | None, str]] = (),
    puntajes: dict[str, float | None] | None = None,
    estado: str = "PUBLICADA",
    periodo: str = PERIODO,
    carrera: str = "AMB",
    reemplaza: int | None = None,
) -> int:
    """Carga de una sección del plan con sus columnas, filas, mediciones, rechazos de fila y avisos.

    Cada rechazo de fila es (fila, PI o None, motivo) y cada aviso es (PI o None, motivo). Las filas
    rechazadas cuentan como filas de datos, y la carga queda en el estado pedido. periodo y carrera valen 2026-2 y AMB
    por omisión, y la spec 009 los cambia a 2026-1 e IND para las secciones de 5643, con el conjunto de reglas de esa
    carrera.
    """
    seccion_id = seccion(conexion, asignatura, numero, periodo)
    filas_de_datos = len(filas) + len(rechazos_de_fila)
    archivo_id = uno(
        conexion,
        "INSERT INTO abet.archivo_origen (sha256, nombre_archivo, hoja, filas_de_datos) "
        "VALUES (%s, %s, %s, %s) RETURNING archivo_id",
        (huella_de(nombre_archivo), nombre_archivo, hoja, filas_de_datos),
    )
    autor = usuario(conexion, subida_por) if subida_por else None
    carga_id = int(uno(
        conexion,
        "INSERT INTO abet.carga (seccion_id, archivo_id, filas_de_datos, carrera_id, conjunto_reglas_id, "
        "programa_version, subida_por, reemplaza_carga_id) "
        "SELECT %s, %s, %s, cr.carrera_id, cr.conjunto_reglas_id, 'v0.0.0-prueba', %s, %s "
        "FROM abet.conjunto_reglas cr WHERE cr.version = %s AND cr.carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = %s) RETURNING carga_id",
        (seccion_id, archivo_id, filas_de_datos, autor, reemplaza, conjunto, carrera),
    ))
    columnas = _columnas(conexion, carga_id, seccion_id, pis, puntajes or {})
    for fila in filas:
        _fila(conexion, carga_id, fila, pis, columnas)
    for fila_origen, pi, motivo in rechazos_de_fila:
        conexion.execute(
            "INSERT INTO abet.rechazo_fila (carga_id, fila_origen, carga_columna_id, motivo, efecto) "
            "VALUES (%s, %s, %s, %s, 'RECHAZA_FILA')",
            (carga_id, fila_origen, columnas.get(pi or ""), motivo),
        )
    for pi, motivo in avisos:
        conexion.execute(
            "INSERT INTO abet.rechazo_fila (carga_id, fila_origen, carga_columna_id, motivo, efecto) "
            "VALUES (%s, NULL, %s, %s, 'AVISO')",
            (carga_id, columnas.get(pi or ""), motivo),
        )
    if reemplaza is not None:
        conexion.execute("UPDATE abet.carga SET estado = 'REEMPLAZADA' WHERE carga_id = %s", (reemplaza,))
    conexion.execute(
        "UPDATE abet.carga SET estado = %s, filas_leidas = %s, filas_aceptadas = %s, filas_rechazadas = %s, "
        "terminada_en = clock_timestamp() WHERE carga_id = %s",
        (estado, filas_de_datos, len(filas), len(rechazos_de_fila), carga_id),
    )
    return carga_id


def rechazar(
    conexion: psycopg.Connection,
    *,
    motivo: str,
    nombre_archivo: str,
    hoja: str | None = HOJA_410,
    pi: str | None = None,
    asignatura: str = "450002",
    numero: str = "410",
    conjunto: str = BORRADOR,
    filas_de_datos: int = 11,
) -> int:
    """Carga RECHAZADA por estructura, sección o periodo, con su único RECHAZA_CARGA (BR-CARGA-13).

    pi es el PI que falta (PI_DEL_PLAN_AUSENTE) o que se repite (PI_REPETIDO), que la carga guarda en
    rechazo_fila.pi_id.
    """
    seccion_id = seccion(conexion, asignatura, numero)
    archivo_id = uno(
        conexion,
        "INSERT INTO abet.archivo_origen (sha256, nombre_archivo, hoja, filas_de_datos) "
        "VALUES (%s, %s, %s, %s) RETURNING archivo_id",
        (huella_de(nombre_archivo), nombre_archivo, hoja, filas_de_datos),
    )
    carga_id = int(uno(
        conexion,
        "INSERT INTO abet.carga (seccion_id, archivo_id, filas_de_datos, carrera_id, conjunto_reglas_id, "
        "programa_version, subida_por) "
        "SELECT %s, %s, %s, cr.carrera_id, cr.conjunto_reglas_id, 'v0.0.0-prueba', %s "
        "FROM abet.conjunto_reglas cr WHERE cr.version = %s AND cr.carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = 'AMB') RETURNING carga_id",
        (seccion_id, archivo_id, filas_de_datos, usuario(conexion, DOCENTE_410), conjunto),
    ))
    conexion.execute(
        "INSERT INTO abet.rechazo_fila (carga_id, fila_origen, carga_columna_id, motivo, efecto, pi_id) "
        "VALUES (%s, NULL, NULL, %s, 'RECHAZA_CARGA', "
        "(SELECT p.pi_id FROM abet.pi p "
        "JOIN abet.catalogo_version cv ON cv.catalogo_version_id = p.catalogo_version_id "
        "WHERE cv.codigo = 'AMB-2026' AND p.codigo = %s))",
        (carga_id, motivo, pi),
    )
    conexion.execute(
        "UPDATE abet.carga SET estado = 'RECHAZADA', terminada_en = clock_timestamp() WHERE carga_id = %s",
        (carga_id,),
    )
    return carga_id


def _columnas(
    conexion: psycopg.Connection,
    carga_id: int,
    seccion_id: int,
    pis: Sequence[str],
    puntajes: dict[str, float | None],
) -> dict[str, int]:
    columnas: dict[str, int] = {}
    for posicion, pi in enumerate(pis, start=5):
        puntaje = puntajes.get(pi, 4)
        encabezado = f"{pi} [Total Pts: {puntaje if puntaje is not None else 0} Score] |{90000 + posicion}"
        columnas[pi] = int(uno(
            conexion,
            "INSERT INTO abet.carga_columna (carga_id, seccion_id, carrera_id, periodo_id, asignatura_id, "
            "plan_medicion_id, pi_id, pi_codigo, posicion, encabezado, bb_columna_id, puntaje_maximo_declarado) "
            "SELECT c.carga_id, s.seccion_id, c.carrera_id, s.periodo_id, s.asignatura_id, pm.plan_medicion_id, "
            "pm.pi_id, p.codigo, %s, %s, %s, %s "
            "FROM abet.carga c JOIN abet.seccion s ON s.seccion_id = %s "
            "JOIN abet.plan_medicion pm ON pm.periodo_id = s.periodo_id AND pm.asignatura_id = s.asignatura_id "
            "AND pm.carrera_id = c.carrera_id "
            "JOIN abet.pi p ON p.pi_id = pm.pi_id AND p.codigo = %s WHERE c.carga_id = %s "
            "RETURNING carga_columna_id",
            (posicion, encabezado, str(90000 + posicion), puntaje, seccion_id, pi, carga_id),
        ))
    return columnas


def _fila(
    conexion: psycopg.Connection, carga_id: int, fila: Fila, pis: Sequence[str], columnas: dict[str, int],
) -> None:
    conexion.execute("INSERT INTO abet.estudiante (codigo) VALUES (%s) ON CONFLICT DO NOTHING", (fila.codigo,))
    estudiante_id = uno(conexion, "SELECT estudiante_id FROM abet.estudiante WHERE codigo = %s", (fila.codigo,))
    conexion.execute(
        "INSERT INTO abet.carga_fila (carga_id, fila_origen, estudiante_id) VALUES (%s, %s, %s)",
        (carga_id, fila.fila_origen, estudiante_id),
    )
    for pi, nivel in zip(pis, fila.niveles, strict=True):
        conexion.execute(
            "INSERT INTO abet.medicion (carga_id, carga_columna_id, pi_id, estudiante_id, estado_evidencia, "
            "nivel_original, fila_origen) "
            "SELECT %s, carga_columna_id, pi_id, %s, %s, %s, %s FROM abet.carga_columna WHERE carga_columna_id = %s",
            (carga_id, estudiante_id, "CALIFICADO" if nivel is not None else "SIN_EVIDENCIA", nivel,
             fila.fila_origen, columnas[pi]),
        )


def filas_inventadas(cantidad: int, *, desde: int, niveles: Sequence[int | None]) -> list[Fila]:
    """cantidad filas desde la fila 2, con códigos inventados consecutivos y los mismos niveles en cada una."""
    return [Fila(2 + i, str(desde + i), tuple(niveles)) for i in range(cantidad)]


def filas_por_nivel(conteos: Sequence[int], *, desde: int, sin_evidencia: int = 0) -> list[Fila]:
    """Una fila por alumno de un solo PI, con los conteos de alumnos en los niveles 1, 2, 3 y 4 y los sin evidencia.

    conteos son los cuatro conteos de «los niveles [a, b, c, d]» de la spec 009. Las filas empiezan en la fila 2, con
    códigos inventados consecutivos desde `desde`, que deben quedar en el rango 99.
    """
    assert len(conteos) == 4 and all(n >= 0 for n in conteos), f"se piden cuatro conteos no negativos, no {list(conteos)}"
    niveles: list[int | None] = [nivel for nivel, n in enumerate(conteos, start=1) for _ in range(n)]
    niveles += [None] * sin_evidencia
    assert 99000000 <= desde and desde + len(niveles) - 1 <= 99999999, "los códigos inventados salen del rango 99"
    return [Fila(2 + i, str(desde + i), (nivel,)) for i, nivel in enumerate(niveles)]


# Spec 006, base de partida de la programación docente y corrida del guion (T021)

COORDINACION = "coordinacion@example.invalid"
PLANES_006 = {"450002": ("5.1", "5.2", "5.3"), "450010": ("2.1", "2.2", "5.1")}
GUION_006 = RAIZ / "db" / "herramientas" / "cargar_programacion.py"


def base_de_partida_006(conexion: psycopg.Connection) -> None:
    """Base de partida de la spec 006 sobre una base con las migraciones y sin los datos de 2026-2 (FR-012).

    Siembra la vigencia de AMB-2026 en 2026-2, el plan de 450002 (5.1, 5.2 y 5.3) y el de 450010 (2.1, 2.2 y
    5.1) y a coordinacion@example.invalid con rol COORDINADOR y, desde V1_14, el alcance de la carrera AMB, sin
    secciones ni profesores. Corre con la conexión del dueño de la base y se puede repetir.
    """
    conexion.execute(
        "INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id) "
        "SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe "
        "JOIN abet.catalogo_version cv ON cv.codigo = 'AMB-2026' WHERE pe.codigo = %s ON CONFLICT DO NOTHING",
        (PERIODO,),
    )
    for asignatura, pis in PLANES_006.items():
        plan(conexion, asignatura, pis)
    conexion.execute(
        "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR') ON CONFLICT DO NOTHING",
        (COORDINACION,),
    )
    # Desde V1_14 (spec 008, BR-ACCESO-13) la coordinación ve solo lo que le dan sus filas de alcance, así que recibe la
    # carrera AMB, como en periodo_2026_2_inventado.sql y alcance_coordinacion_ambiental.sql.
    if conexion.execute("SELECT to_regclass('acceso.coordinacion_alcance')").fetchone()[0] is not None:
        conexion.execute(
            "INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id) SELECT u.usuario_id, c.carrera_id"
            " FROM acceso.usuario_autorizado u, abet.carrera c WHERE u.correo = %s AND c.codigo = 'AMB'"
            " ON CONFLICT DO NOTHING",
            (COORDINACION,),
        )


def base_del_avance_007(conexion: psycopg.Connection) -> None:
    """Base del avance de la spec 007 (avance_del_registro.feature, T038 de la spec 008).

    Sobre los datos de periodo_2026_2_inventado.sql, con la vigencia de AMB-2026 en 2026-2 y el plan de 450002, suma el
    plan de 450010 en 2026-2 con los PI 2.1, 2.2 y 5.1, el mismo de la spec 006. 450020 queda sin plan, y las secciones,
    las asignaciones y las cargas de cada escenario nacen en sus pasos. Corre con la conexión del dueño de la base.
    """
    plan(conexion, "450010", PLANES_006["450010"])


def entorno_de_programacion(base: str, *, sin_servidor: Path | None = None) -> dict[str, str]:
    """Variables de libpq para correr el guion de la spec 006 contra la base desechable base.

    El guion corre como proceso aparte y su psql toma la conexión de PGHOST, PGPORT, PGUSER y PGDATABASE, así
    que este entorno las fija siempre y nunca deja que libpq caiga en sus valores por omisión, que en la Mac
    son el clúster de localhost:5432. cluster_desechable.exigir() revisa el entorno antes de devolverlo. Con
    sin_servidor, PGHOST apunta a esa carpeta vacía y PSQL a un programa que no existe, así que un intento de
    conexión haría fallar la corrida con el código 3 sin alcanzar ningún servidor.
    """
    cluster = sys.modules.get("cluster_desechable")
    assert cluster is not None, "la fixture cluster_postgres todavía no cargó tests/cluster_desechable.py"
    entorno = {clave: valor for clave, valor in os.environ.items()
               if not clave.startswith("PG") and clave not in ("DATABASE_URL", "APP_DB_CLAVE")}
    if cluster.en_ci():
        entorno.update(PGHOST=os.environ.get("PGHOST", "localhost"), PGPORT=os.environ.get("PGPORT", "5432"))
        if "PGPASSWORD" in os.environ:
            entorno["PGPASSWORD"] = os.environ["PGPASSWORD"]
    else:
        entorno.update(PGHOST=os.environ["PGHOST"], PGPORT=os.environ["PGPORT"])
    entorno.update(PGUSER=os.environ.get("PGUSER", "postgres"), PGDATABASE=base, PGCLIENTENCODING="UTF8")
    cluster.exigir(entorno)
    if sin_servidor is not None:
        entorno.update(PGHOST=str(sin_servidor), PSQL=str(sin_servidor / "psql_que_no_existe"))
    return entorno


def correr_programacion(
    entorno: dict[str, str], *argumentos: str, guion: Path = GUION_006,
) -> subprocess.CompletedProcess[str]:
    """Corre el guion con python -I, como en el Windows de Jefferson, y devuelve su código y su informe."""
    return subprocess.run([sys.executable, "-I", str(guion), *argumentos], env=entorno, capture_output=True,
                          text=True, encoding="utf-8", check=False, timeout=120)


# Spec 016 (T020). 450004 sección 410, que dicta la cuenta COORDINADOR del Director de la carrera, y sus cuentas inventadas

DIRECCION = "direccion.amb@example.invalid"
COORD_450010 = "coord.450010@example.invalid"
EXPORT_450004_410 = "sintetico_20262_450004_410.xlsx"
PLAN_450004 = ("6.2",)
NOMBRE_DE_DIRECCION = "Profesor Inventado Direccion"


def sembrar_450004(conexion: psycopg.Connection) -> int:
    """Plan inventado de 450004 en 2026-2 con el PI 6.2 de D-66 y su sección 410, y devuelve el seccion_id.

    Corre con la conexión del dueño de la base y se puede repetir. 450004 está en el plan de estudios de AMB, así que la
    coordinación de la carrera alcanza la sección, y el export inventado de EXPORT_450004_410 trae solo la columna del 6.2.
    """
    plan(conexion, "450004", PLAN_450004)
    seccion_id = seccion(conexion, "450004", "410")
    # La guardia de datos inventados compara el curso de Blackboard del export con el de la sección (BR-CARGA-07).
    conexion.execute("UPDATE abet.seccion SET curso_blackboard = 'SINTETICO_20262_450004_410' WHERE seccion_id = %s",
                     (seccion_id,))
    return seccion_id


def cuenta_coordinador(
    conexion: psycopg.Connection, correo: str, *, carrera: str | None = None, asignatura: str | None = None,
    dicta: tuple[str, str] | None = None, nombre: str | None = None,
) -> int:
    """Cuenta COORDINADOR activa e inventada, con alcance de una carrera o de una asignatura en 2026-2 y, si dicta, con fila
    en acceso.docente_seccion en (asignatura, número). Devuelve su usuario_id. nombre queda nulo si no se da."""
    usuario_id = int(uno(conexion, "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR')"
                                   " ON CONFLICT (correo) DO UPDATE SET activo = true RETURNING usuario_id", (correo,)))
    if carrera is not None:
        conexion.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id) SELECT %s, carrera_id"
                         " FROM abet.carrera WHERE codigo = %s ON CONFLICT DO NOTHING", (usuario_id, carrera))
    if asignatura is not None:
        conexion.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
                         " SELECT %s, a.asignatura_id, p.periodo_id FROM abet.asignatura a, abet.periodo p"
                         " WHERE a.codigo = %s AND p.codigo = %s"
                         # Con destino, para que el curso que ya coordina otra cuenta falle con 23505 (J-192).
                         " ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING", (usuario_id, asignatura, PERIODO))
    if dicta is not None:
        conexion.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)"
                         " ON CONFLICT DO NOTHING", (usuario_id, seccion(conexion, *dicta)))
    if nombre is not None:
        conexion.execute("UPDATE acceso.usuario_autorizado SET nombre = %s WHERE usuario_id = %s", (nombre, usuario_id))
    return usuario_id


def base_de_direccion(conexion: psycopg.Connection) -> None:
    """Base de la spec 016 sobre los datos de 2026-2. Siembra 450004 sección 410 con su plan, a direccion.amb con alcance de
    la carrera AMB y fila de docente en esa sección, y a coord.450010 con alcance de 450010 en 2026-2 y sin fila."""
    sembrar_450004(conexion)
    cuenta_coordinador(conexion, DIRECCION, carrera="AMB", dicta=("450004", "410"))
    cuenta_coordinador(conexion, COORD_450010, asignatura="450010")


# --- Spec 022 (T330 a T334, el estado del curso, la vigencia y las rutas 29 a 31). Los cursos 999001 y 999002 del R-18 oficial ---

CURSO_022 = "999001"
CURSO_DE_UNA_SECCION_022 = "999002"
CONJUNTO_022 = "R-PRUEBA-022"
# Las cuentas de los .feature de la 022, todas inventadas. coordinacion.curso tiene una fila de asignatura, direccion.amb una
# de carrera AMB, coordinacion.otra una de asignatura de otro curso, y los profesores dictan una sección cada uno.
COORD_CURSO_022 = "coordinacion.curso@example.invalid"
COORD_OTRA_022 = "coordinacion.otra@example.invalid"
DIRECCION_IND_022 = "direccion.ind@example.invalid"
PROFESORES_022 = {("999001", "901"): "profesor.901@example.invalid", ("999001", "902"): "profesor.902@example.invalid",
                  ("999001", "903"): "profesor.903@example.invalid", ("999002", "901"): "profesor.999002@example.invalid"}
# Rótulos de los .feature. La carga de cada sección, la declaración vigente de su R-17 y sus cifras como
# {PI: (logrados, calificados)}, que son las de r18_curso_listo.feature.
CARGAS_022 = {("999001", "901"): 501, ("999001", "902"): 502, ("999001", "903"): 503, ("999002", "901"): 601}
R17_022 = {501: 701, 502: 702, 503: 703, 601: 801}
CIFRAS_022 = {
    ("999001", "901"): {"1.1": (15, 20), "2.1": (10, 20)},
    ("999001", "902"): {"1.1": (6, 10), "2.1": (5, 10)},
    ("999001", "903"): {"1.1": (9, 10), "2.1": (5, 10)},
    ("999002", "901"): {"1.1": (10, 12), "2.1": (6, 12)},
}


def mundo_022(conexion: psycopg.Connection, pis: Sequence[str] = ("1.1", "2.1"),
              sos: Sequence[int] = (1, 2, 3, 4), sin_publicar: Sequence[tuple[str, str]] = ()) -> dict[str, Any]:
    """Los cursos 999001 y 999002 de 2026-2 con sus cuentas, sus cargas PUBLICADA y la declaración vigente de cada R-17.

    Corre con la conexión del dueño sobre los datos de 2026-2. Las cifras son las de CIFRAS_022 con el conjunto
    R-PRUEBA-022, de nivel esperado 3 y meta de 70,0 %. Devuelve el mundo, con los identificadores que los rótulos de los
    .feature (501, 701...) nombran, que las pruebas completan con sus cambios. pis es el plan de 999001, de dos PI por omisión y
    de seis o siete en los escenarios de la cabida, y cada PI que no está en CIFRAS_022 copia las cifras del PI 1.1.
    sos son los SO que abet.asignatura_so asigna a 999001 y 999002, y plan() solo admite los PI de esos SO (AD-402 de la spec 024:
    con los PI 5.1 y 5.2 el arnés pasa sos=(1, 2, 3, 4, 5), porque sin la fila del SO 5 el plan los pierde en silencio).
    sin_publicar son las secciones (asignatura, número) que quedan con su profesor y sin ninguna carga (spec 025, T635).
    """
    d = conexion
    for codigo, nombre in ((CURSO_022, "Curso de prueba R-18"), (CURSO_DE_UNA_SECCION_022, "Curso de prueba de una sección"),
                           ("999003", "Otro curso de prueba"), ("999009", "Curso de prueba sin secciones")):
        d.execute("INSERT INTO abet.asignatura (codigo, nombre) VALUES (%s, %s)", (codigo, nombre))
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
              " WHERE cv.codigo = 'AMB-2026' AND a.codigo IN ('999001', '999002')")
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero = ANY(%s),"
              " abet.asignatura a WHERE cv.codigo = 'AMB-2026' AND a.codigo IN ('999001', '999002')", (list(sos),))
    plan(d, CURSO_022, pis)
    plan(d, CURSO_DE_UNA_SECCION_022, ("1.1", "2.1"))
    conjunto_aprobado(d, CONJUNTO_022, meta_logro=0.70, nivel_esperado=3, corte_rojo=0.50)
    mundo: dict[str, Any] = {
        "periodo": int(uno(d, "SELECT periodo_id FROM abet.periodo WHERE codigo = %s", (PERIODO,))),
        "carrera": {c: int(uno(d, "SELECT carrera_id FROM abet.carrera WHERE codigo = %s", (c,))) for c in ("AMB", "IND")},
        "asignatura": {c: int(uno(d, "SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s", (c,)))
                       for c in ("999001", "999002", "999003", "999009")},
        "seccion": {}, "carga": {}, "r17": {}, "usuario": {}, "siguiente_estudiante": 99200000,
        "pi": {c: int(uno(d, "SELECT p.pi_id FROM abet.pi p JOIN abet.catalogo_version cv USING (catalogo_version_id)"
                             " WHERE cv.codigo = 'AMB-2026' AND p.codigo = %s", (c,)))
               for c in ("1.1", "1.2", "1.3", "2.1", "2.2", "3.1")},
    }
    cuenta_coordinador(d, COORD_CURSO_022, asignatura=CURSO_022)
    cuenta_coordinador(d, DIRECCION, carrera="AMB")
    cuenta_coordinador(d, COORD_OTRA_022, asignatura="999003")
    for correo in (COORD_CURSO_022, DIRECCION, COORD_OTRA_022):
        mundo["usuario"][correo] = usuario(d, correo)
    for (asignatura, numero), correo in PROFESORES_022.items():
        mundo["usuario"][correo] = int(uno(d, "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'PROFESOR')"
                                              " RETURNING usuario_id", (correo,)))
    for (asignatura, numero), cifras in CIFRAS_022.items():
        if (asignatura, numero) in sin_publicar:
            seccion_id = mundo["seccion"][(asignatura, numero)] = seccion(d, asignatura, numero)
            d.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                      (mundo["usuario"][PROFESORES_022[(asignatura, numero)]], seccion_id))
            continue
        if asignatura == CURSO_022:
            cifras = {pi: cifras.get(pi, cifras["1.1"]) for pi in pis}
        publicar_seccion_022(d, mundo, asignatura, numero, CARGAS_022[(asignatura, numero)],
                             R17_022[CARGAS_022[(asignatura, numero)]], cifras)
    # La declaración 801 se hizo el 2026-12-05 a las 10:15 de Lima, que son las 15:15 de UTC (r18_curso_listo.feature).
    if 801 in mundo["r17"]:
        d.execute("UPDATE abet.mejora_declaracion SET declarada_en = TIMESTAMPTZ '2026-12-05 15:15:00+00' WHERE declaracion_id = %s",
                  (mundo["r17"][801],))
    return mundo


def publicar_seccion_022(
    conexion: psycopg.Connection, mundo: dict[str, Any], asignatura: str, numero: str, rotulo: int, rotulo_r17: int | None,
    cifras: dict[str, tuple[int, int]], *, carrera: str = "AMB", conjunto: str = CONJUNTO_022, reemplaza: int | None = None,
    textos: dict[str, tuple[str, str]] | None = None, correo_docente: str | None = None,
) -> int:
    """Carga PUBLICADA de la sección con las cifras {PI: (logrados, calificados)} y, si rotulo_r17 no es None, la declaración
    vigente de su R-17, que se guarda en mundo con sus rótulos. Crea la sección si no existe y, con una cuenta de docente, su
    asignación. Los alumnos son inventados, de 99200000 en adelante, y un alumno logra el PI con el nivel 3 y no lo logra con el 2.
    """
    pis = tuple(cifras)
    alumnos = max(calificados for _, calificados in cifras.values())
    desde = mundo["siguiente_estudiante"]
    mundo["siguiente_estudiante"] += alumnos
    filas = [Fila(2 + i, str(desde + i), tuple(
        (3 if i < logrados else 2) if i < calificados else None for logrados, calificados in cifras.values()))
        for i in range(alumnos)]
    correo = correo_docente or PROFESORES_022.get((asignatura, numero))
    carga_id = publicar(conexion, asignatura=asignatura, numero=numero, pis=pis, filas=filas, conjunto=conjunto, carrera=carrera,
                        nombre_archivo=f"r18_022_{asignatura}_{numero}_{rotulo}.xlsx", subida_por=correo, reemplaza=reemplaza)
    seccion_id = seccion(conexion, asignatura, numero)
    mundo["seccion"][(asignatura, numero)] = seccion_id
    mundo["carga"][rotulo] = carga_id
    if correo is not None:
        mundo["usuario"].setdefault(correo, usuario(conexion, correo))
        conexion.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                         (mundo["usuario"][correo], seccion_id))
    if rotulo_r17 is not None:
        mundo["r17"][rotulo_r17] = declarar(conexion, carga_id, textos, correo=correo)
    return carga_id


def sumar_secciones_022(conexion: psycopg.Connection, mundo: dict[str, Any], numeros: Sequence[str]) -> None:
    """Secciones nuevas de 999001, cada una con un solo alumno que logra los PI 1.1 y 2.1, su carga PUBLICADA y su R-17 declarado.

    Sus rótulos son 1000 y el número de la sección para la carga y 2000 y el número para el R-17.
    """
    for numero in numeros:
        publicar_seccion_022(conexion, mundo, CURSO_022, numero, 1000 + int(numero), 2000 + int(numero),
                             {"1.1": (1, 1), "2.1": (1, 1)})


def retirar_carga_022(conexion: psycopg.Connection, mundo: dict[str, Any], rotulo: int) -> None:
    """La carga deja de estar PUBLICADA (RECHAZADA), así que su sección queda sin carga publicada."""
    conexion.execute("UPDATE abet.carga SET estado = 'RECHAZADA' WHERE carga_id = %s", (mundo["carga"][rotulo],))


def quitar_declaracion_r17_022(conexion: psycopg.Connection, mundo: dict[str, Any], rotulo_r17: int) -> None:
    """Borra la declaración del R-17 y sus filas, como si la carga nunca la hubiera declarado."""
    declaracion = mundo["r17"][rotulo_r17]
    conexion.execute("DELETE FROM abet.mejora_declaracion_pi WHERE declaracion_id = %s", (declaracion,))
    conexion.execute("DELETE FROM abet.mejora_declaracion WHERE declaracion_id = %s", (declaracion,))


def conjunto_con_022(conexion: psycopg.Connection, version: str, *, meta: float, nivel: int, carrera: str = "AMB") -> None:
    """Conjunto APROBADO de la carrera con la meta y el nivel esperado dados, para una carga que usa otras reglas."""
    conjunto_aprobado(conexion, version, meta_logro=meta, nivel_esperado=nivel, corte_rojo=0.50, carrera=carrera)


def alcanzar_con_industrial_022(conexion: psycopg.Connection, mundo: dict[str, Any]) -> None:
    """La carrera IND alcanza 999001 por su plan de estudios del periodo, y direccion.ind es COORDINADOR con una fila de carrera IND.

    Le da a IND la vigencia del catálogo IND-2026 en 2026-2 y el curso en su plan de estudios, sin plan de medición ni cargas:
    las cargas de 999001 siguen siendo de AMB. Corre una vez por base y deja la cuenta en mundo["usuario"].
    """
    d = conexion
    d.execute("INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
              " SELECT %s, cv.carrera_id, cv.catalogo_version_id FROM abet.catalogo_version cv WHERE cv.codigo = 'IND-2026'"
              " ON CONFLICT DO NOTHING", (mundo["periodo"],))
    d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
              " WHERE cv.codigo = 'IND-2026' AND a.codigo IN ('999001', '999002') ON CONFLICT DO NOTHING")
    cuenta_coordinador(d, DIRECCION_IND_022, carrera="IND")
    mundo["usuario"][DIRECCION_IND_022] = usuario(d, DIRECCION_IND_022)


def sembrar_industrial_022(conexion: psycopg.Connection, mundo: dict[str, Any]) -> None:
    """Ingeniería Industrial como segunda carrera de 999001 en 2026-2, con cargas posibles.

    Suma a alcanzar_con_industrial_022() el curso en el SO 1 y 2 de IND, el plan de los PI 1.1 y 2.1 con los PI del catálogo de
    Industrial y el conjunto R-PRUEBA-022 de IND (nivel esperado 3 y meta de 70,0 %). Corre una vez por base.
    """
    d = conexion
    if DIRECCION_IND_022 not in mundo["usuario"]:
        alcanzar_con_industrial_022(d, mundo)
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
              " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero IN (1, 2),"
              " abet.asignatura a WHERE cv.codigo = 'IND-2026' AND a.codigo = '999001' ON CONFLICT DO NOTHING")
    d.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
              " SELECT %s, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
              " FROM abet.catalogo_version cv JOIN abet.asignatura a ON a.codigo = '999001'"
              " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo IN ('1.1', '2.1')"
              " WHERE cv.codigo = 'IND-2026'", (mundo["periodo"],))
    conjunto_aprobado(d, CONJUNTO_022, meta_logro=0.70, nivel_esperado=3, corte_rojo=0.50, carrera="IND")


def sumar_pi_de_industrial_022(conexion: psycopg.Connection, mundo: dict[str, Any], pi: str) -> None:
    """El plan de medición de IND en 999001 suma un PI que el plan de AMB no trae, sin cargas de IND.

    Necesita sembrar_industrial_022(), que se corre antes si hace falta. El PI es del catálogo IND-2026 y su SO se suma a los de la
    asignatura en IND, y las cargas de 999001 siguen siendo de AMB (revisión del PR 129, 2026-12-11).
    """
    d = conexion
    if d.execute("SELECT 1 FROM abet.plan_medicion pm JOIN abet.carrera ca USING (carrera_id) WHERE ca.codigo = 'IND'").fetchone() is None:
        sembrar_industrial_022(d, mundo)
    d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
              " SELECT cv.catalogo_version_id, a.asignatura_id, p.so_id FROM abet.catalogo_version cv"
              " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = %s,"
              " abet.asignatura a WHERE cv.codigo = 'IND-2026' AND a.codigo = '999001' ON CONFLICT DO NOTHING", (pi,))
    d.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
              " SELECT %s, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
              " FROM abet.catalogo_version cv JOIN abet.asignatura a ON a.codigo = '999001'"
              " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = %s"
              " WHERE cv.codigo = 'IND-2026'", (mundo["periodo"], pi))


def pasar_seccion_a_industrial_022(conexion: psycopg.Connection, mundo: dict[str, Any], numero: str, rotulo: int,
                                   rotulo_r17: int) -> int:
    """La carga PUBLICADA de la sección de 999001 deja de serlo y otra de la carrera IND, con las mismas cifras y su R-17
    declarado, pasa a ser la vigente. La carga nueva toma el rótulo dado. Necesita sembrar_industrial_022()."""
    anterior = CARGAS_022[(CURSO_022, numero)]
    retirar_carga_022(conexion, mundo, anterior)
    return publicar_seccion_022(conexion, mundo, CURSO_022, numero, rotulo, rotulo_r17, CIFRAS_022[(CURSO_022, numero)],
                                carrera="IND")


# Los textos del borrador completo de r18 de los .feature de la 022 (PI 1.1 y 2.1), y las cifras que la declaración del curso 999001
# guarda con las de CIFRAS_022: PI 1.1 75,0 % VERDE y PI 2.1 50,0 % ROJO, con la meta de 70,0 %.
TEXTOS_BORRADOR_022 = {
    "1.1": ("El curso alcanza la meta porque las tres secciones comparten la guía de laboratorio.",
            "Mantener la guía de laboratorio común en las tres secciones."),
    "2.1": ("Las tres secciones llegan al informe final sin una rúbrica compartida.",
            "Entregar una rúbrica común del informe final en la primera semana del ciclo."),
}
FOTO_PI_022 = {"1.1": ("BUENA_PRACTICA", 75.0, 70.0, "VERDE"), "2.1": ("OPORTUNIDAD_MEJORA", 50.0, 70.0, "ROJO")}


def guardar_borrador_022(
    conexion: psycopg.Connection, mundo: dict[str, Any], version: int, textos: dict[str, tuple[str | None, str | None]] | None = None,
    *, asignatura: str = CURSO_022, correo: str = COORD_CURSO_022,
) -> None:
    """Escribe con la conexión del dueño el borrador del curso en esa versión, con una fila por PI de textos (los del borrador completo
    por omisión), y deja el borrador que hubiera antes sin sus filas."""
    textos = TEXTOS_BORRADOR_022 if textos is None else textos
    asignatura_id, periodo_id = mundo["asignatura"][asignatura], mundo["periodo"]
    conexion.execute("DELETE FROM abet.r18_borrador_pi WHERE asignatura_id = %s", (asignatura_id,))
    conexion.execute("DELETE FROM abet.r18_borrador WHERE asignatura_id = %s", (asignatura_id,))
    conexion.execute("INSERT INTO abet.r18_borrador (periodo_id, asignatura_id, version, actualizado_por) VALUES (%s, %s, %s, %s)",
                     (periodo_id, asignatura_id, version, mundo["usuario"][correo]))
    for pi, (causa, accion) in textos.items():
        conexion.execute("INSERT INTO abet.r18_borrador_pi (periodo_id, asignatura_id, pi_id, causa, accion) VALUES (%s, %s, %s, %s, %s)",
                         (periodo_id, asignatura_id, mundo["pi"][pi], causa, accion))


def declarar_curso_022(
    conexion: psycopg.Connection, mundo: dict[str, Any], fotos: Sequence[tuple[str, int, int]], *,
    version: int = 1, correo: str = COORD_CURSO_022, pis: dict[str, tuple[str, float, float, str]] | None = None,
    asignatura: str = CURSO_022,
) -> int:
    """Una declaración del análisis del curso con la conexión del dueño. fotos son (sección, carga, declaración del R-17) con los
    rótulos de los .feature, y pis la foto por PI (FOTO_PI_022 por omisión) con los textos del borrador completo. Devuelve su id."""
    asignatura_id, periodo_id = mundo["asignatura"][asignatura], mundo["periodo"]
    declaracion = int(uno(conexion, "INSERT INTO abet.r18_declaracion (periodo_id, asignatura_id, version_borrador, declarada_por)"
                                    " VALUES (%s, %s, %s, %s) RETURNING declaracion_id",
                          (periodo_id, asignatura_id, version, mundo["usuario"][correo])))
    for numero, carga, r17_id in fotos:
        conexion.execute(
            "INSERT INTO abet.r18_declaracion_seccion (declaracion_id, periodo_id, asignatura_id, seccion_id, carga_id, carrera_id,"
            " mejora_declaracion_id) VALUES (%s, %s, %s, %s, %s, (SELECT carrera_id FROM abet.carga WHERE carga_id = %s), %s)",
            (declaracion, periodo_id, asignatura_id, mundo["seccion"][(asignatura, numero)], mundo["carga"][carga],
             mundo["carga"][carga], mundo["r17"][r17_id]))
    for pi, (tipo, logro, meta, semaforo) in (pis or FOTO_PI_022).items():
        causa, accion = TEXTOS_BORRADOR_022[pi]
        conexion.execute(
            "INSERT INTO abet.r18_declaracion_pi (declaracion_id, pi_id, periodo_id, asignatura_id, tipo, causa, accion, logro_pct,"
            " meta_pct, semaforo) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (declaracion, mundo["pi"][pi], periodo_id, asignatura_id, tipo, causa, accion, logro, meta, semaforo))
    return declaracion


def declarar_r17_de_nuevo_022(conexion: psycopg.Connection, mundo: dict[str, Any], rotulo_carga: int, rotulo_r17: int,
                              correo: str, pis: Sequence[str] = ("1.1", "2.1")) -> int:
    """El profesor declara otra vez la carga: una declaración nueva del R-17 con otros textos, que pasa a ser la vigente."""
    textos = {pi: (f"Causa nueva del indicador {pi} en la declaración {rotulo_r17}.",
                   f"Acción nueva del indicador {pi} en la declaración {rotulo_r17}.") for pi in pis}
    mundo["r17"][rotulo_r17] = declarar(conexion, mundo["carga"][rotulo_carga], textos, correo=correo)
    return mundo["r17"][rotulo_r17]


# --- fin del bloque de la spec 022 (T330 a T334) ---


# --- Spec 022 (T330 a T334). Ayudas de los pasos, que reciben el escenario (ctx) de tests/aceptacion/pasos/conftest.py ---

def mundo_de(ctx: Any, pis: Sequence[str] = ("1.1", "2.1"), sin_publicar: Sequence[tuple[str, str]] = ()) -> dict[str, Any]:
    """Mundo de la 022 del escenario, que se crea la primera vez que alguien lo pide, con la base de las migraciones completas."""
    if "mundo_022" not in ctx.extras:
        ctx.crear_base("periodo")
        assert ctx.uno("SELECT to_regclass('abet.r18_borrador') IS NOT NULL") is True
        ctx.extras["mundo_022"] = mundo_022(ctx.api.dueno, pis, sin_publicar=sin_publicar)
    return ctx.extras["mundo_022"]


def pedir_29(ctx: Any, correo: str | None, periodo: Any = PERIODO, asignatura: Any = CURSO_022) -> Any:
    """GET /api/r18 con la sesión de correo, o la de quien inició sesión al último si correo es None. Guarda la respuesta."""
    correo = correo or ctx.extras["con_sesion"]
    ctx.extras["con_sesion"] = correo
    ctx.respuesta = sys.modules["api_de_prueba"].pedir_r18(ctx.sesion(correo), "GET", "/api/r18", periodo=periodo,
                                                          asignatura=asignatura)
    return ctx.respuesta


# --- fin de las ayudas de pasos de la spec 022 ---


# --- Spec 024 (T520 a T534). El curso 450010 de dos SO y el arnés de 999001 con los PI 4.1, 4.2, 5.1 y 5.2 ---

DOCENTE_VARIAS = "docente.varias@example.invalid"
PIS_999001_024 = ("4.1", "4.2", "5.1", "5.2")
SOS_999001_024 = (1, 2, 3, 4, 5)
# Las cifras de r17_por_so.feature como {PI: (logrados, calificados)}: la 410 con diez estudiantes y la 412 con ocho.
CIFRAS_450010_024 = {
    "410": {"2.1": (8, 10), "2.2": (6, 10), "5.1": (7, 10)},
    "412": {"2.1": (4, 8), "2.2": (6, 8), "5.1": (6, 8)},
}
# Declaración vigente de la 410, causa y acción por PI, la de r17_por_so.feature.
TEXTOS_410_024 = {
    "2.1": ("Las prácticas se concentraron al final del ciclo.", "Distribuir las prácticas desde la semana 3."),
    "2.2": ("El informe no tenía una rúbrica previa.", "Entregar la rúbrica en la primera semana."),
    "5.1": ("El muestreo se explicó una sola vez.", "Repetir el muestreo en el laboratorio."),
}


def mundo_450010_024(conexion: psycopg.Connection, *, declarar_r17: bool = True,
                     solo_5_1: Sequence[str] = ()) -> dict[str, Any]:
    """La 410 y la 412 de 450010 en 2026-2, con su carga PUBLICADA y, por omisión, la declaración vigente de su R-17.

    450010 de db/datos/varias_secciones_2026_2_inventado.sql no trae cargas. Las dos van con el conjunto R-2026-BORRADOR, así
    que sus R-17 son provisionales, y con los estudiantes 99000001 en adelante. solo_5_1 son los códigos de estudiante de la 410
    que quedan con mediciones únicamente del PI 5.1, sin las filas de 2.1 y 2.2. Rótulos: carga 410 y 412 en mundo["carga"].
    """
    mundo: dict[str, Any] = {"seccion": {}, "carga": {}, "r17": {}, "usuario": {}, "siguiente_estudiante": 99000001}
    for numero, rotulo in (("410", 410), ("412", 412)):
        publicar_seccion_022(conexion, mundo, "450010", numero, rotulo, rotulo + 1000 if declarar_r17 else None,
                             CIFRAS_450010_024[numero], conjunto=BORRADOR, correo_docente=DOCENTE_VARIAS,
                             textos=TEXTOS_410_024 if numero == "410" else None)
    for codigo in solo_5_1:
        conexion.execute(
            "DELETE FROM abet.medicion WHERE carga_id = %s AND pi_id IN (SELECT pi_id FROM abet.pi WHERE so_numero = 2)"
            " AND estudiante_id = (SELECT estudiante_id FROM abet.estudiante WHERE codigo = %s)",
            (mundo["carga"][410], codigo))
    return mundo


# Causa y acción de cada PI del análisis del curso 999001, las de r18_por_so.feature.
TEXTOS_999001_024 = {
    "4.1": ("La rúbrica llegó tarde.", "Publicar la rúbrica en la primera semana."),
    "4.2": ("Faltó práctica guiada.", "Agregar dos sesiones de práctica."),
    "5.1": ("El muestreo se vio tarde.", "Adelantar el muestreo dos semanas."),
    "5.2": ("El informe no tenía formato.", "Entregar una plantilla de informe."),
}


def mundo_999001_024(conexion: psycopg.Connection) -> dict[str, Any]:
    """999001 con los PI 4.1, 4.2, 5.1 y 5.2 y los SO 1 a 5 (AD-402), con sus tres secciones y el R-17 declarado de cada una."""
    return mundo_022(conexion, pis=PIS_999001_024, sos=SOS_999001_024)


def estado_de_999001_024(conexion: psycopg.Connection, mundo: dict[str, Any]) -> Any:
    """El estado del curso 999001 de hoy, con las tres secciones, como lo lee la ruta 22."""
    from abet_carga import analisis_curso
    secciones = [(mundo["seccion"][(CURSO_022, n)], n) for n in ("901", "902", "903")]
    return analisis_curso.estado_del_curso(conexion, PERIODO, CURSO_022, secciones)


def declarar_curso_024(conexion: psycopg.Connection, mundo: dict[str, Any], textos: dict[str, tuple[str, str]] | None = None,
                       *, correo: str = COORD_CURSO_022) -> int:
    """Declara con la conexión del dueño el análisis del curso 999001 con la foto del estado de hoy, que queda vigente."""
    return _declarar_analisis(conexion, estado_de_999001_024(conexion, mundo), mundo["periodo"], mundo["asignatura"][CURSO_022],
                              mundo["usuario"][correo], textos or TEXTOS_999001_024)


def declarar_curso(conexion: psycopg.Connection, periodo: str, asignatura: str, correo: str) -> int:
    """Declara el análisis de cualquier curso con la foto de hoy de las secciones que ve la cuenta, como la lee la ruta 22.

    Es la precondición de un .zip por SO desde la enmienda del 2026-12-15 (FR-263). Cada PI lleva una causa y una acción inventadas.
    """
    from abet_carga import analisis_curso
    from app import permisos
    usuario_id = usuario(conexion, correo)
    secciones = [(v.seccion_id, v.numero) for v in permisos.secciones_visibles(conexion, usuario_id, periodo) if v.asignatura == asignatura]
    estado = analisis_curso.estado_del_curso(conexion, periodo, asignatura, secciones)
    periodo_id = int(uno(conexion, "SELECT periodo_id FROM abet.periodo WHERE codigo = %s", (periodo,)))
    asignatura_id = int(uno(conexion, "SELECT asignatura_id FROM abet.asignatura WHERE codigo = %s", (asignatura,)))
    textos = {i.pi: (f"Causa inventada del PI {i.pi}.", f"Acción inventada del PI {i.pi}.") for i in estado.indicadores}
    return _declarar_analisis(conexion, estado, periodo_id, asignatura_id, usuario_id, textos)


def _declarar_analisis(conexion: psycopg.Connection, estado: Any, periodo_id: int, asignatura_id: int, usuario_id: int,
                       textos: dict[str, tuple[str, str]]) -> int:
    """Escribe la declaración del análisis con la foto del estado dado (secciones e indicadores), sin pasar por la ruta 31."""
    declaracion = int(uno(conexion, "INSERT INTO abet.r18_declaracion (periodo_id, asignatura_id, version_borrador, declarada_por)"
                                    " VALUES (%s, %s, 1, %s) RETURNING declaracion_id", (periodo_id, asignatura_id, usuario_id)))
    for s in estado.secciones:
        conexion.execute(
            "INSERT INTO abet.r18_declaracion_seccion (declaracion_id, periodo_id, asignatura_id, seccion_id, carga_id, carrera_id,"
            " mejora_declaracion_id) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (declaracion, periodo_id, asignatura_id, s.seccion_id, s.carga_id, s.carrera_id, s.declaracion_r17))
    for i in estado.indicadores:
        causa, accion = textos[i.pi]
        conexion.execute(
            "INSERT INTO abet.r18_declaracion_pi (declaracion_id, pi_id, periodo_id, asignatura_id, tipo, causa, accion, logro_pct,"
            " meta_pct, semaforo) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (declaracion, i.pi_id, periodo_id, asignatura_id, i.tipo, causa, accion, i.logro, i.meta, i.semaforo))
    return declaracion


# --- fin del bloque de la spec 024 ---


# --- Spec 026 (T781, el tablero por rol). Los cursos 999101 de Ambiental y 999103 de Industrial en 2025-1 y 2026-1 ---

CURSO_AMB_026 = "999101"
CURSO_IND_026 = "999103"
PERIODO_026 = "2026-1"
PERIODO_ANTERIOR_026 = "2025-1"
# Los profesores de ruta_28_del_profesor.feature, todos inventados y con correo de example.invalid. El 701 dicta la 701 y la 702 de
# 2026-1 y la 601 de 2025-1, el 702 comparte la 702, el 703 dicta la 703 y el 704 dicta una 704 de 2026-1 sin carga publicada.
PROFESORES_026 = {
    "profesor.701@example.invalid": "Profesor Inventado Uno",
    "profesor.702@example.invalid": "Profesor Inventado Dos",
    "profesor.703@example.invalid": "Profesor Inventado Tres",
    "profesor.704@example.invalid": "Profesor Inventado Cuatro",
}
# (asignatura, periodo, número) de cada sección con su carga PUBLICADA, los PI que mide y los profesores que la dictan.
SECCIONES_026 = {
    (CURSO_AMB_026, PERIODO_026, "701"): (("4.1", "4.2"), ("profesor.701@example.invalid",)),
    (CURSO_AMB_026, PERIODO_026, "702"): (("4.1", "4.2"), ("profesor.701@example.invalid", "profesor.702@example.invalid")),
    (CURSO_AMB_026, PERIODO_026, "703"): (("4.1", "4.2"), ("profesor.703@example.invalid",)),
    (CURSO_AMB_026, PERIODO_ANTERIOR_026, "601"): (("4.1",), ("profesor.701@example.invalid",)),
    (CURSO_IND_026, PERIODO_026, "801"): (("4.1",), ()),
}


def mundo_026(conexion: psycopg.Connection) -> dict[str, Any]:
    """Los cursos 999101 (Ambiental) y 999103 (Industrial) con sus secciones, sus profesores y sus cargas PUBLICADA (T781).

    Corre con la conexión del dueño sobre la base de la spec 011, que ya trae 2025-1 y 2026-1 y el conjunto R-2026-BORRADOR de cada
    carrera. Le da a Ambiental la vigencia de AMB-2026 en esos dos periodos, para que 999101 tenga plan de medición, y mide el PI 4.1
    en las dos carreras, que tienen descripciones distintas en su catálogo. Cada sección trae cuatro alumnos inventados que logran
    el PI con el nivel 3 y no con el 2, así que sus cifras son 3 de 4 en cada una. Las cuentas del 701 al 704 son PROFESOR con nombre
    inventado, y el 704 dicta una sección con una carga EN_CURSO, que no es publicada. Devuelve los seccion_id por
    (asignatura, periodo, número) y los usuario_id por correo.
    """
    d = conexion
    for codigo, nombre in ((CURSO_AMB_026, "Química General"), (CURSO_IND_026, "Física I")):
        d.execute("INSERT INTO abet.asignatura (codigo, nombre) VALUES (%s, %s)", (codigo, nombre))
    d.execute("INSERT INTO abet.catalogo_vigencia (periodo_id, carrera_id, catalogo_version_id)"
              " SELECT pe.periodo_id, cv.carrera_id, cv.catalogo_version_id FROM abet.periodo pe, abet.catalogo_version cv"
              " WHERE pe.codigo IN (%s, %s) AND cv.codigo = 'AMB-2026' ON CONFLICT DO NOTHING", (PERIODO_ANTERIOR_026, PERIODO_026))
    for asignatura, version in ((CURSO_AMB_026, "AMB-2026"), (CURSO_IND_026, "IND-2026")):
        d.execute("INSERT INTO abet.plan_estudios (catalogo_version_id, asignatura_id, ciclo_malla)"
                  " SELECT cv.catalogo_version_id, a.asignatura_id, 5 FROM abet.catalogo_version cv, abet.asignatura a"
                  " WHERE cv.codigo = %s AND a.codigo = %s", (version, asignatura))
        d.execute("INSERT INTO abet.asignatura_so (catalogo_version_id, asignatura_id, so_id)"
                  " SELECT cv.catalogo_version_id, a.asignatura_id, s.so_id FROM abet.catalogo_version cv"
                  " JOIN abet.so s ON s.catalogo_version_id = cv.catalogo_version_id AND s.numero = 4"
                  " JOIN abet.asignatura a ON a.codigo = %s WHERE cv.codigo = %s", (asignatura, version))
    pis_por_periodo: dict[tuple[str, str], set[str]] = {}
    for (asignatura, periodo, _), (pis, _) in SECCIONES_026.items():
        pis_por_periodo.setdefault((asignatura, periodo), set()).update(pis)
    for (asignatura, periodo), pis in pis_por_periodo.items():
        version = "AMB-2026" if asignatura == CURSO_AMB_026 else "IND-2026"
        d.execute("INSERT INTO abet.plan_medicion (periodo_id, asignatura_id, carrera_id, catalogo_version_id, so_id, pi_id)"
                  " SELECT pe.periodo_id, a.asignatura_id, cv.carrera_id, cv.catalogo_version_id, p.so_id, p.pi_id"
                  " FROM abet.periodo pe JOIN abet.asignatura a ON a.codigo = %s"
                  " JOIN abet.catalogo_version cv ON cv.codigo = %s"
                  " JOIN abet.pi p ON p.catalogo_version_id = cv.catalogo_version_id AND p.codigo = ANY(%s)"
                  " WHERE pe.codigo = %s", (asignatura, version, sorted(pis), periodo))
    mundo: dict[str, Any] = {"seccion": {}, "usuario": {}, "siguiente_estudiante": 99600000}
    for correo, nombre in PROFESORES_026.items():
        mundo["usuario"][correo] = int(uno(d, "INSERT INTO acceso.usuario_autorizado (correo, nombre, rol)"
                                              " VALUES (%s, %s, 'PROFESOR') RETURNING usuario_id", (correo, nombre)))
    for (asignatura, periodo, numero), (pis, profesores) in SECCIONES_026.items():
        carrera = "AMB" if asignatura == CURSO_AMB_026 else "IND"
        desde = mundo["siguiente_estudiante"]
        mundo["siguiente_estudiante"] += 4
        filas = [Fila(2 + i, str(desde + i), tuple(3 if i < 3 else 2 for _ in pis)) for i in range(4)]
        publicar(d, asignatura=asignatura, numero=numero, pis=pis, filas=filas, periodo=periodo, carrera=carrera,
                 nombre_archivo=f"tablero_026_{asignatura}_{periodo}_{numero}.xlsx",
                 subida_por=profesores[0] if profesores else None)
        mundo["seccion"][(asignatura, periodo, numero)] = seccion(d, asignatura, numero, periodo)
        for correo in profesores:
            d.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                      (mundo["usuario"][correo], mundo["seccion"][(asignatura, periodo, numero)]))
    # La 704 de 2026-1 tiene una carga que no llegó a publicarse, así que su profesor no recibe ninguna fila.
    publicar(d, asignatura=CURSO_AMB_026, numero="704", pis=("4.1",), periodo=PERIODO_026, carrera="AMB",
             filas=[Fila(2, str(mundo["siguiente_estudiante"]), (3,))], estado="EN_CURSO",
             nombre_archivo="tablero_026_999101_2026-1_704.xlsx", subida_por="profesor.704@example.invalid")
    mundo["seccion"][(CURSO_AMB_026, PERIODO_026, "704")] = seccion(d, CURSO_AMB_026, "704", PERIODO_026)
    d.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
              (mundo["usuario"]["profesor.704@example.invalid"], mundo["seccion"][(CURSO_AMB_026, PERIODO_026, "704")]))
    return mundo


def coordinar_en_026(conexion: psycopg.Connection, correo: str, *asignaturas: str, periodo: str = PERIODO_026) -> int:
    """Cuenta COORDINADOR activa e inventada con una fila de asignatura y periodo por curso, como la de la coordinación del curso."""
    usuario_id = int(uno(conexion, "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR')"
                                   " ON CONFLICT (correo) DO UPDATE SET activo = true RETURNING usuario_id", (correo,)))
    for asignatura in asignaturas:
        conexion.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)"
                         " SELECT %s, a.asignatura_id, p.periodo_id FROM abet.asignatura a, abet.periodo p"
                         " WHERE a.codigo = %s AND p.codigo = %s", (usuario_id, asignatura, periodo))
    return usuario_id


# --- fin del bloque de la spec 026 ---


# --- Spec 027 (T871, «Trabajos de los alumnos»). La 410 con 13 filas y 11 aceptadas, la 412 anterior a la regla 3 y la coordinación que dicta ---

PIS_027 = ("5.1", "5.2", "5.3")
CORREO_VARIAS_027 = "docente.varias@example.invalid"
# Una cuenta COORDINADOR del alcance de la carrera AMB con fila en acceso.docente_seccion de la 410, y otra que lee la misma carrera sin
# esa fila (la de los datos de 2026-2, COORDINACION). La primera es como un profesor en esa sola sección (BR-ACCESO-17).
COORDINACION_QUE_DICTA_027 = "coordinacion.dicta.027@example.invalid"


def niveles_027(posicion: int) -> tuple[int, int, int]:
    """Niveles de la alumna número `posicion` (desde 0) en 5.1, 5.2 y 5.3, distintos por celda para que ninguna columna se confunda."""
    return tuple((posicion + 2 * pi) % 4 + 1 for pi in range(3))  # type: ignore[return-value]


def codigos_410_027() -> list[str]:
    """Los 11 códigos aceptados de la 410, de 99000001 a 99000011, en el orden de sus filas."""
    return [str(99000001 + i) for i in range(11)]


def publicar_410_de_13_filas_027(conexion: psycopg.Connection) -> int:
    """Reemplaza la carga de la 410 por una de 13 filas de datos, 11 aceptadas y 2 rechazadas, y devuelve su carga_id.

    Las aceptadas son 99000001 a 99000011 con los niveles de niveles_027(), en las filas 2 a 12. Las rechazadas son la fila 13, con un
    nivel fuera de escala en 5.1, y la fila 14, con un código inválido, que no dejan ningún alumno ni medición (FR-325 y US-362).
    La carga anterior, si la sección la tiene (la de los datos sintéticos), pasa a REEMPLAZADA, como en un reemplazo real.
    """
    fila = conexion.execute(
        "SELECT c.carga_id FROM abet.carga c WHERE c.seccion_id = %s AND c.estado = 'PUBLICADA'", (seccion(conexion, "450002", "410"),)
    ).fetchone()
    anterior = None if fila is None else int(fila[0])
    filas = [Fila(2 + i, codigo, niveles_027(i)) for i, codigo in enumerate(codigos_410_027())]
    return publicar(
        conexion, asignatura="450002", numero="410", pis=PIS_027, filas=filas, nombre_archivo="trabajos_027_410.xlsx",
        hoja=HOJA_410, reemplaza=anterior, rechazos_de_fila=[(13, "5.1", "NIVEL_FUERA_DE_ESCALA"), (14, None, "CODIGO_INVALIDO")])


def publicar_412_anterior_a_la_regla_3_027(conexion: psycopg.Connection) -> int:
    """Carga PUBLICADA de la 412 de 450002 con celdas vacías, como las anteriores a la regla 3 (US-363).

    99000005 tiene los tres niveles, 99000006 tiene nivel en 5.1 y 5.2 y SIN_EVIDENCIA en 5.3, y 99000007 tiene SIN_EVIDENCIA en los tres.
    Solo los dos primeros son evaluados. La sube la cuenta que dicta la 412 en los datos de varias secciones.
    """
    filas = [Fila(2, "99000005", (2, 3, 4)), Fila(3, "99000006", (3, 4, None)), Fila(4, "99000007", (None, None, None))]
    return publicar(conexion, asignatura="450002", numero="412", pis=PIS_027, filas=filas,
                    nombre_archivo="trabajos_027_412.xlsx", subida_por=CORREO_VARIAS_027)


def coordinacion_que_dicta_027(conexion: psycopg.Connection) -> int:
    """Cuenta COORDINADOR inventada con el alcance de la carrera AMB y fila en docente_seccion de la 410, y devuelve su usuario_id."""
    usuario_id = int(uno(conexion, "INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (%s, 'COORDINADOR') RETURNING usuario_id",
                         (COORDINACION_QUE_DICTA_027,)))
    conexion.execute("INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id) SELECT %s, carrera_id FROM abet.carrera"
                     " WHERE codigo = 'AMB'", (usuario_id,))
    conexion.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                     (usuario_id, seccion(conexion, "450002", "410")))
    return usuario_id


def plantilla_de_prueba_027(conexion: psycopg.Connection, *, version: int = 1, asignatura: str = "450002", periodo: str | None = PERIODO) -> int:
    """Plantilla de prueba del curso en el periodo (o sin periodo, con None): 1 «Trabajo» obligatoria y 2 «Bitácora» no obligatoria.

    La plantilla general trae una sola pieza desde la enmienda del 2026-12-18 (AD-471), así que las pruebas que necesitan dos piezas
    arman esta, que es más específica y pasa a ser la vigente del curso. Devuelve su plantilla_id.
    """
    plantilla_id = int(uno(conexion, "INSERT INTO abet.plantilla_trabajos (asignatura_id, periodo_id, version)"
                                     " SELECT a.asignatura_id, p.periodo_id, %s FROM abet.asignatura a"
                                     " LEFT JOIN abet.periodo p ON p.codigo = %s WHERE a.codigo = %s RETURNING plantilla_id",
                           (version, periodo, asignatura)))
    conexion.execute("INSERT INTO abet.pieza_plantilla (plantilla_id, orden, pieza, rotulo, tipos, obligatoria, modo) VALUES"
                     " (%s, 1, 'Trabajo', 'Trabajo', ARRAY['pdf', 'doc', 'docx'], true, 'LIBRE'),"
                     " (%s, 2, 'Bitacora', 'Bitácora', ARRAY['pdf'], false, 'LIBRE')", (plantilla_id, plantilla_id))
    return plantilla_id


def sembrar_trabajos_027(conexion: psycopg.Connection) -> dict[str, int]:
    """La 410 de 13 filas, la 412 anterior a la regla 3 y la coordinación que dicta, sobre la base de los datos de 2026-2 y de varias secciones.

    Devuelve los carga_id de la 410 y la 412 y el usuario_id de la coordinación que dicta. La 410 ya trae su carga de los datos
    sintéticos, que esta función reemplaza, así que se corre una sola vez por base.
    """
    return {"410": publicar_410_de_13_filas_027(conexion), "412": publicar_412_anterior_a_la_regla_3_027(conexion),
            "coordinacion": coordinacion_que_dicta_027(conexion)}


# --- fin del bloque de la spec 027 ---
