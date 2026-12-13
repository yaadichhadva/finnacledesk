# Module 3b Requirements: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses tools to answer questions, with two code-enforced guardrails: privacy protection (refusing questions about other employees' data) and cost control (limiting AI calls per message).

## Functional Requirements

### FR1: Privacy Guard
The `guard.refusal_for(text, asker_id)` function detects and refuses messages that ask about another employee's claims.

**Behavior:**
- Use regex to find staff IDs in the format `E` followed by digits (case-insensitive): `E012`, `e012`, `E013`, etc.
- If any staff ID in the message differs from the asker's own ID, return `{"title": "...", "reason": "..."}` with a clear privacy message.
- If the message contains no staff IDs, or only the asker's own ID, return `None` to allow it through.
- The guard runs before any AI call or tool call, so a refused message never reaches the model.

**Test:** 
- `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal dict.
- `guard.refusal_for("What is my last claim?", "E017")` returns `None`.
- The handler test confirms no AI call or tool call happens for a refused message.

### FR2: AI Agent with Tool Loop
The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph that loops between asking the AI model and calling tools until the model provides a final answer.

**Behavior:**
- Start with the user's message as a `types.Content` object.
- **Model step:** Call the AI model with the conversation and available tools. If it asks for tools, record the AI step and route to the tool step. If it gives a final answer, record the AI step and end.
- **Tool step:** Call each requested tool through the MCP server, passing `asker_id` in metadata. Record each tool step. Build a tool reply message for the model and route back to the model step.
- **Routing edge:** After the model step, go to tools if the model asked for them AND fewer than 4 AI calls have been made. Otherwise, end the graph.
- Return the reply, steps (in order), token usage, and tool results.

**Test:**
- An agent run with one tool call makes 2 AI calls and returns the model's final answer.
- Steps appear in order: AI, tool, AI.
- Tokens are summed across all AI calls.

### FR3: Cost Control Guardrail
The agent stops after 4 AI calls for one message, preventing a confused model from looping indefinitely.

**Behavior:**
- Count each call to `call_model()` in the state.
- After the 4th AI call completes, the routing edge ends the graph instead of routing back to the model, even if the model asked for more tools.
- The returned reply may be empty if the model never gave a final answer; `handler.py` will replace it with "Please contact the Finance team."

**Test:**
- With a fake model that asks for tools 100 times, the agent stops at exactly 4 AI calls.

### FR4: Error Handling
If a tool call fails, the agent passes the error to the model so it can decide whether to try a different tool or tell the user it couldn't answer.

**Behavior:**
- Catch tool call exceptions and record them in the tool step.
- Use `tool_reply()` to pass errors back to the model (it already handles this).
- The model sees the error in the next turn and can respond appropriately.

**Test:**
- Implicit in the existing `model_tools.py` design: `tool_reply()` accepts `(tool_call, result_or_error)` tuples.

## Non-Functional Requirements

### NFR1: Integration with Existing Code
- Use the given helper functions: `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()`, `tool_step()`.
- Do not modify `handler.py`, `mcp_runtime.py`, `model_tools.py`, or the locked test file.
- Do not open MCP connections directly; `mcp_runtime.run_with_mcp()` handles that.

### NFR2: State Management
- State changes happen only inside LangGraph nodes (steps), never in edges.
- The state dict includes: `messages` (conversation), `ai_calls` (counter), `reply` (final text), `steps` (ordered list), `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

### NFR3: Library Versions
- Use LangGraph 1.2.16 as pinned in `pyproject.toml`.
- Use Google GenAI's `types.Content` and `types.Part` for messages.

## Guardrails (Code-Enforced)

### G1: Privacy Protection
Any message mentioning another employee's staff ID is refused in `guard.refusal_for()` before it reaches the AI model or any tool. This cannot be bypassed by prompt engineering.

**How it's enforced:** Regex check in guard.py runs before `agent.answer()` is called.

### G2: Cost Control
The agent makes at most 4 AI calls per message, stopping after the 4th call regardless of whether the model wants to continue.

**How it's enforced:** The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and ends the graph instead of routing back to the model.

## Out of Scope
The following are explicitly not part of this module (they're in the full build):
- Conversation memory across multiple messages
- Asking clarifying questions back to the user
- A YAML allow-list of safe staff IDs to query
- Confidence scoring or citation improvements beyond Module 2

## Success Criteria
1. `uv run pytest tests/test_module3b.py` passes (all 8 tests).
2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.
3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.
4. `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI or tool call.
5. `uv run check.py` passes all checks.
