from functools import lru_cache
from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    anthropic_api_key: str | None = os.getenv("ANTHROPIC_API_KEY")
    google_api_key: str | None = os.getenv("GOOGLE_API_KEY")

    opensearch_host: str = os.getenv("OPENSEARCH_HOST", "http://localhost:9200")
    opensearch_user: str = os.getenv("OPENSEARCH_USER", "admin")
    opensearch_pass: str = os.getenv("OPENSEARCH_PASS", "admin")
    opensearch_index: str = os.getenv("OPENSEARCH_INDEX", "rag-index")

    aws_access_key_id: str = os.getenv("AWS_ACCESS_KEY_ID", "test")
    aws_secret_access_key: str = os.getenv("AWS_SECRET_ACCESS_KEY", "test")
    aws_region: str = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
    aws_endpoint: str | None = os.getenv("AWS_ENDPOINT")

    s3_bucket: str = os.getenv("S3_BUCKET", "rag-bucket")
    dynamo_table: str = os.getenv("DYNAMO_TABLE", "rag-metadata")

    embedding_model: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "800"))
    chunk_overlap: int = int(os.getenv("CHUNK_OVERLAP", "100"))

@lru_cache
def get_settings() -> Settings:
    return Settings()
