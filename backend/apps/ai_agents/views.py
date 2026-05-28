from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from .models import AgentConversation, AgentMessage, AgentLog
from .serializers import (
    AgentConversationSerializer, AgentMessageSerializer,
    AgentQuerySerializer, AgentLogSerializer,
)
from services.agent_service import agent_service


class AgentChatView(APIView):
    permission_classes = [IsAuthenticated]

    async def post(self, request):
        serializer = AgentQuerySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = await agent_service.process_query(
            user_id=str(request.user.id),
            query=serializer.validated_data["query"],
            conversation_id=serializer.validated_data.get("conversation_id"),
            agent_type=serializer.validated_data.get("agent_type"),
        )

        return Response({
            "success": True,
            "data": result,
        })


class AgentConversationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AgentConversationSerializer

    def get_queryset(self):
        return AgentConversation.objects.filter(user=self.request.user)

    @action(detail=True, methods=["get"])
    def messages(self, request, pk=None):
        conversation = self.get_object()
        messages = agent_service.get_conversation_history(
            conversation_id=str(conversation.id),
            user_id=str(request.user.id),
        )
        return Response({"success": True, "data": messages})


class AgentLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AgentLogSerializer

    def get_queryset(self):
        return AgentLog.objects.all()[:100]
