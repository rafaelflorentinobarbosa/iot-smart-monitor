import json
from google.cloud import pubsub_v1

PROJECT_ID = "pipeline-iot-519114"
TOPIC_ID = "iot-telemetry"

publisher = pubsub_v1.PublisherClient()

topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)

evento = {
    "event_id": "teste-pubsub-0143",
    "device_id": "sensor-0143",
    "temperatura": 27.5,
    "umidade": 65.2,
    "luminosidade": 850.0
}

mensagem = json.dumps(evento).encode("utf-8")

future = publisher.publish(
    topic_path,
    mensagem,
    device_id=evento["device_id"]
)

print("Mensagem publicada com sucesso!")
print("Message ID:", future.result())
