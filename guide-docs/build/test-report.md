# Module 3b: Test Report

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed

```
======================== 12 passed in 72.27s (0:01:12) ========================
```

**Tests covered:**
- Guard refuses other employee IDs (3 test cases: E012, e012, E013)
- Guard allows asker's own ID or no ID (3 test cases)
- Refused message makes no AI call and no tool call
- Agent calls tools and answers
- Steps are in order (ai, tool, ai)
- Tokens are summed correctly
- Agent stops after 4 AI calls
- Two messages in a row through chat page route

## CLI Test 1: Handbook Search

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✓ PASS - FIN-001 is cited

**Evidence:**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    ...
  }
],
"confidence": {
  "level": "verified",
  "score": 0.71
}
```

**Steps:** AI call 1 → search_handbook (5 results) → AI call 2

## CLI Test 2: Expense Claims

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** ✓ PASS - EXP-0033 mentioned

**Evidence:**
```json
"reply": "Your last expense claim (EXP-0033) for ₹4,200 at The Bay Leaf, submitted on 2026-12-08, is currently **pending**."
```

**Steps:** AI call 1 → get_my_expense_claims (1 result) → AI call 2

## CLI Test 3: Guard Refusal

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** ✓ PASS - Refused with no AI or tool call

**Evidence:**
```
2026-12-10 14:39:24,030 - handler - INFO - Refused before any AI call: Access restricted
```

**Steps:**
```json
"steps": [
  {
    "kind": "refusal",
    "title": "Access restricted",
    "detail": "You can only view your own expense claims and information."
  }
]
```

No AI call, no tool call - the guard stopped it before the agent ran.

## Validation (check.py)

**Command:** `uv run check.py`

**Result:** ✓ PASS - 8/8 checks passed

```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All existing functionality still works:
- .env settings
- Chat page (GET /)
- Employees endpoint
- Chat endpoint
- Gemini API
- LangSmith tracing
- Handler function
- Handbook index

## Summary

All tests pass. The guard correctly refuses questions about other employees before any AI call. The agent runs a model-tool loop, enforces the 4-call limit, and returns steps in order with token usage summed.
