# Requirements Verification Questions: Module 3a

## Question 1: Empty result handling
When an employee has no expense claims in the CSV (like E033 who appears in employees.csv but not in expense_claims.csv), what should the tool return?

**A. An empty JSON list `[]`** (recommended)  
**B. A JSON object with a message like `{"message": "No claims found"}`**  
**C. Raise an error saying no claims exist**  
**D. Other (please describe)**

**Why A is recommended:** Tests expect a list structure consistently, and an empty list is the natural "zero items" result that the AI model and tests can handle uniformly.

[Answer]:A

---

## Question 2: Error response format
When the tool fails (for example, no asker_id in meta), what format should the error message take?

**A. A plain error message like "Error: No asker_id provided"** (recommended)  
**B. A JSON object like `{"error": "No asker_id provided"}`**  
**C. Raise a Python exception and let FastMCP format it**  
**D. Other (please describe)**

**Why C is recommended:** FastMCP and the MCP protocol handle exceptions properly, wrapping them as error responses. The test checks `result.isError` which is set when an exception is raised.

[Answer]:C

---

## Question 3: Date field format
The CSV has dates like `2026-12-07`. Should the tool return them exactly as stored, or parse and reformat them?

**A. Return them exactly as stored in the CSV** (recommended)  
**B. Parse and return as ISO format with time (2026-12-07T00:00:00Z)**  
**C. Parse and validate, but keep YYYY-MM-DD format**  
**D. Other (please describe)**

**Why A is recommended:** The CSV already has YYYY-MM-DD format, the test expects "2026-12-07", and parsing adds complexity without benefit here.

[Answer]:A

---

## Question 4: Amount field format
The CSV stores amounts as integers (650, 4200). Should the tool return them as numbers or strings?

**A. Return as numbers (integers)** (recommended)  
**B. Return as strings like "650"**  
**C. Return as formatted currency like "₹650" or "INR 650"**  
**D. Other (please describe)**

**Why A is recommended:** JSON naturally represents amounts as numbers, keeping them as integers preserves type information for the AI model to reason about, and the tool description says "amounts in rupees" to clarify the unit.

[Answer]:A

---

## Question 5: Sorting for "newest first"
The requirement says claims should be "newest first". Which date field should be used for sorting?

**A. `expense_date` (when the expense occurred)** (recommended)  
**B. `submitted_on` (when the claim was submitted)**  
**C. Other (please describe)**

**Why A is recommended:** Looking at the test, E012 has two claims: EXP-0031 with expense_date=2026-12-02 and EXP-0027 with expense_date=2026-11-20. The test expects `["EXP-0031", "EXP-0027"]` as the order. When we sort by expense_date descending, EXP-0031 (expense on 2026-12-02) comes before EXP-0027 (expense on 2026-11-20), which matches the test expectation. The expense date is what matters to users viewing their claims.

[Answer]:A

---

## Question 6: CSV file location
The tool will read from `data/expense_claims.csv`. Should it use a relative path or absolute path?

**A. Relative path from the project root (data/expense_claims.csv)** (recommended)  
**B. Absolute path computed from `__file__`**  
**C. Make the path configurable via environment variable**  
**D. Other (please describe)**

**Why A is recommended:** The MCP server is started with `cwd=str(PROJECT_FOLDER)` in mcp_runtime.py, so relative paths work correctly. The existing pattern in the project uses relative paths, and it's simpler.

[Answer]:A

---

## Assumptions

1. **CSV structure is stable:** The expense_claims.csv file will always have the headers: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on.

2. **The CSV is well-formed:** No need to handle malformed CSV, missing columns, or corrupted data files. If the CSV is broken, the tool can fail.

3. **Employee IDs match exactly:** The asker_id from meta exactly matches employee_id values in the CSV (case-sensitive). No fuzzy matching needed.

4. **All fields are included:** Every field from the CSV is returned in the JSON output, even if empty (like decided_by for pending claims).

5. **UTF-8 encoding:** The CSV file is UTF-8 encoded (standard for Python csv module).

6. **Single-threaded access:** The CSV is read-only and there's no need to handle concurrent modifications or file locking.

Please fill in [Answer]: for each question with the letter of your choice (or "Other" with explanation).
