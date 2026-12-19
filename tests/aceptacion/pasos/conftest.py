"""Arnés común de los pasos de aceptación en español (T050 a T052 de specs/001-mvp-carga-r17/tasks.md).

Los .feature de specs/001-mvp-carga-r17/aceptacion/ se ejecutan con pytest-bdd 9. Este archivo reúne
lo que repiten sus Antecedentes y sus escenarios.

- Las bases. Cada módulo de pasos arma una plantilla por variante (los datos de 2026-2, esos datos con
  los de varias secciones, y esos datos con la guardia de Neon) en el clúster desechable de
  tests/conftest.py, y cada escenario trabaja en una copia propia que se borra al terminar. Ninguna
  prueba alcanza el clúster de la Mac, porque la fixture cluster_postgres y tests/base_desechable.py
  mantienen sus guardias.
- La API. El TestClient de FastAPI se conecta con el rol de la aplicación, como en Neon, y la revisión
  de lo escrito usa la conexión del dueño de la base. Las contraseñas y SESION_SECRETO se generan al
  vuelo en tests/api_de_prueba.py y no se escriben en ningún archivo.
- Los pasos. Cada «Entonces» se comprueba con una consulta a la base, con la respuesta de la API o con
  el archivo descargado, nunca con un doble del sistema bajo prueba. Los pasos que solo usa un .feature
  viven en su propio módulo, y los que repiten varios viven aquí.
- El estado de un escenario vive en la fixture ctx (clase Escenario), que guarda la respuesta, el
  conteo previo de las tablas de la carga, el archivo en uso y la carga a la que se refiere «esa carga».
- La spec 006. La variante «programacion» parte sin los datos de 2026-2 y recibe en su plantilla la base de
  partida de tests/cargas_de_prueba.base_de_partida_006(). El guion de la programación docente corre como
  proceso aparte con las variables de libpq de la copia del escenario, y su archivo se arma en tmp_path.
- Las etiquetas. Los escenarios del corte 2 corren desde T087, salvo los de US-20 (@US-20), que se omiten
  con su razón, porque el código de acceso por correo espera a T018, el dominio y la cuenta de Resend de
  Jefferson (T083 y T086).
- La spec 008 (T013 de su tasks.md). Las migraciones llegan hasta V1_15, el rol admite el guion bajo, las listas de
  «no ganan ninguna fila» admiten tablas de acceso, las consultas de control admiten rangos como «Q01 a Q14 y Q18
  a Q21», la base desechable de la spec 008 nombra cada pieza que le falta con su tarea, y cada escenario
  @playwright registra su prueba de e2e/ del Front con registrar_playwright().
- La spec 009 (T014 de su tasks.md). Los Antecedentes de resumen_del_curso.feature piden la variante «resumen_curso»
  (Química con su plan y el plan de 450010), y publicar_seccion_de_quimica() publica la carga de una sección de 5643
  en 2026-1 con «los niveles [a, b, c, d]» y, si el escenario lo pide, un alumno sin evidencia.
- La spec 005 (T012 de su tasks.md). Los Antecedentes de sus cuatro .feature piden V1_15, que la base desechable
  comprueba por sus cuatro tablas, y REGLAS_DE_COPIA suma «con la columna X.Y vacía en las filas N y M» y su forma
  de tres filas, «en las filas N, M y P».

- La spec 010 (T014 de su tasks.md). Los Antecedentes de sus cuatro .feature piden V1_16 y los nombres inventados de las
  semillas, que el arnés comprueba nombrando cada pieza que falta con su tarea, y el archivo base de la programación
  suma la columna nombre con los de «Profesor Inventado Cuatrocientos Diez» y «Cuatrocientos Once».

Los exports modificados se arman en memoria con scripts/generar_exports_inventados.py y nunca se
versionan.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import json
import re
import secrets
import subprocess
import sys
import zipfile
from collections.abc import Iterator
from contextlib import ExitStack
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import ModuleType
from typing import Any

import psycopg
import pytest
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict, make_conninfo
from pytest_bdd import given, parsers, then, when
from openpyxl import load_workbook
from pytest_bdd.scenario import scenario_wrapper_template_registry

from abet_carga.carga import Configuracion

RAIZ = Path(__file__).resolve().parents[3]
CONTROLES = RAIZ / "db" / "plataforma" / "neon" / "controles_neon.sql"
GUARDIA_SQL = "db/plataforma/neon/guardia_datos_inventados.sql"
VARIAS_SQL = RAIZ / "db" / "datos" / "varias_secciones_2026_2_inventado.sql"
MIGRACIONES = RAIZ / "db" / "migration"
# Spec 008. Guiones de datos de la base desechable de Química General, que llegan con T022 a T024.
ALCANCE_AMB_SQL = RAIZ / "db" / "datos" / "alcance_coordinacion_ambiental.sql"
QUIMICA_SQL = RAIZ / "db" / "datos" / "quimica_2026_1_inventado.sql"
PLAN_QUIMICA_SQL = RAIZ / "db" / "datos" / "plan_quimica_2026_1.sql"
DESCRIPCION_DE_PRUEBA = "Texto de prueba del Portafolio 3"
# Tablas de abet que escriben los guiones de datos de la spec 008 (vigencia, plan y secciones), que Escenario.conteos()
# suma a las de la carga para las listas de «no ganan ninguna fila».
DE_LOS_GUIONES_008 = ("catalogo_vigencia", "plan_medicion", "seccion")
# Tablas de V1_15 del análisis por indicador (spec 005, T032), que Escenario.conteos() suma cuando la base las tiene.
DE_LA_MEJORA_005 = ("mejora_borrador", "mejora_borrador_pi", "mejora_declaracion", "mejora_declaracion_pi")
ASIGNATURA = "450002"
# Campos que un error del corte 2 suma a detail (contrato, sección 3.1).
CAMPOS_EXTRA_DE_UN_ERROR = frozenset({"requiere_confirmacion", "carga_publicada"})
RAZON_US_20 = ("Escenario de US-20 (corte 2), pendiente de T018, el dominio y la cuenta de Resend de Jefferson,"
               " y de T083 y T086.")


def _modulo_de_pruebas(nombre: str) -> ModuleType:
    """Módulo de tests/ cargado por su ruta, porque tests/ no es un paquete."""
    if nombre not in sys.modules:
        especificacion = importlib.util.spec_from_file_location(nombre, RAIZ / "tests" / f"{nombre}.py")
        assert especificacion is not None and especificacion.loader is not None
        modulo = importlib.util.module_from_spec(especificacion)
        sys.modules[nombre] = modulo
        especificacion.loader.exec_module(modulo)
    return sys.modules[nombre]


A = _modulo_de_pruebas("api_de_prueba")
C = _modulo_de_pruebas("cargas_de_prueba")
E = _modulo_de_pruebas("activacion_de_prueba")


# Omisión de los escenarios de US-20, los únicos del corte 2 que esperan a Jefferson

def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    for item in items:
        if "tests/aceptacion/pasos" in item.nodeid and item.get_closest_marker("US-20") is not None:
            item.add_marker(pytest.mark.skip(reason=RAZON_US_20))


# Resumen de los pasos que no comprueban todo en el Back

PROPIEDADES_A_LA_VISTA = ("criterio_relajado", "delegado_a_playwright", "delegado_a_preflight", "delegado_a_vitest",
                          "sin_casos", "valor_buscado")


def pytest_terminal_summary(terminalreporter: Any) -> None:
    """Lista, al final del informe, los escenarios con un criterio relajado, delegado al Front o sin casos.

    Esas marcas viven en las propiedades de cada prueba y el informe normal no las muestra, así que este resumen
    impide que un escenario aprobado esconda que su «Entonces» se comprobó de otro modo o en otra suite.
    """
    lineas = []
    for reportes in terminalreporter.stats.values():
        for reporte in reportes:
            if getattr(reporte, "when", None) != "call":
                continue
            for nombre, valor in getattr(reporte, "user_properties", ()):
                if nombre in PROPIEDADES_A_LA_VISTA:
                    lineas.append(f"{nombre}  {reporte.nodeid}  {valor}")
    if lineas:
        terminalreporter.section("pasos de aceptación con criterio relajado, delegado o sin casos")
        for linea in sorted(set(lineas)):
            terminalreporter.line(linea)


# Bases de los escenarios

VARIANTES = {
    "periodo": {},
    "varias": {"despues": (VARIAS_SQL,)},
    "guardia": {"guardia": True},
    # Spec 006. Sin los datos de 2026-2, con el rol de la aplicación para GET /api/secciones, y con la base de
    # partida que siembra tests/cargas_de_prueba.base_de_partida_006() en la plantilla (FR-012).
    "programacion": {"datos_2026_2": False},
    # Spec 008. Los datos de 2026-2 con la siembra de Química en SIEMBRAS, y la base de partida del catálogo de
    # Industrial, que aplica las migraciones hasta V1_11 y deja V1_12 a su escenario.
    "quimica": {},
    "quimica_plan": {},
    "catalogo_industrial": {"hasta": (1, 11)},
    # Corrección del 2026-11-23 a T027. El alcance de Ambiental y el plan de 5643 en 2026-1, sin las secciones de
    # Química, para el escenario de la programación de capacitacion_en_develop.feature.
    "quimica_plan_sin_secciones": {},
    # Spec 007, etapa B, construida en T038 de la spec 008. Los datos de 2026-2 con el plan de 450010 en 2026-2.
    "avance": {},
    # Spec 009. Química con el plan de 5643 en 2026-1 y, en 2026-2, el plan de 450002 y el de 450010, para el resumen del
    # curso y la lista de cursos de la coordinación.
    "resumen_curso": {},
    # Spec 016. Los datos de 2026-2 con 450004 sección 410 y su plan (PI 6.2), direccion.amb con alcance de la carrera AMB
    # y fila de docente en esa sección, y coord.450010 con alcance solo de 450010 (tests/cargas_de_prueba.base_de_direccion).
    "doble_rol": {},
    # Spec 017. Los datos de 2026-2 con las migraciones hasta V1_16, la base de partida de V1_17 (US-143).
    "antes_de_v1_17": {"hasta": (1, 16)},
    # Spec 018. Los datos de 2026-2 con las migraciones hasta V1_17, la base de partida de V1_18 (US-173).
    "antes_de_v1_18": {"hasta": (1, 17)},
    "antes_de_v1_18_sin_rol": {"hasta": (1, 17), "rol_app": False},
    # --- Spec 022 (T320, base). Los datos de 2026-2 con las migraciones hasta V1_18, la base de partida de V1_19 (US-262). ---
    "antes_de_v1_19": {"hasta": (1, 18)},
    # Enmienda del 2026-12-11 (K1). La base de partida de V1_19_1, que suma las listas de categorías del análisis del curso.
    "antes_de_v1_19_1": {"hasta": (1, 19)},
    # --- fin del bloque de la spec 022 (base) ---
    # Spec 023. Los datos de 2026-2 con las migraciones hasta V1_18, la base «en V1_18» de los escenarios de V1_20 (US-296 y
    # US-297). El paso «se aplican las migraciones pendientes hasta V1_20» aplica después, en orden, V1_19 de la spec 022 y
    # V1_20, como Flyway en una rama de Neon en V1_18, así que V1_20 nunca corre sobre una base sin V1_19 (AD-368).
    "antes_de_v1_20": {"hasta": (1, 18)},
    # Enmienda J-192 de la spec 022. Los datos de 2026-2 con las migraciones hasta V1_20, la base de partida de V1_21, para
    # el escenario que comprueba que V1_21 se detiene ante un curso con dos coordinaciones.
    "antes_de_v1_21": {"hasta": (1, 20)},
}


def correr_guion(conexion: psycopg.Connection, guion: Path, variables: dict[str, str],
                 entorno: dict[str, str] | None = None) -> None:
    """Guion de db/ corrido con psql sobre la base de la conexión, con sus variables -v y, si las pide por \\getenv,
    las de entorno, siempre en el clúster desechable que exige tests/base_desechable.py."""
    base_desechable = _modulo_de_pruebas("base_desechable")
    completo = {**base_desechable._entorno(), **(entorno or {})}
    argumentos = [f"{clave}={valor}" for clave, valor in variables.items()]
    corrida = subprocess.run(
        [completo.get("PSQL", "psql"), "-X", "-q", "-v", "ON_ERROR_STOP=1",
         *[parte for argumento in argumentos for parte in ("-v", argumento)],
         "-d", conexion.info.dbname, "-f", str(guion)],
        env=completo, capture_output=True, text=True, check=False)
    assert corrida.returncode == 0, f"{guion.name}: {corrida.stderr.strip() or corrida.stdout.strip()}"


def sembrar_quimica(conexion: psycopg.Connection) -> None:
    """Alcance de Ambiental (T023) antes que la siembra inventada de Química (T024), para que solo las coordinaciones
    de hoy reciban la carrera AMB, como en el orden de FR-020 de la spec 008."""
    correr_guion(conexion, ALCANCE_AMB_SQL, {"aplicar": "1"})
    correr_guion(conexion, QUIMICA_SQL, {})


def sembrar_quimica_con_plan(conexion: psycopg.Connection) -> None:
    """sembrar_quimica() y el plan de 5643 en 2026-1 con el guion de T022 (FR-006), con el PI 6.1 y la descripción de
    prueba, que llega por \\getenv como en Neon y no por un argumento."""
    sembrar_quimica(conexion)
    correr_guion(conexion, PLAN_QUIMICA_SQL, {"aplicar": "1", "pi": "6.1"},
                 {"DESCRIPCION_INSTRUMENTO": DESCRIPCION_DE_PRUEBA})


def sembrar_plan_sin_secciones(conexion: psycopg.Connection) -> None:
    """Alcance de Ambiental y plan de 5643 en 2026-1 con el PI 6.1, sin quimica_2026_1_inventado.sql, así la
    programación de la siembra trae las secciones de Química (capacitacion_en_develop.feature, US-86)."""
    correr_guion(conexion, ALCANCE_AMB_SQL, {"aplicar": "1"})
    correr_guion(conexion, PLAN_QUIMICA_SQL, {"aplicar": "1", "pi": "6.1"},
                 {"DESCRIPCION_INSTRUMENTO": DESCRIPCION_DE_PRUEBA})


def sembrar_resumen_curso(conexion: psycopg.Connection) -> None:
    """Química con el plan de 5643 en 2026-1 (sembrar_quimica_con_plan) y el plan de 450010 en 2026-2, con su sección 410,
    como en la variante del avance, para US-91 y US-93 de la spec 009."""
    sembrar_quimica_con_plan(conexion)
    C.base_del_avance_007(conexion)
    # La lista de cursos sale de las secciones que la cuenta alcanza, así que 450010 trae una sección en 2026-2.
    C.seccion(conexion, "450010", "410")


# Siembra en Python de una variante, que corre una sola vez sobre su plantilla con la conexión del dueño.
SIEMBRAS = {"programacion": C.base_de_partida_006, "quimica": sembrar_quimica, "quimica_plan": sembrar_quimica_con_plan,
            "quimica_plan_sin_secciones": sembrar_plan_sin_secciones, "avance": C.base_del_avance_007,
            "resumen_curso": sembrar_resumen_curso, "doble_rol": C.base_de_direccion}


class Plantillas:
    """Plantillas de base de la sesión, una por variante, que cada escenario copia con CREATE DATABASE."""

    def __init__(self, base_desechable: ModuleType, pila: ExitStack) -> None:
        self.base_desechable, self.pila, self.creadas = base_desechable, pila, {}

    def de(self, variante: str) -> Any:
        if variante not in self.creadas:
            plantilla = self.pila.enter_context(self.base_desechable.abierta(**VARIANTES[variante]))
            if variante in SIEMBRAS:
                # La conexión se cierra antes de copiar, porque CREATE DATABASE ... TEMPLATE exige la plantilla sin
                # conexiones.
                with psycopg.connect(plantilla.conexion, autocommit=True) as conexion:
                    SIEMBRAS[variante](conexion)
            self.creadas[variante] = plantilla
        return self.creadas[variante]

    def copia(self, variante: str, pila: ExitStack) -> Any:
        """Copia propia de la plantilla, con el rol de la aplicación de la plantilla, que la pila borra al cerrarse."""
        plantilla = self.de(variante)
        nombre = f"{plantilla.nombre}_{secrets.token_hex(3)}"
        with psycopg.connect(make_conninfo(plantilla.conexion, dbname="postgres"), autocommit=True) as servidor:
            servidor.execute(sql.SQL("CREATE DATABASE {} TEMPLATE {}").format(sql.Identifier(nombre),
                                                                              sql.Identifier(plantilla.nombre)))
        copia = self.base_desechable.BaseDesechable(nombre, make_conninfo(plantilla.conexion, dbname=nombre),
                                                    None, None)
        pila.callback(self.base_desechable.borrar, copia)
        return replace(copia, rol_app=plantilla.rol_app)


@pytest.fixture(scope="module")
def plantillas(base_desechable: ModuleType) -> Iterator[Plantillas]:
    """Plantillas de base de un módulo de pasos, que se borran al terminarlo.

    El alcance es el módulo y no la sesión, como el de la plantilla de tests/api_de_prueba.py, porque
    tests/test_base_desechable.py exige que no quede ninguna base abet_demo_ viva mientras corre.
    """
    with ExitStack() as pila:
        yield Plantillas(base_desechable, pila)


# Estado de un escenario

@dataclass
class Escenario:
    """Estado compartido por los pasos de un escenario, con su base, su API y lo que va pasando."""

    plantillas: Plantillas
    request: pytest.FixtureRequest
    generador: ModuleType
    pila: ExitStack = field(default_factory=ExitStack)
    api: Any = None
    profesor: str | None = None
    sesiones: dict[str, Any] = field(default_factory=dict)
    respuesta: Any = None
    antes: dict[str, int] = field(default_factory=dict)
    archivo: tuple[bytes, str] | None = None
    ultimo: tuple[bytes, str] | None = None
    carga_id: int | None = None
    carga_previa: int | None = None
    directa: psycopg.Connection | None = None
    error_directo: psycopg.Error | None = None
    extras: dict[str, Any] = field(default_factory=dict)

    # Base y API

    def crear_base(self, variante: str) -> None:
        base = self.plantillas.copia(variante, self.pila)
        dueno = self.pila.enter_context(psycopg.connect(base.conexion, autocommit=True))
        self.api = A.Api(base=base, dueno=dueno, ajustes=A.ajustes_de(base), pila=self.pila)

    def configurar_api(self, periodo: str, reglas: str, guardia: str) -> None:
        carga = Configuracion.desde_entorno({"CONJUNTO_REGLAS": reglas, "GUARDIA_DATOS_INVENTADOS": guardia})
        self.api.ajustes = replace(A.ajustes_de(self.api.base), periodo_vigente=periodo, carga=carga)

    def reiniciar_api(self, **cambios: Any) -> None:
        """Arranca la API otra vez con otros ajustes y vuelve a iniciar la sesión de quien ya la tenía."""
        self.api.ajustes = replace(self.api.ajustes, **cambios)
        quienes = list(self.sesiones)
        self.sesiones.clear()
        for correo in quienes:
            self.sesion(correo)

    def sesion(self, correo: str) -> Any:
        if correo not in self.sesiones:
            self.sesiones[correo] = self.api.sesion(correo)
        return self.sesiones[correo]

    # Consultas a la base con la conexión del dueño

    def uno(self, consulta: str, *parametros: object) -> Any:
        return self.api.uno(consulta, *parametros)

    def filas(self, consulta: str, *parametros: object) -> list[tuple[Any, ...]]:
        return self.api.dueno.execute(consulta, parametros or None).fetchall()

    def conteos(self) -> dict[str, int]:
        """Filas de las tablas de la carga, con su nombre sin esquema, y de cada tabla de acceso, como «acceso.X».

        Las listas de «no ganan ninguna fila» comparan con este conteo, así que un escenario que nombra una tabla de
        acceso toma su conteo previo con este método y no con api.conteos(), que cuenta solo las de abet. Desde la spec 008
        suma también las tablas de abet que escriben los guiones de datos de Química (DE_LOS_GUIONES_008), y desde V1_15
        las cuatro del análisis por indicador de la spec 005 (DE_LA_MEJORA_005).
        """
        de_acceso = [fila[0] for fila in self.filas(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'acceso'"
            " AND table_type = 'BASE TABLE' ORDER BY table_name")]
        de_v1_15 = [fila[0] for fila in self.filas(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'abet' AND tablename = ANY(%s)", list(DE_LA_MEJORA_005))]
        de_los_guiones = {tabla: int(self.api.uno(sql.SQL("SELECT count(*) FROM abet.{}").format(sql.Identifier(tabla))))
                          for tabla in (*DE_LOS_GUIONES_008, *sorted(de_v1_15))}
        return {**self.api.conteos(), **de_los_guiones, **{f"acceso.{tabla}": int(self.api.uno(
            sql.SQL("SELECT count(*) FROM acceso.{}").format(sql.Identifier(tabla)))) for tabla in de_acceso}}

    def cuenta(self, tabla: str, donde: str = "true", *parametros: object) -> int:
        consulta = sql.SQL("SELECT count(*) FROM abet.{} WHERE ").format(sql.Identifier(tabla)) + sql.SQL(donde)
        return int(self.api.dueno.execute(consulta, parametros or None).fetchone()[0])

    def seccion_id(self, numero: str = "410", asignatura: str = ASIGNATURA) -> int:
        return int(self.api.seccion(numero, asignatura))

    def usuario_id(self, correo: str) -> int:
        return int(self.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", correo))

    def columna_id(self, carga_id: int, pi: str) -> int:
        return int(self.uno("SELECT carga_columna_id FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = %s",
                            carga_id, pi))

    # Subidas

    def subir(self, correo: str, contenido: bytes, nombre: str, seccion: str = "410",
              asignatura: str = ASIGNATURA, **opciones: Any) -> Any:
        """POST del export con la sesión de correo. Guarda el conteo previo, la respuesta y la carga que trae."""
        cliente = self.sesion(correo)
        seccion_id = self.seccion_id(seccion, asignatura)
        self.antes = self.conteos()
        self.carga_id = None
        self.respuesta = A.subir(cliente, seccion_id, contenido, nombre, **opciones)
        self.ultimo = (contenido, nombre)
        cuerpo = self.cuerpo()
        if isinstance(cuerpo, dict) and isinstance(cuerpo.get("carga_id"), int):
            self.carga_id = cuerpo["carga_id"]
        return self.respuesta

    def cuerpo(self) -> Any:
        assert self.respuesta is not None, "el escenario todavía no tiene respuesta"
        return self.respuesta.json()

    def de_inventados(self, nombre: str) -> bytes:
        return A.archivo(nombre)

    def intentar(self, consulta: str, *parametros: object) -> None:
        """Ejecuta la sentencia por la conexión directa y guarda el error de la base, si la base la rechaza."""
        self.error_directo = None
        try:
            self.directa.execute(consulta, parametros or None)
        except psycopg.Error as falla:
            self.error_directo = falla

    def huella(self, contenido: bytes) -> str:
        return hashlib.sha256(contenido).hexdigest()

    def declarada_antes_del_r17(self, carga_id: int | None) -> None:
        """declarada_antes_del_r17() de este módulo, para los pasos de otros archivos (spec 005, US-49)."""
        declarada_antes_del_r17(self, carga_id)

    def copia_de(self, texto: str) -> tuple[bytes, str]:
        """Archivo que describe una frase como «una copia de "X" con ...». Devuelve sus bytes y su nombre."""
        return armar_archivo(self, texto)

    # Spec 009. Cargas de Química General con «los niveles [a, b, c, d]» (T014 y T020)

    def publicar_seccion_de_quimica(self, numero: str, niveles: tuple[int, int, int, int], sin_evidencia: int = 0,
                                    **opciones: Any) -> int:
        """publicar_seccion_de_quimica() de este módulo, para los pasos y las pruebas de otros archivos."""
        return publicar_seccion_de_quimica(self, numero, niveles, sin_evidencia, **opciones)

    def publicar_las_tres_del_primer_escenario(self) -> None:
        """La 701, la 702 y la 703 con los niveles del primer escenario de resumen_del_curso.feature."""
        for numero, (niveles, sin) in NIVELES_DEL_PRIMER_ESCENARIO_009.items():
            publicar_seccion_de_quimica(self, numero, niveles, sin)

    # Spec 008. Secciones, exports y peticiones de Química General (T030 a T033)

    def seccion_de(self, numero: str, asignatura: str | None = None, periodo: str | None = None) -> int:
        """Sección por su número. Sin asignatura, la 70N es de 5643 y las demás de 450002, y sin periodo, 5643 va en
        2026-1 y 450002 en 2026-2, como en los datos inventados de la spec 008."""
        asignatura = asignatura or ("5643" if numero.startswith("70") else ASIGNATURA)
        periodo = periodo or ("2026-1" if asignatura == "5643" else "2026-2")
        return int(self.uno("SELECT s.seccion_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                            " JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id"
                            " WHERE a.codigo = %s AND s.numero = %s AND pe.codigo = %s", asignatura, numero, periodo))

    def export_de_quimica(self, numero: str, niveles: tuple[int, ...] = (3, 4, 2, 3), periodo: str = "20261",
                          texto: bool = False) -> tuple[bytes, str]:
        """Export inventado de una sección de 5643, con la hoja y el nombre que declaran su curso y la columna del PI
        6.1, en .xlsx o como texto UTF-16 con tabuladores. Los códigos son del rango 99 y distintos en cada sección."""
        g = self.generador
        curso = f"SINTETICO_{periodo}_5643_{numero}"
        filas = tuple((f"Inventado {n:02d}", "Estudiante", 99100000 + int(numero) * 100 + n, nivel)
                      for n, nivel in enumerate(niveles, start=1))
        export = g.Export(f"gc_{curso}_f", ("Last Name", "First Name", "Username",
                                            "ABET SO6.1 [Total Pts: 4 Score] |9000061"), filas)
        if texto:
            return g.a_texto(export, separador="\t", codificacion="utf-16"), f"gc_{curso}_fullgc_2026-07-15-00-00-00.xls"
        return bytes(g.a_bytes(export)), f"gc_{curso}_fullgc_2026-07-15-00-00-00.xlsx"

    def pedir(self, ruta: str) -> Any:
        """GET de la ruta con la sesión de quien la inició al último, o sin cookie si el escenario no inició ninguna."""
        correo = self.extras.get("con_sesion")
        cliente = self.sesion(correo) if correo else self.api.cliente()
        self.respuesta = cliente.get(ruta)
        return self.respuesta


@pytest.fixture
def ctx(request: pytest.FixtureRequest, plantillas: Plantillas, generador: ModuleType) -> Iterator[Escenario]:
    escenario = Escenario(plantillas=plantillas, request=request, generador=generador)
    with escenario.pila:
        yield escenario


# Copias de un export, armadas en memoria

def _zip(partes: list[tuple[str, bytes, int]]) -> bytes:
    salida = io.BytesIO()
    with zipfile.ZipFile(salida, "w") as libro:
        for nombre, contenido, compresion in partes:
            libro.writestr(zipfile.ZipInfo(nombre, (2026, 10, 30, 0, 0, 0)), contenido, compress_type=compresion)
    return salida.getvalue()


def con_partes(datos: bytes, extra: list[tuple[str, bytes, int]]) -> bytes:
    """Copia del libro con sus partes y las partes extra al final."""
    with zipfile.ZipFile(io.BytesIO(datos)) as libro:
        propias = [(p.filename, libro.read(p), p.compress_type) for p in libro.infolist()]
    return _zip([*propias, *extra])


def contenido_que_se_infla(megas: int) -> bytes:
    """Bloques de 128 bytes elegidos entre 64 patrones, con proporción de compresión cercana a 25."""
    import random

    azar = random.Random(20262)
    patrones = [azar.randbytes(128) for _ in range(64)]
    return b"".join(azar.choice(patrones) for _ in range(megas * 1_048_576 // 128))


def abierto_y_guardado_otra_vez(datos: bytes) -> bytes:
    """Abre el libro con openpyxl y lo guarda de nuevo, como Excel, con las mismas celdas y otros bytes."""
    from openpyxl import load_workbook

    libro = load_workbook(io.BytesIO(datos))
    salida = io.BytesIO()
    libro.save(salida)
    return salida.getvalue()


def _valor_de_celda(texto: str) -> object:
    """Entero si el texto es un entero (como en un export real), y el texto tal cual en otro caso."""
    return int(texto) if re.fullmatch(r"-?[0-9]+", texto) else texto


def es_de_texto(nombre: str) -> bool:
    """Indica si el archivo base es un export de texto (.csv o .xls de Blackboard) por su extensión."""
    return nombre.lower().endswith((".csv", ".xls"))


def formato_de_texto(ctx: Escenario, nombre: str) -> dict[str, Any]:
    """Opciones de a_texto() del generador que reproducen byte a byte el export de texto base.

    La codificación sale del BOM, el separador y el salto de la primera línea y las comillas del primer
    carácter. La función comprueba la ida y la vuelta, así que una copia «con ...» cambia solo lo que dice
    la frase y conserva el formato de su archivo base.
    """
    datos = ctx.de_inventados(nombre)
    g = ctx.generador
    if datos.startswith(g.BOM_UTF16_LE):
        codificacion, texto = "utf-16", datos[2:].decode("utf-16-le")
    elif datos.startswith(g.BOM_UTF8):
        codificacion, texto = "utf-8-sig", datos[3:].decode("utf-8")
    else:
        codificacion, texto = "utf-8", datos.decode("utf-8")
    primera = re.split(r"\r\n|\n", texto, maxsplit=1)[0]
    formato = {
        "separador": "\t" if "\t" in primera else ",",
        "codificacion": codificacion,
        "salto": "\r\n" if texto[len(primera):].startswith("\r\n") else "\n",
        "comillas": texto.startswith('"'),
    }
    assert g.a_texto(g.leer_export_texto(datos), **formato) == datos, f"{nombre} no se reproduce con {formato}"
    return formato


def _export(ctx: Escenario, nombre: str) -> Any:
    if es_de_texto(nombre):
        return ctx.generador.leer_export_texto(ctx.de_inventados(nombre))
    return ctx.generador.leer_export(ctx.de_inventados(nombre))


def _a_bytes(ctx: Escenario, nombre: str, export: Any, **cambios: Any) -> bytes:
    """Bytes de la copia en el formato del archivo base, con los cambios de formato que pida la frase."""
    if es_de_texto(nombre):
        return bytes(ctx.generador.a_texto(export, **{**formato_de_texto(ctx, nombre), **cambios}))
    assert not cambios, f"{nombre} es un libro y no admite cambios de formato de texto {cambios}"
    return bytes(ctx.generador.a_bytes(export))


def _con_celda(ctx: Escenario, nombre: str, fila: str, columna: str, valor: object) -> bytes:
    export = ctx.generador.con_celda(_export(ctx, nombre), int(fila), columna, valor)
    return _a_bytes(ctx, nombre, export)


# Cada regla es (expresión del cambio, función). La función recibe el escenario, el nombre del archivo base y
# los grupos de la expresión, y devuelve los bytes de la copia y, si cambia, el nombre con que se sube.
def _celda_username(ctx: Escenario, nombre: str, v: str, f: str) -> tuple[bytes, str]:
    return _con_celda(ctx, nombre, f, "Username", None if v == "vacío" else int(v)), nombre


def _celda_pi(ctx: Escenario, nombre: str, pi: str, v: str, f: str) -> tuple[bytes, str]:
    return _con_celda(ctx, nombre, f, pi, _valor_de_celda(v)), nombre


def _pi_vacio(ctx: Escenario, nombre: str, pi: str, f: str) -> tuple[bytes, str]:
    return _con_celda(ctx, nombre, f, pi, None), nombre


def _vacio_y_celda(ctx: Escenario, nombre: str, pi: str, f: str, v: str, pi2: str, g: str) -> tuple[bytes, str]:
    """Dos cambios en una copia: la celda del PI vacía en la fila f y el valor v en el PI pi2 de la fila g (spec 023)."""
    export = ctx.generador.con_celda(_export(ctx, nombre), int(f), pi, None)
    export = ctx.generador.con_celda(export, int(g), pi2, _valor_de_celda(v))
    return _a_bytes(ctx, nombre, export), nombre


def _pi_vacio_en_todas_las_filas(ctx: Escenario, nombre: str, pi: str) -> tuple[bytes, str]:
    """La columna del PI sin ningún nivel en todas las filas de datos, sea cual sea su número (spec 015, T024)."""
    export = _export(ctx, nombre)
    vacio = "" if es_de_texto(nombre) else None
    for fila in range(2, len(export.filas) + 2):
        export = ctx.generador.con_celda(export, fila, pi, vacio)
    return _a_bytes(ctx, nombre, export), nombre


def _pi_vacio_en_filas(ctx: Escenario, nombre: str, pi: str, filas: str) -> tuple[bytes, str]:
    """La columna del PI vacía en cada fila de la lista «2 y 6» o «2, 3 y 9», y lo demás sin cambios (spec 005, FR-017)."""
    export = _export(ctx, nombre)
    vacio = "" if es_de_texto(nombre) else None
    for fila in re.findall(r"[0-9]+", filas):
        assert 2 <= int(fila) <= len(export.filas) + 1, f"el export no tiene la fila de datos {fila}"
        export = ctx.generador.con_celda(export, int(fila), pi, vacio)
    return _a_bytes(ctx, nombre, export), nombre


def _pi_vacio_en_todas(ctx: Escenario, nombre: str, pi: str, n: str) -> tuple[bytes, str]:
    """La columna del PI sin ningún nivel en las N filas de datos, y las demás columnas sin cambios (spec 004, T012)."""
    export = _export(ctx, nombre)
    assert len(export.filas) == int(n), f"el export trae {len(export.filas)} filas de datos y no {n}"
    vacio = "" if es_de_texto(nombre) else None
    for fila in range(2, len(export.filas) + 2):
        export = ctx.generador.con_celda(export, fila, pi, vacio)
    return _a_bytes(ctx, nombre, export), nombre


def _pi_vacio_en_filas(ctx: Escenario, nombre: str, pi: str, filas: str) -> tuple[bytes, str]:
    """La columna del PI vacía en dos o tres filas del export, como «2 y 6» o «2, 3 y 9» (spec 005, FR-017)."""
    export = _export(ctx, nombre)
    numeros = [int(f) for f in re.findall(r"[0-9]+", filas)]
    assert len(set(numeros)) == len(numeros), f"una fila se repite en «{filas}»"
    for fila in numeros:
        assert 2 <= fila <= len(export.filas) + 1, \
            f"la fila {fila} está fuera de las filas de datos 2 a {len(export.filas) + 1}"
    vacio = "" if es_de_texto(nombre) else None
    for fila in numeros:
        export = ctx.generador.con_celda(export, fila, pi, vacio)
    return _a_bytes(ctx, nombre, export), nombre


def _columna_mas(ctx: Escenario, nombre: str, enc: str) -> tuple[bytes, str]:
    export = _export(ctx, nombre)
    return _a_bytes(ctx, nombre, ctx.generador.con_columna(export, enc, [3] * len(export.filas))), nombre


def _nivel_en_todas(ctx: Escenario, nombre: str, v: str, pi: str, n: str) -> tuple[bytes, str]:
    export = _export(ctx, nombre)
    assert len(export.filas) == int(n), f"el export trae {len(export.filas)} filas de datos y no {n}"
    for fila in range(2, len(export.filas) + 2):
        export = ctx.generador.con_celda(export, fila, pi, _valor_de_celda(v))
    return _a_bytes(ctx, nombre, export), nombre


def _hoja(ctx: Escenario, nombre: str, hoja: str, otro: str | None) -> tuple[bytes, str]:
    export = ctx.generador.con_hoja(_export(ctx, nombre), hoja)
    return _a_bytes(ctx, nombre, export), otro or nombre


def _sin_filas(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    return _a_bytes(ctx, nombre, ctx.generador.sin_filas(_export(ctx, nombre))), nombre


def _sin_pi(ctx: Escenario, nombre: str, pi: str) -> tuple[bytes, str]:
    return _a_bytes(ctx, nombre, ctx.generador.sin_columnas(_export(ctx, nombre), pi)), nombre


def _sin_codigos(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    export = ctx.generador.sin_columnas(_export(ctx, nombre), "Username", "Student ID")
    return _a_bytes(ctx, nombre, export), nombre


def _pi_repetido(ctx: Escenario, nombre: str, enc: str) -> tuple[bytes, str]:
    return _columna_mas(ctx, nombre, enc)


# Copias de un export de texto (spec 003). Cada una parte del .csv o del .xls versionado, lo lee con
# leer_export_texto() del generador y lo vuelve a escribir con a_texto() en su mismo formato, salvo lo que
# cambia la frase. Las que dañan el texto trabajan sobre el texto decodificado o sobre los bytes.

def _texto_base(ctx: Escenario, nombre: str) -> tuple[str, dict[str, Any]]:
    """Texto del export base sin su BOM y su formato, para las copias que cambian el texto mismo."""
    assert es_de_texto(nombre), f"{nombre} no es un export de texto"
    formato = formato_de_texto(ctx, nombre)
    datos = ctx.de_inventados(nombre)
    if formato["codificacion"] == "utf-16":
        return datos[2:].decode("utf-16-le"), formato
    if formato["codificacion"] == "utf-8-sig":
        return datos[3:].decode("utf-8"), formato
    return datos.decode("utf-8"), formato


def _codificar(texto: str, formato: dict[str, Any]) -> bytes:
    """Bytes del texto con la codificación y el BOM del formato del archivo base."""
    if formato["codificacion"] == "utf-16":
        return b"\xff\xfe" + texto.encode("utf-16-le")
    if formato["codificacion"] == "utf-8-sig":
        return b"\xef\xbb\xbf" + texto.encode("utf-8")
    return texto.encode("utf-8")


def _con_formato(ctx: Escenario, nombre: str, **cambios: Any) -> tuple[bytes, str]:
    assert es_de_texto(nombre), f"{nombre} no es un export de texto"
    return _a_bytes(ctx, nombre, _export(ctx, nombre), **cambios), nombre


def _crlf(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    assert formato_de_texto(ctx, nombre)["salto"] == "\n"
    return _con_formato(ctx, nombre, salto="\r\n")


def _sin_bom(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    assert formato_de_texto(ctx, nombre)["codificacion"] == "utf-8-sig"
    copia, _ = _con_formato(ctx, nombre, codificacion="utf-8")
    assert copia == ctx.de_inventados(nombre)[3:]
    return copia, nombre


def _sin_comillas(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    copia, _ = _con_formato(ctx, nombre, comillas=False)
    assert b'"' not in copia, "algún campo necesita comillas aunque se pidan sin comillas"
    return copia, nombre


def _otro_separador(ctx: Escenario, nombre: str, nuevo: str) -> tuple[bytes, str]:
    separador = "\t" if nuevo == "tabuladores" else ","
    assert formato_de_texto(ctx, nombre)["separador"] != separador
    return _con_formato(ctx, nombre, separador=separador)


def _lineas_vacias_al_final(ctx: Escenario, nombre: str, n: str) -> tuple[bytes, str]:
    texto, formato = _texto_base(ctx, nombre)
    assert texto.endswith(formato["salto"])
    return _codificar(texto + formato["salto"] * {"dos": 2, "una": 1}[n], formato), nombre


def _username_primero(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    export = _export(ctx, nombre)
    i = export.indice("Username")
    assert i != 0
    orden = [i, *(j for j in range(len(export.encabezado)) if j != i)]
    movido = type(export)(export.hoja, tuple(export.encabezado[j] for j in orden),
                          tuple(tuple(fila[j] for j in orden) for fila in export.filas))
    return _a_bytes(ctx, nombre, movido), nombre


def _con_nombre(ctx: Escenario, nombre: str, otro: str) -> tuple[bytes, str]:
    """Los mismos bytes del archivo base, subidos con otro nombre."""
    return ctx.de_inventados(nombre), otro


def _linea_vacia_despues(ctx: Escenario, nombre: str, n: str) -> tuple[bytes, str]:
    texto, formato = _texto_base(ctx, nombre)
    lineas = texto.split(formato["salto"])
    assert len(lineas) > int(n)
    lineas.insert(int(n), "")
    return _codificar(formato["salto"].join(lineas), formato), nombre


def _salto_en_last_name(ctx: Escenario, nombre: str, f: str, v: str, pi: str, g: str) -> tuple[bytes, str]:
    export = _export(ctx, nombre)
    apellido = str(export.valor(int(f), "Last Name"))
    assert " " in apellido
    export = ctx.generador.con_celda(export, int(f), "Last Name", apellido.replace(" ", "\n", 1))
    export = ctx.generador.con_celda(export, int(g), pi, v)
    copia = _a_bytes(ctx, nombre, export)
    assert formato_de_texto(ctx, nombre)["comillas"], "el salto de línea solo cabe dentro de comillas"
    return copia, nombre


def _nivel_de_texto(ctx: Escenario, nombre: str, pi: str, v: str, f: str, comillas: str | None = None) -> tuple[bytes, str]:
    """La celda del PI con el texto v tal cual, como cadena, en un export de texto o en un libro."""
    copia = _con_celda(ctx, nombre, f, pi, v)
    if comillas:
        assert es_de_texto(nombre) and formato_de_texto(ctx, nombre)["comillas"]
    return copia, nombre


def _nivel_de_cifras(ctx: Escenario, nombre: str, pi: str, n: str, f: str) -> tuple[bytes, str]:
    return _con_celda(ctx, nombre, f, pi, "1" * int(n)), nombre


def _dos_celdas(ctx: Escenario, nombre: str, a: str, ca: str, b: str, cb: str, f: str) -> tuple[bytes, str]:
    export = ctx.generador.con_celda(_export(ctx, nombre), int(f), ca, a)
    export = ctx.generador.con_celda(export, int(f), cb, b)
    return _a_bytes(ctx, nombre, export), nombre


def _pi_vacios(ctx: Escenario, nombre: str, n: str, v: str | None, pi: str | None, f: str | None) -> tuple[bytes, str]:
    export = _export(ctx, nombre)
    assert len(export.filas) == int(n), f"el export trae {len(export.filas)} filas de datos y no {n}"
    vacio = "" if es_de_texto(nombre) else None
    for fila in range(2, len(export.filas) + 2):
        for columna in ("5.1", "5.2", "5.3"):
            export = ctx.generador.con_celda(export, fila, columna, vacio)
    if v is not None:
        export = ctx.generador.con_celda(export, int(f), pi, v)
    return _a_bytes(ctx, nombre, export), nombre


def _nivel_en_los_pi_salvo_una_fila(ctx: Escenario, nombre: str, v: str, n: str, f: str) -> tuple[bytes, str]:
    """Copia con v en 5.1, 5.2 y 5.3 de todas las filas de datos y las tres vacías en la fila f (cambio del 2026-12-07)."""
    export = _export(ctx, nombre)
    assert len(export.filas) == int(n), f"el export trae {len(export.filas)} filas de datos y no {n}"
    vacio = "" if es_de_texto(nombre) else None
    for fila in range(2, len(export.filas) + 2):
        for columna in ("5.1", "5.2", "5.3"):
            export = ctx.generador.con_celda(export, fila, columna, vacio if fila == int(f) else _valor_de_celda(v))
    return _a_bytes(ctx, nombre, export), nombre


def _en_codificacion(ctx: Escenario, nombre: str, cual: str) -> tuple[bytes, str]:
    texto, _ = _texto_base(ctx, nombre)
    if cual == "Windows-1252":
        copia = texto.encode("cp1252")
        assert copia != texto.encode("utf-8"), "el texto no trae ningún carácter fuera de ASCII"
        return copia, nombre
    if cual == "UTF-16 BE con BOM":
        return b"\xfe\xff" + texto.encode("utf-16-be"), nombre
    assert cual == "UTF-16 LE sin BOM"
    return texto.encode("utf-16-le"), nombre


def _dos_bom(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    datos = ctx.de_inventados(nombre)
    assert datos.startswith(b"\xef\xbb\xbf")
    return b"\xef\xbb\xbf" + datos, nombre


def _solo_bom(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    texto, formato = _texto_base(ctx, nombre)
    return _codificar("", formato), nombre


def _caracter_nulo(ctx: Escenario, nombre: str, f: str) -> tuple[bytes, str]:
    export = _export(ctx, nombre)
    apellido = str(export.valor(int(f), "Last Name"))
    return _a_bytes(ctx, nombre, ctx.generador.con_celda(export, int(f), "Last Name", apellido + "\x00")), nombre


def _primera_linea_sin_separador(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    texto, formato = _texto_base(ctx, nombre)
    primera, resto = texto.split(formato["salto"], 1)
    assert all("," not in e and "\t" not in e for e in _export(ctx, nombre).encabezado)
    return _codificar(primera.replace(",", "").replace("\t", "") + formato["salto"] + resto, formato), nombre


def _punto_y_coma(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    import csv

    export = _export(ctx, nombre)
    formato = formato_de_texto(ctx, nombre)
    salida = io.StringIO(newline="")
    escritor = csv.writer(salida, delimiter=";", quotechar='"', lineterminator=formato["salto"],
                          quoting=csv.QUOTE_ALL if formato["comillas"] else csv.QUOTE_MINIMAL)
    escritor.writerow(export.encabezado)
    escritor.writerows(export.filas)
    return _codificar(salida.getvalue(), formato), nombre


def sin_la_ultima_comilla(ctx: Escenario, nombre: str, datos: bytes) -> bytes:
    """Los bytes de la copia sin la última comilla doble de su texto, en la codificación del archivo base."""
    formato = formato_de_texto(ctx, nombre)
    if formato["codificacion"] == "utf-16":
        assert datos.startswith(b"\xff\xfe")
        texto = datos[2:].decode("utf-16-le")
    else:
        texto = datos.decode("utf-8-sig" if formato["codificacion"] == "utf-8-sig" else "utf-8")
    posicion = texto.rindex('"')
    return _codificar(texto[:posicion] + texto[posicion + 1:], formato)


def _y_sin_la_ultima_comilla(ctx: Escenario, nombre: str, antes: str) -> tuple[bytes, str]:
    datos, otro = _aplicar(ctx, nombre, antes)
    return sin_la_ultima_comilla(ctx, nombre, datos), otro


def _campo_largo(ctx: Escenario, nombre: str, n: str, f: str) -> tuple[bytes, str]:
    return _con_celda(ctx, nombre, f, "Last Name", "x" * int(n)), nombre


def _fila_1_ancha(ctx: Escenario, nombre: str, n: str) -> tuple[bytes, str]:
    export = _export(ctx, nombre)
    extra = int(n) - len(export.encabezado)
    assert extra > 0
    ancha = type(export)(export.hoja, (*export.encabezado, *([""] * extra)), export.filas)
    return _a_bytes(ctx, nombre, ancha), nombre


def _muchas_filas(ctx: Escenario, nombre: str, n: str) -> tuple[bytes, str]:
    """El export con sus 11 filas tal cual y, a continuación, filas con un código inventado y sus tres niveles.

    Las filas que se suman dejan vacías las demás columnas, porque 5 001 filas completas pasan de 1 MB y el
    tope de tamaño de BR-CARGA-04 detendría el archivo antes que el de filas.
    """
    export = _export(ctx, nombre)
    ancho = len(export.encabezado)
    codigo, niveles = export.indice("Username"), [export.indice(pi) for pi in ("5.1", "5.2", "5.3")]
    filas = list(export.filas)
    while len(filas) < int(n):
        fila = [""] * ancho
        fila[codigo] = str(99000001 + len(filas))
        for posicion in niveles:
            fila[posicion] = "3.00"
        filas.append(tuple(fila))
    copia = _a_bytes(ctx, nombre, type(export)(export.hoja, export.encabezado, tuple(filas)))
    assert len(copia) < 1_048_576, f"la copia de {n} filas pesa {len(copia)} bytes"
    return copia, nombre


def _de_1_2_mb(ctx: Escenario, nombre: str) -> tuple[bytes, str]:
    """El export con sus filas de datos repetidas hasta pasar de 1,2 MB (1 200 000 bytes)."""
    export = _export(ctx, nombre)
    encabezado = len(_a_bytes(ctx, nombre, ctx.generador.sin_filas(export)))
    por_tanda = len(_a_bytes(ctx, nombre, export)) - encabezado
    tandas = -(-(1_200_000 - encabezado) // por_tanda)
    copia = _a_bytes(ctx, nombre, type(export)(export.hoja, export.encabezado, export.filas * tandas))
    assert 1_200_000 <= len(copia) < 1_300_000, len(copia)
    return copia, nombre


REGLAS_DE_COPIA: list[tuple[str, Any]] = [
    (r'con el Username (?P<v>vacío|[0-9]+) en la fila (?P<f>[0-9]+)', _celda_username),
    (r'cuya columna (?P<pi>[0-9]\.[0-9]) trae "(?P<v>[^"]*)" en la fila (?P<f>[0-9]+)', _celda_pi),
    (r'con la columna (?P<pi>[0-9]\.[0-9]) vacía en la fila (?P<f>[0-9]+)', _pi_vacio),
    (r'con la columna (?P<pi>[0-9]\.[0-9]) vacía en la fila (?P<f>[0-9]+) y "(?P<v>[^"]*)" en la columna "(?P<pi2>[0-9]\.[0-9])" de la fila (?P<g>[0-9]+)',
     _vacio_y_celda),
    (r'con la columna (?P<pi>[0-9]\.[0-9]) vacía en las filas (?P<filas>[0-9]+(?:, [0-9]+)* y [0-9]+)', _pi_vacio_en_filas),
    (r'con la columna (?P<pi>[0-9]\.[0-9]) vacía en sus (?P<n>[0-9]+) filas', _pi_vacio_en_todas),
    (r'con la columna (?P<pi>[0-9]\.[0-9]) vacía en todas las filas', _pi_vacio_en_todas_las_filas),
    (r'con la columna (?P<pi>[0-9]\.[0-9]) vacía en las filas (?P<filas>[0-9]+(?:, [0-9]+)? y [0-9]+)',
     _pi_vacio_en_filas),
    (r'con una columna más "(?P<enc>[^"]+)"', _columna_mas),
    (r'con un (?P<v>-?[0-9]+) en la columna (?P<pi>[0-9]\.[0-9]) de las (?P<n>[0-9]+) filas de datos', _nivel_en_todas),
    (r'con la hoja renombrada "(?P<hoja>[^"]+)"(?: y el nombre "(?P<otro>[^"]+)")?', _hoja),
    (r'con el encabezado y ninguna fila de datos', _sin_filas),
    (r'sin la columna del PI (?P<pi>[0-9]\.[0-9])', _sin_pi),
    (r'sin la columna (?P<pi>[0-9]\.[0-9])', _sin_pi),
    (r'sin las columnas Username ni Student ID', _sin_codigos),
    (r'con una segunda columna "(?P<enc>[^"]+)"', _pi_repetido),
    (r'cortada a la mitad de sus bytes',
     lambda ctx, nombre: (ctx.generador.cortar_a_la_mitad(ctx.de_inventados(nombre)), nombre)),
    (r'protegida con contraseña', lambda ctx, nombre: (ctx.generador.contenedor_ole_cifrado(), nombre)),
    (r'con la parte xl/vbaProject\.bin',
     lambda ctx, nombre: (con_partes(ctx.de_inventados(nombre), [("xl/vbaProject.bin", b"inventado", 8)]), nombre)),
    (r'con una parte xl/externalLinks/',
     lambda ctx, nombre: (con_partes(ctx.de_inventados(nombre),
                                     [("xl/externalLinks/externalLink1.xml", b"<externalLink/>", 8)]), nombre)),
    (r'abierta y guardada otra vez, con las mismas celdas y otros bytes',
     lambda ctx, nombre: (abierto_y_guardado_otra_vez(ctx.de_inventados(nombre)), nombre)),
    # Spec 003, copias de un export de texto o del .xlsx con los encabezados reales.
    (r'(?P<antes>.+) y sin la última comilla del archivo', _y_sin_la_ultima_comilla),
    (r'de 1,2 MB sin la última comilla del archivo',
     lambda ctx, nombre: (sin_la_ultima_comilla(ctx, nombre, _de_1_2_mb(ctx, nombre)[0]), nombre)),
    (r'sin la última comilla del archivo',
     lambda ctx, nombre: (sin_la_ultima_comilla(ctx, nombre, ctx.de_inventados(nombre)), nombre)),
    (r'con saltos de línea CRLF', _crlf),
    (r'sin BOM', _sin_bom),
    (r'con (?P<n>dos|una) líneas? vacías? al final', _lineas_vacias_al_final),
    (r'sin comillas en ningún campo', _sin_comillas),
    (r'con (?P<nuevo>tabuladores|comas) en lugar de (?:comas|tabuladores)', _otro_separador),
    (r'con la columna Username primero', _username_primero),
    (r'con el nombre "(?P<otro>[^"]+)"', _con_nombre),
    (r'con una línea vacía después de la línea (?P<n>[0-9]+) del archivo', _linea_vacia_despues),
    (r'con un salto de línea dentro de las comillas de Last Name en la fila (?P<f>[0-9]+) y "(?P<v>[^"]*)" en la '
     r'columna (?P<pi>[0-9]\.[0-9]) de la fila (?P<g>[0-9]+)', _salto_en_last_name),
    (r'cuya columna (?P<pi>[0-9]\.[0-9]) trae "(?P<v>[^"]*)" (?P<comillas>entre comillas) en la fila (?P<f>[0-9]+)',
     _nivel_de_texto),
    (r'cuya columna (?P<pi>[0-9]\.[0-9]) trae el texto "(?P<v>[^"]*)" en la fila (?P<f>[0-9]+)', _nivel_de_texto),
    (r'cuya columna (?P<pi>[0-9]\.[0-9]) trae un texto de (?P<n>[0-9]+) cifras en la fila (?P<f>[0-9]+)', _nivel_de_cifras),
    (r'con "(?P<a>[^"]*)" en la columna "(?P<ca>[^"]+)" y "(?P<b>[^"]*)" en la columna "(?P<cb>[^"]+)" de la fila '
     r'(?P<f>[0-9]+)', _dos_celdas),
    (r'con las columnas 5\.1, 5\.2 y 5\.3 vacías en sus (?P<n>[0-9]+) filas'
     r'(?: salvo "(?P<v>[^"]*)" en la columna (?P<pi>[0-9]\.[0-9]) de la fila (?P<f>[0-9]+))?', _pi_vacios),
    (r'con "(?P<v>[^"]*)" en las columnas 5\.1, 5\.2 y 5\.3 de sus (?P<n>[0-9]+) filas salvo la fila (?P<f>[0-9]+), '
     r'que las trae vacías', _nivel_en_los_pi_salvo_una_fila),
    (r'en (?P<cual>Windows-1252|UTF-16 BE con BOM|UTF-16 LE sin BOM)', _en_codificacion),
    (r'con dos BOM al comienzo', _dos_bom),
    (r'con solo el BOM', _solo_bom),
    (r'con un carácter U\+0000 en el Last Name de la fila (?P<f>[0-9]+)', _caracter_nulo),
    (r'con una primera línea sin coma ni tabulador', _primera_linea_sin_separador),
    (r'separada por punto y coma', _punto_y_coma),
    (r'con un campo de (?P<n>[0-9]+) caracteres en la fila (?P<f>[0-9]+)', _campo_largo),
    (r'con una fila 1 de (?P<n>[0-9]+) columnas', _fila_1_ancha),
    (r'con (?P<n>[0-9]+) filas de datos', _muchas_filas),
]


def armar_archivo(ctx: Escenario, texto: str) -> tuple[bytes, str]:
    """Bytes y nombre de lo que dice una frase de los .feature sobre un archivo de prueba."""
    if (pdf := re.fullmatch(r'(?:un PDF inventado de una página con el nombre|el mismo PDF con el nombre) "([^"]+)"',
                            texto)):
        return ctx.generador.pdf_inventado(), pdf.group(1)
    if re.fullmatch(r'un \.xlsx inventado de 1,2 MB con códigos 99000001 a 99000011', texto):
        return ctx.de_inventados(A.CORRECTO).ljust(1_200_000, b"\0"), "inventado_1_2_mb.xlsx"
    if re.fullmatch(r'un \.xlsx inventado de menos de 1 MB cuyo contenido descomprimido supera los 20 MB', texto):
        contenido = con_partes(ctx.de_inventados(A.CORRECTO),
                               [("xl/media/inflado.bin", contenido_que_se_infla(22), 8)])
        assert len(contenido) < 1_048_576
        return contenido, "inflado.xlsx"
    if (otro := re.fullmatch(r'un contenedor OLE inventado sin cifrado con el nombre "([^"]+)"', texto)):
        return contenedor_ole_sin_cifrado(ctx.generador), otro.group(1)
    if (otro := re.fullmatch(r'un zip inventado que no es un libro con el nombre "([^"]+)"', texto)):
        return _zip([("inventado.txt", b"Contenido inventado, sin ninguna hoja.", 8)]), otro.group(1)
    if (otro := re.fullmatch(r'un archivo vacío con el nombre "([^"]+)"', texto)):
        return b"", otro.group(1)
    copia = re.fullmatch(r'una copia de "(?P<base>[^"]+)" (?P<cambio>.+)', texto)
    assert copia is not None, f"No se reconoce la descripción del archivo {texto!r}."
    return _aplicar(ctx, copia["base"], copia["cambio"])


def _aplicar(ctx: Escenario, base: str, cambio: str) -> tuple[bytes, str]:
    """Bytes y nombre de la copia de base con el cambio, por la primera regla de REGLAS_DE_COPIA que lo describe."""
    for expresion, funcion in REGLAS_DE_COPIA:
        coincide = re.fullmatch(expresion, cambio)
        if coincide:
            return funcion(ctx, base, **{k: v for k, v in coincide.groupdict().items()})
    raise AssertionError(f"No se reconoce el cambio {cambio!r} de la copia.")


def contenedor_ole_sin_cifrado(generador: ModuleType) -> bytes:
    """Contenedor OLE mínimo e inventado, con la firma D0 CF 11 E0 A1 B1 1A E1 y sin ningún flujo.

    Lo arma como el generador arma contenedor_ole_cifrado(), con la cabecera de la versión 3, un sector de
    FAT y un sector de directorio con solo la entrada raíz, así que no trae EncryptionInfo ni EncryptedPackage
    ni ningún libro. Pesa 1 536 bytes y no se versiona.
    """
    import struct

    fin, fat_propia, libre = 0xFFFFFFFE, 0xFFFFFFFD, 0xFFFFFFFF
    cabecera = struct.pack(
        "<8s16sHHHHH6sIIIIIIIII", bytes.fromhex("D0CF11E0A1B11AE1"), b"\0" * 16, 0x003E, 0x0003, 0xFFFE, 9, 6,
        b"\0" * 6, 0, 1, 1, 0, 4096, fin, 0, fin, 0,
    ) + struct.pack("<109I", 0, *([libre] * 108))
    fat = [fat_propia, fin] + [libre] * 126
    directorio = generador._entrada_ole("Root Entry", tipo=5, color=1, sector=fin, tamano=0)
    directorio += generador._entrada_ole("", tipo=0, color=0, sector=0, tamano=0) * 3
    contenido = cabecera + struct.pack("<128I", *fat) + directorio
    assert len(contenido) == 1536 and b"E\0n\0c\0r\0y\0p\0t\0" not in contenido
    return contenido


# Antecedentes

# Migraciones que llegan después de V1_11 y la tarea que construye cada una. La spec 008 toma V1_12 a V1_14 y la V1_12
# de la spec 005 pasa a V1_15 (FR-004 de la spec 008).
MIGRACIONES_POR_LLEGAR = {"12": "T020 de la spec 008", "13": "T021 de la spec 008", "14": "T023 de la spec 008",
                          "15": "T021 de la spec 005"}


def migraciones_que_faltan(ultima: str, carpeta: Path = MIGRACIONES) -> list[str]:
    """Migraciones de V1_12 hasta la última que pide un escenario y que todavía no están en db/migration."""
    return [f"falta la migración V1_{version} ({tarea})" for version, tarea in MIGRACIONES_POR_LLEGAR.items()
            if int(version) <= int(ultima) and not list(carpeta.glob(f"V1_{version}__*.sql"))]


@given(parsers.re(r'una base PostgreSQL 18 desechable con las migraciones V1_01 a V1_(?P<ultima>09|1[0-5]|20)(?![0-9])(?P<resto>.*)'))
def _base_desechable(ctx: Escenario, ultima: str, resto: str) -> None:
    faltan = migraciones_que_faltan(ultima)
    assert not faltan, "; ".join(faltan)
    con_varias = "varias_secciones_2026_2_inventado.sql" in resto
    guardia = ctx.request.node.get_closest_marker("guardia_en_base") is not None
    ctx.crear_base("varias" if con_varias else "guardia" if guardia else "periodo")
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"
    assert ctx.uno("SELECT count(*) FROM information_schema.tables WHERE table_schema = 'acceso'"
                   " AND table_name = 'usuario_autorizado'") == 1, "falta la migración V1_09"
    if int(ultima) >= 10:
        # V1_10 reemplaza ck_carga_columna_encabezado por la regla J-19 y suma SIN_CALIFICACIONES a los motivos.
        definiciones = dict(ctx.filas("SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conname IN"
                                      " ('ck_carga_columna_encabezado', 'ck_rechazo_fila_motivo')"))
        assert "[Aa][Bb][Ee][Tt]" in definiciones.get("ck_carga_columna_encabezado", ""), "falta la migración V1_10"
        assert "SIN_CALIFICACIONES" in definiciones.get("ck_rechazo_fila_motivo", ""), "falta la migración V1_10"
    if int(ultima) >= 11:
        # V1_11 suma abet.plan_medicion.descripcion_instrumento con ck_plan_medicion_descripcion (spec 005, US-51).
        assert ctx.uno("SELECT count(*) FROM pg_constraint WHERE conname = 'ck_plan_medicion_descripcion'") == 1, \
            "falta la migración V1_11"
    if int(ultima) >= 15:
        # V1_15 crea las cuatro tablas del análisis por indicador (spec 005, J-38, T021).
        assert ctx.uno("SELECT count(*) FROM pg_tables WHERE schemaname = 'abet' AND tablename IN ('mejora_borrador',"
                       " 'mejora_borrador_pi', 'mejora_declaracion', 'mejora_declaracion_pi')") == 4, \
            "falta la migración V1_15"
    if ultima == "20":
        # V1_20 (spec 023) suma NIVEL_VACIO a los motivos y NO_SE_ADMITE a los valores de TRATO_SIN_EVIDENCIA.
        definiciones = dict(ctx.filas("SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conname IN"
                                      " ('ck_parametro_valor_trato', 'ck_rechazo_fila_motivo')"))
        assert "NO_SE_ADMITE" in definiciones.get("ck_parametro_valor_trato", ""), "falta la migración V1_20"
        assert "NIVEL_VACIO" in definiciones.get("ck_rechazo_fila_motivo", ""), "falta la migración V1_20"
    assert ctx.uno("SELECT count(*) FROM abet.periodo WHERE codigo = '2026-2'") == 1, "faltan los datos de 2026-2"
    if con_varias:
        assert ctx.uno("SELECT count(*) FROM acceso.usuario_autorizado WHERE correo = %s", A.VARIAS_CORREO) == 1


@given(parsers.re(r'la API conectada a esa base con el rol abet_app y configurada con PERIODO_VIGENTE "(?P<periodo>[^"]+)", '
                  r'CONJUNTO_REGLAS "(?P<reglas>[^"]+)" y GUARDIA_DATOS_INVENTADOS "(?P<guardia>[01])"'))
def _api_conectada(ctx: Escenario, periodo: str, reglas: str, guardia: str) -> None:
    ctx.configurar_api(periodo, reglas, guardia)
    if ctx.sesiones:
        # Spec 023. sin_la_regla.feature inicia la sesión antes de este paso, y esa sesión sigue en la API de los ajustes viejos.
        ctx.reiniciar_api()
    # Crear el cliente arranca la API, y su arranque se niega a seguir con un rol de administración.
    ctx.api.cliente()
    assert conninfo_to_dict(ctx.api.ajustes.database_url)["user"] == ctx.api.base.rol_app
    assert ctx.api.ajustes.carga.guardia_datos_inventados is (guardia == "1")


@given(parsers.re(r'plan_medicion registra los PI (?P<pis>[0-9.]+(?:, [0-9.]+)* y [0-9.]+) para la asignatura '
                  r'"(?P<asignatura>[0-9]+)" en "(?P<periodo>[^"]+)"'))
def _plan_registrado(ctx: Escenario, pis: str, asignatura: str, periodo: str) -> None:
    esperados = sorted(re.findall(r"[0-9]\.[0-9]+", pis))
    registrados = [fila[0] for fila in ctx.filas(
        "SELECT p.codigo FROM abet.plan_medicion pm JOIN abet.pi p USING (pi_id)"
        " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id"
        " WHERE a.codigo = %s AND pe.codigo = %s ORDER BY p.codigo", asignatura, periodo)]
    assert registrados == esperados


CONJUNTO_NOTAS_COMPLETAS = """
INSERT INTO abet.conjunto_reglas (carrera_id, version) SELECT carrera_id, %(version)s FROM abet.carrera
WHERE codigo IN ('AMB', 'IND')
"""
PARAMETROS_NOTAS_COMPLETAS = """
INSERT INTO abet.parametro_valor (conjunto_reglas_id, clave, estado, valor_numero, valor_texto)
SELECT cr.conjunto_reglas_id, v.clave, v.estado, v.numero, v.texto
FROM (VALUES ('NIVEL_ESPERADO',       'DEFINIDO',  CAST(3 AS numeric(9, 4)),    CAST(NULL AS varchar(40))),
             ('META_LOGRO',           'DEFINIDO',  0.80, NULL),
             ('CORTE_ROJO',           'PENDIENTE', NULL, NULL),
             ('CONVERSION_NIVEL_0_1', 'PENDIENTE', NULL, NULL),
             ('TRATO_SIN_EVIDENCIA',  %(estado)s,  NULL, %(texto)s)) AS v (clave, estado, numero, texto)
