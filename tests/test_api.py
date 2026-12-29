
import base64
import json
import pytest

from app import app


@pytest.fixture
def cliente():
    app.config["TESTING"] = True

    with app.test_client() as cliente:
        yield cliente


def criar_mensagem_pubsub(evento, message_id="msg-teste-0143"):
    dados = json.dumps(evento).encode("utf-8")

    return {
        "message": {
            "data": base64.b64encode(dados).decode("utf-8"),
            "messageId": message_id
        },
        "subscription": "projects/pipeline-iot-519114/subscriptions/iot-telemetry-sub"
    }


def test_health(cliente):
    resposta = cliente.get("/health")

    assert resposta.status_code == 200
    assert resposta.get_json()["status"] == "ok"


def test_pagina_inicial(cliente):
    resposta = cliente.get("/")

    assert resposta.status_code == 200


def test_validacao_evento_valido(cliente):
    evento = {
        "event_id": "teste-valido-0143",
        "device_id": "sensor-0143",
        "timestamp": "2026-12-29T19:00:00Z",
        "temperatura": 25.5,
        "umidade": 60,
        "luminosidade": 850
    }

    resposta = cliente.post("/api/eventos/validar", json=evento)

    assert resposta.status_code == 200
    assert resposta.get_json()["status"] == "VALIDO"


def test_validacao_evento_invalido(cliente):
    evento = {
        "event_id": "teste-invalido-0143",
        "device_id": "sensor-0143",
        "timestamp": "2026-12-29T19:00:00Z",
        "temperatura": 150,
        "umidade": 60,
        "luminosidade": 850
    }

    resposta = cliente.post("/api/eventos/validar", json=evento)

    assert resposta.status_code == 400
    assert resposta.get_json()["status"] == "INVALIDO"


def test_validacao_sem_json(cliente):
    resposta = cliente.post("/api/eventos/validar")

    assert resposta.status_code == 400


def test_rota_inexistente(cliente):
    resposta = cliente.get("/rota-inexistente")

    assert resposta.status_code == 404


def test_pubsub_evento_valido(cliente, monkeypatch):
    evento = {
        "event_id": "push-valido-0143",
        "device_id": "sensor-0143",
        "timestamp": "2026-12-29T19:00:00Z",
        "temperatura": 25.5,
        "umidade": 60,
        "luminosidade": 850
    }

    monkeypatch.setattr(
        "app.processar_evento",
        lambda evento: {
            "status": "PROCESSADO",
            "event_id": evento["event_id"]
        }
    )

    resposta = cliente.post(
        "/api/pubsub",
        json=criar_mensagem_pubsub(evento)
    )

    assert resposta.status_code == 204


def test_pubsub_evento_duplicado(cliente, monkeypatch):
    evento = {
        "event_id": "push-duplicado-0143",
        "device_id": "sensor-0143",
        "timestamp": "2026-12-29T19:00:00Z",
        "temperatura": 25.5,
        "umidade": 60,
        "luminosidade": 850
    }

    monkeypatch.setattr(
        "app.processar_evento",
        lambda evento: {
            "status": "DUPLICADO",
            "event_id": evento["event_id"]
        }
    )

    resposta = cliente.post(
        "/api/pubsub",
        json=criar_mensagem_pubsub(evento)
    )

    assert resposta.status_code == 204


def test_pubsub_evento_invalido_vai_para_dlq(cliente, monkeypatch):
    evento = {
        "event_id": "push-invalido-0143",
        "device_id": "sensor-0143",
        "timestamp": "2026-12-29T19:00:00Z",
        "temperatura": 150,
        "umidade": 60,
        "luminosidade": 850
    }

    dlq_chamada = []

    monkeypatch.setattr(
        "app.processar_evento",
        lambda evento: {
            "status": "INVALIDO",
            "motivo": "temperatura fora do intervalo permitido",
            "event_id": evento["event_id"]
        }
    )

    monkeypatch.setattr(
        "app.encaminhar_para_dlq",
        lambda evento, motivo, message_id: dlq_chamada.append(
            (evento, motivo, message_id)
        )
    )

    resposta = cliente.post(
        "/api/pubsub",
        json=criar_mensagem_pubsub(evento, "msg-invalida-0143")
    )

    assert resposta.status_code == 204
    assert len(dlq_chamada) == 1
    assert dlq_chamada[0][2] == "msg-invalida-0143"


def test_pubsub_json_invalido_vai_para_dlq(cliente, monkeypatch):
    dlq_chamada = []

    dados = base64.b64encode(b"conteudo nao e json").decode("utf-8")

    monkeypatch.setattr(
        "app.encaminhar_para_dlq",
        lambda evento, motivo, message_id: dlq_chamada.append(
            (evento, motivo, message_id)
        )
    )

    resposta = cliente.post(
        "/api/pubsub",
        json={
            "message": {
                "data": dados,
                "messageId": "msg-json-invalido-0143"
            }
        }
    )

    assert resposta.status_code == 204
    assert len(dlq_chamada) == 1
    assert "JSON válido" in dlq_chamada[0][1]
