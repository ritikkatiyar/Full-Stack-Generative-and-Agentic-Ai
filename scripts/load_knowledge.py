"""
One-time script: load the knowledge base (PDF) into PgVector.
Run from project root: python scripts/load_knowledge.py
"""
import sys
from pathlib import Path

# Ensure project root is on path when running as script
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from agent.factory import get_knowledge_base


def main():
    print("Loading knowledge base...")
    kb = get_knowledge_base()
    kb.load(recreate=False, upsert=True)
    print("Knowledge base loaded.")


if __name__ == "__main__":
    main()
