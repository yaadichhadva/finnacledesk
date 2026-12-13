# Module 3b Code Generation Plan

## Step 1: Implement guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define the regex pattern `r'\bE\d+\b'` with `re.IGNORECASE` flag to match staff IDs like E012, e012
- [x] In `refusal_for(text, asker_id)`:
  - [x] Use `re.findall()` to extract all staff IDs from the text
  - [x] Convert asker_id to uppercase for comparison
  - [x] Check if any found ID (uppercased) differs from the asker's ID
  - [x] If yes, return `{"title": "Access Denied", "reason": "You can only view your own expense claims."}` (or similar clear message)
  - [x] If no IDs found or all match asker, return `None`

**Why this approach:** Regex with word boundaries (`\b`) prevents matching partial strings like "E" in "THE". Case-insensitive matching handles e012 and E012 equally. No database lookup keeps it fast.

## Step 2: Implement agent.py - State definition
- [x] Import required modules: `TypedDict` from typing, `StateGraph`, `END` from langgraph.graph, `types` from google.genai
- [x] Import the helper functions from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` as a TypedDict with fields:
  - [x] `messages: list[types.Content]` - the conversation
  - [x] `ai_calls: int` - counter for AI calls made
  - [x] `reply: str` - the final text answer
  - [x] `steps: list[dict]` - ordered list of what happened
  - [x] `input_tokens: int` - summed input tokens
  - [x] `output_tokens: int` - summed output tokens
  - [x] `total_tokens: int` - summed total tokens
  - [x] `tool_results: list[dict]` - tools called and their data

**Why TypedDict:** Provides type hints for the state structure that LangGraph uses internally.

## Step 3: Implement agent.py - Model node
- [x] Define `async def model_node(state: AgentState) -> AgentState`:
  - [x] Get the tools list from the MCP session using `await list_tools(session)`
  - [x] Call the model with `await call_model(state["messages"], tools)`
  - [x] Increment `state["ai_calls"]` by 1
  - [x] Create an AI step with `ai_step(state["ai_calls"], result)` and append to `state["steps"]`
  - [x] Update token counters: add result's `usage_metadata` to state's token fields
  - [x] If the model returned text (final answer), set `state["reply"]` to that text
  - [x] Append the model's Content object to `state["messages"]`
  - [x] Return the updated state

**Why this structure:** Recording the step and updating counters immediately keeps everything in order. The model's Content must be appended unchanged (Gemini needs its thought signatures).

## Step 4: Implement agent.py - Tool node
- [x] Define `async def tool_node(state: AgentState) -> AgentState`:
  - [x] Get the last message from `state["messages"]` (the model's response)
  - [x] Extract `tool_calls` from that message's parts
  - [x] For each tool call:
    - [x] Record the start time
    - [x] Try calling the tool with `await call_tool(session, call.name, call.args, asker_id)`
    - [x] On success, store the result
    - [x] On exception, store the exception object (tool_reply handles errors)
    - [x] Calculate elapsed time
    - [x] Create a tool step with `tool_step(call.name, result_or_error, elapsed)` and append to `state["steps"]`
    - [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]` (only if not an error)
  - [x] Build the tool reply message with `tool_reply(calls_and_results)` where calls_and_results is a list of (call, result_or_error) tuples
  - [x] Append the tool reply Content to `state["messages"]`
  - [x] Return the updated state

**Why this structure:** Processing tools in order keeps steps chronological. Storing both successes and errors lets the model decide what to do next.

## Step 5: Implement agent.py - Routing function
- [x] Define `def should_continue(state: AgentState) -> str`:
  - [x] Get the last message's parts
  - [x] Check if any part has a `function_call` (the model asked for tools)
  - [x] If no function calls OR `state["ai_calls"] >= MAX_AI_CALLS`:
    - [x] Return `END` (stop the graph)
  - [x] Otherwise return `"tools"` (go to tool node)

**Why this logic:** The routing edge enforces the 4-call limit and ends when the model gives a final answer. LangGraph calls this function after the model node to decide where to go next.

## Step 6: Implement agent.py - Graph construction and execution
- [x] Define `async def answer(session: ClientSession, text: str, asker_id: str) -> dict`:
  - [x] Initialize the starting state with:
    - [x] `messages` containing one user message: `[types.Content(role="user", parts=[types.Part(text=text)])]`
    - [x] All counters and lists set to 0 or empty
  - [x] Create a `StateGraph(AgentState)`
  - [x] Add the model node: `graph.add_node("model", model_node)`
  - [x] Add the tool node: `graph.add_node("tools", tool_node)`
  - [x] Set entry point: `graph.set_entry_point("model")`
  - [x] Add conditional edge from model: `graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})`
  - [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
  - [x] Compile the graph: `app = graph.compile()`
  - [x] Run the graph: `final_state = await app.ainvoke(initial_state)`
  - [x] Return a dict with the required fields from final_state

**Why this structure:** LangGraph's StateGraph manages the loop. The conditional edge checks the routing function and directs flow. Nodes update state; edges don't.

## Step 7: Handle async context
- [x] Ensure `session` is accessible inside the node functions (closure or pass it differently)
- [x] Verify that `asker_id` is available in tool_node (closure or state field)

**Why this matters:** The nodes are defined inside `answer()` so they can access `session` and `asker_id` from the enclosing scope. Python closures handle this automatically.

## Verification Before Moving On
After implementing all steps:
- [x] Read the code once to check for typos, missing imports, or logic errors
- [x] Verify that state is only changed in nodes, never in `should_continue`
- [x] Confirm all test requirements are addressed by the implementation
