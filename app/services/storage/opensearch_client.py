from app.core.config import Settings, get_settings
from app.utils.logger import get_logger
from opensearchpy import OpenSearch, RequestsHttpConnection
from typing import List, Dict, Any

logger = get_logger("OpenSearchClient")

class OpenSearchClient:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()
        self.client = OpenSearch(
            hosts=[self.settings.opensearch_host],
            http_auth=(self.settings.opensearch_user, self.settings.opensearch_pass),
            use_ssl=False, verify_certs=False, connection_class=RequestsHttpConnection,
        )
        self.index = self.settings.opensearch_index

    def ensure_index(self, dim: int):
        if self.client.indices.exists(index=self.index):
            return
        body = {
            "settings": {"index": {"knn": True}},
            "mappings": {
                "properties": {
                    "text": {"type": "text"},
                    "source": {"type": "keyword"},
                    "vector": {"type": "knn_vector", "dimension": dim},
                }
            },
        }
        logger.info(f"Creating OpenSearch index: {self.index}")
        self.client.indices.create(index=self.index, body=body)

    def index_docs(self, docs: List[Dict[str, Any]]):
        actions = []
        for i, d in enumerate(docs):
            actions.append({"index": {"_index": self.index}})
            actions.append(d)
        if actions:
            self.client.bulk(body=actions, refresh=True)

    def search(self, vector, top_k: int = 5) -> List[Dict[str, Any]]:
        query = {
            "size": top_k,
            "query": {"knn": {"vector": {"vector": vector, "k": top_k}}},
        }
        res = self.client.search(index=self.index, body=query)
        hits = res["hits"]["hits"]
        out = []
        for h in hits:
            src = h["_source"]
            out.append({"id": h["_id"], "text": src["text"], "source": src.get("source"), "score": h["_score"]})
        return out
