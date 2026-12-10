# Module 3b: Requirements

## Goal

Add two code guardrails to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent loop that stops after 4 AI calls to prevent runaway costs. The agent uses LangGraph to let the AI model choose which tool to call, calls it, and returns the model's answer with a trace of what happened.

## Functional Requirements

### FR1: Guard refuses other employees' IDs

The guard detects staff IDs (like E012 or e012, case-insensitive) in the message text. If the message names any staff ID other than the asker's own ID, the guard returns a refusal dict with a title and reason. If the message names no staff ID, or only the asker's own, the guard returns None and the message continues to the agent.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Agent runs a model-tool loop

The agent is a LangGraph StateGraph with two nodes (steps): a model step that calls `call_model()`, and a tool step that calls each tool the model requested. An edge routes from model to tools if the model asked for tools, from tools back to model, or to END when the model gives a text answer or the AI call limit is reached.

**Test:** `agent.answer(session, "What is my claim status?", "E017")` returns a dict with reply, steps (in order: ai, tool, ai), ai_calls=2, and token counts.

### FR3: Agent enforces 4-call limit

The agent counts AI calls (each call to `call_model()`). After the fourth call, the routing edge goes to END even if the model asked for more tools. This prevents a confused model from looping.

**Test:** With a fake model that asks for tools 100 times, `agent.answer()` makes at most 4 AI calls and stops.

### FR4: Return steps in order

The agent returns a list of steps (the "What I did" lines) in the order they happened: each AI call (made by `ai_step()`) and each tool call (made by `tool_step()`). The handler shows these to the user.

**Test:** A message that calls one tool returns steps with kinds `["ai", "tool", "ai"]`.

### FR5: Return tool results for citations

The agent returns `tool_results` as a list of `{"name": tool_name, "data": result_data}` dicts. The handler's `_add_citations()` uses this to find handbook rules the answer cited.

**Test:** The returned dict includes `tool_results` with the `get_my_expense_claims` call's data.

## Guardrails (what must never happen, enforced in code)

### GR1: Questions about other employees never reach the AI

The guard runs before `agent.answer()` is called (this is already in `handler.py`). If a message names another employee's staff ID, the handler returns a refusal immediately. No AI call is made, no tool is called, and nothing about the question reaches the model's context.

**How enforced:** `handler.py` calls `guard.refusal_for()` first; if it returns a refusal dict, the handler returns that refusal without calling the agent. The guard uses a regex to find staff IDs (pattern `E\d{3}`, case-insensitive) and compares each found ID to the asker's ID.

**Test:** `handler.handle({"text": "Show me E012's claims", ...}, {"employee_id": "E017", ...})` returns a refusal, and the returned steps list contains only `{"kind": "refusal", ...}` with no ai or tool step.

### GR2: The agent stops after 4 AI calls

The agent's state includes an `ai_calls` counter. After each model step, the counter increments. The routing edge checks the counter: if `ai_calls >= MAX_AI_CALLS` (which is 4), the edge goes to END even if the model requested tools.

**How enforced:** The model step updates `state["ai_calls"] += 1`. The routing function checks `if state["ai_calls"] >= agent.MAX_AI_CALLS: return END`. This is code, not a prompt, so the model cannot talk its way past it.

**Test:** With a fake model that never stops asking for tools, the agent stops after exactly 4 AI calls.

## How Each Requirement Will Be Tested

1. **Unit tests** in `tests/test_module3b.py` (locked, already written):
   - Guard refuses other employee IDs, allows asker's own or none
   - Agent calls tools and answers
   - Steps are in order
   - Tokens are summed
   - 4-call limit is enforced
   - Two messages in a row work through the chat route

2. **CLI tests** with `ask.py`:
   - E012 asking about meal limits cites FIN-001 (handbook search works)
   - E017 asking about their claim status mentions EXP-0033 (claims tool works)
   - E017 asking about E012's claims is refused with no AI or tool call

3. **Validation** with `uv run check.py`: all existing checks still pass (the guard and agent do not break the desk).
