# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token counts and timing. The function must handle transient failures by retrying automatically, ensuring reliable service for FinnacleDesk users.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY")).models.generate_content()` with:
- `model=MODEL_NAME` (gemini-3.5-flash-lite)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, contents, and config are sent.

### FR2: Return answer text
Extract the response text from Gemini's response object. Return empty string "" if no text is present.

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's text response.

### FR3: Return real token counts
Read token counts from `response.usage_metadata` fields: `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. Return them in a dict as `input_tokens`, `output_tokens`, and `total_tokens`. Never estimate or invent these numbers - LangSmith uses them to calculate cost.

**Test:** `test_it_returns_the_real_token_counts` verifies all three counts match what Gemini returned.

### FR4: Retry on failure
If the API call fails for any reason (network error, service unavailable, etc.), retry automatically. Make at most 3 attempts total, waiting 1 second before the second attempt and 2 seconds before the third attempt. After 3 failures, raise `GeminiAPIError` with a short message.

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising GeminiAPIError.

### FR5: Report total duration
Measure and return the total time from function entry to exit in seconds, including all retry attempts and wait times. This shows the real user experience.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

## Guardrails

### G1: API key security
The API key must only be read from the GEMINI_API_KEY environment variable (loaded from .env by the existing `load_dotenv()` call). The key must never be printed to logs, written to files, or exposed in any way.

**How code enforces it:** Use `os.getenv("GEMINI_API_KEY")` only. No logging statements in `call_gemini()`. The finish checklist includes a grep command that searches staged files for API key patterns and must find nothing.

### G2: Preserve tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. It sends call metadata to LangSmith, including the token counts from the returned `usage_metadata` dict.

**How code enforces it:** Only modify the function body, never the decorator line.

### G3: No changes to locked files
The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) must not be modified. Only `gemini_client.py` changes.

**How code enforces it:** Execution plan and code generation plan specify only `gemini_client.py` as editable.

## Return Format
Return a dict with three keys:
```python
{
    "reply": str,  # Gemini's answer text, or "" if none
    "usage_metadata": {
        "input_tokens": int,
        "output_tokens": int, 
        "total_tokens": int
    },
    "duration": float  # Total seconds including retries
}
```

## Success Criteria
1. All tests in `tests/test_module1.py` pass (except the skipped live test)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with real token counts > 0
3. `uv run check.py` passes all checks, including the Gemini API test
