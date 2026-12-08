"""Siembra la demostración de la spec 011. El uso y las variables están en db/README.md."""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp

import psycopg
from psycopg.types.json import Jsonb

RAIZ = Path(__file__).resolve().parents[2]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from abet_carga import lector, r17  # noqa: E402
from abet_carga.carga import Configuracion, ConfiguracionInvalida, Resultado, cargar  # noqa: E402
from db.herramientas import ensayar_capacitacion as ensayo  # noqa: E402

MAESTRAS = RAIZ / "tests" / "datos_inventados" / "maestras_011"
PLATAFORMA = RAIZ / "db" / "plataforma" / "neon"
DATOS = RAIZ / "db" / "datos"
SEMILLAS = (
    ("IND-2026", "Histórico de Química en 2025-1 y 2025-2", "historico_quimica_inventado.sql"),
    ("AMB-2026", "Semilla de Ambiental en 2024-2 y 2026-2", "competencias_ambiental_inventado.sql"),
)
ENSAYOS = (
    ("2024-2", "450002", ("5.1", "5.2", "5.3")),
    ("2025-1", "5643", ("6.1",)),
    ("2025-2", "5643", ("6.1",)),
    ("2026-2", "450002", ("5.1", "5.2", "5.3")),
    ("2026-2", "6511", ("3.1", "5.1")),
    ("2026-2", "5674", ("5.1", "5.2")),
)
PERIODOS_NUEVOS = ("2024-2", "2025-1", "2025-2")
CODIGO_INVENTADO = re.compile(r"995[0-9]{5}")
FECHA = "2026-07-15-00-00-00"
CONFIRMACION = "La rama principal pide también --confirmo-principal. No se conectó ni escribió nada."
RANGO_LIBRE = "Rango de códigos de la demostración libre."
RANGO_OCUPADO = "El rango de códigos de la demostración ya está en uso."
EXPORT_FUERA = "Un export de la demostración trae códigos fuera del rango 99500000 a 99599999."
RESPALDO_FALLIDO = "Falló el respaldo. Se detuvo la siembra antes de escribir en la base."

