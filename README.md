# AgenticAi

RAG (Retrieval-Augmented Generation) agent using **phidata**, **Gemini**, and **PgVector**, with optional **Python RQ** for distributed job queues.

## Project structure

```
AgenticAi/
├── config/           # Settings (env-based)
├── agent/             # RAG agent and knowledge base factory
├── workers/           # RQ tasks and producer
├── scripts/           # CLI entrypoints
├── docs/              # Documentation
├── requirements.txt
├── docker-compose.yml # PostgreSQL + pgvector
└── README.md
```

## Quick start

1. **Environment**
   ```bash
   cp env.example .env
   # Set GOOGLE_API_KEY in .env
   ```

2. **PostgreSQL + pgvector**
   ```bash
   docker compose up -d
   ```

3. **Install and load knowledge base (once)**
   ```bash
   pip install -r requirements.txt
   python scripts/load_knowledge.py
   ```

4. **Run the agent demo**
   ```bash
   python scripts/run_agent_cli.py
   ```

## Optional: distributed queues (RQ)

- Start Redis, then run a worker: `rq worker`
- Enqueue jobs: `python scripts/enqueue_example.py` or `from workers.producer import enqueue_question`

See [docs/RQ_QUEUES.md](docs/RQ_QUEUES.md).

## Docs

- [docs/RAG.md](docs/RAG.md) – RAG overview and implementation
- [docs/RQ_QUEUES.md](docs/RQ_QUEUES.md) – RQ setup and usage

## Configuration

See `config/settings.py` and `env.example`. Key variables: `DB_URL`, `REDIS_URL`, `GOOGLE_API_KEY`, `LLM_MODEL_ID`, `EMBEDDING_MODEL_ID`.
