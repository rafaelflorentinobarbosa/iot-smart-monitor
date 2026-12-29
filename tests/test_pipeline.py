
from unittest.mock import patch

from pipeline.processor import validar_evento, processar_evento


def criar_evento():
    return {
        "event_id": "teste-pipeline-0143",
        "device_id": "sensor-0143",
        "timestamp": "2026-12-29T19:00:00Z",
        "temperatura": 25.5,
        "umidade": 60,
        "luminosidade": 850
    }


def test_validar_evento_valido():
    evento = criar_evento()

    valido, motivo = validar_evento(evento)

    assert valido is True
    assert motivo == "Evento válido"


def test_validar_evento_temperatura_invalida():
    evento = criar_evento()
    evento["temperatura"] = 150

    valido, motivo = validar_evento(evento)

    assert valido is False
    assert motivo == "temperatura fora do intervalo permitido"


def test_validar_evento_campo_obrigatorio_ausente():
    evento = criar_evento()
    del evento["umidade"]

    valido, motivo = validar_evento(evento)

    assert valido is False
    assert "Campo obrigatório ausente" in motivo


@patch("pipeline.processor.salvar_leitura", return_value=True)
def test_processar_evento_novo(mock_salvar):
    evento = criar_evento()

    resultado = processar_evento(evento)

    assert resultado["status"] == "PROCESSADO"
    mock_salvar.assert_called_once_with(evento)


@patch("pipeline.processor.salvar_leitura", return_value=False)
def test_processar_evento_duplicado(mock_salvar):
    evento = criar_evento()

    resultado = processar_evento(evento)

    assert resultado["status"] == "DUPLICADO"
    mock_salvar.assert_called_once_with(evento)


def test_processar_evento_invalido_nao_salva():
    evento = criar_evento()
    evento["temperatura"] = 150

    with patch("pipeline.processor.salvar_leitura") as mock_salvar:
        resultado = processar_evento(evento)

    assert resultado["status"] == "INVALIDO"
    mock_salvar.assert_not_called()


def test_falha_controlada_ci():
    assert 1 == 2, "Falha proposital para testar o GitHub Actions"
