# 5-38
from typing import List
from sqlmodel import Session, select
from app.model import UserSongPlay


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[str]:
    """
    獲取所有不重複的使用者 ID 列表
    """
    statement = select(UserSongPlay.user_id).distinct().offset(skip).limit(limit)
    return db.exec(statement).all()


def get_user_history(db: Session, user_id: str) -> List[str]:
    """
    獲取特定使用者聽過的歌曲 song_id 列表
    """
    statement = select(UserSongPlay.song_id).where(UserSongPlay.user_id == user_id)
    return db.exec(statement).all()