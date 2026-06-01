"""/api/devices のテスト（トークン登録 / 件数取得）。外部通信なし。"""


def test_register_valid_token(client):
    """正しいトークンを登録すると201で返り、件数が1になる。"""
    res = client.post(
        "/api/devices",
        json={"token": "ExponentPushToken[xyz]", "platform": "ios"},
    )
    assert res.status_code == 201
    assert res.json()["platform"] == "ios"

    count = client.get("/api/devices/count")
    assert count.json()["count"] == 1


def test_register_invalid_platform_returns_422(client):
    """platformが 'ios'/'android' 以外なら422。"""
    res = client.post(
        "/api/devices",
        json={"token": "ExponentPushToken[xyz]", "platform": "windows"},
    )
    assert res.status_code == 422


def test_count_starts_at_zero(client):
    """登録前は件数0（fixtureでストアが毎回リセットされている確認）。"""
    res = client.get("/api/devices/count")
    assert res.json()["count"] == 0