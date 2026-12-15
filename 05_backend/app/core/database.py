# 5-21
from sqlmodel import Session, create_engine
from app.core.config import settings

# 建立 SQLModel 資料庫引擎
engine = create_engine(settings.DATABASE_URL)

def get_session():
    """
    提供一個資料庫會話 (Session) 的依賴注入函式
    每次有需要使用資料庫的地方，都能透過 Depends(get_session) 取得一個資料庫連線
    且在會話使用完畢後會自動關閉，確保資源釋放和安全
    """
    with Session(engine) as session:
        yield session