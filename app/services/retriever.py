from __future__ import annotations
from typing import List, Dict, Any
import numpy as np
from app.services.embedding import EmbeddingService
from app.services.storage.opensearch_client import OpenSearchClient
from app.utils.logger import get_logger

logger = get_logger("Retriever")

class Retriever:
    def __init__(self, os_client: OpenSearchClient, embed: EmbeddingService):
        self.os = os_client
        self.embed = embed
        self.dim = None

    def ensure_index(self):
        self.dim = self.dim or int(self.embed.embed(["dim"]).shape[1])
        self.os.ensure_index(self.dim)

    def add_texts(self, texts: List[str], sources: List[str] | None = None):
        self.ensure_index()
        vecs = self.embed.embed(texts)
        docs = []
        for i, (t, v) in enumerate(zip(texts, vecs)):
            src = sources[i] if sources and i < len(sources) else None
            docs.append({"text": t, "source": src, "vector": v.tolist()})
        self.os.index_docs(docs)

    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        self.ensure_index()
        qv = self.embed.embed([query])[0].tolist()
        return self.os.search(qv, top_k=top_k)
