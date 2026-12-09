# Execution Plan - Module 2: RAG over the handbook

## Files to modify

### 1. `build_index.py` - `split_into_rules()` function
**Current state:** Raises `NotImplementedError`

**Changes:**
- Use the given `RULE_ID_PATTERN` to find all rule headings in the cleaned text
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, capture text from after its heading to before the next heading
- Strip leading/trailing whitespace from text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this order:** This must work first, since `build_index.py` needs it to create the embeddings and ChromaDB collection that `search()` will query.

---

### 2. `handbook_search.py` - `search()` function
**Current state:** Raises `NotImplementedError`

**Changes:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the ChromaDB collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from the query response (ids, distances, metadatas)
- For each result, calculate score as `max(0.0, min(1.0, 1 - distance))`
- Build result dicts with: `rule_id`, `title`, `text`, `source` (from metadata), and `score`
- Return the list (already in best-first order from ChromaDB)

**Why this order:** Comes second because it depends on the index being built correctly by step 1.

---

### 3. `handbook_search.py` - `found_rule_ids()` function
**Current state:** Raises `NotImplementedError`

**Changes:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs from the passages list for fast lookup
- Filter the found IDs to keep only those in the passages set
- Remove duplicates while preserving order (using a seen set)
- Return the filtered list

**Why this order:** Comes last because it's independent of the other two and can be tested with mock data.

---

## Tests to write

**Using existing tests only:** The locked `tests/test_module2.py` already covers all three functions comprehensively:
- `test_the_handbook_splits_into_its_12_rules()` - parsing count and format
- `test_each_rule_has_its_id_title_and_text()` - parsing correctness and boundaries
- `test_the_closest_rule_comes_first()` - search ordering and scoring
- `test_passages_are_best_first_with_all_their_fields()` - search structure
- `test_only_rule_ids_the_search_found_are_kept()` - filtering logic
- `test_a_made_up_rule_is_never_shown_as_a_source()` - end-to-end with handler

**No additional tests needed** unless debugging reveals edge cases.

---

## What will NOT be done

- **No changes to given code:** `build_index.py` download/embedding/storage logic, `handbook_search.py` helpers (`open_collection`, `embed_question`), `handler.py`, `main.py`, `ui/`, locked test file
- **No new dependencies:** Keep `chromadb==1.5.9` and all pinned versions
- **No optimization:** No caching, batch processing, or performance tuning beyond the basic implementation
- **No UI changes:** The chat page already displays citations; no frontend work needed
- **No additional features:** No synonym handling, no fuzzy matching, no query expansion (suggest at Finish if useful)

---

## Build and verification steps

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run `uv run pytest tests/test_module2.py` (live test skipped)
5. Build the index: `uv run build_index.py` (should show "Rules indexed: 12")
6. Test meal question: `uv run ask.py "What is my meal limit?" --as E012` (should cite FIN-001)
7. Test made-up rule: `uv run ask.py "What does rule FIN-099 say?" --as E012` (should show no citation)
8. Run quality checks: `uv run check.py` (all PASS)

---

## Summary

Three functions in two files, tested with the existing locked test suite. The work is one unit: parsing enables indexing, which enables searching, which enables citation filtering. All changes are isolated to the specified functions with no impact on existing Module 1 functionality.
