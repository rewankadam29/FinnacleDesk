# Module 3b: Execution Plan

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.

**Changes:**
- Use regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` to find staff IDs in the text
- Extract all matches and compare each (uppercased) to the asker_id (uppercased)
- If any match is different from asker_id, return `{"title": "...", "reason": "..."}`
- Otherwise return None

**Why this file:** The guard is already imported and called by handler.py; we just fill in the logic.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph.

**Changes:**
- Define a `TypedDict` for state with: conversation (list of Content), ai_calls (int), steps (list), tool_results (list), reply (str), input_tokens (int), output_tokens (int), total_tokens (int)
- Create a StateGraph with that state type
- Add two nodes: `model_step` (calls call_model, appends result to conversation, increments ai_calls, adds ai_step to steps, accumulates tokens) and `tool_step` (calls call_tool for each tool request, appends tool_reply to conversation, adds tool_step to steps, saves tool_results)
- Add a routing function that checks: if model returned text or ai_calls >= MAX_AI_CALLS, return END; else return "tools"
- Set entry point to "model", add conditional edge from "model" using the router, add edge from "tools" back to "model"
- Compile and invoke the graph with initial state
- Return the final state as a dict with reply, steps, ai_calls, tokens, and tool_results

**Why this file:** The agent is already imported and called by handler.py with the MCP session; we just fill in the graph logic.

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already has:
- Guard tests (refuses other IDs, allows own or none)
- Agent tests (calls tools, returns steps in order, enforces 4-call limit)
- Integration test (two messages through chat route)

## What We Will Not Do

**Not in scope for this module:**
- Conversation memory (the agent starts fresh each time; history is in the full build)
- Questions back to the user (the agent answers from tools only, no clarification loop)
- YAML allow-list for tool access (all tools are available; access control is in the full build)
- Multiple tool calls in parallel (LangGraph calls tools sequentially; parallel is an optimization for later)

These are features of the full production build that the facilitator demonstrates, not part of the classroom modules.

## Order of Work

1. Write `guard.refusal_for()` (simpler, no dependencies)
2. Write `agent.answer()` (uses model_tools helpers that are already imported)
3. Run `uv run pytest tests/test_module3b.py`
4. Run the three CLI tests from success_criteria
5. Run `uv run check.py`
6. Fix any failures and re-test

## Verification Steps

After code is written:
1. All tests in `tests/test_module3b.py` pass
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call
5. `uv run check.py` passes all checks
