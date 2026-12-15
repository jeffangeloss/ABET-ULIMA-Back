"""Configuración, arranque y conexión de la API, que comparten app/main.py y las rutas.

Este módulo existe aparte de app/main.py para que app/sesion.py y app/rutas/ lean la conexión y
los ajustes sin importar la aplicación, que app/main.py crea al importarse. La descripción de cada
variable de entorno está en el docstring de app/main.py.
"""

from __future__ import annotations

import logging
import os
import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from typing import Any

import psycopg
from fastapi import Request
from fastapi.responses import JSONResponse
from psycopg.conninfo import conninfo_to_dict

from abet_carga.carga import Configuracion, ConfiguracionInvalida

REGISTRO = logging.getLogger("abet.api")
PERIODO = re.compile(r"[0-9]{4}-[0-2]")
# El 422 de un periodo con otra forma que AAAA-C en las rutas 4 y 12 (BR-PERIODO-04 y BR-RESULTADOS-01, propuesta).
PERIODO_MAL_FORMADO = "El periodo no tiene la forma AAAA-C."
# Código de asignatura de 4 o 6 cifras, como ck_asignatura_codigo, y el 422 de la ruta 20 (BR-RESULTADOS-12, propuesta).
ASIGNATURA = re.compile(r"[0-9]{4}(?:[0-9]{2})?")
ASIGNATURA_MAL_FORMADA = "La asignatura no tiene la forma de un código de 4 o 6 cifras."
# Spec 024 (FR-225, AD-394). El SO llega como texto y se valida a mano, porque un `so: int` daría el 422 genérico de FastAPI antes del
# 403, y ck_so_numero admite de 1 a 20. fullmatch con «[1-9]|1[0-9]|20» no acepta ceros a la izquierda, signos ni espacios.
SO = re.compile(r"[1-9]|1[0-9]|20")
SO_MAL_FORMADO = "El SO debe ser un número entero de 1 a 20."
LARGO_MINIMO_DEL_SECRETO = 32
FORMA_INESPERADA = "La petición no tiene la forma esperada."
ERROR_INTERNO = "Ocurrió un error interno. Intente de nuevo."
_HOSTS_LOCALES = frozenset({"localhost", "127.0.0.1", "::1"})

_PERIODO_EXISTE = "SELECT 1 FROM abet.periodo WHERE codigo = %s"
_REGLAS_EXISTEN = "SELECT 1 FROM abet.conjunto_reglas WHERE version = %s"
# BR-PERIODO-06 (spec 008). Cada carrera con plan de medición, en cualquier periodo, como Q19, sin el conjunto de
# CONJUNTO_REGLAS. Q19 busca la carrera sin ningún conjunto y esta consulta, la que no tiene esa versión.
_CARRERAS_SIN_REGLAS = """
SELECT DISTINCT c.codigo
FROM abet.plan_medicion pm
JOIN abet.carrera c ON c.carrera_id = pm.carrera_id
WHERE NOT EXISTS (SELECT 1 FROM abet.conjunto_reglas cr WHERE cr.carrera_id = pm.carrera_id AND cr.version = %s)
ORDER BY c.codigo
"""
_ROL = """
SELECT rolsuper OR rolcreaterole OR rolcreatedb OR rolbypassrls OR rolreplication
FROM pg_roles WHERE rolname = current_user
"""
_ENTORNOS_DE_VERCEL = frozenset({"production", "preview", "development"})
_ENTORNOS_CON_MARCA = frozenset({"production", "preview"})
# La marca de db/plataforma/neon/marcar_entorno.sql es el comentario de la base, que solo su dueño puede cambiar y que
# el rol de la aplicación lee del catálogo.
_MARCA = "SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = current_database()"
_PREFIJO_DE_LA_MARCA = "abet.entorno="


class ConfiguracionDeLaApi(RuntimeError):
    """El despliegue no trae lo que la API necesita para arrancar."""


