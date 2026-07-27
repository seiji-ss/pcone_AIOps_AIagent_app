"""
APNs（Apple Push Notification service）への直接配信クライアント。

- トークンベース認証（.p8 Auth Key + ES256 JWT）を使用
- HTTP/2 で api.(sandbox.)push.apple.com に接続
- JWT は APNs の仕様上 20〜60 分で更新が必要なため、約50分キャッシュして再利用する
- 無効トークン（400 BadDeviceToken / 410 Unregistered）は呼び出し側で削除できるよう返す

参考: https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns
"""
from __future__ import annotations

import time
import jwt
import httpx
from dataclasses import dataclass, field

from app.backend.core.config import settings

# APNs エンドポイント（HTTP/2, ポート443）
_APNS_HOST_PROD = "https://api.push.apple.com"
_APNS_HOST_SANDBOX = "https://api.sandbox.push.apple.com"

# JWT は最大1時間有効。安全マージンを取り50分でローテーションする
_JWT_TTL_SEC = 50 * 60

# JWT のメモリキャッシュ
_cached_jwt: str | None = None
_cached_jwt_iat: float = 0.0


class APNsConfigError(RuntimeError):
    """APNs 設定（.p8 / Key ID / Team ID）が不足している場合に送出"""


def _ensure_configured() -> None:
    missing = []
    if not settings.load_apns_private_key():
        missing.append("APNS_KEY_P8 または APNS_KEY_PATH")
    if not settings.apns_key_id:
        missing.append("APNS_KEY_ID")
    if not settings.apns_team_id:
        missing.append("APNS_TEAM_ID")
    if not settings.apns_bundle_id:
        missing.append("APNS_BUNDLE_ID")
    if missing:
        raise APNsConfigError(
            "APNs 設定が不足しています: " + ", ".join(missing)
        )


def _get_jwt() -> str:
    """ES256 で署名した APNs 認証用 JWT を返す（キャッシュ付き）"""
    global _cached_jwt, _cached_jwt_iat
    now = time.time()
    if _cached_jwt and (now - _cached_jwt_iat) < _JWT_TTL_SEC:
        return _cached_jwt

    private_key = settings.load_apns_private_key()
    token = jwt.encode(
        {"iss": settings.apns_team_id, "iat": int(now)},
        private_key,
        algorithm="ES256",
        headers={"alg": "ES256", "kid": settings.apns_key_id},
    )
    _cached_jwt = token
    _cached_jwt_iat = now
    return token


def _host() -> str:
    return _APNS_HOST_SANDBOX if settings.apns_use_sandbox else _APNS_HOST_PROD


@dataclass
class ApnsSendResult:
    success: int = 0
    failed: int = 0
    errors: list[str] = field(default_factory=list)
    # 削除すべき無効トークン（BadDeviceToken / Unregistered など）
    invalid_tokens: list[str] = field(default_factory=list)


def _build_payload(
    title: str,
    body: str,
    severity: str,
    incident_id: str,
    email_body: str,
) -> dict:
    """APNs ペイロード（aps + カスタムデータ）を構築する

    ⚠️ カスタムデータは必ずトップレベルの ``body`` キー（オブジェクト）に入れること。
    iOS の expo-notifications はリモート通知の ``content.data`` に
    ``userInfo["body"]`` だけを渡す仕様のため（EXNotificationSerializer.m 参照）。
    兄弟キーとして置くとアプリ側の parseNotificationData から参照できず、
    severity 等が既定値（normal）にフォールバックしてしまう。
    """
    return {
        "aps": {
            "alert": {"title": title, "body": body},
            "sound": "default",
            "badge": 1,
            # alert を即時表示。重要なインシデントは割り込み可
            "interruption-level": "time-sensitive" if severity == "high" else "active",
        },
        # アプリ側 parseNotificationData が参照するカスタムフィールド。
        # expo-notifications(iOS) が content.data として取り出すのはこの "body" 配下のみ。
        "body": {
            "incidentId": incident_id,
            "severity": severity,
            "emailBody": email_body,
            "title": title,
            "body": body,
        },
    }


async def send_to_tokens(
    tokens: list[str],
    title: str,
    body: str,
    severity: str = "normal",
    incident_id: str | None = None,
    email_body: str | None = None,
) -> ApnsSendResult:
    """指定した APNs デバイストークン群に直接 Push 配信する"""
    _ensure_configured()

    result = ApnsSendResult()
    if not tokens:
        result.errors.append("No registered devices")
        return result

    incident_id = incident_id or str(int(time.time() * 1000))
    payload = _build_payload(title, body, severity, incident_id, email_body or body)
    auth = f"bearer {_get_jwt()}"
    base = _host()

    # apns-priority 10 = 即時配信 / apns-push-type alert = 通知表示
    headers = {
        "authorization": auth,
        "apns-topic": settings.apns_bundle_id,
        "apns-push-type": "alert",
        "apns-priority": "10",
        "apns-expiration": "0",  # 0 = 配信できなければ破棄（再試行しない）
    }

    # HTTP/2 で1コネクションを使い回し、各デバイスへ送信
    # verify=False は社内MITMプロキシ回避用（settings.apns_verify_ssl で切替）
    async with httpx.AsyncClient(
        http2=True, base_url=base, timeout=30, verify=settings.apns_verify_ssl
    ) as client:
        for token in tokens:
            try:
                resp = await client.post(
                    f"/3/device/{token}",
                    json=payload,
                    headers=headers,
                )
                if resp.status_code == 200:
                    result.success += 1
                    continue

                # エラー: APNs は JSON で {"reason": "..."} を返す
                result.failed += 1
                reason = ""
                try:
                    reason = resp.json().get("reason", "")
                except Exception:
                    reason = resp.text
                result.errors.append(f"{token[:8]}…: {resp.status_code} {reason}")

                # 無効トークンは削除対象として収集
                if resp.status_code in (400, 410) and reason in (
                    "BadDeviceToken",
                    "Unregistered",
                    "DeviceTokenNotForTopic",
                ):
                    result.invalid_tokens.append(token)

                print(f"APNs送信エラー {token[:8]}…: {resp.status_code} {reason}")

            except httpx.HTTPError as e:
                result.failed += 1
                result.errors.append(f"{token[:8]}…: {e}")
                print(f"APNs送信失敗 {token[:8]}…: {e}")

    print(
        f"📨 APNs配信完了: 成功{result.success}件 / 失敗{result.failed}件 "
        f"(host={'sandbox' if settings.apns_use_sandbox else 'production'})"
    )
    return result
