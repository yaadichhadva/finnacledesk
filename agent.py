"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    messages: list[types.Content]  # The conversation history
    ai_calls: int  # Number of AI calls made
    reply: str  # The final text answer
    steps: list[dict]  # Ordered list of what happened
    input_tokens: int  # Summed input tokens
    output_tokens: int  # Summed output tokens
    total_tokens: int  # Summed total tokens
    tool_results: list[dict]  # Tools called and their data


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the model node
    async def model_node(state: AgentState) -> AgentState:
        """Call the AI model and update state with the response."""
        # Get available tools from MCP server
        tools = await list_tools(session)
        
        # Call the model
        result = await call_model(state["messages"], tools)
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Record this AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # Update token counters
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # If the model gave a final text answer, save it
        if result["text"]:
            state["reply"] = result["text"]
        
        # Append the model's Content to the conversation (unchanged, with thought signatures)
        state["messages"].append(result["content"])
        
        return state
    
    # Define the tool node
    async def tool_node(state: AgentState) -> AgentState:
        """Call the requested tools and update state with results."""
        # Get the last message (the model's response with tool requests)
        last_message = state["messages"][-1]
        
        # Extract tool calls from the message
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        # Call each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start_time = time.time()
            try:
                # Call the tool through MCP
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                calls_and_results.append((call, result))
                
                # Record successful tool result
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as error:
                # Record the error (tool_reply handles this)
                calls_and_results.append((call, error))
            
            # Record the tool step
            elapsed = time.time() - start_time
            state["steps"].append(tool_step(call.name, calls_and_results[-1][1], elapsed))
        
        # Build the tool reply message for the model
        tool_reply_content = tool_reply(calls_and_results)
        state["messages"].append(tool_reply_content)
        
        return state
    
    # Define the routing function
    def should_continue(state: AgentState) -> str:
        """Decide whether to continue to tools or end the graph."""
        # Check if we've hit the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_message = state["messages"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Add edges
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )
    graph.add_edge("tools", "model")
    
    # Compile the graph
    app = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "messages": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "reply": "",
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
