import httpx
import time
from dataclasses import dataclass, field

EXPO_PUSH_URL = "https://exp.host/--/api/v2/push/send"

# インメモリのデバイストークンストア
# 本番環境では DB（DynamoDB / PostgreSQL 等）に置き換えてください
_device_tokens: set[str] = set()


def register_token(token: str) -> None:
    """Expo Push Token をストアに登録する"""
    if token.startswith("ExponentPushToken["):
        _device_tokens.add(token)
        print(f"✅ トークン登録: {token} (合計: {len(_device_tokens)}件)")
    else:
        print(f"⚠️  無効なExpoトークン: {token}")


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
    """登録済みの全デバイスにPush通知を送信する"""
    tokens = get_tokens()
    result = PushResult()

    if not tokens:
        print("⚠️  送信対象のデバイストークンがありません")
        result.errors.append("No registered devices")
        return result

    # Expoのペイロード形式
    messages = [
        {
            "to": token,
            "sound": "default",
            "title": title,
            "body": body,
            "badge": 1,
            "priority": "high" if severity == "high" else "normal",
            "data": {
                "incidentId": incident_id or str(int(time.time() * 1000)),
                "severity": severity,
                "emailBody": email_body or body,
                "title": title,
                "body": body,
            },
        }
        for token in tokens
    ]

    # Expoは1リクエスト100件まで → チャンク送信
    chunk_size = 100
    chunks = [messages[i : i + chunk_size] for i in range(0, len(messages), chunk_size)]

    async with httpx.AsyncClient(timeout=30) as client:
        for chunk in chunks:
            try:
                resp = await client.post(
                    EXPO_PUSH_URL,
                    json=chunk,
                    headers={
                        "Accept": "application/json",
                        "Content-Type": "application/json",
                    },
                )
                resp.raise_for_status()
                data = resp.json()

                for ticket in data.get("data", []):
                    if ticket.get("status") == "ok":
                        result.success += 1
                    else:
                        result.failed += 1
                        msg = ticket.get("message", "Unknown error")
                        result.errors.append(msg)
                        print(f"Push送信エラー: {msg}")

            except httpx.HTTPError as e:
                result.failed += len(chunk)
                result.errors.append(str(e))
                print(f"チャンク送信失敗: {e}")

    print(f"📨 Push通知送信完了: 成功{result.success}件 / 失敗{result.failed}件")
    return result
