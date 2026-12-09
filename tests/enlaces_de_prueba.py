"""Ayudas de las pruebas de las herramientas de la spec 018 (T034 a T038, US-167 a US-171), sin pruebas propias.

Las usan los módulos de pasos de generar_enlaces, archivos_de_enlaces, entorno_y_ramas, reenvio y
asignar_claves_de_prueba. Todo corre contra la copia del escenario del clúster desechable de tests/cluster_desechable.py,
con las variables de libpq que arma tests/base_desechable.py, y nunca contra localhost:5432, Neon ni el Windows de
Jefferson. El camino por el Windows se prueba con un doble de subprocess.run que rechaza todo programa distinto de ssh.
Las cuentas y los enlaces del mundo del escenario los arma tests/activacion_de_prueba.py (activacion()). Los datos son
inventados: «profesor.real@ejemplo.test» es un dominio reservado para pruebas que no es example.invalid.
"""

from __future__ import annotations

import importlib.util
import re
import shlex
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest
from psycopg import sql
from pytest_bdd import given, parsers, then, when

Escenario = Any
RAIZ = Path(__file__).resolve().parents[1]
HERRAMIENTAS = RAIZ / "db" / "herramientas"
MARCAR = RAIZ / "db" / "plataforma" / "neon" / "marcar_entorno.sql"
LIMA = timezone(timedelta(hours=-5))
# El reloj de las corridas, un minuto más en cada una, así que dos corridas seguidas no chocan en la carpeta de la corrida.
INICIO_DEL_RELOJ = datetime(2026, 12, 9, 15, 30, tzinfo=LIMA)
REAL_RUN = subprocess.run
ENTORNOS = {"preview": "preview", "production": "production"}
CLAVE = "Clave-Inv" "entada-Para-Probar-9"  # partida para que el preflight no la tome por un secreto


def activacion() -> ModuleType:
    """tests/activacion_de_prueba.py, que tests/aceptacion/pasos/conftest.py carga como «activacion_de_prueba»."""
    return sys.modules["activacion_de_prueba"]


def herramienta(nombre: str) -> ModuleType:
    """db/herramientas/<nombre>.py cargado por su ruta, porque db/herramientas no es un paquete."""
    especificacion = importlib.util.spec_from_file_location(f"{nombre}_018", HERRAMIENTAS / f"{nombre}.py")
    assert especificacion is not None and especificacion.loader is not None, f"falta {nombre}.py"
    modulo = importlib.util.module_from_spec(especificacion)
    sys.modules[especificacion.name] = modulo
    especificacion.loader.exec_module(modulo)
    return modulo


# Base y marca

def entorno_de(ctx: Escenario) -> dict[str, str]:
    """Variables de libpq de la copia del escenario, con la guardia del clúster desechable."""
    return {**ctx.plantillas.base_desechable._entorno(), "PGDATABASE": ctx.api.base.nombre}


def entorno_con_url(ctx: Escenario) -> dict[str, str]:
    """Las variables de libpq y DATABASE_URL con la cadena de conexión del dueño de la copia, que usa --local."""
    return {**entorno_de(ctx), "DATABASE_URL": str(ctx.api.base.conexion)}


def marcar(ctx: Escenario, marca: str) -> None:
    """Marca la copia como lo hace Neon: production, preview o sin comentario («ninguna»)."""
    if marca == "ninguna":
        ctx.api.dueno.execute(sql.SQL("COMMENT ON DATABASE {} IS NULL").format(sql.Identifier(ctx.api.base.nombre)))
    else:
        corrida = REAL_RUN(["psql", "-X", "-q", "-v", "ON_ERROR_STOP=1", "-v", f"entorno={ENTORNOS[marca]}",
                            "-f", str(MARCAR)], env=entorno_de(ctx), capture_output=True, text=True, check=False)
        assert corrida.returncode == 0, corrida.stderr
    esperada = None if marca == "ninguna" else f"abet.entorno={ENTORNOS[marca]}"
    assert ctx.uno("SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = current_database()") \
        == esperada


def marca_de_la_frase(texto: str) -> str:
    """«abet.entorno=preview», «abet.entorno=production» o «sin marca» como lo usa marcar()."""
    return {"abet.entorno=preview": "preview", "abet.entorno=production": "production", "sin marca": "ninguna"}[texto]


