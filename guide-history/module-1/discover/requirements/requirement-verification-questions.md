# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types

Should the retry logic catch and retry **all exceptions** from Gemini, or only specific error types (like network errors, rate limits, overload)?

A. Retry all exceptions (any error triggers a retry)  
B. Retry only specific network/rate-limit errors (503, connection errors)  
C. Retry RuntimeError and standard exceptions, but not client configuration errors  
D. Other (please describe)

**Recommended:** A - The tests use RuntimeError to simulate failures, and production errors vary. Catching all exceptions ensures the desk stays up when Gemini has issues.

[Answer]:A,Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 2: What to include in GeminiAPIError message

After 3 failed attempts, what information should the GeminiAPIError message contain?

A. Generic message only: "Failed to reach Gemini after 3 attempts"  
B. Include the last exception's message: "Failed after 3 attempts: [last error]"  
C. Include attempt count and last error type: "3 attempts failed, last: RuntimeError"  
D. Other (please describe)

**Recommended:** A - The handler turns this into a friendly message for employees. Including exception details risks leaking technical info, and the error is already logged.

[Answer]:A

---

## Question 3: Empty response text handling

If Gemini returns a response object but the text field is empty or missing, should `call_gemini()` return an empty string `""` or raise an error?

A. Return `""` (empty string) in the reply field  
B. Raise GeminiAPIError because a missing reply is a failure  
C. Return a default message like "(No response)"  
D. Other (please describe)

**Recommended:** A - The docstring says the reply is `""` if there is none. The desk can handle empty replies, and it's simpler than treating it as an error.

[Answer]:A

---

## Question 4: Duration measurement with retries

Should the `duration` field measure only the time of the final successful call, or the total time including all retry waits?

A. Total time including all retries and waits  
B. Only the time of the final successful API call  
C. Time of the last attempt, whether it succeeded or failed  
D. Other (please describe)

**Recommended:** A - The docstring says "the seconds the call took, including any retries." This is what matters to employees: how long they waited for an answer.

[Answer]:A

---

## Question 5: Token counts when response has no usage_metadata

If Gemini's response object is missing `usage_metadata` or its fields, should the function return zeros or raise an error?

A. Return zeros for missing token fields: `{"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}`  
B. Raise an error because accurate token counts are required  
C. Try to estimate token counts from text length  
D. Other (please describe)

**Recommended:** B - The module's goal is reliable token reporting for cost tracking. If Gemini doesn't report tokens, we can't guess them: raise an error so the problem is visible.

[Answer]:B

---

## Assumptions

1. **API key presence:** The `.env` file has `GEMINI_API_KEY` set. The function doesn't validate the key itself; a missing or wrong key will cause an exception that the retry logic catches.

2. **LangSmith integration:** The `@traceable` decorator works as given. I won't change it or the way it reads `usage_metadata` from the returned dict.

3. **Test compatibility:** The function must work with the fake client in tests (which returns a SimpleNamespace) and with the real Gemini client. Both have `usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count`.

4. **Logger usage:** I'll log retry attempts at INFO level and final failures at ERROR level, using the existing `logger` from the module. I won't log the API key.

5. **Timing precision:** I'll use Python's `time.time()` for duration measurement, with decimal seconds (float), and round it in the return value as needed for the tests.

6. **Model name:** I'll use the given `MODEL_NAME` constant (`gemini-3.5-flash-lite`) without verifying if it exists. If it's wrong, Gemini will return an error that the retry logic handles.
