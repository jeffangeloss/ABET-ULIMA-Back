"""Registra la cuenta de la coordinación de un curso, con su asignatura y su periodo, o de una carrera (spec 008, US-72, FR-010,
T032, y spec 016, US-137, FR-019, T021).

Lee el correo solo de la variable CORREO_COORDINACION, que desde el Windows de Jefferson llega por en_windows.py, lo
normaliza sin espacios a los lados y en minúscula, como acceso.usuario_autorizado, y nunca lo repite en el informe.
Sin --aplicar corre en seco, lee la base y dice qué registraría sin escribir. Con --aplicar escribe en una sola
transacción la cuenta COORDINADOR en acceso.usuario_autorizado y la fila de la asignatura y el periodo en
acceso.coordinacion_alcance, con INSERT y ON CONFLICT DO NOTHING, así que una segunda corrida informa 0 filas nuevas.
Nunca hace UPDATE de rol ni de activo y no toca acceso.credencial, porque la persona escribe su contraseña con el
enlace de activación que Jefferson genera con generar_enlaces.py (en la vista previa, --rama develop; BR-ACCESO-14).

    python -I db/herramientas/registrar_coordinacion.py --asignatura 5643 --periodo 2026-1 [--aplicar]
    python -I db/herramientas/registrar_coordinacion.py --carrera AMB [--aplicar]

Con --carrera (spec 016, BR-ACCESO-18) la cuenta recibe una fila de carrera en acceso.coordinacion_alcance, con asignatura y
periodo nulos, y ve todas las secciones del plan de estudios de esa carrera en cada periodo. --carrera excluye a --asignatura
y a --periodo, y sale con 2 si se combinan, y con 1 si la carrera no existe. Lo demás, la corrida en seco, el correo que nunca
se repite, el rechazo de un correo con otro rol o dado de baja y el ON CONFLICT DO NOTHING, es igual en los dos modos.

Un curso tiene una sola coordinación en cada periodo (J-192 de la spec 022, V1_21). Si otra cuenta, activa o dada de baja,
ya tiene la fila de esa asignatura y ese periodo, el guion sale con 1 sin escribir nada, en seco y con --aplicar, y la
escritura lo vuelve a revisar dentro de su transacción. El alcance se inserta con ON CONFLICT ON CONSTRAINT
uq_coordinacion_alcance, así que solo la fila repetida de la misma cuenta se omite, y un choque con el índice
uq_coordinacion_alcance_curso detiene la escritura en vez de dejar una cuenta sin su curso.

Una asignatura sin plan de medición en el periodo entra con un aviso, porque la coordinación puede registrarse antes
que el plan. La conexión llega por las variables de libpq que psql lee solo (PGHOST, PGDATABASE, PGUSER, PGPASSWORD,
PGSSLMODE y las demás), nunca por argumentos, y PSQL nombra el programa psql cuando no está en el PATH, como en el
Windows. El correo viaja a psql por su entorno y psql lo lee con \\getenv, así que tampoco queda en un argumento. El
guion usa solo la biblioteca estándar, para que corra con el Python 3.14 del Windows sin instalar paquetes.

Códigos de salida. 0 cuando la corrida en seco o la escritura salen bien, 1 cuando la cuenta ya existe con otro rol o
está dada de baja, el curso ya tiene la coordinación de otra cuenta, o la asignatura, el periodo o el correo no son válidos, 2 sin la variable o con un argumento que
falta, antes de conectarse, y 3 cuando psql falta, la base no responde o rechaza la escritura.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

VARIABLE = "CORREO_COORDINACION"
USO = ("Uso: python -I db/herramientas/registrar_coordinacion.py --asignatura 5643 --periodo 2026-1 [--aplicar]"
       " o --carrera AMB [--aplicar]")
CARRERA = re.compile(r"[A-Z]{2,10}")
# Las formas de ck_asignatura_codigo, ck_periodo_codigo con ck_periodo_ciclo y ck_usuario_autorizado_correo.
ASIGNATURA = re.compile(r"[0-9]{4}(?:[0-9]{2})?")
PERIODO = re.compile(r"[0-9]{4}-[0-2]")
CORREO = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
LARGO_CORREO = 254
NADA = "No se guardó nada."
# El índice de V1_21 que da a cada curso una sola coordinación en cada periodo (J-192).
INDICE_DEL_CURSO = "uq_coordinacion_alcance_curso"
# Un argumento mal formado se nombra en su rechazo solo si tiene forma de código, así que un correo escrito por error en
# --asignatura, --periodo o --carrera no se repite (revisión de Codex del 2026-12-15).
CODIGO_NOMBRABLE = re.compile(r"[0-9A-Za-z-]{1,20}")

# La lectura, que no escribe. Devuelve una sola fila separada por «|».
LECTURA = r"""
\set ON_ERROR_STOP 1
\set VERBOSITY terse
\getenv correo CORREO_COORDINACION
SELECT (SELECT count(*) FROM abet.asignatura WHERE codigo = :'asignatura'),
       (SELECT count(*) FROM abet.periodo WHERE codigo = :'periodo'),
       coalesce((SELECT rol FROM acceso.usuario_autorizado WHERE correo = :'correo'), '-'),
       coalesce((SELECT CASE WHEN activo THEN 'activo' ELSE 'baja' END
                 FROM acceso.usuario_autorizado WHERE correo = :'correo'), '-'),
       (SELECT count(*) FROM abet.plan_medicion pm
        JOIN abet.asignatura a ON a.asignatura_id = pm.asignatura_id
        JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id
        WHERE a.codigo = :'asignatura' AND pe.codigo = :'periodo'),
       (SELECT count(*) FROM acceso.coordinacion_alcance ca
        JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
        JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
        JOIN abet.periodo pe ON pe.periodo_id = ca.periodo_id
        WHERE u.correo = :'correo' AND a.codigo = :'asignatura' AND pe.codigo = :'periodo'),
       (SELECT count(*) FROM acceso.coordinacion_alcance ca
        JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
        JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
        JOIN abet.periodo pe ON pe.periodo_id = ca.periodo_id
        WHERE u.correo <> :'correo' AND a.codigo = :'asignatura' AND pe.codigo = :'periodo');
