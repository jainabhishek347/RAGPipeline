from app.core.config import Settings, get_settings
import aioboto3
from botocore.exceptions import ClientError

class DynamoClient:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    async def ensure_table(self):
        session = aioboto3.Session()
        async with session.client("dynamodb", endpoint_url=self.settings.aws_endpoint) as ddb:
            tables = await ddb.list_tables()
            if self.settings.dynamo_table in tables.get("TableNames", []):
                return
            await ddb.create_table(
                TableName=self.settings.dynamo_table,
                AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
                KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
                BillingMode="PAY_PER_REQUEST",
            )

    async def put_item(self, item: dict):
        session = aioboto3.Session()
        async with session.resource("dynamodb", endpoint_url=self.settings.aws_endpoint) as ddb:
            table = await ddb.Table(self.settings.dynamo_table)
            await table.put_item(Item=item)
