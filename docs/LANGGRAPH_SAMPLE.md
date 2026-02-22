# LangGraph – In-Depth Explanation

Two runnable examples to learn graph-based workflows. This doc explains every concept in depth.

---

## What is LangGraph?

LangGraph is a library for building **stateful, multi-step AI workflows** as a graph. Instead of a single LLM call or a linear chain, you define:

- **Nodes** – Steps (LLM calls, tools, logic)
- **Edges** – How control moves between steps
- **State** – Data that flows through the graph

You can have **cycles** (loops), **branching** (different paths based on conditions), and **human-in-the-loop** pauses. The samples below use plain Python (no LLM) so you can run them without API keys and focus on the graph model.

---

## 1. State – The Shared Data

**State** is the data passed between nodes. Every node receives the current state and can return updates. LangGraph **merges** those updates into the state before passing it to the next node.

### How State is Defined

```python
from typing import TypedDict

class State(TypedDict):
    query: str
    result: str
    step_count: int
    path_taken: list[str]
```

- **TypedDict** – A dict with known keys and types. LangGraph uses it to know what fields exist.
- **All keys** – Every node can read any key and return updates for any key. You don't have to return the full state.

### How State Updates Work (Merging)

Each node returns a **partial update** (a dict). LangGraph merges it into the current state:

```
Before node_start:  { "query": "hi", "result": "", "step_count": 0, "path_taken": [] }
Node returns:       { "result": "Received: hi", "step_count": 1, "path_taken": ["start"] }
After merge:        { "query": "hi", "result": "Received: hi", "step_count": 1, "path_taken": ["start"] }
```

- Keys in the return **overwrite** the same keys in state.
- Keys not in the return are **left unchanged**.
- For lists/dicts, the node returns the **new value**; it replaces the old one (LangGraph does not auto-append; you must return the full updated list if you want to append).

### Why Partial Updates?

Nodes only need to return what they change. Other nodes might add other fields. This keeps nodes focused and composable.

---

## 2. Nodes – The Steps

A **node** is a function that receives state and returns a dict of updates.

### Signature

```python
def node_start(state: State) -> dict:
    ...
    return { "result": "...", "step_count": 1 }
```

- **Input:** The current state (after previous nodes).
- **Output:** A dict. Keys are merged into state; values replace existing values.

### What a Node Can Do

- Read any field from `state`.
- Call APIs, run logic, call an LLM, etc.
- Return any subset of state keys. Omitted keys are unchanged.

### Example: `node_start`

```python
def node_start(state: State) -> dict:
    return {
        "result": f"Received: {state['query']}",
        "step_count": state.get("step_count", 0) + 1,
        "path_taken": state.get("path_taken", []) + ["start"],
    }
```

- Reads `state["query"]` and `state.get("step_count", 0)`.
- Returns updates for `result`, `step_count`, `path_taken`.
- `path_taken` is a new list: old list + `["start"]` (we build the full list ourselves).

---

## 3. Edges – How Control Moves

**Edges** define which node runs next. There are two kinds.

### Regular Edges (Fixed)

```python
graph.add_edge("start", "process")
```

- After `start` finishes, control **always** goes to `process`.
- Use when the flow is fixed.

### Conditional Edges (Branching)

```python
def route_by_type(state: State) -> Literal["greet", "shout", "count"]:
    return state["query_type"]

graph.add_conditional_edges("router", route_by_type, {"greet": "greet", "shout": "shout", "count": "count"})
```

- After `router` finishes, the **routing function** runs.
- It receives the current state and returns the **name of the next node**.
- The mapping `{"greet": "greet", ...}` says: "if the function returns `greet`, go to node `greet`."
- Use when the next step depends on state (e.g. query type, tool result).

### Special Nodes: `__start__` and `END`

- **`__start__`** – Built-in entry. The first `add_edge("__start__", "start")` defines where the graph begins.
- **`END`** – Built-in exit. `add_edge("finish", END)` means "after finish, stop."

---

## 4. Building and Running the Graph

### Build

```python
graph = StateGraph(State)
graph.add_node("start", node_start)
graph.add_node("process", node_process)
graph.add_edge("__start__", "start")
graph.add_edge("start", "process")
graph.add_edge("process", END)
app = graph.compile()
```

- **StateGraph(State)** – Creates a graph with that state schema.
- **add_node(name, func)** – Registers a node.
- **add_edge(from, to)** – Registers an edge.
- **compile()** – Produces an invocable app. The graph is fixed at this point.

### Invoke

```python
result = app.invoke({"query": "hello", "result": "", "step_count": 0, "path_taken": []})
```

- **invoke(initial_state)** – Runs the graph from `__start__` until it reaches `END`.
- **Return value** – The final state after the last node.
- You must provide initial values for all state keys (or ensure nodes handle missing keys with `.get()`).

---

## 5. Example 1: Linear Flow – Step by Step

**File:** `examples/langgraph_sample.py`

### Graph Shape

```
__start__ → start → process → finish → END
```

### Execution Trace (query = "hello world")

| Step | Node    | State before                                    | Node returns                                               | State after                                       |
|------|---------|--------------------------------------------------|------------------------------------------------------------|---------------------------------------------------|
| 1    | start   | query="hello world", result="", step_count=0     | result="Received: hello world", step_count=1, path=["start"] | result="Received: hello world", step_count=1, path=["start"] |
| 2    | process | (state from step 1)                              | result="Processed: HELLO WORLD", step_count=2, path=[..., "process"] | result="Processed: HELLO WORLD", step_count=2, path=[..., "process"] |
| 3    | finish  | (state from step 2)                              | result=">>> Processed: HELLO WORLD <<<", step_count=3, path=[..., "finish"] | final state                                      |