JOIN abet.conjunto_reglas cr ON cr.version = %(version)s
"""


def crear_conjunto_de_prueba(ctx: Escenario, version: str, estado: str, texto: str | None) -> None:
    """Spec 023. Conjunto BORRADOR en AMB e IND con NIVEL_ESPERADO 3 y META_LOGRO 0,80 DEFINIDOS, CORTE_ROJO y
    CONVERSION_NIVEL_0_1 PENDIENTES y TRATO_SIN_EVIDENCIA con el estado y el valor dados. Solo existe en la base de prueba."""
    ctx.api.dueno.execute(CONJUNTO_NOTAS_COMPLETAS, {"version": version})
    ctx.api.dueno.execute(PARAMETROS_NOTAS_COMPLETAS, {"version": version, "estado": estado, "texto": texto})


@given(parsers.re(r'el conjunto de reglas "(?P<version>[^"]+)" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA '
                  r'DEFINIDO en "NO_SE_ADMITE"'))
def _conjunto_con_la_regla_3(ctx: Escenario, version: str) -> None:
    """Spec 023. El conjunto de prueba que deja el guion de db/datos/regla_3_notas_completas.sql en los dos R-2026-BORRADOR, con
    NIVEL_ESPERADO 3 y META_LOGRO 0,80 DEFINIDOS y CORTE_ROJO y CONVERSION_NIVEL_0_1 PENDIENTES. Solo existe en la base de prueba."""
    crear_conjunto_de_prueba(ctx, version, "DEFINIDO", "NO_SE_ADMITE")
    assert ctx.filas("SELECT c.codigo, cr.estado, count(*) FILTER (WHERE pv.estado = 'DEFINIDO'),"
                     " max(pv.valor_texto) FILTER (WHERE pv.clave = 'TRATO_SIN_EVIDENCIA') FROM abet.conjunto_reglas cr"
                     " JOIN abet.carrera c USING (carrera_id) JOIN abet.parametro_valor pv USING (conjunto_reglas_id)"
                     " WHERE cr.version = %s GROUP BY c.codigo, cr.estado ORDER BY c.codigo", version) == [
        ("AMB", "BORRADOR", 3, "NO_SE_ADMITE"), ("IND", "BORRADOR", 3, "NO_SE_ADMITE")]


@given(parsers.re(r'el conjunto de reglas "(?P<version>[^"]+)" en BORRADOR de las carreras AMB e IND con TRATO_SIN_EVIDENCIA '
                  r'(?:(?P<pendiente>PENDIENTE)|DEFINIDO en "(?P<valor>CUENTA_COMO_NO_LOGRADO|SE_EXCLUYE_DEL_DENOMINADOR)")$'))
def _conjunto_con_otro_trato(ctx: Escenario, version: str, pendiente: str | None, valor: str | None) -> None:
    """Spec 023. El mismo conjunto de prueba con TRATO_SIN_EVIDENCIA PENDIENTE o con uno de los dos valores anteriores."""
    crear_conjunto_de_prueba(ctx, version, "PENDIENTE" if pendiente else "DEFINIDO", valor)
    assert ctx.uno("SELECT count(*) FROM abet.parametro_valor pv JOIN abet.conjunto_reglas cr USING (conjunto_reglas_id)"
                   " WHERE cr.version = %s AND pv.clave = 'TRATO_SIN_EVIDENCIA' AND pv.estado = %s AND"
                   " pv.valor_texto IS NOT DISTINCT FROM %s", version, "PENDIENTE" if pendiente else "DEFINIDO", valor) == 2


@given(parsers.re(r'el conjunto de reglas "(?P<version>[^"]+)" pasa TRATO_SIN_EVIDENCIA a DEFINIDO en "(?P<valor>[A-Z_]+)"'))
@when(parsers.re(r'el conjunto de reglas "(?P<version>[^"]+)" pasa TRATO_SIN_EVIDENCIA a DEFINIDO en "(?P<valor>[A-Z_]+)"'))
def _conjunto_cambia_de_trato(ctx: Escenario, version: str, valor: str) -> None:
    """Spec 023. Lo que hace el guion de US-297 con un conjunto de la base de prueba, sin tocar los otros parámetros."""
    cambiadas = ctx.api.dueno.execute(
        "UPDATE abet.parametro_valor pv SET estado = 'DEFINIDO', valor_texto = %s FROM abet.conjunto_reglas cr"
        " WHERE cr.conjunto_reglas_id = pv.conjunto_reglas_id AND cr.version = %s AND pv.clave = 'TRATO_SIN_EVIDENCIA'",
        (valor, version)).rowcount
    assert cambiadas == 2, cambiadas


@given(parsers.re(r'(?:que )?"(?P<correo>[^"]+)" tiene la sesión iniciada con rol "(?P<rol>[A-Z_]+)"'
                  r'(?: y acceso\.docente_seccion le asigna la sección (?P<numero>[0-9]+)'
                  r'(?: de "(?P<asignatura>[0-9]+)" en "(?P<periodo>[^"]+)")?)?'))
def _sesion_iniciada(ctx: Escenario, correo: str, rol: str, numero: str | None, asignatura: str | None,
                     periodo: str | None) -> None:
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [(rol, True)]
    if numero is not None:
        seccion = ctx.seccion_id(numero, asignatura or ASIGNATURA)
        assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE usuario_id = %s AND seccion_id = %s",
                       ctx.usuario_id(correo), seccion) == 1
    ctx.sesion(correo)
    # La ruta 12 de la spec 004 se pide con la cookie de quien inició la sesión al último.
    ctx.extras["con_sesion"] = correo
    if rol == "PROFESOR" and ctx.profesor is None:
        ctx.profesor = correo


# Spec 016. Las cuentas COORDINADOR de la base «doble_rol», que varios .feature de la spec nombran con las mismas frases.

@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene la sesión iniciada con rol "COORDINADOR" y alcance de la carrera AMB'))
def _sesion_de_la_direccion(ctx: Escenario, correo: str) -> None:
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("COORDINADOR", True)]
    assert ctx.filas("SELECT c.codigo FROM acceso.coordinacion_alcance ca JOIN abet.carrera c USING (carrera_id)"
                     " WHERE ca.usuario_id = %s", ctx.usuario_id(correo)) == [("AMB",)]
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given(parsers.re(r'que "(?P<correo>(?:coord\.450010|direccion\.amb)@example\.invalid)" tiene la sesión iniciada con rol "COORDINADOR"'))
def _sesion_de_una_coordinacion(ctx: Escenario, correo: str) -> None:
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [("COORDINADOR", True)]
    ctx.sesion(correo)
    ctx.extras["con_sesion"] = correo


@given(parsers.re(r'la sección (?P<numero>[0-9]+) no tiene ninguna carga'))
def _seccion_sin_carga(ctx: Escenario, numero: str) -> None:
    assert ctx.cuenta("carga", "seccion_id = %s", ctx.seccion_id(numero)) == 0


# Archivos y subidas previas

@given(parsers.re(r'(?P<que>una copia de "[^"]+" .+|un PDF inventado de una página con el nombre "[^"]+"'
                  r'|el mismo PDF con el nombre "[^"]+"|un \.xlsx inventado de .+'
                  r'|un contenedor OLE inventado sin cifrado con el nombre "[^"]+"'
                  r'|un zip inventado que no es un libro con el nombre "[^"]+"|un archivo vacío con el nombre "[^"]+")'))
def _archivo_descrito(ctx: Escenario, que: str) -> None:
    ctx.archivo = ctx.copia_de(que)


def _subido_antes(ctx: Escenario, quien: str, que: str, numero: str) -> Any:
    contenido, nombre = (ctx.copia_de(que) if que.startswith("una copia") else
                         (ctx.de_inventados(que.strip('"')), que.strip('"')))
    respuesta = ctx.subir(quien, contenido, nombre, numero)
    assert respuesta.status_code == 201, respuesta.text
    ctx.carga_previa = ctx.carga_id
    return respuesta


def _unico_profesor(ctx: Escenario, numero: str) -> str:
    """El profesor asignado a la sección de 450002, para una subida que no nombra quién sube y llega antes de toda
    sesión, como en los escenarios de 401 y 403 de semaforo.feature (spec 005)."""
    correos = [fila[0] for fila in ctx.filas(
        "SELECT u.correo FROM acceso.docente_seccion d JOIN acceso.usuario_autorizado u USING (usuario_id)"
        " WHERE d.seccion_id = %s", ctx.seccion_id(numero))]
    assert len(correos) == 1, f"la sección {numero} no tiene un único profesor asignado: {len(correos)}"
    return correos[0]


@given(parsers.re(r'que (?P<que>"[^"]+"|una copia de "[^"]+" .+?) está subid[oa](?: por "(?P<quien>[^"]+)")? '
                  r'a la sección (?P<numero>[0-9]+)(?: con respuesta 201(?: y su carga_id)?'
                  r'| y su carga está "(?P<estado>[A-Z]+)" con (?P<motivo>[A-Z_]+))'))
def _subido_a_la_seccion(ctx: Escenario, que: str, quien: str | None, numero: str, estado: str | None,
                         motivo: str | None) -> None:
    respuesta = _subido_antes(ctx, quien or ctx.profesor or _unico_profesor(ctx, numero), que, numero)
    if estado is not None:
        assert respuesta.json()["estado"] == estado
        assert ctx.cuenta("rechazo_fila", "carga_id = %s AND motivo = %s", ctx.carga_previa, motivo) >= 1
    ctx.antes = ctx.conteos()


# Dado, la subida con su análisis declarado (spec 005, US-49, T037)

def declarar_la_carga(ctx: Escenario, correo: str, numero: str) -> None:
    """Declara con declarar() de tests/cargas_de_prueba.py los registros de prueba de la sección en cada PI con
    calificados, como lo harían las rutas 15 y 16 (FR-017). La 412 usa los suyos y las demás, copias de la 410, los de
    la 410. Anota la carga en ctx.extras["declaradas"]."""
    assert ctx.carga_id is not None, ctx.respuesta.text
    registros = C.REGISTROS_DE_PRUEBA["412" if numero == "412" else "410"]
    C.declarar(ctx.api.dueno, ctx.carga_id, registros, correo=correo)
    ctx.extras.setdefault("declaradas", []).append(ctx.carga_id)


def declarada_antes_del_r17(ctx: Escenario, carga_id: int | None) -> None:
    """Declara la carga, si está PUBLICADA y todavía no tiene declaración, antes de que un escenario de las specs 001,
    003, 004 u 008 pida su R-17.

    Desde US-49 (spec 005, BR-R17-12) el R-17 sale solo con la declaración vigente completa, y la spec dice que esos
    escenarios «ahora declaran antes de descargar» (US-49 y T037). Sus .feature no lo nombran, así que este paso lo
    hace con declarar() de tests/cargas_de_prueba.py y los textos de prueba de cada PI. Una carga que no está
    PUBLICADA o que ya tiene una declaración no cambia, así que el 409 de una carga rechazada y el 403 de una ajena
    siguen como antes.
    """
    if carga_id is None:
        return
    estado = ctx.filas("SELECT c.estado, (SELECT count(*) FROM abet.mejora_declaracion d WHERE d.carga_id = c.carga_id)"
                       " FROM abet.carga c WHERE c.carga_id = %s", carga_id)
    if estado and estado[0] == ("PUBLICADA", 0):
        C.declarar(ctx.api.dueno, carga_id)


@given(parsers.re(r'que (?:"(?P<correo>[^"]+)" tiene subid[oa] (?P<que_de>"[^"]+"|una copia de "[^"]+" .+?)|'
                  r'(?P<que>"[^"]+"|una copia de "[^"]+" .+?) está subid[oa]) a la sección (?P<numero>[0-9]+) con '
                  r'respuesta 201 y su carga_id, con su análisis declarado'))
def _subido_y_declarado(ctx: Escenario, correo: str | None, que_de: str | None, que: str | None, numero: str) -> None:
    profesor = correo or _unico_profesor(ctx, numero)
    texto = que_de or que
    origen = re.fullmatch(r'una copia de "[^"]*_(?P<seccion>[0-9]{3})\.xlsx" .+', texto)
    if origen is not None and origen["seccion"] != numero:
        # semaforo.feature sube a la 411 una copia de la 410. La copia es la del curso de la sección que la recibe, así
        # que su hoja nombra esa sección, como el export de Blackboard de la 411, y el lector no la rechaza por
        # SECCION_NO_COINCIDE.
        contenido, nombre = ctx.copia_de(texto)
        export = ctx.generador.leer_export(contenido)
        export = ctx.generador.con_hoja(export, export.hoja.replace(f"_{origen['seccion']}_", f"_{numero}_"))
        respuesta = ctx.subir(profesor, _a_bytes(ctx, nombre, export), nombre, numero)
        assert respuesta.status_code == 201, respuesta.text
        ctx.carga_previa = ctx.carga_id
    else:
        respuesta = _subido_antes(ctx, profesor, texto, numero)
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    declarar_la_carga(ctx, profesor, numero)
    ctx.antes = ctx.conteos()


# Cuando, subidas

@when(parsers.re(
    r'(?P<quien>el profesor|"[^"]+") sube (?P<que>"[^"]+"|esa copia|ese archivo|otra vez "[^"]+"'
    r'|los mismos bytes con el nombre "[^"]+") a la sección (?P<numero>[0-9]+)'
    r'(?: con el campo multipart "(?P<campo>[a-z_]+)" igual a "(?P<valor>[^"]*)"'
    r'(?: y el parámetro de consulta "(?P<consulta>[a-z_]+=[^"]*)")?'
    r'| con el nombre de archivo multipart "(?P<enviado>.+)")?'))
def _sube(ctx: Escenario, quien: str, que: str, numero: str, campo: str | None, valor: str | None,
          consulta: str | None, enviado: str | None) -> None:
    correo = ctx.profesor if quien == "el profesor" else quien.strip('"')
    assert correo is not None
    if que in ("esa copia", "ese archivo"):
        assert ctx.archivo is not None, "el escenario no armó ningún archivo antes de subirlo"
        contenido, nombre = ctx.archivo
    elif que.startswith("los mismos bytes"):
        assert ctx.ultimo is not None
        contenido, nombre = ctx.ultimo[0], re.search(r'"([^"]+)"', que)[1]
    else:
        nombre = re.search(r'"([^"]+)"', que)[1]
        contenido = ctx.de_inventados(nombre)
    opciones: dict[str, Any] = {}
    if campo is not None:
        opciones["data"] = {campo: valor}
    if consulta is not None:
        clave, _, valor_consulta = consulta.partition("=")
        opciones["params"] = {clave: valor_consulta}
    ctx.subir(correo, contenido, enviado or nombre, numero, **opciones)


# Entonces, la respuesta

@then(parsers.re(
    r'la respuesta es (?P<codigo>[0-9]+)'
    r'(?: y su cuerpo trae estado "(?P<e1>[A-Z_]+)"'
    r'(?:, filas_leidas (?P<leidas>[0-9]+), filas_aceptadas (?P<aceptadas>[0-9]+) y filas_rechazadas (?P<rechazadas>[0-9]+)'
    r'| y el mensaje "(?P<mensaje>[^"]*)")?'
    r'| con estado "(?P<e2>[A-Z_]+)"'
    r'| con detail "(?P<detail>[^"]*)"'
    r'|(?P<constancia> y su cuerpo es la constancia de ese mismo carga_id)(?:, en estado "(?P<e3>[A-Z_]+)")?)?'))
def _la_respuesta_es(ctx: Escenario, codigo: str, e1: str | None, leidas: str | None, aceptadas: str | None,
                     rechazadas: str | None, mensaje: str | None, e2: str | None, detail: str | None,
                     constancia: str | None, e3: str | None) -> None:
    respuesta = ctx.respuesta
    assert respuesta.status_code == int(codigo), respuesta.text
    cuerpo = respuesta.json()
    if detail is not None:
        # El 422 que pide confirmar la sección y el 409 de la sección con carga publicada suman un solo campo más,
        # que nombra la sección 3.1 del contrato. Ningún otro error trae más que detail.
        assert cuerpo["detail"] == detail
        assert set(cuerpo) - {"detail"} <= CAMPOS_EXTRA_DE_UN_ERROR, cuerpo
    if e1 or e2:
        assert cuerpo["estado"] == (e1 or e2)
    if leidas is not None:
        assert (cuerpo["filas_leidas"], cuerpo["filas_aceptadas"], cuerpo["filas_rechazadas"]) == (
            int(leidas), int(aceptadas), int(rechazadas))
    if mensaje is not None:
        assert cuerpo["mensaje"] == mensaje
    if constancia is not None:
        assert ctx.carga_previa is not None and cuerpo["carga_id"] == ctx.carga_previa
        leida = ctx.sesion(ctx.profesor).get(f"/api/cargas/{ctx.carga_previa}")
        assert leida.status_code == 200 and leida.json() == cuerpo
        if e3 is not None:
            assert cuerpo["estado"] == e3


@then(parsers.re(r'el cuerpo trae el mensaje "(?P<mensaje>[^"]*)"'))
def _cuerpo_mensaje(ctx: Escenario, mensaje: str) -> None:
    assert ctx.cuerpo()["mensaje"] == mensaje


@then(parsers.re(r'el cuerpo de la respuesta no contiene el texto "(?P<texto>[^"]*)"'))
def _cuerpo_sin_texto(ctx: Escenario, texto: str) -> None:
    assert texto not in ctx.respuesta.text


@then(parsers.re(r'el cuerpo de la respuesta trae el rechazo con fila (?P<fila>[0-9]+), PI "(?P<pi>[0-9.]*)", motivo '
                 r'"(?P<motivo>[A-Z_]+)"(?: y el mensaje "(?P<mensaje>[^"]+)")?'))
def _cuerpo_trae_el_rechazo(ctx: Escenario, fila: str, pi: str, motivo: str, mensaje: str | None) -> None:
    """Un rechazo del cuerpo con esa fila, ese PI y ese motivo. PI "" es un rechazo sin PI, que el cuerpo trae nulo."""
    rechazos = ctx.cuerpo()["rechazos"]
    assert any(r["fila"] == int(fila) and r["pi"] == (pi or None) and r["motivo"] == motivo
               and (mensaje is None or r["mensaje"] == mensaje) for r in rechazos), rechazos


_COLUMNAS_DE_ARCHIVO = r'(?:nombre_archivo|hoja|filas_de_datos|tipo_fuente)'
_VALOR_DE_ARCHIVO = r'(?:"[^"]*"|[0-9]+|nula)'


@then(parsers.re(rf'abet\.archivo_origen tiene (?P<n>[0-9]+) filas? con (?P<pares>{_COLUMNAS_DE_ARCHIVO} {_VALOR_DE_ARCHIVO}'
                 rf'(?:(?:, | y ){_COLUMNAS_DE_ARCHIVO} {_VALOR_DE_ARCHIVO})*)'))
def _archivo_origen_con(ctx: Escenario, n: str, pares: str) -> None:
    """Filas de abet.archivo_origen con esos valores. «hoja nula» es la hoja de un export de texto (spec 003, US-34)."""
    donde, valores = [], []
    for columna, valor in re.findall(rf'({_COLUMNAS_DE_ARCHIVO}) ({_VALOR_DE_ARCHIVO})', pares):
        if valor == "nula":
            donde.append(f"{columna} IS NULL")
        else:
            donde.append(f"{columna} = %s")
            valores.append(int(valor) if columna == "filas_de_datos" else valor.strip('"'))
    assert ctx.cuenta("archivo_origen", " AND ".join(donde), *valores) == int(n)


# Entonces, lo que gana o no gana la base

def tablas_de(lista: str) -> list[tuple[str, str]]:
    """Esquema y nombre de cada tabla de una lista como «abet.carga, abet.medicion y acceso.sesion»."""
    return re.findall(r"\b(abet|acceso)\.(\w+)", lista)


# Tablas de abet y, desde la spec 008, de acceso (T013), como «acceso.usuario_autorizado y acceso.coordinacion_alcance».
TABLA = r"(?:abet|acceso)\.\w+"
LISTA = rf"{TABLA}(?:(?:, | y ){TABLA})*"


@then(parsers.re(rf'(?P<lista>{LISTA}) no ganan ninguna fila'))
def _no_ganan(ctx: Escenario, lista: str) -> None:
    ahora = ctx.conteos()
    for esquema, tabla in tablas_de(lista):
        clave = tabla if esquema == "abet" else f"{esquema}.{tabla}"
        assert clave in ctx.antes, f"el escenario no tomó el conteo previo de {esquema}.{tabla}, que da ctx.conteos()"
        assert ahora[clave] == ctx.antes[clave], f"{esquema}.{tabla} cambió de {ctx.antes[clave]} a {ahora[clave]} filas"


@then(parsers.re(rf'(?P<lista>{LISTA}) no gana ninguna fila'))
def _no_gana(ctx: Escenario, lista: str) -> None:
    _no_ganan(ctx, lista)


@then(parsers.re(r'abet\.(?P<tabla>\w+) gana (?P<n>[0-9]+) sola fila'))
def _gana(ctx: Escenario, tabla: str, n: str) -> None:
    assert ctx.api.conteos()[tabla] - ctx.antes[tabla] == int(n)


@then(parsers.re(rf'(?P<lista>{LISTA}) no tienen? filas de esa carga'))
def _sin_filas_de_la_carga(ctx: Escenario, lista: str) -> None:
    assert ctx.carga_id is not None
    for esquema, tabla in tablas_de(lista):
        assert esquema == "abet", f"{esquema}.{tabla} no guarda filas de una carga"
        assert ctx.cuenta(tabla, "carga_id = %s", ctx.carga_id) == 0, tabla


@then(parsers.re(r'ninguna carga queda en estado "EN_CURSO"'))
def _ninguna_en_curso(ctx: Escenario) -> None:
    assert ctx.cuenta("carga", "estado = 'EN_CURSO'") == 0


# Entonces, consultas de control Q01 a Q14 y, desde la spec 008, Q18 a Q21

# controles_neon.sql trae siempre Q01 a Q14 y admite Q16 y Q17 de la spec 005, Q18 a Q21 de la spec 008 (FR-021),
# Q22 de la spec 016, Q23 de la spec 017, Q24 de la spec 018 y Q26 de la spec 022 (Q25 es informativa y no lleva \set).
# Q15 vive solo en db/pruebas/pruebas.sql.
CONTROLES_OBLIGATORIOS = tuple(f"Q{n:02d}" for n in range(1, 15))
CONTROLES_ADMITIDOS = frozenset(CONTROLES_OBLIGATORIOS) | {f"Q{n:02d}" for n in range(16, 25)} | {"Q26", "Q27", "Q28"}
CONTROL = r"Q[0-9]{2}(?: a Q[0-9]{2})?"


def consultas_de_control() -> dict[str, str]:
    """Consultas de controles_neon.sql, copia literal de las de db/pruebas/pruebas.sql."""
    texto = CONTROLES.read_text(encoding="utf-8")
    bloques = re.findall(r"\\echo '(Q[0-9]{2})\.[^\n]*\n((?:(?!\\echo).)*?);\n\\set q[0-9]{2} :ROW_COUNT", texto, flags=re.S)
    return {nombre: consulta.strip() for nombre, consulta in bloques}


def controles_de(lista: str) -> list[str]:
    """Consultas de una lista como «Q01 a Q14 y Q18 a Q21» o «Q05 y Q18», en el orden en que la lista las nombra."""
    nombres = []
    for desde, hasta in re.findall(r"Q([0-9]{2})(?: a Q([0-9]{2}))?", lista):
        if hasta:
            assert int(desde) < int(hasta), f"el rango Q{desde} a Q{hasta} no va de menor a mayor"
            nombres += [f"Q{n:02d}" for n in range(int(desde), int(hasta) + 1)]
        else:
            nombres.append(f"Q{desde}")
    return nombres


def exigir_controles(consultas: dict[str, str], pedidas: list[str]) -> None:
    """controles_neon.sql con Q01 a Q14, solo consultas admitidas y cada consulta que pide el escenario."""
    faltan = [nombre for nombre in CONTROLES_OBLIGATORIOS if nombre not in consultas]
    assert not faltan, f"controles_neon.sql: faltan {' y '.join([', '.join(faltan[:-1]), faltan[-1]] if faltan[:-1] else faltan)}"
    for nombre in sorted(consultas):
        assert nombre in CONTROLES_ADMITIDOS, f"{nombre} no es una consulta de controles_neon.sql"
    for nombre in pedidas:
        assert nombre in consultas, f"{nombre} no está en controles_neon.sql"


@then(parsers.re(rf'(?:la consulta|las consultas) de control (?P<lista>{CONTROL}(?:(?:, | y ){CONTROL})*) devuelven? 0 filas'))
def _controles_en_cero(ctx: Escenario, lista: str) -> None:
    consultas, pedidas = consultas_de_control(), controles_de(lista)
    exigir_controles(consultas, pedidas)
    for nombre in pedidas:
        assert ctx.filas(consultas[nombre]) == [], f"{nombre} devuelve filas"


# Conexión directa con el rol de la aplicación y violaciones de restricciones

@given(parsers.re(r'(?:que )?la base tiene aplicado db/plataforma/neon/guardia_datos_inventados\.sql'))
def _guardia_aplicada(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM pg_constraint WHERE conname = 'ck_estudiante_codigo_inventado'"
                   " AND convalidated") == 1


def _abrir_directa(ctx: Escenario) -> None:
    conexion = make_conninfo(ctx.api.base.conexion, user=ctx.api.base.rol_app)
    ctx.directa = ctx.pila.enter_context(psycopg.connect(conexion, autocommit=True))
    assert ctx.directa.execute("SELECT current_user").fetchone()[0] == ctx.api.base.rol_app


@given(parsers.re(r'una conexión directa con el rol abet_app'))
def _conexion_directa(ctx: Escenario) -> None:
    _abrir_directa(ctx)


@given(parsers.re(r'una conexión directa con el rol abet_app y una carga EN_CURSO de la sección (?P<numero>[0-9]+)'
                  r'(?: con un archivo de filas_de_datos (?P<filas>[0-9]+))?'))
def _conexion_con_carga_en_curso(ctx: Escenario, numero: str, filas: str | None) -> None:
    _abrir_directa(ctx)
    seccion = ctx.seccion_id(numero)
    carrera, reglas = ctx.filas(
        "SELECT (SELECT pm.carrera_id FROM abet.plan_medicion pm JOIN abet.seccion s"
        " ON s.asignatura_id = pm.asignatura_id AND s.periodo_id = pm.periodo_id WHERE s.seccion_id = %s LIMIT 1),"
        " (SELECT conjunto_reglas_id FROM abet.conjunto_reglas WHERE version = %s AND carrera_id = (SELECT carrera_id FROM abet.carrera WHERE codigo = 'AMB'))", seccion, A.REGLAS)[0]
    de_datos = int(filas or 11)
    archivo = ctx.directa.execute(
        "INSERT INTO abet.archivo_origen (sha256, nombre_archivo, hoja, filas_de_datos)"
        " VALUES (%s, 'archivo_de_prueba.xlsx', 'Hoja_de_prueba', %s) RETURNING archivo_id",
        (secrets.token_hex(32), de_datos)).fetchone()[0]
    ctx.carga_id = ctx.directa.execute(
        "INSERT INTO abet.carga (seccion_id, archivo_id, filas_de_datos, carrera_id, conjunto_reglas_id,"
        " programa_version) VALUES (%s, %s, %s, %s, %s, 'prueba') RETURNING carga_id",
        (seccion, archivo, de_datos, carrera, reglas)).fetchone()[0]


@when(parsers.re(r'esa conexión inserta en abet\.estudiante el código "(?P<codigo>[0-9]+)"'))
def _inserta_estudiante(ctx: Escenario, codigo: str) -> None:
    ctx.antes = ctx.api.conteos()
    ctx.intentar("INSERT INTO abet.estudiante (codigo) VALUES (%s)", codigo)


@then(parsers.re(r'la base rechaza (?:la inserción|el cambio) por la restricción "(?P<restriccion>[a-z0-9_]+)"'))
def _base_rechaza(ctx: Escenario, restriccion: str) -> None:
    assert ctx.error_directo is not None, "la base aceptó la sentencia"
    assert ctx.error_directo.diag.constraint_name == restriccion, ctx.error_directo.diag.constraint_name


@then(parsers.re(r'abet\.estudiante no tiene el código "(?P<codigo>[0-9]+)"'))
def _sin_codigo(ctx: Escenario, codigo: str) -> None:
    assert ctx.cuenta("estudiante", "codigo = %s", codigo) == 0


@then(parsers.re(r'abet\.estudiante tiene el código "(?P<codigo>[0-9]+)"'))
def _con_codigo(ctx: Escenario, codigo: str) -> None:
    assert ctx.cuenta("estudiante", "codigo = %s", codigo) == 1


# Entonces, cuántas cargas tiene una sección

@then(parsers.re(r'la sección (?P<numero>[0-9]+) no tiene ninguna carga "(?P<estado>[A-Z]+)"'))
def _seccion_sin_carga_en_estado(ctx: Escenario, numero: str, estado: str) -> None:
    assert ctx.cuenta("carga", "seccion_id = %s AND estado = %s", ctx.seccion_id(numero), estado) == 0


@then(parsers.re(r'la sección (?P<numero>[0-9]+) no tiene ninguna carga'))
def _seccion_sin_ninguna_carga(ctx: Escenario, numero: str) -> None:
    assert ctx.cuenta("carga", "seccion_id = %s", ctx.seccion_id(numero)) == 0


# Spec 004, los pasos que repiten resultados.feature y alcance_y_privacidad.feature

EXPORTS_DE_VARIAS = {
    ("450002", "412"): "sintetico_20262_450002_412.xlsx",
    ("450010", "410"): "sintetico_20262_450010_410.xlsx",
    ("450010", "412"): "sintetico_20262_450010_412.xlsx",
}
ASIGNADAS = {
    "docente410@example.invalid": {("450002", "410")},
    "docente411@example.invalid": {("450002", "411")},
    "docente.varias@example.invalid": set(EXPORTS_DE_VARIAS),
}


@given('acceso.docente_seccion asigna la sección 410 de "450002" a "docente410@example.invalid", la 411 de "450002" a '
       '"docente411@example.invalid" y la 412 de "450002" y las secciones 410 y 412 de "450010" a '
       '"docente.varias@example.invalid", y no tiene filas de "coordinacion@example.invalid"')
def _asignaciones_de_la_spec_004(ctx: Escenario) -> None:
    filas = ctx.filas("SELECT u.correo, a.codigo, s.numero FROM acceso.docente_seccion d"
                      " JOIN acceso.usuario_autorizado u USING (usuario_id) JOIN abet.seccion s USING (seccion_id)"
                      " JOIN abet.asignatura a USING (asignatura_id)")
    asignadas: dict[str, set[tuple[str, str]]] = {}
    for correo, asignatura, numero in filas:
        asignadas.setdefault(correo, set()).add((asignatura, numero))
    assert asignadas == ASIGNADAS, asignadas


@given("ninguna de las cinco secciones de 2026-2 tiene cargas")
def _cinco_secciones_sin_cargas(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.periodo p USING (periodo_id)"
                   " WHERE p.codigo = '2026-2'") == 5
    assert ctx.cuenta("carga") == 0


@given(parsers.re(r'que "(?P<correo>[^"]+)" tiene publicadas sus tres secciones'))
def _tres_secciones_publicadas(ctx: Escenario, correo: str) -> None:
    for (asignatura, numero), nombre in EXPORTS_DE_VARIAS.items():
        respuesta = ctx.subir(correo, ctx.de_inventados(nombre), nombre, numero, asignatura)
        assert respuesta.status_code == 201, respuesta.text
        assert respuesta.json()["estado"] == "PUBLICADA", respuesta.json()["estado"]
        ctx.extras.setdefault("cargas_de", {})[(asignatura, numero)] = respuesta.json()["carga_id"]


@given(parsers.re(r'que la sección (?P<numero>[0-9]+) de "(?P<asignatura>[0-9]+)" tiene una carga PUBLICADA de '
                  r'"(?P<nombre>[^"]+)", subida por "(?P<quien>[^"]+)"'))
def _seccion_con_carga_publicada(ctx: Escenario, numero: str, asignatura: str, nombre: str, quien: str) -> None:
    respuesta = ctx.subir(quien, ctx.de_inventados(nombre), nombre, numero, asignatura)
    assert respuesta.status_code == 201, respuesta.text
    assert respuesta.json()["estado"] == "PUBLICADA", respuesta.json()["estado"]
    ctx.extras.setdefault("cargas_de", {})[(asignatura, numero)] = respuesta.json()["carga_id"]


def pedir_resultados(ctx: Escenario, periodo: str, **parametros: Any) -> Any:
    """GET /api/resultados con la cookie de quien inició la sesión al último, o sin cookie si el escenario lo pide."""
    if ctx.extras.get("sin_cookie"):
        cliente = ctx.api.cliente()
    else:
        assert "con_sesion" in ctx.extras, "el escenario todavía no inició ninguna sesión"
        cliente = ctx.sesion(ctx.extras["con_sesion"])
    ctx.respuesta = cliente.get("/api/resultados", params={"periodo": periodo, **parametros})
    return ctx.respuesta


@when(parsers.re(r'se envía GET /api/resultados\?periodo=(?P<periodo>[0-9]+-[0-9]+)'))
def _pide_resultados(ctx: Escenario, periodo: str) -> None:
    pedir_resultados(ctx, periodo)


@when(parsers.re(r'se envía GET /api/cargas/\{carga_id\}/indicadores'))
def _pide_indicadores_015(ctx: Escenario) -> None:
    """La ruta 13 de la carga de la subida, con la cookie de quien inició la sesión al último (spec 015)."""
    assert ctx.carga_id is not None, "el escenario no tiene carga_id"
    ctx.pedir(f"/api/cargas/{ctx.carga_id}/indicadores")


# Spec 006, los pasos que repiten programacion_docente.feature y secciones_sin_docente.feature

ENCABEZADOS_006 = ("periodo", "asignatura", "seccion", "correo", "curso_blackboard")
ARCHIVO_BASE_006 = (
    ("2026-2", "450002", "410", "docente410@example.invalid", "SINTETICO_20262_450002_410"),
    ("2026-2", "450002", "411", "docente411@example.invalid", "SINTETICO_20262_450002_411"),
)
NOMBRE_006 = "programacion_20262_inventada.csv"


@dataclass
class ArchivoDeProgramacion:
    """Encabezados y filas de datos del archivo de un escenario de la spec 006. La fila 2 es la primera de datos."""

    encabezados: list[str] = field(default_factory=lambda: list(ENCABEZADOS_006))
    filas: list[list[str]] = field(default_factory=lambda: [list(fila) for fila in ARCHIVO_BASE_006])

    def a_bytes(self) -> bytes:
        salida = io.StringIO(newline="")
        escritor = csv.writer(salida, lineterminator="\r\n")
        escritor.writerow(self.encabezados)
        escritor.writerows(self.filas)
        return salida.getvalue().encode("utf-8")


def archivo_006(ctx: Escenario) -> ArchivoDeProgramacion:
    """Archivo del escenario, que nace como el archivo base y cambia con los pasos que lo describen."""
    return ctx.extras.setdefault("archivo_006", ArchivoDeProgramacion())


def escribir_archivo_006(ctx: Escenario, archivo: ArchivoDeProgramacion, carpeta: Path | None = None) -> Path:
    """Escribe el archivo en tmp_path, o en carpeta, y nunca dentro de tests/datos_inventados/."""
    destino = (carpeta or ctx.request.getfixturevalue("tmp_path")) / NOMBRE_006
    destino.write_bytes(archivo.a_bytes())
    return destino


def tres_tablas_006(ctx: Escenario) -> dict[str, list[tuple[Any, ...]]]:
    """Filas completas de abet.seccion, acceso.usuario_autorizado y acceso.docente_seccion, más las credenciales."""
    return {
        "seccion": ctx.filas("SELECT * FROM abet.seccion ORDER BY seccion_id"),
        "usuario_autorizado": ctx.filas("SELECT * FROM acceso.usuario_autorizado ORDER BY usuario_id"),
        "docente_seccion": ctx.filas("SELECT * FROM acceso.docente_seccion ORDER BY docente_seccion_id"),
        "credencial": ctx.filas("SELECT usuario_id FROM acceso.credencial ORDER BY usuario_id"),
    }


def correr_guion_006(ctx: Escenario, *argumentos: str, aplicar: bool = False, entorno: dict[str, str] | None = None,
                     guion: Path | None = None) -> Any:
    """Corre el guion contra la copia del escenario y guarda su corrida y las tres tablas de antes.

    Sin argumentos, el guion recibe --periodo 2026-2 y el archivo del escenario escrito en tmp_path. El entorno
    sale de tests/cargas_de_prueba.entorno_de_programacion(), que fija PGHOST, PGPORT, PGUSER y PGDATABASE de la
    copia y exige el clúster desechable, así que el guion nunca cae en localhost:5432.
    """
    if not argumentos:
        argumentos = ("--periodo", "2026-2", "--archivo", str(escribir_archivo_006(ctx, archivo_006(ctx))))
    if aplicar:
        argumentos = (*argumentos, "--aplicar")
    ctx.extras["antes_006"] = tres_tablas_006(ctx)
    corrida = C.correr_programacion(entorno or C.entorno_de_programacion(ctx.api.base.nombre), *argumentos,
                                    guion=guion or C.GUION_006)
    ctx.extras["corrida_006"] = corrida
    return corrida


@given("una base desechable de partida de la spec 006, en PostgreSQL 18 con las migraciones V1_01 a V1_11, la "
       "vigencia de AMB-2026 en 2026-2 y el plan de medición de 450002 y 450010, sin secciones ni profesores")
def _base_de_partida_006(ctx: Escenario) -> None:
    armar_base_de_partida_006(ctx)


def armar_base_de_partida_006(ctx: Escenario) -> None:
    """Base de la variante «programacion», con la vigencia, el plan y ningún profesor, que repiten las specs 006 y 010."""
    ctx.crear_base("programacion")
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"
    assert ctx.uno("SELECT count(*) FROM pg_constraint WHERE conname = 'ck_plan_medicion_descripcion'") == 1, \
        "falta la migración V1_11"
    assert ctx.filas("SELECT cv.codigo FROM abet.catalogo_vigencia v JOIN abet.catalogo_version cv"
                     " USING (catalogo_version_id) JOIN abet.periodo pe ON pe.periodo_id = v.periodo_id"
                     " WHERE pe.codigo = '2026-2'") == [("AMB-2026",)]
    planes = ctx.filas("SELECT a.codigo, string_agg(p.codigo, ',' ORDER BY p.codigo) FROM abet.plan_medicion pm"
                       " JOIN abet.asignatura a USING (asignatura_id) JOIN abet.pi p USING (pi_id)"
                       " JOIN abet.periodo pe ON pe.periodo_id = pm.periodo_id WHERE pe.codigo = '2026-2'"
                       " GROUP BY a.codigo ORDER BY a.codigo")
    assert planes == [("450002", "5.1,5.2,5.3"), ("450010", "2.1,2.2,5.1")], planes
    assert ctx.uno("SELECT count(*) FROM abet.seccion") == 0
    assert ctx.uno("SELECT count(*) FROM acceso.usuario_autorizado WHERE rol = 'PROFESOR'") == 0
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion") == 0


@given(parsers.re(r'"(?P<correo>[^"]+)" activo con rol "(?P<rol>[A-Z]+)" y sin secciones en acceso\.docente_seccion'))
def _activo_sin_secciones_006(ctx: Escenario, correo: str, rol: str) -> None:
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [(rol, True)]
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE usuario_id = %s", ctx.usuario_id(correo)) == 0


@given(parsers.re(r'que el administrador corrió el guion con el archivo base y con --aplicar'))
def _guion_aplicado_006(ctx: Escenario) -> None:
    corrida = correr_guion_006(ctx, "--periodo", "2026-2", "--archivo",
                               str(escribir_archivo_006(ctx, ArchivoDeProgramacion())), aplicar=True)
    assert corrida.returncode == 0, corrida.stdout + corrida.stderr
    assert corrida.stdout.splitlines()[-1] == "Cambios guardados.", corrida.stdout


# Spec 008. Base desechable, cuentas con alcance y escenarios @playwright (T013 de su tasks.md)

# Piezas que pide cada forma de la base de la spec 008, con la tarea que construye cada una.
_PIEZAS_DE_QUIMICA = (("db/migration/V1_12__*.sql", "T020"), ("db/migration/V1_13__*.sql", "T021"),
                      ("db/migration/V1_14__*.sql", "T023"), ("db/datos/alcance_coordinacion_ambiental.sql", "T023"),
                      ("db/datos/quimica_2026_1_inventado.sql", "T024"))
_PIEZAS_DEL_PLAN = (*_PIEZAS_DE_QUIMICA, ("db/datos/plan_quimica_2026_1.sql", "T022"))
_PIEZAS_DEL_CATALOGO = (("db/referencia/industrial_2026.json", "T026"), ("db/herramientas/generar_v1_12.py", "T020"))
# Cada forma de los Antecedentes de la spec 008 y su variante. La del R-17 nombra la descripción de prueba, que es la
# misma del plan, así que usa su plantilla. El catálogo parte de V1_11 con la referencia de 7 SO, 21 PI y 53
# asignaturas, 15 de ellas ya en AMB-2026 (cambio fechado del 2026-11-23 en spec.md).
FORMAS_DE_LA_BASE_008 = (
    (r"con los datos de periodo_2026_2_inventado\.sql y quimica_2026_1_inventado\.sql", "quimica", _PIEZAS_DE_QUIMICA),
    (r"con el plan de 5643 en 2026-1 y los datos de quimica_2026_1_inventado\.sql", "quimica_plan", _PIEZAS_DEL_PLAN),
    # Cambio del 2026-11-23 (T030 y T033). Los Antecedentes de alcance_coordinacion.feature y periodo_elegido.feature
    # suman el plan, porque una carga PUBLICADA de la 701 lo exige y sin la vigencia de IND-2026 en 2026-1 el escenario
    # de la coordinación de Ambiental no probaría nada.
    (r"con el plan de 5643 en 2026-1 y los datos de periodo_2026_2_inventado\.sql y quimica_2026_1_inventado\.sql",
     "quimica_plan", _PIEZAS_DEL_PLAN),
    (rf'con el plan de 5643 en 2026-1 para "IND" con el PI 6\.1, el instrumento «Portafolio 3» y la descripción '
     rf'"{re.escape(DESCRIPCION_DE_PRUEBA)}"', "quimica_plan", _PIEZAS_DEL_PLAN),
    (r"con las migraciones V1_01 a V1_11 y la referencia db/referencia/industrial_2026\.json de 7 SO, 21 PI y 53 "
     r"asignaturas, 15 de ellas también en AMB-2026", "catalogo_industrial", _PIEZAS_DEL_CATALOGO),
)


def forma_de_la_base_008(resto: str) -> tuple[str, tuple[tuple[str, str], ...]]:
    """Variante y piezas de una forma de la base de la spec 008. Una forma desconocida no adivina su base."""
    for patron, variante, piezas in FORMAS_DE_LA_BASE_008:
        if re.fullmatch(patron, resto):
            return variante, piezas
    raise AssertionError(f"la base de la spec 008 «{resto}» no tiene variante en conftest.py")


def piezas_que_faltan(piezas: tuple[tuple[str, str], ...], raiz: Path = RAIZ) -> list[str]:
    """Archivos que una forma de la base pide y que todavía no están en el repositorio, con su tarea."""
    return [f"{patron} ({tarea})" for patron, tarea in piezas if not list(raiz.glob(patron))]


@given(parsers.re(r'una base desechable de la spec 008 (?P<resto>con .+)'))
def _base_de_la_spec_008(ctx: Escenario, resto: str) -> None:
    variante, piezas = forma_de_la_base_008(resto)
    faltan = piezas_que_faltan(piezas)
    assert not faltan, f"la base de la spec 008 espera {', '.join(faltan)}"
    ctx.crear_base(variante)
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"


@given(parsers.re(r'"(?P<correo>[^"]+)" con rol "(?P<rol>[A-Z_]+)", activo y con alcance de '
                  r'(?:la carrera "(?P<carrera>[A-Z]+)"|la asignatura "(?P<asignatura>[0-9]+)" en "(?P<periodo>[^"]+)")'))
def _con_alcance(ctx: Escenario, correo: str, rol: str, carrera: str | None, asignatura: str | None,
                 periodo: str | None) -> None:
    """Cuenta activa con su fila de acceso.coordinacion_alcance (V1_14), que siembran los guiones de datos."""
    assert ctx.filas("SELECT rol, activo FROM acceso.usuario_autorizado WHERE correo = %s", correo) == [(rol, True)]
    if carrera is not None:
        filas = ctx.uno("SELECT count(*) FROM acceso.coordinacion_alcance ca JOIN acceso.usuario_autorizado u"
                        " USING (usuario_id) JOIN abet.carrera c USING (carrera_id)"
                        " WHERE u.correo = %s AND c.codigo = %s AND ca.asignatura_id IS NULL", correo, carrera)
    else:
        filas = ctx.uno("SELECT count(*) FROM acceso.coordinacion_alcance ca JOIN acceso.usuario_autorizado u"
                        " USING (usuario_id) JOIN abet.asignatura a USING (asignatura_id)"
                        " JOIN abet.periodo p USING (periodo_id) WHERE u.correo = %s AND a.codigo = %s"
                        " AND p.codigo = %s AND ca.carrera_id IS NULL", correo, asignatura, periodo)
    assert filas == 1, f"{correo} no tiene una sola fila de alcance de {carrera or asignatura}"


# Spec 009. Base y cargas del resumen del curso (T014 de su tasks.md)

FORMAS_DE_LA_BASE_009 = (
    (r"con el plan de 5643 en 2026-1 y los datos inventados de Química", "resumen_curso", _PIEZAS_DEL_PLAN),
)
# Niveles de las tres secciones del primer escenario de resumen_del_curso.feature, con un alumno sin evidencia en la 703.
NIVELES_DEL_PRIMER_ESCENARIO_009 = {"701": ((1, 2, 4, 3), 0), "702": ((0, 1, 5, 4), 0), "703": ((2, 4, 4, 3), 1)}


def forma_de_la_base_009(resto: str) -> tuple[str, tuple[tuple[str, str], ...]]:
    """Variante y piezas de una forma de la base de la spec 009. Una forma desconocida no adivina su base."""
    for patron, variante, piezas in FORMAS_DE_LA_BASE_009:
        if re.fullmatch(patron, resto):
            return variante, piezas
    raise AssertionError(f"la base de la spec 009 «{resto}» no tiene variante en conftest.py")


@given(parsers.re(r'una base desechable de la spec 009 (?P<resto>con .+)'))
def _base_de_la_spec_009(ctx: Escenario, resto: str) -> None:
    variante, piezas = forma_de_la_base_009(resto)
    faltan = piezas_que_faltan(piezas)
    assert not faltan, f"la base de la spec 009 espera {', '.join(faltan)}"
    ctx.crear_base(variante)
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"


def publicar_seccion_de_quimica(ctx: Escenario, numero: str, niveles: tuple[int, int, int, int],
                                sin_evidencia: int = 0, *, conjunto: str = C.BORRADOR,
                                reemplaza: int | None = None, estado: str = "PUBLICADA") -> int:
    """Carga PUBLICADA inventada de una sección de 5643 en 2026-1 con el PI 6.1 y los alumnos de «los niveles [a, b, c, d]».

    Los códigos son del rango 99 y distintos en cada sección, la carga es de IND con el conjunto de reglas dado (el
    borrador de Industrial por omisión) y la sube el profesor de la sección, salvo en la 704, que no tiene. Una sección
    que no existe, o que ya tiene una carga PUBLICADA sin que se diga cuál reemplaza, hace fallar el paso. estado deja la
    carga en otro estado, como RECHAZADA, para las pruebas de la sección sin carga publicada.
    """
    seccion = ctx.filas("SELECT s.seccion_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                        " JOIN abet.periodo pe ON pe.periodo_id = s.periodo_id"
                        " WHERE a.codigo = '5643' AND pe.codigo = '2026-1' AND s.numero = %s", numero)
    assert seccion, f"la sección {numero} de 5643 no existe en 2026-1"
    if reemplaza is None and estado == "PUBLICADA":
        assert ctx.cuenta("carga", "seccion_id = %s AND estado = 'PUBLICADA'", seccion[0][0]) == 0, \
            f"la sección {numero} ya tiene una carga PUBLICADA"
    intento = ctx.cuenta("carga", "seccion_id = %s", seccion[0][0])
    carga = C.publicar(
        ctx.api.dueno, asignatura="5643", numero=numero, pis=("6.1",), periodo="2026-1", carrera="IND",
        conjunto=conjunto, reemplaza=reemplaza, estado=estado,
        subida_por=f"docente{numero}@example.invalid" if numero in ("701", "702", "703") else None,
        filas=C.filas_por_nivel(niveles, desde=99200000 + int(numero) * 100, sin_evidencia=sin_evidencia),
        nombre_archivo=f"resumen_curso_{numero}_{intento}.xlsx")
    ctx.extras.setdefault("cargas", {})[numero] = carga
    return carga


@given(parsers.re(r'la (?P<numero>70[1-4]) publicada con los niveles '
                  r'\[(?P<niveles>[0-9]+(?:, [0-9]+){3})\](?P<sin> y un alumno sin evidencia)?'))
def _publicada_con_niveles(ctx: Escenario, numero: str, niveles: str, sin: str | None) -> None:
    conteos = tuple(int(n) for n in niveles.split(", "))
    publicar_seccion_de_quimica(ctx, numero, conteos, 1 if sin else 0)  # type: ignore[arg-type]


@given(parsers.re(r'la 701, la 702 y la 703 publicadas con los niveles del (?:primer escenario|escenario anterior) '
                  r'y la 704 sin carga'))
def _tres_publicadas_del_primer_escenario(ctx: Escenario) -> None:
    ctx.publicar_las_tres_del_primer_escenario()
    assert ctx.cuenta("carga", "seccion_id = %s", ctx.seccion_de("704")) == 0


@when(parsers.re(r'corre la consulta de control (?P<control>Q(?:18|19|20|21))$'))
def _corre_control_008(ctx: Escenario, control: str) -> None:
    """Consulta de control nueva de la spec 008 (FR-021), leída de controles_neon.sql, sobre la base del escenario."""
    consultas = consultas_de_control()
    exigir_controles(consultas, [control])
    ctx.extras["control"] = ctx.filas(consultas[control])


def registrar_playwright(nodo: Any, escenario: str, etiquetas: set[str], cubiertos: dict[str, list[str]],
                         texto: str) -> None:
    """Deja constancia de un paso de un escenario @playwright y de las pruebas de e2e/ del Front que lo comprueban."""
    assert "playwright" in etiquetas, f"«{escenario}» no lleva @playwright"
    pruebas = cubiertos.get(escenario)
    assert pruebas, f"el escenario «{escenario}» no tiene pruebas de e2e/ anotadas"
    ajenas = [prueba for prueba in pruebas if not prueba.startswith("e2e/")]
    assert not ajenas, f"«{escenario}» anota pruebas fuera de e2e/: {'; '.join(ajenas)}"
    nodo.user_properties.append(("delegado_a_playwright", f"{texto} → {'; '.join(pruebas)}"))


def delegar_a_playwright(request: pytest.FixtureRequest, cubiertos: dict[str, list[str]], texto: str) -> None:
    """registrar_playwright() con el escenario que pytest-bdd arma para la prueba en curso."""
    plantilla = scenario_wrapper_template_registry[request.node.function]
    registrar_playwright(request.node, plantilla.name, set(plantilla.tags), cubiertos, texto)


# Spec 010. Antecedentes de sus cuatro .feature y archivo base con nombres (T014 de su tasks.md)

# Piezas que pide cada forma de la base de la spec 010, con la tarea que construye cada una.
MIGRACION_V1_16 = ("db/migration/V1_16__*.sql", "T020")
NOMBRES_INVENTADOS_010 = {
    "docente410@example.invalid": "Profesor Inventado Cuatrocientos Diez",
    "docente411@example.invalid": "Profesor Inventado Cuatrocientos Once",
    "docente701@example.invalid": "Profesor Inventado Setecientos Uno",
    "docente702@example.invalid": "Profesor Inventado Setecientos Dos",
    "docente703@example.invalid": "Profesor Inventado Setecientos Tres",
}
NOMBRES_DE_LA_PROGRAMACION_010 = ("Profesor Inventado Cuatrocientos Diez", "Profesor Inventado Cuatrocientos Once")


def piezas_de_la_spec_010_que_faltan(raiz: Path = RAIZ) -> list[str]:
    """Piezas de la spec 010 que una base de sus Antecedentes pide y que todavía no están, con su tarea."""
    return [f"{patron} ({tarea})" for patron, tarea in (MIGRACION_V1_16,) if not list(raiz.glob(patron))]


def nombres_que_faltan_010(ctx: Escenario) -> list[str]:
    """Correos de las semillas que no traen su nombre inventado de las convenciones de spec.md (T022), sin repetir nombres."""
    en_la_base = dict(ctx.filas("SELECT correo, nombre FROM acceso.usuario_autorizado WHERE correo = ANY(%s)",
                                list(NOMBRES_INVENTADOS_010)))
    return [correo for correo, nombre in NOMBRES_INVENTADOS_010.items() if en_la_base.get(correo) != nombre]


def exigir_v1_16(ctx: Escenario) -> None:
    """La base trae la columna nombre de V1_16, con su restricción, o el escenario nombra la pieza que falta."""
    faltan = piezas_de_la_spec_010_que_faltan()
    assert not faltan, f"la base de la spec 010 espera {', '.join(faltan)}"
    assert ctx.uno("SELECT count(*) FROM information_schema.columns WHERE table_schema = 'acceso'"
                   " AND table_name = 'usuario_autorizado' AND column_name = 'nombre'") == 1, "falta la migración V1_16"
    assert ctx.uno("SELECT count(*) FROM pg_constraint WHERE conname = 'ck_usuario_autorizado_nombre'") == 1, \
        "falta la migración V1_16"


@given("una base desechable migrada hasta V1_16")
def _base_migrada_hasta_v1_16(ctx: Escenario) -> None:
    """Base de los datos de 2026-2 con las migraciones V1_01 a V1_16, en el clúster desechable y con el rol abet_app."""
    faltan = piezas_de_la_spec_010_que_faltan()
    assert not faltan, f"la base de la spec 010 espera {', '.join(faltan)}"
    ctx.crear_base("periodo")
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"
    exigir_v1_16(ctx)


@given("una base desechable de la spec 010 con los datos inventados de Ambiental en 2026-2 y de Química en 2026-1 y sus "
       "nombres inventados")
def _base_de_la_spec_010(ctx: Escenario) -> None:
    """Base de Ambiental en 2026-2 y de Química en 2026-1 con su plan, V1_16 y los nombres inventados de las semillas."""
    faltan = piezas_de_la_spec_010_que_faltan()
    assert not faltan, f"la base de la spec 010 espera {', '.join(faltan)}"
    ctx.crear_base("quimica_plan")
    assert ctx.uno("SHOW server_version_num").startswith("18"), "la base desechable no es PostgreSQL 18"
    exigir_v1_16(ctx)
    sin_nombre = nombres_que_faltan_010(ctx)
    assert not sin_nombre, (f"las semillas de db/datos/ no traen el nombre inventado de {len(sin_nombre)} profesores"
                            " (T022)")


@given(parsers.re(r"una base desechable de partida de la spec 006, en PostgreSQL 18 con las migraciones V1_01 a V1_16, "
                  r"la vigencia de AMB-2026 en 2026-2 y el plan de medición de 450002 y 450010, sin secciones ni "
                  r"profesores"))
def _base_de_partida_006_con_nombre(ctx: Escenario) -> None:
    """La base de partida de la spec 006 con V1_16, para que la columna nombre del archivo tenga dónde guardarse."""
    faltan = piezas_de_la_spec_010_que_faltan()
    assert not faltan, f"la base de la spec 010 espera {', '.join(faltan)}"
    armar_base_de_partida_006(ctx)
    exigir_v1_16(ctx)


def archivo_con_nombres_006(ctx: Escenario) -> ArchivoDeProgramacion:
    """Archivo base de la spec 006 con la columna nombre al final, que nace con los nombres de las dos filas."""
    archivo = archivo_006(ctx)
    assert "nombre" not in archivo.encabezados, "el archivo del escenario ya trae la columna nombre"
    archivo.encabezados.append("nombre")
    for fila, nombre in zip(archivo.filas, NOMBRES_DE_LA_PROGRAMACION_010, strict=True):
        fila.append(nombre)
    return archivo


@given("el archivo base con nombres en tmp_path")
def _archivo_base_con_nombres(ctx: Escenario) -> None:
    archivo = archivo_con_nombres_006(ctx)
    assert tuple(archivo.encabezados) == (*ENCABEZADOS_006, "nombre")
    assert [fila[3] for fila in archivo.filas] == ["docente410@example.invalid", "docente411@example.invalid"]
    assert [fila[-1] for fila in archivo.filas] == list(NOMBRES_DE_LA_PROGRAMACION_010)


# Q15 de db/pruebas/pruebas.sql, que corren la spec 001 (US-04) y la spec 010 (US-95) sobre la base del escenario

PRUEBAS_SQL = RAIZ / "db" / "pruebas" / "pruebas.sql"


def bloque_de_q15(texto: str | None = None) -> str:
    """Bloque DO de Q15 tal como está en pruebas.sql, sin la consulta de Q04 ni ningún otro bloque."""
    texto = PRUEBAS_SQL.read_text(encoding="utf-8") if texto is None else texto
    inicio = texto.index("-- Q15 (US-04")
    bloque = re.search(r"^DO \$\$\n.*?^END \$\$;$", texto[inicio:], flags=re.S | re.M)
    assert bloque is not None, "pruebas.sql no trae el bloque DO de Q15"
    assert "FALLA Q15" in bloque.group(0), "el primer bloque DO después de «-- Q15» no es el de Q15"
    return bloque.group(0)


def correr_q15(ctx: Escenario) -> subprocess.CompletedProcess[str]:
    """Corre el bloque de Q15 con psql sobre la base del escenario, siempre en el clúster desechable. El código de
    salida es 0 si Q15 pasa, y la salida de errores trae su NOTICE o su FALLA."""
    entorno = _modulo_de_pruebas("base_desechable")._entorno()
    return subprocess.run([entorno.get("PSQL", "psql"), "-X", "-q", "-v", "ON_ERROR_STOP=1", "-d",
                           ctx.api.base.nombre, "-c", bloque_de_q15()],
                          env={**entorno, "PGOPTIONS": "-c client_min_messages=notice"},
                          capture_output=True, text=True, check=False)


# Spec 010. Profesores y R-17 de profesores_en_el_r17.feature y privacidad_del_nombre.feature (T032 a T035)

EXPORT_410_010 = "gc_SINTETICO_20262_450002_410_fullgc_2026-11-04-14-36-02.xlsx"
HOJA_R17 = "Cursos de Carrera"


def _asignatura_de(numero: str) -> str:
    """La 70N es de 5643 y las demás de 450002, como en los datos inventados de la spec 008."""
    return "5643" if numero.startswith("70") else ASIGNATURA


def profesor_de_la_seccion_010(ctx: Escenario, numero: str) -> str:
    """Correo del profesor inventado que dicta la sección en las semillas, docente70N@example.invalid o docente41N."""
    return f"docente{numero}@example.invalid"


def publicar_y_declarar_010(ctx: Escenario, numero: str, asignatura: str | None = None, periodo: str | None = None,
                            por: str | None = None, coordinacion: bool = False) -> int:
    """Sube el export inventado de la sección por la ruta 5 como su profesor, declara su análisis y la deja PUBLICADA.

    El export de 450002 es el de la 410 del generador y el de 5643 es el de ctx.export_de_quimica(). Con coordinacion,
    para una sección sin profesor como la 704, la carga se sube con un profesor asignado un instante y la cuenta de la
    coordinación queda como autora (subida_por) con el corte 2 que la API todavía no tiene, sin cambiar la asignación
    de nadie al terminar. Guarda la carga en ctx.extras["cargas_010"] y deja en ctx.extras["quien_010"] a quien genera.
    """
    asignatura = asignatura or _asignatura_de(numero)
    seccion_id = ctx.seccion_de(numero, asignatura, periodo)
    if asignatura == "5643":
        contenido, nombre = ctx.export_de_quimica(numero)
    else:
        contenido, nombre = ctx.de_inventados(EXPORT_410_010), EXPORT_410_010
    quien = por or profesor_de_la_seccion_010(ctx, numero)
    temporal = None
    if coordinacion:
        asignados = ctx.filas("SELECT 1 FROM acceso.docente_seccion WHERE seccion_id = %s", seccion_id)
        assert not asignados, f"la {numero} ya tiene profesor y no necesita al de la coordinación"
        temporal = "docente703@example.invalid"
        ctx.api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                              (ctx.usuario_id(temporal), seccion_id))
    respuesta = A.subir(ctx.sesion(temporal or quien), seccion_id, contenido, nombre)
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    carga_id = int(respuesta.json()["carga_id"])
    C.declarar(ctx.api.dueno, carga_id, correo=temporal or quien)
    if coordinacion:
        ctx.api.dueno.execute("UPDATE abet.carga SET subida_por = %s WHERE carga_id = %s", (ctx.usuario_id(quien), carga_id))
        ctx.api.dueno.execute("DELETE FROM acceso.docente_seccion WHERE usuario_id = %s AND seccion_id = %s",
                              (ctx.usuario_id(temporal), seccion_id))
    ctx.carga_id = carga_id
    ctx.extras.setdefault("cargas_010", {})[numero] = carga_id
    ctx.extras["quien_010"] = quien
    return carga_id


@given(parsers.re(r'la (?P<numero>[0-9]+)(?: y la (?P<otra>[0-9]+))?(?: de (?P<asignatura>[0-9]+))?'
                  r'(?: en (?P<periodo>[0-9]{4}-[0-9]))? publicadas? '
                  r'(?:por (?P<correo>[^ ]+)(?P<corte> en el corte 2)? )?con su análisis declarado'))
def _publicada_con_su_analisis_010(ctx: Escenario, numero: str, otra: str | None, asignatura: str | None,
                                   periodo: str | None, correo: str | None, corte: str | None) -> None:
    for seccion in (numero, otra):
        if seccion is not None:
            publicar_y_declarar_010(ctx, seccion, asignatura, periodo, por=correo, coordinacion=corte is not None)
            if otra is not None:
                ctx.extras["quien_010"] = profesor_de_la_seccion_010(ctx, numero)


def sembrar_profesor_010(ctx: Escenario, correo: str, nombre: str, numero: str, asignatura: str, *,
                         rol: str = "PROFESOR", activo: bool = True) -> None:
    """Usuario con nombre asignado a la sección en acceso.docente_seccion, sembrado por el dueño de la base."""
    ctx.api.dueno.execute("INSERT INTO acceso.usuario_autorizado (correo, rol, activo, nombre) VALUES (%s, %s, %s, %s)",
                          (correo, rol, activo, nombre))
    ctx.api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                          (ctx.usuario_id(correo), ctx.seccion_de(numero, asignatura)))


@given(parsers.re(r'"(?P<correo>[^"]+)" con el nombre "(?P<nombre>[^"]+)" asignado a la (?P<numero>[0-9]+) de '
                  r'"?(?P<asignatura>[0-9]+)"?'))
def _profesor_con_nombre_asignado_010(ctx: Escenario, correo: str, nombre: str, numero: str, asignatura: str) -> None:
    sembrar_profesor_010(ctx, correo, nombre, numero, asignatura)


@given(parsers.re(r'una cuenta COORDINADOR inactiva "(?P<correo>[^"]+)" con el nombre "(?P<nombre>[^"]+)" asignada a la '
                  r'(?P<numero>[0-9]+) de (?P<asignatura>[0-9]+)'))
def _coordinador_inactivo_asignado_010(ctx: Escenario, correo: str, nombre: str, numero: str, asignatura: str) -> None:
    sembrar_profesor_010(ctx, correo, nombre, numero, asignatura, rol="COORDINADOR", activo=False)


@given(parsers.re(r'"(?P<correo>[^"]+)" con el nombre nulo'))
def _profesor_con_nombre_nulo_010(ctx: Escenario, correo: str) -> None:
    ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET nombre = NULL WHERE correo = %s", (correo,))
    assert ctx.uno("SELECT nombre IS NULL FROM acceso.usuario_autorizado WHERE correo = %s", correo) is True


@given(parsers.re(r'"(?P<correo>[^"]+)" dado de baja con activo falso'))
def _dado_de_baja_010(ctx: Escenario, correo: str) -> None:
    assert ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = false WHERE correo = %s",
                                 (correo,)).rowcount == 1


@given(parsers.re(r'la (?P<numero>[0-9]+) de (?P<asignatura>[0-9]+) sin filas en acceso\.docente_seccion'))
def _seccion_sin_profesor_010(ctx: Escenario, numero: str, asignatura: str) -> None:
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE seccion_id = %s",
                   ctx.seccion_de(numero, asignatura)) == 0


def generar_r17_010(ctx: Escenario, quien: str | None = None, veces: int = 1) -> None:
    """Descarga el R-17 de ctx.carga_id por la ruta 7 con la sesión de quien y guarda cada libro leído con openpyxl."""
    correo = quien or ctx.extras["quien_010"]
    libros = []
    for _ in range(veces):
        respuesta = ctx.sesion(correo).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
        ctx.respuesta = respuesta
        libros.append(respuesta)
    ctx.extras["libros_010"] = libros
    ctx.extras["quien_010"] = correo


def hoja_r17_010(ctx: Escenario, indice: int = -1) -> Any:
    """Hoja «Cursos de Carrera» del R-17 descargado, o falla con el código HTTP y sin repetir el cuerpo."""
    respuesta = ctx.extras["libros_010"][indice]
    assert respuesta.status_code == 200, f"la ruta 7 respondió {respuesta.status_code}"
    return load_workbook(io.BytesIO(respuesta.content))[HOJA_R17]


@when("se genera el R-17 de esa carga")
def _genera_el_r17_010(ctx: Escenario) -> None:
    generar_r17_010(ctx)


@when("se genera el R-17 de esa carga dos veces")
def _genera_el_r17_dos_veces_010(ctx: Escenario) -> None:
    generar_r17_010(ctx, veces=2)


@when(parsers.re(r'(?P<correo>[^ "]+@[^ "]+) genera el R-17 de esa carga'))
def _genera_el_r17_como_010(ctx: Escenario, correo: str) -> None:
    generar_r17_010(ctx, correo)


# Spec 018 (T020 a T033). Pasos que repiten varios .feature de la activación por enlace. El mundo se arma con
# tests/activacion_de_prueba.py (E): la cuenta, su credencial, sus sesiones y su enlace, siempre en la base desechable.

@given(parsers.re(r'la cuenta (?:activa )?"(?P<correo>[^" ]+@(?:example\.invalid|ejemplo\.test))"(?P<resto>.*)'))
def _cuenta_018(ctx: Escenario, correo: str, resto: str) -> None:
    E.armar_cuenta(ctx, correo, resto)


@given(parsers.re(r'las cuentas de prueba "(?P<a>[^"]+)" y "(?P<b>[^"]+)" con credencial'))
def _cuentas_de_prueba_018(ctx: Escenario, a: str, b: str) -> None:
    for correo in (a, b):
        E.armar_cuenta(ctx, correo, " con credencial")


@given(parsers.re(r'un enlace (?:(?:pendiente|usado)(?: y vigente)? )?de (?:"(?P<correo>[^"]+)"|esa cuenta)(?P<resto>.*)'))
def _enlace_018(ctx: Escenario, correo: str | None, resto: str) -> None:
    E.armar_enlace(ctx, correo, resto)


@given(parsers.re(r'el enlace de "(?P<correo>[^"]+)" "(?P<estado>[^"]*)"'))
def _enlace_de_cuenta_con_estado_018(ctx: Escenario, correo: str, estado: str) -> None:
    E.enlace_de_estado(ctx, correo, estado)


@given(parsers.re(r'el enlace "(?P<estado>[^"]*)"(?: de "(?P<correo>[^"]+)")?'))
def _enlace_con_estado_018(ctx: Escenario, estado: str, correo: str | None) -> None:
    E.enlace_de_estado(ctx, correo or "docente410@example.invalid", estado)


@given(parsers.re(r'el enlace de (?P<nombre>T[0-9]) (?P<resto>(?:usado|creado).*)'))
def _enlace_de_token_con_estado_018(ctx: Escenario, nombre: str, resto: str) -> None:
    E.cambiar_enlace(ctx, nombre, resto)


@given(parsers.re(r'(?:que )?el dueño pone activo igual a false a "(?P<correo>[^"]+)"'))
def _dueno_da_de_baja_018(ctx: Escenario, correo: str) -> None:
    E.preparar(ctx)
    E.poner_activo(ctx, correo, False)


# Spec 018 (T032 y T033). Pasos de las rutas 26 y 27 y del ingreso que repiten rutas_publicas, activar_y_entrar,
# enlace_que_no_sirve y reemplazo. Cada «Cuando» manda un POST real a la API del escenario, con el rol abet_app, y cada
# «Entonces» se comprueba con la respuesta o con una consulta a la base con la conexión del dueño, sin dobles. Lo único que se
# sustituye es argon2.PasswordHasher en app.activacion, por una subclase que cuenta sus llamadas y calcula el hash de verdad.

_RUTA_018 = r"(?P<ruta>/api/activacion(?:/consulta)?)"


def _preparado_018(ctx: Escenario) -> dict[str, Any]:
    E.preparar(ctx)
    return E.estado(ctx)


@when(parsers.re(rf"se envía POST {_RUTA_018}(?P<consulta>\?token=T1)? con (?P<que>.+)"))
def _envia_post_018(ctx: Escenario, ruta: str, consulta: str | None, que: str) -> None:
    e = _preparado_018(ctx)
    if que.startswith("cada uno y"):
        for nombre in e["cinco"]:
            E.enviar(ctx, ruta, {"token": E.token(ctx, nombre), "contrasena": E.clave_de(que)})
    elif "todos con la contraseña" in que:
        for parte in ("el token de ese enlace", "T3", "un token de la cuenta dada de baja"):
            E.enviar(ctx, ruta, {"token": E.token_de(ctx, parte), "contrasena": E.clave_de(que)})
    else:
        E.enviar_frase(ctx, ruta, que, consulta="T1" if consulta else None)


@when(parsers.re(rf'se envía "POST {_RUTA_018}" con (?P<que>.+)'))
def _envia_post_citado_018(ctx: Escenario, ruta: str, que: str) -> None:
    _preparado_018(ctx)
    E.enviar_frase(ctx, ruta, que)


@when(parsers.re(r"se envían dos POST /api/activacion simultáneos con (?P<que>.+)"))
def _envia_dos_post_018(ctx: Escenario, que: str) -> None:
    _preparado_018(ctx)
    E.estado(ctx).setdefault("conteos_antes", ctx.conteos())
    E.activar_con_hilos(ctx, E.ACTIVACION, E.cuerpo_de(ctx, E.ACTIVACION, que))


@when(parsers.re(r'"(?P<correo>[^"]+)" activa su cuenta con T1 y la contraseña de prueba'))
def _activa_su_cuenta_018(ctx: Escenario, correo: str) -> None:
    E.enviar(ctx, E.ACTIVACION, {"token": E.token(ctx, "T1"), "contrasena": E.CLAVE})


@given(parsers.re(r'que "(?P<correo>[^"]+)" activó su cuenta con T1 y la contraseña de prueba'))
def _activo_su_cuenta_018(ctx: Escenario, correo: str) -> None:
    respuesta = E.enviar(ctx, E.ACTIVACION, {"token": E.token(ctx, "T1"), "contrasena": E.CLAVE})
    assert respuesta.status_code == 200, respuesta.text


@given(parsers.re(r"que POST /api/activacion con T1 y una contraseña de 14 caracteres respondió 422"))
def _respondio_422_018(ctx: Escenario) -> None:
    respuesta = E.enviar(ctx, E.ACTIVACION, {"token": E.token(ctx, "T1"), "contrasena": "a" * 14})
    assert respuesta.status_code == 422, respuesta.text


@given(parsers.re(r"cerró su sesión con DELETE /api/sesion"))
def _cerro_su_sesion_018(ctx: Escenario) -> None:
    assert E.cerrar_sesion(ctx).status_code == 204


@when(parsers.re(r"cierra su sesión con DELETE /api/sesion"))
def _cierra_su_sesion_018(ctx: Escenario) -> None:
    assert E.cerrar_sesion(ctx).status_code == 204


@when(parsers.re(r"envía POST /api/sesion con su correo y (?P<que>la contraseña de prueba|una contraseña errada)"))
def _ingresa_con_su_correo_018(ctx: Escenario, que: str) -> None:
    clave = E.CLAVE if que == "la contraseña de prueba" else "no-es-la-contrasena-de-nadie-2026"
    E.ingresar(ctx, E.estado(ctx)["cuenta"], clave)


@when(parsers.re(r"se envían 5 contraseñas erradas en 15 minutos y una sexta con la contraseña de prueba"))
def _cinco_fallos_y_una_sexta_018(ctx: Escenario) -> None:
    correo = E.estado(ctx)["cuenta"]
    for _ in range(5):
        assert E.ingresar(ctx, correo, "no-es-la-contrasena-de-nadie-2026").status_code == 401
    E.estado(ctx)["fallos_antes_de_la_sexta"] = E.contar(ctx, "acceso.intento_fallido")
    E.ingresar(ctx, correo, E.CLAVE)


@given(parsers.re(r"un contador de PasswordHasher\.hash"))
def _contador_018(ctx: Escenario) -> None:
    E.preparar(ctx)
    del E.contador(ctx)[:]


@given(parsers.re(r"el registro de la aplicación capturado por la prueba"))
def _registro_018(ctx: Escenario) -> None:
    E.preparar(ctx)
    E.registro(ctx)


@given(parsers.re(r"que acceso\.intento_fallido tiene 0 filas"))
def _sin_fallos_018(ctx: Escenario) -> None:
    E.preparar(ctx)
    assert E.contar(ctx, "acceso.intento_fallido") == 0


@given(parsers.re(r"que la inserción en acceso\.sesion se fuerza a fallar con SQLSTATE 23514"))
def _falla_la_sesion_018(ctx: Escenario) -> None:
    E.preparar(ctx)
    E.forzar_falla(ctx, "acceso.sesion", "23514")


@given(parsers.re(r'(?P<n>[0-9]+) fallos de POST /api/sesion de "(?P<correo>[^"]+)" en los últimos 15 minutos'))
def _fallos_previos_018(ctx: Escenario, n: str, correo: str) -> None:
    E.preparar(ctx)
    for _ in range(int(n)):
        assert E.ingresar(ctx, correo, "no-es-la-contrasena-de-nadie-2026").status_code == 401
    E.estado(ctx)["ultimo_fallo"] = ctx.uno("SELECT max(intentado_en) FROM acceso.intento_fallido")


@given(parsers.re(r'el enlace de "(?P<correo>[^"]+)" (?P<estado>anulado hace .+)'))
def _enlace_anulado_018(ctx: Escenario, correo: str, estado: str) -> None:
    E.enlace_de_estado(ctx, correo, estado)


# Entonces, las respuestas de las rutas 26 y 27 y del ingreso

def _cuerpo_esperado_018(resto: str | None) -> dict[str, Any] | None:
    if resto is None:
        return None
    if resto == 'el mensaje "ENLACE_NO_SIRVE"':
        return {"detail": E.ENLACE_NO_SIRVE}
    return json.loads(resto)


@then(parsers.re(r"(?:la API responde|la última respuesta es|la sexta responde|la respuesta es) (?P<codigo>[0-9]+)"
                 r"(?: con (?P<resto>\{.+\}|el mensaje \"ENLACE_NO_SIRVE\"))"
                 r"|la API responde (?P<solo>[0-9]+)"))
def _responde_018(ctx: Escenario, codigo: str | None, resto: str | None, solo: str | None) -> None:
    respuesta = ctx.respuesta
    assert respuesta.status_code == int(codigo or solo), respuesta.text
    if (esperado := _cuerpo_esperado_018(resto)) is not None:
        assert respuesta.json() == esperado


@then(parsers.re(r"(?:las|los) (?P<cuantas>dos|tres|cinco) (?:respuestas|primeras respuestas) son (?P<codigo>[0-9]+)(?P<resto>.*)"))
def _varias_responden_018(ctx: Escenario, cuantas: str, codigo: str, resto: str) -> None:
    n = {"dos": 2, "tres": 3, "cinco": 5}[cuantas]
    respuestas = E.estado(ctx)["respuestas"][-n:]
    assert len(respuestas) == n
    assert [r.status_code for r in respuestas] == [int(codigo)] * n, [r.text for r in respuestas]
    if "cuerpos idénticos byte a byte" in resto:
        assert len({r.content for r in respuestas}) == 1, [r.text for r in respuestas]
    if conjunto := re.search(r'el mismo conjunto de claves (.+)', resto):
        esperado = set(json.loads(conjunto[1]))
        assert all(set(r.json()) == esperado for r in respuestas)


@then(parsers.re(r'fija la cookie "abet_sesion" con HttpOnly, Secure, SameSite=Lax, Path=/ y Max-Age 43200'))
def _fija_la_cookie_018(ctx: Escenario) -> None:
    cookies = ctx.respuesta.headers.get_list("set-cookie")
    [sesion] = [c for c in cookies if c.startswith("abet_sesion=")]
    partes = {p.strip().lower() for p in sesion.split(";")[1:]}
    assert {"httponly", "secure", "samesite=lax", "path=/", "max-age=43200"} <= partes, sesion


@then(parsers.re(r'fija (?:la cookie |las cookies |)"abet_hay_sesion=1"'))
def _fija_el_aviso_018(ctx: Escenario) -> None:
    assert any(c.startswith("abet_hay_sesion=1") for c in ctx.respuesta.headers.get_list("set-cookie"))


@then(parsers.re(r'fija (?:las cookies |)"abet_sesion" y "abet_hay_sesion=1"'))
def _fija_las_dos_018(ctx: Escenario) -> None:
    nombres = {c.split("=")[0] for c in ctx.respuesta.headers.get_list("set-cookie")}
    assert {"abet_sesion", "abet_hay_sesion"} <= nombres and ctx.respuesta.status_code == 200


@then(parsers.re(r"no (?:se )?fija ninguna cookie"))
def _no_fija_ninguna_cookie_018(ctx: Escenario) -> None:
    assert not ctx.respuesta.headers.get_list("set-cookie")


@then(parsers.re(r'la respuesta lleva "Cache-Control" igual a "no-store"'))
def _lleva_no_store_018(ctx: Escenario) -> None:
    assert ctx.respuesta.headers["cache-control"] == "no-store"


@then(parsers.re(r"la respuesta no contiene la contraseña, T1 ni el hash"))
def _respuesta_sin_secretos_018(ctx: Escenario) -> None:
    texto = ctx.respuesta.text
    assert E.CLAVE not in texto and E.token(ctx, "T1") not in texto and "argon2" not in texto
    assert E.hash_de(E.token(ctx, "T1")) not in texto


@then(parsers.re(r'existe 1 fila en acceso\.credencial de ese usuario cuyo hash_clave empieza por "(?P<prefijo>[^"]+)"'))
def _credencial_nueva_018(ctx: Escenario, prefijo: str) -> None:
    filas = ctx.filas("SELECT hash_clave FROM acceso.credencial WHERE usuario_id = %s",
                      E.usuario_id(ctx, E.estado(ctx)["cuenta"]))
    assert len(filas) == 1 and filas[0][0].startswith(prefijo)


@then(parsers.re(r"acceso\.credencial tiene 1 fila de ese usuario"))
def _una_credencial_018(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s",
                   E.usuario_id(ctx, E.estado(ctx)["cuenta"])) == 1


@then(parsers.re(r"acceso\.sesion tiene 1 fila nueva de ese usuario"))
def _una_sesion_nueva_de_ese_usuario_018(ctx: Escenario) -> None:
    usuario = E.usuario_id(ctx, E.estado(ctx)["cuenta"])
    assert E.contar(ctx, "acceso.sesion") == E.estado(ctx)["conteos_antes"]["acceso.sesion"] + 1
    assert ctx.uno("SELECT usuario_id FROM acceso.sesion ORDER BY sesion_id DESC LIMIT 1") == usuario


@then(parsers.re(r"no hay fila de ese usuario en acceso\.credencial"))
def _sin_credencial_018(ctx: Escenario) -> None:
    assert ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s",
                   E.usuario_id(ctx, E.estado(ctx)["cuenta"])) == 0


@then(parsers.re(r'acceso\.credencial no tiene fila de "(?P<correo>[^"]+)"'))
def _sin_credencial_de_018(ctx: Escenario, correo: str) -> None:
    assert ctx.uno("SELECT count(*) FROM acceso.credencial WHERE usuario_id = %s", E.usuario_id(ctx, correo)) == 0


def _nombre_018(ctx: Escenario) -> str:
    return E.estado(ctx)["ultimo_nombre"]


@then(parsers.re(r"el enlace queda con usado_en distinto de nulo"))
def _enlace_gastado_018(ctx: Escenario) -> None:
    assert E.fila_del_enlace(ctx, _nombre_018(ctx))[2] is not None


@then(parsers.re(r"el enlace conserva usado_en en nulo"))
def _enlace_intacto_018(ctx: Escenario) -> None:
    assert E.fila_del_enlace(ctx, _nombre_018(ctx))[2] is None


@then(parsers.re(r"el enlace de (?P<nombre>T[0-9]) sigue con usado_en nulo(?P<y_anulado> y anulado_en nulo)?"))
def _enlace_de_sigue_018(ctx: Escenario, nombre: str, y_anulado: str | None) -> None:
    fila = E.fila_del_enlace(ctx, nombre)
    assert fila[2] is None and (y_anulado is None or fila[3] is None)


@then(parsers.re(r"no se crea ninguna fila en acceso\.sesion ni se fija ninguna cookie"))
def _sin_sesion_ni_cookie_018(ctx: Escenario) -> None:
    assert E.contar(ctx, "acceso.sesion") == E.estado(ctx)["conteos_antes"]["acceso.sesion"]
    assert not any(r.headers.get_list("set-cookie") for r in E.estado(ctx)["respuestas"])


@then(parsers.re(r"el contador(?: de PasswordHasher\.hash)? marca (?P<n>[0-9]+) llamadas?"))
def _marca_018(ctx: Escenario, n: str) -> None:
    assert len(E.contador(ctx)) == int(n)


@then(parsers.re(r"acceso\.intento_fallido sigue con 0 filas"))
def _sigue_sin_fallos_018(ctx: Escenario) -> None:
    assert E.contar(ctx, "acceso.intento_fallido") == 0


@then(parsers.re(r"el registro de la aplicación no contiene la contraseña ni T1"))
def _registro_sin_secretos_018(ctx: Escenario) -> None:
    mensajes = [r.getMessage() for r in E.registro(ctx).records]
    assert not [m for m in mensajes if E.CLAVE in m or E.token(ctx, "T1") in m or E.hash_de(E.token(ctx, "T1")) in m]


# --- Spec 022 (T330 a T334, el estado del curso, la vigencia y las rutas 29 a 31). Pasos que comparten r18_curso_listo.feature,
# analisis_vigencia.feature y analisis_borrador_y_declaracion.feature. Los de cada .feature viven en su módulo. ---

VALORES_022 = {"verdadero": True, "falso": False, "nulo": None}
# Una clave y su valor en el texto de un paso, como «listo verdadero», «faltan 0» o «bloqueo REGLAS_DISTINTAS», y su forma con «es».
_CAMPO_022 = re.compile(r"\b(?P<clave>[a-z_]+)(?: es)? (?P<valor>verdadero|falso|nulo|[0-9]+|[A-Z][A-Z_0-9]+)\b")


def campos_022(cuerpo: dict[str, Any], texto: str) -> None:
    """Compara con el cuerpo cada «clave valor» del texto, y falla si el texto trae algo que no sea uno de ellos."""
    resto = _CAMPO_022.sub("", texto)
    assert re.fullmatch(r"[\s,y]*", resto), f"el paso trae algo que no es «clave valor»: {resto!r}"
    encontrados = list(_CAMPO_022.finditer(texto))
    assert encontrados, texto
    for campo in encontrados:
        valor = campo["valor"]
        esperado = VALORES_022[valor] if valor in VALORES_022 else int(valor) if valor.isdigit() else valor
        assert campo["clave"] in cuerpo, f"la respuesta no trae {campo['clave']}: {sorted(cuerpo)}"
        assert cuerpo[campo["clave"]] == esperado, f"{campo['clave']} vale {cuerpo[campo['clave']]!r} y se esperaba {esperado!r}"


@then(parsers.re(r"la respuesta es 200 con (?P<texto>(?:listo|puede_editar|desactualizada|faltan|total|bloqueo) .+)"))
def _respuesta_200_con_campos_022(ctx: Escenario, texto: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    campos_022(ctx.respuesta.json(), texto)


@then(parsers.re(r"la respuesta trae (?P<texto>(?:listo|desactualizada|faltan|total|bloqueo) .+)"))
def _respuesta_trae_campos_022(ctx: Escenario, texto: str) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    campos_022(ctx.respuesta.json(), texto)


@then(parsers.re(r"(?P<texto>(?:puede_editar|desactualizada|borrador|declaracion) es (?:verdadero|falso|nulo)"
                 r"(?: y (?:puede_editar|desactualizada|borrador|declaracion) es (?:verdadero|falso|nulo))*)"))
def _campos_es_022(ctx: Escenario, texto: str) -> None:
    campos_022(ctx.respuesta.json(), texto)


@then(parsers.re(r"la respuesta es (?P<codigo>[0-9]+) con el detail «(?P<detail>[^»]+)»"))
def _respuesta_con_detail_022(ctx: Escenario, codigo: str, detail: str) -> None:
    assert ctx.respuesta.status_code == int(codigo), ctx.respuesta.text
    assert ctx.respuesta.json()["detail"] == detail

# Pasos de los tres .feature de la spec 022 que repiten sus Antecedentes y sus escenarios. Las cláusulas que siguen a «tienen el R-17
# completo» se leen una por una, para que cada frase del .feature tenga su propio efecto y ninguna se pase por alto.

SEIS_PI_022 = ("1.1", "1.2", "1.3", "2.1", "2.2", "3.1")


def _version_del_borrador_022(ctx: Escenario, version: str) -> None:
    mundo = C.mundo_de(ctx)
    C.guardar_borrador_022(ctx.api.dueno, mundo, int(version))


def _borrador_con_textos_022(ctx: Escenario, textos: dict[str, tuple[str | None, str | None]]) -> None:
    mundo = C.mundo_de(ctx)
    C.guardar_borrador_022(ctx.api.dueno, mundo, 1, textos)


def _sin_calificados_en_el_pi_2_1_022(ctx: Escenario) -> None:
    """Las mediciones del PI 2.1 de 999001 quedan SIN_EVIDENCIA, así que el PI 2.1 no tiene calificados en el curso."""
    mundo = C.mundo_de(ctx)
    cargas = [mundo["carga"][r] for r in (501, 502, 503)]
    ctx.api.dueno.execute("UPDATE abet.medicion SET estado_evidencia = 'SIN_EVIDENCIA', nivel_original = NULL"
                          " WHERE pi_id = %s AND carga_id = ANY(%s)", (mundo["pi"]["2.1"], cargas))
    assert ctx.uno("SELECT count(*) FROM abet.medicion WHERE pi_id = %s AND estado_evidencia = 'CALIFICADO'"
                   " AND carga_id = ANY(%s)", mundo["pi"]["2.1"], cargas) == 0


_CLAUSULAS_022 = [
    (r"el curso no tiene borrador",
     lambda ctx, m: ctx.uno("SELECT count(*) FROM abet.r18_borrador") == 0 or pytest.fail("el curso ya tiene borrador")),
    (r"el periodo vigente es 2026-2", lambda ctx, m: ctx.api.ajustes.periodo_vigente == "2026-2" or pytest.fail("periodo")),
    (r"el borrador(?: completo)? está en la versión (?P<v>[0-9]+)(?: con los textos del borrador completo)?",
     lambda ctx, m: _version_del_borrador_022(ctx, m["v"])),
    (r"el curso tiene el borrador completo en la versión (?P<v>[0-9]+)", lambda ctx, m: _version_del_borrador_022(ctx, m["v"])),
    (r"el plan de 999001 no incluye el PI 3\.1",
     lambda ctx, m: ctx.uno("SELECT count(*) FROM abet.plan_medicion pm JOIN abet.pi p USING (pi_id) WHERE p.codigo = '3.1'"
                            " AND pm.asignatura_id = %s", C.mundo_de(ctx)["asignatura"]["999001"]) == 0 or pytest.fail("plan")),
    (r"ninguna sección tiene calificados en el PI 2\.1", lambda ctx, m: _sin_calificados_en_el_pi_2_1_022(ctx)),
    (r"el curso no tiene ningún borrador",
     lambda ctx, m: ctx.uno("SELECT count(*) FROM abet.r18_borrador") == 0 or pytest.fail("el curso ya tiene borrador")),
    (r"el borrador trae el PI 1\.1 sin causa",
     lambda ctx, m: _borrador_con_textos_022(ctx, {"1.1": (None, "Acción del PI 1.1"), "2.1": C.TEXTOS_BORRADOR_022["2.1"]})),
    (r"el borrador trae el PI 2\.1 con la acción (?P<cual>vacía|de solo espacios)",
     lambda ctx, m: _borrador_con_textos_022(ctx, {"1.1": C.TEXTOS_BORRADOR_022["1.1"],
                                                  "2.1": (C.TEXTOS_BORRADOR_022["2.1"][0], "" if m["cual"] == "vacía" else "   ")})),
    (r"el borrador trae solo el PI 1\.1, y el PI 2\.1 tiene calificados",
     lambda ctx, m: _borrador_con_textos_022(ctx, {"1.1": C.TEXTOS_BORRADOR_022["1.1"]})),
]


def aplicar_clausulas_022(ctx: Escenario, resto: str) -> None:
    """Aplica en orden las cláusulas de resto, y falla si alguna no es una de las que el arnés conoce."""
    resto = resto.strip()
    while resto:
        resto = re.sub(r"^(?:,\s*)?(?:y\s+)?(?:que\s+)?", "", resto)
        for patron, aplicar in _CLAUSULAS_022:
            if (m := re.match(patron, resto)):
                aplicar(ctx, m)
                resto = resto[m.end():].strip()
                break
        else:
            raise AssertionError(f"el arnés no conoce la cláusula «{resto}»")


@given(parsers.re(r"que las tres secciones de 999001 tienen el R-17 completo(?: en 2026-2)?(?P<resto>.*)"))
def _tres_secciones_completas_022(ctx: Escenario, resto: str) -> None:
    mundo = C.mundo_de(ctx)
    assert sorted(mundo["carga"]) == [501, 502, 503, 601] and sorted(mundo["r17"]) == [701, 702, 703, 801]
    assert ctx.uno("SELECT count(*) FROM abet.mejora_declaracion WHERE carga_id = ANY(%s)",
                   [mundo["carga"][r] for r in (501, 502, 503)]) == 3
    aplicar_clausulas_022(ctx, resto)


@given(parsers.re(r"que la revisión de códigos de la API está desactivada en la prueba y las tres secciones de 999001 tienen el "
                  r"R-17 completo"))
def _sin_revision_de_codigos_022(ctx: Escenario) -> None:
    """La API deja pasar un código de estudiante en el texto, para que sea el CHECK de la base quien lo rechace."""
    from app.rutas import mejora

    C.mundo_de(ctx)
    ctx.request.getfixturevalue("monkeypatch").setattr(mejora, "CODIGO_O_CORREO", re.compile(r"(?!x)x"))


@given(parsers.re(r"que ninguna sección de 999001 tiene mediciones calificadas del PI 2\.1 y las tres secciones tienen el R-17 completo"))
def _ninguna_seccion_con_calificados_022(ctx: Escenario) -> None:
    C.mundo_de(ctx)
    _sin_calificados_en_el_pi_2_1_022(ctx)


@given(parsers.re(r"que (?:el borrador(?: completo)?(?: de 999001)?|la coordinación guardó el borrador de 999001) "
                  r"(?:está )?en la versión (?P<v>[0-9]+)(?: con los textos (?:del borrador completo|de los PI 1\.1 y 2\.1))?"))
def _borrador_en_la_version_022(ctx: Escenario, v: str) -> None:
    _version_del_borrador_022(ctx, v)


@given(parsers.re(r'que "(?P<correo>[^"]+)" guardó el borrador de 999001 en la versión (?P<v>[0-9]+)'))
def _cuenta_guardo_el_borrador_022(ctx: Escenario, correo: str, v: str) -> None:
    mundo = C.mundo_de(ctx)
    C.guardar_borrador_022(ctx.api.dueno, mundo, int(v), correo=correo)
    ctx.extras["con_sesion"] = correo


@when(parsers.re(r'(?:"(?P<correo>[^"]+)" |la misma cuenta )?pide la ruta 29 de (?P<asignatura>[0-9]+)(?: en (?P<periodo>[0-9]{4}-[0-9]))?'))
def _pide_la_ruta_29_022(ctx: Escenario, correo: str | None, asignatura: str, periodo: str | None) -> None:
    C.pedir_29(ctx, correo, periodo or "2026-2", asignatura)


# Pasos de la ruta 29 que usan dos .feature de la 022: una sección de 999002 y los motivos de cada sección.

@given("que 999002 tiene solo la sección 901, con su carga PUBLICADA y su declaración vigente completa")
def _una_seccion_completa_022(ctx: Escenario) -> None:
    mundo = C.mundo_de(ctx)
    assert ctx.uno("SELECT count(*) FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
                   " WHERE a.codigo = '999002'") == 1
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", mundo["carga"][601]) == "PUBLICADA"


@given(parsers.re(r'que "(?P<correo>coordinacion\.999002@example\.invalid)" coordina el curso 999002 en 2026-2'))
def _coordina_999002_022(ctx: Escenario, correo: str) -> None:
    """Cuenta COORDINADOR inventada con la fila de asignatura 999002 en 2026-2, la única que escribe su análisis (J-191)."""
    C.mundo_de(ctx)
    C.cuenta_coordinador(ctx.api.dueno, correo, asignatura="999002")


@given(parsers.re(r"que 999002 tiene solo la sección 901 con su R-17 completo"))
def _una_seccion_con_r17_022(ctx: Escenario) -> None:
    _una_seccion_completa_022(ctx)


def _secciones(ctx: Escenario) -> dict[str, dict[str, Any]]:
    return {s["numero"]: s for s in ctx.respuesta.json()["secciones"]}


@then(parsers.re(r"la (?P<numeros>[0-9]+(?:(?:, | y )la [0-9]+)*) traen? (?:listo (?P<listo>verdadero|falso) y )?motivo "
                 r"(?P<motivo>nulo|[A-Z_]+)"))
def _seccion_con_motivo(ctx: Escenario, numeros: str, listo: str | None, motivo: str) -> None:
    secciones = _secciones(ctx)
    esperado_motivo = None if motivo == "nulo" else motivo
    esperado_listo = (listo == "verdadero") if listo is not None else (esperado_motivo is None)
    for numero in [n for n in numeros.replace(" y la ", ", la ").replace("la ", "").split(", ")]:
        assert secciones[numero]["motivo"] == esperado_motivo, secciones[numero]
        assert secciones[numero]["listo"] is esperado_listo, secciones[numero]


@given('que "coordinacion.otra@example.invalid" tiene la sesión iniciada con rol "COORDINADOR" y solo el curso 999003 en su alcance')
def _otra_coordinacion_022(ctx: Escenario) -> None:
    C.mundo_de(ctx)
    assert ctx.filas("SELECT a.codigo FROM acceso.coordinacion_alcance ca JOIN abet.asignatura a USING (asignatura_id)"
                     " JOIN acceso.usuario_autorizado u USING (usuario_id) WHERE u.correo = %s",
                     "coordinacion.otra@example.invalid") == [("999003",)]
    ctx.sesion("coordinacion.otra@example.invalid")
    ctx.extras["con_sesion"] = "coordinacion.otra@example.invalid"


# --- fin del bloque de la spec 022 (T330 a T334) ---
