from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime

from app.backend.routers import chat, devices, notify
from app.backend.core.config import settings

app = FastAPI(
    title="Customer Support API",
    description="カスタマーサポートアプリのバックエンドAPI",
    version="1.0.0",
)

# CORS設定（フロントエンド・既存サーバーからのアクセスを許可）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 本番環境では特定オリジンに絞ってください
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ルーター登録
app.include_router(chat.router,    prefix="/api/chat",    tags=["Chat"])
app.include_router(devices.router, prefix="/api/devices", tags=["Devices"])
app.include_router(notify.router,  prefix="/api/notify",  tags=["Notify"])


@app.get("/health", tags=["System"])
async def health_check() -> dict:
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.port, reload=True)
