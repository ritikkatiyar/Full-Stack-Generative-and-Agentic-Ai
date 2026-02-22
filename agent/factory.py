"""
Agent and knowledge base factory.
Used by CLI, API, and RQ workers; does not load the knowledge base (assumes table exists).
"""
from phi.agent import Agent
from phi.model.google import Gemini
from phi.embedder.google import GeminiEmbedder
from phi.knowledge.pdf import PDFUrlKnowledgeBase
from phi.vectordb.pgvector import PgVector, SearchType

from config.settings import (
    DB_URL,
    LLM_MODEL_ID,
    EMBEDDING_MODEL_ID,
    KB_TABLE_NAME,
    KB_PDF_URLS,
)


def get_knowledge_base():
    """Create knowledge base (no load). PgVector table must already exist with data."""
    return PDFUrlKnowledgeBase(
        urls=KB_PDF_URLS,
        vector_db=PgVector(
            table_name=KB_TABLE_NAME,
            db_url=DB_URL,
            search_type=SearchType.hybrid,
            embedder=GeminiEmbedder(model=EMBEDDING_MODEL_ID),
        ),
    )


def get_agent(*, show_tool_calls: bool = False):
    """Create agent with knowledge base."""
    return Agent(
        model=Gemini(id=LLM_MODEL_ID),
        knowledge=get_knowledge_base(),
        read_chat_history=True,
        show_tool_calls=show_tool_calls,
        markdown=True,
    )
