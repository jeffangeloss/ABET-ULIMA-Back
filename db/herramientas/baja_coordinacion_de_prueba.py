"""Da de baja la cuenta de prueba de la coordinación cuando la cuenta real de la carrera ya entra (spec 016, US-140, FR-019, T024).

La cuenta de prueba es coordinacion@example.invalid, la de seguimiento de J-86. La baja la deja con activo falso, conserva
su rol, su fila de acceso.coordinacion_alcance y su fila de acceso.credencial, y cierra sus sesiones vigentes con
expira_en = least(expira_en, clock_timestamp()), como el cierre de sesión de la aplicación, porque el rol de la aplicación
y esta herramienta no borran filas y ck_sesion_vigencia rechaza una hora posterior a creada_en más 12 horas.

Corre en seco por omisión, como cerrar_capacitacion.py. Sin --aplicar lee la base, dice cuántas cuentas daría de baja y
cuántas sesiones vigentes cerraría, y no escribe. Con --aplicar escribe en una sola transacción. La baja exige antes otra
cuenta COORDINADOR activa, con credencial y con alcance de la carrera AMB (una fila de acceso.coordinacion_alcance con
carrera AMB y sin asignatura ni periodo), distinta de la de prueba, porque Q20 de controles_neon.sql y la ruta de ingreso
dejarían a Ambiental sin coordinación. Sin esa cuenta sale con 1 y no escribe. Con la cuenta de prueba ya dada de baja y
sin sesiones vigentes, informa 0 y sale con 0 sin pedir esa otra cuenta, así que repetirla no cambia nada. El informe da
solo conteos, nunca un correo.

    python -I db/herramientas/baja_coordinacion_de_prueba.py [--aplicar]

La conexión llega por las variables de libpq (PGHOST, PGDATABASE, PGUSER, PGPASSWORD, PGSSLMODE y las demás) y PSQL nombra el
programa psql cuando no está en el PATH, como en registrar_coordinacion.py. En Neon la corre Jefferson desde el Windows con
en_windows.py, primero en seco, nunca desde la Mac. Usa solo la biblioteca estándar.

Códigos de salida. 0 cuando la corrida en seco o la escritura salen bien, 1 cuando la cuenta de prueba no existe o falta la
otra coordinación de AMB, 2 con un argumento que sobra, antes de conectarse, y 3 cuando psql falta o la base no responde.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

CUENTA_DE_PRUEBA = "coordinacion@example.invalid"
USO = "Uso: python -I db/herramientas/baja_coordinacion_de_prueba.py [--aplicar]"
NADA = "No se guardó nada."

# La parte común de la lectura y de la escritura. Deja en variables de psql si la cuenta de prueba existe, si está activa, cuántas
# sesiones vigentes tiene y si hay otra coordinación de AMB activa con credencial.
ESTADO = r"""
\set ON_ERROR_STOP 1
\set VERBOSITY terse
SELECT (SELECT count(*) FROM acceso.usuario_autorizado WHERE correo = :'cuenta') AS existe,
       coalesce((SELECT activo FROM acceso.usuario_autorizado WHERE correo = :'cuenta'), false) AS activa,
       (SELECT count(*) FROM acceso.sesion s JOIN acceso.usuario_autorizado u ON u.usuario_id = s.usuario_id
        WHERE u.correo = :'cuenta' AND s.expira_en > clock_timestamp()) AS vigentes,
       EXISTS (SELECT 1 FROM acceso.usuario_autorizado u
               JOIN acceso.credencial cr ON cr.usuario_id = u.usuario_id
               JOIN acceso.coordinacion_alcance ca ON ca.usuario_id = u.usuario_id
                                                  AND ca.asignatura_id IS NULL AND ca.periodo_id IS NULL
               JOIN abet.carrera c ON c.carrera_id = ca.carrera_id AND c.codigo = 'AMB'
               WHERE u.rol = 'COORDINADOR' AND u.activo AND u.correo <> :'cuenta') AS hay_otra \gset
