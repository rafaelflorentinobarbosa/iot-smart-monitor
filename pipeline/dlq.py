
import json
from google.cloud import pubsub_v1

from database.repository import salvar_dlq


PROJECT_ID = "pipeline-iot-519114"
DLQ_TOPIC_ID = "iot-telemetry-dlq"


def encaminhar_para_dlq(evento, motivo, pubsub_message_id):
    """
    Publica um evento inválido no tópico DLQ
    e registra a ocorrência no Firestore.
    """

    publisher = pubsub_v1.PublisherClient()

    topic_path = publisher.topic_path(
        PROJECT_ID,
        DLQ_TOPIC_ID
    )

    mensagem_dlq = json.dumps({
        "evento": evento,
        "motivo": motivo,
        "pubsub_message_id": pubsub_message_id
    }, ensure_ascii=False).encode("utf-8")

    future = publisher.publish(
        topic_path,
        mensagem_dlq,
        original_message_id=str(pubsub_message_id)
    )

    dlq_message_id = future.result()

    print(
        f"[DLQ/PUBSUB] Evento encaminhado. "
        f"DLQ Message ID: {dlq_message_id}",
        flush=True
    )

    salvar_dlq(
        evento,
        motivo,
        str(pubsub_message_id)
    )

    print(
        f"[DLQ/FIRESTORE] Evento registrado: "
        f"{pubsub_message_id}",
        flush=True
    )

    return dlq_message_id
