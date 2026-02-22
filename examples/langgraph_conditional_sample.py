"""
LangGraph sample: conditional edges (branching).
Run from project root: python examples/langgraph_conditional_sample.py

Shows how to route to different nodes based on state.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from typing import Literal, TypedDict
from langgraph.graph import StateGraph, END


# ---------------------------------------------------------------------------
# 1. State
# ---------------------------------------------------------------------------
class State(TypedDict):
    query: str
    query_type: str  # "greet" | "shout" | "count"
    result: str
    path_taken: list[str]


# ---------------------------------------------------------------------------
# 2. Nodes
# ---------------------------------------------------------------------------
def node_router(state: State) -> dict:
    """Classify the query type."""
    q = state["query"].lower()
    if "hello" in q or "hi" in q:
        query_type = "greet"
    elif q.isupper() or "!" in q:
        query_type = "shout"
    else:
        query_type = "count"
    return {"query_type": query_type, "path_taken": ["router"]}


def node_greet(state: State) -> dict:
    """Handle greeting."""
    return {"result": f"Hello back! You said: {state['query']}", "path_taken": state["path_taken"] + ["greet"]}


def node_shout(state: State) -> dict:
    """Handle shouting."""
    return {"result": f"LOUD: {state['query'].upper()}!!!", "path_taken": state["path_taken"] + ["shout"]}


def node_count(state: State) -> dict:
    """Handle word count."""
    words = len(state["query"].split())
    return {"result": f"Word count: {words}", "path_taken": state["path_taken"] + ["count"]}


# ---------------------------------------------------------------------------
# 3. Routing function - decides next node based on state
# ---------------------------------------------------------------------------
def route_by_type(state: State) -> Literal["greet", "shout", "count"]:
    return state["query_type"]


# ---------------------------------------------------------------------------
# 4. Build graph with conditional edges
# ---------------------------------------------------------------------------
graph = StateGraph(State)

graph.add_node("router", node_router)
graph.add_node("greet", node_greet)
graph.add_node("shout", node_shout)
graph.add_node("count", node_count)

# Conditional: router picks next node
graph.add_edge("__start__", "router")
graph.add_conditional_edges("router", route_by_type, {"greet": "greet", "shout": "shout", "count": "count"})
graph.add_edge("greet", END)
graph.add_edge("shout", END)
graph.add_edge("count", END)

app = graph.compile()


# ---------------------------------------------------------------------------
# 5. Run
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("LangGraph sample: conditional edges (router -> greet | shout | count)\n")

    for query in ["Hello there!", "HELLO!!!", "one two three four"]:
        print(f"Query: {query}")
        result = app.invoke({"query": query, "query_type": "", "result": "", "path_taken": []})
        print(f"  -> {result['result']}")
        print(f"  Path: {' -> '.join(result['path_taken'])}\n")
