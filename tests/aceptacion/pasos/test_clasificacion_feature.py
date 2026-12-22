"""Pasos de base_y_catalogo.feature, borrador_clasificado.feature y declarar_clasificado.feature (spec 017, T020 a T035, T040).

El .feature manda. Los 44 escenarios P1 del Back (US-143 a US-147) corren aquí con pytest-bdd, cada uno en una base
desechable propia del clúster de tests/cluster_desechable.py, nunca en localhost:5432 ni en Neon. Ningún paso cambia un texto
para que el escenario pase, y cada «Entonces» se comprueba contra la respuesta de la API, contra la base o contra el registro
del servidor, sin dobles del sistema bajo prueba. Las dos excepciones son las de los escenarios que lo piden por su título:
«la validación de la API ... está desactivada en la prueba» reemplaza con monkeypatch la revisión de abet_app/rutas/mejora.py,
para que sea el CHECK de la base el que rechace.

Los tres .feature no tienen Antecedentes, así que el primer «Dado» de cada escenario arma el mundo con _mundo(): la base de
la variante, la API conectada con el rol de la aplicación, la sesión del profesor y la carga PUBLICADA de su sección. Los
textos de los PI son los de tests/cargas_de_prueba.REGISTROS_DE_PRUEBA, inventados y sin datos de estudiantes, y los correos
son del dominio example.invalid. Ningún mensaje de falla repite un texto ni una categoría recibidos.
"""

from __future__ import annotations

import io
import json
import logging
import re
import sys
import zipfile
from dataclasses import replace
from pathlib import Path
from typing import Any

import psycopg
import pytest
from psycopg.conninfo import make_conninfo
from pytest_bdd import given, parsers, scenario, then, when

from abet_carga import categorias, r17
from abet_carga.carga import Configuracion, Resultado, cargar
from app.configuracion import Ajustes, ConfiguracionDeLaApi
from app.rutas import mejora

Escenario = Any
RAIZ = Path(__file__).resolve().parents[3]
CARPETA = "specs/017-clasificacion-y-sintesis/aceptacion"
BASE = f"{CARPETA}/base_y_catalogo.feature"
BORRADOR = f"{CARPETA}/borrador_clasificado.feature"
DECLARAR = f"{CARPETA}/declarar_clasificado.feature"
V1_17 = RAIZ / "db" / "migration" / "V1_17__clasificacion_de_causas_y_acciones.sql"
ROL_APP = RAIZ / "db" / "plataforma" / "neon" / "crear_rol_app.sql"
DATOS_2026_2 = RAIZ / "db" / "datos" / "periodo_2026_2_inventado.sql"
D410, D411, VARIAS, DIRECCION = ("docente410@example.invalid", "docente411@example.invalid",
                                 "docente.varias@example.invalid", "direccion.amb@example.invalid")
PIS = ("5.1", "5.2", "5.3")
CODIGOS = list(categorias.CODIGOS)
REGISTROS = sys.modules["cargas_de_prueba"].REGISTROS_DE_PRUEBA
C = sys.modules["cargas_de_prueba"]
A = sys.modules["api_de_prueba"]
CORRECTO, EXPORT_412 = A.CORRECTO, "sintetico_20262_450002_412.xlsx"
COPIA_PARA_REEMPLAZAR = 'una copia de "sintetico_20262_450002_410.xlsx" con la columna 5.3 vacía en la fila 9'
CLASIFIQUE = "Clasifique la causa y la acción de cada indicador con al menos una categoría."
AJENA = "La categoría no pertenece al catálogo."
REPETIDA = "Cada categoría va una sola vez en cada lista."
LISTA = r"\[[^\]]*\]"
TABLAS_V1_15 = ("mejora_borrador", "mejora_borrador_pi", "mejora_declaracion", "mejora_declaracion_pi")


# Escenarios de base_y_catalogo.feature (US-143 y US-144)

@scenario(BASE, "V1_17 agrega las dos listas con valor vacío y no cambia las filas anteriores")
def test_v1_17_agrega_las_listas() -> None:
    """US-143, SC-013."""


@scenario(BASE, "La base rechaza una lista que no es canónica en las dos tablas")
def test_la_base_rechaza_una_lista_ajena() -> None:
    """US-143, SC-013, con sus siete Ejemplos."""


@scenario(BASE, "La lista vacía y la lista de las cuatro categorías en su orden son canónicas")
def test_vacia_y_completa_son_canonicas() -> None:
    """US-143, SC-013."""


@scenario(BASE, "Una declaración trae las dos listas llenas juntas o vacías juntas")
def test_la_declaracion_clasifica_las_dos_o_ninguna() -> None:
    """US-143, SC-013."""


@scenario(BASE, "El borrador admite una sola lista llena y texto sin categoría")
def test_el_borrador_admite_una_sola_lista() -> None:
    """US-143, SC-013, J-117."""


@scenario(BASE, "abet_app escribe las listas del borrador y no corrige una declaración")
def test_permisos_de_abet_app() -> None:
    """US-143, SC-014."""


@scenario(BASE, "crear_rol_app.sql se detiene si sobra o falta un permiso de las columnas nuevas")
def test_crear_rol_app_se_detiene() -> None:
    """US-143, SC-014."""


@scenario(BASE, "En una base anterior a V1_17 el archivo de roles no da permisos sobre las listas")
def test_crear_rol_app_antes_de_v1_17() -> None:
    """US-143, SC-014."""


@scenario(BASE, "abet_app ejecuta categorias_canonicas aunque la base revoque EXECUTE a PUBLIC por defecto")
def test_execute_de_la_funcion() -> None:
    """US-143, SC-014."""


@scenario(BASE, "La ruta 14 entrega el catálogo con su ayuda en un orden fijo")
def test_la_ruta_14_entrega_el_catalogo() -> None:
    """US-144, SC-015."""


@scenario(BASE, "El catálogo es el mismo para el profesor, la coordinación y una carga sin texto")
def test_el_catalogo_es_el_mismo_para_todos() -> None:
    """US-144, SC-015."""


@scenario(BASE, "El catálogo del Back y el CHECK de la base dicen lo mismo")
def test_catalogo_y_check_coinciden() -> None:
    """US-144, SC-015."""


@scenario(BASE, "La ayuda usa solo el alcance con respaldo y avisa que no se escriban personas")
def test_la_ayuda_usa_el_alcance_con_respaldo() -> None:
    """US-144, SC-015, D-78."""


# Escenarios de borrador_clasificado.feature (US-145 y US-147)

@scenario(BORRADOR, "El profesor guarda categorías en la causa y en la acción y la ruta 14 las devuelve en el orden del "
                    "catálogo")
def test_guarda_y_devuelve_en_orden() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "Una clave de categorías ausente deja la lista vacía")
def test_clave_ausente() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "El borrador admite un PI con texto y sin categoría")
def test_texto_sin_categoria() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "Un PI ausente del cuerpo queda con sus categorías vacías")
def test_pi_ausente() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "Una lista inválida se rechaza con 422, sin repetir el valor y sin cambiar nada")
def test_lista_invalida() -> None:
    """US-145, SC-016, con sus siete Ejemplos."""


@scenario(BORRADOR, "La forma de las categorías se revisa antes del 409 de una carga no publicada")
def test_forma_antes_del_409() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "Una categoría que la API deja pasar y el CHECK rechaza sale como 422 y no como 500")
def test_check_del_borrador_sale_como_422() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "El borrador de una carga que ya no está PUBLICADA devuelve las categorías sueltas")
def test_categorias_sueltas() -> None:
    """US-145, SC-016, J-117."""


@scenario(BORRADOR, "Dos pestañas con la misma versión no se pisan las categorías")
def test_dos_pestanas() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "La coordinación que no dicta la sección no recibe las categorías del borrador")
def test_coordinacion_sin_borrador() -> None:
    """US-145, SC-016."""


@scenario(BORRADOR, "La carga que reemplaza hereda el texto y las categorías con el tipo de su semáforo")
def test_hereda_texto_y_categorias() -> None:
    """US-147, SC-019."""


@scenario(BORRADOR, "La herencia desde una declaración sin clasificar trae las listas vacías")
def test_hereda_sin_clasificar() -> None:
    """US-147, SC-019."""


@scenario(BORRADOR, "Una categoría sin su texto no se hereda")
def test_categoria_sin_texto_no_se_hereda() -> None:
    """US-147, SC-019, J-117."""


@scenario(BORRADOR, "Si el tipo del PI cambia las categorías se heredan igual que el texto")
def test_hereda_con_otro_tipo() -> None:
    """US-147, SC-019, J-120."""


@scenario(BORRADOR, "Sin declaración se heredan las categorías del borrador de la carga anterior")
def test_hereda_del_borrador() -> None:
    """US-147, SC-019."""


@scenario(BORRADOR, "La coordinación que reemplaza no ve el texto ni las categorías heredadas")
def test_coordinacion_no_ve_lo_heredado() -> None:
    """US-147, SC-019."""


# Escenarios de declarar_clasificado.feature (US-146)

@scenario(DECLARAR, "Con la exigencia encendida, declarar con un PI sin clasificar responde 422")
def test_exigencia_un_pi_sin_clasificar() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "Con la exigencia encendida, una sola lista vacía en un PI también responde 422")
def test_exigencia_una_lista_vacia() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "El 422 de la clasificación va después de «Complete la causa y la acción» y antes del 422 de cabida")
def test_orden_de_los_422() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "Con la exigencia encendida, la declaración guarda las categorías de cada PI, también en una buena "
                    "práctica")
def test_declara_con_categorias() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "Con la exigencia apagada, declarar sin categorías se admite y deja las listas vacías")
def test_apagada_declara_sin_categorias() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "Con la exigencia apagada, un PI con una sola lista llena responde el mismo 422")
def test_apagada_una_lista_llena() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "Una declaración a medias que la API deja pasar y el CHECK rechaza sale como 422 y no como 500")
def test_check_de_la_declaracion_sale_como_422() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "Reclasificar es declarar otra vez y la declaración anterior sigue guardada")
def test_reclasificar() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "Una declaración anterior a V1_17 se lee con las listas vacías y sin otro cambio de forma")
def test_declaracion_anterior() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "EXIGIR_CLASIFICACION con un valor ajeno impide el arranque")
def test_valor_ajeno_impide_el_arranque() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "EXIGIR_CLASIFICACION vacía o en blanco equivale a 0")
def test_vacia_equivale_a_0() -> None:
    """US-146, SC-017."""


@scenario(DECLARAR, "El R-17 de una declaración clasificada sale igual celda por celda que el de una sin clasificar")
def test_r17_igual() -> None:
    """US-146, SC-018."""


@scenario(DECLARAR, "El texto oficial NO_LOGRADO del R-17 no cambia")
def test_no_logrado_no_cambia() -> None:
    """US-146, SC-018."""


@scenario(DECLARAR, "Un Front anterior, sin categorías, declara con la exigencia apagada y recibe el 422 con la encendida")
def test_front_anterior() -> None:
    """US-146, SC-034."""


@scenario(DECLARAR, "El 422 de la clasificación y el registro no repiten el texto ni las categorías")
def test_422_sin_repetir_texto() -> None:
    """US-146, SC-033."""


# Ayudas del mundo

def _mundo(ctx: Escenario, variante: str = "varias", *, seccion: str | None = "410", exigir: bool | None = None) -> None:
    """Base de la variante, API con el rol de la aplicación y, en seccion, la carga PUBLICADA de su profesor.

    Es idempotente, porque cada escenario la llama desde su primer «Dado» y desde los que dependen de otros. exigir fija
    EXIGIR_CLASIFICACION antes de que exista ninguna sesión, que la API lee al arrancar.
    """
    if ctx.api is None:
        ctx.crear_base(variante)
        ctx.api.ajustes = replace(ctx.api.ajustes, exigir_clasificacion=bool(exigir))
    elif exigir is not None and ctx.api.ajustes.exigir_clasificacion is not exigir:
        ctx.reiniciar_api(exigir_clasificacion=exigir)
    if seccion is not None and ctx.carga_id is None:
        correo, archivo = (VARIAS, EXPORT_412) if seccion == "412" else (D410, CORRECTO)
        respuesta = ctx.subir(correo, ctx.de_inventados(archivo), archivo, seccion)
        assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
        ctx.profesor = correo
        ctx.extras["seccion"] = seccion
        ctx.extras["cargas"] = {"A": ctx.carga_id}


def _tipos(ctx: Escenario, correo: str, carga_id: int) -> dict[str, str | None]:
    respuesta = ctx.sesion(correo).get(f"/api/cargas/{carga_id}/indicadores")
    assert respuesta.status_code == 200, respuesta.text
    return {i["pi"]: i["tipo_registro"] for i in respuesta.json()["indicadores"]}


def _mejora(ctx: Escenario, correo: str | None = None, carga_id: int | None = None) -> dict[str, Any]:
    respuesta = ctx.sesion(correo or ctx.profesor).get(f"/api/cargas/{carga_id or ctx.carga_id}/mejora")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _version(ctx: Escenario, correo: str | None = None, carga_id: int | None = None) -> int:
    borrador = _mejora(ctx, correo, carga_id)["borrador"]
    return 0 if borrador is None else int(borrador["version"])