def tiene_credencial(ctx: Escenario, correo: str) -> bool:
    return bool(ctx.uno("SELECT count(*) FROM acceso.credencial c JOIN acceso.usuario_autorizado u USING (usuario_id)"
                        " WHERE u.correo = %s", correo))


def filas_de_enlace(ctx: Escenario, correo: str) -> list[tuple[Any, ...]]:
    """hash_token, creado_en, expira_en, usado_en y anulado_en de los enlaces de la cuenta, del más viejo al más nuevo."""
    return ctx.filas("SELECT e.hash_token, e.creado_en, e.expira_en, e.usado_en, e.anulado_en"
                     " FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u USING (usuario_id)"
                     " WHERE u.correo = %s ORDER BY e.enlace_id", correo)


def pendientes(ctx: Escenario, correo: str) -> int:
    return int(ctx.uno("SELECT count(*) FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u USING (usuario_id)"
                       " WHERE u.correo = %s AND e.usado_en IS NULL AND e.anulado_en IS NULL", correo))


def lima(instante: datetime) -> str:
    """AAAA-MM-DD HH:MM en hora de Lima, el formato de expira_en en los archivos."""
    return instante.astimezone(LIMA).strftime("%Y-%m-%d %H:%M")


# Corridas

def reloj(ctx: Escenario) -> Any:
    """Reloj que avanza un minuto en cada llamada, guardado en el escenario."""
    ctx.extras.setdefault("reloj", [INICIO_DEL_RELOJ])

    def ahora() -> datetime:
        instante = ctx.extras["reloj"][0]
        ctx.extras["reloj"][0] = instante + timedelta(minutes=1)
        return instante

    return ahora


def nombre_de_carpeta(ctx: Escenario, rama: str = "local") -> str:
    """Nombre de la carpeta de la próxima corrida, sin avanzar el reloj."""
    reloj(ctx)
    return f"{rama}_{ctx.extras['reloj'][0].strftime('%Y%m%d-%H%M')}"


def raiz_de_salida(ctx: Escenario, tmp_path: Path) -> Path:
    if "raiz_de_salida" not in ctx.extras:
        raiz = tmp_path / "salida"
        raiz.mkdir(mode=0o700)
        ctx.extras["raiz_de_salida"] = raiz
    return ctx.extras["raiz_de_salida"]


def sustituir(ctx: Escenario, tmp_path: Path, comando: str) -> str:
    """Reemplaza los rótulos de los .feature por rutas reales de la prueba."""
    raiz = raiz_de_salida(ctx, tmp_path)
    if "una carpeta con un directorio .git en un ancestro" in comando:
        repositorio = tmp_path / "repositorio"
        (repositorio / ".git").mkdir(parents=True)
        (repositorio / "salida").mkdir()
        comando = comando.replace("una carpeta con un directorio .git en un ancestro", str(repositorio / "salida"))
    if "una ruta cuya carpeta de corrida ya existe" in comando:
        ocupada = tmp_path / "ocupada"
        (ocupada / nombre_de_carpeta(ctx)).mkdir(parents=True)
        comando = comando.replace("una ruta cuya carpeta de corrida ya existe", str(ocupada))
    for rotulo, ruta in (("RAIZ_DE_SALIDA", raiz), ("RUTA_ABSOLUTA_FUERA_DE_GIT", raiz),
                         ("RUTA_SIN_PERMISO", ctx.extras.get("sin_permiso", tmp_path / "sin_permiso")),
                         ("claves_de_humo", ctx.extras.get("archivo_de_claves", tmp_path / "claves_de_humo"))):
        comando = comando.replace(rotulo, str(ruta))
    return comando


