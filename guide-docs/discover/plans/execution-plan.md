# Execution Plan - Module 1

## Files to Change
1. **gemini_client.py** - Fill in the body of `call_gemini()` function (lines inside the function, everything after the docstring)

## Files Not Changed
- `handler.py`, `main.py`, `ask.py`, `check.py` - Given files that already work
- `ui/` directory - Chat page interface (given)
- `tests/test_module1.py` - Locked test file
- `pyproject.toml` - Library versions stay as specified
- `.env` - API keys remain in environment file

## Implementation Approach

The `call_gemini()` function will follow this structure:
1. Record the start time for duration measurement
2. Create the Gemini client with the API key from environment
3. Use a helper function decorated with `@retry` to make the actual API call with retry logic
4. Extract the response text (or "" if missing)
5. Extract token counts from `usage_metadata`
6. Calculate total duration
7. Return the dict with reply, usage_metadata, and duration

The retry logic will use tenacity's decorators:
- `@retry(stop=stop_after_attempt(3), wait=wait_fixed(1) | wait_fixed(2))` to make 3 attempts with 1s then 2s waits
- If all retries fail, we'll catch the final exception and raise `GeminiAPIError`

## Tests to Run
1. `uv run pytest tests/test_module1.py` - All 6 non-live tests must pass:
   - `test_it_returns_the_answer` - Checks reply text extraction
   - `test_it_returns_the_real_token_counts` - Verifies token count mapping
   - `test_it_sends_the_question_and_the_instruction` - Confirms API call parameters
   - `test_it_reports_how_long_the_call_took` - Checks duration is numeric
   - `test_a_failure_is_retried` - Verifies retry on failure
   - `test_it_gives_up_after_three_attempts` - Confirms 3-attempt limit

2. `uv run ask.py "What is FinnacleDesk?" --as E012` - Live test with real Gemini API

3. `uv run check.py` - Full system validation (7 checks)

## What We Will Not Do
- Change any given/locked files
- Add extra error handling beyond what's required (trust Gemini's response structure)
- Add logging statements (handler.py already logs, @traceable records to LangSmith)
- Validate API key before calling (let errors surface naturally)
- Change the `@traceable` decorator or its parameters
- Add extra features like caching, rate limiting, or conversation history (Module 1 scope only)
