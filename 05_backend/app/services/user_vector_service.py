# 5-39
from typing import Any, Dict, List, Optional
from sqlmodel import Session
from app.crud.crud_user import get_user_history, get_users
from app.crud.crud_vector import VectorRepository
from app.model import Song
from app.services.song_service import SongService

class UserVectorService:
    """
    處理用戶向量相關的業務邏輯，包括推薦歌曲。
    """
    def __init__(self, db: Session):
        self.vector_repository = VectorRepository()
        self.db = db

    async def get_recommended_songs(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        根據用戶 ID 獲取推薦歌曲列表
        :param user_id: 要獲取推薦的用戶 ID
        :param limit: 推薦歌曲的數量限制
        :return: 推薦歌曲的詳細資訊列表
        """
        # 1. 查詢用戶向量
        user_vector = await self.vector_repository.search_vector_by_user_id(user_id)
        if not user_vector:
            raise ValueError(f"No vector found for user ID: {user_id}. Cannot generate recommendations.")

        # 2. 搜尋相似用戶
        similar_users = await self._find_similar_users(user_id, user_vector, limit + 1)
        if not similar_users:
            return []

        # 3. 從相似用戶的膯個紀錄中，排除目標用戶已聽過的歌曲，作為推薦清單
        recommended_song_ids = await self._get_recommendations_from_similar_users(user_id, similar_users)
        recommended_song_ids = recommended_song_ids[:limit]

        # 4. 取得推薦歌曲的 PostgreSQL 完整詳細資料
        recommended_songs_details = []
        for song_id in recommended_song_ids:
            song_details = await self._fetch_song_details(song_id)
            if song_details:
                recommended_songs_details.append(song_details)

        return recommended_songs_details

    async def _find_similar_users(self, user_id: str, user_vector: List[float], limit: int) -> List[str]:
        """
        內部方法：在 Qdrant 中搜尋與給定向量相似的用戶
        """
        search_result = await self.vector_repository.search_similar_users(user_vector, limit)
        similar_users = [
            point.payload["original_id"]
            for point in search_result
            if point.payload and "original_id" in point.payload and point.payload["original_id"] != user_id
        ]
        return similar_users

    async def _get_recommendations_from_similar_users(self, user_id: str, similar_user_ids: List[str]) -> List[str]:
        """
        內部方法：從相似用戶的歷史記錄中篩選推薦歌曲
        """
        user_history_songs = set(get_user_history(self.db, user_id))
        recommended_songs = set()

        for sim_user_id in similar_user_ids:
            sim_user_history = set(get_user_history(self.db, sim_user_id))
            new_recommendations = sim_user_history - user_history_songs
            recommended_songs.update(new_recommendations)

        return list(recommended_songs)

    async def _fetch_song_details(self, song_id: str) -> Optional[Dict[str, Any]]:
        """
        內部方法：從 PostgreSQL 獲取歌曲的詳細資訊
        """
        song_service = SongService(self.db)
        song_dict = song_service.get_song(song_id)
        if not song_dict:
            return None
        return song_dict  # 回傳包含 {"song": ..., "artist_name": ...} 的字典

    async def get_users(self, skip: int = 0, limit: int = 10) -> List[str]:
        """
        內部方法：從 PostgreSQL 獲取歌曲的詳細資訊
        """
        if limit <= 0:
            raise ValueError("Limit must be a positive integer.")
        try:
            return get_users(self.db, skip=skip, limit=limit)
        except Exception as e:
            raise RuntimeError(f"An error occurred while fetching users: {e}")