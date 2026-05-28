from typing import Dict, Any, List
from langgraph.graph import StateGraph, MessagesState
from langchain_core.messages import HumanMessage, AIMessage
from langgraph_agents.llm_client import nim_client
from langgraph_agents.prompts.agent_prompts import (
    SUPERVISOR_PROMPT, INVOICE_AGENT_PROMPT, EXPENSE_AGENT_PROMPT,
    PAYROLL_AGENT_PROMPT, TAX_AGENT_PROMPT, SYSTEM_PROMPT,
)
from langgraph_agents.memory.chroma_memory import ConversationMemory
from langgraph_agents.tools.agent_tools import tools
from langchain.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain.tools import tool

memory = ConversationMemory()


def supervisor_node(state: Dict[str, Any]) -> Dict[str, Any]:
    query = state.get("query", "")
    context = state.get("context", {})
    user_id = state.get("user_id", "")
    history = state.get("messages", [])

    relevant_memory = memory.search_relevant(user_id, query)
    history_text = "\n".join([f"{m.get('role', 'user')}: {m.get('content', '')}" for m in history[-5:]])

    prompt = SUPERVISOR_PROMPT.format(
        query=query,
        context=str(context),
        history=history_text,
    )

    response = nim_client.invoke([
        {"role": "system", "content": prompt},
        {"role": "user", "content": f"User query: {query}\n\nRelevant past context: {relevant_memory}"},
    ])

    selected_agent = None
    if "invoice_agent" in response.lower():
        selected_agent = "invoice_agent"
    elif "expense_agent" in response.lower():
        selected_agent = "expense_agent"
    elif "payroll_agent" in response.lower():
        selected_agent = "payroll_agent"
    elif "tax_agent" in response.lower():
        selected_agent = "tax_agent"

    state["selected_agent"] = selected_agent
    state["conversation_summary"] = response
    return state


def invoice_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    query = state.get("query", "")
    context = state.get("context", {})
    user_id = state.get("user_id", "")

    tool_results = []
    if "summary" in query.lower() or "pending" in query.lower() or "overview" in query.lower():
        for t in tools:
            if t.name == "get_invoice_summary":
                tool_results.append(t.invoke({"user_id": user_id}))
            elif t.name == "get_pending_invoices":
                tool_results.append(t.invoke({"user_id": user_id}))

    prompt = INVOICE_AGENT_PROMPT.format(query=query, context=str(context))
    messages = [{"role": "system", "content": prompt}]
    if tool_results:
        messages.append({"role": "system", "content": f"Tool results:\n{chr(10).join(tool_results)}"})
    messages.append({"role": "user", "content": query})

    response = nim_client.invoke(messages)
    memory.add_message(state.get("conversation_id", "default"), "agent", response)
    state["agent_responses"] = state.get("agent_responses", {})
    state["agent_responses"]["invoice_agent"] = response
    state["final_response"] = response
    return state


def expense_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    query = state.get("query", "")
    context = state.get("context", {})
    user_id = state.get("user_id", "")

    tool_results = []
    if any(w in query.lower() for w in ["summary", "spending", "total", "analytics"]):
        for t in tools:
            if t.name == "get_expense_summary":
                tool_results.append(t.invoke({"user_id": user_id}))

    prompt = EXPENSE_AGENT_PROMPT.format(query=query, context=str(context))
    messages = [{"role": "system", "content": prompt}]
    if tool_results:
        messages.append({"role": "system", "content": f"Tool results:\n{chr(10).join(tool_results)}"})
    messages.append({"role": "user", "content": query})

    response = nim_client.invoke(messages)
    memory.add_message(state.get("conversation_id", "default"), "agent", response)
    state["agent_responses"] = state.get("agent_responses", {})
    state["agent_responses"]["expense_agent"] = response
    state["final_response"] = response
    return state


def payroll_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    query = state.get("query", "")
    context = state.get("context", {})
    user_id = state.get("user_id", "")

    tool_results = []
    if any(w in query.lower() for w in ["summary", "total", "salary", "payroll"]):
        for t in tools:
            if t.name == "get_payroll_summary":
                tool_results.append(t.invoke({"user_id": user_id}))
            elif t.name == "calculate_payroll":
                pass

    prompt = PAYROLL_AGENT_PROMPT.format(query=query, context=str(context))
    messages = [{"role": "system", "content": prompt}]
    if tool_results:
        messages.append({"role": "system", "content": f"Tool results:\n{chr(10).join(tool_results)}"})
    messages.append({"role": "user", "content": query})

    response = nim_client.invoke(messages)
    memory.add_message(state.get("conversation_id", "default"), "agent", response)
    state["agent_responses"] = state.get("agent_responses", {})
    state["agent_responses"]["payroll_agent"] = response
    state["final_response"] = response
    return state


def tax_agent_node(state: Dict[str, Any]) -> Dict[str, Any]:
    query = state.get("query", "")
    context = state.get("context", {})
    user_id = state.get("user_id", "")

    tool_results = []
    if any(w in query.lower() for w in ["summary", "gst", "tax", "deadline", "compliance"]):
        for t in tools:
            if t.name == "get_tax_summary":
                tool_results.append(t.invoke({"user_id": user_id}))
            elif t.name == "calculate_gst":
                pass
            elif t.name == "get_upcoming_deadlines":
                tool_results.append(t.invoke({"user_id": user_id}))

    prompt = TAX_AGENT_PROMPT.format(query=query, context=str(context))
    messages = [{"role": "system", "content": prompt}]
    if tool_results:
        messages.append({"role": "system", "content": f"Tool results:\n{chr(10).join(tool_results)}"})
    messages.append({"role": "user", "content": query})

    response = nim_client.invoke(messages)
    memory.add_message(state.get("conversation_id", "default"), "agent", response)
    state["agent_responses"] = state.get("agent_responses", {})
    state["agent_responses"]["tax_agent"] = response
    state["final_response"] = response
    return state


def route_after_supervisor(state: Dict[str, Any]) -> str:
    agent = state.get("selected_agent")
    if agent == "invoice_agent":
        return "invoice_agent"
    elif agent == "expense_agent":
        return "expense_agent"
    elif agent == "payroll_agent":
        return "payroll_agent"
    elif agent == "tax_agent":
        return "tax_agent"
    return "invoice_agent"
