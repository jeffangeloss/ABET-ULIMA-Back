"""Genera los enlaces de activación de las cuentas de una lista (spec 018, US-167 a US-170, FR-072 a FR-075).

Cada persona activa su cuenta y escribe su propia contraseña desde un enlace personal de un solo uso que Jefferson le envía
por correo. Esta herramienta, que solo corre Jefferson, genera esos enlaces. Nunca envía correos.

Uso, desde la carpeta del Back (solo usa la biblioteca estándar):

    python -I db/herramientas/generar_enlaces.py (--rama develop | --rama principal | --local) --correos A,B[,…] \\
        [--incluir-con-clave] [--dias N] [--aplicar --salida RUTA_ABSOLUTA] [--confirmo-principal] [--url-front URL]
    python -I db/herramientas/generar_enlaces.py --limpiar --salida RUTA_ABSOLUTA

Sin --aplicar es una corrida en seco: imprime por cada correo su estado (SIN_CONTRASENA, CON_CONTRASENA,
ENLACE_PENDIENTE con su vencimiento en hora de Lima, ENLACE_USADO, DADA_DE_BAJA o SIN_CUENTA) y termina con «Corrida en
seco. No se guardó nada.», sin escribir nada y sin ningún token. Con --aplicar, y una sola transacción en la base, anula el
enlace pendiente de cada cuenta e inserta el enlace nuevo, que vence a los --dias (de 1 a 14, 7 por omisión), y deja en
<salida>/<rama>_<AAAAMMDD-HHMM>/ un archivo <correo>.txt por cuenta, con el mensaje listo para copiar, y un resumen.csv sin
tokens. Volver a correrla con el mismo correo reenvía un enlace vencido o perdido: el anterior deja de servir.

El token nace aquí, en la Mac, con secrets.token_urlsafe(32). A la base viajan solo los correos y el SHA-256 de cada token en
hexadecimal. Ningún token se imprime, se escribe en un registro ni va en un argumento: solo queda en el archivo de su cuenta,
con modo 600 dentro de una carpeta con modo 700 que debe estar fuera de git. --limpiar borra las carpetas de corrida de
--salida cuyo resumen.csv tiene todos los enlaces vencidos, sin tocar la base ni nada fuera de --salida.

Tres caminos hacia la base.
  --rama develop|principal  por SSH al Windows de Jefferson (DESKTOP-FKQ5ENS, alias windows-worker), con la conexión de
                            bd/.env.neon por la entrada estándar de `ssh … bash -s`, como asignar_claves.py. develop usa
                            NEON_HOST_DEVELOP, la marca «abet.entorno=preview» y la dirección de la vista previa del Front.
                            principal usa NEON_HOST, la marca «abet.entorno=production», la dirección de Production y exige
                            --confirmo-principal.
  --local                   con psql local y la cadena de conexión de DATABASE_URL del entorno o de --base, sin pasar por el
                            Windows. Lo usan las pruebas y el humo contra el clúster desechable. La dirección es la de Vite
                            (http://localhost:5173) salvo que se pase --url-front, que solo vale con --local.

La base rechaza con una marca al comienzo del mensaje y sin escribir nada: ENLACES_ENTORNO, ENLACES_SIN_CUENTA y
ENLACES_CON_CLAVE (salida 1). ENLACES_ARGUMENTOS y ENLACES_SALIDA se rechazan antes de abrir ninguna conexión (salida 2).

Códigos de salida: 0 todo bien, 1 la base rechaza, 2 argumentos o salida inválidos, 3 el Windows o la base no responden, 4 los
enlaces se guardaron en la base pero los archivos no se escribieron completos (se repite la corrida con --aplicar).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import secrets
import shlex
import shutil
import stat
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import datetime, timedelta, timezone
from pathlib import Path

SQL = Path(__file__).with_name("generar_enlaces.sql")
ENV_NEON = Path.home() / "Downloads" / "ABET_SIS_MED" / "bd" / ".env.neon"
HOST_SSH = "windows-worker"
PSQL_WINDOWS = "/c/Program Files/PostgreSQL/18/bin/psql"
LIMA = timezone(timedelta(hours=-5))  # America/Lima no tiene horario de verano
FRONT = {"develop": "https://abet-ulima-front-git-develop-jeffangeloss-projects.vercel.app",
         "principal": "https://abet-ulima-front.vercel.app"}
FRONT_LOCAL = "http://localhost:5173"
MARCA_DE_LA_RAMA = {"develop": "preview", "principal": "production"}
ASUNTO = "Active su cuenta de ABET ULIMA"
# Sin barra, coma, comillas ni caracteres de shell: el correo es también el nombre de su archivo y viaja por psql y bash.
CORREO = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
CARPETA_DE_CORRIDA = re.compile(r"(?:develop|principal|local)_[0-9]{8}-[0-9]{4}")
RECHAZOS_DE_LA_BASE = re.compile(r"ENLACES_(?:ENTORNO|SIN_CUENTA|CON_CLAVE|DATOS): [^\n]*")
OK, RECHAZADO, ARGUMENTOS, SIN_BASE, SIN_ARCHIVOS = 0, 1, 2, 3, 4


class Rechazo(Exception):
    """Un argumento o una salida que no sirve. Lleva su marca y el código de salida."""

    def __init__(self, marca: str, mensaje: str, codigo: int = ARGUMENTOS) -> None:
        super().__init__(f"{marca}: {mensaje}")
        self.codigo = codigo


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


def tapar(texto: str, secretos: Sequence[str]) -> str:
    """Reemplaza por *** cada secreto de cuatro caracteres o más, el más largo primero."""
    for valor in sorted(secretos, key=len, reverse=True):
        if len(valor) >= 4:
            texto = texto.replace(valor, "***")
    return texto


def escribir_archivo(ruta: Path, texto: str) -> None:
    """Crea el archivo con modo 600, que no debe existir, y escribe el texto."""
    descriptor = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.fchmod(descriptor, 0o600)  # el umask no puede abrirlo más, pero tampoco debe cerrarlo menos
    with os.fdopen(descriptor, "w", encoding="utf-8") as archivo:
        archivo.write(texto)


# Argumentos y salida

def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Genera los enlaces de activación de una lista de cuentas.")
    fuente = parser.add_mutually_exclusive_group()
    fuente.add_argument("--rama", choices=("develop", "principal"), help="rama de Neon, por SSH al Windows")
    fuente.add_argument("--local", action="store_true", help="psql local con DATABASE_URL del entorno o --base")
    parser.add_argument("--base", help="cadena de conexión de --local, si no se usa DATABASE_URL")
    parser.add_argument("--correos", help="correos separados por comas")
    parser.add_argument("--incluir-con-clave", action="store_true", help="admite cuentas que ya tienen contraseña")
    parser.add_argument("--dias", default="7", help="vigencia del enlace, de 1 a 14 días (7 por omisión)")
    parser.add_argument("--aplicar", action="store_true", help="guarda los enlaces y escribe los archivos")
    parser.add_argument("--salida", help="carpeta absoluta, fuera de git, para los archivos de enlaces")
    parser.add_argument("--confirmo-principal", action="store_true", help="obligatorio con --rama principal")
    parser.add_argument("--url-front", help="dirección del Front, solo con --local")
    parser.add_argument("--limpiar", action="store_true", help="borra las carpetas de corrida con todos sus enlaces vencidos")
    return parser


def _correos(texto: str | None) -> list[str]:
    if texto is None:
        raise Rechazo("ENLACES_ARGUMENTOS", "falta --correos con la lista de correos separados por comas.")
    correos = [c.strip().lower() for c in texto.split(",")]
    if not texto.strip() or "" in correos:
        raise Rechazo("ENLACES_ARGUMENTOS", "la lista de correos está vacía o trae un correo en blanco.")
    if len(set(correos)) != len(correos):
        raise Rechazo("ENLACES_ARGUMENTOS", "la lista repite un correo.")
    for posicion, correo in enumerate(correos, start=1):
        if not CORREO.fullmatch(correo):
            raise Rechazo("ENLACES_ARGUMENTOS", f"el correo número {posicion} de la lista no es un correo válido.")
    return correos


def _dias(texto: str) -> int:
    if not re.fullmatch(r"[0-9]+", texto) or not 1 <= int(texto) <= 14:
        raise Rechazo("ENLACES_ARGUMENTOS", "--dias va de 1 a 14.")
    return int(texto)


def _front(args: argparse.Namespace) -> str:
    if args.url_front is None:
        return FRONT_LOCAL if args.local else FRONT[args.rama]
    if not args.local:
        raise Rechazo("ENLACES_ARGUMENTOS", "--url-front solo vale con --local.")
    direccion = args.url_front.rstrip("/")
    if not re.fullmatch(r"https://[^/\s?#]+|http://(?:localhost|127\.0\.0\.1)(?::[0-9]{1,5})?", direccion):
        raise Rechazo("ENLACES_ARGUMENTOS", "--url-front admite https o http://localhost y http://127.0.0.1.")
    return direccion


def _con_git(ruta: Path) -> bool:
    return any(os.path.lexists(ancestro / ".git") for ancestro in (ruta, *ruta.parents))


def _salida(texto: str | None, escribe: bool) -> Path:
    """Carpeta de salida absoluta, existente, con permiso de escritura y sin .git en ningún ancestro."""
    if not texto:
        raise Rechazo("ENLACES_SALIDA", "falta --salida con una carpeta absoluta fuera de git.")
    ruta = Path(texto)
    if not ruta.is_absolute():
        raise Rechazo("ENLACES_SALIDA", "--salida debe ser una ruta absoluta.")
    real = Path(os.path.realpath(ruta))
    if not real.is_dir():
        raise Rechazo("ENLACES_SALIDA", "--salida no es una carpeta que exista.")
    if _con_git(ruta) or _con_git(real):
        raise Rechazo("ENLACES_SALIDA", "--salida está dentro de un repositorio de git y los enlaces no pueden quedar ahí.")
    if escribe and not os.access(real, os.W_OK | os.X_OK):
        raise Rechazo("ENLACES_SALIDA", "--salida no tiene permiso de escritura.")
    return real


def _plural(n: int, singular: str, plural: str) -> str:
    return f"{n} {singular if n == 1 else plural}"


# Base

def _variables_sql(correos: Sequence[str], entorno: str, args: argparse.Namespace, dias: int) -> list[str]:
    return [f"correos={','.join(correos)}", f"entorno={entorno}", f"aplicar={int(args.aplicar)}",
            f"incluir={int(args.incluir_con_clave)}", f"dias={dias}"]


def guion_remoto(variables: Mapping[str, str], sql_variables: Sequence[str]) -> str:
    """Guion de bash para el Windows. Los valores van como export al comienzo y el .sql viaja en un heredoc.

    Los hashes de los tokens, si los hay, están en HASHES y se pasan a psql como ABET_ENLACES_HASHES, que el .sql lee con
    \\getenv. El token nunca está en el guion.
    """
    sql = SQL.read_text(encoding="utf-8")
    assert "\nSQL\n" not in sql
    lineas = [f"export {nombre}={shlex.quote(valor)}" for nombre, valor in variables.items()]
    lineas.append('export PGPASSWORD="$NEON_DB_PASSWORD"')
    conexion = '"host=$HOST_NEON dbname=$NEON_DB user=$NEON_DB_USER sslmode=require channel_binding=require"'
    entorno = 'ABET_ENLACES_HASHES="$HASHES" ' if "HASHES" in variables else ""
    parametros = " ".join(f"-v {shlex.quote(v)}" for v in sql_variables)
    lineas.append(f'{entorno}"{PSQL_WINDOWS}" {conexion} -X -q -At -v ON_ERROR_STOP=1 {parametros} -f - <<\'SQL\' || exit 3')
    lineas.append(sql.rstrip("\n"))
    lineas.append("SQL")
    lineas.append("echo ENLACES_OK")
    return "\n".join(lineas) + "\n"


def _por_el_windows(rama: str, env: Mapping[str, str], sql_variables: Sequence[str],
                    hashes: Sequence[str]) -> tuple[int, str, str, list[str]]:
    clave_host = "NEON_HOST_DEVELOP" if rama == "develop" else "NEON_HOST"
    variables = {"HOST_NEON": env[clave_host], "NEON_DB": env["NEON_DB"], "NEON_DB_USER": env["NEON_DB_USER"],
                 "NEON_DB_PASSWORD": env["NEON_DB_PASSWORD"]}
    if hashes:
        variables["HASHES"] = ",".join(hashes)
    resultado = subprocess.run(
        ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=20", HOST_SSH, "bash", "-s"],
        input=guion_remoto(variables, sql_variables).encode("utf-8"), capture_output=True, check=False)
    salida = resultado.stdout.decode("utf-8", errors="replace").replace("\r\n", "\n")
    errores = resultado.stderr.decode("utf-8", errors="replace").replace("\r\n", "\n")
    codigo = resultado.returncode if "ENLACES_OK" in salida or resultado.returncode else SIN_BASE
    return codigo, salida.replace("ENLACES_OK\n", ""), errores, list(variables.values())


def _en_local(base: str, entorno: Mapping[str, str], sql_variables: Sequence[str],
              hashes: Sequence[str]) -> tuple[int, str, str, list[str]]:
    resultado = subprocess.run(
        ["psql", "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1", *[p for v in sql_variables for p in ("-v", v)],
         "-d", base, "-f", str(SQL)],
        env={**entorno, **({"ABET_ENLACES_HASHES": ",".join(hashes)} if hashes else {})},
        capture_output=True, text=True, encoding="utf-8", check=False, timeout=120)
    return resultado.returncode, resultado.stdout, resultado.stderr, [base]


def _informar_falla(codigo: int, salida: str, errores: str, secretos: Sequence[str]) -> int:
    """Imprime la causa sin secretos: un rechazo de la base sale con 1 y su marca al comienzo, lo demás con 3."""
    texto = tapar(errores + salida, secretos)
    rechazo = RECHAZOS_DE_LA_BASE.search(texto)
    if rechazo:
        print(rechazo.group(0).strip(), file=sys.stderr)
        return RECHAZADO
    print(texto.strip() or "El Windows o la base no respondieron.", file=sys.stderr)
    return SIN_BASE


def _lineas_json(salida: str, prefijo: str) -> dict[int, dict[str, object]]:
    filas: dict[int, dict[str, object]] = {}
    for linea in salida.splitlines():
        if linea.startswith(prefijo + " "):
            dato = json.loads(linea[len(prefijo) + 1:])
            filas[int(dato["pos"])] = dato
    return filas


# Archivos

def _mensaje(correo: str, nombre: str | None, direccion: str, expira: str) -> str:
    saludo = f"Estimado(a) {nombre}," if nombre else "Estimado(a) docente,"
    return (f"Para: {correo}\nAsunto: {ASUNTO}\n\n{saludo}\n\n"
            "Para activar su cuenta de ABET ULIMA y escribir su propia contraseña, abra este enlace:\n\n"
            f"{direccion}\n\n"
            f"El enlace vence el {expira} y sirve una sola vez.\n"
            "Si el enlace vence, responda a este correo para pedir uno nuevo.\n")


def _resumen(filas: Sequence[tuple[str, str, str]]) -> str:
    buffer = io.StringIO()
    escritor = csv.writer(buffer, lineterminator="\n")
    escritor.writerow(["correo", "expira_en", "archivo"])
    escritor.writerows(filas)
    return buffer.getvalue()


def _escribir_corrida(carpeta: Path, correos: Sequence[str], tokens: Sequence[str], datos: Mapping[int, Mapping[str, object]],
                      front: str) -> None:
    os.mkdir(carpeta, 0o700)
    os.chmod(carpeta, 0o700)
    filas = []
    for posicion, (correo, token) in enumerate(zip(correos, tokens), start=1):
        dato = datos[posicion]
        expira = str(dato["expira"])
        nombre = dato.get("nombre")
        escribir_archivo(carpeta / f"{correo}.txt",
                         _mensaje(correo, str(nombre) if nombre else None, f"{front}/#/activar/{token}", expira))
        filas.append((correo, expira, f"{correo}.txt"))
    escribir_archivo(carpeta / "resumen.csv", _resumen(filas))
    # Los modos se comprueban al terminar, porque un archivo abierto de más es un enlace vivo a la vista de otros.
    for ruta, esperado in [(carpeta, 0o700), *[(p, 0o600) for p in carpeta.iterdir()]]:
        if stat.S_IMODE(ruta.stat().st_mode) != esperado:
            raise OSError(f"{ruta.name} no quedó con el modo {oct(esperado)[2:]}")


def _limpiar(salida: Path, momento: datetime) -> int:
    borradas = 0
    for entrada in sorted(salida.iterdir()):
        if entrada.is_symlink() or not entrada.is_dir() or not CARPETA_DE_CORRIDA.fullmatch(entrada.name):
            continue
        resumen = entrada / "resumen.csv"
        try:
            filas = list(csv.DictReader(resumen.read_text(encoding="utf-8").splitlines()))
            vencimientos = [datetime.strptime(fila["expira_en"], "%Y-%m-%d %H:%M").replace(tzinfo=LIMA) for fila in filas]
        except (OSError, KeyError, ValueError, UnicodeDecodeError):
            continue
        if vencimientos and all(vencimiento < momento for vencimiento in vencimientos):
            shutil.rmtree(entrada)
            borradas += 1
    print(f"Se borraron {_plural(borradas, 'carpeta', 'carpetas')} de corrida con todos sus enlaces vencidos.")
    return OK


# Corrida

def main(argv: Sequence[str] | None = None, entorno: Mapping[str, str] | None = None,
         ahora: Callable[[], datetime] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if not args.limpiar and not args.local and args.rama is None:
        parser.error("hay que elegir una fuente de conexión: --rama develop, --rama principal o --local")
    entorno = os.environ if entorno is None else entorno
    momento = (ahora or (lambda: datetime.now(LIMA)))()
    try:
        if args.limpiar:
            return _limpiar(_salida(args.salida, escribe=True), momento)
        correos = _correos(args.correos)
        dias = _dias(args.dias)
        front = _front(args)
        if args.rama == "principal" and not args.confirmo_principal:
            raise Rechazo("ENLACES_ARGUMENTOS", "la rama principal exige --confirmo-principal.")
        if args.base is not None and not args.local:
            raise Rechazo("ENLACES_ARGUMENTOS", "--base solo vale con --local.")
        base = args.base or entorno.get("DATABASE_URL")
        if args.local and not base:
            raise Rechazo("ENLACES_ARGUMENTOS", "--local necesita DATABASE_URL en el entorno o --base.")
        if args.aplicar and not args.salida:
            raise Rechazo("ENLACES_ARGUMENTOS", "--aplicar necesita --salida con una carpeta absoluta fuera de git.")
        carpeta = None
        if args.aplicar:
            raiz = _salida(args.salida, escribe=True)
            carpeta = raiz / f"{args.rama or 'local'}_{momento.astimezone(LIMA).strftime('%Y%m%d-%H%M')}"
            if os.path.lexists(carpeta):
                raise Rechazo("ENLACES_SALIDA", "la carpeta de esta corrida ya existe: espere un minuto o use otra --salida.")
        env_neon: Mapping[str, str] = {}
        if args.rama is not None:
            try:
                env_neon = leer_env(ENV_NEON)
            except OSError:
                raise Rechazo("ENLACES_ARGUMENTOS", "no se pudo leer bd/.env.neon.") from None
            clave_host = "NEON_HOST_DEVELOP" if args.rama == "develop" else "NEON_HOST"
            faltan = [n for n in (clave_host, "NEON_DB", "NEON_DB_USER", "NEON_DB_PASSWORD") if not env_neon.get(n)]
            if faltan:
                raise Rechazo("ENLACES_ARGUMENTOS", "faltan en bd/.env.neon: " + ", ".join(faltan) + ".")
    except Rechazo as rechazo:
        print(rechazo, file=sys.stderr)
        return rechazo.codigo

    tokens = [secrets.token_urlsafe(32) for _ in correos] if args.aplicar else []
    hashes = [hashlib.sha256(token.encode("utf-8")).hexdigest() for token in tokens]
    sql_variables = _variables_sql(correos, MARCA_DE_LA_RAMA.get(args.rama, "local"), args, dias)
    if args.rama is None:
        codigo, salida, errores, secretos = _en_local(str(base), entorno, sql_variables, hashes)
    else:
        codigo, salida, errores, secretos = _por_el_windows(args.rama, env_neon, sql_variables, hashes)
    secretos = [*secretos, *tokens]
    if codigo != 0:
        return _informar_falla(codigo, salida, errores, secretos)

    if not args.aplicar:
        estados = _lineas_json(salida, "ESTADO")
        if sorted(estados) != list(range(1, len(correos) + 1)):
            print("La base no devolvió el estado de todos los correos.", file=sys.stderr)
            return SIN_BASE
        for posicion, correo in enumerate(correos, start=1):
            hasta = estados[posicion]["hasta"]
            print(f"{correo} {estados[posicion]['estado']}" + (f" hasta {hasta}" if hasta else ""))
        print("Corrida en seco. No se guardó nada.")
        return OK

    datos = _lineas_json(salida, "ENLACE")
    if sorted(datos) != list(range(1, len(correos) + 1)):
        print("La base no devolvió el vencimiento de todos los enlaces, así que no se escribió ningún archivo. Repita la "
              "corrida con --aplicar, que anula el enlace pendiente y genera otro.", file=sys.stderr)
        return SIN_BASE
    assert carpeta is not None
    try:
        _escribir_corrida(carpeta, correos, tokens, datos, front)
    except OSError as falla:
        shutil.rmtree(carpeta, ignore_errors=True)
        print("Los enlaces se guardaron en la base, pero los archivos no se escribieron completos "
              f"({tapar(str(falla), secretos)}) y se borró lo escrito. Repita la corrida con --aplicar, que anula el "
              "enlace pendiente y genera otro.", file=sys.stderr)
        return SIN_ARCHIVOS
    print(f"ok {_plural(len(correos), 'enlace guardado', 'enlaces guardados')} en la base y escritos en {carpeta}")
    print("Cada archivo trae el mensaje de su cuenta para enviarlo a mano. --limpiar borra las carpetas vencidas.")
    return OK


if __name__ == "__main__":
    sys.exit(main())
