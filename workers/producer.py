"""
Enqueue RAG jobs to the Redis queue. Run workers with: rq worker
"""
from redis import Redis
from rq import Queue

from config.settings import REDIS_URL, RQ_QUEUE_NAME
from workers.tasks import answer_question


def get_queue() -> Queue:
    """Get the default RQ queue."""
    redis_conn = Redis.from_url(REDIS_URL)
    return Queue(RQ_QUEUE_NAME, connection=redis_conn)


def enqueue_question(question: str):
    """Enqueue a question; returns the RQ Job."""
    queue = get_queue()
    return queue.enqueue(answer_question, question, result_ttl=3600)
