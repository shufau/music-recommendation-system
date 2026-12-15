# 5-47
from fastapi import FastAPI
from app.api.routers import songs, users

app = FastAPI()

# 掛載子路由
app.include_router(songs.router)
app.include_router(users.router)

@app.get("/")
async def root():
    """
    應用程式的根目錄端點，回傳歡迎訊息
    """
    return {"message": "Hello Music Recommendation System!"}