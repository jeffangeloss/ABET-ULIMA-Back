"""Contrato HTTP de US-20 con Resend y la conexión de la API simulados."""

import json
import re
import secrets
from http.client import IncompleteRead
from io import BytesIO
from types import SimpleNamespace
from unittest.mock import MagicMock, call
from urllib.error import HTTPError

import pytest
from fastapi.testclient import TestClient

from app import codigo_acceso
from app.configuracion import REGISTRO, conexion
from app.main import crear_app

CORREO = "docente410@example.invalid"
REMITENTE = "abet@example.invalid"
PEDIDO = {"detail": "Si el correo está autorizado, recibirá un código en unos minutos."}


@pytest.fixture
def api(monkeypatch):
    abierta = MagicMock()
    aplicacion = crear_app()
    aplicacion.state.ajustes = SimpleNamespace(sesion_secreto=secrets.token_urlsafe(32), periodo_vigente="2026-2", cookie_segura=True)
    aplicacion.dependency_overrides[conexion] = lambda: abierta
    monkeypatch.setenv("RESEND_API_KEY", "simulada")
    monkeypatch.setenv("RESEND_FROM_EMAIL", REMITENTE)
    envio = MagicMock()
    monkeypatch.setattr(codigo_acceso, "urlopen", envio)
    return TestClient(aplicacion), abierta, envio


def test_el_pedido_normaliza_y_envia_solo_el_codigo_al_proveedor(api):
    cliente, abierta, envio = api
    abierta.execute.return_value.fetchone.side_effect = [(1,), (0,)]
    respuesta = cliente.post("/api/sesion/codigo", json={"correo": f" {CORREO.upper()} "})

    assert respuesta.status_code == 202 and respuesta.json() == PEDIDO
    assert "set-cookie" not in respuesta.headers
    assert len(abierta.execute.call_args_list) == 4
    envio.assert_called_once()
    peticion = envio.call_args.args[0]
    assert peticion.full_url == "https://api.resend.com/emails"
    assert peticion.get_header("User-agent") == "abet-ulima-back/0.23"
    mensaje = json.loads(peticion.data)
    assert mensaje["from"] == REMITENTE and mensaje["to"] == [CORREO]
    codigo = re.search(r"\b[0-9]{6}\b", mensaje["text"])[0]
    usuario, huella, guardar = abierta.execute.call_args.args[1]
    assert usuario == 1 and guardar is True and re.fullmatch(r"[a-f0-9]{64}", huella) and codigo != huella


@pytest.mark.parametrize("correo,usuario,conteo", [
    (CORREO, (1,), 3),
    ("inactivo@example.invalid", None, 0),
    (CORREO, None, 0),
    ("sin-arroba", None, 0),
    ("a\x00@b.invalid", None, 0),
])
def test_el_pedido_uniforme_usa_las_mismas_consultas_sin_guardar_ni_enviar(api, correo, usuario, conteo):
    cliente, abierta, envio = api
    abierta.execute.return_value.fetchone.side_effect = [usuario, (conteo,)]
    respuesta = cliente.post("/api/sesion/codigo", json={"correo": correo})

    assert respuesta.status_code == 202 and respuesta.json() == PEDIDO
    assert "set-cookie" not in respuesta.headers
    envio.assert_not_called()
    consultas = abierta.execute.call_args_list
    assert len(consultas) == 4
    assert [consulta.args[0] for consulta in consultas[1:]] == [
        codigo_acceso._USUARIO, codigo_acceso._PEDIDOS, codigo_acceso._NUEVO,
    ]
    assert consultas[2].args[1] == (usuario[0] if usuario else 0,)
    assert consultas[3].args[1][-1] is False


@pytest.mark.parametrize("falla", [TimeoutError("detalle privado del proveedor"),
                                  IncompleteRead(b"detalle privado del proveedor")])
def test_resend_registra_solo_el_tipo_de_las_otras_fallas(api, caplog, falla):
    cliente, abierta, envio = api
    abierta.execute.return_value.fetchone.side_effect = [(1,), (0,)]
    envio.side_effect = falla
    respuesta = cliente.post("/api/sesion/codigo", json={"correo": CORREO})

    assert respuesta.status_code == 202 and respuesta.json() == PEDIDO
    assert [registro.getMessage() for registro in caplog.records if registro.name == REGISTRO.name] == [
        f"evento=resend_codigo tipo={type(falla).__name__}",
    ]


@pytest.mark.parametrize("estado", [401, 403])
def test_resend_registra_solo_evento_tipo_y_estado_http(api, caplog, monkeypatch, estado):
    cliente, abierta, envio = api
    abierta.execute.return_value.fetchone.side_effect = [(1,), (0,)]
    monkeypatch.setattr(codigo_acceso.secrets, "randbelow", lambda _: 12345)
    envio.side_effect = HTTPError(
        "https://api.resend.com/emails", estado, "detalle privado del proveedor", {},
        BytesIO(f"{CORREO} 012345 simulada".encode()),
    )

    respuesta = cliente.post("/api/sesion/codigo", json={"correo": CORREO})

    assert respuesta.status_code == 202 and respuesta.json() == PEDIDO
    assert [registro.getMessage() for registro in caplog.records if registro.name == REGISTRO.name] == [
        f"evento=resend_codigo tipo=HTTPError estado={estado}",
    ]


