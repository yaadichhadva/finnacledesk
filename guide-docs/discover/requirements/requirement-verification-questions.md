# Requirements Verification Questions - Module 1

## Question 1: Response text handling
When Gemini returns a response, should we handle cases where the response has no text (empty string)?

A. Return empty string "" as specified in the docstring  
B. Raise an error if text is missing  
C. Return a default message like "No response"  
D. Other (please describe)

**Recommended:** A - The docstring already specifies returning "" if there's no text, and handler.py can deal with empty replies appropriately.

[Answer]: A - Return the empty string as it is

---

## Question 2: Retry behavior
Should the retry logic catch all exceptions, or only specific ones (like network errors, 503 service unavailable)?

A. Retry on any exception  
B. Only retry on specific network/availability errors (ResourceExhausted, ServiceUnavailable, etc.)  
C. Only retry on exceptions with specific status codes  
D. Other (please describe)

**Recommended:** A - The tests show `RuntimeError` being retried, and real-world transient failures can come in many forms. Catching all exceptions during the 3 attempts makes the system more resilient, then we raise `GeminiAPIError` after exhausting retries.

[Answer]:Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

---

## Question 3: Duration measurement
Should the duration include the time spent waiting between retries, or only the actual API call time?

A. Include retry wait times (total wall-clock time from start to finish)  
B. Only measure actual API request duration  
C. Report both separately  
D. Other (please describe)

**Recommended:** A - The docstring says "the seconds the call took, including any retries," so we measure total time from function entry to exit. This shows the real user experience.

[Answer]:
Yes: the total time, including the retries and waits, as the docstring says.
---

## Question 4: Token count validation
Should we validate that token counts are present and non-negative before returning them?

A. Trust the response and return whatever Gemini provides  
B. Validate counts exist and are >= 0, raise error if invalid  
C. Default missing counts to 0  
D. Other (please describe)

**Recommended:** A - If Gemini sends invalid metadata, that's unusual and should surface as an error naturally when we try to access the fields. The tests expect the real values from `usage_metadata`.

[Answer]: If Gemini sends invalid metadata, that's unusual and should surface as an error naturally when we try to access the fields. The tests expect the real values from `usage_metadata`

---

## Question 5: Logging
Should we log retry attempts and failures before raising the final GeminiAPIError?

A. Log each retry attempt with logger.warning or logger.info  
B. Only log the final failure before raising GeminiAPIError  
C. No logging - let the caller handle it  
D. Other (please describe)

**Recommended:** C - The existing logger is set up in gemini_client.py, but handler.py already logs errors. Keep the client focused on its job. The `@traceable` decorator will record the call in LangSmith.

[Answer]: No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

---

## Assumptions

1. **Tenacity decorator placement:** We'll use tenacity's `@retry` decorator on a helper function that makes the actual API call, since the outer `call_gemini()` needs to track total duration including retries.

2. **Error message format:** The `GeminiAPIError` message will be short and user-facing since handler.py shows it in the error response (though it wraps it in a friendly message).

3. **API key validation:** We won't check if the API key exists before calling - if it's missing, the error will surface naturally and get caught by the retry/error handling.

4. **Response structure:** We trust that when Gemini succeeds, it provides `text` attribute and `usage_metadata` with the three token count fields the tests expect.
