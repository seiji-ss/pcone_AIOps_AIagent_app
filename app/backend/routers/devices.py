from fastapi import APIRouter, HTTPException
from app.backend.models.schemas import DeviceTokenRequest, DeviceTokenResponse
from app.backend.services.push_service import register_token, get_tokens

router = APIRouter()


@router.post("", response_model=DeviceTokenResponse, status_code=201)
async def register_device(request: DeviceTokenRequest) -> DeviceTokenResponse:
    """Expo Push Token をサーバーに登録する"""
    if not request.token:
        raise HTTPException(status_code=400, detail="token is required")

    register_token(request.token)

    return DeviceTokenResponse(
        message="デバイストークンを登録しました",
        token=request.token,
        platform=request.platform,
    )


@router.get("/count")
async def get_device_count() -> dict:
    """登録済みデバイス数を返す（デバッグ用）"""
    return {"count": len(get_tokens())}
