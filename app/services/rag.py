from __future__ import annotations
from typing import List
from fastapi import Depends
from app.core.config import Settings, get_settings
from app.models.schemas import RAGRequest, RAGResponse, RetrievedChunk
from app.services.embedding import EmbeddingService
from app.services.storage.opensearch_client import OpenSearchClient
from app.services.retriever import Retriever
from app.services.llm_provider import get_provider
from app.utils.logger import get_logger

logger = get_logger("RAGService")

class RAGService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.embed = EmbeddingService(settings)
        self.os = OpenSearchClient(settings)
        self.retriever = Retriever(self.os, self.embed)

    async def answer(self, req: RAGRequest) -> RAGResponse:
        results = self.retriever.search(req.query, top_k=req.top_k)
        context = ""
        retrieved_objs: List[RetrievedChunk] = []
        for r in results:
            context += f"[{r.get('source','unknown')}] {r['text']}\n---\n"
            retrieved_objs.append(RetrievedChunk(id=r["id"], text=r["text"], score=r["score"], source=r.get("source")))

        prompt = f"""You are a helpful assistant. Use ONLY the context to answer.
Context:
{context}

User question: {req.query}

Answer with citations like [source]. If unknown, say you don't know.
"""
        provider = get_provider(req.provider)
        answer_text = await provider.complete(prompt, stream=req.stream)
        return RAGResponse(answer=answer_text, query=req.query, provider=req.provider, retrieved=retrieved_objs)

def get_rag_service(settings: Settings = Depends(get_settings)) -> RAGService:
    return RAGService(settings)