def _registro(ctx: Escenario, pi: str, cc: Any = None, ca: Any = None, *, texto: bool = True, causa: Any = ...,
              accion: Any = ..., correo: str | None = None, carga_id: int | None = None) -> dict[str, Any]:
    """Elemento de indicadores del PUT, con el tipo de la ruta 13 y los textos de prueba de la sección."""
    carga = carga_id or ctx.carga_id
    seccion = ctx.extras.get("seccion", "410")
    textos = REGISTROS["412" if seccion == "412" else "410"][pi]
    registro = {"pi": pi, "tipo": _tipos(ctx, correo or ctx.profesor, carga)[pi],
                "causa": textos[0] if texto else None, "accion": textos[1] if texto else None}
    if causa is not ...:
        registro["causa"] = causa
    if accion is not ...:
        registro["accion"] = accion
    if cc is not None:
        registro["categorias_causa"] = cc
    if ca is not None:
        registro["categorias_accion"] = ca
    return registro


def _put(ctx: Escenario, indicadores: list[dict[str, Any]], version: int | None = None, correo: str | None = None,
         carga_id: int | None = None) -> Any:
    correo = correo or ctx.profesor
    carga = carga_id or ctx.carga_id
    version = _version(ctx, correo, carga) if version is None else version
    ctx.respuesta = ctx.sesion(correo).put(f"/api/cargas/{carga}/mejora/borrador",
                                           json={"version": version, "indicadores": indicadores})
    return ctx.respuesta


def _post(ctx: Escenario, version: int | None = None, correo: str | None = None, carga_id: int | None = None) -> Any:
    correo = correo or ctx.profesor
    carga = carga_id or ctx.carga_id
    version = _version(ctx, correo, carga) if version is None else version
    ctx.respuesta = ctx.sesion(correo).post(f"/api/cargas/{carga}/mejora/declaracion", json={"version": version})
    return ctx.respuesta


def _tres(ctx: Escenario, cc: dict[str, Any] | None = None, ca: dict[str, Any] | None = None, **opciones: Any) -> list[dict]:
    """Los tres PI con sus textos y, por PI, las listas que pida cc y ca."""
    cc, ca = cc or {}, ca or {}
    return [_registro(ctx, pi, cc.get(pi), ca.get(pi), **opciones) for pi in PIS]


def _guardar_con_categorias(ctx: Escenario, pis: tuple[str, ...] = PIS, cc: list[str] | None = None,
                            ca: list[str] | None = None, **opciones: Any) -> None:
    registros = [_registro(ctx, pi, cc if pi in pis else None, ca if pi in pis else None, **opciones) for pi in PIS]
    assert _put(ctx, registros).status_code == 200, ctx.respuesta.text


def _de_cada_pi(cuerpo: dict[str, Any], clave: str) -> dict[str, dict[str, Any]]:
    return {i["pi"]: i for i in cuerpo[clave]["indicadores"]}


def _lista(texto: str) -> Any:
    return json.loads(texto)


def _reemplazar(ctx: Escenario, correo: str | None = None) -> int:
    """Sube la copia que reemplaza a la carga actual y la deja como B en ctx.extras["cargas"]."""
    anterior = ctx.carga_id
    contenido, nombre = ctx.copia_de(COPIA_PARA_REEMPLAZAR)
    respuesta = ctx.subir(correo or D410, contenido, nombre, "410", params={"reemplaza": str(anterior)})
    assert respuesta.status_code == 201 and respuesta.json()["estado"] == "PUBLICADA", respuesta.text
    ctx.extras["cargas"] = {"A": anterior, "B": ctx.carga_id}
    return int(ctx.carga_id)


def _conteo_de_la_mejora(ctx: Escenario) -> dict[str, int]:
    return {tabla: ctx.cuenta(tabla) for tabla in TABLAS_V1_15}


# Ayudas de la base

def _migrar_v1_17(ctx: Escenario) -> None:
    ctx.plantillas.base_desechable._psql(ctx.api.base.nombre, "-1", "-f", str(V1_17), opciones="-c client_min_messages=warning")


def _filas_de_la_mejora(ctx: Escenario) -> dict[str, list[tuple[Any, ...]]]:
    """Las filas de las cuatro tablas con las columnas que V1_17 no debe tocar."""
    columnas = {"mejora_borrador": "carga_id, version, actualizado_por",
                "mejora_borrador_pi": "carga_id, pi_id, causa, accion",
                "mejora_declaracion": "declaracion_id, carga_id, version_borrador, declarada_por",
                "mejora_declaracion_pi": "declaracion_id, pi_id, carga_id, tipo, causa, accion, logro_pct, meta_pct, semaforo"}
    return {tabla: ctx.filas(f"SELECT {lista} FROM abet.{tabla} ORDER BY 1, 2") for tabla, lista in columnas.items()}


def _cargar_con_rol(ctx: Escenario, base: Any, correo: str, archivo: str, seccion: str) -> int:
    """Carga PUBLICADA con el rol de la aplicación de la base, para una base que todavía no tiene la API."""
    with psycopg.connect(make_conninfo(base.conexion, user=base.rol_app), autocommit=True) as conexion:
        seccion_id = conexion.execute(
            "SELECT s.seccion_id FROM abet.seccion s JOIN abet.asignatura a USING (asignatura_id)"
            " WHERE a.codigo = '450002' AND s.numero = %s", (seccion,)).fetchone()[0]
        usuario_id = conexion.execute("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s",
                                      (correo,)).fetchone()[0]
        resultado = cargar(conexion, ctx.de_inventados(archivo), nombre_archivo=archivo, seccion_id=seccion_id,
                           usuario_id=usuario_id, configuracion=Configuracion(conjunto_reglas="R-2026-BORRADOR"))
    assert resultado.resultado == Resultado.PUBLICADA
    return int(resultado.carga_id)


def _pi_id(ctx: Escenario, carga_id: int, pi: str) -> int:
    return int(ctx.uno("SELECT pi_id FROM abet.carga_columna WHERE carga_id = %s AND pi_codigo = %s", carga_id, pi))


def _cabecera_de_borrador(ctx: Escenario, carga_id: int) -> None:
    ctx.api.dueno.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)"
                          " ON CONFLICT DO NOTHING", (carga_id, ctx.usuario_id(D410)))


def _cabecera_de_declaracion(ctx: Escenario, carga_id: int) -> int:
    _cabecera_de_borrador(ctx, carga_id)
    return int(ctx.uno("INSERT INTO abet.mejora_declaracion (carga_id, version_borrador, declarada_por)"
                       " VALUES (%s, 1, %s) RETURNING declaracion_id", carga_id, ctx.usuario_id(D410)))


_FILA_DECLARADA = ("INSERT INTO abet.mejora_declaracion_pi (declaracion_id, pi_id, carga_id, tipo, causa, accion, "
                   "logro_pct, meta_pct, semaforo, categorias_causa, categorias_accion) "
                   "VALUES (%s, %s, %s, 'OPORTUNIDAD_MEJORA', 'Causa de prueba.', 'Acción de prueba.', 63.6, 80.0, "
                   "'ROJO', CAST(%s AS text[]), CAST(%s AS text[]))")
_FILA_DEL_BORRADOR = ("INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion, categorias_causa, "
                      "categorias_accion) VALUES (%s, %s, %s, %s, CAST(%s AS text[]), CAST(%s AS text[]))")


def _literal(lista: str) -> list[str | None]:
    """«{ALUMNOS,ALUMNOS}» como lista de Python, de modo que la base ve la lista y no una cadena.

    Un NULL sin comillas es un elemento nulo, como en un literal de arreglo de PostgreSQL, y psycopg lo envía como None.
    """
    elementos = [] if lista == "{}" else lista.strip("{}").split(",")
    return [None if elemento == "NULL" else elemento for elemento in elementos]


def _violacion(ctx: Escenario) -> str | None:
    falla = ctx.error_directo
    return None if falla is None else falla.diag.constraint_name


def _conexion_directa(ctx: Escenario) -> None:
    ctx.directa = ctx.api.dueno


# Dado, la base y el catálogo (US-143 y US-144)

