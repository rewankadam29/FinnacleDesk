# Module 4: Requirements

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim using three financial rules, in plain Python with no AI, file access, or database calls. The function receives all needed data as arguments, making it fast to test and impossible to fool with prompt injection.

## Functional Requirements

### FR-1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1,500, ₹2,000, and ₹2,500 respectively (read from the rules dict). A claim exactly at the limit passes. If the grade is unknown (empty string) or not in the rules, the check fails and the claim goes to manager review.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2: Check 30-day deadline (FIN-003)
The claim's expense date must be at most 30 days old (today minus 30 days passes; today minus 31 days fails). Dates are compared as `datetime.date` objects, never as text, so the calculation is calendar-correct. A claim past the deadline is refused with `decided_by = "FIN-003"`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3: Check for duplicates (FIN-008)
The claim is a duplicate if any claim in `earlier_claims` has the same vendor and expense date. Vendors match when normalised to lowercase with extra spaces collapsed to one (so "Cafe  Aroma " equals "CAFE AROMA"). Build a set of (normalised_vendor, date) pairs once from `earlier_claims`, then check the current claim with a single set lookup. A duplicate is refused with `decided_by = "FIN-008"`. If a claim fails both FIN-003 and FIN-008, FIN-008 wins (duplicates are checked last and take priority).

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR-4: Return structured result
The function returns a dict with:
- `decision`: "approved" if all three checks pass, "refused" if FIN-003 or FIN-008 fails, or "manager_review" if FIN-001 fails or the grade has no known limit.
- `decided_by`: "AUTO-001" for approval, the failing rule ID ("FIN-003" or "FIN-008") for refusal, or "" for manager review.
- `checks`: a list of three dicts (one per rule, in order: FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (what was compared, as a human-readable string), and `passed` (boolean).

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

## Guardrails

**G-1: Pure function (no side effects)**
`decide_claim()` performs no I/O: no AI calls, no file reads, no database queries, no clock access. Everything it needs arrives as arguments. This makes the function deterministic (same inputs always give the same output), fast to test (no mocking needed), and immune to prompt injection (a receipt can't change the code path).

**How enforced:** The function signature accepts `today` as an argument instead of calling `datetime.date.today()`, and receives `rules` and `earlier_claims` as data structures instead of reading files or querying a database. The locked tests in `test_module4.py` construct all inputs directly and check outputs in-memory, proving the function never reaches outside itself.

**G-2: Conservative on approval**
Anything not clearly fine goes to "manager_review", never to "approved". For example, a claim one rupee over the limit, or a grade with no limit on the rule card, is escalated rather than auto-approved. Only when all three checks pass does the claim get `decision = "approved"`.

**How enforced:** The logic branches on three conditions: (1) if any check fails and it's FIN-003 or FIN-008, refuse; (2) if all checks pass, approve; (3) otherwise (FIN-001 fails or the grade is unknown), send to manager review. There is no code path that approves a claim with a failed or unknown check.

**G-3: Duplicate check is efficient**
The duplicate check uses a set of (vendor, date) pairs built once from `earlier_claims`, so each check is O(1) lookup instead of O(n) iteration. Even with hundreds of earlier claims, the check is instant.

**How enforced:** Before the main decision logic, construct a set by iterating `earlier_claims` once and inserting `(normalised_vendor, expense_date)` for each. Then check the current claim with `(normalised_current_vendor, claim["expense_date"]) in earlier_set`.

## Testing Strategy

- **Unit tests (locked):** `tests/test_module4.py` has 12 tests covering each rule's pass and fail cases, edge cases (exactly at limit, 30 vs 31 days), duplicate scenarios, and the structure of the returned checks. All tests run in-memory with no external dependencies.
- **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` files a claim through the full flow (receipt reading, decision, database write) and confirms it is approved with AUTO-001.
- **Linter:** `uv run check.py` confirms the code meets style and type standards.
- **Regression:** `uv run pytest` runs all tests, including earlier modules', to ensure this change doesn't break existing features.
