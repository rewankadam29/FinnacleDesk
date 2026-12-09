# Requirements - Module 2: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of from Gemini's general knowledge. The desk must show only real sources that the search found, never made-up rule IDs.

## Functional Requirements

### FR1: Parse handbook into rules
**What:** Split the Finance handbook into 12 separate rules, one passage per rule.

**Detail:** Each rule has a heading like `### **FIN-001 Meals**`. The parser extracts:
- `rule_id`: "FIN-001" 
- `title`: "Meals"
- `text`: Everything from the end of this heading to the start of the next `###` rule heading (or end of document), with leading/trailing whitespace stripped
- `full_content`: The formatted string `"{rule_id} {title}\n\n{text}"` that gets embedded

**How tested:** `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules are found, and `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003".

---

### FR2: Search for relevant passages
**What:** Given a question, return the TOP_K (5) most relevant handbook passages.

**Detail:** 
- Embed the question as a vector using the same model as the handbook (Gemini embeddings, task type RETRIEVAL_QUERY)
- Query the ChromaDB collection using cosine distance
- Return passages sorted best-match first
- Each passage includes: `rule_id`, `title`, `text`, `source`, and `score` (1 - cosine_distance, clamped to [0, 1])

**How tested:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify correct ordering, scoring, and structure using a fake embedder and throwaway index.

---

### FR3: Filter rule IDs to real sources only
**What:** From the AI's reply, extract only the rule IDs that the search actually found.

**Detail:**
- Scan the reply text for all rule IDs matching the pattern `[A-Z]+-\d{3}` (e.g., FIN-001, AUTO-001)
- Keep only IDs that appear in the passages the search returned
- Return them in the order the reply first mentions them, with no duplicates
- If the reply mentions "FIN-099" but the search never found it, exclude it

**How tested:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` verify filtering using mock searches and replies.

---

## Guardrails

### G1: No secrets in code
**Risk:** API keys accidentally committed to git.

**Prevention:** 
- API keys stay in `.env` only
- Never print, log, or write keys to any file
- Pre-commit check searches staged files for Gemini key patterns

**How enforced:** The Finish checklist requires running the key-check command on staged files before commit.

---

### G2: Only implement what's given
**Risk:** Changing given code could break Module 1 or the test suite.

**Prevention:**
- Only edit the three specified functions: `split_into_rules()`, `search()`, `found_rule_ids()`
- Do not modify: download logic, embedding, ChromaDB storage, `handler.py`, `main.py`, or the locked test file
- Keep `chromadb` at version 1.5.9 as pinned

**How enforced:** Code review against the execution plan; tests verify existing functionality still works.

---

### G3: Scores must be valid
**Risk:** Invalid scores (negative, NaN, >1) breaking confidence calculations.

**Prevention:**
- Apply double clamping: `max(0.0, min(1.0, 1 - distance))`
- Handles edge cases like negative distances or calculation errors
- Returns scores always in [0, 1] range

**How enforced:** Test assertions check `0.0 <= score <= 1.0` for all passages.

---

### G4: Empty results must not crash
**Risk:** System failure if search returns no results.

**Prevention:**
- `search()` returns an empty list if no results (not an exception)
- Handler already checks `if passages:` before using search results
- Graceful fallback to answering without handbook context

**How enforced:** Code handles empty lists throughout the pipeline; existing handler logic tests this path.

---

## Summary

This module implements the retrieval part of RAG: parsing the handbook into searchable chunks, finding relevant passages by semantic similarity, and filtering AI-generated citations to only real sources. The three functions work together as a pipeline: parse → embed & search → filter citations. Success means the desk cites only rules the search found, with proper scoring and ordering.

**Word count:** ~290 words (excludes headers and test names)