_RANGO_OCUPADO = """
SELECT EXISTS (
    SELECT 1 FROM abet.estudiante e
    LEFT JOIN abet.medicion m USING (estudiante_id)
    LEFT JOIN abet.carga c USING (carga_id)
    LEFT JOIN abet.archivo_origen ao USING (archivo_id)
    WHERE e.codigo BETWEEN '99500000' AND '99599999'
      AND (ao.sha256 IS NULL OR NOT (ao.sha256 = ANY (%s::char(64)[])))
)
"""
_SECCIONES_Y_CARGAS = """
SELECT pe.codigo, a.codigo, s.numero, s.curso_blackboard, ao.sha256, c.estado, ao.tipo_fuente, c.carga_id
FROM abet.seccion s
JOIN abet.periodo pe USING (periodo_id)
JOIN abet.asignatura a USING (asignatura_id)
LEFT JOIN abet.carga c USING (seccion_id)
LEFT JOIN abet.archivo_origen ao USING (archivo_id)
WHERE pe.codigo = ANY (%s)
ORDER BY pe.codigo, a.codigo, s.numero, c.carga_id
"""
_FILAS_PREVISTAS = """
WITH destino AS (
    SELECT v.*, pe.periodo_id, a.asignatura_id, s.seccion_id, u.usuario_id
    FROM jsonb_to_recordset(%s) AS v(periodo text, asignatura text, seccion text, correo text, pis text[])
    LEFT JOIN abet.periodo pe ON pe.codigo = v.periodo
    JOIN abet.asignatura a ON a.codigo = v.asignatura
    LEFT JOIN abet.seccion s ON (s.periodo_id, s.asignatura_id, s.numero) = (pe.periodo_id, a.asignatura_id, v.seccion)
    LEFT JOIN acceso.usuario_autorizado u ON u.correo = v.correo
), catalogo AS (
    SELECT catalogo_version_id, carrera_id, codigo FROM abet.catalogo_version WHERE codigo = %s
), coordinacion AS (
    SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = 'coordinador.quimica@example.invalid'
)
SELECT
    (SELECT count(DISTINCT periodo) FROM destino WHERE periodo = '2024-2' AND periodo_id IS NULL),
    (SELECT count(DISTINCT d.periodo) FROM destino d CROSS JOIN catalogo cv
     WHERE d.periodo <> '2026-2' AND NOT EXISTS (
        SELECT 1 FROM abet.catalogo_vigencia v WHERE (v.periodo_id, v.carrera_id) = (d.periodo_id, cv.carrera_id)
     )),
    (SELECT count(DISTINCT (d.periodo, d.asignatura, pi.pi_id)) FROM destino d CROSS JOIN catalogo cv
     JOIN abet.pi pi ON pi.catalogo_version_id = cv.catalogo_version_id
     WHERE pi.codigo = ANY (d.pis) AND NOT EXISTS (
        SELECT 1 FROM abet.plan_medicion pm
        WHERE (pm.periodo_id, pm.asignatura_id, pm.pi_id) = (d.periodo_id, d.asignatura_id, pi.pi_id)
     )),
    (SELECT count(*) FROM destino WHERE seccion_id IS NULL),
    (SELECT count(DISTINCT correo) FROM destino WHERE usuario_id IS NULL)
        + (SELECT count(*) FROM catalogo WHERE codigo = 'IND-2026' AND NOT EXISTS (SELECT 1 FROM coordinacion)),
    (SELECT count(*) FROM destino d WHERE NOT EXISTS (
        SELECT 1 FROM acceso.docente_seccion ds WHERE (ds.seccion_id, ds.usuario_id) = (d.seccion_id, d.usuario_id)
    )),
    (SELECT count(DISTINCT d.periodo) FROM destino d WHERE d.asignatura = '5643' AND NOT EXISTS (
        SELECT 1 FROM acceso.coordinacion_alcance ca JOIN coordinacion USING (usuario_id)
        WHERE (ca.periodo_id, ca.asignatura_id) = (d.periodo_id, d.asignatura_id)
    ))
"""


@dataclass(frozen=True)
class Preparado:
    manifiesto: ensayo.Manifiesto
    maestra: Path
    carpeta_r17: Path
    huellas: dict[str, str]
    filas: dict[str, int]


def _argumentos(argv: list[str] | None) -> argparse.Namespace:
    # Sin abreviaturas: --confirmo no debe valer por --confirmo-principal.
    analizador = argparse.ArgumentParser(description="Siembra en seco o aplica los datos inventados de la spec 011.",
                                         allow_abbrev=False)
    analizador.add_argument("--rama", choices=("demo", "develop", "principal"), default="demo")
    analizador.add_argument("--confirmo-principal", action="store_true")
    analizador.add_argument("--aplicar", action="store_true")
    analizador.add_argument("--base-del-ensayo")
    analizador.add_argument("--respaldo-en", type=Path)
    analizador.add_argument("--maestras", type=Path, default=MAESTRAS)
    analizador.add_argument("--reglas", default=os.environ.get("CONJUNTO_REGLAS", "R-2026-BORRADOR"))
    analizador.add_argument("--rol-lectura", default="abet_respaldo")
    return analizador.parse_args(argv)


