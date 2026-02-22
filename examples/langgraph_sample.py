"""
LangGraph sample: nodes, edges, and state.
Run from project root: python examples/langgraph_sample.py

No API keys needed - uses plain Python logic in nodes.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from typing import Literal, TypedDict
from langgraph.graph import StateGraph, END


# ---------------------------------------------------------------------------
# 1. Define State - data passed between nodes
# ---------------------------------------------------------------------------
class State(TypedDict):
    query: str
    result: str
    step_count: int
    path_taken: list[str]


# ---------------------------------------------------------------------------
# 2. Define Nodes - each receives state, returns partial updates
# ---------------------------------------------------------------------------
def node_start(state: State) -> dict:
    """First node: validate and prepare input."""
    print("  [Node: start]")
    return {
        "result": f"Received: {state['query']}",
        "step_count": state.get("step_count", 0) + 1,
        "path_taken": state.get("path_taken", []) + ["start"],
    }


def node_process(state: State) -> dict:
    """Second node: do some processing."""
    print("  [Node: process]")
    upper = state["query"].upper()
    return {
        "result": f"Processed: {upper}",
        "step_count": state["step_count"] + 1,
        "path_taken": state["path_taken"] + ["process"],
    }


def node_finish(state: State) -> dict:
    """Third node: finalize output."""
    print("  [Node: finish]")
    return {
        "result": f">>> {state['result']} <<<",
        "step_count": state["step_count"] + 1,
        "path_taken": state["path_taken"] + ["finish"],
    }


# ---------------------------------------------------------------------------
# 3. Build the Graph
# ---------------------------------------------------------------------------
graph = StateGraph(State)

# Add nodes
graph.add_node("start", node_start)
graph.add_node("process", node_process)
graph.add_node("finish", node_finish)

# Add edges (linear flow)
graph.add_edge("__start__", "start")
graph.add_edge("start", "process")
graph.add_edge("process", "finish")
graph.add_edge("finish", END)

# Compile
app = graph.compile()


# ---------------------------------------------------------------------------
# 4. Run
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("LangGraph sample: linear flow (start -> process -> finish)\n")

    initial_state: State = {
        "query": "hello world",
        "result": "",
        "step_count": 0,
        "path_taken": [],
    }

    result = app.invoke(initial_state)

    print("\n--- Final state ---")
    print(f"Result: {result['result']}")
    print(f"Steps: {result['step_count']}")
    print(f"Path: {' -> '.join(result['path_taken'])}")
