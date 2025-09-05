from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from app.models.schemas import RAGRequest, RAGResponse, IngestResponse
from app.services.rag import get_rag_service, RAGService
from app.services.storage.s3_client import S3Client
from app.core.config import Settings, get_settings

from app.utils.chunking import simple_chunk
from app.services.retriever import Retriever
from app.services.embedding import EmbeddingService
from app.services.storage.opensearch_client import OpenSearchClient
import argparse, os, glob, uuid, json
from app.services.storage.dynamodb_client import DynamoClient

router = APIRouter()

@router.post("/rag/query", response_model=RAGResponse)
async def rag_query(req: RAGRequest, rag: RAGService = Depends(get_rag_service)):
    try:
        answer = await rag.answer(req)
        return answer
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@router.post("/rag/ingest", response_model=IngestResponse)
async def rag_ingest(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
):
    s3 = S3Client(settings)
    key = f"ingested/{file.filename}"
    data = await file.read()
    await s3.put_object(settings.s3_bucket, key, str(data).encode("utf-8"))
    data = str(data)

    print(f"Ingestion start ")

    chunks = simple_chunk(data, settings.chunk_size, settings.chunk_overlap)
    sources = [key] * len(chunks)
    embed = EmbeddingService(settings)
    os_client = OpenSearchClient(settings)
    retriever = Retriever(os_client, embed)
    ddb = DynamoClient(settings)
    await ddb.ensure_table()
    print(f"Ingestion start 111111111111111111111111111111")

    retriever.add_texts(chunks, sources=sources)
    print(f"Ingestion start 222222222222222222222222222222")
    # Put metadata
    item = {"id": str(uuid.uuid4()), "s3_key": key, "filename": file.filename, "num_chunks": len(chunks)}
    await ddb.put_item(item)
    print(f"Ingested *************************-> {key} ({len(chunks)} chunks)")
    
    return IngestResponse(bucket=settings.s3_bucket, key=key, size=len(data))
