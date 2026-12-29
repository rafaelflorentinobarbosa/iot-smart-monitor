
import argparse
import json
import random
import time
import uuid

from datetime import datetime, timezone
from google.cloud import pubsub_v1


PROJECT_ID = "pipeline-iot-519114"
TOPIC_ID = "iot-telemetry"
DEVICE_ID = "sensor-0143"


# Cliente responsável por publicar mensagens no Pub/Sub
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(PROJECT_ID, TOPIC_ID)


def gerar_evento():
    """Gera uma leitura ambiental fictícia válida."""

    return {
        "event_id": str(uuid.uuid4()),
        "device_id": DEVICE_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperatura": round(random.uniform(18, 38), 2),
        "umidade": round(random.uniform(30, 90), 2),
        "luminosidade": round(random.uniform(100, 1200), 2)
    }


def gerar_evento_invalido():
    """Gera uma leitura propositalmente inválida."""

    evento = gerar_evento()
    evento["temperatura"] = 150.0

    return evento


def publicar_evento(evento, tipo):
    """Publica um evento no tópico Pub/Sub."""

    mensagem = json.dumps(
        evento,
        ensure_ascii=False
    ).encode("utf-8")

    future = publisher.publish(
        topic_path,
        mensagem,
        device_id=DEVICE_ID,
        tipo=tipo
    )

    message_id = future.result()

    print(
        f"[PUBSUB] Tipo: {tipo} | "
        f"Event ID: {evento['event_id']} | "
        f"Message ID: {message_id}",
        flush=True
    )


def simular_eventos(quantidade, intervalo, duplicar, invalidar):

    ultimo_evento = None

    for numero in range(1, quantidade + 1):

        if invalidar and numero % invalidar == 0:
            evento = gerar_evento_invalido()
            tipo = "INVALIDO"

        elif duplicar and numero % duplicar == 0 and ultimo_evento:
            evento = ultimo_evento.copy()
            tipo = "DUPLICADO"

        else:
            evento = gerar_evento()
            tipo = "NORMAL"
            ultimo_evento = evento.copy()

        publicar_evento(evento, tipo)

        if intervalo > 0 and numero < quantidade:
            time.sleep(intervalo)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Simulador IoT - IoT Smart Monitor"
    )

    parser.add_argument("--count", type=int, default=10)
    parser.add_argument("--interval", type=float, default=2)
    parser.add_argument("--duplicate-every", type=int, default=0)
    parser.add_argument("--invalid-every", type=int, default=0)

    args = parser.parse_args()

    if args.count <= 0 or args.interval < 0:
        parser.error("count deve ser positivo e interval não pode ser negativo")

    if args.duplicate_every < 0 or args.invalid_every < 0:
        parser.error("Os intervalos não podem ser negativos")

    print("=== IOT SMART MONITOR ===", flush=True)
    print("Publicando telemetria no Google Cloud Pub/Sub...", flush=True)

    simular_eventos(
        quantidade=args.count,
        intervalo=args.interval,
        duplicar=args.duplicate_every,
        invalidar=args.invalid_every
    )

    print("Simulação finalizada.", flush=True)
