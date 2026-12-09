# Execution Plan - Module 1

## Files to modify

### 1. `gemini_client.py` (modify)
- Fill the body of `call_gemini(message_text, system_instruction)`
- Keep all existing imports, constants (`MODEL_NAME`), the `GeminiAPIError` class, and the `@traceable` decorator exactly as they are
- Add the implementation inside the function body only

**Why this file:** This is the only file that needs changes. The function signature, decorator, and error class are already defined. I only need to write the logic inside `call_gemini()`.

## Tests to run

### 1. Unit tests: `uv run pytest tests/test_module1.py`
- Runs 7 tests with a fake Gemini client (no API key needed)
- Tests cover: returning the answer, real token counts, sending the question and instruction, reporting duration, retry on failure, giving up after 3 attempts
- The live test is skipped unless `RUN_LIVE=1`

**Expected result:** All tests pass. The summary line should show something like "7 passed, 1 skipped".

### 2. CLI test: `uv run ask.py "What is FinnacleDesk?" --as E012`
- Calls the real Gemini API with an actual question
- Prints JSON response with reply, steps, and usage

**Expected result:** A JSON response with a reply from Gemini and usage metadata showing real token counts (input_tokens, output_tokens, total_tokens all > 0).

### 3. Full system check: `uv run check.py`
- Runs 7 checks: .env settings, chat page, employees endpoint, chat endpoint, Gemini API call, LangSmith tracing, handler function

**Expected result:** All 7 checks print "PASS". The final summary says "7/7 checks passed".

### 4. Manual test: POST /api/chat route
- Start the server with `uv run uvicorn main:app`
- Send a POST request to `http://127.0.0.1:8000/api/chat` with test data
- Check that the response has reply, steps, and usage fields

**Expected result:** Response includes a reply from Gemini with token counts in the usage field.

## What I will not do

- **Not changing given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` folder, and `tests/test_module1.py` stay exactly as they are
- **Not changing the decorator:** The `@traceable` line above `call_gemini()` stays unchanged
- **Not changing library versions:** `pyproject.toml` dependencies remain at their current versions
- **Not adding extra features:** Only implementing what the requirements describe. No additional logging, metrics, or configuration options
- **Not creating extra tests:** The locked test file covers everything needed. I may add a separate test file if I want to verify something specific, but it's not required

## Work breakdown

This module has **one unit of work:**

**Unit 1: Implement `call_gemini()` function**
- Create the Gemini client with the API key from environment
- Build the generate_content call with model, contents, and system instruction config
- Add timing measurement (record start time, calculate duration at the end)
- Extract the response text and token counts from usage_metadata
- Handle missing text (return empty string) and missing usage_metadata (raise error)
- Wrap the API call in tenacity retry logic (3 attempts, exponential wait)
- Raise GeminiAPIError after all retries fail
- Return dict with reply, usage_metadata, and duration

**Estimated effort:** Small - approximately 30-40 lines of code in one function

## Summary

This is a focused module with a single deliverable: one function in one file. The existing tests define exactly what the function must do, so there's no ambiguity. The work is straightforward: set up the client, make the call, handle retries, extract the data, and return it in the expected format.
