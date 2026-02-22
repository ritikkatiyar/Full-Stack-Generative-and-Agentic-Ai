from pathlib import Path
import sys

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Ensure project root is on sys.path when running with uvicorn
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.factory import get_agent  # noqa: E402
from workers.producer import enqueue_question, get_queue  # noqa: E402


class Question(BaseModel):
    question: str


class QuestionWithImage(BaseModel):
    question: str
    image_base64: str  # e.g. "data:image/jpeg;base64,/9j/4AAQ..."


app = FastAPI(title="AgenticAi RAG API")


@app.on_event("startup")
def startup_event() -> None:
    """
    Initialize a shared Agent instance on startup.
    Assumes knowledge base has already been loaded into PgVector.
    """
    # Store globally on app state for reuse across requests
    app.state.agent = get_agent(show_tool_calls=False)


@app.get("/health")
def health() -> dict:
    """Simple health check."""
    return {"status": "ok"}


@app.post("/ask")
async def ask(question: Question) -> dict:
    """
    Synchronous RAG endpoint.

    - Takes a question in the request body.
    - Uses the shared Agent to run RAG.
    - Returns the answer text.
    """
    agent = app.state.agent
    run_response = agent.run(message=question.question, stream=False)
    content = run_response.content
    if content is None:
        answer = ""
    elif isinstance(content, str):
        answer = content
    else:
        answer = str(content)

    return {
        "question": question.question,
        "answer": answer,
    }


@app.post("/ask_with_image")
async def ask_with_image(req: QuestionWithImage) -> dict:
    """
    Synchronous image endpoint. Sends question + single image to Gemini.

    - Takes question and image_base64 in request body.
    - image_base64: e.g. "data:image/jpeg;base64,/9j/4AAQ..." or raw base64 string.
    - Returns the answer text.
    """
    agent = app.state.agent
    run_response = agent.run(
        message=req.question,
        images=[req.image_base64],
        stream=False,
    )
    content = run_response.content
    if content is None:
        answer = ""
    elif isinstance(content, str):
        answer = content
    else:
        answer = str(content)

    return {
        "question": req.question,
        "answer": answer,
    }


@app.post("/jobs")
async def create_job(question: Question) -> dict:
    """
    Asynchronous RQ job endpoint.

    - Enqueues a question as a background job.
    - Returns a job_id that can be polled later.
    """
    job = enqueue_question(question.question)
    return {
        "job_id": job.id,
        "status": job.get_status(),
    }


@app.get("/jobs/{job_id}")
async def get_job(job_id: str) -> dict:
    """
    Get status (and result, if ready) of an RQ job.
    """
    queue = get_queue()
    job = queue.fetch_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "job_id": job.id,
        "status": job.get_status(),
        "result": job.result,
        "enqueued_at": job.enqueued_at,
        "ended_at": job.ended_at,
    }

