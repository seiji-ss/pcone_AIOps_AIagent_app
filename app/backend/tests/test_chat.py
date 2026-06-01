"""
/api/chat のテスト。
AWS Bedrock は本物を呼ばず、bedrock.converse をモックに差し替える。
→ 「Bedrockが○○を返したら、APIは××を返す」という自分側のロジックだけを検証。
"""
from unittest.mock import patch
from botocore.exceptions import ClientError


# Bedrockのconverseが返す正常レスポンスの形を模した偽データ
FAKE_BEDROCK_OK = {
    "output": {
        "message": {
            "content": [{"text": "お問い合わせありがとうございます。確認いたします。"}]
        }
    }
}


def test_chat_returns_assistant_reply(client):
    """正常系: Bedrockの応答テキストがそのままcontentで返る。"""
    with patch("app.backend.routers.chat.bedrock.converse", return_value=FAKE_BEDROCK_OK):
        res = client.post(
            "/api/chat",
            json={"messages": [{"role": "user", "content": "パスワードを忘れました"}]},
        )

    assert res.status_code == 200
    assert res.json()["content"] == "お問い合わせありがとうございます。確認いたします。"


def test_chat_empty_messages_returns_400(client):
    """異常系: messagesが空ならBedrockを呼ぶ前に400で弾く。"""
    res = client.post("/api/chat", json={"messages": []})
    assert res.status_code == 400


def test_chat_bedrock_clienterror_returns_502(client):
    """異常系: Bedrockがエラーを返したら502に変換して返す。"""
    error = ClientError(
        error_response={"Error": {"Code": "ThrottlingException", "Message": "rate exceeded"}},
        operation_name="Converse",
    )
    with patch("app.backend.routers.chat.bedrock.converse", side_effect=error):
        res = client.post(
            "/api/chat",
            json={"messages": [{"role": "user", "content": "test"}]},
        )

    assert res.status_code == 502
    assert "ThrottlingException" in res.json()["detail"]


def test_chat_invalid_role_returns_422(client):
    """バリデーション: roleが許可外の値ならpydanticが422で弾く。"""
    res = client.post(
        "/api/chat",
        json={"messages": [{"role": "system", "content": "x"}]},
    )
    assert res.status_code == 422