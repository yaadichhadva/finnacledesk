# Module 3b Execution Plan

## Files to Change

### 1. `guard.py` (modify)
Implement `refusal_for(text, asker_id)` to detect and refuse messages asking about other employees' claims.

**What it does:**
- Uses regex pattern `r'\bE\d+\b'` (case-insensitive) to find all staff IDs in the message
- Compares each found ID with `asker_id` (case-insensitive)
- Returns `{"title": "...", "reason": "..."}` if any ID doesn't match the asker
- Returns `None` if no IDs found or all IDs are the asker's own

**Why this approach:**
Regex is fast (no database lookup needed), and the pattern matches the test cases exactly.

### 2. `agent.py` (modify)
Implement `answer(session, text, asker_id)` as a LangGraph StateGraph with model and tool nodes.

**What it does:**
- Defines a state TypedDict with messages, counters, reply, steps, tokens, and tool_results
- Creates three graph components:
  - `model_node`: calls the AI model, records the AI step, updates state
  - `tool_node`: calls requested tools in sequence, records tool steps, builds tool reply message
  - `should_continue`: routing function that checks if tools were requested AND ai_calls < 4
- Compiles the graph: START → model_node → (should_continue decides) → tool_node → model_node → END
- Returns the final state as a dict

**Why LangGraph:**
LangGraph manages the loop automatically. The routing function decides whether to continue or end based on the model's response and the call counter.

## Tests to Write

No new test files needed. The locked `tests/test_module3b.py` covers:
- Guard refuses other employee IDs
- Guard allows no ID or own ID
- Refused messages make no AI/tool calls
- Agent calls tools then answers
- Steps are in order
- Tokens are summed
- Agent stops at 4 calls
- Two messages work through the chat route

If I want to add extra tests (optional), I'll create `tests/test_module3b_extra.py`.

## What I Will NOT Do

Following the module scope and rules:
- Not adding conversation memory (that's in the full build)
- Not building a YAML allow-list for safe IDs to query
- Not adding questions back to the user
- Not changing any given files: `handler.py`, `mcp_runtime.py`, `model_tools.py`, `tests/test_module3b.py`
- Not modifying the pinned `langgraph==1.2.16` version

## Implementation Order

1. **guard.py first** - It's simpler and has no dependencies
2. **agent.py second** - Needs the full LangGraph setup

This order lets me test the guard independently before building the agent.

## Verification Steps

After implementing:
1. Run `uv run pytest tests/test_module3b.py` - all tests pass
2. Run the CLI test cases from success criteria
3. Run `uv run check.py` - all checks pass
4. Test through the actual chat route (POST /api/chat) with two messages in a row
