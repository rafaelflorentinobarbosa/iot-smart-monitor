
import json
from concurrent.futures import TimeoutError

from google.cloud import pubsub_v1

from pipeline.processor import processar_evento
from pipeline.dlq import encaminhar_para_dlq


PROJECT_ID = "pipeline-iot-519114"
SUBSCRIPTION_ID = "iot-telemetry-sub"

subscriber = pubsub_v1.SubscriberClient()

subscription_path = subscriber.subscription_path(
    PROJECT_ID,
    SUBSCRIPTION_ID
)


def callback(message):
    """Processa uma mensagem recebida do Pub/Sub."""

    try:
        print(
            f"\n[CONSUMIDOR] Mensagem recebida: {message.message_id}",
            flush=True
        )

        evento = json.loads(message.data.decode("utf-8"))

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
                message.message_id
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
        message.nack()


def iniciar_consumidor():
    """Inicia a escuta contínua da assinatura Pub/Sub."""

    print("[PUBSUB] Escutando:", SUBSCRIPTION_ID, flush=True)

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