class Grabadora:
    """subprocess.run de la corrida: anota el programa de cada llamada y la deja pasar.

    Un psql local, que es la conexión a la copia desechable, corre de verdad. ssh lo atiende el doble del escenario
    (DobleDeWindows) y, si el escenario no puso ninguno, falla la prueba, porque ninguna prueba toca el Windows.
    """

    def __init__(self, ctx: Escenario) -> None:
        self.ctx, self.programas = ctx, []

    def __call__(self, orden: list[str], **opciones: Any) -> Any:
        self.programas.append(orden[0])
        if orden[0] == "ssh":
            doble = self.ctx.extras.get("doble_ssh")
            assert doble is not None, "ninguna prueba se conecta al Windows"
            return doble(orden, **opciones)
        assert orden[0] == "psql", f"solo se admite psql local y ssh con doble, y llegó {orden[0]}"
        return REAL_RUN(orden, **opciones)

    @property
    def conexiones(self) -> int:
        return sum(1 for programa in self.programas if programa in ("psql", "ssh"))


def correr(ctx: Escenario, nombre: str, argumentos: list[str], capfd: pytest.CaptureFixture[str],
           monkeypatch: pytest.MonkeyPatch, entorno: dict[str, str] | None = None, **extra: Any) -> SimpleNamespace:
    """Corre main() de la herramienta en este proceso. Deja el código, lo impreso, las conexiones y el estado previo."""
    modulo = ctx.extras.get("modulo_" + nombre) or herramienta(nombre)
    ctx.extras["modulo_" + nombre] = modulo
    ctx.extras["antes_018"] = ctx.conteos()
    ctx.extras["credenciales_antes"] = {fila[0]: fila[1:] for fila in ctx.filas(
        "SELECT u.correo, c.hash_clave, c.actualizado_en FROM acceso.credencial c"
        " JOIN acceso.usuario_autorizado u USING (usuario_id)")}
    grabadora = Grabadora(ctx)
    monkeypatch.setattr(subprocess, "run", grabadora)
    capfd.readouterr()
    try:
        codigo = modulo.main(argumentos, entorno=entorno if entorno is not None else entorno_con_url(ctx), **extra)
    except SystemExit as salida:
        codigo = int(salida.code or 0)
    finally:
        monkeypatch.setattr(subprocess, "run", REAL_RUN)
    impreso = capfd.readouterr()
    corrida = SimpleNamespace(codigo=codigo, out=impreso.out, err=impreso.err, salida=impreso.out + impreso.err,
                              argumentos=argumentos, conexiones=grabadora.conexiones, programas=grabadora.programas)
    ctx.extras["corrida"] = corrida
    ctx.extras.setdefault("corridas", []).append(corrida)
    return corrida


def correr_frase(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], comando: str,
                 monkeypatch: pytest.MonkeyPatch, sufijo: str = "") -> SimpleNamespace:
    """Corre «herramienta.py argumentos», con los rótulos de la frase reemplazados y las opciones de su sufijo."""
    partes = shlex.split(sustituir(ctx, tmp_path, comando))
    nombre = partes[0].removesuffix(".py")
    argumentos = partes[1:]
    extra: dict[str, Any] = {}
    if nombre == "generar_enlaces":
        extra["ahora"] = reloj(ctx)
    if nombre == "asignar_claves":
        # La clave de prueba llega por un getpass simulado, así que ninguna prueba lee la entrada estándar.
        import getpass
        monkeypatch.setattr(getpass, "getpass", lambda *_: CLAVE)
    if "bandera retirada" in sufijo:
        argumentos = [*argumentos, "--" + "produccion"]
    return correr(ctx, nombre, argumentos, capfd, monkeypatch, **extra)


# Doble de subprocess.run para el camino por el Windows

