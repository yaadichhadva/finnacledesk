# Requirements Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
When detecting staff IDs to block queries about other employees, should the guard only match the exact pattern `E` followed by digits (e.g., E012, e012), or should it also catch variations like "employee 012" or "staff member E012"?

**Options:**
A. Match only the exact pattern `E\d+` (case-insensitive), e.g., E012, e012  
B. Also match patterns like "employee 012", "staff 012", "emp 012"  
C. Also match if someone writes "employee ID E012" or similar contextual phrases  
D. Other (please describe)

**Recommended:** A - The test cases show only the exact E-digit pattern (E012, e012, E013), and keeping the pattern simple reduces false positives.

[Answer]: A - The test cases show only the exact E-digit pattern (E012, e012, E013), and keeping the pattern simple reduces false positives.

## Question 2: Partial ID matches
If someone types "Show me E01" or "What about E1234567?", should these be treated as staff ID references even though they might not match real employee IDs in the system?

**Options:**
A. Refuse any `E\d+` pattern regardless of whether it matches a real employee ID  
B. Only refuse if the ID exists in employees.csv  
C. Require at least 3 digits after the E (E012, E017, etc.)  
D. Other (please describe)

**Recommended:** A - The guard runs before any AI call, so it should be fast and not need to check the CSV. The test shows "E012" and "E013" which suggests any E-digit pattern should be caught.

[Answer]: A - The guard runs before any AI call, so it should be fast and not need to check the CSV. The test shows "E012" and "E013" which suggests any E-digit pattern should be caught.

## Question 3: Multiple IDs in one message
If someone asks "Compare E012's claims with E017's claims" and E017 is the asker, should this be:

**Options:**
A. Refused because it mentions E012 (another employee)  
B. Allowed because it also mentions the asker's own ID  
C. Refused only if ALL mentioned IDs are other employees  
D. Other (please describe)

**Recommended:** A - Any mention of another employee's ID should be refused to maintain privacy, even if the asker's own ID is also mentioned.

[Answer]: A- Refuse it if any staff ID in the message is not the asker's own

## Question 4: Agent loop termination
When the agent reaches 4 AI calls, should it:

**Options:**
A. Stop immediately and return whatever reply exists so far (may be empty)  
B. Stop and return a default message like "I couldn't complete this request"  
C. Let the 4th call complete normally, returning its reply if it's a final answer  
D. Other (please describe)

**Recommended:** C - The test checks `model.calls <= 4` and expects the agent to work normally up to the limit. The 4th call should complete; we just don't make a 5th.

[Answer]: Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

## Question 5: Tool call errors
If a tool call fails (e.g., the MCP server returns an error), should the agent:

**Options:**
A. Pass the error back to the model so it can try a different approach  
B. Stop immediately and return an error to the user  
C. Retry the same tool call once  
D. Other (please describe)

**Recommended:** A - The model should see tool errors and decide whether to try something else or tell the user it couldn't answer. The test shows tool results being passed back to Gemini.

[Answer]: Tell the model. The given tool_reply() and tool_step() already handle a failed tool

## Question 6: State graph structure
For the LangGraph StateGraph, should the state dict include:

**Options:**
A. Only what I need: messages (conversation), ai_calls counter, reply, steps, tokens, tool_results  
B. Add fields for future features like conversation memory or confidence scoring  
C. Keep it minimal with just messages and counters, computing reply/steps at the end  
D. Other (please describe)

**Recommended:** A - The return dict shows exactly what fields are needed. Building in fields for future features violates the "keep to the module's scope" rule.

[Answer]: A - The return dict shows exactly what fields are needed. Building in fields for future features violates the "keep to the module's scope" rule.

---

## Assumptions

Based on my reading of the code and tests, I'm assuming:

1. **The conversation format:** Gemini uses `types.Content` objects with role and parts. The agent starts with one user message and appends model responses and tool results.

2. **Step ordering:** Steps must be recorded as they happen (AI call, then tool calls, then next AI call), not reordered at the end.

3. **Token accounting:** I'll sum `input_tokens`, `output_tokens`, and `total_tokens` from each AI call's `usage_metadata`.

4. **Tool results structure:** Each tool result is `{"name": tool_name, "data": result}` where `result` is what the MCP tool returned (e.g., a list of claims).

5. **The 4-call limit is total AI calls for one message,** not 4 iterations of the model→tool loop. Each time `call_model()` is called counts as one.

6. **LangGraph version 1.2.16 is correct** (I won't second-guess the pinned version without checking PyPI first).

Please confirm these assumptions or correct any that are wrong.
