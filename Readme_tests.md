# テストの実行方法

プロジェクトルート（`uvicorn app.backend.main:app` を叩くのと同じ階層 = `app_dev/`）で実行します。

## セットアップ
```bash
pip install -r requirements-test.txt
```

## 配置
```
app_dev/
├── pytest.ini                    ← ここに置く
└── app/
    └── backend/
        └── tests/                ← test_*.py と conftest.py をここに置く
            ├── __init__.py       ← 空ファイルを忘れずに
            ├── conftest.py
            ├── test_health.py
            ├── test_chat.py
            ├── test_devices.py
            ├── test_notify.py
            └── test_push_service.py
```

## 実行
```bash
# 全テスト
pytest

# 特定ファイルだけ
pytest app/backend/tests/test_chat.py

# 詳細表示
pytest -v
```

## デモ用テストの特徴
- AWS Bedrock も Expo Push も **実際には呼びません**（モックに差し替え）。
- そのため **ネット接続・AWS認証・課金が一切不要**。どの環境でも同じ結果になります。
- 検証対象は「自分のコードのロジック」（入力バリデーション・エラー変換・件数集計など）。