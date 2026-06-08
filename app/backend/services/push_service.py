"""
デバイストークンの管理と Push 配信のエントリポイント。

配信は APNs（Apple Push Notification service）へ直接行う（apns_service 経由）。
ここではトークンストアの管理と、配信結果の集計のみを担当する。
"""
import re
from dataclasses import dataclass, field

from app.backend.services.apns_service import send_to_tokens

# インメモリのデバイストークンストア
# 本番環境では DB（DynamoDB / PostgreSQL 等）に置き換えてください
_device_tokens: set[str] = set()

# APNs のデバイストークンは 64桁（=32バイト）の16進文字列が基本。
# 将来トークン長が変わる可能性に備え、16進であることと最低長のみ検証する。
_HEX_TOKEN_RE = re.compile(r"^[0-9a-fA-F]{64,}$")


def register_token(token: str) -> bool:
    """APNs デバイストークンをストアに登録する。登録できたら True"""
    normalized = token.strip().replace(" ", "").replace("<", "").replace(">", "")
    if _HEX_TOKEN_RE.match(normalized):
        _device_tokens.add(normalized)
        print(f"✅ APNsトークン登録: {normalized[:8]}… (合計: {len(_device_tokens)}件)")
        return True
    print(f"⚠️  無効なAPNsトークン（16進64桁以上が必要）: {token[:16]}…")
    return False


def remove_tokens(tokens: list[str]) -> None:
    """無効になったトークンをストアから削除する"""
    for t in tokens:
        _device_tokens.discard(t)
    if tokens:
        print(f"🗑️  無効トークンを削除: {len(tokens)}件 (残り: {len(_device_tokens)}件)")


def get_tokens() -> list[str]:
    return list(_device_tokens)


@dataclass
class PushResult:
    success: int = 0
    failed: int = 0
    errors: list[str] = field(default_factory=list)


async def send_push_notification(
    title: str,
    body: str,
    severity: str = "normal",
    incident_id: str | None = None,
    email_body: str | None = None,
) -> PushResult:
    """登録済みの全デバイスに APNs 経由で Push 通知を送信する"""
    tokens = get_tokens()
    if not tokens:
        print("⚠️  送信対象のデバイストークンがありません")
        return PushResult(errors=["No registered devices"])

    apns_result = await send_to_tokens(
        tokens=tokens,
        title=title,
        body=body,
        severity=severity,
        incident_id=incident_id,
        email_body=email_body,
    )

    # APNs が無効と判定したトークンはストアから除去
    if apns_result.invalid_tokens:
        remove_tokens(apns_result.invalid_tokens)

    return PushResult(
        success=apns_result.success,
        failed=apns_result.failed,
        errors=apns_result.errors,
    )