@dataclass(frozen=True)
class Ajustes:
    """Configuración de la API, que sale del entorno y nunca de la petición.

    La representación omite DATABASE_URL, que en Neon trae la contraseña del rol, y SESION_SECRETO,
    para que una traza o un registro no los repita.
    """

    database_url: str = field(repr=False)
    sesion_secreto: str = field(repr=False)
    periodo_vigente: str
    carga: Configuracion
    cookie_segura: bool = True
    entorno_vercel: str | None = None
    # Spec 017, FR-041. Con True, la ruta 16 exige al menos una categoría en la causa y en la acción de cada PI.
    exigir_clasificacion: bool = False

    @classmethod
    def desde_entorno(cls, entorno: Mapping[str, str] | None = None) -> Ajustes:
        """Lee la configuración de os.environ, o del entorno que llega, y se niega a seguir si falta algo."""
        entorno = os.environ if entorno is None else entorno
        valores = {}
        for variable in ("DATABASE_URL", "SESION_SECRETO", "PERIODO_VIGENTE"):
            valores[variable] = entorno.get(variable, "").strip()
            if not valores[variable]:
                raise ConfiguracionDeLaApi(f"Falta {variable}.")
        if len(valores["SESION_SECRETO"]) < LARGO_MINIMO_DEL_SECRETO:
            raise ConfiguracionDeLaApi(f"SESION_SECRETO necesita al menos {LARGO_MINIMO_DEL_SECRETO} caracteres.")
        if not PERIODO.fullmatch(valores["PERIODO_VIGENTE"]):
            raise ConfiguracionDeLaApi("PERIODO_VIGENTE no tiene la forma AAAA-C.")
        try:
            carga = Configuracion.desde_entorno(entorno)
        except ConfiguracionInvalida as error:
            raise ConfiguracionDeLaApi(str(error)) from None
        sin_secure = entorno.get("ABET_COOKIE_SIN_SECURE", "").strip() == "1"
        if sin_secure and (entorno.get("VERCEL") or not _base_local(valores["DATABASE_URL"])):
            raise ConfiguracionDeLaApi("ABET_COOKIE_SIN_SECURE solo se admite con una base local y fuera de Vercel.")
        entorno_vercel = entorno.get("VERCEL_ENV", "").strip() or None
        if entorno_vercel is not None and entorno_vercel not in _ENTORNOS_DE_VERCEL:
            raise ConfiguracionDeLaApi(f"VERCEL_ENV {entorno_vercel} no es production, preview ni development.")
        if entorno.get("VERCEL") and entorno_vercel is None:
            raise ConfiguracionDeLaApi("En Vercel falta VERCEL_ENV, que dice si el despliegue es de production o de preview.")
        exigir = entorno.get("EXIGIR_CLASIFICACION", "").strip()
        if exigir not in ("", "0", "1"):
            raise ConfiguracionDeLaApi("EXIGIR_CLASIFICACION vale 0 o 1, y vacía equivale a 0.")
        return cls(
            database_url=valores["DATABASE_URL"],
            sesion_secreto=valores["SESION_SECRETO"],
            periodo_vigente=valores["PERIODO_VIGENTE"],
            carga=carga,
            cookie_segura=not sin_secure,
            entorno_vercel=entorno_vercel,
            exigir_clasificacion=exigir == "1",
        )


def _base_local(database_url: str) -> bool:
    try:
        host = conninfo_to_dict(database_url).get("host") or ""
    except psycopg.ProgrammingError:
        return False
    hosts = [parte.strip() for parte in str(host).split(",")]
    return all(parte.startswith("/") or parte in _HOSTS_LOCALES for parte in hosts)


def conectar(ajustes: Ajustes) -> psycopg.Connection[Any]:
    """Conexión con confirmación automática y sin sentencias preparadas, que el agrupador de Neon no admite."""
    return psycopg.connect(ajustes.database_url, autocommit=True, prepare_threshold=None)