def test_sin_configuracion_el_pedido_no_consume_el_limite(api, monkeypatch):
    cliente, abierta, envio = api
    monkeypatch.delenv("RESEND_FROM_EMAIL")
    respuesta = cliente.post("/api/sesion/codigo", json={"correo": CORREO})

    assert respuesta.status_code == 202 and respuesta.json() == PEDIDO
    abierta.execute.assert_not_called()
    envio.assert_not_called()


@pytest.mark.parametrize("credencial", [{}, {"codigo": "012345", "contrasena": ""},
                                         {"codigo": 123456}, {"codigo": "１２３４５６"},
                                         {"codigo": "01234"}, {"codigo": None}])
def test_el_canje_exige_una_sola_credencial_y_codigo_de_seis_digitos(api, credencial):
    cliente, abierta, _ = api
    respuesta = cliente.post("/api/sesion", json={"correo": CORREO, **credencial})

    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "La petición no tiene la forma esperada."}
    assert "set-cookie" not in respuesta.headers
    abierta.execute.assert_not_called()


@pytest.mark.parametrize("estado,detalle,incrementa", [
    ("desconocido", "Correo o contraseña incorrectos.", False),
    ("sin_codigo", "Correo o contraseña incorrectos.", False),
    ("incorrecto", "Correo o contraseña incorrectos.", True),
    ("vencido", "El código venció. Pida uno nuevo.", False),
    ("usado", "El código ya se usó. Pida uno nuevo.", False),
    ("agotado", "El código ya no es válido. Pida uno nuevo.", False),
])
def test_canje_fallido_respeta_mensaje_y_no_abre_sesion(api, estado, detalle, incrementa):
    cliente, abierta, _ = api
    secreto = cliente.app.state.ajustes.sesion_secreto
    huella = codigo_acceso._hash_codigo(secreto, 1, "012346" if estado == "incorrecto" else "012345")
    fila = (1, huella, estado == "usado", estado == "vencido", 5 if estado == "agotado" else 0)
    usuario = None if estado == "desconocido" else (1, "PROFESOR")
    abierta.execute.return_value.fetchone.side_effect = [
        usuario, None if estado in {"desconocido", "sin_codigo"} else fila,
    ]

    respuesta = cliente.post("/api/sesion", json={"correo": CORREO, "codigo": "012345"})

    assert respuesta.status_code == 401 and respuesta.json() == {"detail": detalle}
    assert "set-cookie" not in respuesta.headers
    consultas = abierta.execute.call_args_list
    assert all("INSERT" not in consulta.args[0] for consulta in consultas)
    if estado in {"desconocido", "sin_codigo", "incorrecto"}:
        assert len(consultas) == 4
        assert [consulta.args[0] for consulta in consultas[1:]] == [
            codigo_acceso._USUARIO, codigo_acceso._ULTIMO, codigo_acceso._FALLO,
        ]
        assert consultas[-1].args[1] == (1 if incrementa else 0, incrementa)


def test_canje_y_contrasena_comparten_cuerpo_y_atributos_de_cookies(api, monkeypatch):
    from app import permisos, sesion

    cliente, abierta, _ = api
    secreto = cliente.app.state.ajustes.sesion_secreto
    huella = codigo_acceso._hash_codigo(secreto, 1, "012345")
    abierta.execute.return_value.fetchone.side_effect = [(1, "PROFESOR"), (1, huella, False, False, 0)]
    monkeypatch.setattr(permisos, "dicta_en_periodo", MagicMock(return_value=True))
    monkeypatch.setattr(permisos, "cursos_que_coordina", MagicMock(return_value=[]))
    monkeypatch.setattr(sesion, "ingresar", MagicMock(return_value=(
        sesion.Usuario(1, CORREO, "PROFESOR"), secrets.token_urlsafe(32))))

    canje = cliente.post("/api/sesion", json={"correo": CORREO, "codigo": "012345"})
    ingreso = cliente.post("/api/sesion", json={"correo": CORREO, "contrasena": secrets.token_urlsafe(18)})

    assert canje.status_code == ingreso.status_code == 200
    assert canje.json() == ingreso.json() == {
        "correo": CORREO, "rol": "PROFESOR", "dicta_en_periodo_vigente": True, "coordina_en_periodo_vigente": [],
    }
    def atributos(respuesta):
        return [cookie.split(";", 1)[1] for cookie in respuesta.headers.get_list("set-cookie")]

    assert atributos(canje) == atributos(ingreso)
    assert len(atributos(canje)) == 2
    assert call(codigo_acceso._CANJE, (1,)) in abierta.execute.call_args_list
    assert "INSERT INTO acceso.sesion" in abierta.execute.call_args.args[0]
