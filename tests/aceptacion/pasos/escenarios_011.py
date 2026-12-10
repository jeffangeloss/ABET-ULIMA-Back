"""Base y cargas inventadas de la spec 011 para la ruta 28 GET /api/tablero."""

import csv
import json
import re
import sys
from contextlib import ExitStack
from pathlib import Path

import psycopg
import pytest

from abet_carga.carga import Configuracion, Resultado, cargar

A = sys.modules["api_de_prueba"]
RAIZ = Path(__file__).resolve().parents[3]
DATOS = RAIZ / "db" / "datos"
MAESTRAS = RAIZ / "tests" / "datos_inventados" / "maestras_011"
COORDINACION = "coordinacion@example.invalid"
QUIMICA = "coordinador.quimica@example.invalid"
REGLAS = "R-2026-BORRADOR"


base = A.base


@pytest.fixture(scope="module", name="plantilla")
def plantilla_011(base_desechable):
    with base_desechable.abierta(despues=(DATOS / "varias_secciones_2026_2_inventado.sql",)) as plantilla:
        with pytest.MonkeyPatch.context() as entorno:
            entorno.setenv("DESCRIPCION_INSTRUMENTO", "Portafolio inventado de Química General.")
            for nombre, opciones in (
                ("quimica_2026_1_inventado.sql", ()),
                ("plan_quimica_2026_1.sql", ("-v", "aplicar=1")),
                ("historico_quimica_inventado.sql", ("-v", "aplicar=1")),
                ("competencias_ambiental_inventado.sql", ("-v", "aplicar=1")),
            ):
                base_desechable._psql(plantilla.nombre, *opciones, "-f", str(DATOS / nombre))
        yield plantilla


@pytest.fixture
def api_011(base):
    with ExitStack() as pila, psycopg.connect(base.conexion, autocommit=True) as dueno:
        yield A.Api(base, dueno, A.ajustes_de(base), pila)


def seccion(api, periodo, asignatura, numero):
    return api.dueno.execute("""
        SELECT s.seccion_id, s.curso_blackboard
        FROM abet.seccion s JOIN abet.periodo p USING (periodo_id)
        JOIN abet.asignatura a USING (asignatura_id)
        WHERE p.codigo = %s AND a.codigo = %s AND s.numero = %s
    """, (periodo, asignatura, numero)).fetchone()


def asignar(api, seccion_id, correo, nombre, rol="PROFESOR", activo=True):
    usuario = api.uno("""
        INSERT INTO acceso.usuario_autorizado (correo, nombre, rol, activo) VALUES (%s, %s, %s, %s)
        RETURNING usuario_id
    """, correo, nombre, rol, activo)
    api.dueno.execute("INSERT INTO acceso.docente_seccion (usuario_id, seccion_id) VALUES (%s, %s)",
                      (usuario, seccion_id))


def publicar(api, periodo, asignatura, numero, filas, reglas=REGLAS, esperado=Resultado.PUBLICADA):
    seccion_id, curso = seccion(api, periodo, asignatura, numero)
    usuario = api.uno("SELECT min(usuario_id) FROM acceso.docente_seccion WHERE seccion_id = %s", seccion_id)
    pis = sorted({pi for niveles in filas.values() for pi in niveles})
    encabezado = ",".join(f"ABET SO{pi} [Total Pts: 4 Score] |900005{n}" for n, pi in enumerate(pis, 1))
    lineas = [f"Username,{encabezado}"]
    for codigo, niveles in filas.items():
        valores = [niveles.get(pi) for pi in pis]
        lineas.append(",".join([codigo, *("" if nivel is None else str(nivel) for nivel in valores)]))
    resultado = cargar(api.dueno, ("\n".join(lineas) + "\n").encode(),
                       nombre_archivo=f"gc_{curso}_fullgc_2026-06-01-00-00-00.csv",
                       seccion_id=seccion_id, usuario_id=usuario,
                       configuracion=Configuracion(reglas, guardia_datos_inventados=True))
    assert resultado.resultado is esperado, resultado


def oraculo(api, periodo, asignatura, *, secciones=None, reglas_por_seccion=None):
    por_seccion = {}
    with (MAESTRAS / f"{periodo}_{asignatura}.csv").open(encoding="utf-8", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            numero = fila["SECCIÓN"]
            if secciones is None or numero in secciones:
                por_alumno = por_seccion.setdefault(numero, {}).setdefault(fila["CÓDIGO INVENTADO"], {})
                nivel = fila["NIVEL"]
                por_alumno[fila["PI"]] = None if nivel == "SIN_EVIDENCIA" else int(nivel)
    for numero, filas in por_seccion.items():
        publicar(api, periodo, asignatura, numero, filas, (reglas_por_seccion or {}).get(numero, REGLAS))


def comprobar_claves(objeto, claves):
    assert objeto.keys() == set(claves.split())


def comprobar_privacidad(objeto):
    texto = json.dumps(objeto, ensure_ascii=False)
    assert not re.search(r"@|\b99[0-9]{6}\b|usuario_id|subida_por|nombre_archivo|sha256|correo", texto)

    def nombres_solo_en_profesores(valor):
        if isinstance(valor, dict):
            for clave, hijo in valor.items():
                if clave != "profesores":
                    nombres_solo_en_profesores(hijo)
        elif isinstance(valor, list):
            for hijo in valor:
                nombres_solo_en_profesores(hijo)
        elif isinstance(valor, str):
            assert not valor.startswith("Profesor Inventado")

    nombres_solo_en_profesores(objeto)
