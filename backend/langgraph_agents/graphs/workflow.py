from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph_agents.state.agent_state import SupervisorState
from langgraph_agents.nodes.agent_nodes import (
    supervisor_node,
    invoice_agent_node,
    expense_agent_node,
    payroll_agent_node,
    tax_agent_node,
    route_after_supervisor,
)
from langgraph_agents.memory.chroma_memory import ConversationMemory


class FinanceAgentGraph:
    def __init__(self):
        self.memory = ConversationMemory()
        self.graph = self._build_graph()
        self.app = self.graph.compile(checkpointer=MemorySaver())

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(SupervisorState)

        workflow.add_node("supervisor", supervisor_node)
        workflow.add_node("invoice_agent", invoice_agent_node)
        workflow.add_node("expense_agent", expense_agent_node)
        workflow.add_node("payroll_agent", payroll_agent_node)
        workflow.add_node("tax_agent", tax_agent_node)

        workflow.set_entry_point("supervisor")

        workflow.add_conditional_edges(
            "supervisor",
            route_after_supervisor,
            {
                "invoice_agent": "invoice_agent",
                "expense_agent": "expense_agent",
                "payroll_agent": "payroll_agent",
                "tax_agent": "tax_agent",
            },
        )

        workflow.add_edge("invoice_agent", END)
        workflow.add_edge("expense_agent", END)
        workflow.add_edge("payroll_agent", END)
        workflow.add_edge("tax_agent", END)

        return workflow

    async def run(
        self,
        query: str,
        user_id: str,
        conversation_id: str = "",
        context: Dict[str, Any] = None,
    ) -> Dict[str, Any]:
        initial_state = {
            "messages": [],
            "user_id": user_id,
            "query": query,
            "context": context or {},
            "selected_agent": None,
            "agent_responses": {},
            "final_response": None,
            "requires_clarification": False,
            "conversation_summary": None,
        }

        config = {"configurable": {"thread_id": conversation_id or user_id}}
        result = await self.app.ainvoke(initial_state, config)

        await self._store_conversation(user_id, conversation_id, query, result)
        return result

    async def _store_conversation(
        self,
        user_id: str,
        conversation_id: str,
        query: str,
        result: Dict[str, Any],
    ):
        summary = f"User: {query}\nAgent: {result.get('final_response', '')}"
        self.memory.add_message(conversation_id or "default", "user", query)
        if result.get("final_response"):
            self.memory.add_message(conversation_id or "default", "agent", result["final_response"])
        self.memory.store_long_term(
            user_id=user_id,
            conversation_id=conversation_id or "default",
            summary=summary,
        )


finance_graph = FinanceAgentGraph()