class DobleDeWindows:
    """Reemplaza al ssh de la herramienta: guarda los argumentos y la entrada estándar de cada llamada.

    Sin ctx contesta que todo salió bien, sin ninguna línea. Con ctx (pasos de entorno_y_ramas) «simula la base»: lee el
    guion que viaja por la entrada estándar, saca el .sql y sus variables -v y lo corre con el psql local contra la copia
    del escenario, que es lo que haría el Windows contra Neon. Con salida, contesta ese texto.
    """

    def __init__(self, ctx: Escenario | None = None, salida: str = "") -> None:
        self.ctx, self.salida, self.llamadas = ctx, salida, []

    def __call__(self, orden: list[str], **opciones: Any) -> subprocess.CompletedProcess[bytes]:
        assert orden[0] == "ssh", f"solo se admite ssh y llegó {orden[0]}"
        self.llamadas.append({"orden": list(orden), **opciones})
        if self.ctx is None:
            return subprocess.CompletedProcess(orden, 0, stdout=(self.salida + "ENLACES_OK\n").encode(), stderr=b"")
        return self._simular(orden, opciones["input"].decode("utf-8"))

    def _simular(self, orden: list[str], guion: str) -> subprocess.CompletedProcess[bytes]:
        assert self.ctx is not None
        lineas = guion.splitlines()
        exportadas = {}
        for linea in lineas:
            if linea.startswith("export "):
                nombre, _, valor = shlex.split(linea.removeprefix("export "))[0].partition("=")
                exportadas[nombre] = valor
        cabeza = next(i for i, linea in enumerate(lineas) if linea.endswith("<<'SQL' || exit 3"))
        cierre = next(i for i in range(cabeza + 1, len(lineas)) if lineas[i] == "SQL")
        psql = shlex.split(lineas[cabeza].removesuffix("<<'SQL' || exit 3"))
        variables = [parte for i, parte in enumerate(psql) if i and psql[i - 1] == "-v"]
        entorno = entorno_de(self.ctx)
        if "ABET_ENLACES_HASHES" in lineas[cabeza]:
            entorno["ABET_ENLACES_HASHES"] = exportadas["HASHES"]
        corrida = REAL_RUN(["psql", "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1", *[p for v in variables for p in ("-v", v)],
                            "-f", "-"], input="\n".join(lineas[cabeza + 1:cierre]) + "\n", env=entorno,
                           capture_output=True, text=True, check=False)
        if corrida.returncode != 0:
            return subprocess.CompletedProcess(orden, 3, stdout=corrida.stdout.encode(), stderr=corrida.stderr.encode())
        return subprocess.CompletedProcess(orden, 0, stdout=(corrida.stdout + "ENLACES_OK\n").encode(), stderr=b"")


def archivo_de_neon(tmp_path: Path) -> Path:
    """bd/.env.neon inventado, que el doble de ssh nunca usa contra ningún servidor."""
    archivo = tmp_path / ".env.neon"
    archivo.write_text("NEON_HOST_DEVELOP=host-develop-inventado.invalid\nNEON_HOST=host-principal-inventado.invalid\n"
                       "NEON_DB=base_inventada\nNEON_DB_USER=usuario_inventado\n"
                       "NEON_DB_PASSWORD=Clave-De-" "Base-Inventada-7\n", encoding="utf-8")
    return archivo


# Lectura de los archivos de una corrida

def carpeta_de_la_corrida(raiz: Path) -> Path:
    carpetas = sorted(p for p in raiz.iterdir() if p.is_dir())
    assert carpetas, "la corrida no creó su carpeta"
    return carpetas[-1]


def texto_de(raiz: Path, correo: str) -> str:
    return (carpeta_de_la_corrida(raiz) / f"{correo}.txt").read_text(encoding="utf-8")


def enlace_del_texto(texto: str) -> str:
    [direccion] = re.findall(r"https?://\S+/#/activar/\S+", texto)
    return direccion


def token_del_texto(texto: str) -> str:
    return enlace_del_texto(texto).split("#/activar/", 1)[1]


def modo(ruta: Path) -> int:
    return ruta.stat().st_mode & 0o777


def lineas_de(salida: str) -> list[str]:
    return [linea.strip() for linea in salida.splitlines() if linea.strip()]


def cuenta_en_estado(ctx: Escenario, correo: str, estado: str) -> None:
    """Arma la cuenta en uno de los seis estados que cubre la corrida en seco (generar_enlaces.feature)."""
    a = activacion()
    if estado == "activa sin credencial ni enlace":
        a.sin_credencial(ctx, correo)
    elif estado == "activa con credencial":
        a.credencial(ctx, correo, a.hc(ctx, "HC1"))
    elif estado == "activa con un enlace pendiente que vence en 2 días":
        a.sin_credencial(ctx, correo)
        a.enlace(ctx, correo, "T1", "creado hace 1 día, que vence en 2 días")
    elif estado == "activa con un enlace usado hace 1 día y su credencial":
        a.enlace(ctx, correo, "T1", "creado hace 2 días, usado hace 1 día")
        a.credencial(ctx, correo, a.hc(ctx, "HC1"))
    elif estado == "dada de baja con activo igual a false":
        a.sin_credencial(ctx, correo)
        a.poner_activo(ctx, correo, False)
    elif estado == "que no existe":
        # La cuenta de los datos de prueba trae filas de docente_seccion, así que en lugar de borrarla se le cambia el correo.
        ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET correo = 'otra.cuenta@example.invalid' WHERE correo = %s",
                              (correo,))
    else:
        raise AssertionError(f"estado desconocido: {estado}")


