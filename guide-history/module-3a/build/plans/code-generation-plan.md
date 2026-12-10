# Code Generation Plan: Module 3a - Employee Expense Claims Tool

## Steps

### Step 1: Add the empty input model
- [x] Create a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] Place it after the `SearchHandbookInput` class in `server.py`
- [x] This enforces that the tool accepts zero arguments from the AI model

**Why:** A Pydantic model with no fields makes the input schema explicit: `{"type": "object", "properties": {}}`. The test `test_the_tool_takes_no_inputs` checks that `inputSchema` has no properties.

### Step 2: Add the tool function signature
- [x] Create the function `get_my_expense_claims` with `@mcp.tool()` decorator
- [x] Add only one parameter: `ctx: Context` (no other inputs)
- [x] Write the docstring describing what the tool returns for the AI model

**Why:** The decorator registers the tool with the MCP server. The function name becomes the tool name. The docstring is what the AI model reads to understand the tool.

### Step 3: Write the tool's docstring
- [x] State that the tool returns the asker's expense claims as JSON
- [x] List all 8 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
- [x] Specify date format: YYYY-MM-DD (for `expense_date` and `submitted_on`)
- [x] Specify amount format: integer in rupees
- [x] State that the tool takes no input
- [x] State that claims are newest first (by expense date)

**Why:** The AI model uses this description to decide when to call the tool and how to interpret the results. The test `test_each_claim_has_the_described_fields` verifies the fields are present.

### Step 4: Retrieve the asker_id from context
- [x] Use `getattr(ctx.request_context.meta, "asker_id", None)` to read who is asking
- [x] Store the result in a variable `asker_id`

**Why:** The request meta is an object (not a dictionary), so we use `getattr()`. The desk sets `asker_id` in `mcp_runtime.py` before calling the tool.

### Step 5: Validate that asker_id exists
- [x] Check if `asker_id` is `None`
- [x] If `None`, raise `ValueError` with message "No asker_id provided in request metadata"

**Why:** The test `test_a_call_with_no_asker_is_refused` expects an error when `asker_id` is missing. Raising an exception makes `result.isError` true in MCP protocol.

### Step 6: Log the tool call
- [x] Add `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Following the pattern from `search_handbook`. Logging goes to stderr (not stdout), so it doesn't break the MCP protocol.

### Step 7: Read and filter the CSV file
- [x] Open `data/expense_claims.csv` using `open()` with UTF-8 encoding
- [x] Create a `csv.DictReader` to read rows as dictionaries
- [x] Filter rows where `row["employee_id"] == asker_id`
- [x] Store matching claims in a list

**Why:** The CSV is in the project root (MCP server starts with correct `cwd`). `DictReader` gives us each row as a dict with column names as keys, making filtering and field access easy.

### Step 8: Convert amount field to integer
- [x] For each claim in the filtered list, convert `claim["amount"]` from string to `int`
- [x] Keep all other fields as strings (dates stay YYYY-MM-DD format)

**Why:** The CSV stores amounts as "650" but the test expects JSON numbers. The requirement says amounts are integers in rupees.

### Step 9: Sort claims by expense_date descending
- [x] Sort the claims list using `sorted()` with `key=lambda c: c["expense_date"]` and `reverse=True`
- [x] This puts the newest expense first (2026-12-02 before 2026-11-20)

**Why:** The test `test_claims_come_newest_first` expects E012's claims as `["EXP-0031", "EXP-0027"]`. EXP-0031 has expense_date 2026-12-02, EXP-0027 has 2026-11-20. Descending order gives the correct result.

### Step 10: Return claims as JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to convert the list to JSON string
- [x] Return this string from the function

**Why:** MCP tools return strings. The test calls `json.loads(text)` on the result. The `ensure_ascii=False` follows the pattern from `search_handbook` for proper UTF-8 handling.

### Step 11: Run the tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all 7 tests pass
- [x] Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033
- [x] Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 and EXP-0027 in that order
- [x] Run `uv run check.py` and verify all checks pass

**Why:** These are the success criteria. All must pass before the module is done.

## Implementation Notes

- Import `csv` at the top of `server.py` if not already imported
- Follow the existing code style: 4-space indentation, type hints where present
- Place the new code after the `search_handbook` tool, before the module 3a comment that says where to add it
- The empty input model pattern is unusual but intentional: it's how we enforce zero inputs while keeping FastMCP's input validation system happy
