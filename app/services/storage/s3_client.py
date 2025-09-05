from app.core.config import Settings, get_settings
import aioboto3

class S3Client:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    async def put_object(self, bucket: str, key: str, data: bytes):
        session = aioboto3.Session()
        async with session.client("s3", endpoint_url=self.settings.aws_endpoint) as s3:
            await s3.create_bucket(Bucket=bucket)  # idempotent on LocalStack
            await s3.put_object(Bucket=bucket, Key=key, Body=data)

    async def get_object_text(self, bucket: str, key: str) -> str:
        session = aioboto3.Session()
        async with session.client("s3", endpoint_url=self.settings.aws_endpoint) as s3:
            obj = await s3.get_object(Bucket=bucket, Key=key)
            body = await obj["Body"].read()
            return body.decode("utf-8")