### Why Linear?

Each node has exactly one outgoing edge. No decisions, no branches. Good for pipelines: validate → process → finalize.

---

## 6. Example 2: Conditional Flow – Step by Step

**File:** `examples/langgraph_conditional_sample.py`

### Graph Shape

```
                    ┌→ greet  → END
__start__ → router ─┼→ shout  → END
                    └→ count  → END
```

### Execution Trace (query = "Hello there!")

| Step | Node  | What happens                                                                 |
|------|-------|-------------------------------------------------------------------------------|
| 1    | router| Reads query "Hello there!". Has "hello" → sets query_type="greet". Returns {query_type, path_taken}. |
| 2    | route | Routing function returns state["query_type"] = "greet". Conditional edge selects node "greet". |
| 3    | greet | Runs node_greet. Returns result="Hello back! You said: Hello there!", path_taken=[..., "greet"]. |
| 4    | END   | greet has edge to END. Graph stops.                                           |

### Why Conditional?

The next node depends on the query. One router, many handlers. Same pattern as: classify → route to specialist.

---

## 7. Example 3: LLM + Checkpointing

**File:** `examples/langgraph_llm_checkpoint.py`

This example uses **real Gemini LLM calls** and **checkpointing** so the conversation persists across invocations.

### Graph Shape

```
START → call_model → END
```

### What Happens

1. **Turn 1:** User says "Hi! My name is Bob. Remember that."
   - `call_model` invokes Gemini with that message.
   - AI responds (e.g. "Hi Bob! Nice to meet you...").
   - **Checkpointer saves state** (messages: [HumanMessage, AIMessage]).

2. **Turn 2:** User says "What is my name?" (same `thread_id`)
   - Checkpointer **loads** the saved state (prior messages).
   - State passed to node: messages = [HumanMessage("Hi! My name is Bob..."), AIMessage("Hi Bob!..."), HumanMessage("What is my name?")].
   - Gemini sees full history → answers "Your name is Bob."
   - Checkpointer saves updated state.

3. **Turn 3:** Same question, **different** `thread_id`
   - No prior checkpoint for that thread.
   - State: only [HumanMessage("What is my name?")].
   - Gemini has no context → says it doesn't know.

### Key Code

```python
checkpointer = MemorySaver()
app = graph.compile(checkpointer=checkpointer)

config = {"configurable": {"thread_id": "demo-1"}}
app.invoke({"messages": [HumanMessage(content="Hi! My name is Bob.")]}, config)
app.invoke({"messages": [HumanMessage(content="What is my name?")]}, config)  # same thread = context
```

---

## 8. Checkpointing In-Depth

### What Is Checkpointing?

**Checkpointing** saves the graph state after **every node execution**. Without it, each `invoke` starts from scratch. With it, the next `invoke` with the same `thread_id` **resumes** from the last saved state.

### Read–Execute–Write Cycle

1. **Read** – Checkpointer loads the latest checkpoint for `thread_id` (or empty if first run).
2. **Execute** – Your input is merged with that state; the graph runs nodes.
3. **Write** – After each node, the new state is saved as a checkpoint.

### thread_id

- **thread_id** = identifier for one conversation or task.
- Same `thread_id` → same checkpoint history → conversation continues.
- Different `thread_id` → separate checkpoint history → fresh start.

### Checkpointer Types

| Type           | Use case        | Persistence                    |
|----------------|-----------------|--------------------------------|
| **MemorySaver**| Dev / learning  | In-memory; lost when process exits |
| **PostgresSaver** | Production   | PostgreSQL; durable, concurrent   |
| **RedisSaver** | Production      | Redis; fast, scalable            |

### add_messages Reducer

For chat, state often has:

```python
from typing import Annotated
from langgraph.graph.message import add_messages

class State(TypedDict):
    messages: Annotated[list, add_messages]
```

- **add_messages** = reducer that **appends** new messages instead of replacing.
- Node returns `{"messages": [AIMessage(...)]}` → it's appended to the list.
- Without it, returning `{"messages": [new]}` would **replace** the whole list.

---

## 9. Key Takeaways

| Concept          | Summary                                                                 |
|------------------|-------------------------------------------------------------------------|
| **State**        | TypedDict; shared data; nodes return partial updates that get merged.   |
| **Node**         | `(state) -> dict`; does work and returns updates.                       |
| **Regular edge** | Fixed: `add_edge("a", "b")` → after a, always go to b.                  |
| **Conditional edge** | Dynamic: routing function returns next node name.                   |
| **`__start__`** / **START** | Entry point.                                                   |
| **`END`**        | Exit.                                                                   |
| **invoke**       | Run the graph with initial state; returns final state.                  |
| **Checkpointer** | Saves state after each step; `thread_id` groups checkpoints.            |
| **add_messages** | Reducer that appends messages (for chat state).                         |

---

## 10. Setup and Run

```bash
pip install langgraph langchain-core langchain-google-genai
```

**Without API key (dummy nodes):**
```bash
python examples/langgraph_sample.py
python examples/langgraph_conditional_sample.py
```

**With API key (LLM + checkpointing):**
```bash
# Set GOOGLE_API_KEY in .env
python examples/langgraph_llm_checkpoint.py
```