def _preparar(maestras: Path, temporal: Path) -> list[Preparado]:
    preparados = []
    for periodo, asignatura, pis in ENSAYOS:
        directorio = temporal / f"{periodo}_{asignatura}"
        directorio.mkdir()
        maestra = directorio / "maestra.csv"
        maestra.write_bytes((maestras / f"{periodo}_{asignatura}.csv").read_bytes())
        carpeta_exports = directorio / "exports"
        codigo, _ = ensayo.M.principal([
            "--maestra", str(maestra), "--salida", str(carpeta_exports),
            "--programacion", str(maestras / "programacion.csv"), "--periodo", periodo,
            "--asignatura", asignatura, "--fecha", FECHA, "--pi", *pis,
        ])
        if codigo:
            raise ensayo.Rechazo(f"No se pudieron generar los exports de {asignatura} en {periodo}.")
        manifiesto = ensayo.leer_manifiesto(carpeta_exports)
        huellas, filas = {}, {}
        for export in manifiesto.exports:
            lugar = f"{periodo}, asignatura {asignatura}, sección {export.seccion}."
            curso = f"SINTETICO_{periodo.replace('-', '')}_{asignatura}_{export.seccion}"
            if not export.archivo.startswith(f"gc_{curso}_fullgc_"):
                raise ensayo.Rechazo(f"{lugar} El curso del export debe empezar con SINTETICO_.")
            try:
                libro = lector.leer(export.contenido, nombre_archivo=export.archivo)
            except lector.ArchivoIlegible:
                raise ensayo.Rechazo(f"{lugar} No se pudo leer el export para comprobar el rango.") from None
            if not all(CODIGO_INVENTADO.fullmatch(str(fila.codigo)) for fila in libro.filas):
                raise ensayo.Rechazo(f"{lugar} {EXPORT_FUERA}")
            huellas[export.seccion] = hashlib.sha256(export.contenido).hexdigest()
            filas[export.seccion] = len(libro.filas)
        preparados.append(Preparado(manifiesto, maestra, directorio / "r17", huellas, filas))
    return preparados


def _correr(orden: list[str], entorno: dict[str, str], falla: str) -> str:
    try:
        corrida = subprocess.run(orden, env=entorno, capture_output=True, text=True, encoding="utf-8",
                                 errors="replace", check=False)
    except OSError:
        raise ensayo.Rechazo(falla) from None
    if corrida.returncode != 0:
        raise ensayo.Rechazo(falla)
    return corrida.stdout.strip()


def _psql(archivo: Path, entorno: dict[str, str], falla: str, *opciones: str) -> str:
    return _correr([os.environ.get("PSQL", "psql"), "-X", "-q", "-At", "-w", "-v", "ON_ERROR_STOP=1",
                    *opciones, "-f", str(archivo)], entorno, falla)


def _es_desechable(conexion: psycopg.Connection) -> bool:
    ruta = os.environ.get("ABET_CLUSTER_DESECHABLE")
    base = conexion.info.dbname
    if not ruta or not conexion.info.host.startswith("/") or not (base == "abet_local" or base.startswith("abet_demo_")):
        return False
    datos = Path(ruta).resolve()
    return (datos.parent == Path(conexion.info.host).resolve()
            and datos == Path(conexion.execute("SHOW data_directory").fetchone()[0]).resolve())


def _respaldar(carpeta: Path, entorno: dict[str, str], desechable: bool) -> None:
    if desechable:
        carpeta.mkdir(parents=True, exist_ok=True)
        archivo = Path(mkdtemp(prefix="abet_011_", dir=carpeta)) / "respaldo.dump"
        exclusiones = [f"--exclude-table-data=acceso.{tabla}"
                       for tabla in ("credencial", "sesion", "intento_fallido", "codigo_acceso")]
        _correr([os.environ.get("PG_DUMP", "pg_dump"), "-w", "-Fc", "-f", str(archivo),
                 "--schema=abet", "--schema=acceso", *exclusiones], entorno, RESPALDO_FALLIDO)
        _correr([os.environ.get("PG_RESTORE", "pg_restore"), "--list", str(archivo)], entorno, RESPALDO_FALLIDO)
        with archivo.open("rb") as copia:
            huella = hashlib.file_digest(copia, "sha256").hexdigest()
        archivo.with_suffix(".dump.sha256").write_text(f"{huella}  {archivo.name}\n", encoding="utf-8")
    else:
        variables = {**entorno, "NEON_HOST": entorno["PGHOST"], "NEON_DB": entorno["PGDATABASE"]}
        # En Windows, «bash» suelto abre el de WSL de System32; which() sigue el PATH de Git Bash.
        _correr([shutil.which("bash") or "bash", (RAIZ / "db" / "herramientas" / "respaldar_neon.sh").as_posix(),
                 carpeta.resolve().as_posix()],
                variables, RESPALDO_FALLIDO)


