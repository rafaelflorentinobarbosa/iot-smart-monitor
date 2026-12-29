import base64
import json

from flask import Flask, jsonify, render_template, request
from pipeline.processor import validar_evento, processar_evento
from pipeline.dlq import encaminhar_para_dlq
from database.repository import obter_resumo, obter_leituras

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health():
    """Verifica a disponibilidade da API."""
    return jsonify({
        "status": "ok",
        "projeto": "IoT Smart Monitor",
        "aluno_id": "aluno-0143"
    }), 200


@app.route("/api/resumo", methods=["GET"])
def resumo():
    """Retorna o resumo dos eventos armazenados."""
    try:
        dados = obter_resumo()
        return jsonify(dados), 200

    except Exception as erro:
        return jsonify({
            "erro": "Falha ao consultar o resumo",
            "detalhes": str(erro)
        }), 500


@app.route("/api/leituras", methods=["GET"])
def leituras():
    """Retorna as leituras dos sensores."""
    try:
        dados = obter_leituras()
        return jsonify({
            "total": len(dados),
            "leituras": dados
        }), 200

    except Exception as erro:
        return jsonify({
            "erro": "Falha ao consultar as leituras",
            "detalhes": str(erro)
        }), 500


@app.route("/", methods=["GET"])
def dashboard():
    """Exibe o dashboard principal."""
    return render_template("index.html")

@app.route("/api/eventos/validar", methods=["POST"])
def validar_evento_api():
    """Valida um evento recebido pela API."""

    evento = request.get_json(silent=True)

    if evento is None:
        return jsonify({
            "erro": "Corpo da requisição deve conter JSON válido"
        }), 400

    valido, motivo = validar_evento(evento)

    if not valido:
        return jsonify({
            "status": "INVALIDO",
            "motivo": motivo
        }), 400

    return jsonify({
        "status": "VALIDO",
        "mensagem": motivo
    }), 200
@app.route("/api/pubsub", methods=["POST"])
def receber_evento_pubsub():
    """Recebe e processa mensagens enviadas pelo Pub/Sub via Push."""

    try:
        corpo = request.get_json(silent=True)

        if not isinstance(corpo, dict) or not isinstance(corpo.get("message"), dict):
            return jsonify({
                "erro": "Envelope de mensagem Pub/Sub inválido"
            }), 400

        mensagem = corpo["message"]
        message_id = mensagem.get("messageId")

        if not message_id:
            return jsonify({
                "erro": "Identificador da mensagem ausente"
            }), 400

        dados = mensagem.get("data", "")

        try:
            conteudo = base64.b64decode(dados, validate=True)
            evento = json.loads(conteudo.decode("utf-8"))

        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            evento = dados
            resultado = {
                "status": "INVALIDO",
                "motivo": "Conteúdo da mensagem não contém JSON válido",
                "event_id": "N/A"
            }

        else:
            resultado = processar_evento(evento)

        status = resultado["status"]

        print(
            f"[PUBSUB PUSH] Mensagem: {message_id} | Status: {status}",
            flush=True
        )

        if status == "INVALIDO":
            encaminhar_para_dlq(
                evento,
                resultado["motivo"],
                message_id
            )

            print(
                f"[PUBSUB PUSH] Evento inválido encaminhado para DLQ.",
                flush=True
            )

        elif status == "DUPLICADO":
            print(
                "[IDEMPOTENCIA] Evento duplicado ignorado.",
                flush=True
            )

        else:
            print(
                "[PUBSUB PUSH] Evento processado com sucesso.",
                flush=True
            )

        # HTTP 204 confirma o recebimento ao Pub/Sub.
        return "", 204

    except Exception as erro:
        print(
            f"[PUBSUB PUSH] Erro no processamento: {erro}",
            flush=True
        )

        # HTTP 500 permite que o Pub/Sub tente entregar novamente.
        return jsonify({
            "erro": "Falha no processamento da mensagem"
        }), 500
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)