# Requirements Verification Questions - Module 2

## Question 1: Handling rule text boundaries
When splitting the handbook into rules, a rule's text runs from the end of its heading to the start of the next heading. The handbook has two levels of headings:
- `##` for sections (like "Expense rules")
- `###` for rule IDs (like "### **FIN-001 Meals**")

Should the rule's text include any `##` section headings that appear between rules, or should it only capture content until the next `###` rule heading (or end of document)?

A. Include `##` headings in the rule's text  
B. Stop at any heading, treating `##` as a boundary  
C. Only stop at the next `###` rule heading or end of document  
D. Other (please describe)

**Recommended:** C - Only stop at the next `###` rule heading or end of document, so each rule gets its full text without section headings interrupting it.

[Answer]:C

---

## Question 2: Score calculation edge cases
The score is defined as `1 - cosine_distance`, kept between 0 and 1. ChromaDB can return negative distances in some edge cases (though rare with cosine metric). Should we:

A. Clamp negative distances to 0 before calculating score  
B. Clamp the final score to [0, 1] range after calculation  
C. Both: clamp distance to [0, ∞) and final score to [0, 1]  
D. Other (please describe)

**Recommended:** C - Clamp both, as it handles all edge cases: `max(0.0, min(1.0, 1 - distance))`.

[Answer]:C

---

## Question 3: Rule ID matching in found_rule_ids()
When scanning the reply for rule IDs, the RULE_ID pattern matches IDs like "FIN-001" or "AUTO-001". The reply might contain:
- Multiple mentions of the same ID
- IDs in different formats (with or without surrounding punctuation)

Should we:

A. Return each ID once, in the order it first appears  
B. Return IDs in the order they appear in the passages list  
C. Return IDs with duplicates if mentioned multiple times  
D. Other (please describe)

**Recommended:** A - Return each ID once, in the order it first appears in the reply, so the sources are shown in the order the AI mentioned them.

[Answer]:A

---

## Question 4: Empty search results
If the handbook index is empty or the search returns no results (edge case), should `search()`:

A. Return an empty list  
B. Raise an exception  
C. Return a default message  
D. Other (please describe)

**Recommended:** A - Return an empty list, so the handler can gracefully fall back to answering without handbook context.

[Answer]:A

---

## Question 5: Whitespace in rule text
When extracting a rule's text, should we:

A. Keep all whitespace exactly as it appears  
B. Strip leading and trailing whitespace only  
C. Normalize internal whitespace (multiple spaces/newlines to single)  
D. Other (please describe)

**Recommended:** B - Strip leading and trailing whitespace only, so the text is clean but preserves the handbook's formatting (lists, paragraphs).

[Answer]:B

---

## Question 6: Testing the live index
The module's success criteria include running `build_index.py` and `ask.py` commands. Should we:

A. Build the index once at the start and reuse it for all tests  
B. Rebuild the index before each success check  
C. Only build if the index doesn't exist  
D. Other (please describe)

**Recommended:** C - Only build if the index doesn't exist, since building takes time and the saved handbook doesn't change during the module.

[Answer]:C

---

## Assumptions

Based on the module prompt and existing code, I'm assuming:

1. **The saved handbook format is stable**: The `finance-policy.md` file uses `### **RULE-ID Title**` format consistently, and `clean_markdown()` already handles Google Docs artifacts.

2. **ChromaDB returns results in best-match order**: The collection's `query()` method returns results sorted by distance (closest first), so we don't need to re-sort them.

3. **The RULE_ID pattern is complete**: The given `RULE_ID_PATTERN` in `build_index.py` and `RULE_ID` in `handbook_search.py` correctly match all rule IDs in the handbook (capital letters, hyphen, three digits).

4. **One passage per rule**: Each rule becomes exactly one passage in the index, with no splitting of long rules or merging of short ones.

5. **The embedder and collection are given**: We only implement the parsing and search logic, not the embedding or storage mechanisms.

6. **found_rule_ids() is case-sensitive**: Rule IDs in the reply should match exactly (uppercase), as they're technical identifiers.

Please confirm your answers to the questions above, or let me know if any assumptions need adjustment.
