"""Solicita y canjea el código de acceso por correo (US-20, BR-ACCESO-09)."""

from __future__ import annotations

import hmac
import json
import re
import secrets
from http.client import HTTPException
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import psycopg

from app import sesion
from app.configuracion import REGISTRO, registrar_falla

PEDIDO = "Si el correo está autorizado, recibirá un código en unos minutos."
VENCIDO = "El código venció. Pida uno nuevo."
USADO = "El código ya se usó. Pida uno nuevo."
AGOTADO = "El código ya no es válido. Pida uno nuevo."
CORREO = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
_MAXIMO_PEDIDOS = 3
_USUARIO = "SELECT usuario_id, rol FROM acceso.usuario_autorizado WHERE correo = %s AND activo"
_PEDIDOS = """
SELECT count(*) FROM acceso.codigo_acceso WHERE usuario_id = %s
AND creado_en > clock_timestamp() - interval '15 minutes'
"""
_NUEVO = "INSERT INTO acceso.codigo_acceso (usuario_id, hash_codigo) SELECT %s, %s WHERE %s"
_ULTIMO = """
SELECT codigo_acceso_id, hash_codigo, usado_en IS NOT NULL, expira_en <= clock_timestamp(), intentos
FROM acceso.codigo_acceso WHERE usuario_id = %s
ORDER BY creado_en DESC, codigo_acceso_id DESC LIMIT 1
"""
_FALLO = "UPDATE acceso.codigo_acceso SET intentos = intentos + 1 WHERE codigo_acceso_id = %s AND %s"
_CANJE = "UPDATE acceso.codigo_acceso SET usado_en = clock_timestamp() WHERE codigo_acceso_id = %s"


class CanjeFallido(Exception):
    """Motivo del 401 del canje."""


def _hash_codigo(secreto: str, usuario_id: int, codigo: str) -> str:
    mensaje = f"acceso.codigo_acceso:{usuario_id}:{codigo}".encode()
    return hmac.digest(secreto.encode(), mensaje, "sha256").hex()


def _buscar_usuario(abierta: psycopg.Connection[Any], correo: str, secreto: str) -> tuple[int, str] | None:
    # El correo vacío nunca pasa las restricciones de usuario_autorizado.
    consulta = correo if len(correo) <= 254 and correo.isprintable() and CORREO.fullmatch(correo) else ""
    sesion.bloquear_cuenta(abierta, sesion.hash_cuenta(secreto, f"codigo:{consulta}"))
    return abierta.execute(_USUARIO, (consulta,)).fetchone()


def solicitar(abierta: psycopg.Connection[Any], correo: str, secreto: str) -> str | None:
    """Usa las mismas consultas por pedido y solo registra los admisibles."""
    with abierta.transaction():
        usuario = _buscar_usuario(abierta, correo, secreto)
        usuario_id = usuario[0] if usuario is not None else 0
        pedidos = abierta.execute(_PEDIDOS, (usuario_id,)).fetchone()
        assert pedidos is not None
        admisible = usuario is not None and pedidos[0] < _MAXIMO_PEDIDOS
        codigo = f"{secrets.randbelow(1_000_000):06d}"
        # La condición dentro del INSERT mantiene la ida a PostgreSQL sin guardar un pedido ficticio.
        abierta.execute(_NUEVO, (usuario_id, _hash_codigo(secreto, usuario_id, codigo), admisible))
    return codigo if admisible else None


def enviar_codigo(clave: str, remitente: str, correo: str, codigo: str) -> None:
    """Envía el mensaje después de responder y registra el tipo y, si existe, el estado HTTP."""
    mensaje = {
        "from": remitente,
        "to": [correo],
        "subject": "Código de acceso a ABET",
        "text": f"Su código de acceso a ABET es {codigo}. Vence en 10 minutos.",
    }
    peticion = Request(
        "https://api.resend.com/emails", method="POST", data=json.dumps(mensaje).encode(),
        headers={
            "Authorization": f"Bearer {clave}",
            "Content-Type": "application/json",
            "User-Agent": "abet-ulima-back/0.23",
        },
    )
    try:
        with urlopen(peticion, timeout=5):
            pass
    except HTTPError as falla:
        REGISTRO.error("evento=resend_codigo tipo=HTTPError estado=%d", falla.code)
    except (HTTPException, OSError, ValueError) as falla:
        registrar_falla("resend_codigo", falla)


def canjear(abierta: psycopg.Connection[Any], correo: str, codigo: str, secreto: str) -> tuple[sesion.Usuario, str]:
    """Canjea el último pedido en la misma transacción que abre la sesión."""
    correo = sesion.normalizar_correo(correo)
    with abierta.transaction():
        usuario = _buscar_usuario(abierta, correo, secreto)
        usuario_id, rol = usuario if usuario is not None else (0, "")
        fila = abierta.execute(_ULTIMO, (usuario_id,)).fetchone()
        codigo_id, huella, usado, vencido, intentos = fila if fila is not None else (0, "0" * 64, False, False, 0)
        coincide = hmac.compare_digest(huella, _hash_codigo(secreto, usuario_id, codigo))
        agotado = intentos >= sesion.MAXIMO_DE_FALLOS
        hay_codigo = usuario is not None and fila is not None
        if hay_codigo and coincide:
            if usado:
                raise CanjeFallido(USADO)
            if vencido:
                raise CanjeFallido(VENCIDO)
            if agotado:
                raise CanjeFallido(AGOTADO)
            abierta.execute(_CANJE, (codigo_id,))
            return sesion.Usuario(usuario_id, correo, rol), sesion.crear_token(abierta, usuario_id)
        registra_fallo = hay_codigo and not (usado or vencido or agotado)
        abierta.execute(_FALLO, (codigo_id, registra_fallo))
    # El 401 sale después de confirmar el incremento.
    raise CanjeFallido(sesion.INCORRECTOS)
