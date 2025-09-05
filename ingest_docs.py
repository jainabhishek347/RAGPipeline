import argparse, os, glob, uuid, json
from app.core.config import get_settings
from app.services.storage.s3_client import S3Client
from app.services.storage.dynamodb_client import DynamoClient
from app.services.embedding import EmbeddingService
from app.services.storage.opensearch_client import OpenSearchClient
from app.services.retriever import Retriever
from app.utils.chunking import simple_chunk
import asyncio

async def ingest_path(path: str, bucket: str):
    settings = get_settings()
    s3 = S3Client(settings)
    ddb = DynamoClient(settings)
    await ddb.ensure_table()
    embed = EmbeddingService(settings)
    os_client = OpenSearchClient(settings)
    retriever = Retriever(os_client, embed)

    files = glob.glob(os.path.join(path, "**/*.*"), recursive=True)
    for fp in files:
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        key = f"sample/{os.path.basename(fp)}"
        await s3.put_object(bucket, key, text.encode("utf-8"))

        chunks = simple_chunk(text, settings.chunk_size, settings.chunk_overlap)
        sources = [key] * len(chunks)
        retriever.add_texts(chunks, sources=sources)

        # Put metadata
        item = {"id": str(uuid.uuid4()), "s3_key": key, "filename": os.path.basename(fp), "num_chunks": len(chunks)}
        await ddb.put_item(item)
        print(f"Ingested {fp} -> {key} ({len(chunks)} chunks)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True, help="Folder with documents")
    ap.add_argument("--bucket", default=os.getenv("S3_BUCKET","rag-bucket"))
    args = ap.parse_args()
    asyncio.run(ingest_path(args.path, args.bucket))
