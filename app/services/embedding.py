from typing import List
from app.core.config import Settings, get_settings
from app.utils.logger import get_logger
import numpy as np

logger = get_logger("EmbeddingService")

class EmbeddingService:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            logger.info(f"Loading embedding model: {self.settings.embedding_model}")
            self._model = SentenceTransformer(self.settings.embedding_model)
            logger.info(f"Loaded embedding model: {self.settings.embedding_model}")
            
    def embed(self, texts: List[str]) -> np.ndarray:
        self._load()
        vecs = self._model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
        return vecs
