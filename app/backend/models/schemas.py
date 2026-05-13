from pydantic import BaseModel
from typing import Literal
from datetime import datetime


# ── チャット ──────────────────────────────────────────
class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]


class ChatResponse(BaseModel):
    content: str


# ── デバイストークン ───────────────────────────────────
class DeviceTokenRequest(BaseModel):
    token: str
    platform: Literal["ios", "android"]
    registered_at: datetime | None = None


class DeviceTokenResponse(BaseModel):
    message: str
    token: str
    platform: str


# ── Push通知 ──────────────────────────────────────────
class NotifyRequest(BaseModel):
    title: str
    body: str
    severity: Literal["high", "medium", "low", "normal"] = "normal"
    incident_id: str | None = None
    email_body: str | None = None


class NotifyResponse(BaseModel):
    message: str
    success: int
    failed: int
    errors: list[str]
