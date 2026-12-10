"""Activación de la cuenta por enlace personal (spec 018, T030 y T031, BR-ACCESO-21 a BR-ACCESO-26).

Las reglas de negocio (business rules, BR) viven en specs/features/acceso/acceso.spec.md.

1. El token del enlace llega solo en el cuerpo JSON. Las dos funciones de la base, acceso.consultar_enlace y
   acceso.activar_cuenta, reciben el token y calculan ellas el SHA-256, así que el rol de la aplicación nunca lee la tabla
   acceso.enlace_activacion y este módulo no calcula ni guarda el hash del token (BR-ACCESO-21).
2. consultar() devuelve el correo del dueño de un enlace vigente de una cuenta activa, o None. No gasta el enlace.
3. activar() sigue un orden fijo. Primero consulta el enlace, y si no sirve lanza EnlaceNoSirve sin calcular ningún hash.
   Después valida la contraseña (de 15 a 128 caracteres y distinta del correo sin distinguir mayúsculas ni espacios de los
   bordes) y lanza ContrasenaInvalida con su detalle. Después calcula el hash Argon2id, una sola vez, y al final, en una sola
   transacción, llama a acceso.activar_cuenta, vence la sesión de la cookie que traiga la petición y abre la sesión nueva
   de la cuenta del enlace (BR-ACCESO-22 y BR-ACCESO-23). Si la transacción falla, no queda ni la credencial ni el uso.
4. Un enlace que no sirve (vencido, usado, anulado, desconocido o de una cuenta dada de baja) recibe siempre el mismo
   EnlaceNoSirve, para no revelar la causa ni si la cuenta existe. Ninguna de las dos funciones suma filas a
   acceso.intento_fallido (BR-ACCESO-25).

Ninguna función escribe en el registro de la aplicación un token, un hash ni una contraseña (BR-ACCESO-26).
"""

from __future__ import annotations

import secrets
from typing import Any

import psycopg
from argon2 import PasswordHasher

from app import sesion

ENLACE_NO_SIRVE = ("Este enlace ya no sirve. Si ya activó su cuenta, ingrese con su contraseña. Si no, responda al correo "
                   "con el enlace para pedir uno nuevo.")
CONTRASENA_LARGO = "La contraseña debe tener entre 15 y 128 caracteres."
CONTRASENA_CORREO = "La contraseña no puede ser su correo."
LARGO_MINIMO = 15
LARGO_MAXIMO = 128

_CONSULTAR = "SELECT acceso.consultar_enlace(%s)"
_ACTIVAR = "SELECT acceso.activar_cuenta(%s, %s)"
_SESION_NUEVA = "INSERT INTO acceso.sesion (usuario_id, hash_token) VALUES (%s, %s)"
_CUENTA = "SELECT correo, rol FROM acceso.usuario_autorizado WHERE usuario_id = %s"


class EnlaceNoSirve(Exception):
    """Enlace vencido, usado, anulado, desconocido o de una cuenta dada de baja, el 410 único de BR-ACCESO-22."""


class ContrasenaInvalida(Exception):
    """Contraseña que no cumple las reglas de BR-ACCESO-23, con el detalle del 422."""

    def __init__(self, detalle: str) -> None:
        super().__init__(detalle)
        self.detalle = detalle


def consultar(conexion: psycopg.Connection[Any], token: str) -> str | None:
    """Correo del dueño de un enlace vigente de una cuenta activa, o None. No gasta el enlace."""
    fila = conexion.execute(_CONSULTAR, (token,)).fetchone()
    return None if fila is None else fila[0]


def validar_contrasena(correo: str, contrasena: str) -> None:
    """Lanza ContrasenaInvalida si el largo no está entre 15 y 128 o si la contraseña es el correo de la cuenta."""
    if not LARGO_MINIMO <= len(contrasena) <= LARGO_MAXIMO:
        raise ContrasenaInvalida(CONTRASENA_LARGO)
    if sesion.normalizar_correo(contrasena) == sesion.normalizar_correo(correo):
        raise ContrasenaInvalida(CONTRASENA_CORREO)


def activar(conexion: psycopg.Connection[Any], token: str, contrasena: str,
            cookie_anterior: str | None) -> tuple[sesion.Usuario, str]:
    """Activa la cuenta del enlace y abre su sesión, y devuelve el usuario y el token de la cookie nueva.

    Lanza EnlaceNoSirve o ContrasenaInvalida, y deja la base sin cambios si algo falla.
    """
    correo = consultar(conexion, token)
    if correo is None:
        raise EnlaceNoSirve()
    validar_contrasena(correo, contrasena)
    hash_clave = PasswordHasher().hash(contrasena)
    with conexion.transaction():
        fila = conexion.execute(_ACTIVAR, (token, hash_clave)).fetchone()
        usuario_id = None if fila is None else fila[0]
        if usuario_id is None:
            # Otro uso del mismo enlace ganó entre la consulta y el candado, o la cuenta se dio de baja.
            raise EnlaceNoSirve()
        sesion.cerrar(conexion, cookie_anterior)
        cuenta = conexion.execute(_CUENTA, (usuario_id,)).fetchone()
        assert cuenta is not None
        nuevo = secrets.token_urlsafe(32)
        conexion.execute(_SESION_NUEVA, (usuario_id, sesion.hash_token(nuevo)))
    return sesion.Usuario(usuario_id, cuenta[0], cuenta[1]), nuevo