"""

# La escritura, en una sola transacción. Primero revisa que ninguna otra cuenta tenga el curso en el periodo (J-192), y
# después el rol y el estado de la cuenta antes del alcance. Si el curso ya tiene otra coordinación o la cuenta no es una
# COORDINADOR activa, deshace todo.
ESCRITURA = r"""
\set ON_ERROR_STOP 1
\set VERBOSITY terse
\getenv correo CORREO_COORDINACION
BEGIN;
SELECT CASE WHEN EXISTS (
    SELECT 1 FROM acceso.coordinacion_alcance ca
    JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
    JOIN abet.asignatura a ON a.asignatura_id = ca.asignatura_id
    JOIN abet.periodo pe ON pe.periodo_id = ca.periodo_id
    WHERE u.correo <> :'correo' AND a.codigo = :'asignatura' AND pe.codigo = :'periodo'
) THEN 'true' ELSE 'false' END AS ocupado \gset
\if :ocupado
ROLLBACK;
\echo RESULTADO curso_ocupado
\else
WITH nueva AS (
    INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (:'correo', 'COORDINADOR')
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS cuentas FROM nueva \gset
SELECT CASE WHEN rol = 'COORDINADOR' AND activo THEN 'true' ELSE 'false' END AS valida
FROM acceso.usuario_autorizado WHERE correo = :'correo' \gset
\if :valida
WITH nuevo AS (
    INSERT INTO acceso.coordinacion_alcance (usuario_id, asignatura_id, periodo_id)
    SELECT u.usuario_id, a.asignatura_id, pe.periodo_id
    FROM acceso.usuario_autorizado u, abet.asignatura a, abet.periodo pe
    WHERE u.correo = :'correo' AND a.codigo = :'asignatura' AND pe.codigo = :'periodo'
    ON CONFLICT ON CONSTRAINT uq_coordinacion_alcance DO NOTHING
    RETURNING 1
)
SELECT count(*) AS alcances FROM nuevo \gset
COMMIT;
\echo RESULTADO :cuentas :alcances
\else
ROLLBACK;
\echo RESULTADO cuenta_invalida
\endif
\endif
"""

# Spec 016. La lectura y la escritura del modo --carrera, con el mismo orden y la misma revisión del rol y del estado.
LECTURA_CARRERA = r"""
\set ON_ERROR_STOP 1
\set VERBOSITY terse
\getenv correo CORREO_COORDINACION
SELECT (SELECT count(*) FROM abet.carrera WHERE codigo = :'carrera'),
       coalesce((SELECT rol FROM acceso.usuario_autorizado WHERE correo = :'correo'), '-'),
       coalesce((SELECT CASE WHEN activo THEN 'activo' ELSE 'baja' END
                 FROM acceso.usuario_autorizado WHERE correo = :'correo'), '-'),
       (SELECT count(*) FROM acceso.coordinacion_alcance ca
        JOIN acceso.usuario_autorizado u ON u.usuario_id = ca.usuario_id
        JOIN abet.carrera c ON c.carrera_id = ca.carrera_id
        WHERE u.correo = :'correo' AND c.codigo = :'carrera' AND ca.asignatura_id IS NULL AND ca.periodo_id IS NULL);
"""

ESCRITURA_CARRERA = r"""
\set ON_ERROR_STOP 1
\set VERBOSITY terse
\getenv correo CORREO_COORDINACION
BEGIN;
WITH nueva AS (
    INSERT INTO acceso.usuario_autorizado (correo, rol) VALUES (:'correo', 'COORDINADOR')
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS cuentas FROM nueva \gset
SELECT CASE WHEN rol = 'COORDINADOR' AND activo THEN 'true' ELSE 'false' END AS valida
FROM acceso.usuario_autorizado WHERE correo = :'correo' \gset
\if :valida
WITH nuevo AS (
    INSERT INTO acceso.coordinacion_alcance (usuario_id, carrera_id)
    SELECT u.usuario_id, c.carrera_id
    FROM acceso.usuario_autorizado u, abet.carrera c
    WHERE u.correo = :'correo' AND c.codigo = :'carrera'
    ON CONFLICT DO NOTHING
    RETURNING 1
)
SELECT count(*) AS alcances FROM nuevo \gset
COMMIT;
\echo RESULTADO :cuentas :alcances
\else
ROLLBACK;
\echo RESULTADO cuenta_invalida
\endif
"""


class _Argumentos(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # noqa: ARG002, el mensaje de argparse no se muestra
        raise SystemExit(_falla(USO, 2))


def _ocultar(texto: str) -> str:
    """El texto sin el correo de la variable, tal como llega y normalizado."""
    valor = os.environ.get(VARIABLE, "")
    for forma in {valor, valor.strip(), valor.strip().lower()}:
        if len(forma) >= 4:
            texto = texto.replace(forma, f"[{VARIABLE} oculto]")
    return texto


def _falla(mensaje: str, codigo: int) -> int:
    sys.stderr.write(_ocultar(mensaje) + "\n")
    return codigo


def _filas(n: int) -> str:
    return "1 fila nueva" if n == 1 else f"{n} filas nuevas"


def _psql(sql: str, variables: dict[str, str], correo: str) -> subprocess.CompletedProcess[str] | None:
    entorno = {**os.environ, VARIABLE: correo}
    orden = [os.environ.get("PSQL", "psql"), "-X", "-q", "-At", "-F", "|",
             *[parte for clave, valor in variables.items() for parte in ("-v", f"{clave}={valor}")], "-f", "-"]
    try:
        return subprocess.run(orden, input=sql, env=entorno, capture_output=True, text=True, encoding="utf-8",
                              check=False)
    except OSError:
        return None


def main(argv: list[str] | None = None) -> int:
    analizador = _Argumentos(add_help=False, allow_abbrev=False)
    analizador.add_argument("--asignatura")
    analizador.add_argument("--periodo")
    analizador.add_argument("--carrera")
    analizador.add_argument("--aplicar", action="store_true")
    argumentos = analizador.parse_args(sys.argv[1:] if argv is None else argv)
    asignatura, periodo = argumentos.asignatura, argumentos.periodo
    # --carrera excluye a --asignatura y a --periodo, y un curso pide la asignatura con su periodo (BR-ACCESO-18).
    if argumentos.carrera is not None:
        if asignatura is not None or periodo is not None:
            return _falla(USO, 2)
    elif asignatura is None or periodo is None:
        return _falla(USO, 2)

    crudo = os.environ.get(VARIABLE)
    if crudo is None or not crudo.strip():
        return _falla(f"Falta la variable {VARIABLE}.", 2)
    correo = crudo.strip().lower()
    if len(correo) > LARGO_CORREO or not CORREO.fullmatch(correo):
        return _falla(f"El valor de {VARIABLE} no tiene la forma de un correo. {NADA}", 1)
    if argumentos.carrera is not None:
        return _por_carrera(argumentos.carrera, correo, argumentos.aplicar)
    if not ASIGNATURA.fullmatch(asignatura):
        return _falla(f"La asignatura{_nombrable(asignatura)} no tiene la forma de un código de asignatura. {NADA}", 1)
    if not PERIODO.fullmatch(periodo):
        return _falla(f"El periodo{_nombrable(periodo)} no tiene la forma AAAA-C. {NADA}", 1)

    modo = "con --aplicar" if argumentos.aplicar else "en seco"
    print(f"Registro de la coordinación de {asignatura} en {periodo}, {modo}.")
    lectura = _psql(LECTURA, {"asignatura": asignatura, "periodo": periodo}, correo)
    if lectura is None:
        return _falla(f"No se encontró psql. PSQL nombra su ruta completa. {NADA}", 3)
    partes = lectura.stdout.strip().split("|")
    if lectura.returncode != 0 or len(partes) != 7:
        return _falla(f"La base no respondió a la lectura. {NADA}", 3)
    hay_asignatura, hay_periodo, rol, estado, filas_plan, alcances_previos, de_otras_cuentas = partes
    if hay_asignatura == "0":
        return _falla(f"La asignatura {asignatura} no existe en abet.asignatura. {NADA}", 1)
    if hay_periodo == "0":
        return _falla(f"El periodo {periodo} no existe en abet.periodo. {NADA}", 1)
    if rol not in ("-", "COORDINADOR"):
        return _falla(f"La cuenta ya existe con otro rol y el guion no lo cambia. {NADA}", 1)
    if estado == "baja":
        return _falla(f"La cuenta está dada de baja y el guion no la reactiva. {NADA}", 1)
    if de_otras_cuentas != "0":
        return _falla(_ocupado(asignatura, periodo), 1)
    if filas_plan == "0":
        print(f"Aviso. La asignatura {asignatura} no tiene plan de medición en {periodo}, así que la coordinación verá "
              "sus secciones sin indicadores hasta que la carrera registre el plan.")

    cuenta_nueva, alcance_nuevo = rol == "-", alcances_previos == "0"
    if not argumentos.aplicar:
        print(f"{_frase('Registraría', cuenta_nueva, alcance_nuevo, asignatura, periodo)} "
              f"Son {_filas(int(cuenta_nueva) + int(alcance_nuevo))}. No se guardó nada, y --aplicar lo guarda.")
        print("La cuenta no recibe una clave de ingreso. Con el enlace de activación que Jefferson genera con generar_enlaces.py (en la vista previa, --rama develop), cada persona escribe su propia contraseña.")
        return 0

    escritura = _psql(ESCRITURA, {"asignatura": asignatura, "periodo": periodo}, correo)
    if escritura is None:
        return _falla(f"No se encontró psql. PSQL nombra su ruta completa. {NADA}", 3)
    resultado = re.search(r"^RESULTADO (\S+)(?: (\d+))?$", escritura.stdout, flags=re.M)
    # Si otra corrida o una escritura directa dio el curso a otra cuenta después de la revisión, el índice del curso rechaza
    # la fila con 23505, la transacción se deshace entera y el informe es el del curso ocupado (J-192).
    if escritura.returncode != 0 and INDICE_DEL_CURSO in escritura.stderr:
        return _falla(_ocupado(asignatura, periodo), 1)
    if escritura.returncode != 0 or resultado is None:
        return _falla(f"La base rechazó la escritura. {NADA}", 3)
    if resultado[1] == "curso_ocupado":
        return _falla(_ocupado(asignatura, periodo), 1)
    if resultado[1] == "cuenta_invalida":
        return _falla(f"La cuenta cambió durante el registro y ya no es una coordinación activa. {NADA}", 1)
    cuentas, alcances = int(resultado[1]), int(resultado[2])
    print(f"{_frase('Registró', cuentas == 1, alcances == 1, asignatura, periodo)} Registró {_filas(cuentas + alcances)}.")
    print("La cuenta no recibe una clave de ingreso. Con el enlace de activación que Jefferson genera con generar_enlaces.py (en la vista previa, --rama develop), cada persona escribe su propia contraseña.")
    return 0


def _plural(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


def _por_carrera(carrera: str, correo: str, aplicar: bool) -> int:
    """El registro con una fila de carrera en acceso.coordinacion_alcance (spec 016, BR-ACCESO-18), con los mismos códigos."""
    if not CARRERA.fullmatch(carrera):
        return _falla(f"La carrera{_nombrable(carrera)} no tiene la forma de un código de carrera. {NADA}", 1)
    print(f"Registro de la coordinación de la carrera {carrera}, {'con --aplicar' if aplicar else 'en seco'}.")
    lectura = _psql(LECTURA_CARRERA, {"carrera": carrera}, correo)
    if lectura is None:
        return _falla(f"No se encontró psql. PSQL nombra su ruta completa. {NADA}", 3)
    partes = lectura.stdout.strip().split("|")
    if lectura.returncode != 0 or len(partes) != 4:
        return _falla(f"La base no respondió a la lectura. {NADA}", 3)
    hay_carrera, rol, estado, alcances_previos = partes
    if hay_carrera == "0":
        return _falla(f"La carrera {carrera} no existe en abet.carrera. {NADA}", 1)
    if rol not in ("-", "COORDINADOR"):
        return _falla(f"La cuenta ya existe con otro rol y el guion no lo cambia. {NADA}", 1)
    if estado == "baja":
        return _falla(f"La cuenta está dada de baja y el guion no la reactiva. {NADA}", 1)
    cuenta_nueva, alcance_nuevo = int(rol == "-"), int(alcances_previos == "0")
    if not aplicar:
        print(f"Crearía {cuenta_nueva} cuenta COORDINADOR y {alcance_nuevo} alcance de la carrera {carrera}. "
              "No se guardó nada, y --aplicar lo guarda.")
        print("La cuenta no recibe una clave de ingreso. Con el enlace de activación que Jefferson genera con generar_enlaces.py (en la vista previa, --rama develop), cada persona escribe su propia contraseña.")
        return 0
    escritura = _psql(ESCRITURA_CARRERA, {"carrera": carrera}, correo)
    if escritura is None:
        return _falla(f"No se encontró psql. PSQL nombra su ruta completa. {NADA}", 3)
    resultado = re.search(r"^RESULTADO (\S+)(?: (\d+))?$", escritura.stdout, flags=re.M)
    if escritura.returncode != 0 or resultado is None:
        return _falla(f"La base rechazó la escritura. {NADA}", 3)
    if resultado[1] == "cuenta_invalida":
        return _falla(f"La cuenta cambió durante el registro y ya no es una coordinación activa. {NADA}", 1)
    cuentas, alcances = int(resultado[1]), int(resultado[2])
    print(f"Registró {_plural(cuentas, 'cuenta', 'cuentas')} y {_plural(alcances, 'alcance', 'alcances')} nuevos de la "
          f"carrera {carrera}.")
    print("La cuenta no recibe una clave de ingreso. Con el enlace de activación que Jefferson genera con generar_enlaces.py (en la vista previa, --rama develop), cada persona escribe su propia contraseña.")
    return 0


def _nombrable(valor: str) -> str:
    """El valor con un espacio delante si tiene forma de código, y nada si no la tiene."""
    return f" {valor}" if CODIGO_NOMBRABLE.fullmatch(valor) else ""


def _ocupado(asignatura: str, periodo: str) -> str:
    """El rechazo de J-192, sin el correo de ninguna de las dos cuentas."""
    return (f"El curso {asignatura} ya tiene su coordinación en {periodo} con otra cuenta, y un curso tiene una sola (J-192). "
            f"Para cambiarla se quita antes la fila de la cuenta anterior. {NADA}")


def _frase(verbo: str, cuenta_nueva: bool, alcance_nuevo: bool, asignatura: str, periodo: str) -> str:
    alcance = f"el alcance de {asignatura} en {periodo}"
    if cuenta_nueva:
        return f"{verbo} 1 cuenta de coordinación nueva con {alcance}."
    if alcance_nuevo:
        return f"{verbo} {alcance} para la cuenta de coordinación que ya existe."
    return f"La cuenta de coordinación ya existe y ya tiene {alcance}."


if __name__ == "__main__":
    raise SystemExit(main())
