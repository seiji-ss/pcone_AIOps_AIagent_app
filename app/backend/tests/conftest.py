"""
テスト共通設定（fixture）。

ポイント:
  デモ用テストでは「外部サービス（AWS Bedrock / Expo Push）を一切呼ばない」。
  外部呼び出しは全てモック（偽物）に差し替え、自分のコードのロジックだけを検証する。
  → ネット接続・AWS認証・課金が不要。CIでもローカルでも同じ結果になる。
"""
import pytest
from fastapi.testclient import TestClient

from app.backend.main import app
from app.backend.services import push_service
from app.backend.routers import notify


@pytest.fixture
def client() -> TestClient:
    """FastAPIアプリに対してHTTPリクエストを送れるテストクライアント。"""
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_token_store():
    """
    各テストの前後でインメモリの状態（デバイストークン / 通知キュー）を必ず空にする。
    （テスト間で状態が漏れて結果が変わるのを防ぐ = テストの独立性を担保）
    """
    push_service._device_tokens.clear()
    notify._queue.clear()
    yield
    push_service._device_tokens.clear()
    notify._queue.clear()