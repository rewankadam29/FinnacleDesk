# Code Generation Plan - Module 2: RAG over the handbook

## Step 1: Implement split_into_rules() in build_index.py
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- [x] For each match, extract `rule_id` from group(1) and `title` from group(2)
- [x] Calculate text boundaries: start = end of current match, end = start of next match (or end of text)
- [x] Extract and strip the text slice for each rule
- [x] Build the `full_content` string as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with all four keys: rule_id, title, text, full_content

## Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the ChromaDB collection
- [x] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Handle the query response structure (extract ids, distances, metadatas from nested lists)
- [x] For each result, calculate score using `max(0.0, min(1.0, 1 - distance))`
- [x] Build passage dicts with rule_id, title, text, source (from metadata), and score
- [x] Return the list of passages

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Create a set of rule IDs from the passages list: `{p["rule_id"] for p in passages}`
- [x] Filter found IDs to keep only those present in the passages set
- [x] Remove duplicates while preserving order (iterate and track seen IDs)
- [x] Return the deduplicated, ordered list

## Step 4: Run pytest on module 2 tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all non-live tests pass
- [x] Fix any failures before proceeding

## Step 5: Build the handbook index
- [x] Check if `chroma_data/` already exists (skip rebuild if present per requirements)
- [x] If needed, run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"

## Step 6: Test with real queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rule IDs mentioned in the reply appear as citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (made-up rule filtered out)

## Step 7: Run quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass

## Step 8: Write test report
- [x] Document test results with actual output quotes
- [x] Confirm all success criteria met
- [x] Update audit.md with completion entry
