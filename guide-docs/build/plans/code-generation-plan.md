# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the internal retry-wrapped function
- [x] Define an inner function `_make_call()` that will be wrapped with tenacity's retry decorator
- [x] Add the `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] This gives waits of approximately 1 second before retry #2 and 2 seconds before retry #3

**Why an inner function:** Tenacity's retry decorator works best on a function it can call multiple times. By wrapping the actual API call in an inner function, the outer function can handle timing across all retries.

### Step 2: Implement the API call inside `_make_call()`
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Build the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object

**Why this structure:** The student's task rules specify exactly this call pattern. The client needs the API key from the environment, and the config holds the system instruction that tells Gemini how to behave.

### Step 3: Add timing measurement
- [x] Record the start time at the top of `call_gemini()`: `start_time = time.time()`
- [x] After the successful call (or after retries fail), calculate duration: `duration = time.time() - start_time`

**Why measure at the outer level:** The duration must include all retry attempts and their waits, so we measure from before the first attempt to after the final result.

### Step 4: Extract response data
- [x] Get the reply text: `reply = response.text if hasattr(response, "text") else ""`
- [x] Check for usage_metadata: if `response.usage_metadata` is missing, raise `GeminiAPIError("Missing token usage data")`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

**Why check for missing data:** The requirements say accurate token counts are essential for cost tracking. If Gemini doesn't provide them, we must fail visibly rather than guess.

### Step 5: Build and return the result dict
- [x] Create the usage_metadata dict: `{"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
- [x] Return: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

**Why this format:** The tests expect exactly these field names, and the `@traceable` decorator reads `usage_metadata` from the return value to send to LangSmith.

### Step 6: Add error handling for retry exhaustion
- [x] Wrap the call to `_make_call()` in a try-except that catches tenacity's `RetryError`
- [x] When all retries fail, log the error and raise `GeminiAPIError("Failed to reach Gemini after 3 attempts")`

**Why catch RetryError:** Tenacity raises this exception when it gives up after all attempts. We catch it to provide the specific error message the requirements define.

### Step 7: Add logging for retries
- [x] Log each retry attempt inside `_make_call()` before re-raising the exception
- [x] Use `logger.warning(f"Gemini call failed, retrying: {e}")` or similar

**Why log retries:** When debugging issues, knowing that retries happened (and what errors occurred) helps administrators understand if the problem is transient or persistent.

### Step 8: Verify the implementation
- [x] Check that the existing imports cover everything needed (they do: `time`, `genai`, `types`, `tenacity`, `os`)
- [x] Check that the `@traceable` decorator line is unchanged
- [x] Check that `MODEL_NAME` and `GeminiAPIError` are used correctly
- [x] Verify no API key is logged or printed

**Why verify:** Catching mistakes before running tests saves time and ensures the code follows all the guardrails.

## Code Structure Overview

```python
@traceable(...)  # existing, unchanged
def call_gemini(message_text: str, system_instruction: str) -> dict:
    start_time = time.time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
    def _make_call():
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)
        return response
    
    try:
        response = _make_call()
    except RetryError as e:
        logger.error(f"Gemini call failed after 3 attempts: {e}")
        raise GeminiAPIError("Failed to reach Gemini after 3 attempts")
    
    duration = time.time() - start_time
    
    # Extract text
    reply = response.text if hasattr(response, "text") else ""
    
    # Extract tokens
    if not hasattr(response, "usage_metadata"):
        raise GeminiAPIError("Missing token usage data")
    
    usage_metadata = {
        "input_tokens": response.usage_metadata.prompt_token_count,
        "output_tokens": response.usage_metadata.candidates_token_count,
        "total_tokens": response.usage_metadata.total_token_count
    }
    
    return {"reply": reply, "usage_metadata": usage_metadata, "duration": duration}
```

## Total Steps: 8

Each step builds on the previous one, moving from the retry structure through the API call, data extraction, and error handling. The implementation is about 35-40 lines inside the function body.
