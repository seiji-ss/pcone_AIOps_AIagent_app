"""
push_service の純粋なロジックのユニットテスト。
外部通信を伴わない関数（トークンの登録・バリデーション）を直接検証する。
"""
from app.backend.services import push_service


def test_valid_token_is_registered():
    """正しい形式（ExponentPushToken[...]）のトークンは登録される。"""
    push_service.register_token("ExponentPushToken[abc123]")
    assert "ExponentPushToken[abc123]" in push_service.get_tokens()


def test_invalid_token_is_rejected():
    """形式が不正なトークンは登録されない（防御的バリデーション）。"""
    push_service.register_token("invalid-token")
    assert push_service.get_tokens() == []


def test_duplicate_token_registered_once():
    """同じトークンを2回登録しても、ストアはset型なので重複しない。"""
    push_service.register_token("ExponentPushToken[dup]")
    push_service.register_token("ExponentPushToken[dup]")
    assert len(push_service.get_tokens()) == 1