# Module 3b: Code Generation Plan

## Step 1: Implement guard.refusal_for()
- [x] Import `re` at the top of guard.py
- [x] Define regex pattern `r'\bE\d{3}\b'` to match staff IDs (word boundaries prevent matching inside larger strings)
- [x] Use `re.findall(pattern, text, re.IGNORECASE)` to get all staff ID matches
- [x] Convert asker_id and each match to uppercase for case-insensitive comparison
- [x] If any match (uppercased) != asker_id (uppercased), return refusal dict with title and reason
- [x] Otherwise return None

**Why word boundaries:** `\b` ensures E012 matches but E0123 or XE012 don't. This prevents false positives.

**Why uppercase comparison:** The pattern is case-insensitive (matches e012 and E012), so we normalize both sides before comparing.

## Step 2: Set up agent.py imports and constants
- [x] Import TypedDict from typing
- [x] Import StateGraph and END from langgraph.graph
- [x] Import types from google.genai
- [x] Import model_tools functions: list_tools, call_model, call_tool, tool_reply, ai_step, tool_step
- [x] Import time for tracking tool call duration
- [x] MAX_AI_CALLS is already defined as 4

**Why these imports:** TypedDict for state typing, StateGraph for the agent loop, types for Content objects, model_tools for all AI and tool operations.

## Step 3: Define the State TypedDict
- [x] Create AgentState(TypedDict) with fields:
  - conversation: list (holds Content objects for Gemini)
  - ai_calls: int (counter for the 4-call limit)
  - steps: list (the "What I did" lines)
  - tool_results: list (for handler's citations)
  - reply: str (the final text answer)
  - input_tokens: int (summed from all AI calls)
  - output_tokens: int (summed from all AI calls)
  - total_tokens: int (summed from all AI calls)

**Why these fields:** conversation and ai_calls are needed during the loop; reply, steps, tokens, and tool_results are returned to the handler.

## Step 4: Implement model_step function
- [x] Define async function `model_step(state: AgentState) -> AgentState`
- [x] Get tools from MCP session using `await list_tools(state["session"])`
- [x] Call `await call_model(state["conversation"], tools)` and get result
- [x] Append result["content"] to state["conversation"]
- [x] Increment state["ai_calls"] by 1
- [x] Append `ai_step(state["ai_calls"], result)` to state["steps"]
- [x] Add result["usage_metadata"] tokens to state's input_tokens, output_tokens, total_tokens
- [x] If result["text"] is not empty, set state["reply"] to result["text"]
- [x] Store result["tool_calls"] in state (for the router to check)
- [x] Return state

**Why append content:** Gemini needs its own reply (with thought signatures) in the next call, so we keep the full Content object in conversation.

**Why track tool_calls:** The routing function needs to know if the model asked for tools.

## Step 5: Implement tool_step function
- [x] Define async function `tool_step(state: AgentState) -> AgentState`
- [x] Get the tool_calls from state (set by model_step)
- [x] For each tool call:
  - Start timer
  - Call `await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - Catch exceptions and store as the result
  - Calculate seconds
  - Append (call, result) to calls_and_results list
  - Append `tool_step(call.name, result, seconds)` to state["steps"]
  - Append `{"name": call.name, "data": result}` to state["tool_results"]
- [x] Create tool reply message with `tool_reply(calls_and_results)`
- [x] Append tool reply to state["conversation"]
- [x] Return state

**Why try/except:** Tools can fail; the error becomes the result. tool_reply() and tool_step() handle exceptions.

**Why tool_results format:** handler's _add_citations() expects {"name": ..., "data": ...} for each tool call.

## Step 6: Implement routing function
- [x] Define function `route_after_model(state: AgentState) -> str`
- [x] If state["ai_calls"] >= MAX_AI_CALLS, return END
- [x] Get tool_calls from state
- [x] If tool_calls list is empty (model gave text answer, no tools requested), return END
- [x] Otherwise return "tools"

**Why check ai_calls first:** Even if the model asks for tools, we stop at the limit to prevent runaway costs.

**Why check tool_calls:** If the model gave a text answer (no tool requests), the conversation is done.

## Step 7: Build and compile the StateGraph
- [x] Create StateGraph with AgentState type
- [x] Add node "model" with model_step function
- [x] Add node "tools" with tool_step function
- [x] Set entry point to "model"
- [x] Add conditional edge from "model" using route_after_model (routes to "tools" or END)
- [x] Add edge from "tools" back to "model"
- [x] Compile the graph

**Why conditional edge:** The router decides whether to call tools, end after the answer, or end at the limit.

**Why edge back to model:** After calling tools, the model needs to see the results and answer.

## Step 8: Implement answer() function
- [x] Define async function `answer(session, text, asker_id) -> dict`
- [x] Get tools list with `await list_tools(session)`
- [x] Create initial state dict with:
  - conversation: [Content(role="user", parts=[Part(text=text)])]
  - session: session
  - asker_id: asker_id
  - ai_calls: 0
  - steps: []
  - tool_results: []
  - reply: ""
  - input_tokens: 0, output_tokens: 0, total_tokens: 0
  - tool_calls: []
- [x] Invoke the compiled graph with initial state
- [x] Get final state from result
- [x] Return dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

**Why session and asker_id in state:** The tool_step needs them to call tools; LangGraph passes state between nodes.

**Why initial conversation:** Gemini expects a list of Content objects; we start with the user's message.

## Step 9: Run tests
- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and confirm FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and confirm EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and confirm it's refused with no AI or tool call
- [x] Run `uv run check.py` and confirm all checks pass

**Why test after each file:** Catch errors early. Guard tests run first (simpler), then agent tests.

## Step 10: Fix any failures and re-test
- [ ] If any test fails, read the error, fix the code, and run that test again
- [ ] Don't move to the next verification step until the current one passes
- [ ] Quote the actual test output in the test report

**Why quote real output:** The workflow says "Quote only real output. Never write a test result from memory or expectation."
