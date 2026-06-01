"""
/api/notify のテスト。
Expo Push への実送信（send_push_notification）はモックに差し替える。
→ 「通知サービスが成功/失敗を返したら、APIは件数を正しく集計して返すか」を検証。
"""
from unittest.mock import patch, AsyncMock
from app.backend.services.push_service import PushResult


def test_notify_aggregates_push_result(client):
    """正常系: push_serviceの結果(success=2)がレスポンスに反映される。"""
    fake = AsyncMock(return_value=PushResult(success=2, failed=0, errors=[]))
    with patch("app.backend.routers.notify.send_push_notification", fake):
        res = client.post(
            "/api/notify",
            json={"title": "障害発生", "body": "サービスA停止", "severity": "high"},
        )

    assert res.status_code == 200
    body = res.json()
    assert body["success"] == 2
    assert body["failed"] == 0


def test_notify_reports_failures(client):
    """異常系: 送信失敗(failed=1)もそのまま件数とerrorsに反映される。"""
    fake = AsyncMock(return_value=PushResult(success=0, failed=1, errors=["DeviceNotRegistered"]))
    with patch("app.backend.routers.notify.send_push_notification", fake):
        res = client.post(
            "/api/notify",
            json={"title": "t", "body": "b"},
        )

    body = res.json()
    assert body["failed"] == 1
    assert "DeviceNotRegistered" in body["errors"]


def test_notify_then_pending_returns_queued_item(client):
    """通知を受けると内部キューに積まれ、/pending で取り出せる(取り出すと空になる)。"""
    fake = AsyncMock(return_value=PushResult(success=1, failed=0, errors=[]))
    with patch("app.backend.routers.notify.send_push_notification", fake):
        client.post("/api/notify", json={"title": "障害", "body": "詳細"})

    pending = client.get("/api/notify/pending").json()
    assert len(pending["notifications"]) == 1
    assert pending["notifications"][0]["title"] == "障害"

    # 2回目は空（取り出し時にクリアされる仕様の確認）
    assert client.get("/api/notify/pending").json()["notifications"] == []