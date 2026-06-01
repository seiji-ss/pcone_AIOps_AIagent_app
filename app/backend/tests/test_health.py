"""ヘルスチェック: サーバーが起動して応答するか（最も基本的な疎通確認）。"""


def test_health_returns_ok(client):
    res = client.get("/health")

    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "timestamp" in body