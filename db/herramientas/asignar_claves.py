"""Asigna la contraseña de usuarios autorizados y guarda solo su hash Argon2id (spec 013, US-116, FR-009 y T030).

Versión versionada de herramientas_neon/asignar_claves.py. Cada contraseña se pide con getpass, que no la muestra, y se
convierte en un hash Argon2id con los mismos parámetros de scripts/asignar_clave.py (los de argon2-cffi). La parte de la
base vive en db/herramientas/asignar_claves.sql, que psql corre una vez por correo y que lee el hash de la variable de
entorno ABET_HASH_CLAVE con \\getenv, así que ni el hash ni la clave pasan por los argumentos ni por un archivo.

Desde la spec 018 (US-171, FR-076) la herramienta sirve solo para las cuentas de prueba y de humo. Todo correo que no
termine en @example.invalid se rechaza con CLAVES_DOMINIO y salida 1, con cualquier marca de entorno, antes de pedir
ninguna clave y antes de abrir ninguna conexión, y el .sql repite la regla. Las personas reales escriben su contraseña
con un enlace personal que genera db/herramientas/generar_enlaces.py. El .sql nunca crea ni reactiva cuentas.

Dos caminos hacia la base.
  --rama develop|principal  por SSH al Windows de Jefferson (DESKTOP-FKQ5ENS, alias windows-worker), con la conexión de
                            bd/.env.neon por la entrada estándar de `ssh … bash -s`. develop usa NEON_HOST_DEVELOP y
                            principal usa NEON_HOST y exige además --confirmo-principal.
  --local                   con psql local y las variables de libpq del entorno (PGHOST, PGPORT, PGUSER, PGDATABASE), que
                            usan las pruebas contra el clúster desechable.

Uso, desde la carpeta del Back (para tener argon2-cffi):

    uv run --frozen --no-build python -I db/herramientas/asignar_claves.py --rama develop \\
        --correos docente410@example.invalid,docente411@example.invalid

--archivo-claves RUTA escribe «correo clave» con permisos 600 para la prueba de humo de Playwright, y quien lo pide lo
borra al terminar.

Códigos de salida: 0 si todas se guardan, 1 si un correo no es de example.invalid o la base rechaza uno (no existe o está
inactivo), 2 por un argumento o una contraseña inválidos y 3 si el Windows o la base no responden.
"""

from __future__ import annotations

import argparse
import getpass
import os
import re
import shlex
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

from argon2 import PasswordHasher

RAIZ = Path(__file__).resolve().parents[2]
SQL = Path(__file__).with_name("asignar_claves.sql")
ENV_NEON = Path.home() / "Downloads" / "ABET_SIS_MED" / "bd" / ".env.neon"
HOST_SSH = "windows-worker"
PSQL_WINDOWS = "/c/Program Files/PostgreSQL/18/bin/psql"
DOMINIO_DE_PRUEBA = "@example.invalid"
CORREO = re.compile(r"[^@\s'\"\\$`;|&<>()]+@[^@\s'\"\\$`;|&<>()]+\.[^@\s'\"\\$`;|&<>()]+")
OK, RECHAZADO, ARGUMENTOS, SIN_BASE = 0, 1, 2, 3
MARCAS_DE_RECHAZO = ("CLAVES_DOMINIO", "CLAVES_SIN_CUENTA", "CLAVES_DATOS")


def leer_env(archivo: Path) -> dict[str, str]:
    valores: dict[str, str] = {}
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        nombre, valor = linea.split("=", 1)
        valor = valor.strip()
        if len(valor) >= 2 and valor[0] == valor[-1] and valor[0] in "'\"":
            valor = valor[1:-1]
        valores[nombre.removeprefix("export ").strip()] = valor
    return valores


def pedir_clave(correo: str) -> str:
    primera = getpass.getpass(f"Contraseña para {correo}: ")
    segunda = getpass.getpass(f"Repita la contraseña para {correo}: ")
    if not primera or primera != segunda:
        raise ValueError("Las contraseñas no coinciden o están vacías.")
    if any(c in primera for c in "\r\n"):
        raise ValueError("La contraseña no puede traer saltos de línea.")
    return primera


def guion_remoto(variables: Mapping[str, str], correos: Sequence[str]) -> str:
    """Guion de bash para el Windows. Los valores van como export al comienzo y el .sql viaja en cada heredoc.

    El hash de cada correo está en HASH_<n> y se pasa a psql como ABET_HASH_CLAVE, que el .sql lee con \\getenv.
    """
    sql = SQL.read_text(encoding="utf-8")
    assert "\nSQL\n" not in sql
    lineas = [f"export {nombre}={shlex.quote(valor)}" for nombre, valor in variables.items()]
    lineas.append('export PGPASSWORD="$NEON_DB_PASSWORD"')
    conexion = '"host=$HOST_NEON dbname=$NEON_DB user=$NEON_DB_USER sslmode=require channel_binding=require"'
    for indice, correo in enumerate(correos):
        lineas.append(f'ABET_HASH_CLAVE="$HASH_{indice}" "{PSQL_WINDOWS}" {conexion} -X -q -At -v ON_ERROR_STOP=1'
                      f" -v correo={shlex.quote(correo)} -f - <<'SQL' || exit 3")
        lineas.append(sql.rstrip("\n"))
        lineas.append("SQL")
        lineas.append(f"echo CLAVES_OK {indice}")
    return "\n".join(lineas) + "\n"


def tapar(texto: str, secretos: Sequence[str]) -> str:
    """Reemplaza por *** cada secreto de cuatro caracteres o más, el más largo primero."""
    for valor in sorted(secretos, key=len, reverse=True):
        if len(valor) >= 4:
            texto = texto.replace(valor, "***")
    return texto