"""

LECTURA = ESTADO + r"""
\echo RESULTADO :existe :activa :vigentes :hay_otra
"""

ESCRITURA = r"""
\set ON_ERROR_STOP 1
BEGIN;
""" + ESTADO.split("\\set VERBOSITY terse\n", 1)[1] + r"""
\if :existe
\else
    ROLLBACK;
    \echo RESULTADO cuenta_inexistente
    \quit
\endif
\if :hay_otra
\else
    ROLLBACK;
    \echo RESULTADO sin_otra
    \quit
\endif
WITH baja AS (
    UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = :'cuenta' AND activo RETURNING usuario_id
)
SELECT count(*) AS cuentas FROM baja \gset
WITH cierre AS (
    UPDATE acceso.sesion s SET expira_en = least(s.expira_en, clock_timestamp())
    FROM acceso.usuario_autorizado u
    WHERE u.usuario_id = s.usuario_id AND u.correo = :'cuenta' AND s.expira_en > clock_timestamp()
    RETURNING 1
)
SELECT count(*) AS sesiones FROM cierre \gset
COMMIT;
\echo RESULTADO :cuentas :sesiones
"""


def _falla(mensaje: str, codigo: int) -> int:
    print(mensaje, file=sys.stderr)
    return codigo


def _psql(sql: str) -> subprocess.CompletedProcess[str] | None:
    orden = [os.environ.get("PSQL", "psql"), "-X", "-q", "-At", "-F", "|", "-v", f"cuenta={CUENTA_DE_PRUEBA}", "-f", "-"]
    try:
        return subprocess.run(orden, input=sql, capture_output=True, text=True, encoding="utf-8", check=False, timeout=120)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def _plural(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


def main(argv: list[str] | None = None) -> int:
    analizador = argparse.ArgumentParser(add_help=False)
    analizador.add_argument("--aplicar", action="store_true")
    argumentos, sobran = analizador.parse_known_args(sys.argv[1:] if argv is None else argv)
    if sobran:
        return _falla(USO, 2)
    lectura = _psql(LECTURA)
    if lectura is None:
        return _falla(f"No se encontró psql o no respondió. PSQL nombra su ruta completa. {NADA}", 3)
    resultado = re.search(r"^RESULTADO (\d+) ([tf]) (\d+) ([tf])$", lectura.stdout, flags=re.M)
    if lectura.returncode != 0 or resultado is None:
        return _falla(f"La base no respondió a la lectura. {NADA}", 3)
    existe, activa, vigentes, hay_otra = int(resultado[1]), resultado[2] == "t", int(resultado[3]), resultado[4] == "t"
    print(f"Baja de la cuenta de prueba de la coordinación, {'con --aplicar' if argumentos.aplicar else 'en seco'}.")
    if not existe:
        return _falla(f"La cuenta de prueba de la coordinación no existe en la base. {NADA}", 1)
    por_dar = int(activa)
    if por_dar == 0 and vigentes == 0:
        print("Dio de baja 0 cuentas y cerró 0 sesiones vigentes.")
        return 0
    if not hay_otra:
        return _falla("No hay otra coordinación de AMB activa, con credencial y con alcance de la carrera, así que la baja no "
                      f"se aplica. {NADA}", 1)
    if not argumentos.aplicar:
        print(f"Hay {_plural(por_dar, 'cuenta', 'cuentas')} por dar de baja y {_plural(vigentes, 'sesión vigente', 'sesiones vigentes')} "
              "por cerrar. No se guardó nada, y --aplicar lo guarda.")
        return 0
    escritura = _psql(ESCRITURA)
    if escritura is None:
        return _falla(f"No se encontró psql o no respondió. PSQL nombra su ruta completa. {NADA}", 3)
    final = re.search(r"^RESULTADO (\w+)(?: (\d+))?$", escritura.stdout, flags=re.M)
    if escritura.returncode != 0 or final is None:
        return _falla(f"La base rechazó la escritura. {NADA}", 3)
    if final[1] in ("cuenta_inexistente", "sin_otra"):
        return _falla(f"La base cambió durante la baja y ya no cumple las condiciones. {NADA}", 1)
    cuentas, sesiones = int(final[1]), int(final[2])
    print(f"Dio de baja {_plural(cuentas, 'cuenta', 'cuentas')} y cerró {_plural(sesiones, 'sesión vigente', 'sesiones vigentes')}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
