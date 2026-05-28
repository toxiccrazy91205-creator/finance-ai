from typing import TypedDict, Optional, List, Dict, Any
from langgraph.graph import MessagesState


class FinanceAgentState(MessagesState):
    user_id: str
    conversation_id: Optional[str]
    agent_type: Optional[str]
    query: str
    context: Dict[str, Any]
    agent_output: Optional[Dict[str, Any]]
    routing_decision: Optional[str]
    memory_context: Optional[str]
    tools_used: List[str]
    errors: List[str]
    final_response: Optional[str]


class SupervisorState(TypedDict):
    messages: List[Dict[str, Any]]
    user_id: str
    query: str
    context: Dict[str, Any]
    selected_agent: Optional[str]
    agent_responses: Dict[str, Any]
    final_response: Optional[str]
    requires_clarification: bool
    conversation_summary: Optional[str]
