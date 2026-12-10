# Requirements: Module 3a - Employee Expense Claims Tool

## Goal
Add a tool named `get_my_expense_claims` to the FinnacleDesk MCP server that lets an employee retrieve their own expense claims through the AI assistant. The tool enforces data privacy: an employee sees only their own claims, never someone else's.

## Functional Requirements

### FR1: Return claims for the authenticated employee
The tool returns all expense claims belonging to the employee who is asking, identified by the `asker_id` in the request's `_meta`. Claims are read from `data/expense_claims.csv` and filtered by matching `employee_id` to `asker_id`.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, showing E017 sees only EXP-0033.

### FR2: Sort claims newest first by expense date
Claims are sorted by the `expense_date` field in descending order, so the most recent expense appears first.

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes, showing E012's claims in order `["EXP-0031", "EXP-0027"]` (expense_date 2026-12-02 before 2026-11-20).

### FR3: Return all claim fields in JSON format
Each claim includes: `claim_id`, `employee_id`, `expense_date` (YYYY-MM-DD), `vendor`, `category`, `amount` (integer rupees), `status`, `decided_by`, and `submitted_on` (YYYY-MM-DD). Dates stay as strings in YYYY-MM-DD format, amounts as integers.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes, confirming all eight fields are present and `expense_date` is "2026-12-07".

### FR4: Accept zero inputs from the AI model
The tool takes no arguments. The input schema has no properties, enforced by a Pydantic model with no fields. This prevents the AI model from specifying an employee ID in any way.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, confirming `inputSchema` has no properties.

### FR5: Return empty list for employees with no claims
If the asker has no claims in the CSV, return an empty JSON list `[]` instead of an error.

**Test:** `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` passes, showing E999 gets `[]`.

## Guardrails

### G1: Who is asking comes from the system, never from the AI model
The tool reads `asker_id` from `ctx.request_context.meta.asker_id`, which is set by `mcp_runtime.py` when the desk calls the tool. The AI model never sees this value and cannot influence it. This is enforced by having zero input parameters.

**How code enforces it:** 
- The tool function signature has no `asker_id` parameter.
- The Pydantic input model has no fields.
- The asker is retrieved with `getattr(ctx.request_context.meta, "asker_id", None)` inside the tool's body.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` confirms no inputs exist.

### G2: Calls without an asker are rejected
If `asker_id` is missing from the request's `_meta` (meaning the system didn't authenticate the request), the tool raises an error that mentions "asker" in the message. The tool never returns data for an unauthenticated request.

**How code enforces it:** After reading `asker_id`, the tool checks if it's `None` and raises a `ValueError` with a message like "No asker_id provided in request metadata."

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, confirming `result.isError` is true and the message contains "asker".

### G3: Output isolation protects the MCP protocol
The MCP server communicates over standard output with structured JSON messages. The tool logs only to standard error using Python's `logging` module, never printing to stdout. This prevents log messages from corrupting the MCP protocol stream.

**How code enforces it:** Use `logger.info()` or `logger.error()` for any diagnostic messages. No `print()` calls in the tool code.

**Test:** Manual verification during `uv run tools_check.py --as E017` - the tool returns valid JSON and the connection does not break.

## Success Criteria
1. `uv run pytest tests/test_module3a.py` passes all tests.
2. `uv run tools_check.py --as E017` lists EXP-0033 and no other employee's claim.
3. `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031, EXP-0027).
4. `uv run check.py` passes every line.