@given("que la base V1_16 tiene un borrador con texto en la 410 de 450002 y una declaración vigente de la 411")
def _base_v1_16_con_datos(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_17")
    base = ctx.api.base
    assert ctx.uno("SELECT to_regclass('abet.mejora_borrador_pi')::text") == "abet.mejora_borrador_pi"
    assert ctx.uno("SELECT count(*) FROM information_schema.columns WHERE table_schema = 'abet'"
                   " AND column_name LIKE 'categorias%%'") == 0, "la base de partida ya trae V1_17"
    c410 = _cargar_con_rol(ctx, base, D410, CORRECTO, "410")
    c411 = _cargar_con_rol(ctx, base, D411, A.EXPORT_411, "411")
    _cabecera_de_borrador(ctx, c410)
    ctx.api.dueno.execute("INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion) VALUES (%s, %s, %s, %s)",
                          (c410, _pi_id(ctx, c410, "5.1"), REGISTROS["410"]["5.1"][0], REGISTROS["410"]["5.1"][1]))
    C.declarar(ctx.api.dueno, c411, correo=D411)
    ctx.extras["antes"] = _filas_de_la_mejora(ctx)
    assert ctx.extras["antes"]["mejora_borrador_pi"] and ctx.extras["antes"]["mejora_declaracion_pi"]


@given("que la base V1_17 tiene una carga PUBLICADA de la 410 con su borrador y su declaración")
def _base_con_borrador_y_declaracion(ctx: Escenario) -> None:
    _mundo(ctx)
    # Solo el 5.1, para que los INSERT de cada ejemplo usen un PI libre (5.2) y la causa no sea la clave que falla.
    ctx.extras["declaracion_id"] = C.declarar(ctx.api.dueno, ctx.carga_id, pis=("5.1",), correo=D410)
    _conexion_directa(ctx)


@given("que la base V1_17 está abierta")
def _base_v1_17_abierta(ctx: Escenario) -> None:
    _mundo(ctx, seccion=None)
    assert ctx.uno("SELECT to_regprocedure('abet.categorias_canonicas(text[])')::text") is not None, "falta V1_17"


@given("que la base V1_17 tiene una carga PUBLICADA de la 410")
def _base_con_carga(ctx: Escenario) -> None:
    _mundo(ctx)
    _conexion_directa(ctx)


@given("que db/plataforma/neon/crear_rol_app.sql se aplica después de V1_17")
def _rol_despues_de_v1_17(ctx: Escenario) -> None:
    _mundo(ctx, seccion=None)
    assert ctx.uno("SELECT to_regprocedure('abet.categorias_canonicas(text[])')::text") is not None, "falta V1_17"
    assert ctx.uno("SELECT count(*) FROM pg_roles WHERE rolname = %s", ctx.api.base.rol_app) == 1


@given("que abet_app tiene además UPDATE de categorias_causa en abet.mejora_declaracion_pi")
def _permiso_de_mas(ctx: Escenario) -> None:
    _mundo(ctx, seccion=None)
    rol = ctx.api.base.rol_app
    # Un permiso de más y uno de menos que el archivo promete. Se agregan dentro de una copia del archivo, antes de su
    # comprobación final, porque el archivo empieza por revocar todo y un permiso anterior no sobreviviría a su inicio.
    ctx.extras["variantes"] = [
        (f"GRANT UPDATE (categorias_causa) ON abet.mejora_declaracion_pi TO {rol}", "actualiza otras columnas"),
        (f"REVOKE INSERT (categorias_causa) ON abet.mejora_borrador_pi FROM {rol}", "inserta otras columnas")]


@given("que la base está en V1_16")
def _base_en_v1_16(ctx: Escenario) -> None:
    ctx.crear_base("antes_de_v1_17")
    assert ctx.uno("SELECT to_regprocedure('abet.categorias_canonicas(text[])')::text") is None
    ctx.extras["solo_aplicar"] = True


@given("que la base desechable ejecuta ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC y "
       "después migra hasta V1_17 y revoca a PUBLIC el EXECUTE de abet.categorias_canonicas(text[])")
def _base_con_privilegios_revocados(ctx: Escenario) -> None:
    """La base de Neon sin el EXECUTE de PUBLIC. ALTER DEFAULT PRIVILEGES solo suma a los permisos por defecto globales y no
    quita el EXECUTE que PUBLIC recibe al crear la función (PostgreSQL 18), así que el REVOKE explícito arma el peor caso.
    Con él, el EXECUTE de abet_app depende solo de la concesión de crear_rol_app.sql."""
    base_desechable = ctx.plantillas.base_desechable
    sin_rol = base_desechable.crear(rol_app=False, datos_2026_2=False, hasta=(1, 16))
    rol = f"{sin_rol.nombre.replace('abet_demo_', 'abet_demo_app_', 1)}"
    base = replace(sin_rol, rol_app=rol, conexion_app=base_desechable._conexion(sin_rol.nombre, rol))
    ctx.pila.callback(base_desechable.borrar, base)
    psql = base_desechable._psql
    psql(base.nombre, "-c", "ALTER DEFAULT PRIVILEGES IN SCHEMA abet REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC")
    psql(base.nombre, "-1", "-f", str(V1_17), opciones="-c client_min_messages=warning")
    psql(base.nombre, "-c", "REVOKE EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) FROM PUBLIC")
    psql(base.nombre, "-f", str(DATOS_2026_2))
    ctx.extras["base_estricta"] = base
    with psycopg.connect(base.conexion, autocommit=True) as dueno:
        assert dueno.execute("SELECT has_function_privilege('public', 'abet.categorias_canonicas(text[])', 'EXECUTE')"
                             ).fetchone()[0] is False, "PUBLIC conserva el EXECUTE y el escenario no prueba nada"


# Dado, el borrador (US-145 y US-147)

@given('que "docente410@example.invalid" tiene la sesión iniciada con rol "PROFESOR" y la 410 de 450002 tiene una carga '
       "PUBLICADA")
def _profesor_con_carga(ctx: Escenario) -> None:
    _mundo(ctx)
    ctx.sesion(D410)


@given("que la 410 de 450002 tiene una carga PUBLICADA sin borrador ni declaración")
def _carga_sin_texto(ctx: Escenario) -> None:
    _mundo(ctx, "doble_rol")
    assert _mejora(ctx)["borrador"] is None and _mejora(ctx)["declaracion"] is None


@given('que "docente410@example.invalid" tiene la sesión iniciada y la 410 de 450002 tiene una carga PUBLICADA')
def _profesor_con_carga_sin_rol(ctx: Escenario) -> None:
    _mundo(ctx)


@given("que la 410 de 450002 tiene una carga PUBLICADA")
def _la_410_publicada(ctx: Escenario) -> None:
    _mundo(ctx)


@given("que el borrador de la 410 trae para 5.1 las dos listas llenas")
def _borrador_con_5_1_clasificado(ctx: Escenario) -> None:
    _mundo(ctx)
    assert _put(ctx, [_registro(ctx, "5.1", ["ALUMNOS"], ["CONTENIDO"])], 0).status_code == 200, ctx.respuesta.text


@given("que el borrador de la 410 trae las dos listas llenas en 5.1 y en 5.2")
def _borrador_con_dos_clasificados(ctx: Escenario) -> None:
    _mundo(ctx)
    registros = [_registro(ctx, pi, ["ALUMNOS"], ["CONTENIDO"]) for pi in ("5.1", "5.2")]
    assert _put(ctx, registros, 0).status_code == 200, ctx.respuesta.text


@given('que "docente410@example.invalid" tiene la sesión iniciada y el borrador de la 410 está en la versión 1')
def _borrador_en_la_version_1(ctx: Escenario) -> None:
    _mundo(ctx)
    assert _put(ctx, [_registro(ctx, "5.1", ["ALUMNOS"], ["CONTENIDO"])], 0).json()["version"] == 1
    ctx.extras["antes_del_borrador"] = _mejora(ctx)["borrador"]


@given('que la carga de la 411 está RECHAZADA y "docente411@example.invalid" es su profesor')
def _carga_411_rechazada(ctx: Escenario) -> None:
    _mundo(ctx, seccion=None)
    ctx.carga_id = C.rechazar(ctx.api.dueno, motivo="PI_DEL_PLAN_AUSENTE", nombre_archivo="rechazada_411.xlsx", pi="5.1",
                              numero="411")
    ctx.profesor = D411
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", ctx.carga_id) == "RECHAZADA"


@given("que la validación de la API de las categorías está desactivada en la prueba")
def _sin_validacion_de_categorias(ctx: Escenario) -> None:
    _mundo(ctx)
    ctx.request.getfixturevalue("monkeypatch").setattr(mejora, "_revisar_categorias", lambda elementos: None)
    ctx.request.getfixturevalue("caplog").set_level(logging.INFO, logger="abet.api")


@given('que el borrador de la 410 trae para 5.2 categorias_causa ["ALUMNOS"] y ninguna causa ni acción')
def _categoria_sin_texto(ctx: Escenario) -> None:
    _mundo(ctx)
    registro = _registro(ctx, "5.2", ["ALUMNOS"], texto=False)
    assert _put(ctx, [registro], 0).status_code == 200, ctx.respuesta.text


@given("la carga de la 410 ya no está PUBLICADA porque otra la reemplaza")
def _reemplazada(ctx: Escenario) -> None:
    _reemplazar(ctx)
    cargas = ctx.extras["cargas"]
    assert ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", cargas["A"]) == "REEMPLAZADA"


@given('que el borrador de la 410 está en la versión 2 con categorias_causa ["ALUMNOS"] en 5.1')
def _borrador_en_la_version_2(ctx: Escenario) -> None:
    _mundo(ctx)
    assert _put(ctx, [_registro(ctx, "5.1")], 0).status_code == 200, ctx.respuesta.text
    assert _put(ctx, [_registro(ctx, "5.1", ["ALUMNOS"])], 1).json()["version"] == 2


@given('que el borrador de la 410 tiene categorías y "direccion.amb@example.invalid" no dicta esa sección')
def _borrador_visto_por_la_coordinacion(ctx: Escenario) -> None:
    _mundo(ctx, "doble_rol")
    assert _put(ctx, _tres(ctx, dict.fromkeys(PIS, ["ALUMNOS"]), dict.fromkeys(PIS, ["METODOLOGIA", "CONTENIDO"])),
                0).status_code == 200, ctx.respuesta.text
    assert _post(ctx, 1).status_code == 201, ctx.respuesta.text
    assert ctx.uno("SELECT count(*) FROM acceso.docente_seccion WHERE usuario_id = %s AND seccion_id = %s",
                   ctx.usuario_id(DIRECCION), ctx.seccion_id("410")) == 0


@given('que la carga A de la 410 tiene una declaración vigente con categorias_causa ["ALUMNOS"] y categorias_accion '
       '["METODOLOGIA"] en 5.1')
def _a_declarada_con_categorias(ctx: Escenario) -> None:
    _mundo(ctx)
    registros = _tres(ctx, {"5.1": ["ALUMNOS"]}, {"5.1": ["METODOLOGIA"]})
    assert _put(ctx, registros, 0).status_code == 200 and _post(ctx, 1).status_code == 201, ctx.respuesta.text


@given("que la carga B de la 410 reemplaza a A y no tiene borrador ni declaración")
def _b_reemplaza_a_a(ctx: Escenario) -> None:
    _reemplazar(ctx)
    assert _mejora(ctx)["borrador"] is not None and _mejora(ctx)["declaracion"] is None


@given("que la carga A de la 410 tiene una declaración hecha antes de V1_17")
def _a_declarada_antes_de_v1_17(ctx: Escenario) -> None:
    # Una declaración sin categorías es la de antes de V1_17: sus filas llevan las dos listas con el valor por defecto.
    _mundo(ctx)
    C.declarar(ctx.api.dueno, ctx.carga_id, correo=D410)
    assert ctx.filas("SELECT DISTINCT categorias_causa, categorias_accion FROM abet.mejora_declaracion_pi") == [([], [])]


@given("que la carga B de la 410 la reemplaza sin borrador")
def _b_la_reemplaza_sin_borrador(ctx: Escenario) -> None:
    _reemplazar(ctx)


@given('que el borrador de la carga A trae para 5.1 categorias_causa ["ALUMNOS"] con la causa nula y acción con texto y '
       'categorias_accion ["CONTENIDO"]')
def _a_con_categoria_sin_texto(ctx: Escenario) -> None:
    _mundo(ctx)
    registro = _registro(ctx, "5.1", ["ALUMNOS"], ["CONTENIDO"], causa=None)
    assert _put(ctx, [registro], 0).status_code == 200, ctx.respuesta.text


@given("que la carga B la reemplaza sin borrador ni declaración")
def _b_la_reemplaza_sin_nada(ctx: Escenario) -> None:
    _reemplazar(ctx)


@given('que la carga A declara 5.3 como OPORTUNIDAD_MEJORA con categorias_causa ["CONTENIDO"]')
def _a_declara_5_3_como_om(ctx: Escenario) -> None:
    _mundo(ctx)
    registros = _tres(ctx, {"5.3": ["CONTENIDO"]}, {"5.3": ["METODOLOGIA"]})
    assert _put(ctx, registros, 0).status_code == 200 and _post(ctx, 1).status_code == 201, ctx.respuesta.text
    assert _de_cada_pi(_mejora(ctx), "declaracion")["5.3"]["tipo"] == "OPORTUNIDAD_MEJORA"


@given("que la carga B, con otras cifras, deja 5.3 como BUENA_PRACTICA")
def _b_deja_5_3_como_bp(ctx: Escenario) -> None:
    _reemplazar(ctx)
    assert _tipos(ctx, D410, ctx.carga_id)["5.3"] == "BUENA_PRACTICA"


@given("que la carga A no tiene declaración y su borrador trae texto y categorías en 5.1")
def _a_con_borrador_clasificado(ctx: Escenario) -> None:
    _mundo(ctx)
    assert _put(ctx, [_registro(ctx, "5.1", ["ALUMNOS"], ["CONTENIDO", "METODOLOGIA"])], 0).status_code == 200


@given("que la carga B la reemplaza")
def _b_la_reemplaza(ctx: Escenario) -> None:
    _reemplazar(ctx)


@given('que "direccion.amb@example.invalid" reemplaza la carga de la 410 y la carga anterior tiene declaración con categorías')
def _la_coordinacion_reemplaza(ctx: Escenario) -> None:
    _mundo(ctx, "doble_rol")
    assert _put(ctx, _tres(ctx, dict.fromkeys(PIS, ["ALUMNOS"]), dict.fromkeys(PIS, ["CONTENIDO"])),
                0).status_code == 200 and _post(ctx, 1).status_code == 201, ctx.respuesta.text
    ctx.extras["con_sesion"] = DIRECCION
    _reemplazar(ctx, DIRECCION)


# Dado, la declaración (US-146)

def _exigencia(ctx: Escenario, valor: str, seccion: str | None = "410") -> None:
    _mundo(ctx, seccion=seccion, exigir=(valor == "1"))


@given("que EXIGIR_CLASIFICACION vale 1 y el borrador de la 410 trae causa y acción en 5.1, 5.2 y 5.3 y categorías solo en "
       "5.1 y 5.2")
def _exigencia_con_5_3_sin_clasificar(ctx: Escenario) -> None:
    _exigencia(ctx, "1")
    registros = _tres(ctx, {"5.1": ["ALUMNOS"], "5.2": ["CONTENIDO"]}, {"5.1": ["METODOLOGIA"], "5.2": ["ALUMNOS"]})
    assert _put(ctx, registros, 0).status_code == 200, ctx.respuesta.text


@given('que EXIGIR_CLASIFICACION vale 1 y el borrador de la 410 trae en 5.3 categorias_causa ["CONTENIDO"] y '
       "categorias_accion vacía")
def _exigencia_con_una_lista_vacia(ctx: Escenario) -> None:
    _exigencia(ctx, "1")
    registros = _tres(ctx, {"5.1": ["ALUMNOS"], "5.2": ["ALUMNOS"], "5.3": ["CONTENIDO"]},
                      {"5.1": ["CONTENIDO"], "5.2": ["CONTENIDO"]})
    assert _put(ctx, registros, 0).status_code == 200, ctx.respuesta.text


@given("que EXIGIR_CLASIFICACION vale 1")
def _exigencia_encendida(ctx: Escenario) -> None:
    _exigencia(ctx, "1")


@given("que EXIGIR_CLASIFICACION vale 1 y la 412 de 450002 tiene 5.1 y 5.3 BUENA_PRACTICA y 5.2 OPORTUNIDAD_MEJORA")
def _exigencia_con_la_412(ctx: Escenario) -> None:
    _exigencia(ctx, "1", "412")
    assert _tipos(ctx, VARIAS, ctx.carga_id) == {"5.1": "BUENA_PRACTICA", "5.2": "OPORTUNIDAD_MEJORA",
                                                 "5.3": "BUENA_PRACTICA"}


@given("que el borrador de la 412 clasifica la causa y la acción de los tres PI")
def _borrador_clasificado_de_la_412(ctx: Escenario) -> None:
    registros = _tres(ctx, {"5.1": ["ALUMNOS"], "5.2": ["METODOLOGIA", "CONTENIDO"], "5.3": ["ARTICULACION_CURRICULAR"]},
                      {"5.1": ["CONTENIDO"], "5.2": ["ALUMNOS", "METODOLOGIA"], "5.3": ["ARTICULACION_CURRICULAR"]})
    assert _put(ctx, registros, 0).status_code == 200, ctx.respuesta.text


@given("que EXIGIR_CLASIFICACION vale 0 y el borrador de la 410 trae causa y acción en los tres PI y ninguna categoría")
def _apagada_sin_categorias(ctx: Escenario) -> None:
    _exigencia(ctx, "0")
    assert _put(ctx, _tres(ctx), 0).status_code == 200, ctx.respuesta.text


@given('que EXIGIR_CLASIFICACION vale 0 y el borrador de la 410 trae en 5.1 categorias_causa ["ALUMNOS"] y '
       "categorias_accion vacía")
def _apagada_con_una_lista_llena(ctx: Escenario) -> None:
    _exigencia(ctx, "0")
    assert _put(ctx, _tres(ctx, {"5.1": ["ALUMNOS"]}), 0).status_code == 200, ctx.respuesta.text


@given("que la revisión de la API de la clasificación está desactivada en la prueba y el borrador trae una sola lista llena")
def _sin_revision_de_la_clasificacion(ctx: Escenario) -> None:
    _exigencia(ctx, "0")
    ctx.request.getfixturevalue("monkeypatch").setattr(mejora, "_revisar_clasificacion", lambda registros, exigir: None)
    ctx.request.getfixturevalue("caplog").set_level(logging.INFO, logger="abet.api")
    assert _put(ctx, _tres(ctx, {"5.1": ["ALUMNOS"]}), 0).status_code == 200, ctx.respuesta.text


@given('que la 410 tiene una declaración sin clasificar y "docente410@example.invalid" guarda un borrador con categorías '
       "en los tres PI")
def _declaracion_sin_clasificar_y_borrador_clasificado(ctx: Escenario) -> None:
    _exigencia(ctx, "0")
    assert _put(ctx, _tres(ctx), 0).status_code == 200 and _post(ctx, 1).status_code == 201, ctx.respuesta.text
    ctx.extras["anterior"] = ctx.filas("SELECT * FROM abet.mejora_declaracion_pi ORDER BY declaracion_id, pi_id")
    cc, ca = dict.fromkeys(PIS, ["ALUMNOS"]), dict.fromkeys(PIS, ["CONTENIDO", "METODOLOGIA"])
    assert _put(ctx, _tres(ctx, cc, ca), 1).json()["version"] == 2


@given("que la 410 tiene una declaración hecha antes de V1_17")
def _declaracion_anterior(ctx: Escenario) -> None:
    _mundo(ctx)
    C.declarar(ctx.api.dueno, ctx.carga_id, correo=D410)


@given('que EXIGIR_CLASIFICACION vale "si"')
def _valor_ajeno(ctx: Escenario) -> None:
    ctx.extras["valores"] = ["si"]


@given('que EXIGIR_CLASIFICACION vale "" o "   "')
def _valor_vacio(ctx: Escenario) -> None:
    ctx.extras["valores"] = ["", "   "]


@given("que dos cargas inventadas idénticas de la 410 declaran el mismo texto, una con categorías en sus tres PI y otra "
       "sin ellas")
def _dos_declaraciones_del_mismo_texto(ctx: Escenario) -> None:
    # El R-17 sale de la declaración vigente de una carga. Para comparar el mismo libro con y sin categorías, la misma
    # carga declara dos veces el mismo texto, primero sin ellas y después con ellas, y cada vez se descarga el R-17.
    _exigencia(ctx, "0")
    assert _put(ctx, _tres(ctx), 0).status_code == 200 and _post(ctx, 1).status_code == 201, ctx.respuesta.text
    ctx.extras["r17"] = [_descargar_r17(ctx)]
    cc, ca = dict.fromkeys(PIS, ["ALUMNOS", "CONTENIDO"]), dict.fromkeys(PIS, ["METODOLOGIA"])
    assert _put(ctx, _tres(ctx, cc, ca), 1).json()["version"] == 2
    assert _post(ctx, 2).status_code == 201, ctx.respuesta.text
    assert _de_cada_pi(_mejora(ctx), "declaracion")["5.1"]["categorias_causa"] == ["CONTENIDO", "ALUMNOS"]


@given("que abet_carga/r17.py define LOGRADO y NO_LOGRADO")
def _r17_define_los_textos(ctx: Escenario) -> None:
    assert isinstance(r17.LOGRADO, str) and isinstance(r17.NO_LOGRADO, str)


@given("que un cliente que no envía categorías guarda un borrador completo en la 410")
def _cliente_anterior(ctx: Escenario) -> None:
    _exigencia(ctx, "0")
    registros = _tres(ctx)
    assert all("categorias_causa" not in r and "categorias_accion" not in r for r in registros)
    assert _put(ctx, registros, 0).status_code == 200, ctx.respuesta.text


@given("que EXIGIR_CLASIFICACION vale 1 y el borrador de la 410 tiene un PI sin categorías")
def _exigencia_con_un_pi_sin_categorias(ctx: Escenario) -> None:
    _exigencia(ctx, "1")
    ctx.request.getfixturevalue("caplog").set_level(logging.DEBUG, logger="abet.api")
    registros = _tres(ctx, {"5.1": ["ALUMNOS"], "5.2": ["ALUMNOS"]}, {"5.1": ["CONTENIDO"], "5.2": ["CONTENIDO"]})
    assert _put(ctx, registros, 0).status_code == 200, ctx.respuesta.text


# Cuando, la base (US-143 y US-144)

@when("se aplica la migración V1_17")
def _aplica_v1_17(ctx: Escenario) -> None:
    _migrar_v1_17(ctx)


@when(parsers.re(r"un INSERT en (?P<tabla>abet\.mejora_borrador_pi|abet\.mejora_declaracion_pi) trae "
                 r"(?P<campo>categorias_causa|categorias_accion) igual a (?P<lista>\{.*\})"))
def _insert_con_lista_ajena(ctx: Escenario, tabla: str, campo: str, lista: str) -> None:
    carga_id, pi_id = ctx.carga_id, _pi_id(ctx, ctx.carga_id, "5.2")
    # La otra lista queda canónica y llena, así la única restricción que puede fallar es la de la lista que se prueba.
    valores = {"categorias_causa": ["ALUMNOS"], "categorias_accion": ["CONTENIDO"]} | {campo: _literal(lista)}
    assert (None in valores[campo]) == ("NULL" in lista), "el NULL del ejemplo debe llegar como un elemento nulo"
    if tabla.endswith("borrador_pi"):
        ctx.intentar(_FILA_DEL_BORRADOR, carga_id, pi_id, "Causa de prueba.", "Acción de prueba.",
                     valores["categorias_causa"], valores["categorias_accion"])
    else:
        ctx.intentar(_FILA_DECLARADA, ctx.extras["declaracion_id"], pi_id, carga_id, valores["categorias_causa"],
                     valores["categorias_accion"])
    assert ctx.error_directo is not None, "la base admitió una lista que no es canónica"


@when("se evalúa abet.categorias_canonicas con la lista vacía y con las cuatro categorías en el orden del catálogo")
def _evalua_la_funcion(ctx: Escenario) -> None:
    ctx.extras["evaluaciones"] = [
        ctx.uno("SELECT abet.categorias_canonicas(CAST(%s AS text[]))", []),
        ctx.uno("SELECT abet.categorias_canonicas(CAST(%s AS text[]))", CODIGOS)]


@when("se inserta una fila de abet.mejora_declaracion_pi con categorias_causa {ALUMNOS} y categorias_accion vacía")
def _inserta_declaracion_a_medias(ctx: Escenario) -> None:
    declaracion_id = _cabecera_de_declaracion(ctx, ctx.carga_id)
    ctx.extras["declaracion_id"] = declaracion_id
    ctx.intentar(_FILA_DECLARADA, declaracion_id, _pi_id(ctx, ctx.carga_id, "5.1"), ctx.carga_id, ["ALUMNOS"], [])


@when("se inserta una fila de abet.mejora_borrador_pi con categorias_causa {ALUMNOS}, categorias_accion vacía y causa nula")
def _inserta_borrador_parcial(ctx: Escenario) -> None:
    _cabecera_de_borrador(ctx, ctx.carga_id)
    ctx.intentar(_FILA_DEL_BORRADOR, ctx.carga_id, _pi_id(ctx, ctx.carga_id, "5.1"), None, None, ["ALUMNOS"], [])


@when("la prueba lista los permisos con has_column_privilege")
def _lista_los_permisos(ctx: Escenario) -> None:
    rol = ctx.api.base.rol_app

    def tiene(tabla: str, columna: str, permiso: str) -> bool:
        return bool(ctx.uno("SELECT has_column_privilege(%s, %s, %s, %s)", rol, f"abet.{tabla}", columna, permiso))

    ctx.extras["permisos"] = {
        ("mejora_borrador_pi", columna, permiso): tiene("mejora_borrador_pi", columna, permiso)
        for columna in ("categorias_causa", "categorias_accion") for permiso in ("INSERT", "UPDATE")}
    ctx.extras["permisos"] |= {
        ("mejora_declaracion_pi", columna, permiso): tiene("mejora_declaracion_pi", columna, permiso)
        for columna in ("categorias_causa", "categorias_accion", "causa") for permiso in ("INSERT", "UPDATE")}


def _copia_de_crear_rol_app(tmp_path: Path, nombre: str, antes_del_final: str = "", quitar: str = "") -> Path:
    texto = ROL_APP.read_text(encoding="utf-8")
    ancla = "-- Comprobación final."
    assert texto.count(ancla) == 1
    if quitar:
        assert texto.count(quitar) == 1, "la concesión de EXECUTE no está marcada como esta prueba espera"
        texto = texto.replace(quitar, "")
    copia = tmp_path / nombre
    copia.write_text(texto.replace(ancla, antes_del_final + ancla), encoding="utf-8")
    return copia


def _permisos(ctx: Escenario, base: Any = None) -> list[tuple[Any, ...]]:
    """Foto de los permisos de la aplicación sobre cada columna y tabla de abet y acceso, para comparar dos momentos."""
    rol = (base or ctx.api.base).rol_app
    return ctx.filas(
        "SELECT n.nspname, c.relname, a.attname, has_column_privilege(%s, c.oid, a.attnum, 'SELECT'),"
        " has_column_privilege(%s, c.oid, a.attnum, 'INSERT'), has_column_privilege(%s, c.oid, a.attnum, 'UPDATE'),"
        " has_table_privilege(%s, c.oid, 'DELETE'), has_table_privilege(%s, c.oid, 'TRUNCATE')"
        " FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace"
        " WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p') AND a.attnum > 0 AND NOT a.attisdropped"
        " ORDER BY 1, 2, 3", rol, rol, rol, rol, rol)


# Los permisos de abet_app que deja el crear_rol_app.sql de la spec 016, el blob 48709b4 de origin/develop (último cambio en
# 28ab69b, V1_15, que develop conserva después de fusionar la 016), aplicado a una base en V1_16 y fotografiado con
# _foto_de_permisos(). Es una lista fija, porque comparar el archivo de la 017 con su propia corrida no prueba que conserve
# lo de la 016. No hay secuencias ni funciones, porque V1_16 no las trae.
PERMISOS_DE_LA_016 = [
    ('columna', 'abet.carga.estado', 'UPDATE'),
    ('columna', 'abet.carga.filas_aceptadas', 'UPDATE'),
    ('columna', 'abet.carga.filas_leidas', 'UPDATE'),
    ('columna', 'abet.carga.filas_rechazadas', 'UPDATE'),
    ('columna', 'abet.carga.terminada_en', 'UPDATE'),
    ('columna', 'abet.mejora_borrador.actualizado_en', 'UPDATE'),
    ('columna', 'abet.mejora_borrador.actualizado_por', 'INSERT,UPDATE'),
    ('columna', 'abet.mejora_borrador.carga_id', 'INSERT'),
    ('columna', 'abet.mejora_borrador.version', 'INSERT,UPDATE'),
    ('columna', 'abet.mejora_borrador_pi.accion', 'INSERT,UPDATE'),
    ('columna', 'abet.mejora_borrador_pi.carga_id', 'INSERT'),
    ('columna', 'abet.mejora_borrador_pi.causa', 'INSERT,UPDATE'),
    ('columna', 'abet.mejora_borrador_pi.pi_id', 'INSERT'),
    ('columna', 'acceso.intento_fallido.hash_cuenta', 'INSERT'),
    ('columna', 'acceso.sesion.expira_en', 'UPDATE'),
    ('columna', 'acceso.sesion.hash_token', 'INSERT'),
    ('columna', 'acceso.sesion.usuario_id', 'INSERT'),
    ('esquema', 'abet', 'USAGE'),
    ('esquema', 'acceso', 'USAGE'),
    ('tabla', 'abet.archivo_origen', 'INSERT,SELECT'),
    ('tabla', 'abet.asignatura', 'SELECT'),
    ('tabla', 'abet.asignatura_competencia', 'SELECT'),
    ('tabla', 'abet.asignatura_so', 'SELECT'),
    ('tabla', 'abet.carga', 'INSERT,SELECT'),
    ('tabla', 'abet.carga_columna', 'INSERT,SELECT'),
    ('tabla', 'abet.carga_fila', 'INSERT,SELECT'),
    ('tabla', 'abet.carrera', 'SELECT'),
    ('tabla', 'abet.catalogo_version', 'SELECT'),
    ('tabla', 'abet.catalogo_vigencia', 'SELECT'),
    ('tabla', 'abet.competencia', 'SELECT'),
    ('tabla', 'abet.competencia_so', 'SELECT'),
    ('tabla', 'abet.conjunto_reglas', 'SELECT'),
    ('tabla', 'abet.conversion_nivel_0_1', 'SELECT'),
    ('tabla', 'abet.estudiante', 'INSERT,SELECT'),
    ('tabla', 'abet.facultad', 'SELECT'),
    ('tabla', 'abet.instrumento', 'SELECT'),
    ('tabla', 'abet.medicion', 'INSERT,SELECT'),
    ('tabla', 'abet.mejora_borrador', 'SELECT'),
    ('tabla', 'abet.mejora_borrador_pi', 'SELECT'),
    ('tabla', 'abet.mejora_declaracion', 'INSERT,SELECT'),
    ('tabla', 'abet.mejora_declaracion_pi', 'INSERT,SELECT'),
    ('tabla', 'abet.parametro', 'SELECT'),
    ('tabla', 'abet.parametro_valor', 'SELECT'),
    ('tabla', 'abet.periodo', 'SELECT'),
    ('tabla', 'abet.pi', 'SELECT'),
    ('tabla', 'abet.plan_estudios', 'SELECT'),
    ('tabla', 'abet.plan_medicion', 'SELECT'),
    ('tabla', 'abet.rechazo_fila', 'INSERT,SELECT'),
    ('tabla', 'abet.rubrica_nivel', 'SELECT'),
    ('tabla', 'abet.seccion', 'SELECT'),
    ('tabla', 'abet.so', 'SELECT'),
    ('tabla', 'abet.v_r17_por_pi', 'SELECT'),
    ('tabla', 'abet.v_tabla_maestra_pi', 'SELECT'),
    ('tabla', 'acceso.coordinacion_alcance', 'SELECT'),
    ('tabla', 'acceso.credencial', 'SELECT'),
    ('tabla', 'acceso.docente_seccion', 'SELECT'),
    ('tabla', 'acceso.intento_fallido', 'SELECT'),
    ('tabla', 'acceso.sesion', 'SELECT'),
    ('tabla', 'acceso.usuario_autorizado', 'SELECT'),
]

_FOTO_DE_PERMISOS = """
SELECT tipo, objeto, string_agg(permiso, ',' ORDER BY permiso) AS permisos FROM (
SELECT 'tabla' AS tipo, n.nspname || '.' || c.relname AS objeto, p.permiso
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
CROSS JOIN unnest(ARRAY['SELECT', 'INSERT', 'UPDATE', 'DELETE', 'TRUNCATE', 'REFERENCES', 'TRIGGER']) AS p (permiso)
WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p', 'v', 'm', 'f') AND has_table_privilege(%(rol)s, c.oid, p.permiso)
UNION ALL
SELECT 'columna', n.nspname || '.' || c.relname || '.' || a.attname, p.permiso
FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid JOIN pg_namespace n ON n.oid = c.relnamespace
CROSS JOIN unnest(ARRAY['SELECT', 'INSERT', 'UPDATE', 'REFERENCES']) AS p (permiso)
WHERE n.nspname IN ('abet', 'acceso') AND c.relkind IN ('r', 'p', 'v', 'm', 'f') AND a.attnum > 0 AND NOT a.attisdropped
  AND has_column_privilege(%(rol)s, c.oid, a.attnum, p.permiso) AND NOT has_table_privilege(%(rol)s, c.oid, p.permiso)
UNION ALL
SELECT 'esquema', n.nspname, p.permiso
FROM pg_namespace n CROSS JOIN unnest(ARRAY['USAGE', 'CREATE']) AS p (permiso)
WHERE n.nspname IN ('abet', 'acceso') AND has_schema_privilege(%(rol)s, n.oid, p.permiso)
UNION ALL
SELECT 'secuencia', n.nspname || '.' || c.relname, p.permiso
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
CROSS JOIN unnest(ARRAY['USAGE', 'SELECT', 'UPDATE']) AS p (permiso)
WHERE n.nspname IN ('abet', 'acceso') AND c.relkind = 'S' AND has_sequence_privilege(%(rol)s, c.oid, p.permiso)
UNION ALL
SELECT 'funcion', n.nspname || '.' || f.oid::regprocedure::text, 'EXECUTE'
FROM pg_proc f JOIN pg_namespace n ON n.oid = f.pronamespace
WHERE n.nspname IN ('abet', 'acceso') AND has_function_privilege(%(rol)s, f.oid, 'EXECUTE')
) AS foto GROUP BY tipo, objeto ORDER BY tipo, objeto
"""


def _foto_de_permisos(conexion: psycopg.Connection, rol: str) -> list[tuple[str, str, str]]:
    """Los permisos del rol sobre tablas, columnas, esquemas, secuencias y funciones de abet y acceso, ordenados.

    Cuenta también lo que llega por PUBLIC, como has_*_privilege. Una columna solo aparece si su permiso no viene de la
    tabla entera, así que la lista no repite cada columna de una tabla con SELECT.
    """
    return [tuple(fila) for fila in conexion.execute(_FOTO_DE_PERMISOS, {"rol": rol}).fetchall()]


def _anotar_las_concesiones(ctx: Escenario) -> None:
    """Un disparador de eventos anota cada GRANT con el tipo de objeto, para ver lo que el archivo intenta."""
    ctx.api.dueno.execute("CREATE TABLE public.concesiones_anotadas (etiqueta text, tipo text)")
    ctx.api.dueno.execute(
        "CREATE FUNCTION public.anotar_concesion() RETURNS event_trigger LANGUAGE plpgsql AS $$ BEGIN"
        " INSERT INTO public.concesiones_anotadas SELECT command_tag, object_type FROM"
        " pg_event_trigger_ddl_commands(); END $$")
    ctx.api.dueno.execute("CREATE EVENT TRIGGER anotar_concesiones ON ddl_command_end WHEN TAG IN ('GRANT')"
                          " EXECUTE FUNCTION public.anotar_concesion()")


@when("se aplica db/plataforma/neon/crear_rol_app.sql")
def _aplica_crear_rol_app(ctx: Escenario) -> None:
    psql = ctx.plantillas.base_desechable._psql
    ErrorDeBase = ctx.plantillas.base_desechable.ErrorDeBase
    tmp_path = ctx.request.getfixturevalue("tmp_path")
    if "variantes" in ctx.extras:
        base, rol = ctx.api.base, ctx.api.base.rol_app
        antes = _permisos(ctx)
        ctx.extras["fallas"] = []
        for indice, (orden, _) in enumerate(ctx.extras["variantes"]):
            copia = _copia_de_crear_rol_app(tmp_path, f"con_un_cambio_{indice}.sql", orden + ";\n")
            with pytest.raises(ErrorDeBase) as falla:
                psql(base.nombre, "-v", f"rol_app={rol}", "-f", str(copia))
            ctx.extras["fallas"].append(str(falla.value))
        ctx.extras["permisos_antes"], ctx.extras["permisos_despues"] = antes, _permisos(ctx)
    elif "solo_aplicar" in ctx.extras:
        base = ctx.api.base
        _anotar_las_concesiones(ctx)
        ctx.extras["permisos_antes"] = _permisos(ctx)
        psql(base.nombre, "-v", f"rol_app={base.rol_app}", "-f", str(ROL_APP))
        ctx.extras["permisos_despues"] = _permisos(ctx)
        ctx.extras["foto_despues"] = _foto_de_permisos(ctx.api.dueno, base.rol_app)
    else:
        base = ctx.extras["base_estricta"]
        _anotar_las_concesiones_en(ctx, base)
        psql(base.nombre, "-v", f"rol_app={base.rol_app}", "-f", str(ROL_APP))


def _anotar_las_concesiones_en(ctx: Escenario, base: Any) -> None:
    ctx.api = type("ApiDeLaBase", (), {})()
    ctx.api.base = base
    ctx.api.dueno = ctx.pila.enter_context(psycopg.connect(base.conexion, autocommit=True))

    def uno(consulta: str, *parametros: object) -> Any:
        return ctx.api.dueno.execute(consulta, parametros or None).fetchone()[0]

    ctx.api.uno = uno
    ctx.api.conteos = lambda: {}
    _anotar_las_concesiones(ctx)


# Cuando, el catálogo y la ruta 14

@when(parsers.re(r'"(?P<profesor>[^"]+)" y "(?P<coordinacion>[^"]+)" piden GET /api/cargas/\{carga_id\}/mejora'))
def _piden_la_ruta_14(ctx: Escenario, profesor: str, coordinacion: str) -> None:
    ctx.extras["respuestas"] = {correo: ctx.sesion(correo).get(f"/api/cargas/{ctx.carga_id}/mejora")
                                for correo in (profesor, coordinacion)}


@when(parsers.re(r"pide GET /api/cargas/\{carga_id\}/mejora"))
def _pide_la_ruta_14(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(D410).get(f"/api/cargas/{ctx.carga_id}/mejora")


@when("la prueba compara los códigos de abet_carga/categorias.py con los que acepta abet.categorias_canonicas")
def _compara_los_codigos(ctx: Escenario) -> None:
    definicion = ctx.uno("SELECT pg_get_functiondef('abet.categorias_canonicas(text[])'::regprocedure)")
    ctx.extras["de_la_base"] = set(re.findall(r"'([A-Z_]+)'", definicion))
    ctx.extras["evaluaciones"] = [
        ctx.uno("SELECT abet.categorias_canonicas(CAST(%s AS text[]))", CODIGOS),
        ctx.uno("SELECT abet.categorias_canonicas(CAST(%s AS text[]))", ["OTRA_CATEGORIA"]),
        *[ctx.uno("SELECT abet.categorias_canonicas(CAST(%s AS text[]))", [codigo]) for codigo in CODIGOS]]


@given("que la ruta 14 entrega el catálogo")
def _la_ruta_14_entrega_el_catalogo(ctx: Escenario) -> None:
    _mundo(ctx)
    ctx.extras["catalogo"] = _mejora(ctx)["categorias"]


@when("la prueba lee el texto de ayuda de cada categoría")
def _lee_la_ayuda(ctx: Escenario) -> None:
    ctx.extras["ayuda"] = {c["codigo"]: c["ayuda"] for c in ctx.extras["catalogo"]}


# Cuando, el borrador

@when(parsers.re(r"guarda el borrador con version (?P<version>[0-9]+), el PI (?P<pi>[0-9.]+) con su causa, su acción, "
                 rf"categorias_causa (?P<cc>{LISTA}) y categorias_accion (?P<ca>{LISTA})"))
def _guarda_con_categorias(ctx: Escenario, version: str, pi: str, cc: str, ca: str) -> None:
    _put(ctx, [_registro(ctx, pi, _lista(cc), _lista(ca))], int(version))


@when(parsers.re(r'"(?P<correo>[^"]+)" guarda la versión 1 con el PI 5\.1 sin las claves de categorías'))
def _guarda_sin_las_claves(ctx: Escenario, correo: str) -> None:
    _put(ctx, [_registro(ctx, "5.1")], 1, correo)


@when(parsers.re(r'"(?P<correo>[^"]+)" guarda el borrador con causa y acción en 5\.2 y las dos listas vacías'))
def _guarda_con_las_listas_vacias(ctx: Escenario, correo: str) -> None:
    _put(ctx, [_registro(ctx, "5.2", [], [])], 0, correo)


@when(parsers.re(r'"(?P<correo>[^"]+)" guarda la versión 1 con solo el PI 5\.1'))
def _guarda_solo_el_5_1(ctx: Escenario, correo: str) -> None:
    _put(ctx, [_registro(ctx, "5.1", ["ALUMNOS"], ["CONTENIDO"])], 1, correo)


@when(parsers.re(r"guarda la versión 1 con categorias_causa igual a (?P<lista>.+)"))
def _guarda_con_una_lista_invalida(ctx: Escenario, lista: str) -> None:
    registro = _registro(ctx, "5.1")
    registro["categorias_causa"] = _lista(lista)
    ctx.extras["valor_recibido"] = lista
    _put(ctx, [registro], 1)


@when(parsers.re(rf"guarda el borrador con categorias_causa (?P<lista>{LISTA})"))
def _guarda_el_borrador_con_una_categoria(ctx: Escenario, lista: str) -> None:
    carga = ctx.carga_id
    registro = {"pi": "5.1", "tipo": None, "causa": "Una causa inventada.", "accion": "Una acción inventada.",
                "categorias_causa": _lista(lista)}
    if ctx.uno("SELECT estado FROM abet.carga WHERE carga_id = %s", carga) == "PUBLICADA":
        registro["tipo"] = _tipos(ctx, ctx.profesor, carga)["5.1"]
    _put(ctx, [registro], 0)
    ctx.extras["valor_recibido"] = lista


@when(parsers.re(rf'"(?P<correo>[^"]+)" guarda el borrador con categorias_causa (?P<lista>{LISTA})'))
def _guarda_el_borrador_de_quien(ctx: Escenario, correo: str, lista: str) -> None:
    registro = _registro(ctx, "5.1")
    registro["categorias_causa"] = _lista(lista)
    ctx.extras["valor_recibido"] = lista
    _put(ctx, [registro], 0, correo)


@when(parsers.re(r'"(?P<correo>[^"]+)" pide GET /api/cargas/\{carga_id\}/mejora de la carga reemplazada'))
def _pide_la_reemplazada(ctx: Escenario, correo: str) -> None:
    ctx.respuesta = ctx.sesion(correo).get(f"/api/cargas/{ctx.extras['cargas']['A']}/mejora")


@when(parsers.re(rf"una pestaña guarda la versión 2 con categorias_causa (?P<uno>{LISTA}) y otra guarda la versión 2 con "
                 rf"categorias_causa (?P<otro>{LISTA})"))
def _dos_pestanas_a_la_vez(ctx: Escenario, uno: str, otro: str) -> None:
    ctx.extras["pestanas"] = []
    for lista in (uno, otro):
        registro = _registro(ctx, "5.1")
        registro["categorias_causa"] = _lista(lista)
        ctx.extras["pestanas"].append(_put(ctx, [registro], 2))


@when("la coordinación pide la ruta 14 de la 410")
def _la_coordinacion_pide_la_ruta_14(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(DIRECCION).get(f"/api/cargas/{ctx.carga_id}/mejora")


@when(parsers.re(r'"(?P<correo>[^"]+)" pide la ruta 14 de la carga B'))
def _pide_la_ruta_14_de_b(ctx: Escenario, correo: str) -> None:
    ctx.respuesta = ctx.sesion(correo).get(f"/api/cargas/{ctx.extras['cargas']['B']}/mejora")
    ctx.extras["despues_de_la_herencia"] = None


@when("la coordinación pide la ruta 14 de la carga nueva")
def _la_coordinacion_pide_la_carga_nueva(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(DIRECCION).get(f"/api/cargas/{ctx.extras['cargas']['B']}/mejora")


# Cuando, la declaración

@when(parsers.re(r'"(?P<correo>[^"]+)" declara la versión vigente del borrador'))
def _declara_la_version_vigente(ctx: Escenario, correo: str) -> None:
    ctx.extras["antes_de_declarar"] = _conteo_de_la_mejora(ctx)
    _post(ctx, None, correo)


@when(parsers.re(r'"(?P<correo>[^"]+)" declara'))
def _declara(ctx: Escenario, correo: str) -> None:
    ctx.extras["antes_de_declarar"] = _conteo_de_la_mejora(ctx)
    _post(ctx, None, correo)


@when(parsers.re(r'"(?P<correo>[^"]+)" declara y la ruta 16 responde 422'))
def _declara_y_responde_422(ctx: Escenario, correo: str) -> None:
    _post(ctx, None, correo)
    assert ctx.respuesta.status_code == 422, ctx.respuesta.text


@when("declara la versión del borrador")
def _declara_la_version_del_borrador(ctx: Escenario) -> None:
    _post(ctx, 2)


@when('"docente410@example.invalid" declara un borrador sin la acción de 5.2 y sin categorías, y después otro completo y '
      "sin categorías cuyo texto no cabe en el R-17")
def _dos_declaraciones_que_fallan(ctx: Escenario) -> None:
    sin_accion = [_registro(ctx, pi, accion=None if pi == "5.2" else ...) for pi in PIS]
    assert _put(ctx, sin_accion, 0).status_code == 200, ctx.respuesta.text
    primera = _post(ctx, 1)
    # Con 800 caracteres sin saltos de línea los tres PI caben en el R-17. Los saltos de línea ocupan un renglón cada
    # uno y desbordan el recuadro A, así que la segunda declaración llegaría a la cabida si la clasificación no la
    # cortara antes.
    ancho = [_registro(ctx, pi, causa=("x\n" * 300)[:800] if pi == "5.1" else ..., accion=("y\n" * 300)[:800] if pi == "5.1"
                       else ...) for pi in PIS]
    assert _put(ctx, ancho, 1).status_code == 200, ctx.respuesta.text
    segunda = _post(ctx, 2)
    # Como control positivo, el mismo texto con categorías en los tres PI pasa la clasificación y responde el 422 de la
    # cabida.
    clasificado = [_registro(ctx, pi, ["ALUMNOS"], ["CONTENIDO"], causa=("x\n" * 300)[:800] if pi == "5.1" else ...,
                             accion=("y\n" * 300)[:800] if pi == "5.1" else ...) for pi in PIS]
    assert _put(ctx, clasificado, 2).status_code == 200, ctx.respuesta.text
    ctx.extras["respuestas"] = [primera, segunda, _post(ctx, 3)]


@when("declara con EXIGIR_CLASIFICACION igual a 0 y después con EXIGIR_CLASIFICACION igual a 1")
def _declara_con_cada_exigencia(ctx: Escenario) -> None:
    primera = _post(ctx, 1)
    ctx.reiniciar_api(exigir_clasificacion=True)
    ctx.extras["respuestas"] = [primera, _post(ctx, 1)]


@when("la aplicación arranca")
def _arranca(ctx: Escenario) -> None:
    base = {"DATABASE_URL": "host=/tmp/abet dbname=abet user=abet_app", "SESION_SECRETO": "s" * 32,
            "PERIODO_VIGENTE": "2026-2", "CONJUNTO_REGLAS": "R-2026-BORRADOR"}
    resultados = []
    for valor in ctx.extras["valores"]:
        try:
            resultados.append(Ajustes.desde_entorno({**base, "EXIGIR_CLASIFICACION": valor}))
        except ConfiguracionDeLaApi as falla:
            resultados.append(falla)
    ctx.extras["arranques"] = resultados


def _descargar_r17(ctx: Escenario) -> dict[str, bytes]:
    respuesta = ctx.sesion(D410).get(f"/api/cargas/{ctx.carga_id}/r17.xlsx")
    assert respuesta.status_code == 200, respuesta.text
    with zipfile.ZipFile(io.BytesIO(respuesta.content)) as libro:
        return {nombre: libro.read(nombre) for nombre in libro.namelist() if nombre != "docProps/core.xml"}


@when('"docente410@example.invalid" descarga el R-17 de cada una')
def _descarga_los_dos_r17(ctx: Escenario) -> None:
    ctx.extras["r17"].append(_descargar_r17(ctx))


@when("la prueba compara NO_LOGRADO con el texto de la spec 016")
def _compara_no_logrado(ctx: Escenario) -> None:
    ctx.extras["no_logrado"] = r17.NO_LOGRADO


# Entonces, la base (US-143 y US-144)

@then("abet.mejora_borrador_pi y abet.mejora_declaracion_pi traen categorias_causa y categorias_accion de tipo text[] no "
      "nulo con valor por defecto vacío")
def _columnas_nuevas(ctx: Escenario) -> None:
    for tabla in ("mejora_borrador_pi", "mejora_declaracion_pi"):
        filas = ctx.filas("SELECT column_name, data_type, udt_name, is_nullable, column_default FROM"
                          " information_schema.columns WHERE table_schema = 'abet' AND table_name = %s"
                          " AND column_name IN ('categorias_causa', 'categorias_accion') ORDER BY column_name", tabla)
        assert [f[0] for f in filas] == ["categorias_accion", "categorias_causa"], tabla
        for _, tipo, udt, nulo, valor in filas:
            assert (tipo, udt, nulo) == ("ARRAY", "_text", "NO"), tabla
            assert valor is not None and "'{}'" in valor, tabla


@then("cada fila anterior de las dos tablas trae las dos listas vacías")
def _filas_anteriores_vacias(ctx: Escenario) -> None:
    for tabla in ("mejora_borrador_pi", "mejora_declaracion_pi"):
        assert ctx.cuenta(tabla) > 0, tabla
        assert ctx.cuenta(tabla, "cardinality(categorias_causa) = 0 AND cardinality(categorias_accion) = 0") == \
            ctx.cuenta(tabla), tabla


@then("la causa, la acción, el tipo, la versión y las cifras de cada fila anterior son los mismos")
def _filas_anteriores_iguales(ctx: Escenario) -> None:
    assert _filas_de_la_mejora(ctx) == ctx.extras["antes"]


@then("abet.mejora_declaracion_pi no trae una columna clasificada")
def _sin_columna_clasificada(ctx: Escenario) -> None:
    columnas = {f[0] for f in ctx.filas("SELECT column_name FROM information_schema.columns WHERE table_schema = 'abet'"
                                        " AND table_name = 'mejora_declaracion_pi'")}
    assert "clasificada" not in columnas and not {c for c in columnas if "clasific" in c}


@then(parsers.re(r"la base responde con la violación de (?P<restriccion>ck_[a-z_]+)"))
def _violacion_de(ctx: Escenario, restriccion: str) -> None:
    assert isinstance(ctx.error_directo, psycopg.errors.CheckViolation), type(ctx.error_directo).__name__
    assert _violacion(ctx) == restriccion


@then("las dos evaluaciones dan verdadero")
def _las_dos_dan_verdadero(ctx: Escenario) -> None:
    assert ctx.extras["evaluaciones"] == [True, True]


@then("la función es IMMUTABLE según pg_proc")
def _inmutable(ctx: Escenario) -> None:
    assert ctx.uno("SELECT provolatile FROM pg_proc WHERE oid = 'abet.categorias_canonicas(text[])'::regprocedure") == "i"


@then("la base rechaza la fila con ck_mejora_declaracion_pi_clasificacion")
def _rechaza_por_clasificacion(ctx: Escenario) -> None:
    assert isinstance(ctx.error_directo, psycopg.errors.CheckViolation)
    assert _violacion(ctx) == "ck_mejora_declaracion_pi_clasificacion"


@then("una fila con las dos listas vacías se admite")
def _admite_las_dos_vacias(ctx: Escenario) -> None:
    ctx.intentar(_FILA_DECLARADA, ctx.extras["declaracion_id"], _pi_id(ctx, ctx.carga_id, "5.2"), ctx.carga_id, [], [])
    assert ctx.error_directo is None


@then("una fila con las dos listas llenas se admite")
def _admite_las_dos_llenas(ctx: Escenario) -> None:
    ctx.intentar(_FILA_DECLARADA, ctx.extras["declaracion_id"], _pi_id(ctx, ctx.carga_id, "5.3"), ctx.carga_id,
                 ["ALUMNOS"], ["CONTENIDO", "METODOLOGIA"])
    assert ctx.error_directo is None


@then("la fila se admite, porque el borrador es parcial (J-117)")
def _admite_el_borrador_parcial(ctx: Escenario) -> None:
    assert ctx.error_directo is None
    assert ctx.filas("SELECT causa, categorias_causa, categorias_accion FROM abet.mejora_borrador_pi") == \
        [(None, ["ALUMNOS"], [])]


@then("abet_app tiene INSERT y UPDATE de categorias_causa y categorias_accion en abet.mejora_borrador_pi")
def _permisos_del_borrador(ctx: Escenario) -> None:
    permisos = ctx.extras["permisos"]
    assert all(permisos[("mejora_borrador_pi", columna, permiso)]
               for columna in ("categorias_causa", "categorias_accion") for permiso in ("INSERT", "UPDATE"))


@then("abet_app tiene INSERT de tabla completa y ningún UPDATE de columna en abet.mejora_declaracion_pi")
def _permisos_de_la_declaracion(ctx: Escenario) -> None:
    rol = ctx.api.base.rol_app
    assert ctx.uno("SELECT has_table_privilege(%s, 'abet.mejora_declaracion_pi', 'INSERT')", rol) is True
    permisos = ctx.extras["permisos"]
    assert not any(permisos[("mejora_declaracion_pi", columna, "UPDATE")]
                   for columna in ("categorias_causa", "categorias_accion", "causa"))


@then("abet_app no tiene DELETE, TRUNCATE ni UPDATE de tabla completa en las cuatro tablas de V1_15")
def _sin_permisos_destructivos(ctx: Escenario) -> None:
    rol = ctx.api.base.rol_app
    for tabla in TABLAS_V1_15:
        for permiso in ("DELETE", "TRUNCATE", "UPDATE"):
            assert ctx.uno("SELECT has_table_privilege(%s, %s, %s)", rol, f"abet.{tabla}", permiso) is False, tabla


@then("el archivo se detiene con un aviso y no deja ningún cambio")
def _se_detiene_sin_cambios(ctx: Escenario) -> None:
    for falla, (_, mensaje) in zip(ctx.extras["fallas"], ctx.extras["variantes"], strict=True):
        assert mensaje in falla
    assert ctx.extras["permisos_despues"] == ctx.extras["permisos_antes"]
    rol = ctx.api.base.rol_app
    assert ctx.uno("SELECT has_column_privilege(%s, 'abet.mejora_declaracion_pi', 'categorias_causa', 'UPDATE')", rol) is False
    assert ctx.uno("SELECT has_column_privilege(%s, 'abet.mejora_borrador_pi', 'categorias_causa', 'INSERT')", rol) is True


@then("el archivo termina sin error y abet_app conserva exactamente los permisos de la 016")
def _termina_sin_error(ctx: Escenario) -> None:
    assert ctx.extras["permisos_despues"] == ctx.extras["permisos_antes"]
    # La lista histórica se conserva y solo T083 añade permisos para la tabla de códigos.
    permisos_t083 = [
        ("columna", "acceso.codigo_acceso.codigo_acceso_id", "SELECT"),
        ("columna", "acceso.codigo_acceso.creado_en", "SELECT"),
        ("columna", "acceso.codigo_acceso.expira_en", "SELECT"),
        ("columna", "acceso.codigo_acceso.hash_codigo", "INSERT,SELECT"),
        ("columna", "acceso.codigo_acceso.intentos", "SELECT,UPDATE"),
        ("columna", "acceso.codigo_acceso.usado_en", "SELECT,UPDATE"),
        ("columna", "acceso.codigo_acceso.usuario_id", "INSERT,SELECT"),
    ]
    assert ctx.extras["foto_despues"] == sorted(PERMISOS_DE_LA_016 + permisos_t083)


@then("el archivo no intenta ninguna concesión de EXECUTE sobre abet.categorias_canonicas")
def _sin_concesion_de_execute(ctx: Escenario) -> None:
    tipos = [fila[0].lower() for fila in ctx.filas("SELECT DISTINCT tipo FROM public.concesiones_anotadas")]
    # El control positivo: el archivo sí concede sobre tablas, así que un disparador que no anota nada no pasaría.
    assert "table" in tipos and "function" not in tipos, tipos


@then("has_function_privilege('abet_app', 'abet.categorias_canonicas(text[])', 'EXECUTE') es verdadero")
def _execute_verdadero(ctx: Escenario) -> None:
    base = ctx.extras["base_estricta"]
    assert ctx.uno("SELECT has_function_privilege(%s, 'abet.categorias_canonicas(text[])', 'EXECUTE')",
                   base.rol_app) is True


@then("abet_app inserta y actualiza una fila de abet.mejora_borrador_pi e inserta una de abet.mejora_declaracion_pi sin "
      "«permission denied»")
def _la_aplicacion_escribe(ctx: Escenario) -> None:
    base = ctx.extras["base_estricta"]
    ctx.extras["escritura"] = _escritura_de_la_aplicacion(ctx, base)
    assert ctx.extras["escritura"] is None


def _escritura_de_la_aplicacion(ctx: Escenario, base: Any, categoria: str = "ALUMNOS") -> psycopg.Error | None:
    """Carga una sección, y con el rol de la aplicación inserta y actualiza el borrador e inserta la declaración."""
    try:
        carga_id = _cargar_con_rol(ctx, base, D410, CORRECTO, "410")
    except Exception:
        carga_id = int(ctx.uno("SELECT carga_id FROM abet.carga ORDER BY carga_id DESC LIMIT 1"))
    usuario_id = ctx.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", D410)
    pi_id = _pi_id(ctx, carga_id, "5.1")
    try:
        with psycopg.connect(make_conninfo(base.conexion, user=base.rol_app), autocommit=True) as app:
            app.execute("INSERT INTO abet.mejora_borrador (carga_id, version, actualizado_por) VALUES (%s, 1, %s)"
                        " ON CONFLICT DO NOTHING", (carga_id, usuario_id))
            app.execute("INSERT INTO abet.mejora_borrador_pi (carga_id, pi_id, causa, accion, categorias_causa,"
                        " categorias_accion) VALUES (%s, %s, 'Causa de prueba.', 'Acción de prueba.', %s, %s)"
                        " ON CONFLICT DO NOTHING", (carga_id, pi_id, [categoria], [categoria]))
            app.execute("UPDATE abet.mejora_borrador_pi SET categorias_causa = %s WHERE carga_id = %s AND pi_id = %s",
                        (["CONTENIDO"], carga_id, pi_id))
            declaracion_id = app.execute("INSERT INTO abet.mejora_declaracion (carga_id, version_borrador, declarada_por)"
                                         " VALUES (%s, 1, %s) RETURNING declaracion_id", (carga_id, usuario_id)).fetchone()[0]
            app.execute(_FILA_DECLARADA, (declaracion_id, pi_id, carga_id, [categoria], [categoria]))
    except psycopg.Error as falla:
        return falla
    return None


@then("sin esa concesión el mismo INSERT falla con el SQLSTATE 42501")
def _sin_la_concesion_falla(ctx: Escenario) -> None:
    base = ctx.extras["base_estricta"]
    # El Dado ya quitó el EXECUTE de PUBLIC. Aquí se quita también el del rol, que dio crear_rol_app.sql.
    ctx.api.dueno.execute(f"REVOKE EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) FROM {base.rol_app}")
    falla = _escritura_de_la_aplicacion(ctx, base, "METODOLOGIA")
    assert isinstance(falla, psycopg.errors.InsufficientPrivilege) and falla.sqlstate == "42501"
    ctx.api.dueno.execute(f"GRANT EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) TO {base.rol_app}")


@then("el archivo se detiene sin dejar cambios si abet_app no puede ejecutar la función con V1_17 aplicada")
def _se_detiene_sin_la_concesion(ctx: Escenario) -> None:
    base_desechable = ctx.plantillas.base_desechable
    base = ctx.extras["base_estricta"]
    tmp_path = ctx.request.getfixturevalue("tmp_path")
    antes = _permisos(ctx, base)
    # Con V1_17 aplicada y sin la concesión (y sin la de PUBLICA que no existe aquí), la comprobación final se detiene.
    ctx.api.dueno.execute("REVOKE EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) FROM PUBLIC")
    copia = _copia_de_crear_rol_app(tmp_path, "sin_concesion_de_execute.sql", quitar=_CONCESION_DE_EXECUTE)
    with pytest.raises(base_desechable.ErrorDeBase, match="no ejecuta categorias_canonicas"):
        base_desechable._psql(base.nombre, "-v", f"rol_app={base.rol_app}", "-f", str(copia))
    assert _permisos(ctx, base) == antes


_CONCESION_DE_EXECUTE = ("SELECT format('GRANT EXECUTE ON FUNCTION abet.categorias_canonicas(text[]) TO %I', :'rol_app')\n"
                         "WHERE to_regprocedure('abet.categorias_canonicas(text[])') IS NOT NULL \\gexec\n")


@then(parsers.re(r"categorias trae CONTENIDO, METODOLOGIA, ALUMNOS y ARTICULACION_CURRICULAR, en ese orden"))
def _catalogo_en_orden(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert [c["codigo"] for c in ctx.respuesta.json()["categorias"]] == ["CONTENIDO", "METODOLOGIA", "ALUMNOS",
                                                                          "ARTICULACION_CURRICULAR"]


@then("cada elemento trae codigo, nombre y una ayuda no vacía de a lo sumo 400 caracteres")
def _elementos_completos(ctx: Escenario) -> None:
    for elemento in ctx.respuesta.json()["categorias"]:
        assert set(elemento) == {"codigo", "nombre", "ayuda"}
        assert elemento["nombre"] and 0 < len(elemento["ayuda"]) <= 400


@then("las dos respuestas traen el mismo arreglo categorias, con las mismas ayudas")
def _mismo_catalogo(ctx: Escenario) -> None:
    respuestas = ctx.extras["respuestas"]
    assert all(r.status_code == 200 for r in respuestas.values())
    catalogos = [r.json()["categorias"] for r in respuestas.values()]
    assert catalogos[0] == catalogos[1] == categorias.como_json()


@then("la respuesta del profesor sigue trayendo declaracion nulo, borrador nulo y puede_editar verdadero")
def _respuesta_del_profesor(ctx: Escenario) -> None:
    cuerpo = ctx.extras["respuestas"][D410].json()
    assert (cuerpo["declaracion"], cuerpo["borrador"], cuerpo["puede_editar"]) == (None, None, True)


@then("los dos conjuntos son idénticos y tienen cuatro elementos")
def _conjuntos_identicos(ctx: Escenario) -> None:
    assert ctx.extras["de_la_base"] == set(categorias.CODIGOS) and len(categorias.CODIGOS) == 4
    assert ctx.extras["evaluaciones"][0] is True and all(ctx.extras["evaluaciones"][2:])


@then("un código fuera del catálogo del Back se rechaza también en la base")
def _codigo_ajeno_rechazado(ctx: Escenario) -> None:
    assert ctx.extras["evaluaciones"][1] is False


@then("cada ayuda dice «Describa el grupo, sin nombres, códigos ni correos de estudiantes.»")
def _cada_ayuda_avisa(ctx: Escenario) -> None:
    assert all(ayuda.endswith(categorias.AVISO) for ayuda in ctx.extras["ayuda"].values())


@then("la ayuda de METODOLOGIA nombra la evaluación y no nombra la infraestructura (D-78)")
def _ayuda_de_metodologia(ctx: Escenario) -> None:
    ayuda = ctx.extras["ayuda"]["METODOLOGIA"].lower()
    assert "evaluación" in ayuda and "infraestructura" not in ayuda


@then("la ayuda de ARTICULACION_CURRICULAR no nombra la gestión ni la coordinación (D-78)")
def _ayuda_de_articulacion(ctx: Escenario) -> None:
    ayuda = ctx.extras["ayuda"]["ARTICULACION_CURRICULAR"].lower()
    assert "gestión" not in ayuda and "coordinación" not in ayuda


@then("ninguna ayuda lleva el texto de un curso, un profesor o un estudiante")
def _ayuda_sin_datos(ctx: Escenario) -> None:
    for ayuda in ctx.extras["ayuda"].values():
        assert not re.search(r"[0-9]{4,}|@", ayuda)
        assert not any(texto in ayuda for pi in PIS for texto in REGISTROS["410"][pi])


# Entonces, el borrador (US-145 y US-147)

@then(parsers.re(r"la ruta 15 responde (?P<codigo>[0-9]{3})(?: con la versión (?P<version>[0-9]+))?"))
def _la_ruta_15_responde(ctx: Escenario, codigo: str, version: str | None) -> None:
    assert ctx.respuesta.status_code == int(codigo), ctx.respuesta.text
    if version is not None:
        assert ctx.respuesta.json()["version"] == int(version)


@then(parsers.re(r'la ruta 15 responde (?P<codigo>422) con (?:el detail )?"?(?P<mensaje>[^"]+?)"?'))
def _la_ruta_15_responde_con(ctx: Escenario, codigo: str, mensaje: str) -> None:
    assert ctx.respuesta.status_code == 422, ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": mensaje}


@then(parsers.re(rf"la ruta 14 devuelve para (?P<pi>[0-9.]+) categorias_causa (?P<cc>{LISTA}) y categorias_accion "
                 rf"(?P<ca>{LISTA})"))
def _la_ruta_14_devuelve_las_listas(ctx: Escenario, pi: str, cc: str, ca: str) -> None:
    borrador = _de_cada_pi(_mejora(ctx), "borrador")[pi]
    assert (borrador["categorias_causa"], borrador["categorias_accion"]) == (_lista(cc), _lista(ca))


@then("la ruta 14 devuelve para 5.1 las dos listas vacías y el mismo texto")
def _vuelve_a_vacias_con_el_mismo_texto(ctx: Escenario) -> None:
    borrador = _de_cada_pi(_mejora(ctx), "borrador")["5.1"]
    assert (borrador["categorias_causa"], borrador["categorias_accion"]) == ([], [])
    assert (borrador["causa"], borrador["accion"]) == tuple(REGISTROS["410"]["5.1"])


@then("la ruta 14 devuelve para 5.2 la causa, la acción y las dos listas vacías")
def _el_pi_ausente_queda_vacio(ctx: Escenario) -> None:
    borrador = _de_cada_pi(_mejora(ctx), "borrador")["5.2"]
    assert (borrador["causa"], borrador["accion"], borrador["categorias_causa"], borrador["categorias_accion"]) == \
        (None, None, [], [])


@then("el borrador de la carga no cambia y su versión sigue en 1")
def _el_borrador_no_cambia(ctx: Escenario) -> None:
    despues = _mejora(ctx)["borrador"]
    assert despues["version"] == 1 and despues == ctx.extras["antes_del_borrador"]


@then("el detail no contiene el valor recibido")
def _sin_el_valor_recibido(ctx: Escenario) -> None:
    detalle = ctx.respuesta.json()["detail"]
    recibido = ctx.extras["valor_recibido"]
    valores = [recibido] + [v for v in (re.findall(r'"([^"]+)"', recibido) or []) if v not in ("ALUMNOS",)]
    assert all(valor not in detalle for valor in valores if valor), "el detail repite lo recibido"


@then("no responde el 409 de la carga no publicada")
def _no_es_409(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code != 409 and "no está publicada" not in ctx.respuesta.text


@then("el registro del servidor guarda el SQLSTATE y la restricción y no el valor")
def _registro_del_borrador(ctx: Escenario) -> None:
    lineas = [r.getMessage() for r in ctx.request.getfixturevalue("caplog").records if r.name == "abet.api"]
    assert any("sqlstate=23514" in linea and "restriccion=ck_mejora_borrador_pi_categorias" in linea for linea in lineas)
    assert not any("INFRAESTRUCTURA" in linea for linea in lineas)


@then('el borrador trae 5.2 con categorias_causa ["ALUMNOS"] y causa y acción nulas')
def _borrador_con_categoria_suelta(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    registro = _de_cada_pi(ctx.respuesta.json(), "borrador")["5.2"]
    assert (registro["categorias_causa"], registro["causa"], registro["accion"]) == (["ALUMNOS"], None, None)


@then("la carga que reemplaza no hereda esa categoría, porque no tiene su texto (J-117)")
def _la_carga_nueva_no_hereda(ctx: Escenario) -> None:
    cuerpo = _mejora(ctx, D410, ctx.extras["cargas"]["B"])
    assert cuerpo["heredado_de"] is None and cuerpo["borrador"] is None


@then("una responde 200 y la otra responde 409 con «Otra pestaña guardó un texto más reciente.»")
def _una_pestana_gana(ctx: Escenario) -> None:
    primera, segunda = ctx.extras["pestanas"]
    assert primera.status_code == 200, primera.text
    assert segunda.status_code == 409 and segunda.json()["detail"] == "Otra pestaña guardó un texto más reciente."


@then("el 409 trae el borrador guardado con sus categorías")
def _el_409_trae_las_categorias(ctx: Escenario) -> None:
    guardado = _de_cada_pi(ctx.extras["pestanas"][1].json(), "borrador")["5.1"]
    assert guardado["categorias_causa"] == ["CONTENIDO"] and guardado["categorias_accion"] == []


@then("borrador es nulo y puede_editar es falso")
def _coordinacion_sin_borrador(ctx: Escenario) -> None:
    cuerpo = ctx.respuesta.json()
    assert (cuerpo["borrador"], cuerpo["puede_editar"]) == (None, False)


@then("declaracion, si existe, trae las categorías declaradas")
def _coordinacion_ve_lo_declarado(ctx: Escenario) -> None:
    declaradas = _de_cada_pi(ctx.respuesta.json(), "declaracion")
    assert declaradas and all(i["categorias_causa"] == ["ALUMNOS"] and i["categorias_accion"] == ["CONTENIDO", "METODOLOGIA"]
                              for i in declaradas.values())


def _heredado(ctx: Escenario) -> dict[str, Any]:
    cuerpo = ctx.respuesta.json()
    assert ctx.respuesta.status_code == 200, ctx.respuesta.text
    assert cuerpo["heredado_de"] == ctx.extras["cargas"]["A"] and cuerpo["borrador"]["version"] == 0, "no hereda"
    return {i["pi"]: i for i in cuerpo["borrador"]["indicadores"]}


@then("borrador trae para 5.1 el texto y las dos listas de la declaración de A, con version 0 y heredado_de igual a A")
def _hereda_texto_y_listas(ctx: Escenario) -> None:
    heredado = _heredado(ctx)["5.1"]
    assert (heredado["causa"], heredado["accion"]) == tuple(REGISTROS["410"]["5.1"])
    assert (heredado["categorias_causa"], heredado["categorias_accion"]) == (["ALUMNOS"], ["METODOLOGIA"])


@then("la herencia no escribe nada en la base")
def _la_herencia_no_escribe(ctx: Escenario) -> None:
    assert ctx.cuenta("mejora_borrador") == 1 and ctx.cuenta("mejora_declaracion") == 1
    assert ctx.cuenta("mejora_borrador_pi", "carga_id = %s", ctx.extras["cargas"]["B"]) == 0


@then("borrador trae el texto heredado y categorias_causa y categorias_accion vacías en cada PI")
def _hereda_vacias(ctx: Escenario) -> None:
    heredados = _heredado(ctx)
    assert heredados and all(i["causa"] and i["categorias_causa"] == [] and i["categorias_accion"] == []
                             for i in heredados.values())


@then('borrador trae para 5.1 categorias_causa vacía, la acción heredada y categorias_accion ["CONTENIDO"]')
def _hereda_solo_la_accion(ctx: Escenario) -> None:
    heredado = _heredado(ctx)["5.1"]
    assert (heredado["causa"], heredado["accion"]) == (None, REGISTROS["410"]["5.1"][1])
    assert (heredado["categorias_causa"], heredado["categorias_accion"]) == ([], ["CONTENIDO"])


@then('borrador trae 5.3 con tipo BUENA_PRACTICA, el texto de A y categorias_causa ["CONTENIDO"] (J-120)')
def _hereda_con_otro_tipo(ctx: Escenario) -> None:
    heredado = _heredado(ctx)["5.3"]
    assert heredado["tipo"] == "BUENA_PRACTICA"
    assert (heredado["causa"], heredado["accion"]) == tuple(REGISTROS["410"]["5.3"])
    assert heredado["categorias_causa"] == ["CONTENIDO"]


@then("borrador trae el texto y las categorías del borrador de A")
def _hereda_del_borrador(ctx: Escenario) -> None:
    heredado = _heredado(ctx)["5.1"]
    assert (heredado["causa"], heredado["accion"]) == tuple(REGISTROS["410"]["5.1"])
    assert (heredado["categorias_causa"], heredado["categorias_accion"]) == (["ALUMNOS"], ["CONTENIDO", "METODOLOGIA"])


@then("borrador es nulo y la respuesta no trae las categorías del texto heredado")
def _la_coordinacion_no_ve_lo_heredado(ctx: Escenario) -> None:
    cuerpo = ctx.respuesta.json()
    assert ctx.respuesta.status_code == 200 and cuerpo["borrador"] is None and cuerpo["heredado_de"] is not None
    assert "categorias_causa" not in ctx.respuesta.text and "categorias_accion" not in ctx.respuesta.text


# Entonces, la declaración (US-146)

@then(parsers.re(r'la ruta 16 responde 422 con "(?P<mensaje>[^"]+)"'))
def _la_ruta_16_responde_422_con(ctx: Escenario, mensaje: str) -> None:
    assert ctx.respuesta.status_code == 422, ctx.respuesta.text
    assert ctx.respuesta.json() == {"detail": mensaje}


@then("la ruta 16 responde 422 con el mensaje de la clasificación")
def _la_ruta_16_responde_con_la_clasificacion(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 422 and ctx.respuesta.json() == {"detail": CLASIFIQUE}, ctx.respuesta.text


@then("la ruta 16 responde 201")
def _la_ruta_16_responde_201(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text


@then("la ruta 16 responde 201 y la declaración vigente es la nueva")
def _la_vigente_es_la_nueva(ctx: Escenario) -> None:
    assert ctx.respuesta.status_code == 201, ctx.respuesta.text
    vigente = _de_cada_pi(_mejora(ctx), "declaracion")
    assert all(i["categorias_causa"] == ["ALUMNOS"] and i["categorias_accion"] == ["CONTENIDO", "METODOLOGIA"]
               for i in vigente.values())
    assert ctx.cuenta("mejora_declaracion") == 2


@then("no se inserta ninguna fila en abet.mejora_declaracion ni en abet.mejora_declaracion_pi")
def _no_se_inserta_ninguna_fila(ctx: Escenario) -> None:
    assert ctx.cuenta("mejora_declaracion") == 0 and ctx.cuenta("mejora_declaracion_pi") == 0


@then("no se inserta ninguna declaración")
def _no_se_inserta_ninguna_declaracion(ctx: Escenario) -> None:
    assert ctx.cuenta("mejora_declaracion") == 0 and ctx.cuenta("mejora_declaracion_pi") == 0


@then('la primera declaración responde 422 con "Complete la causa y la acción de cada indicador."')
def _la_primera_es_incompleta(ctx: Escenario) -> None:
    primera = ctx.extras["respuestas"][0]
    assert primera.status_code == 422 and primera.json() == {"detail": "Complete la causa y la acción de cada indicador."}


@then("la segunda responde 422 con el mensaje de la clasificación y no con el de la cabida")
def _la_segunda_es_la_clasificacion(ctx: Escenario) -> None:
    _, segunda, con_categorias = ctx.extras["respuestas"]
    assert segunda.status_code == 422 and segunda.json() == {"detail": CLASIFIQUE}
    # Sin el control positivo, el escenario pasaría con un texto que cabe. El mismo texto clasificado no cabe.
    assert con_categorias.status_code == 422
    assert con_categorias.json()["detail"].startswith("El análisis no cabe en el R-17.")
    assert ctx.cuenta("mejora_declaracion") == 0


@then("la segunda responde 422 con el mensaje de la clasificación")
def _la_segunda_es_la_clasificacion_a_secas(ctx: Escenario) -> None:
    segunda = ctx.extras["respuestas"][1]
    assert segunda.status_code == 422 and segunda.json() == {"detail": CLASIFIQUE}


@then("la primera declaración responde 201 con las listas vacías")
def _la_primera_declara_vacio(ctx: Escenario) -> None:
    primera = ctx.extras["respuestas"][0]
    assert primera.status_code == 201, primera.text
    assert all(i["categorias_causa"] == [] and i["categorias_accion"] == [] for i in primera.json()["indicadores"])


@then("cada indicador de la respuesta trae categorias_causa y categorias_accion en el orden del catálogo")
def _la_respuesta_trae_las_listas_en_orden(ctx: Escenario) -> None:
    indicadores = {i["pi"]: i for i in ctx.respuesta.json()["indicadores"]}
    assert set(indicadores) == set(PIS)
    assert indicadores["5.2"]["categorias_causa"] == ["CONTENIDO", "METODOLOGIA"]
    assert indicadores["5.2"]["categorias_accion"] == ["METODOLOGIA", "ALUMNOS"]
    for indicador in indicadores.values():
        for clave in ("categorias_causa", "categorias_accion"):
            assert indicador[clave] == [c for c in CODIGOS if c in indicador[clave]] and indicador[clave]


@then("la ruta 14 devuelve en declaracion las categorías de los tres PI, con su tipo")
def _la_ruta_14_devuelve_lo_declarado(ctx: Escenario) -> None:
    declaradas = _de_cada_pi(_mejora(ctx, VARIAS), "declaracion")
    assert {pi: declaradas[pi]["tipo"] for pi in PIS} == {"5.1": "BUENA_PRACTICA", "5.2": "OPORTUNIDAD_MEJORA",
                                                          "5.3": "BUENA_PRACTICA"}
    assert declaradas["5.3"]["categorias_causa"] == ["ARTICULACION_CURRICULAR"]
    assert declaradas["5.2"]["categorias_accion"] == ["METODOLOGIA", "ALUMNOS"]


@then("la ruta 14 devuelve en declaracion las dos listas vacías en cada PI")
def _la_ruta_14_devuelve_vacias(ctx: Escenario) -> None:
    declaradas = _de_cada_pi(_mejora(ctx), "declaracion")
    assert set(declaradas) == set(PIS)
    assert all(i["categorias_causa"] == [] and i["categorias_accion"] == [] for i in declaradas.values())


@then("el registro del servidor guarda el SQLSTATE y la restricción ck_mejora_declaracion_pi_clasificacion y no el texto")
def _registro_de_la_declaracion(ctx: Escenario) -> None:
    lineas = [r.getMessage() for r in ctx.request.getfixturevalue("caplog").records if r.name == "abet.api"]
    assert any("sqlstate=23514" in linea and "restriccion=ck_mejora_declaracion_pi_clasificacion" in linea
               for linea in lineas)
    assert not any(texto in linea for linea in lineas for pi in PIS for texto in REGISTROS["410"][pi])


@then("la declaración anterior sigue en la base con sus filas sin cambios")
def _la_anterior_sigue(ctx: Escenario) -> None:
    anterior = ctx.extras["anterior"]
    actuales = ctx.filas("SELECT * FROM abet.mejora_declaracion_pi WHERE declaracion_id = %s ORDER BY pi_id",
                         anterior[0][0])
    assert actuales == anterior


@then("declaracion trae categorias_causa y categorias_accion vacías en cada PI")
def _declaracion_anterior_vacia(ctx: Escenario) -> None:
    declaradas = _de_cada_pi(ctx.respuesta.json(), "declaracion")
    assert set(declaradas) == set(PIS)
    assert all(i["categorias_causa"] == [] and i["categorias_accion"] == [] for i in declaradas.values())


@when('"docente410@example.invalid" pide la ruta 14')
def _pide_la_ruta_14_a_secas(ctx: Escenario) -> None:
    ctx.respuesta = ctx.sesion(D410).get(f"/api/cargas/{ctx.carga_id}/mejora")


@then("las demás claves de la respuesta son las de la spec 016 más categorias")
def _claves_de_la_spec_016_mas_categorias(ctx: Escenario) -> None:
    cuerpo = ctx.respuesta.json()
    assert set(cuerpo) == {"declaracion", "borrador", "borrador_pendiente", "heredado_de", "puede_editar",
                           "tope_por_campo", "categorias"}
    assert all(set(i) == {"pi", "tipo", "estado", "causa", "accion", "categorias_causa", "categorias_accion"}
               for i in cuerpo["declaracion"]["indicadores"])


@then("el arranque falla con un mensaje que nombra EXIGIR_CLASIFICACION y sus valores 0 y 1")
def _el_arranque_falla(ctx: Escenario) -> None:
    [falla] = ctx.extras["arranques"]
    assert isinstance(falla, ConfiguracionDeLaApi)
    assert "EXIGIR_CLASIFICACION" in str(falla) and "0" in str(falla) and "1" in str(falla)


@then("el arranque no falla y la exigencia de clasificar vale 0")
def _el_arranque_no_falla(ctx: Escenario) -> None:
    assert all(isinstance(a, Ajustes) and a.exigir_clasificacion is False for a in ctx.extras["arranques"])


@then("la copia literal de .env.example arranca con la exigencia en 0")
def _la_copia_literal_arranca(ctx: Escenario) -> None:
    asignaciones = dict(linea.split("=", 1) for linea in (RAIZ / ".env.example").read_text(encoding="utf-8").splitlines()
                        if linea and not linea.startswith("#"))
    entorno = asignaciones | {"DATABASE_URL": "host=/tmp/abet dbname=abet user=abet_app", "SESION_SECRETO": "s" * 32,
                              "PERIODO_VIGENTE": "2026-2", "CONJUNTO_REGLAS": "R-2026-BORRADOR"}
    assert entorno["EXIGIR_CLASIFICACION"] == ""
    assert Ajustes.desde_entorno(entorno).exigir_clasificacion is False


@then("las partes de los dos libros, menos docProps/core.xml, son iguales byte por byte")
def _los_libros_son_iguales(ctx: Escenario) -> None:
    sin, con = ctx.extras["r17"]
    assert sin.keys() == con.keys()
    assert [nombre for nombre in sin if sin[nombre] != con[nombre]] == []


@then("los recuadros A y B traen solo la causa y la acción de cada PI, sin los nombres de las categorías")
def _los_recuadros_sin_categorias(ctx: Escenario) -> None:
    sin, con = ({nombre: parte.decode("utf-8", errors="ignore") for nombre, parte in libro.items()}
                for libro in ctx.extras["r17"])
    nombres = [n for c in categorias.CATALOGO for n in (c.nombre, c.codigo)]
    # La plantilla oficial ya trae la palabra «CONTENIDO» como encabezado, así que se compara contra el libro sin clasificar.
    assert [(parte, n) for parte, texto in con.items() for n in nombres if texto.count(n) != sin[parte].count(n)] == []
    todo = "".join(con.values())
    assert all(REGISTROS["410"][pi][0] in todo for pi in PIS)


@then("NO_LOGRADO termina en «una buena oportunidad para mejorar» y no trae «inicie el proceso de mejora»")
def _no_logrado(ctx: Escenario) -> None:
    texto = ctx.extras["no_logrado"]
    assert texto.endswith("una buena oportunidad para mejorar") and "inicie el proceso de mejora" not in texto


@then("la respuesta trae solo el detail del contrato")
def _solo_el_detail(ctx: Escenario) -> None:
    assert ctx.respuesta.json() == {"detail": CLASIFIQUE}


@then("las líneas del registro de abet.api de esa petición no contienen la causa, la acción ni los códigos de categoría")
def _el_registro_no_repite(ctx: Escenario) -> None:
    lineas = [r.getMessage() for r in ctx.request.getfixturevalue("caplog").records if r.name == "abet.api"]
    prohibidos = [*CODIGOS, *(t for pi in PIS for t in REGISTROS["410"][pi])]
    assert not [linea for linea in lineas if any(texto in linea for texto in prohibidos)]

