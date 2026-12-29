import math

from database.repository import (
    inicializar_banco,
    salvar_leitura
)


def validar_evento(evento):
    """Valida os campos e limites dos sensores."""

    campos_obrigatorios = [
        "event_id",
        "device_id",
        "timestamp",
        "temperatura",
        "umidade",
        "luminosidade"
    ]

    if not isinstance(evento, dict):
        return False, "Evento precisa ser um objeto JSON"

    for campo in campos_obrigatorios:
        if campo not in evento:
            return False, f"Campo obrigatório ausente: {campo}"

    campos_texto = ["event_id", "device_id", "timestamp"]

    if not all(
        isinstance(evento[campo], str) and evento[campo].strip()
        for campo in campos_texto
    ):
        return False, "Identificadores e timestamp devem ser textos válidos"

    limites = {
        "temperatura": (-10, 60),
        "umidade": (0, 100),
        "luminosidade": (0, 100000)
    }

    for campo, (minimo, maximo) in limites.items():
        valor = evento[campo]

        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            return False, f"{campo} precisa ser numérico"

        if not math.isfinite(valor):
            return False, f"{campo} precisa ser um número finito"

        if not minimo <= valor <= maximo:
            return False, f"{campo} fora do intervalo permitido"

    return True, "Evento válido"


def processar_evento(evento):
    """Valida e processa o evento ou identifica sua duplicidade."""

    inicializar_banco()

    valido, motivo = validar_evento(evento)

    if not valido:
        return {
            "status": "INVALIDO",
            "motivo": motivo,
            "event_id": evento.get("event_id", "N/A")
            if isinstance(evento, dict) else "N/A"
        }

    inserido = salvar_leitura(evento)

    if not inserido:
        return {
            "status": "DUPLICADO",
            "event_id": evento["event_id"]
        }

    return {
        "status": "PROCESSADO",
        "event_id": evento["event_id"]
    }