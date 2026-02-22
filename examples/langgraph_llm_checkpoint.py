"""
LangGraph with LLM + Checkpointing.

- Real Gemini LLM calls (no dummy nodes).
- Checkpointing: state is saved after each step.
- Same thread_id = conversation continues (LLM sees prior messages).

Run: python examples/langgraph_llm_checkpoint.py
Requires: GOOGLE_API_KEY in .env
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage

# Load env (for GOOGLE_API_KEY)
from config.settings import LLM_MODEL_ID


# ---------------------------------------------------------------------------
# 1. State – messages use add_messages reducer (appends, doesn't replace)
# ---------------------------------------------------------------------------
class State(TypedDict):
    messages: Annotated[list, add_messages]


# ---------------------------------------------------------------------------
# 2. LLM
# ---------------------------------------------------------------------------
model = ChatGoogleGenerativeAI(model=LLM_MODEL_ID, temperature=0.7)


# ---------------------------------------------------------------------------
# 3. Node – call LLM with current messages, return response
# ---------------------------------------------------------------------------
def call_model(state: State) -> dict:
    """Invoke Gemini with the message history. Response is appended via add_messages."""
    response = model.invoke(state["messages"])
    return {"messages": [response]}


# ---------------------------------------------------------------------------
# 4. Build graph with checkpointer
# ---------------------------------------------------------------------------
graph = StateGraph(State)
graph.add_node("call_model", call_model)
graph.add_edge(START, "call_model")
graph.add_edge("call_model", END)

# Checkpointer: saves state after each step. MemorySaver = in-memory (dev only).
checkpointer = MemorySaver()
app = graph.compile(checkpointer=checkpointer)


# ---------------------------------------------------------------------------
# 5. Run – same thread_id = checkpointing keeps conversation
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    config = {"configurable": {"thread_id": "demo-1"}}

    print("=== Turn 1: User introduces himself ===")
    result1 = app.invoke(
        {"messages": [HumanMessage(content="Hi! My name is Bob. Remember that.")]},
        config,
    )
    print("AI:", result1["messages"][-1].content)
    print()

    print("=== Turn 2: User asks (checkpointed state = LLM sees prior messages) ===")
    result2 = app.invoke(
        {"messages": [HumanMessage(content="What is my name?")]},
        config,
    )
    print("AI:", result2["messages"][-1].content)
    print()

    print("=== Turn 3: Different thread_id = fresh conversation (no prior context) ===")
    config_new = {"configurable": {"thread_id": "demo-2"}}
    result3 = app.invoke(
        {"messages": [HumanMessage(content="What is my name?")]},
        config_new,
    )
    print("AI (no context):", result3["messages"][-1].content)
