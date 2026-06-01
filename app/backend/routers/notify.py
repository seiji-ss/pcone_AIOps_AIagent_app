from fastapi import APIRouter, HTTPException
from app.backend.models.schemas import NotifyRequest, NotifyResponse
from app.backend.services.push_service import send_push_notification
import time
from collections import deque
from datetime import datetime

router = APIRouter()

 
_queue: deque = deque(maxlen=50)

@router.post("", response_model=NotifyResponse)
async def notify(request: NotifyRequest) -> NotifyResponse:
    """
    既存サーバーがインシデント検知時にこのエンドポイントを呼ぶ。
    登録済みの全デバイスにPush通知を送信する。

    Body例:
    {
        "title": "インシデント発生",
        "body": "サービスAが停止しました",
        "severity": "high",
        "incident_id": "INC-001",
        "email_body": "メール本文全文..."
    }
    """
    _queue.append({
        "id": f"INC-{int(time.time() * 1000)}",
        "title": request.title,
        "body": request.body,
        "severity": request.severity or "normal",
        "emailBody": request.email_body or request.body,
        "receivedAt": datetime.now().isoformat(),
    })

    try:
        result = await send_push_notification(
            title=request.title,
            body=request.body,
            severity=request.severity,
            incident_id=request.incident_id or f"INC-{int(time.time() * 1000)}",
            email_body=request.email_body or request.body,
        )
        return NotifyResponse(
            message="Push通知を送信しました",
            success=result.success,
            failed=result.failed,
            errors=result.errors,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@router.get("/pending")
async def get_pending():
    items = list(_queue)
    _queue.clear()
    return {"notifications": items}
