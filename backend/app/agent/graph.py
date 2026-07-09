"""
LangGraph state graph for the HCP Interaction Agent.

Flow:
    entry -> router (LLM classifies intent) -> one of 5 tool nodes -> responder -> END

The router node uses the fast Groq model (gemma2-9b-it) to decide which of
the 5 tools should handle the rep's message. Each tool node executes the
corresponding tool from tools.py and stores structured output in state.
The responder node turns that structured output into a natural language
chat reply for the frontend.
"""

from typing import TypedDict, Optional, List, Any
import json

from langgraph.graph import StateGraph, END

from app.agent.llm import fast_llm
from app.agent.tools import (
    log_interaction_tool,
    edit_interaction_tool,
    hcp_lookup_tool,
    schedule_follow_up_tool,
    interaction_insights_tool,
)


class AgentState(TypedDict, total=False):
    message: str
    rep_id: Optional[str]
    history: List[dict]
    intent: str
    tool_output: dict
    reply: str


ROUTER_PROMPT = """You are the routing brain of a pharma CRM chat assistant.
Classify the rep's message into exactly one intent:

- "log_interaction": rep is describing a new meeting/call/email with an HCP
- "edit_interaction": rep wants to change/correct a previously logged interaction
- "hcp_lookup": rep is asking about an HCP's profile or past visit history
- "schedule_follow_up": rep is asking to set a reminder / follow-up task
- "interaction_insights": rep wants a summary/briefing before meeting an HCP again

Return STRICT JSON only: {"intent": "<one of the above>"}
"""


def router_node(state: AgentState) -> AgentState:
    resp = fast_llm.invoke([("system", ROUTER_PROMPT), ("human", state["message"])])
    text = resp.content.strip().strip("`")
    try:
        intent = json.loads(text).get("intent", "log_interaction")
    except json.JSONDecodeError:
        intent = "log_interaction"
    return {**state, "intent": intent}


def log_interaction_node(state: AgentState) -> AgentState:
    result = log_interaction_tool.invoke(
        {"raw_text": state["message"], "rep_id": state.get("rep_id")}
    )
    return {**state, "tool_output": result}


def edit_interaction_node(state: AgentState) -> AgentState:
    # Expect the frontend to pass the target interaction_id inside the message
    # context (e.g. "INTERACTION_ID:<id> change sentiment to negative") OR the
    # most recent interaction is used as a fallback by the caller.
    interaction_id = state.get("interaction_id_context", "")
    result = edit_interaction_tool.invoke(
        {"interaction_id": interaction_id, "instruction": state["message"]}
    )
    return {**state, "tool_output": result}


def hcp_lookup_node(state: AgentState) -> AgentState:
    result = hcp_lookup_tool.invoke({"name_hint": state["message"]})
    return {**state, "tool_output": result}


def follow_up_node(state: AgentState) -> AgentState:
    result = schedule_follow_up_tool.invoke(
        {"description": state["message"], "date_hint": state["message"]}
    )
    return {**state, "tool_output": result}


def insights_node(state: AgentState) -> AgentState:
    result = interaction_insights_tool.invoke({"name_hint": state["message"]})
    return {**state, "tool_output": result}


def responder_node(state: AgentState) -> AgentState:
    tool_output = state.get("tool_output", {})
    intent = state.get("intent", "")

    if "error" in tool_output:
        reply = f"I couldn't complete that: {tool_output['error']}"
    elif intent == "log_interaction":
        reply = (
            f"Logged a {tool_output.get('interaction_type')} with "
            f"{tool_output.get('hcp_name')}. Sentiment: {tool_output.get('sentiment')}, "
            f"products discussed: {', '.join(tool_output.get('products_discussed', [])) or 'none'}. "
            f"Please review the details below before confirming."
        )
    elif intent == "edit_interaction":
        reply = (
            f"Updated '{tool_output.get('field_changed')}' to "
            f"'{tool_output.get('new_value')}' on interaction {tool_output.get('interaction_id')}."
        )
    elif intent == "hcp_lookup":
        hcp = tool_output.get("hcp", {})
        reply = f"Here's what I found for {hcp.get('name', 'that HCP')}."
    elif intent == "schedule_follow_up":
        reply = (
            f"Follow-up scheduled for {tool_output.get('due_date')}: "
            f"{tool_output.get('description')}"
        )
    elif intent == "interaction_insights":
        reply = tool_output.get("briefing", "No briefing available.")
    else:
        reply = "I processed your request."

    return {**state, "reply": reply}


def route_decision(state: AgentState) -> str:
    return state.get("intent", "log_interaction")


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("router", router_node)
    graph.add_node("log_interaction", log_interaction_node)
    graph.add_node("edit_interaction", edit_interaction_node)
    graph.add_node("hcp_lookup", hcp_lookup_node)
    graph.add_node("schedule_follow_up", follow_up_node)
    graph.add_node("interaction_insights", insights_node)
    graph.add_node("responder", responder_node)

    graph.set_entry_point("router")

    graph.add_conditional_edges(
        "router",
        route_decision,
        {
            "log_interaction": "log_interaction",
            "edit_interaction": "edit_interaction",
            "hcp_lookup": "hcp_lookup",
            "schedule_follow_up": "schedule_follow_up",
            "interaction_insights": "interaction_insights",
        },
    )

    for node in [
        "log_interaction",
        "edit_interaction",
        "hcp_lookup",
        "schedule_follow_up",
        "interaction_insights",
    ]:
        graph.add_edge(node, "responder")

    graph.add_edge("responder", END)

    return graph.compile()


agent_graph = build_graph()


def run_agent(message: str, rep_id: Optional[str] = None, interaction_id_context: str = "") -> AgentState:
    initial_state: AgentState = {
        "message": message,
        "rep_id": rep_id,
        "interaction_id_context": interaction_id_context,
    }
    return agent_graph.invoke(initial_state)
