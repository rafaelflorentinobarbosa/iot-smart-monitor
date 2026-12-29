
import os


class Config:
    PROJECT_NAME = "IoT Smart Monitor"
    ALUNO_ID = "aluno-0143"

    GOOGLE_CLOUD_PROJECT = os.getenv(
        "GOOGLE_CLOUD_PROJECT",
        "pipeline-iot-519114"
    )

    PUBSUB_TOPIC = os.getenv(
        "PUBSUB_TOPIC",
        "iot-telemetry"
    )

    FIRESTORE_COLLECTION = "leituras"

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "chave-local-desenvolvimento"
    )
