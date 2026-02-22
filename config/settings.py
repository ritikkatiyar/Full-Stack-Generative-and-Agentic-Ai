"""
Central configuration from environment.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_env_path)

# Database
DB_URL = os.getenv("DB_URL", "postgresql+psycopg://ai:ai@localhost:5532/ai")

# Redis / RQ
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
RQ_QUEUE_NAME = os.getenv("RQ_QUEUE_NAME", "default")

# Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
LLM_MODEL_ID = os.getenv("LLM_MODEL_ID", "gemini-2.5-flash")
EMBEDDING_MODEL_ID = os.getenv("EMBEDDING_MODEL_ID", "models/gemini-embedding-001")

# Knowledge base
KB_TABLE_NAME = os.getenv("KB_TABLE_NAME", "recipes")
KB_PDF_URLS = [
    "https://phi-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf",
]


class Settings:
    """Namespace for settings (optional use)."""
    db_url = DB_URL
    redis_url = REDIS_URL
    rq_queue_name = RQ_QUEUE_NAME
    llm_model_id = LLM_MODEL_ID
    embedding_model_id = EMBEDDING_MODEL_ID
    kb_table_name = KB_TABLE_NAME
    kb_pdf_urls = KB_PDF_URLS


settings = Settings()