def comprobar_base(ajustes: Ajustes) -> None:
    """Comprueba el rol de la conexión, la marca de entorno en Vercel, el periodo y las reglas de cada carrera con plan,
    o detiene el arranque."""
    try:
        conexion = conectar(ajustes)
    except psycopg.OperationalError:
        # El mensaje de libpq puede repetir el servidor o el usuario, así que no se repite.
        raise ConfiguracionDeLaApi("No se pudo conectar con la base de DATABASE_URL.") from None
    with conexion:
        administra = conexion.execute(_ROL).fetchone()
        if administra is None or administra[0]:
            raise ConfiguracionDeLaApi(
                "DATABASE_URL entra con un rol de administración, y la API necesita el rol de la aplicación.")
        if ajustes.entorno_vercel in _ENTORNOS_CON_MARCA:
            fila = conexion.execute(_MARCA).fetchone()
            comentario = fila[0] if fila else None
            marca = (comentario.removeprefix(_PREFIJO_DE_LA_MARCA)
                     if comentario and comentario.startswith(_PREFIJO_DE_LA_MARCA) else None)
            if marca != ajustes.entorno_vercel:
                raise ConfiguracionDeLaApi(
                    f"La base de DATABASE_URL está marcada para {marca or 'ningún entorno'} y el despliegue es de "
                    f"{ajustes.entorno_vercel}. Revise DATABASE_URL o marque la rama con "
                    "db/plataforma/neon/marcar_entorno.sql.")
        if conexion.execute(_PERIODO_EXISTE, (ajustes.periodo_vigente,)).fetchone() is None:
            raise ConfiguracionDeLaApi(f"PERIODO_VIGENTE {ajustes.periodo_vigente} no existe en abet.periodo")
        _comprobar_reglas(conexion, ajustes.carga.conjunto_reglas)


def _comprobar_reglas(conexion: psycopg.Connection[Any], version: str) -> None:
    """Exige la versión de CONJUNTO_REGLAS para cada carrera con plan de medición (BR-PERIODO-06, spec 008, T033).

    El mensaje nombra cada carrera que no la tiene y no dice «Ambiental». Sin ningún plan de medición en la base, la
    versión debe existir al menos para una carrera, como antes de la spec 008.
    """
    faltan = [fila[0] for fila in conexion.execute(_CARRERAS_SIN_REGLAS, (version,)).fetchall()]
    if len(faltan) == 1:
        raise ConfiguracionDeLaApi(f"CONJUNTO_REGLAS {version} no existe para la carrera {faltan[0]}.")
    if faltan:
        raise ConfiguracionDeLaApi(f"CONJUNTO_REGLAS {version} no existe para las carreras {', '.join(faltan)}.")
    if conexion.execute(_REGLAS_EXISTEN, (version,)).fetchone() is None:
        raise ConfiguracionDeLaApi(f"CONJUNTO_REGLAS {version} no existe en abet.conjunto_reglas.")


def ajustes_de(request: Request) -> Ajustes:
    """Ajustes con que arrancó la aplicación."""
    return request.app.state.ajustes  # type: ignore[no-any-return]


def conexion(request: Request) -> Iterator[psycopg.Connection[Any]]:
    """Conexión de la petición, que se cierra al responder."""
    with conectar(ajustes_de(request)) as abierta:
        yield abierta


def error(codigo: int, mensaje: str) -> JSONResponse:
    """Respuesta de error del contrato, con un solo campo detail."""
    return JSONResponse({"detail": mensaje}, status_code=codigo)


def registrar_falla(evento: str, falla: BaseException) -> None:
    """Deja en el registro el tipo de la falla y, de PostgreSQL, solo el SQLSTATE y la restricción."""
    partes = [f"evento={evento}", f"tipo={type(falla).__name__}"]
    if isinstance(falla, psycopg.Error):
        partes += [f"sqlstate={falla.sqlstate}", f"restriccion={falla.diag.constraint_name}"]
    REGISTRO.error(" ".join(partes))
