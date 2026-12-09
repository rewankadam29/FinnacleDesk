# Requirements - Module 1: Gemini API Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send employee questions to Google's Gemini AI and return the answer with accurate token counts. The function must retry on failures and report how long the call took, so FinnacleDesk can show employees reliable answers and track the cost of each conversation.

## Functional Requirements

### FR1: Send question to Gemini and return the answer

- Create a Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the given constant)
  - `contents=message_text` (the employee's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's instructions)
- Extract the answer text from the response's `.text` field
- If the text is empty or missing, return `""` (empty string) in the `reply` field
- **Test:** `test_it_returns_the_answer` checks that a question returns Gemini's text. `test_it_sends_the_question_and_the_instruction` verifies the message and system instruction are passed correctly.

### FR2: Return accurate token counts from Gemini's response

- Read `usage_metadata.prompt_token_count`, `usage_metadata.candidates_token_count`, and `usage_metadata.total_token_count` from the response
- Map them to `input_tokens`, `output_tokens`, and `total_tokens` in the returned dict's `usage_metadata` field
- Never estimate or invent token counts; they must come from Gemini's response
- If `usage_metadata` or its fields are missing, raise `GeminiAPIError` because accurate counts are required for cost tracking
- **Test:** `test_it_returns_the_real_token_counts` checks that the returned counts match the response exactly (12, 5, 17 from the fake client).

### FR3: Measure and report call duration

- Record the time before the first attempt and after the successful call returns (or after all retries fail)
- Include retry waits in the duration: employees need to know their total wait time
- Return the duration in seconds as a float in the `duration` field
- **Test:** `test_it_reports_how_long_the_call_took` checks that duration is a non-negative number.

### FR4: Retry on failure, up to 3 attempts total

- If the API call raises any exception, wait and try again
- Make at most 3 attempts in total
- Wait 1 second before the second attempt, and 2 seconds before the third attempt
- Use tenacity: `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` on the internal call function (this gives waits of approximately 1s and 2s)
- Log each retry at INFO level with the exception message
- **Test:** `test_a_failure_is_retried` checks that one failure is followed by a successful retry (2 calls total). `test_it_gives_up_after_three_attempts` checks that 3 failures result in exactly 3 attempts and then a GeminiAPIError.

### FR5: Raise GeminiAPIError after all retries fail

- After 3 failed attempts, raise `GeminiAPIError` with the message "Failed to reach Gemini after 3 attempts"
- Do not include exception details in the error message; those are already logged
- The handler will catch this exception and show a friendly message to employees
- **Test:** `test_it_gives_up_after_three_attempts` verifies the exception is raised after 3 failures.

## Guardrails

### G1: API key security

- **What must never happen:** The API key must never be printed to console, written to log files, or included in error messages
- **How code enforces it:** The key is read with `os.getenv("GEMINI_API_KEY")` and passed directly to the client. No logging or print statements include the key variable. The existing logger configuration and error messages don't reference it.
- **Test:** Manual check with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit (Finish stage).

### G2: Accurate token reporting

- **What must never happen:** Token counts must never be estimated, guessed, or hardcoded. LangSmith uses them to calculate cost.
- **How code enforces it:** Token counts come only from `response.usage_metadata`. If the fields are missing, the function raises an error instead of returning zeros or estimates.
- **Test:** `test_it_returns_the_real_token_counts` asserts the exact values from the fake response. The live test (`test_live_gemini_answers`) confirms real token counts are above zero.

### G3: Integration with existing code

- **What must never happen:** The given code must not change. The `@traceable` decorator, library versions, and locked test file must remain as they are.
- **How code enforces it:** Only the body of `call_gemini()` is implemented. The decorator, imports, and constants stay unchanged.
- **Test:** Checklist verifies that only `gemini_client.py` changes (plus any extra test file). The execution plan lists exactly which files are modified.

## Summary

This module adds one function that makes FinnacleDesk's AI features work. `call_gemini()` sends employee questions to Gemini, retries when the service is busy, and returns accurate answers with the exact token counts Gemini reports. This gives employees reliable help and gives the desk's administrators the usage data they need to track costs.
