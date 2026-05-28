from rest_framework import serializers
from .models import AgentConversation, AgentMessage, AgentLog


class AgentConversationSerializer(serializers.ModelSerializer):
    message_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = AgentConversation
        fields = ["id", "agent_type", "title", "summary", "created_at", "message_count"]


class AgentMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentMessage
        fields = "__all__"


class AgentQuerySerializer(serializers.Serializer):
    query = serializers.CharField()
    conversation_id = serializers.CharField(required=False, allow_blank=True)
    agent_type = serializers.CharField(required=False, allow_blank=True)


class AgentLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentLog
        fields = "__all__"
