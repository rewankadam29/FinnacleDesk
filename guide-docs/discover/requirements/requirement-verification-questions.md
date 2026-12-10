# Module 3b: Requirements Verification Questions

Please answer each question below. Mark your choice and fill in the `[Answer]:` line.

---

## Question 1: Staff ID pattern matching

When detecting staff IDs in a message, should the guard look for:

**A) Exact format E012 only** (capital E, three digits, no word boundaries needed)

**B) Case-insensitive E012 or e012** (matches E\d{3} pattern, case-insensitive) ← **Recommended**

**C) Flexible patterns** (E012, E12, E-012, etc.)

**D) Other (please describe)**

**Why B:** The module prompt and tests explicitly mention "E012 or e012", so case-insensitive matching is required. The test file confirms this with both uppercase and lowercase test cases.

[Answer]:B

---

## Question 2: What counts as "naming another employee's staff ID"?

Should the guard refuse when:

**A) Any staff ID pattern appears in the text, regardless of context** ← **Recommended**

**B) Only when the ID appears with certain keywords** (like "show", "claims", "expenses")

**C) Parse the intent and refuse only clear requests about another person**

**D) Other (please describe)**

**Why A:** Code guardrails must be simple and reliable. The module says "if the message names a staff ID other than the asker's", so any match triggers the guard. Context parsing adds complexity and can be bypassed.

[Answer]:A

---

## Question 3: LangGraph state structure

What fields should the agent's state TypedDict include:

**A) conversation, ai_calls, steps, tool_results, reply** ← **Recommended**

**B) messages, tools, ai_calls, reply**

**C) state, context, history, calls**

**D) Other (please describe)**

**Why A:** The return dict requires reply, steps, ai_calls, tokens and tool_results. The state needs `conversation` (the list of Content objects for Gemini), `ai_calls` (to enforce the 4-call limit), `steps` (to track what happened), `tool_results` (for the handler's citations), and `reply` (the final text).

[Answer]:A

---

## Question 4: When should the routing edge stop the agent?

The edge should route to END when:

**A) The model's reply has text (no tool calls)** ← **Recommended**

**B) The model's reply has text OR ai_calls >= MAX_AI_CALLS**

**C) No tool calls remain**

**D) Other (please describe)**

**Why B:** The module says "ends it after the answer or after 4 AI calls". If the model gives a text answer, we're done. If it hits the limit without an answer, we must also stop (the test expects this). Both conditions lead to END.

[Answer]:B

---

## Question 5: Refusal message wording

For the guard's refusal when someone asks about another employee's claims, the message should be:

**A) Technical and precise** ("Access denied: cross-employee data request")

**B) Plain and direct** ("You can only view your own expense claims") ← **Recommended**

**C) Apologetic and verbose** ("I'm sorry, but I'm not able to show you information about other employees...")

**D) Other (please describe)**

**Why B:** The workflow says "Write in plain, complete English" and the student is learning. The refusal is a guardrail for privacy, so the message should be clear and straightforward without jargon.

[Answer]:B

---

## Question 6: Tool results format for handler citations

Should `tool_results` in the returned dict include:

**A) {"name": tool_name, "data": result}** for each tool call ← **Recommended**

**B) Just the raw results as a list**

**C) {"tool": tool_name, "result": result, "timestamp": time}**

**D) Other (please describe)**

**Why A:** The handler's `_add_citations()` function expects `tool_results` to be a list where each item has `result["name"] == "search_handbook"` and `result["data"]` is the list of passages. This format matches the existing Module 2 handler code.

[Answer]:A

---

## Assumptions

1. **MCP session and tools are ready**: The given `mcp_runtime.py` and `model_tools.py` handle all connection and tool setup. The agent receives a live session and just calls `list_tools(session)`.

2. **No conversation history yet**: The module prompt says "conversation memory... is in the full build"; this module doesn't append to or use message history between turns.

3. **Testing uses fake model**: The locked test file uses a `FakeModel` class, so the agent must work with any callable that matches `call_model(contents, tools)` signature, not only the real Gemini API.

4. **Token counting is simple addition**: Each AI call returns `usage_metadata` with input, output and total tokens. The agent sums these across all calls without any special handling.

5. **Tool failures are errors**: If `call_tool()` raises an exception, that becomes the tool result. `tool_reply()` and `tool_step()` already handle exceptions, so the agent just passes them through.
