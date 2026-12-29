from google.cloud import firestore
from google.api_core.exceptions import AlreadyExists


# Coleções do projeto
COLECAO_LEITURAS = "leituras"
COLECAO_DLQ = "dead_letters"


def obter_cliente():
    """Cria o cliente Firestore somente quando necessário."""
    return firestore.Client(project="pipeline-iot-519114")


def inicializar_banco():
    """
    O Firestore cria as coleções automaticamente
    quando o primeiro documento é gravado.
    """
    print("[FIRESTORE] Repositório inicializado.", flush=True)


def salvar_leitura(evento):
    """
    Salva uma leitura usando event_id como identificador.
    Impede que o mesmo evento seja armazenado duas vezes.
    """
    db = obter_cliente()

    referencia = db.collection(COLECAO_LEITURAS).document(
        evento["event_id"]
    )

    dados = {
        "event_id": evento["event_id"],
        "device_id": evento["device_id"],
        "timestamp": evento["timestamp"],
        "temperatura": evento["temperatura"],
        "umidade": evento["umidade"],
        "luminosidade": evento["luminosidade"]
    }

    try:
        referencia.create(dados)
        print(
            f"[FIRESTORE] Leitura salva: {evento['event_id']}",
            flush=True
        )
        return True

    except AlreadyExists:
        print(
            f"[IDEMPOTENCIA] Evento já existe: {evento['event_id']}",
            flush=True
        )
        return False


def salvar_dlq(evento, motivo, documento_id):
    """
    Registra eventos inválidos no Firestore.
    Usa o ID original da mensagem Pub/Sub para evitar
    registros duplicados em caso de reentrega.
    """
    db = obter_cliente()

    dados = {
        "event_id": evento.get("event_id")
        if isinstance(evento, dict) else None,
        "motivo": motivo,
        "evento": evento,
        "pubsub_message_id": documento_id
    }

    referencia = db.collection(COLECAO_DLQ).document(documento_id)

    try:
        referencia.create(dados)
        print(
            f"[DLQ/FIRESTORE] Evento inválido armazenado: "
            f"{dados['event_id']}",
            flush=True
        )
        return True

    except AlreadyExists:
        print(
            f"[DLQ/FIRESTORE] Mensagem já registrada: {documento_id}",
            flush=True
        )
        return False


def obter_resumo():
    """Consulta a quantidade de leituras e eventos inválidos."""
    db = obter_cliente()

    total = len(
        list(db.collection(COLECAO_LEITURAS).stream())
    )

    invalidos = len(
        list(db.collection(COLECAO_DLQ).stream())
    )

    return {
        "eventos_processados": total,
        "eventos_invalidos": invalidos
    }


def obter_leituras():
    """Retorna as leituras ordenadas pelo timestamp."""
    db = obter_cliente()

    registros = (
        db.collection(COLECAO_LEITURAS)
        .order_by("timestamp")
        .stream()
    )

    return [registro.to_dict() for registro in registros]
