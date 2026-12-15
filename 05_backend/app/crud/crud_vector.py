# 5-34
from typing import List, Optional
from qdrant_client import models
from app.core.config import settings
from app.core.vector_store import VectorStore


class VectorRepository:
    def __init__(self):
        vector_store = VectorStore()
        self.vector_client = vector_store.client

    async def search_vector_by_user_id(self, user_id: str) -> Optional[List[float]]:
        """
        根據 user_id 搜尋對應的使用者向量

        Args:
            user_id: 使用者 ID

        Returns:
            如果找到，則回傳使用者向量 (List[float])；否則回傳 None
        """
        try:
            records, _ = await self.vector_client.scroll(
                collection_name=settings.COLLECTION_NAME_USER_HISTORY,
                scroll_filter=models.Filter(
                    must=[
                        models.FieldCondition(
                            key="original_id",
                            match=models.MatchValue(value=user_id)
                        )
                    ]
                ),
                limit=1,
                with_vectors=True
            )
            if not records:
                print(f"找不到 user_id '{user_id}' 的向量")
                return None
            return records[0].vector
        except Exception as e:
            print(f"搜尋 user_id '{user_id}' 的向量時發生錯誤: {e}")
            raise

    async def search_similar_users(self, query_vector: List[float], limit: int) -> List[models.ScoredPoint]:
        """
        根據輸入的查詢向量 (query_vector) 在向量資料庫中搜尋相似的使用者。

        Args:
            query_vector (float): 查詢的向量，通常代表某個使用者的特徵表示。
            limit (int): 要返回的相似使用者數量上限。

        Returns:
            向量搜尋結果，包含相似使用者的資料與其相似度。
        """
        try:
            # 新版 qdrant-client 使用 .query_points 代替 .search
            response = await self.vector_client.query_points(
                collection_name=settings.COLLECTION_NAME_USER_HISTORY,
                query=query_vector, # 參數名由 query_vector 改為 query
                limit=limit,
                with_payload=True
            )
            return response.points # query_points 回傳物件中的 .points 才是 ScoredPoint 列表
        except Exception as e:
            print(f"搜尋相似用戶向量時發生錯誤: {e}")
            raise

    async def cleanup(self):
        """
        清理連線
        """
        await self.vector_client.close()