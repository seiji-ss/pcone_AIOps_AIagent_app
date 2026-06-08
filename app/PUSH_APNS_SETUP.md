# APNs Push通知 セットアップ手順（実機 / sandbox）

このアプリの Push 通知は **APNs（Apple Push Notification service）へ直接配信** する方式です。
Expo Push Service を経由せず、バックエンド（FastAPI）が `.p8` トークン認証で
`api.sandbox.push.apple.com`（開発ビルド）へ HTTP/2 で送信します。

```
既存サーバー ──POST /api/notify──▶ FastAPI ──HTTP/2 + JWT(.p8)──▶ APNs ──▶ 実機(iOS)
                                       ▲
                  端末起動時に POST /api/devices で APNsデバイストークンを登録
```

> **重要:** APNs 直接配信は **Expo Go では動きません**。自分の Bundle ID と Push 権限を
> 持つ **development build（実機）** が必須です（下記 STEP 4）。

---

## STEP 0. 事前に必要なもの

- **Apple Developer Program** メンバーシップ（年間 $99 / 法人可）
- 実機 iPhone（シミュレータはリモートPush不可。**必ず実機**）
- macOS + Xcode（ローカルビルドする場合）または EAS アカウント

---

## STEP 1. Apple Developer Portal での準備（詳細）

### 1-1. App ID（Bundle ID）を登録し Push を有効化
1. https://developer.apple.com/account → **Certificates, Identifiers & Profiles**
2. **Identifiers** → ＋ → **App IDs** → **App** を選択
3. **Bundle ID**（Explicit）を入力。例: `com.yourcompany.customersupport`
   - ⚠️ これを `app.json` の `ios.bundleIdentifier` と `.env` の `APNS_BUNDLE_ID` に
     **完全一致** させること
4. **Capabilities** で **Push Notifications** にチェック → Continue → Register

### 1-2. APNs Auth Key（.p8）を作成 ← これが「APNs方式」の鍵
1. **Keys** → ＋（Create a key）
2. 名前を入力（例: `CustomerSupport APNs Key`）
3. **Apple Push Notifications service (APNs)** にチェック → Continue → Register
4. **Download** で `AuthKey_XXXXXXXXXX.p8` を取得
   - ⚠️ **ダウンロードは1回だけ**。紛失したら再発行になるので安全に保管
   - ファイル名の `XXXXXXXXXX`（10桁）が **Key ID** = `APNS_KEY_ID`
5. このキーは **1つで sandbox / production 両対応**、複数アプリで共用可

### 1-3. Team ID を確認
- Membership ページ（または右上アカウント）に表示される **10桁の Team ID** = `APNS_TEAM_ID`

> ここまでで `.p8 ファイル` / `Key ID` / `Team ID` / `Bundle ID` の4点が揃います。

---

## STEP 2. バックエンドの設定

### 2-1. 依存インストール
```bash
cd /Users/seiji/dev/app_aiagent/app_dev
./venv/bin/pip install -r requirements.txt
# 追加分: httpx[http2] / pyjwt / cryptography
```

### 2-2. .p8 を配置
```bash
mkdir -p secrets
mv ~/Downloads/AuthKey_XXXXXXXXXX.p8 secrets/
# secrets/ と *.p8 は .gitignore 済み（絶対にコミットしない）
```

### 2-3. `.env` に追記（`.env.apns.example` を参照）
```dotenv
APNS_KEY_PATH=./secrets/AuthKey_XXXXXXXXXX.p8
APNS_KEY_ID=XXXXXXXXXX
APNS_TEAM_ID=1A2B3C4D5E
APNS_BUNDLE_ID=com.yourcompany.customersupport
APNS_USE_SANDBOX=true     # 開発ビルドは true
```

### 2-4. サーバー起動
```bash
./venv/bin/uvicorn app.backend.main:app --host 0.0.0.0 --port 3000 --reload
```

---

## STEP 3. フロントエンド（app.json）の確認

`app/frontend/app.json`:
- `expo.ios.bundleIdentifier` を **STEP 1-1 の Bundle ID と一致** させる
- `expo-notifications` プラグインの `aps-environment` entitlement は
  **EAS / prebuild がビルド種別から自動付与**（development build → `development`）
- ⚠️ プラグインが参照する `./assets/notification-icon.png` が無い場合はビルドが失敗します。
  アイコン画像（96x96 程度の透過PNG）を `app/frontend/assets/` に置くか、
  使わないなら app.json の `expo-notifications` の `"icon"` 行を削除してください。

---

## STEP 4. development build を実機にインストール

APNs を使うネイティブビルドが必要です。どちらかで実施します。

### 方法A: EAS Build（クラウド / 推奨）
```bash
cd app/frontend
npm i -g eas-cli
eas login
eas build:configure          # 既に eas.json あり
eas build --profile development --platform ios
# ビルド完了後、表示されるQR/リンクから実機にインストール（要 Apple アカウント登録端末）
```
- 実機の UDID 登録を求められたら指示に従う（internal distribution）

### 方法B: ローカル（Xcode / 社内プロキシ環境向け）
```bash
cd app/frontend
npx expo prebuild --platform ios     # ネイティブ ios/ プロジェクト生成
npx expo run:ios --device            # 接続した実機を選択してビルド・インストール
```
- Xcode で `Signing & Capabilities` に **Push Notifications** が付くことを確認
- Apple Developer アカウントを Xcode に追加しておくこと

> Expo SDK 51 + 社内プロキシでは `--offline` 等の回避策が必要な場合があります（過去メモ参照）。

---

## STEP 5. 動作確認

1. ビルドしたアプリを実機で起動 → 通知許可ダイアログで **許可**
2. バックエンドのログに `✅ APNsトークン登録: xxxxxxxx…` が出れば登録成功
   - 登録数の確認: `curl http://localhost:3000/api/devices/count`
3. テスト送信:
```bash
curl -X POST http://localhost:3000/api/notify \
  -H "Content-Type: application/json" \
  -d '{
    "title": "インシデント発生",
    "body": "サービスAが応答していません",
    "severity": "high",
    "incident_id": "INC-001",
    "email_body": "監視システムからの詳細メール本文..."
  }'
```
4. 実機に通知が届けば成功。レスポンスの `success` が1以上であることを確認

---

## トラブルシューティング

| 症状 / reason | 原因と対処 |
|---|---|
| `503 APNs 設定が不足しています` | `.env` の APNS_* が未設定。STEP 2-3 を確認 |
| `BadDeviceToken` | sandbox/production の不一致。開発ビルドなら `APNS_USE_SANDBOX=true` |
| `TopicDisallowed` / `DeviceTokenNotForTopic` | `APNS_BUNDLE_ID` がアプリの Bundle ID と不一致 |
| `InvalidProviderToken` (403) | Key ID / Team ID / .p8 の組み合わせ誤り。STEP 1 を再確認 |
| `Unregistered` (410) | アプリ削除等で無効化。バックエンドが自動的にトークン削除 |
| トークンが登録されない | Expo Go で実行していないか確認（development build 必須） |
| 通知が来ない（エラーなし） | 端末の通知設定 / 機内モード / フォアグラウンド表示設定を確認 |

### sandbox と production の切り替え
- **開発ビルド（eas development / expo run:ios）** → `APNS_USE_SANDBOX=true`
- **TestFlight / App Store / Ad Hoc 配布** → `APNS_USE_SANDBOX=false`
- 同じ `.p8` キーで両方に使えます（切り替えは `.env` のフラグのみ）。