def _huella(entorno: dict[str, str]) -> list[str]:
    salida = _psql(PLATAFORMA / "huella_ambiental.sql", entorno, "Falló la consulta de huella de Ambiental.")
    filas = salida.splitlines()
    if len(filas) != 14 or not re.fullmatch(r"HUELLA DE AMBIENTAL\|[0-9]+\|[0-9a-f]{64}", filas[-1]):
        raise ensayo.Rechazo("La huella de Ambiental no tiene el formato esperado.")
    return filas


def _filas_previstas(conexion: psycopg.Connection, catalogo: str) -> str:
    # Las semillas en seco revierten sus INSERT, pero consumen secuencias. Aquí solo se cotejan sus claves.
    planes = {(periodo, asignatura): pis for periodo, asignatura, pis in ENSAYOS
              if (asignatura == "5643") == (catalogo == "IND-2026")}
    with (MAESTRAS / "programacion.csv").open(encoding="utf-8", newline="") as origen:
        destinos = [dict(fila, pis=planes[clave]) for fila in csv.DictReader(origen)
                    if (clave := (fila["periodo"], fila["asignatura"])) in planes]
    cantidades = conexion.execute(_FILAS_PREVISTAS, (Jsonb(destinos), catalogo)).fetchone()
    etiquetas = ("periodos", "vigencias", "planes", "secciones", "cuentas", "asignaciones", "alcances")
    detalle = ", ".join(f"{cantidad} {etiqueta}" for cantidad, etiqueta in zip(cantidades, etiquetas, strict=True))
    return f"{sum(cantidades)} filas nuevas ({detalle})"


def _comprobar_cargas(conexion: psycopg.Connection, preparados: list[Preparado],
                      lineas: list[str]) -> list[tuple[Preparado, dict[str, int]]]:
    por_curso = {(p.manifiesto.periodo, p.manifiesto.asignatura): p for p in preparados}
    ajenas: set[tuple[str, str]] = set()
    cargadas: dict[tuple[str, str], dict[str, int]] = {curso: {} for curso in por_curso}
    periodos = sorted({periodo for periodo, _ in por_curso})
    for periodo, asignatura, seccion, curso, huella, estado, fuente, carga_id in conexion.execute(
        _SECCIONES_Y_CARGAS, (periodos,),
    ):
        clave = (periodo, asignatura)
        preparado = por_curso.get(clave)
        prevista = preparado.huellas.get(seccion) if preparado else None
        sintetica = (curso or "").startswith("SINTETICO_")
        if not sintetica and (prevista or (periodo in PERIODOS_NUEVOS and estado)):
            raise ensayo.Rechazo(f"{asignatura} en {periodo}, sección {seccion}, tiene un curso sin SINTETICO_.")
        if preparado and estado:
            if sintetica and prevista is not None and huella == prevista:
                # Con la huella de un manifiesto, la carga es de la demostración aunque no haya quedado publicada.
                if estado != "PUBLICADA" or fuente != "BLACKBOARD_EXPORT":
                    raise ensayo.Rechazo(
                        f"La carga de la demostración de {asignatura} en {periodo}, sección {seccion}, quedó {estado} "
                        f"con fuente {fuente}. Se detiene la siembra para revisarla.")
                cargadas[clave][seccion] = carga_id
            else:
                ajenas.add(clave)
    pendientes = []
    for clave, preparado in por_curso.items():
        periodo, asignatura = clave
        for seccion in sorted(cargadas[clave], key=int):
            lineas.append(f"{asignatura} en {periodo}, sección {seccion}. Export ya cargado por su huella.")
        if clave in ajenas:
            lineas.append(f"{asignatura} en {periodo} ya tiene cargas que no son de la demostración. Se omite su ensayo.")
        else:
            pendientes.append((preparado, cargadas[clave]))
    return pendientes


