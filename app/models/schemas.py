from pydantic import BaseModel, Field
from typing import List, Optional

class RAGRequest(BaseModel):
    query: str = Field(..., description="User query")
    top_k: int = Field(5, ge=1, le=20)
    provider: str = Field("openai", description="openai|anthropic|gemini")
    stream: bool = Field(False)

class RetrievedChunk(BaseModel):
    id: str
    text: str
    score: float
    source: str | None = None

class RAGResponse(BaseModel):
    answer: str
    query: str
    provider: str
    retrieved: List[RetrievedChunk]

class IngestResponse(BaseModel):
    bucket: str
    key: str
    size: int
