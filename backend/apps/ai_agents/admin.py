from django.contrib import admin
from .models import AgentConversation, AgentMessage, AgentLog

admin.site.register(AgentConversation)
admin.site.register(AgentMessage)
admin.site.register(AgentLog)
