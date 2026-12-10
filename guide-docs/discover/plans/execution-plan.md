# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py`
**What:** Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of three rules: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), and FIN-008 (duplicate check).

**Why this file:** The function signature and docstring are already in place. This is the only file that needs code changes for this module.

**How:**
1. Normalize the current claim's vendor (lowercase, collapse spaces).
2. Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for efficient duplicate lookup.
3. Parse the claim's expense_date string to a `datetime.date` object.
4. Run three checks in order:
   - **FIN-001:** Look up the grade in `rules["meal_limit"]`. If not found or empty, check fails. If found, compare `claim["amount"] <= limit`.
   - **FIN-003:** Calculate age in days as `(today - expense_date).days`. Pass if `<= rules["max_age_days"]`.
   - **FIN-008:** Check if `(normalized_vendor, claim["expense_date"])` is in the earlier_claims set.
5. Build the `checks` list with one dict per rule containing `rule_id`, `name`, `checked`, and `passed`.
6. Determine `decision` and `decided_by`:
   - If FIN-008 fails (duplicate): `("refused", "FIN-008")`
   - Else if FIN-003 fails (late): `("refused", "FIN-003")`
   - Else if all pass: `("approved", "AUTO-001")`
   - Else (FIN-001 fails): `("manager_review", "")`
7. Return the dict with `decision`, `decided_by`, and `checks`.

## Tests to Run

### 1. `uv run pytest tests/test_module4.py`
All 12 locked tests must pass. These cover:
- Each rule's pass and fail cases
- Edge cases (exactly at limit, 30 vs 31 days)
- Duplicate logic (same vendor normalized, same date)
- Priority when multiple rules fail (FIN-008 wins over FIN-003)
- Structure of the returned checks

### 2. `uv run pytest`
All tests from earlier modules must still pass (regression check).

### 3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
Integration test: file a claim through the full flow (receipt reading, decision, database) and confirm approval with AUTO-001. Uses RC-14 (not RC-01, which the student will file in their own checks).

### 4. `uv run check.py`
Linter and type checks must pass on every line of the changed file.

## What We Will NOT Do

- **No changes to other files:** The given files (`claim_decision.py`, `claims_store.py`, `receipt_reader.py`, etc.) already work and don't need changes.
- **No changes to the locked test file:** `tests/test_module4.py` is locked. If we want additional tests, we'll create a new test file (not planned for this module).
- **No external dependencies:** The function stays pure Python using only the `datetime` module from the standard library. No new packages.
- **No optimization beyond the required set-based duplicate check:** The function is already fast enough for the desk's scale (one employee, dozens of claims).

## Scope

This is a one-unit change: fill in `decide_claim()` with about 40-50 lines of logic and return statement construction. The function is self-contained and has no dependencies on other parts of the codebase beyond the `datetime` module.