def _reanudar(conexion: psycopg.Connection, preparado: Preparado, cargadas: dict[str, int],
              configuracion: Configuracion, lineas: list[str]) -> None:
    manifiesto = preparado.manifiesto
    preparado.carpeta_r17.mkdir()
    for export in manifiesto.exports:
        carga_id = cargadas.get(export.seccion)
        if carga_id is None:
            destino = conexion.execute(ensayo._SECCION, (manifiesto.periodo, manifiesto.asignatura,
                                                         int(export.seccion))).fetchone()
            if destino is None or destino[1] is None:
                raise ensayo.Rechazo(f"Sección {export.seccion}. Falta la sección o su profesor.")
            seccion_id, profesor = destino
            try:
                resultado = cargar(conexion, export.contenido, nombre_archivo=export.archivo, seccion_id=seccion_id,
                                   usuario_id=profesor, configuracion=configuracion)
            except ConfiguracionInvalida:
                raise ensayo.Rechazo(ensayo.SIN_REGLAS.format(reglas=configuracion.conjunto_reglas)) from None
            if resultado.resultado is not Resultado.PUBLICADA or resultado.carga_id is None:
                raise ensayo.Rechazo(f"Sección {export.seccion}. La carga no quedó PUBLICADA.")
            if ensayo.constancia.armar(conexion, resultado.carga_id)["filas_rechazadas"]:
                raise ensayo.Rechazo(f"Sección {export.seccion}. La carga quedó publicada con rechazos.")
            carga_id = resultado.carga_id
            lineas.append(f"Sección {export.seccion}. Carga PUBLICADA sin rechazos.")
        try:
            r17.generar(conexion, carga_id, preparado.carpeta_r17, exigir_declaracion=False)
        except r17.R17NoDisponible:
            raise ensayo.Rechazo(f"Sección {export.seccion}. {ensayo.R17_NO_DISPONIBLE}") from None


def _ensayar(conexion: psycopg.Connection, preparado: Preparado, cargadas: dict[str, int],
             argumentos: argparse.Namespace, lineas: list[str]) -> None:
    manifiesto = preparado.manifiesto
    configuracion = Configuracion(argumentos.reglas, guardia_datos_inventados=True)
    if cargadas:
        _reanudar(conexion, preparado, cargadas, configuracion, lineas)
    else:
        informe, limpias = ensayo.subir(conexion, manifiesto, configuracion, preparado.carpeta_r17)
        lineas.extend(informe)
        if not limpias:
            raise ensayo.Rechazo("El ensayo no dejó todas sus cargas limpias.")
    for pi in manifiesto.pis:
        corrida = ensayo.conciliar(preparado.maestra, preparado.carpeta_r17, manifiesto, pi,
                                   argumentos.rol_lectura, datos_reales=False)
        lineas.extend(corrida.stdout.splitlines())
        if corrida.returncode != 0:
            raise ensayo.Rechazo(ensayo.CON_DIFERENCIAS)
    lineas.append(ensayo.SIN_DIFERENCIAS.format(n=len(manifiesto.exports)))


