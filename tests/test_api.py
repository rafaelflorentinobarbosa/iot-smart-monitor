import pytest

from app import app


@pytest.fixture
def cliente():
    app.config["TESTING"] = True

    with app.test_client() as cliente:
        yield cliente


def test_health(cliente):
    resposta = cliente.get("/health")

    assert resposta.status_code == 200

    dados = resposta.get_json()

    assert dados["status"] == "ok"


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

    resposta = cliente.post(
        "/api/eventos/validar",
        json=evento
    )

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

    resposta = cliente.post(
        "/api/eventos/validar",
        json=evento
    )

    assert resposta.status_code == 400
    assert resposta.get_json()["status"] == "INVALIDO"


def test_validacao_sem_json(cliente):
    resposta = cliente.post("/api/eventos/validar")

    assert resposta.status_code == 400


def test_rota_inexistente(cliente):
    resposta = cliente.get("/rota-inexistente")

    assert resposta.status_code == 404