from django.db import models
from django.conf import settings
from apps.common.models import BaseModel


class AgentConversation(BaseModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="agent_conversations")
    agent_type = models.CharField(
        max_length=50,
        choices=[
            ("supervisor", "Supervisor"),
            ("invoice", "Invoice Agent"),
            ("expense", "Expense Agent"),
            ("payroll", "Payroll Agent"),
            ("tax", "Tax Agent"),
        ],
    )
    title = models.CharField(max_length=255, blank=True)
    summary = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_agent_type_display()} - {self.title or self.id}"


class AgentMessage(BaseModel):
    conversation = models.ForeignKey(AgentConversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=20, choices=[("user", "User"), ("agent", "Agent"), ("system", "System")])
    content = models.TextField()
    agent_type = models.CharField(max_length=50, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"


class AgentLog(BaseModel):
    agent_type = models.CharField(max_length=50)
    action = models.CharField(max_length=100)
    input_data = models.JSONField(default=dict, blank=True)
    output_data = models.JSONField(default=dict, blank=True)
    duration_ms = models.IntegerField(default=0)
    status = models.CharField(max_length=20, default="success")
    error_message = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.agent_type} - {self.action}"
