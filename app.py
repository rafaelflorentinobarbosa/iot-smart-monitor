from flask import Flask, jsonify, render_template, request
from pipeline.processor import validar_evento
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

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=False)