def _informar(salida: str, secretos: Sequence[str]) -> int:
    """Imprime el error sin secretos y decide si fue un rechazo de la base (1) o una falla de conexión (3)."""
    limpia = tapar(salida.replace("\r\n", "\n"), secretos).strip()
    print(limpia or "El Windows o la base no respondieron.", file=sys.stderr)
    return RECHAZADO if any(marca in limpia for marca in MARCAS_DE_RECHAZO) else SIN_BASE


def _guardar_local(correos: Sequence[str], hashes: Mapping[str, str], entorno: Mapping[str, str],
                   secretos: Sequence[str]) -> int:
    for numero, correo in enumerate(correos):
        corrida = subprocess.run(
            ["psql", "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1", "-v", f"correo={correo}", "-f", str(SQL)],
            env={**entorno, "ABET_HASH_CLAVE": hashes[correo]}, capture_output=True, text=True, encoding="utf-8",
            check=False, timeout=60)
        if corrida.returncode != 0:
            codigo = _informar(corrida.stdout + corrida.stderr, secretos)
            print(f"Se guardaron {numero} de {len(correos)} contraseñas antes del error.", file=sys.stderr)
            return codigo
    return OK


def _guardar_en_windows(rama: str, env: Mapping[str, str], correos: Sequence[str], hashes: Mapping[str, str],
                        secretos: list[str]) -> int:
    clave_host = "NEON_HOST_DEVELOP" if rama == "develop" else "NEON_HOST"
    variables = {"HOST_NEON": env[clave_host], "NEON_DB": env["NEON_DB"], "NEON_DB_USER": env["NEON_DB_USER"],
                 "NEON_DB_PASSWORD": env["NEON_DB_PASSWORD"]}
    variables.update({f"HASH_{i}": hashes[c] for i, c in enumerate(correos)})
    secretos.extend(variables.values())
    resultado = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", HOST_SSH, "bash", "-s"],
        input=guion_remoto(variables, correos).encode("utf-8"), capture_output=True, check=False)
    salida = (resultado.stdout + resultado.stderr).decode("utf-8", errors="replace")
    guardadas = salida.count("CLAVES_OK")
    if resultado.returncode != 0 or guardadas != len(correos):
        codigo = _informar(salida.replace("CLAVES_OK", ""), secretos)
        print(f"Se guardaron {guardadas} de {len(correos)} contraseñas antes del error.", file=sys.stderr)
        return codigo
    return OK


def main(argv: Sequence[str] | None = None, entorno: Mapping[str, str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Asigna contraseñas y guarda solo su hash Argon2id.")
    destino = parser.add_mutually_exclusive_group(required=True)
    destino.add_argument("--rama", choices=("develop", "principal"), help="rama de Neon, por SSH al Windows")
    destino.add_argument("--local", action="store_true", help="psql local con las variables de libpq del entorno")
    parser.add_argument("--correos", required=True, help="correos separados por comas")
    parser.add_argument("--archivo-claves", type=Path, help="archivo 600 con «correo clave», solo para example.invalid")
    parser.add_argument("--confirmo-principal", action="store_true", help="obligatorio con --rama principal")
    args = parser.parse_args(argv)
    correos = [c.strip().lower() for c in args.correos.split(",") if c.strip()]
    if not correos or len(set(correos)) != len(correos) or not all(CORREO.fullmatch(c) for c in correos):
        print("Los correos deben ser válidos, distintos y estar separados por comas.", file=sys.stderr)
        return ARGUMENTOS
    if args.archivo_claves is not None and not all(c.endswith(DOMINIO_DE_PRUEBA) for c in correos):
        print("--archivo-claves solo se admite con correos @example.invalid.", file=sys.stderr)
        return ARGUMENTOS
    if args.rama == "principal" and not args.confirmo_principal:
        print("La rama principal exige --confirmo-principal.", file=sys.stderr)
        return ARGUMENTOS
    if not all(c.endswith(DOMINIO_DE_PRUEBA) for c in correos):
        print("CLAVES_DOMINIO: esta herramienta solo admite correos de example.invalid, y las personas reales activan su "
              "cuenta con un enlace de generar_enlaces.py. No se escribió nada.", file=sys.stderr)
        return RECHAZADO
    env: Mapping[str, str] = {}
    if args.rama is not None:
        env = leer_env(ENV_NEON)
        clave_host = "NEON_HOST_DEVELOP" if args.rama == "develop" else "NEON_HOST"
        faltan = [n for n in (clave_host, "NEON_DB", "NEON_DB_USER", "NEON_DB_PASSWORD") if not env.get(n)]
        if faltan:
            print("Faltan en bd/.env.neon: " + ", ".join(faltan), file=sys.stderr)
            return ARGUMENTOS
    try:
        claves = {correo: pedir_clave(correo) for correo in correos}
    except ValueError as error:
        print(error, file=sys.stderr)
        return ARGUMENTOS
    hasher = PasswordHasher()
    hashes = {correo: hasher.hash(clave) for correo, clave in claves.items()}
    secretos = [*claves.values(), *hashes.values()]
    if args.rama is None:
        codigo = _guardar_local(correos, hashes, os.environ if entorno is None else entorno, secretos)
    else:
        codigo = _guardar_en_windows(args.rama, env, correos, hashes, secretos)
    if codigo != OK:
        return codigo
    if args.archivo_claves is not None:
        descriptor = os.open(args.archivo_claves, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as archivo:
            archivo.writelines(f"{correo} {clave}\n" for correo, clave in claves.items())
    destino_texto = "la rama " + args.rama + " de Neon" if args.rama else "la base local"
    print(f"ok {len(correos)} contraseñas guardadas como hash Argon2id en {destino_texto}")
    return OK


if __name__ == "__main__":
    sys.exit(main())
