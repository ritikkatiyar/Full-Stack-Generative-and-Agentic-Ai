# Python RQ – Distributed Queues

RAG agent runs via producer–consumer using [Python RQ](https://python-rq.org/).

## Prerequisites

- Redis running.
- Knowledge base loaded: `python scripts/load_knowledge.py`

## Run

1. Start Redis: `redis-server` or `docker run -d -p 6379:6379 redis:alpine`
2. Worker (from project root): `rq worker`
3. Enqueue: `python scripts/enqueue_example.py` or `from workers.producer import enqueue_question`

## Layout

- `workers/tasks.py` – job `answer_question(question)`
- `agent/factory.py` – agent and KB
- `workers/producer.py` – `enqueue_question()`, `get_queue()`

## Production

Run workers under a process manager; set `REDIS_URL` in `.env`.