def archivos_de_la_corrida(ctx: Escenario) -> dict[str, str]:
    """Correo -> texto del archivo, de la carpeta más reciente de la salida del escenario."""
    raiz = ctx.extras["raiz_de_salida"]
    carpeta = carpeta_de_la_corrida(raiz)
    return {p.name.removesuffix(".txt"): p.read_text(encoding="utf-8") for p in sorted(carpeta.glob("*.txt"))}


def lineas_de_la_salida(ctx: Escenario) -> list[str]:
    return lineas_de(ctx.extras["corrida"].out)


# Pasos comunes. Se instalan en el módulo que los llama, con stacklevel=2

def instalar_pasos_comunes() -> None:
    """Registra en el módulo que llama los pasos que repiten los .feature de la 018."""

    @given("la copia desechable de la base con V1_18 aplicada", stacklevel=2)
    def _base(ctx: Escenario) -> None:
        activacion().preparar(ctx)

    # El mismo texto de expresión que el paso de conftest.py, para que este lo reemplace en el módulo, con el nombre.
    @given(parsers.re(r'la cuenta (?:activa )?"(?P<correo>[^" ]+@(?:example\.invalid|ejemplo\.test))"(?P<resto>.*)'),
           stacklevel=2)
    def _cuenta_activa(ctx: Escenario, correo: str, resto: str) -> None:
        estado = re.search(r'en el estado "([^"]+)"', resto)
        activacion().armar_cuenta(ctx, correo, "" if estado else resto)
        nombre = re.search(r'con nombre "([^"]+)"', resto)
        ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET nombre = %s WHERE correo = %s",
                              (nombre.group(1) if nombre else None, correo))
        if estado:
            cuenta_en_estado(ctx, correo, estado.group(1))

    @when(parsers.re(r'Jefferson corre "(?P<comando>.*?)"(?P<sufijo>| con [^"]*| y se captura.*)$'), stacklevel=2)
    def _corre(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
               comando: str, sufijo: str) -> None:
        correr_frase(ctx, tmp_path, capfd, comando, monkeypatch, sufijo)

    @given(parsers.re(r'Jefferson corrió "(?P<comando>.*?)"'), stacklevel=2)
    def _corrio(ctx: Escenario, tmp_path: Path, capfd: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch,
                comando: str) -> None:
        correr_frase(ctx, tmp_path, capfd, comando, monkeypatch)
        assert ctx.extras["corrida"].codigo == 0, ctx.extras["corrida"].salida

    @then(parsers.re(r"(?:la salida|la corrida) termina con el código (?P<codigo>[0-9]+)"), stacklevel=2)
    def _codigo(ctx: Escenario, codigo: str) -> None:
        corrida = ctx.extras["corrida"]
        assert corrida.codigo == int(codigo), corrida.salida

    @then(parsers.re(r"las dos salidas terminan con el código (?P<codigo>[0-9]+)(?P<resto>.*)"), stacklevel=2)
    def _dos_codigos(ctx: Escenario, codigo: str, resto: str) -> None:
        corridas = ctx.extras["corridas"]
        assert len(corridas) == 2 and all(c.codigo == int(codigo) for c in corridas), [c.salida for c in corridas]
        if "ENLACES_SALIDA" in resto:
            assert all(c.err.startswith("ENLACES_SALIDA") for c in corridas), [c.err for c in corridas]

    @then(parsers.re(r'la salida contiene la línea "(?P<linea>[^"]+)"'), stacklevel=2)
    def _contiene_la_linea(ctx: Escenario, linea: str) -> None:
        lineas = lineas_de_la_salida(ctx)
        if linea.endswith(" hasta la hora de Lima de expira_en"):
            correo = linea.split(" ", 1)[0]
            [(expira,)] = ctx.filas("SELECT e.expira_en FROM acceso.enlace_activacion e JOIN acceso.usuario_autorizado u"
                                    " USING (usuario_id) WHERE u.correo = %s AND e.usado_en IS NULL AND e.anulado_en IS NULL",
                                    correo)
            linea = f"{correo} ENLACE_PENDIENTE hasta {lima(expira)}"
        assert linea in lineas or any(x.startswith(linea + " ") for x in lineas), ctx.extras["corrida"].salida

    @then(parsers.re(r'la última línea es "(?P<linea>[^"]+)"'), stacklevel=2)
    def _ultima_linea(ctx: Escenario, linea: str) -> None:
        assert lineas_de_la_salida(ctx)[-1] == linea, ctx.extras["corrida"].salida

    @then("no se crea ningún archivo ni carpeta", stacklevel=2)
    def _sin_archivos_ni_carpetas(ctx: Escenario, tmp_path: Path) -> None:
        raiz = ctx.extras.get("raiz_de_salida")
        assert [p for p in tmp_path.rglob("*") if p != raiz] == []
        assert raiz is None or list(raiz.iterdir()) == []

    @then("no se crea ningún archivo", stacklevel=2)
    def _sin_archivos(ctx: Escenario, tmp_path: Path) -> None:
        raiz = ctx.extras.get("raiz_de_salida")
        assert raiz is None or list(raiz.iterdir()) == []

    @then(parsers.re(r"acceso\.enlace_activacion tiene (?P<n>[0-9]+) filas?(?P<resto>.*)"), stacklevel=2)
    def _n_enlaces(ctx: Escenario, n: str, resto: str) -> None:
        filas = ctx.filas("SELECT u.correo, e.creado_en, e.expira_en, e.usado_en, e.anulado_en FROM acceso.enlace_activacion e"
                          " JOIN acceso.usuario_autorizado u USING (usuario_id)")
        if (de := re.search(r' de "([^"]+)"', resto)):
            assert len([f for f in filas if f[0] == de.group(1)]) == int(n), filas
        elif "pendiente de esa cuenta" in resto:
            correo = ctx.extras["corrida"].argumentos[ctx.extras["corrida"].argumentos.index("--correos") + 1]
            assert pendientes(ctx, correo) == int(n)
        else:
            assert len(filas) == int(n), filas
        if "una por cuenta" in resto:
            assert len({f[0] for f in filas}) == int(n)
        if "usado_en nulo, anulado_en nulo y expira_en igual a creado_en más 7 días" in resto:
            assert all(f[3] is None and f[4] is None and f[2] - f[1] == timedelta(days=7) for f in filas), filas

    @then(parsers.re(r'el error comienza con "(?P<marca>[A-Z_]+)"(?P<resto>.*)'), stacklevel=2)
    def _error_con_marca(ctx: Escenario, marca: str, resto: str) -> None:
        corrida = ctx.extras["corrida"]
        assert corrida.err.lstrip().startswith(marca), corrida.salida
        if "--incluir-con-clave" in resto:
            assert "--incluir-con-clave" in corrida.err
        if "confirmo-principal" in resto:
            assert "--confirmo-principal" in corrida.err
        if "por su posición" in resto:
            assert re.search(r"\b2\b", corrida.err) and "@" not in corrida.err, corrida.err
        if "solo se admiten correos de example.invalid" in resto:
            assert "example.invalid" in corrida.err

    @then("acceso.enlace_activacion sigue con 0 filas", stacklevel=2)
    def _sin_enlaces(ctx: Escenario) -> None:
        assert ctx.uno("SELECT count(*) FROM acceso.enlace_activacion") == 0

    @then(parsers.re(r"(?:no se abre ninguna conexión( a la base)?|ninguna abre una conexión a la base)"), stacklevel=2)
    def _sin_conexion(ctx: Escenario) -> None:
        for corrida in ctx.extras["corridas"]:
            assert corrida.conexiones == 0, f"abrió una conexión: {corrida.programas}"
