import asyncio
genai.configure(api_key=settings.GEMINI_API_KEY)
import logging
from datetime import datetime

import chromadb

from core.config import settings
from core.gemini_client import gemini_raw_client

logger = logging.getLogger(__name__)

client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
collection = client.get_or_create_collection(name="user_preferences")


def initialize_chroma() -> None:
    global client, collection
    client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
    collection = client.get_or_create_collection(name="user_preferences")


async def get_user_context(user_id: str) -> str:
    def _query() -> str:
        try:
            docs = collection.get(where={"user_id": user_id}, include=["documents"])
            user_docs = docs.get("documents", []) or []
            top_docs = user_docs[-3:]
            return " ".join([d for d in top_docs if isinstance(d, str)])
        except Exception as exc:
            logger.warning("Chroma get_user_context failed for %s: %s", user_id, exc)
            return ""

    return await asyncio.to_thread(_query)


async def update_user_embedding(user_id: str, preference_text: str) -> None:
    def _upsert() -> None:
        try:
            result = gemini_raw_client.embed_content(
                model="models/text-embedding-004",
                content=preference_text,
                task_type="retrieval_document",
            )
            embedding_vector = result["embedding"]
            collection.upsert(
                ids=[user_id],
                documents=[preference_text],
                embeddings=[embedding_vector],
                metadatas=[{"user_id": user_id, "updated_at": datetime.utcnow().isoformat()}],
            )
        except Exception as exc:
            logger.warning("Chroma update_user_embedding failed for %s: %s", user_id, exc)

    await asyncio.to_thread(_upsert)


async def search_similar_users(user_id: str, top_k: int = 3) -> list[str]:
    def _search() -> list[str]:
        try:
            current = collection.get(ids=[user_id], include=["embeddings"])
            embeddings = current.get("embeddings", []) or []
            if not embeddings:
                return []

            query_embedding = embeddings[0]
            results = collection.query(query_embeddings=[query_embedding], n_results=top_k + 1)
            similar_ids = []
            for doc_id in results.get("ids", [[]])[0]:
                if doc_id != user_id:
                    similar_ids.append(str(doc_id))
            return similar_ids[:top_k]
        except Exception as exc:
            logger.warning("Chroma search_similar_users failed for %s: %s", user_id, exc)
            return []

    return await asyncio.to_thread(_search)

