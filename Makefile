run:
\tuvicorn app.main:app --reload

ingest:
\tpython scripts/ingest_docs.py --path data/sample_docs --bucket $${S3_BUCKET:-rag-bucket}

infra:
\tdocker compose up -d

test:
\tpytest -q
