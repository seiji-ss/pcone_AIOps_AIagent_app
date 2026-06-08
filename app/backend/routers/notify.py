from fastapi import APIRouter, HTTPException
from app.backend.models.schemas import NotifyRequest, NotifyResponse
from app.backend.services.push_service import send_push_notification
from app.backend.services.apns_service import APNsConfigError
import time

router = APIRouter()


@router.post("", response_model=NotifyResponse)
async def notify(request: NotifyRequest) -> NotifyResponse:
    """
    既存サーバーがインシデント検知時にこのエンドポイントを呼ぶ。
    登録済みの全デバイスへ APNs 経由で Push 通知を送信する。

    Body例:
    {
        "title": "インシデント発生",
        "body": "サービスAが停止しました",
        "severity": "high",
        "incident_id": "INC-001",
        "email_body": "メール本文全文..."
    }
    """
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
    except APNsConfigError as e:
        # .p8 / Key ID / Team ID 等が未設定
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
