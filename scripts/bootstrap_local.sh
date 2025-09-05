#!/usr/bin/env bash
set -euo pipefail

# Create S3 bucket and DynamoDB table in LocalStack
export AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID:-test}
export AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY:-test}
export AWS_DEFAULT_REGION=${AWS_DEFAULT_REGION:-us-east-1}
ENDPOINT=${AWS_ENDPOINT:-http://localhost:4566}
BUCKET=${S3_BUCKET:-rag-bucket}
TABLE=${DYNAMO_TABLE:-rag-metadata}

echo "Creating S3 bucket: $BUCKET"
aws --endpoint-url $ENDPOINT s3 mb s3://$BUCKET || true
#
#aws --endpoint-url http://localhost:4566 s3 mb s3://rag-metadata || true

echo "Creating DynamoDB table: $TABLE"
aws --endpoint-url http://localhost:4566 dynamodb create-table --table-name rag-metadata --attribute-definitions AttributeName=id,AttributeType=S --key-schema AttributeName=id,KeyType=HASH --billing-mode PAY_PER_REQUEST || true

echo "OpenSearch will be initialized during first embedding/retrieval call."
