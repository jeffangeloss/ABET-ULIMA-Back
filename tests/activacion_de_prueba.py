"""Ayudas de las pruebas de la spec 018 (activación de la cuenta por enlace), sin pruebas propias.

Los pasos de tests/aceptacion/pasos/ de la spec 018 (base_enlace, privilegios_y_controles, rutas_publicas,
activar_y_entrar, enlace_que_no_sirve y reemplazo) arman el mundo con estas funciones. Todas reciben el estado del
escenario (ctx, la clase Escenario de tests/aceptacion/pasos/conftest.py) y escriben en la base desechable con la conexión
del dueño, como lo hará db/herramientas/generar_enlaces.sql, nunca en localhost:5432 ni en Neon.

Los tokens T1, T2... son secrets.token_urlsafe(32) y se arman al pedirlos. H1, H2... son su SHA-256 en hexadecimal, y HC0,
HC1... son hashes Argon2id de contraseñas de prueba generadas al azar, salvo las que el escenario nombra. Ningún valor se
escribe en un archivo, y los correos son de @example.invalid, salvo los de @ejemplo.test de Q25. Las horas son relativas a
la hora de la base (clock_timestamp()).
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import secrets
import threading
from typing import Any
from unittest import mock

import psycopg
from argon2 import PasswordHasher

ENLACE_NO_SIRVE = ("Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo "
                   "con el enlace para pedir uno nuevo.")
_TIEMPO = r"(?P<n>[0-9]+) (?P<u>segundos?|minutos?|horas?|días?)"
_HACE = re.compile(r"(?P<que>creado|usado|anulado|vencido) hace " + _TIEMPO)
_FUTURO = re.compile(r"(?:que vence|vence|vencido) (?:en|dentro de) " + _TIEMPO)
_CREADO = re.compile(r"creado hace " + _TIEMPO)


def estado(ctx: Any) -> dict[str, Any]:
    """Estado de la spec 018 de un escenario: tokens, hashes, sesiones y resultados de las funciones."""
    return ctx.extras.setdefault("e18", {"tokens": {}, "hc": {}, "sesiones": {}, "cuenta": None, "enlaces": {},
                                         "resultados": [], "errores": [], "claves": {}})


def _u(unidad: str) -> str:
    return "day" if unidad.startswith("d") else {"s": "second", "m": "minute", "h": "hour"}[unidad[0]]


def antes(n: str, unidad: str) -> str:
    return f"clock_timestamp() - interval '{int(n)} {_u(unidad)}'"


def despues(n: str, unidad: str) -> str:
    return f"clock_timestamp() + interval '{int(n)} {_u(unidad)}'"


def hash_de(texto: str) -> str:
    """SHA-256 en hexadecimal minúscula del texto en UTF-8, como lo calcula la base."""
    return hashlib.sha256(texto.encode()).hexdigest()


def token(ctx: Any, nombre: str = "T1", *, con_guiones: bool = False) -> str:
    """Token T1, T2... de 43 caracteres. Con con_guiones trae al menos un «-» y un «_», como pide un escenario."""
    tokens = estado(ctx)["tokens"]
    if nombre not in tokens:
        while True:
            candidato = secrets.token_urlsafe(32)
            if not con_guiones or ("-" in candidato and "_" in candidato):
                break
        tokens[nombre] = candidato
    return tokens[nombre]


def hc(ctx: Any, nombre: str = "HC1") -> str:
    """Hash Argon2id HC0, HC1... de una contraseña de prueba al azar."""
    claves = estado(ctx)["hc"]
    if nombre not in claves:
        texto = secrets.token_urlsafe(18)
        claves[nombre] = PasswordHasher().hash(texto)
    return claves[nombre]


def usuario_id(ctx: Any, correo: str) -> int:
    return int(ctx.uno("SELECT usuario_id FROM acceso.usuario_autorizado WHERE correo = %s", correo))


def cuenta(ctx: Any, correo: str, rol: str | None = None, *, activo: bool = True) -> int:
    """Cuenta del correo, con su rol (PROFESOR si es nueva) y su activo, que se crea si no existe."""
    e = estado(ctx)
    ctx.api.dueno.execute(
        "INSERT INTO acceso.usuario_autorizado (correo, rol, activo) VALUES (%s, %s, %s)"
        " ON CONFLICT (correo) DO UPDATE SET rol = coalesce(%s, acceso.usuario_autorizado.rol), activo = EXCLUDED.activo",
        (correo, rol or "PROFESOR", activo, rol))
    e["cuenta"] = correo
    return usuario_id(ctx, correo)


def sin_credencial(ctx: Any, correo: str) -> None:
    ctx.api.dueno.execute("DELETE FROM acceso.credencial WHERE usuario_id = %s", (usuario_id(ctx, correo),))


def credencial(ctx: Any, correo: str, hash_clave: str, *, actualizado: str | None = None) -> None:
    """Fila de acceso.credencial del correo con ese hash y, si se pide, su actualizado_en como expresión de hora."""
    columna, valor = (", actualizado_en", f", {actualizado}") if actualizado else ("", "")
    ctx.api.dueno.execute(
        f"INSERT INTO acceso.credencial (usuario_id, hash_clave{columna}) VALUES (%s, %s{valor})"
        " ON CONFLICT (usuario_id) DO UPDATE SET hash_clave = EXCLUDED.hash_clave"
        + (", actualizado_en = EXCLUDED.actualizado_en" if actualizado else ""),
        (usuario_id(ctx, correo), hash_clave))


def sesiones(ctx: Any, correo: str, cantidad: int = 1) -> list[str]:
    """Abre cantidad de sesiones vigentes de la cuenta con tokens propios y devuelve esos tokens."""
    tokens = []
    for _ in range(cantidad):
        tokens.append(secrets.token_urlsafe(32))
        ctx.api.dueno.execute("INSERT INTO acceso.sesion (usuario_id, hash_token) VALUES (%s, %s)",
                              (usuario_id(ctx, correo), hash_de(tokens[-1])))
    estado(ctx)["sesiones"].setdefault(correo, []).extend(tokens)
    return tokens


def expira_de_las_sesiones(ctx: Any, correo: str) -> list[Any]:
    return [fila[0] for fila in ctx.filas(
        "SELECT expira_en FROM acceso.sesion WHERE usuario_id = %s ORDER BY sesion_id", usuario_id(ctx, correo))]


def vencidas(ctx: Any, correo: str) -> int:
    """Sesiones de la cuenta cuyo expira_en es menor o igual que la hora de la base."""
    return int(ctx.uno("SELECT count(*) FROM acceso.sesion WHERE usuario_id = %s AND expira_en <= clock_timestamp()",
                       usuario_id(ctx, correo)))


def vigentes(ctx: Any, correo: str) -> int:
    return int(ctx.uno("SELECT count(*) FROM acceso.sesion WHERE usuario_id = %s AND expira_en > clock_timestamp()",
                       usuario_id(ctx, correo)))


def tiempos(texto: str) -> dict[str, str]:
    """Expresiones de hora de creado, vence, usado y anulado que dice una frase como «creado hace 2 días, que vence en 5 días
    y usado hace 1 día». Una columna que la frase no nombra no aparece. Un enlace usado o anulado sin «creado» se crea
    2 días antes, porque ck_enlace_activacion_uso y ck_enlace_activacion_anulado exigen una hora posterior a creado_en."""
    salida: dict[str, str] = {}
    for coincidencia in _HACE.finditer(texto):
        clave = {"creado": "creado", "usado": "usado", "anulado": "anulado", "vencido": "expira"}[coincidencia["que"]]
        salida[clave] = antes(coincidencia["n"], coincidencia["u"])
    if futuro := _FUTURO.search(texto):
        salida["expira"] = despues(futuro["n"], futuro["u"])
    if ("usado" in salida or "anulado" in salida) and "creado" not in salida:
        salida["creado"] = antes("2", "días")
    return salida


def insertar_enlace(ctx: Any, correo: str, hash_token: str, columnas: dict[str, str] | None = None) -> int:
    """INSERT del enlace con las columnas que pida, por su expresión de hora, con la conexión del dueño."""
    nombres = {"creado": "creado_en", "expira": "expira_en", "usado": "usado_en", "anulado": "anulado_en"}
    columnas = columnas or {}
    lista = "".join(f", {nombres[c]}" for c in columnas)
    valores = "".join(f", {v}" for v in columnas.values())
    return int(ctx.uno(
        f"INSERT INTO acceso.enlace_activacion (usuario_id, hash_token{lista}) VALUES (%s, %s{valores}) RETURNING enlace_id",
        usuario_id(ctx, correo), hash_token))


def enlace(ctx: Any, correo: str, nombre_token: str = "T1", texto: str = "") -> int:
    """Enlace del correo con el token nombrado y las horas que diga la frase."""
    e = estado(ctx)
    enlace_id = insertar_enlace(ctx, correo, hash_de(token(ctx, nombre_token)), tiempos(texto))
    e["enlaces"][nombre_token] = enlace_id
    e["cuenta"] = correo
    e["ultimo_nombre"] = nombre_token
    return enlace_id


def fila_del_enlace(ctx: Any, nombre_token: str = "T1") -> tuple[Any, ...]:
    """creado_en, expira_en, usado_en y anulado_en del enlace del token nombrado, sin cambiar nada."""
    return ctx.filas("SELECT creado_en, expira_en, usado_en, anulado_en FROM acceso.enlace_activacion WHERE hash_token = %s",
                     hash_de(token(ctx, nombre_token)))[0]


def consultar(conexion: psycopg.Connection[Any], valor: str) -> Any:
    """acceso.consultar_enlace(valor) con la conexión dada."""
    return conexion.execute("SELECT acceso.consultar_enlace(%s)", (valor,)).fetchone()[0]


def activar(conexion: psycopg.Connection[Any], valor: str, hash_clave: str) -> Any:
    """acceso.activar_cuenta(valor, hash_clave) con la conexión dada."""
    return conexion.execute("SELECT acceso.activar_cuenta(%s, %s)", (valor, hash_clave)).fetchone()[0]


def intentar(ctx: Any, orden: str, parametros: tuple[Any, ...] = (), conexion: psycopg.Connection[Any] | None = None) -> None:
    """Corre la orden con la conexión del dueño (o la dada) y anota su error de la base, si lo hay, en estado(ctx)."""
    e = estado(ctx)
    try:
        (conexion or ctx.api.dueno).execute(orden, parametros or None)
        error = None
    except psycopg.Error as falla:
        error = falla
    e["errores"].append(error)
    ctx.error_directo = error


def sqlstate_y_restriccion(error: psycopg.Error | None) -> tuple[str | None, str | None]:
    return (None, None) if error is None else (error.sqlstate, error.diag.constraint_name)


# Mundo de un escenario

def preparar(ctx: Any) -> None:
    """Base de ensayo con todas las migraciones y la API conectada con el rol de la aplicación, una sola vez por escenario.

    Falla con su razón si la base no trae V1_18, que es lo que la spec 018 agrega.
    """
    if ctx.api is None:
        ctx.crear_base("periodo")
    assert ctx.uno("SELECT to_regclass('acceso.enlace_activacion')::text") is not None, \
        "falta V1_18 (acceso.enlace_activacion)"


def poner_activo(ctx: Any, correo: str, activo: bool) -> None:
    ctx.api.dueno.execute("UPDATE acceso.usuario_autorizado SET activo = %s WHERE correo = %s", (activo, correo))


def armar_cuenta(ctx: Any, correo: str, resto: str) -> None:
    """Cuenta con lo que dice la frase que sigue a su correo, como «con rol PROFESOR, una credencial HC0 y dos sesiones»."""
    preparar(ctx)
    rol = re.search(r"con rol (PROFESOR|COORDINADOR)", resto)
    cuenta(ctx, correo, rol[1] if rol else None)
    if re.search(r"sin fila en acceso\.credencial|sin credencial", resto):
        sin_credencial(ctx, correo)
    elif nombre := re.search(r"una credencial (HC[0-9])", resto):
        credencial(ctx, correo, hc(ctx, nombre[1]))
    elif cuando := re.search(r"(?:cuyo actualizado_en es de|creada) hace " + _TIEMPO, resto):
        credencial(ctx, correo, hc(ctx, f"HC_{correo}"), actualizado=antes(cuando["n"], cuando["u"]))
    elif re.search(r"con credencial|una credencial", resto):
        credencial(ctx, correo, hc(ctx, f"HC_{correo}"))
    if cantidad := re.search(r"(una|dos) sesi(?:ón|ones) vigentes?", resto):
        sesiones(ctx, correo, 1 if cantidad[1] == "una" else 2)
    if enlace_con := re.search(r"un enlace pendiente con el token (T[0-9]), (.*)", resto):
        enlace(ctx, correo, enlace_con[1], enlace_con[2])
    elif sin_nombre := re.search(r"un enlace (creado hace .*)", resto):
        # Spec 020, US-229. El enlace de la frase no nombra su token y toma T1, con las horas que dice la frase.
        enlace(ctx, correo, "T1", sin_nombre[1])
    if re.search(r"activo igual a false", resto):
        poner_activo(ctx, correo, False)


def armar_enlace(ctx: Any, correo: str | None, resto: str) -> None:
    """Enlace pendiente (o usado) de la cuenta, con el token o el hash que nombra la frase y las horas que diga.

    Un enlace pendiente que la cuenta ya tiene no se repite, porque la base admite uno solo.
    """
    preparar(ctx)
    e = estado(ctx)
    correo = correo or e["cuenta"]
    e["cuenta"] = correo
    nombre = next(iter(re.findall(r"con hash_token H([0-9])|con el token T([0-9])", resto)), None)
    nombre_token = f"T{(nombre[0] or nombre[1])}" if nombre else "T1"
    if not nombre and nombre_token in e["enlaces"]:
        # El enlace sin nombre de otra cuenta recibe su propio token, porque dos enlaces no pueden compartir hash_token.
        nombre_token = f"TN{len(e['enlaces'])}"
    if "cuyo hash_token es el SHA-256 de un token de 128 caracteres" in resto:
        e["tokens"]["T128"] = secrets.token_urlsafe(96)[:128]
        insertar_enlace(ctx, correo, hash_de(e["tokens"]["T128"]), tiempos("creado hace 1 hora, que vence en 7 días"))
        return
    pendiente = ctx.uno("SELECT count(*) FROM acceso.enlace_activacion WHERE usuario_id = %s AND usado_en IS NULL"
                        " AND anulado_en IS NULL", usuario_id(ctx, correo))
    if pendiente and not re.search(r"usado hace|anulado hace", resto):
        return
    enlace(ctx, correo, nombre_token, resto)
    if re.search(r"(?:con|que tiene) su credencial", resto) and not ctx.filas("SELECT 1 FROM acceso.credencial WHERE usuario_id = %s",
                                                      usuario_id(ctx, correo)):
        credencial(ctx, correo, hc(ctx, f"HC_{correo}"))


_SIN_FILA = re.compile(r"(?:con )?(?:un token|un hash)(?: de (?P<n>[0-9]+) caracteres)? que no está en la tabla"
                       r"|cuyo hash no está en la tabla")


def enlace_de_estado(ctx: Any, correo: str, texto: str) -> None:
    """El enlace de la cuenta en el estado que dice la tabla de Ejemplos (vencido, usado, anulado, de baja o desconocido)."""
    preparar(ctx)
    e = estado(ctx)
    e["cuenta"] = correo
    if desconocido := _SIN_FILA.search(texto):
        largo = int(desconocido["n"] or 43)
        e["ultimo_token"] = secrets.token_urlsafe(96)[:largo]
        return
    nombre = f"TE{len(e['tokens'])}"
    # La base admite un solo enlace pendiente por cuenta: el estado de la tabla de Ejemplos reemplaza al que ya tenía.
    ctx.api.dueno.execute("DELETE FROM acceso.enlace_activacion WHERE usuario_id = %s AND usado_en IS NULL"
                          " AND anulado_en IS NULL", (usuario_id(ctx, correo),))
    if re.match(r"(?:vigente|pendiente) de una cuenta", texto):
        enlace(ctx, correo, nombre, "creado hace 1 hora, que vence en 7 días")
        poner_activo(ctx, correo, False)
    else:
        enlace(ctx, correo, nombre, texto)
    e["ultimo_token"] = e["tokens"][nombre]


def cambiar_enlace(ctx: Any, nombre_token: str, resto: str) -> None:
    """Cambia las horas del enlace que ya existe de ese token, como «usado hace 1 día, creado hace 2 días»."""
    nombres = {"creado": "creado_en", "expira": "expira_en", "usado": "usado_en", "anulado": "anulado_en"}
    columnas = tiempos(resto)
    asignaciones = ", ".join(f"{nombres[c]} = {v}" for c, v in columnas.items())
    ctx.api.dueno.execute(f"UPDATE acceso.enlace_activacion SET {asignaciones} WHERE hash_token = %s",
                          (hash_de(token(ctx, nombre_token)),))


# Rutas 26 y 27 y el ingreso (T032 y T033)

CONSULTA = "/api/activacion/consulta"
ACTIVACION = "/api/activacion"
# La «contraseña de prueba» de los .feature se genera en cada corrida, así que ningún archivo trae su valor. Cada aparición de
# la frase de ejemplo de la spec en un cuerpo o en un paso se cambia por ella con de_la_spec().
CLAVE = secrets.token_urlsafe(20)
VIEJA = "Clave-Vieja-2026!"
FORMA = "La petición no tiene la forma esperada."


def de_la_spec(texto: str) -> str:
    """El texto con la frase de ejemplo de la contraseña de prueba de la spec cambiada por la de esta corrida."""
    return texto.replace("Frase-larga-de-ejemplo-2026", CLAVE)


def cliente(ctx: Any) -> Any:
    """Cliente HTTP del escenario, con un solo jar de cookies, de la API conectada con el rol de la aplicación."""
    e = estado(ctx)
    if "cliente" not in e:
        e["cliente"] = ctx.api.cliente()
    return e["cliente"]


def contador(ctx: Any) -> list[int]:
    """Cuenta las llamadas a argon2.PasswordHasher.hash que hace app.activacion, desde que se instala (una vez por escenario)."""
    e = estado(ctx)
    if "hashes" not in e:
        llamadas: list[int] = []

        class Contador(PasswordHasher):
            def hash(self, *argumentos: Any, **opciones: Any) -> str:  # type: ignore[override]
                llamadas.append(1)
                return super().hash(*argumentos, **opciones)

        ctx.pila.enter_context(mock.patch("app.activacion.PasswordHasher", Contador))
        e["hashes"] = llamadas
    return e["hashes"]


def registro(ctx: Any) -> Any:
    """El caplog de la prueba, con todos los niveles, que es el registro de la aplicación."""
    e = estado(ctx)
    if "caplog" not in e:
        e["caplog"] = ctx.request.getfixturevalue("caplog")
        e["caplog"].set_level(logging.DEBUG)
    return e["caplog"]


def cookie_del_navegador(ctx: Any) -> str:
    """Token de la última sesión abierta con sesiones(), que es la cookie abet_sesion que el navegador traía."""
    return next(reversed(list(estado(ctx)["sesiones"].values())))[-1]


def sustituir(ctx: Any, valor: Any) -> Any:
    """Cambia T1, T2... por el token real en un cuerpo JSON de un escenario."""
    if isinstance(valor, str) and re.fullmatch(r"T[0-9]", valor):
        return token(ctx, valor)
    return valor


def enviar(ctx: Any, ruta: str, cuerpo: dict[str, Any], *, cookie: str | None = None, consulta: str | None = None,
           con: Any = None) -> Any:
    """POST de la ruta con el cuerpo, que queda en estado(ctx)['respuestas'] y en ctx.respuesta."""
    e = estado(ctx)
    contador(ctx)
    if "conteos_antes" not in e:
        e["conteos_antes"] = ctx.conteos()
    web = con or cliente(ctx)
    if cookie is not None:
        web.cookies.set("abet_sesion", cookie)
    respuesta = web.post(ruta + (f"?token={consulta}" if consulta else ""), json=cuerpo)
    e.setdefault("respuestas", []).append(respuesta)
    ctx.respuesta = respuesta
    return respuesta


def token_de(ctx: Any, que: str) -> str:
    """Token que nombra la frase de un paso: T1, el token de ese enlace, uno de N caracteres o el de una cuenta dada de baja."""
    e = estado(ctx)
    if largo := re.search(r"un token de ([0-9]+) caracteres", que):
        return secrets.token_urlsafe(96)[:int(largo[1])].ljust(int(largo[1]), "a")
    if "el token de ese enlace" in que:
        return e.get("ultimo_token") or token(ctx, e["ultimo_nombre"])
    if "un token de la cuenta dada de baja" in que:
        if "token_de_baja" not in e:
            cuenta(ctx, "docente416@example.invalid")
            enlace(ctx, "docente416@example.invalid", "TB", "creado hace 1 hora, que vence en 7 días")
            poner_activo(ctx, "docente416@example.invalid", False)
            e["token_de_baja"] = token(ctx, "TB")
        return e["token_de_baja"]
    nombre = re.search(r"\b(T[0-9])\b", que)
    assert nombre, f"el paso no nombra ningún token: {que}"
    return token(ctx, nombre[1])


def clave_de(que: str) -> str:
    """Contraseña que nombra la frase de un paso. Sin contraseña dicha, la de prueba."""
    if largo := re.search(r"una contraseña de \"?([0-9]+)\"? caracteres", que):
        return "a" * int(largo[1])
    if texto := re.search(r'la contraseña "([^"]*)"', que):
        return "  docente410@example.invalid  " if texto[1].endswith("entre dos espacios") else de_la_spec(texto[1])
    return CLAVE


def cuerpo_de(ctx: Any, ruta: str, que: str) -> dict[str, Any]:
    """Cuerpo JSON que dice la frase «con …» de un paso de envío."""
    que = que.removeprefix("el cuerpo ")
    if que.startswith("{"):
        return {llave: sustituir(ctx, valor) for llave, valor in json.loads(de_la_spec(que)).items()}
    if que == "un cuerpo sin token":
        return {"contrasena": CLAVE}
    if "cuerpo mal formado" in que:
        return {"token": token_de(ctx, que)}
    cuerpo = {"token": token_de(ctx, que)}
    if ruta == ACTIVACION:
        cuerpo["contrasena"] = clave_de(que)
    return cuerpo


def cookie_de(ctx: Any, que: str) -> str | None:
    if "esa cookie" in que:
        return cookie_del_navegador(ctx)
    if valor := re.search(r'la cookie "abet_sesion" con el valor "([^"]*)"', que):
        return valor[1]
    return None


def enviar_frase(ctx: Any, ruta: str, que: str, *, consulta: str | None = None) -> Any:
    return enviar(ctx, ruta, cuerpo_de(ctx, ruta, que), cookie=cookie_de(ctx, que),
                  consulta=token(ctx, consulta) if consulta else None)


def ingresar(ctx: Any, correo: str, contrasena: str) -> Any:
    """POST /api/sesion con el mismo jar de cookies del escenario."""
    e = estado(ctx)
    contador(ctx)
    respuesta = cliente(ctx).post("/api/sesion", json={"correo": correo, "contrasena": contrasena})
    e.setdefault("respuestas", []).append(respuesta)
    ctx.respuesta = respuesta
    return respuesta


def cerrar_sesion(ctx: Any) -> Any:
    respuesta = cliente(ctx).delete("/api/sesion")
    estado(ctx).setdefault("respuestas", []).append(respuesta)
    ctx.respuesta = respuesta
    return respuesta


def activar_con_hilos(ctx: Any, ruta: str, cuerpo: dict[str, Any], cantidad: int = 2) -> list[Any]:
    """Envía el mismo POST desde cantidad de clientes y de hilos a la vez, y devuelve las respuestas."""
    contador(ctx)
    clientes = [ctx.api.cliente() for _ in range(cantidad)]
    parada = threading.Barrier(cantidad)
    salidas: list[Any] = []

    def enviar_uno(web: Any) -> None:
        parada.wait()
        salidas.append(web.post(ruta, json=cuerpo))

    hilos = [threading.Thread(target=enviar_uno, args=(web,)) for web in clientes]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    estado(ctx).setdefault("respuestas", []).extend(salidas)
    ctx.respuesta = salidas[-1]
    return salidas


def forzar_falla(ctx: Any, tabla: str, sqlstate: str, restriccion: str | None = None) -> None:
    """Un disparador BEFORE INSERT de la tabla que lanza el error con ese SQLSTATE y esa restricción."""
    opcion = f", CONSTRAINT = '{restriccion}'" if restriccion else ""
    ctx.api.dueno.execute(f"""
        CREATE FUNCTION acceso.falla_de_prueba() RETURNS trigger LANGUAGE plpgsql AS
        $$ BEGIN RAISE EXCEPTION 'prueba' USING ERRCODE = '{sqlstate}'{opcion}; END $$;
        CREATE TRIGGER falla_de_prueba BEFORE INSERT ON {tabla}
            FOR EACH ROW EXECUTE FUNCTION acceso.falla_de_prueba()""")


def contar(ctx: Any, tabla: str) -> int:
    return int(ctx.uno(f"SELECT count(*) FROM {tabla}"))


def atributos_de_las_cookies(respuesta: Any) -> dict[str, list[str]]:
    """Nombre de cada Set-Cookie con sus atributos, sin su valor, para comparar dos respuestas."""
    salida = {}
    for linea in respuesta.headers.get_list("set-cookie"):
        partes = [p.strip() for p in linea.split(";")]
        salida[partes[0].split("=")[0]] = sorted(partes[1:])
    return salida
