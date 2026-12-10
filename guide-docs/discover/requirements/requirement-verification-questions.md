# Module 4: Requirement Verification Questions

## Questions

### Q1: When a claim is exactly at the meal limit for the employee's grade, should it be approved or sent to manager review?

Options:
- A. Approved (at the limit passes) ✓ **Recommended**
- B. Manager review (only under the limit passes)
- C. Other (please describe)

**Why:** The test `test_exactly_at_the_meal_limit_passes` expects approval, treating the limit as "at or under" (inclusive).

[Answer]:A

---

### Q2: If a claim fails multiple rules (for example, a duplicate that is also past the deadline), which rule should be reported as `decided_by`?

Options:
- A. The first rule that fails in the order FIN-001, FIN-003, FIN-008 ✓ **Recommended**
- B. FIN-008 always wins (duplicates are most important)
- C. FIN-003 always wins (deadline is most important)
- D. Other (please describe)

**Why:** The test `test_a_duplicate_wins_over_the_deadline` expects `decided_by` to be "FIN-008" when both fail, suggesting we check duplicates last and they win over other failures.

[Answer]:A

---

### Q3: When comparing vendors for duplicates, should punctuation (commas, periods, apostrophes) be ignored, or treated as significant?

Options:
- A. Ignore all punctuation when normalising vendors ✓ **Recommended**
- B. Keep punctuation as-is (only ignore case and extra spaces)
- C. Other (please describe)

**Why:** The task says "without regard to capitals or extra spaces" but doesn't mention punctuation. Ignoring it makes matching more robust ("Joe's Cafe" equals "Joes Cafe").

[Answer]:A

---

### Q4: If `earlier_claims` is empty (this is the employee's first claim), should the function still build the duplicate-checking set?

Options:
- A. Yes, build an empty set (the code is simpler and consistent) ✓ **Recommended**
- B. No, skip building the set when earlier_claims is empty
- C. Other (please describe)

**Why:** Building an empty set costs almost nothing and keeps the logic uniform (every claim goes through the same three checks).

[Answer]:A

---

## Assumptions

1. **Date format in claims:** The `expense_date` field in claim and earlier_claims is always a string in YYYY-MM-DD format (ISO 8601), which can be parsed with `datetime.date.fromisoformat()`.

2. **Grade field:** The `grade` field is a string like "1", "2", "3", or "" (empty string) if unknown. It is never None.

3. **Amount field:** The `amount` field is a number (int or float), never a string.

4. **Rules structure:** The `rules` dict will always have both keys: `{"meal_limit": {...}, "max_age_days": 30}`. The `meal_limit` dict maps grade strings to rupee amounts.

5. **Check order and reporting:** All three checks are always recorded in the `checks` list (in order: FIN-001, FIN-003, FIN-008), even when the decision is already clear from an earlier check. This gives a complete audit trail.
