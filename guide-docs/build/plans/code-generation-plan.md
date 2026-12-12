# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Set up timing and create Gemini client
- [x] Import `time` module at function start
- [x] Record `start_time = time.time()` at the beginning of the function
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`

**Why:** We need to measure total duration from start to finish, including all retry attempts and waits. The client object gives us access to the `models.generate_content()` method.

### Step 2: Define retry-decorated helper function
- [x] Create inner helper function `_make_call()` that takes the client as parameter
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), reraise=True)`
- [x] For wait strategy, use a custom approach: attempt 1 → no wait, attempt 2 → wait 1s, attempt 3 → wait 2s
- [x] Inside helper, call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

**Why:** Tenacity's `@retry` decorator handles retry logic automatically. The helper function isolates the API call so retries work correctly. By setting `reraise=True`, the final exception propagates up if all attempts fail.

### Step 3: Execute the call with error handling
- [x] Wrap the helper call in try-except block
- [x] In try: call `response = _make_call(client)`
- [x] In except: catch all exceptions, raise `GeminiAPIError("Failed to connect to Gemini after 3 attempts")`

**Why:** If all 3 retry attempts fail, tenacity re-raises the last exception. We catch it and convert to `GeminiAPIError` as required by the interface.

### Step 4: Extract response text
- [x] Get text from response: `reply_text = getattr(response, "text", "")`
- [x] This safely returns "" if no text attribute exists

**Why:** Using `getattr` with a default handles missing text gracefully, as specified in the requirements.

### Step 5: Extract token counts
- [x] Access `response.usage_metadata` 
- [x] Read `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Map to dict: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`

**Why:** These are the real counts Gemini charges for. LangSmith reads them from our return dict to calculate cost. The field names need to match what handler.py and the tests expect.

### Step 6: Calculate duration and return
- [x] Calculate `duration = time.time() - start_time`
- [x] Return dict with three keys: `reply`, `usage_metadata`, `duration`

**Why:** Duration includes all retries and waits, showing real user experience. The return format matches what handler.py expects.

## Technical Notes

**Retry wait strategy:** Since you specified "1 second then 2 seconds" rather than exponential backoff, I'll use a custom wait function or chain fixed waits. Tenacity supports `wait_chain` or a custom `wait_base` to implement this exact sequence.

**Error handling:** We catch all exceptions during retries (as you confirmed in the requirements questions), then convert the final failure to `GeminiAPIError`. This makes the system resilient to various transient failures.

**Token count access:** The tests show that `usage_metadata` has these attributes directly (e.g., `usage_metadata.prompt_token_count`), not as dict keys. We'll access them as attributes.

## Verification After Implementation
- Run `uv run pytest tests/test_module1.py` to verify all 6 tests pass
- Verify test output shows retry behavior and token count handling work correctly
