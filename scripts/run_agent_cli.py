"""
Demo script: run the RAG agent on two fixed questions (streaming).
Run from project root: python scripts/run_agent_cli.py
"""
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from agent.factory import get_agent


def main():
    agent = get_agent(show_tool_calls=True)
    agent.print_response(
        "How do I make chicken and galangal in coconut milk soup",
        stream=True,
    )
    agent.print_response("What was my last question?", stream=True)


if __name__ == "__main__":
    main()
