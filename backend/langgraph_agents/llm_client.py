from typing import Optional, List, Dict, Any, AsyncGenerator
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from tenacity import retry, stop_after_attempt, wait_exponential
from core.config import settings


class NIMClient:
    def __init__(self):
        self.api_key = settings.NVIDIA_API_KEY
        self.base_url = settings.NVIDIA_BASE_URL
        self.model = settings.NVIDIA_MODEL

    def _get_llm(self, temperature: float = 0.1, max_tokens: int = 2048):
        return ChatNVIDIA(
            model=self.model,
            api_key=self.api_key,
            base_url=self.base_url,
            temperature=temperature,
            max_tokens=max_tokens,
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def invoke(self, messages: List[Dict[str, str]], temperature: float = 0.1) -> str:
        llm = self._get_llm(temperature=temperature)
        langchain_messages = []
        for msg in messages:
            if msg["role"] == "system":
                langchain_messages.append(SystemMessage(content=msg["content"]))
            elif msg["role"] == "user":
                langchain_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                langchain_messages.append(AIMessage(content=msg["content"]))
        response = llm.invoke(langchain_messages)
        return response.content

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def ainvoke(self, messages: List[Dict[str, str]], temperature: float = 0.1) -> str:
        llm = self._get_llm(temperature=temperature)
        langchain_messages = []
        for msg in messages:
            if msg["role"] == "system":
                langchain_messages.append(SystemMessage(content=msg["content"]))
            elif msg["role"] == "user":
                langchain_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                langchain_messages.append(AIMessage(content=msg["content"]))
        response = await llm.ainvoke(langchain_messages)
        return response.content

    def get_agent_response(
        self,
        system_prompt: str,
        user_query: str,
        context: str = "",
        history: Optional[List[Dict[str, str]]] = None,
    ) -> str:
        messages = [{"role": "system", "content": system_prompt}]
        if context:
            messages.append({"role": "system", "content": f"Context: {context}"})
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": user_query})
        return self.invoke(messages)


nim_client = NIMClient()
