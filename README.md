# Customer Support App - Backend (Python / FastAPI)

## 📁 構成

```
backend/
├── app/
│   ├── main.py              # FastAPIエントリーポイント
│   ├── routers/
│   │   ├── chat.py          # Claude APIプロキシ
│   │   ├── devices.py       # デバイストークン登録
│   │   └── notify.py        # Push通知送信
│   ├── services/
│   │   └── push_service.py  # Expo Push通知ロジック
│   ├── models/
│   │   └── schemas.py       # Pydanticスキーマ
│   └── core/
│       └── config.py        # 環境変数設定
├── requirements.txt
├── .env.example
└── Dockerfile               # (オプション) コンテナ化
```

## 🚀 セットアップ

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # 環境変数を設定
uvicorn app.main:app --reload --port 3000
```

## 📄 APIドキュメント

起動後、以下のURLで自動生成されたSwagger UIを確認できます：
- http://localhost:3000/docs

## ⚙️ 環境変数 (.env)

```
ANTHROPIC_API_KEY=your_anthropic_api_key_here
PORT=3000
```

## 📡 エンドポイント

| Method | Path | 説明 |
|--------|------|------|
| POST | /api/chat | Claude APIチャット |
| POST | /api/devices | デバイストークン登録 |
| POST | /api/notify | Push通知送信（既存サーバーから呼ぶ） |
| GET  | /api/devices/count | 登録デバイス数確認 |
| GET  | /health | ヘルスチェック |

## 📨 既存サーバーからの通知送信例

```bash
curl -X POST http://localhost:3000/api/notify \
  -H "Content-Type: application/json" \
  -d '{
    "title": "インシデント発生",
    "body": "サービスAが停止しました",
    "severity": "high",
    "incident_id": "INC-001",
    "email_body": "メール本文全文..."
  }'
```
