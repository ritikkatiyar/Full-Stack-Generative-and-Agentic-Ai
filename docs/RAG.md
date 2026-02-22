# Retrieval-Augmented Generation (RAG)

## What is RAG?
Retrieval-Augmented Generation (RAG) is a technique that enhances Large Language Models (LLMs) by retrieving relevant data from external sources and providing it as context to the model. This allows the LLM to answer questions about specific, private, or up-to-date information that it wasn't trained on.

### Core Components
1. **Knowledge Base**: The external data source (PDFs, websites, databases).
2. **Embeddings**: Converting text into vector representations for semantic search.
3. **Vector Database**: Storing embeddings for efficient similarity search.
4. **Retrieval**: Finding the most relevant chunks of text for a user query.
5. **Generation**: Passing the retrieved context + query to the LLM to generate an answer.

## Implementation in This Project

This project uses the **phidata** framework. Configuration is in `config/settings.py`; the agent is built in `agent/factory.py`.

### 1. Knowledge Base
`PDFUrlKnowledgeBase` loads a PDF from a URL (see `agent/factory.py` and `config/settings.py` for `KB_PDF_URLS`).

### 2. Embedding Model
**GeminiEmbedder** (Google), model `models/gemini-embedding-001` (config: `EMBEDDING_MODEL_ID`).

### 3. Vector Database
**PgVector** (PostgreSQL + pgvector), hybrid search, table name from `KB_TABLE_NAME` (default `recipes`).

### 4. The Agent
**Gemini** (`gemini-2.5-flash` by default). Built via `get_agent()` in `agent/factory.py`.

### 5. How It Works
1. **Ingestion**: Run `python scripts/load_knowledge.py` once; the PDF is downloaded, chunked, embedded, and stored in PgVector.
2. **Querying**: When you ask a question, the agent embeds it, searches PgVector (hybrid), retrieves chunks, and sends them with the question to Gemini for the answer.

## Scripts
- **Load KB once**: `python scripts/load_knowledge.py`
- **Demo (streaming)**: `python scripts/run_agent_cli.py`
