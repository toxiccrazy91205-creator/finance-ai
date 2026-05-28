from django.urls import path
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r"conversations", views.AgentConversationViewSet, basename="agent-conversation")
router.register(r"logs", views.AgentLogViewSet, basename="agent-log")

urlpatterns = [
    path("chat/", views.AgentChatView.as_view(), name="agent-chat"),
] + router.urls
