import json
from concurrent.futures import TimeoutError

from google.cloud import pubsub_v1

from pipeline.processor import processar_evento
from database.repository import salvar_dlq


# Configurações do Google Cloud
PROJECT_ID = "pipeline-iot-519114"

SUBSCRIPTION_ID = "iot-telemetry-sub"
DLQ_TOPIC_ID = "iot-telemetry-dlq"

subscriber = pubsub_v1.SubscriberClient()
publisher = pubsub_v1.PublisherClient()

subscription_path = subscriber.subscription_path(
    PROJECT_ID,
    SUBSCRIPTION_ID
)

dlq_topic_path = publisher.topic_path(
    PROJECT_ID,
    DLQ_TOPIC_ID
)


def encaminhar_para_dlq(evento, motivo, message):
    """
    Publica o evento inválido no tópico DLQ
    e registra a ocorrência no Firestore.
    """

    mensagem_dlq = json.dumps({
        "evento": evento,
        "motivo": motivo,
        "pubsub_message_id": message.message_id
    }, ensure_ascii=False).encode("utf-8")

    future = publisher.publish(
        dlq_topic_path,
        mensagem_dlq,
        original_message_id=message.message_id
    )

    # Aguarda a confirmação da publicação
    dlq_message_id = future.result()

    print(
        f"[DLQ/PUBSUB] Mensagem encaminhada. "
        f"DLQ Message ID: {dlq_message_id}",
        flush=True
    )

    # Registra no Firestore usando o ID original
    salvar_dlq(
        evento,
        motivo,
        message.message_id
    )


def callback(message):
    """
    Processa uma mensagem recebida do Pub/Sub.
    """

    try:
        print(
            f"\n[CONSUMIDOR] Mensagem recebida: {message.message_id}",
            flush=True
        )

        # Converte os bytes recebidos em JSON
        evento = json.loads(message.data.decode("utf-8"))

        # Processa e valida o evento
        resultado = processar_evento(evento)

        status = resultado["status"]

        print(
            f"[CONSUMIDOR] Status: {status} | "
            f"Event ID: {resultado.get('event_id', 'N/A')}",
            flush=True
        )

        if status == "INVALIDO":

            encaminhar_para_dlq(
                evento,
                resultado["motivo"],
                message
            )

            print(
                "[CONSUMIDOR] Evento inválido tratado.",
                flush=True
            )

        elif status == "DUPLICADO":

            print(
                "[IDEMPOTENCIA] Evento duplicado ignorado.",
                flush=True
            )

        # ACK somente depois do processamento concluído
        message.ack()

        print(
            "[PUBSUB] ACK enviado com sucesso.",
            flush=True
        )

    except Exception as erro:

        print(
            f"[ERRO] Falha no processamento: {erro}",
            flush=True
        )

        # Solicita reentrega da mensagem
        message.nack()


def iniciar_consumidor():
    """
    Inicia a escuta contínua da assinatura Pub/Sub.
    """

    print("====================================", flush=True)
    print("      IOT SMART MONITOR", flush=True)
    print("====================================", flush=True)

    print(
        f"[PUBSUB] Escutando: {SUBSCRIPTION_ID}",
        flush=True
    )

    streaming_pull_future = subscriber.subscribe(
        subscription_path,
        callback=callback
    )

    with subscriber:
        try:
            streaming_pull_future.result()

        except KeyboardInterrupt:
            streaming_pull_future.cancel()
            streaming_pull_future.result()

        except TimeoutError:
            streaming_pull_future.cancel()


if __name__ == "__main__":
    iniciar_consumidor()