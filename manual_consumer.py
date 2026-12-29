from google.cloud import pubsub_v1
from concurrent.futures import TimeoutError

PROJECT_ID = "pipeline-iot-519114"
SUBSCRIPTION_ID = "iot-telemetry-sub"

subscriber = pubsub_v1.SubscriberClient()

subscription_path = subscriber.subscription_path(
    PROJECT_ID,
    SUBSCRIPTION_ID
)

def callback(message):
    print("Mensagem recebida!")
    print("Message ID:", message.message_id)
    print("Dados:", message.data.decode("utf-8"))

    message.ack()
    print("ACK enviado com sucesso.")

streaming_pull_future = subscriber.subscribe(
    subscription_path,
    callback=callback
)

print("Aguardando mensagens por até 30 segundos...")

with subscriber:
    try:
        streaming_pull_future.result(timeout=30)
    except TimeoutError:
        streaming_pull_future.cancel()
        print("Tempo de espera encerrado.")
