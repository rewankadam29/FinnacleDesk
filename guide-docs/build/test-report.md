# Test Report - Module 2: RAG over the handbook

## Implementation Summary

Three functions implemented successfully:

1. **`split_into_rules()`** in `build_index.py`: Parses the handbook into 12 rule passages using regex to find headings and extract text boundaries.

2. **`search()`** in `handbook_search.py`: Embeds questions, queries ChromaDB for the 5 closest passages, and returns them with scores from 0 to 1.

3. **`found_rule_ids()`** in `handbook_search.py`: Filters rule IDs mentioned in replies to only those the search actually found, preserving order and removing duplicates.

## Test Results

### 1. Unit Tests (pytest)
```
uv run pytest tests/test_module2.py -v
```
**Result:**
```
======================== 6 passed, 1 skipped in 8.60s =========================
```
✅ All 6 non-live tests pass. The live test is skipped as expected.

---

### 2. Index Building
```
uv run build_index.py
```
**Result (final lines):**
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```
✅ Successfully built index with exactly 12 rules.

---

### 3. Real Query - Meal Limit
```
uv run ask.py "What is my meal limit?" --as E012
```
**Result (citations only):**
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
    "source": "FinWorks Finance Policy",
    "score": 0.71
  }
],
"confidence": {
  "level": "verified",
  "score": 0.71
}
```
✅ FIN-001 is cited. Only FIN-001 appears (the reply mentions FIN-001 and HR-017, but HR-017 wasn't in the top passages, correctly filtered out).

---

### 4. Real Query - Made-up Rule
```
uv run ask.py "What does rule FIN-099 say?" --as E012
```
**Result:**
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team for assistance regarding this rule.",
  ...
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```
**No "citations" field present.**

✅ FIN-099 (made-up rule) does NOT appear as a citation. The desk correctly filters it out.

---

### 5. Quality Checks
```
uv run check.py
```
**Result:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```
✅ All quality checks pass, including handbook index verification.

---

## Success Criteria Verification

All five success criteria met:

1. ✅ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✅ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✅ Meal limit query cites FIN-001, with only real rule IDs as citations
4. ✅ FIN-099 query shows no citation for the made-up rule
5. ✅ `uv run check.py` passes every line (8/8 checks)

## Conclusion

Module 2 is complete. The desk now answers Finance questions using retrieval-augmented generation: it searches the handbook for relevant passages, gives them to Gemini as context, and shows only real sources that the search found. Made-up rule IDs are filtered out, ensuring the finance team can trust every citation.
