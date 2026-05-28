import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import uuid

from core.config import settings as app_settings


class VectorMemory:
    def __init__(self):
        self.client = chromadb.HttpClient(
            host=app_settings.CHROMA_HOST,
            port=app_settings.CHROMA_PORT,
            settings=Settings(allow_reset=True),
        )

    def get_or_create_collection(self, collection_name: str):
        try:
            return self.client.get_collection(collection_name)
        except ValueError:
            return self.client.create_collection(collection_name)

    def store_memory(
        self,
        user_id: str,
        collection_name: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        collection = self.get_or_create_collection(collection_name)
        mem_id = str(uuid.uuid4())
        collection.add(
            documents=[content],
            metadatas=[{"user_id": user_id, **(metadata or {})}],
            ids=[mem_id],
        )
        return mem_id

    def search_memory(
        self,
        user_id: str,
        collection_name: str,
        query: str,
        n_results: int = 5,
    ) -> List[Dict[str, Any]]:
        try:
            collection = self.get_or_create_collection(collection_name)
            results = collection.query(
                query_texts=[query],
                n_results=n_results,
                where={"user_id": user_id},
            )
            memories = []
            if results["documents"]:
                for i, doc in enumerate(results["documents"][0]):
                    memories.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "id": results["ids"][0][i],
                    })
            return memories
        except Exception:
            return []

    def clear_user_memory(self, user_id: str, collection_name: str):
        try:
            collection = self.get_or_create_collection(collection_name)
            results = collection.get(where={"user_id": user_id})
            if results["ids"]:
                collection.delete(ids=results["ids"])
        except Exception:
            pass


class ConversationMemory:
    def __init__(self):
        self.vector_memory = VectorMemory()
        self.short_term: Dict[str, List[Dict[str, str]]] = {}

    def add_message(self, conversation_id: str, role: str, content: str):
        if conversation_id not in self.short_term:
            self.short_term[conversation_id] = []
        self.short_term[conversation_id].append({"role": role, "content": content})

    def get_conversation(self, conversation_id: str) -> List[Dict[str, str]]:
        return self.short_term.get(conversation_id, [])

    def store_long_term(self, user_id: str, conversation_id: str, summary: str):
        self.vector_memory.store_memory(
            user_id=user_id,
            collection_name="conversation_memory",
            content=summary,
            metadata={"conversation_id": conversation_id},
        )

    def search_relevant(self, user_id: str, query: str) -> str:
        memories = self.vector_memory.search_memory(
            user_id=user_id,
            collection_name="conversation_memory",
            query=query,
        )
        if not memories:
            return ""
        return "\n".join([m["content"] for m in memories])
