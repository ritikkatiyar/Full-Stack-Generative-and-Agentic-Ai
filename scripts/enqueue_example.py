"""
Enqueue example questions to the RQ queue. Start a worker first: rq worker
Run from project root: python scripts/enqueue_example.py
"""
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from workers.producer import enqueue_question


def main():
    j1 = enqueue_question("How do I make chicken and galangal in coconut milk soup?")
    j2 = enqueue_question("What Thai desserts are in the recipes?")
    print(f"Enqueued job 1: {j1.id}")
    print(f"Enqueued job 2: {j2.id}")
    print("Run a worker to process: rq worker")


if __name__ == "__main__":
    main()
