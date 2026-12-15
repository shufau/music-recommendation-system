# 5-34
from qdrant_client import AsyncQdrantClient
from app.core.config import settings

class VectorStore:
    """
    Qdrant 向量資料庫連線管理類別
    """
    def __init__(self):
        self.client = AsyncQdrantClient(
            url=settings.VECTOR_DATABASE_URL,
            api_key=settings.VECTOR_DATABASE_API_KEY,
        )

    async def close(self):
        """
        異步關閉 Qdrant 客戶端連線
        """
        if self.client:
            await self.client.close()