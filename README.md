
# IoT Smart Monitor

![alt text](docs/evidencias/dashboard_cloud_run.jpg)

Projeto de monitoramento inteligente de sensores IoT utilizando Python e Google Cloud.

## Objetivo

Desenvolver uma solução de ingestão, processamento, armazenamento e visualização de dados de telemetria IoT.

## Arquitetura

1. Simulador Python gera eventos de temperatura, umidade e luminosidade.
2. Google Cloud Pub/Sub recebe as mensagens.
3. Consumidor valida e processa os eventos.
4. Idempotência evita o armazenamento duplicado.
5. Eventos inválidos são encaminhados para uma Dead Letter Queue (DLQ).
6. Google Firestore armazena as leituras.
7. API Flask disponibiliza os dados.
8. Dashboard apresenta indicadores e gráficos.

## Tecnologias

- Python 3.12
- Flask
- Google Cloud Pub/Sub
- Google Cloud Firestore
- Google Cloud Run
- Docker e Docker Compose
- Pytest
- GitHub Actions
- Chart.js

## Identificação do projeto

- Projeto: IoT Smart Monitor
- Identificador acadêmico: aluno-0143
- Google Cloud Project: pipeline-iot-519114
- Região: southamerica-east1

## Executar localmente

Criar ambiente virtual:

```bash
python -m venv .venv
source .venv/bin/activate
```

Instalar dependências:

```bash
pip install -r requirements.txt
```

Executar os testes:

```bash
python -m pytest -v
```

Executar a API:

```bash
python app.py
```

Acessar:

- Dashboard: http://localhost:8080/
- Health: http://localhost:8080/health
- Resumo: http://localhost:8080/api/resumo
- Leituras: http://localhost:8080/api/leituras

## Executar com Docker

```bash
docker compose up --build
```

## Testes automatizados

Os testes verificam:

- Disponibilidade da API.
- Carregamento do dashboard.
- Validação de eventos.
- Rejeição de dados inválidos.
- Idempotência do processamento.
- Tratamento de rotas inexistentes.

## Evidências

As evidências de execução estão disponíveis em `docs/evidencias/`.

## CI

O GitHub Actions executa automaticamente os testes definidos em `tests/` nos eventos de push e pull request.
