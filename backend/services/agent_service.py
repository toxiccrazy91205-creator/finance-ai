from typing import Dict, Any, Optional
from langgraph_agents.graphs.workflow import finance_graph
from langgraph_agents.llm_client import nim_client
from langgraph_agents.memory.chroma_memory import ConversationMemory
from apps.ai_agents.models import AgentConversation, AgentMessage, AgentLog
import time


class AgentService:
    def __init__(self):
        self.memory = ConversationMemory()

    async def process_query(
        self,
        user_id: str,
        query: str,
        conversation_id: Optional[str] = None,
        agent_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        start_time = time.time()
        try:
            conversation = None
            if conversation_id:
                conversation = AgentConversation.objects.filter(
                    id=conversation_id, user_id=user_id
                ).first()

            if not conversation:
                conversation = AgentConversation.objects.create(
                    user_id=user_id,
                    agent_type=agent_type or "supervisor",
                    title=query[:255],
                )

            AgentMessage.objects.create(
                conversation=conversation,
                role="user",
                content=query,
            )

            result = await finance_graph.run(
                query=query,
                user_id=str(user_id),
                conversation_id=str(conversation.id),
                context={"agent_type": agent_type} if agent_type else {},
            )

            response = result.get("final_response", "I processed your request.")
            selected_agent = result.get("selected_agent", agent_type or "supervisor")

            AgentMessage.objects.create(
                conversation=conversation,
                role="agent",
                content=response,
                agent_type=selected_agent,
            )

            duration = int((time.time() - start_time) * 1000)
            AgentLog.objects.create(
                agent_type=selected_agent,
                action="process_query",
                input_data={"query": query},
                output_data={"response_length": len(response)},
                duration_ms=duration,
                status="success",
            )

            return {
                "conversation_id": str(conversation.id),
                "response": response,
                "agent_type": selected_agent,
            }

        except Exception as e:
            duration = int((time.time() - start_time) * 1000)
            AgentLog.objects.create(
                agent_type=agent_type or "unknown",
                action="process_query",
                input_data={"query": query},
                output_data={},
                duration_ms=duration,
                status="error",
                error_message=str(e),
            )
            raise

    def get_conversation_history(self, conversation_id: str, user_id: str) -> list:
        messages = AgentMessage.objects.filter(
            conversation_id=conversation_id,
            conversation__user_id=user_id,
        ).order_by("created_at")
        return [
            {"role": m.role, "content": m.content, "created_at": m.created_at.isoformat()}
            for m in messages
        ]

    def get_user_conversations(self, user_id: str) -> list:
        conversations = AgentConversation.objects.filter(user_id=user_id).order_by("-created_at")
        return [
            {
                "id": str(c.id),
                "agent_type": c.agent_type,
                "title": c.title,
                "created_at": c.created_at.isoformat(),
                "message_count": c.messages.count(),
            }
            for c in conversations
        ]


agent_service = AgentService()
