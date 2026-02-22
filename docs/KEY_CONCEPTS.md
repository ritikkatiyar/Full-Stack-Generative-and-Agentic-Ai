# Key Concepts – Easy Reference

Concepts used in this project and related frameworks.

---

## Agent

**What it is:** An AI system that can use tools and reasoning to complete tasks.

**Simple explanation:**  
Instead of only answering questions, an agent can:
- Call tools (search, code execution, APIs)
- Decide what to do next based on results
- Keep context across steps

**In this project:**  
`agent/factory.py` creates the agent with Gemini + knowledge base. It can search the recipe PDF and answer questions.

---

## Knowledge Base

**What it is:** Data (documents, chunks) that the agent can search and use.

**Simple explanation:**  
Text is split into chunks, turned into vectors (embeddings), and stored. When you ask something, the agent finds relevant chunks and uses them as context.

**In this project:**  
PDF recipes → chunks → embeddings → stored in PgVector table `recipes`. The agent searches this when you ask recipe questions.

---

## Vector Database

**What it is:** A database that stores vectors (embeddings) and supports similarity search.

**Not key-value:**  
Vector DBs are not key-value stores. You don't look up by a literal key. You search by "find vectors closest to this one" (similarity search).

**How data is stored:**  
Each entry usually has: **ID** (unique identifier), **Vector** (embedding, e.g. 768 floats), **Payload** (content, metadata). Example: id "doc_abc123", vector [0.02, -0.15, ...], payload {content, chunk}. **Operations:** insert, search nearest neighbors (top-k), filter by metadata. Optimized for similarity, not key lookup.

**In this project:**  
PgVector (PostgreSQL + pgvector extension). Table `recipes` stores `id`, `content`, `embedding` (vector), `meta_data`. Hybrid search = vector similarity + keyword (full-text) search.

---

## Embedding

**What it is:** Converting text (or other data) into a list of numbers (a vector) that captures meaning.

**Simple explanation:**  
“Chicken soup” and “soup with chicken” get similar vectors. The model uses these numbers to find related content.

**In this project:**  
GeminiEmbedder (`models/gemini-embedding-001`) turns text into 768‑dimensional vectors.

---

## RQ (Redis Queue)

**What it is:** A Python library for running background jobs with Redis.

**Simple explanation:**  
Instead of doing work in the HTTP request, you put a “job” in a queue. A separate worker process picks it up and runs it. The request returns right away.

**Flow:**
1. API receives request → enqueues job → returns `job_id`
2. Worker picks job from Redis
3. Worker runs the function (e.g. `answer_question`)
4. Client polls `GET /jobs/{job_id}` to get the result

---

## Producer

**What it is:** Code that adds jobs to the queue.

**Simple explanation:**  
The producer connects to Redis and says “run this function with these arguments when a worker is free.”

**In this project:**  
`workers/producer.py` → `enqueue_question(question)` pushes `answer_question(question)` into the RQ queue.

---

## Worker

**What it is:** A long‑running process that takes jobs from the queue and executes them.

**Simple explanation:**  
Workers keep checking Redis for new jobs. When one appears, they run the function (e.g. answer a question with the RAG agent) and store the result.

**In this project:**  
`rq worker` runs `workers/tasks.answer_question`. Workers process `/jobs` requests in the background.

---

## Graph (LangGraph)

**What it is:** A way to model AI workflows as nodes and edges, with cycles and branching.

**Simple explanation:**  
- **Nodes** = steps (LLM call, tool, logic)
- **Edges** = flow from one step to the next
- **State** = data passed between steps  
You can loop, branch, and pause for human input.

---

## Node

**What it is:** One step in a graph. A function that receives state, does work, and returns updated state.

**Simple explanation:**  
Each node is like a small task. The graph runs nodes in order (or based on conditions). Output of one node becomes input for the next.

---

## Edge

**What it is:** A link between two nodes that defines how control moves.

**Simple explanation:**  
Edges say: “after node A, go to node B.”  
**Conditional edges** choose the next node based on state (e.g. “if done, end; else, go back to agent”).

---

## State

**What it is:** Data that flows through the graph. Each node reads it and can return updates.

**Simple explanation:**  
Shared context (messages, query, intermediate results). Nodes merge their updates into this state.

---

## FastAPI

**What it is:** A modern Python web framework for building APIs.

**Simple explanation:**  
You define routes (e.g. `POST /ask`, `GET /jobs/{id}`). FastAPI handles JSON, validation, and documentation (Swagger UI).

**In this project:**  
`api/main.py` defines `/ask`, `/ask_with_image`, `/jobs`, `/jobs/{job_id}`.

---

## Summary Table

| Concept        | One-line meaning                                   |
|----------------|----------------------------------------------------|
| Agent          | AI that uses tools and reasoning                   |
| Knowledge Base | Searchable document store for RAG                  |
| Vector DB      | Stores embeddings + payload; similarity search (not key-value) |
| Embedding      | Text → vector of numbers                           |
| RQ             | Background jobs via Redis                          |
| Producer       | Enqueues jobs                                      |
| Worker         | Runs jobs from the queue                           |
| Graph          | Workflow as nodes + edges                          |
| Node           | One step in the graph                              |
| Edge           | Link from one node to another                      |
| State          | Data passed between nodes                          |
| FastAPI        | Web framework for REST APIs                        |