def _sembrar(conexion: psycopg.Connection, preparados: list[Preparado], argumentos: argparse.Namespace,
             lineas: list[str]) -> None:
    ensayo.comprobar_destino(conexion, argumentos.base_del_ensayo)
    info = conexion.info
    if "-pooler" in info.host:
        raise ensayo.Rechazo("La siembra necesita la conexión directa a la rama.", codigo=2)
    marca = conexion.execute("""
        SELECT shobj_description(oid, 'pg_database')
        FROM pg_database WHERE datname = current_database()
    """).fetchone()[0]
    if marca == "abet.entorno=production" and argumentos.rama != "principal":
        raise ensayo.Rechazo("La base está marcada como producción. Se detuvo la siembra antes de escribir.", codigo=2)
    # Falla cerrada: fuera del clúster desechable, la base tiene que llevar la marca de marcar_entorno.sql.
    if marca not in ("abet.entorno=production", "abet.entorno=preview") and not _es_desechable(conexion):
        raise ensayo.Rechazo("La base no lleva la marca abet.entorno de marcar_entorno.sql ni es el clúster "
                             "desechable. Se detuvo la siembra antes de escribir.", codigo=2)
    entorno = {**os.environ, "PGHOST": info.host, "PGPORT": str(info.port), "PGDATABASE": info.dbname,
               "PGUSER": info.user, "PGCLIENTENCODING": "UTF8"}
    if argumentos.aplicar:
        if not conexion.execute("SELECT pg_try_advisory_lock(11024)").fetchone()[0]:
            raise ensayo.Rechazo("Hay otra siembra de la demostración en curso. Se detuvo antes de escribir.")
        try:
            _respaldar(argumentos.respaldo_en, entorno, _es_desechable(conexion))
        except OSError:
            raise ensayo.Rechazo(RESPALDO_FALLIDO) from None
        lineas.append("Respaldo previo comprobado.")
    else:
        lineas.append("Respaldo previo previsto para la corrida con --aplicar.")
    antes = _huella(entorno)
    lineas.extend(antes)
    huellas = [huella for preparado in preparados for huella in preparado.huellas.values()]
    if conexion.execute(_RANGO_OCUPADO, (huellas,)).fetchone()[0]:
        raise ensayo.Rechazo(RANGO_OCUPADO)
    lineas.append(RANGO_LIBRE)
    pendientes = _comprobar_cargas(conexion, preparados, lineas)

    for catalogo, nombre, archivo in SEMILLAS:
        if argumentos.aplicar:
            lineas.append(_psql(DATOS / archivo, entorno, f"Falló la semilla {archivo}.", "-v", "aplicar=1"))
        else:
            lineas.append(f"{nombre} en seco. Escribiría {_filas_previstas(conexion, catalogo)}.")
    for preparado, cargadas in pendientes:
        manifiesto = preparado.manifiesto
        filas = [cantidad for seccion, cantidad in preparado.filas.items() if seccion not in cargadas]
        if filas:
            exports = "export" if len(filas) == 1 else "exports"
            lineas.append(f"Ensayo de {manifiesto.asignatura} en {manifiesto.periodo}. "
                          f"{len(filas)} {exports} con {sum(filas)} filas de datos.")
        elif argumentos.aplicar:
            lineas.append(f"Conciliación de {manifiesto.asignatura} en {manifiesto.periodo} con los exports ya cargados.")
        if argumentos.aplicar:
            _ensayar(conexion, preparado, cargadas, argumentos, lineas)

    controles = _psql(PLATAFORMA / "controles_neon.sql", entorno, "Fallaron las consultas de control.")
    lineas.extend(linea for linea in controles.splitlines() if linea.startswith("RESULTADO:"))
    if argumentos.aplicar:
        despues = _huella(entorno)
        if antes[:6] != despues[:6]:
            raise ensayo.Rechazo("Las partes 1 a 6 de la huella de Ambiental cambiaron.")
        lineas.append("Las partes 1 a 6 de la huella de Ambiental quedan iguales.")
        lineas.append("Siembra de la demostración terminada.")
    else:
        lineas.append("Siembra terminada en seco. No se guardó nada.")


def principal(argv: list[str] | None = None) -> tuple[int, list[str]]:
    argumentos = _argumentos(argv)
    if argumentos.rama == "principal" and not argumentos.confirmo_principal:
        return 2, [CONFIRMACION]
    if not argumentos.base_del_ensayo:
        return 2, ["Falta --base-del-ensayo con el host y la base de la rama."]
    if argumentos.aplicar and not argumentos.respaldo_en:
        return 2, ["Falta --respaldo-en con una carpeta fuera de los repositorios."]
    lineas: list[str] = []
    try:
        if argumentos.respaldo_en and ensayo.M.dentro_de_un_repositorio(argumentos.respaldo_en):
            raise ensayo.Rechazo("La carpeta del respaldo debe estar fuera de los repositorios.", codigo=2)
        with TemporaryDirectory(prefix="abet_demostracion_011_") as temporal:
            preparados = _preparar(argumentos.maestras, Path(temporal))
            with psycopg.connect("", autocommit=True) as conexion:
                _sembrar(conexion, preparados, argumentos, lineas)
    except ensayo.Rechazo as rechazo:
        return rechazo.codigo, [*lineas, *rechazo.lineas]
    except (psycopg.Error, OSError):
        return 1, [*lineas, "La siembra se detuvo por un error de base o de archivos."]
    return 0, lineas


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    codigo, lineas = principal()
    for linea in lineas:
        print(linea)
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
