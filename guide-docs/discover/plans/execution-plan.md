# Execution Plan: Module 3a - Employee Expense Claims Tool

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool function after the existing `search_handbook` tool.

**What is added:**
- An empty Pydantic input model (class with no fields) to enforce zero inputs
- The `@mcp.tool()` decorated function `get_my_expense_claims` that:
  - Takes only `ctx: Context` as parameter (no other inputs)
  - Retrieves `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raises `ValueError` if `asker_id` is `None`
  - Reads `data/expense_claims.csv` using Python's `csv.DictReader`
  - Filters claims where `employee_id` matches `asker_id`
  - Converts the `amount` field from string to integer
  - Sorts claims by `expense_date` in descending order (newest expense first)
  - Returns the result as JSON string using `json.dumps()`
  - Logs the call to stderr using `logger.info()`

**Why only this file:** The tool is an MCP server capability, so it lives in `server.py` alongside `search_handbook`. All other files (`mcp_runtime.py`, test files, data files) are given and work already.

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has all required tests:
- `test_the_tool_exists`: confirms the tool is registered
- `test_an_employee_sees_only_their_own_claims`: E017 sees only EXP-0033
- `test_claims_come_newest_first`: E012's claims are ordered by `expense_date` descending (2026-12-02 before 2026-11-20)
- `test_each_claim_has_the_described_fields`: all 8 fields present, date format verified
- `test_the_tool_takes_no_inputs`: input schema has no properties
- `test_a_call_with_no_asker_is_refused`: missing asker_id raises error
- `test_an_unknown_employee_gets_no_claims`: E999 gets empty list

## Tests to Run

After implementing the tool:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027 in that order (by expense_date)
4. `uv run check.py` - all existing checks must still pass

## What This Plan Does NOT Do

- Does not modify `mcp_runtime.py` (already passes `asker_id` in meta correctly)
- Does not modify `tests/test_module3a.py` (locked test file)
- Does not modify CSV data files (synthetic data is complete)
- Does not add caching or optimization (read CSV fresh each time)
- Does not add pagination (return all matching claims)
- Does not add filtering by status or date range (return all claims for the asker)
- Does not validate CSV structure (assumes well-formed CSV per requirements assumptions)
- Does not add the agent logic to call this tool (that's Module 3b)
- Does not sort by `submitted_on` (sorting is by `expense_date` to show newest expenses first)

## Work Units

This is one unit of work:
1. Add the input model and tool function to `server.py`
2. Run all four test commands to verify

Estimated time: One implementation turn, then verification.
