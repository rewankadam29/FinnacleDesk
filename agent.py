"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of Content objects for Gemini
    session: ClientSession  # MCP session for tool calls
    asker_id: str  # who is asking (for tool call metadata)
    ai_calls: int  # counter for the 4-call limit
    steps: list  # the "What I did" lines
    tool_results: list  # for handler's citations
    reply: str  # the final text answer
    input_tokens: int  # summed from all AI calls
    output_tokens: int  # summed from all AI calls
    total_tokens: int  # summed from all AI calls
    tool_calls: list  # tool calls from the last model response


async def model_step(state: AgentState) -> AgentState:
    """Call the model and update state with its response."""
    # Get available tools from MCP
    tools = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Append the model's reply to the conversation (Gemini needs its own Content object back)
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add step for tracking
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate token usage
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # Store the reply text if present
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the router to check
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Call the tools the model requested and update state."""
    tool_calls = state["tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Track the call and result for tool_reply
        calls_and_results.append((call, result))
        
        # Add step for tracking
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Save result for handler's citations
        state["tool_results"].append({"name": call.name, "data": result})
    
    # Create the tool reply message for Gemini
    tool_reply_content = tool_reply(calls_and_results)
    state["conversation"].append(tool_reply_content)
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after a model step: tools, or end."""
    # Stop if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Stop if the model gave a text answer (no tool requests)
    if not state["tool_calls"]:
        return END
    
    # Otherwise, call the tools
    return "tools"


# Build the graph
graph_builder = StateGraph(AgentState)
graph_builder.add_node("model", model_step)
graph_builder.add_node("tools", tool_step)
graph_builder.set_entry_point("model")
graph_builder.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
graph_builder.add_edge("tools", "model")
agent_graph = graph_builder.compile()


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
    # Initialize the conversation with the user's message
    initial_conversation = [types.Content(role="user", parts=[types.Part(text=text)])]
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": initial_conversation,
        "session": session,
        "asker_id": asker_id,
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_calls": [],
    }
    
    # Run the graph
    final_state = await agent_graph.ainvoke(initial_state)
    
    # Return the result in the format handler expects
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
