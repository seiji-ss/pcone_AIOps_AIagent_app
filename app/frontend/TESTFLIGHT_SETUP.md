# TestFlight 配信手順（EAS Cloud build + eas submit）

対象: `app/frontend`（Expo SDK51 / bundle ID `jp.co.nttpc.pcone.aiops.aiagent`）
前提環境: 社内MITMプロキシ下。EAS/Apple 通信は `NODE_TLS_REJECT_UNAUTHORIZED=0` を付けて実行する。

> ⚠️ 重要な前提: 既存 `credentials/AIOps_App_Profile.mobileprovision` は **Ad Hoc配布用**で TestFlight では使えない。
> 配布証明書 `key.p12`（Apple Distribution証明書）は App Store 配信でも再利用可能。
> App Store用プロビジョニングプロファイルは新規に必要 → EAS に自動生成させる（手順5）。

---

## 0. 全EASコマンド共通のプロキシ回避

MITMプロキシで証明書検証が詰まるため、以下を毎回コマンド先頭に付ける:

```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 eas <...>
```

シェルセッション単位でまとめて設定してもよい:

```bash
export NODE_TLS_REJECT_UNAUTHORIZED=0
```

---

## 1. EAS ログイン

```bash
cd app/frontend
NODE_TLS_REJECT_UNAUTHORIZED=0 eas whoami   # 未ログインなら↓
NODE_TLS_REJECT_UNAUTHORIZED=0 eas login    # owner: seiji_aiops のアカウントで
```

`unable to get local issuer certificate` が出たら 手順0 の env が効いているか確認。

---

## 2. App Store Connect API Key の作成（submit 用）

`eas submit` が .ipa をアップロードするための鍵。※APNs用の `AuthKey_8Q7U42N8R8.p8` とは別物。

1. https://appstoreconnect.apple.com/ → **Users and Access** → **Integrations** タブ → **App Store Connect API**（Team Keys）
2. **Generate API Key** → 名前を付け、**Access = App Manager** を選択
3. 生成後に表示される以下を控える:
   - **Key ID**（例: `ABC123DEF4`）
   - **Issuer ID**（UUID形式、ページ上部）
4. **Download API Key**（`.p8`。ダウンロードは1回のみ）→ `app/frontend/credentials/AscApiKey.p8` に配置

> `.p8` と `.p12` は `.gitignore` 済みか必ず確認（鍵をコミットしない）。

`eas.json` の `submit.production.ios` は Key ID / Issuer ID / 鍵パスを **環境変数参照**（`$ASC_*`）にしてある（コミットに実値を含めないため）。実値は gitignore 済みの `credentials/asc.env` に記載する:

```bash
# credentials/asc.env
export ASC_API_KEY_PATH="./credentials/AscApiKey.p8"
export ASC_API_KEY_ID="＜Key ID＞"
export ASC_API_KEY_ISSUER_ID="＜Issuer ID＞"
```

> eas-cli は iOS submit の `ascApiKeyPath` / `ascApiKeyId` / `ascApiKeyIssuerId` のみ `$VAR` 展開に対応（`ascAppId` は非対応だが公開IDなので `eas.json` に直書きでOK）。展開元は実行時のシェル環境変数なので、submit 前に下記で読み込む:
>
> ```bash
> source credentials/asc.env
> ```

---

## 3. App Store Connect にアプリレコードを作成

bundle ID 発行済み ≠ アプリレコード作成済み。未作成なら:

1. App Store Connect → **My Apps** → **＋** → **New App**
2. Platform: iOS / Name: 任意 / Primary Language / Bundle ID: `jp.co.nttpc.pcone.aiops.aiagent` を選択 / SKU: 任意
3. 作成する（TestFlightだけなら価格・スクショ等の申請情報は不要）

---

## 4. バージョン設定の確認

`app.json` の `expo.version`（= マーケティングバージョン `1.0.0`）はそのままでOK。
ビルド番号（`buildNumber`）は `eas.json` の `autoIncrement: true` で EAS が自動採番するため手動指定不要。

---

## 5. iOS 認証情報のセットアップ（App Store用プロファイルを生成）

production ビルドは App Store 配布用の証明書＋プロファイルが必要。EAS に管理させる:

```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 eas credentials
```

対話で:
- Platform: **iOS**
- Profile: **production**
- 「Set up credentials for App Store」を選択
- Apple 認証は **App Store Connect API Key を使用**（手順2の鍵。Apple ID/2FAをCLIに通さずに済み、プロキシ環境で安定）
- Distribution Certificate: 既存の Apple Distribution 証明書を再利用（無ければ新規生成でも可）
- Provisioning Profile: **App Store 用を新規生成**（EAS が自動作成）

> この手順を飛ばして手順6の build 時にまとめて対話生成させることも可能。

---

## 6. production ビルド（EAS Cloud）

```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 eas build --platform ios --profile production
```

- クラウドでビルドが走る（Mac不要）。完了まで数分〜十数分。
- 完了すると `.ipa` の URL が表示される。

---

## 7. TestFlight へアップロード（submit）

```bash
source credentials/asc.env   # $ASC_* を読み込む（未読込だと認証エラー）
NODE_TLS_REJECT_UNAUTHORIZED=0 eas submit --platform ios --profile production --latest
```

- `--latest` で直近ビルドを対象にする。
- 手順2のAPI Keyでアップロードされる（`eas.json` は `$ASC_*` を参照）。
- 完了後、App Store Connect の **TestFlight** タブに現れる。

---

## 8. TestFlight での配信

1. App Store Connect → 対象アプリ → **TestFlight** タブ
2. ビルドが「処理中（Processing）」→ 数分〜数十分で完了
3. **輸出コンプライアンス**: `app.json` で `ITSAppUsesNonExemptEncryption: false` 設定済みのため質問はスキップされる想定
4. **内部テスター（Internal Testing）**:
   - 「Internal Testing」グループにテスターを追加（App Store Connectのユーザーである必要あり、最大100名）
   - 追加後、TestFlightアプリに招待が届く → インストール可能
5. 外部テスター（社外100名超）を使う場合は Beta App Review が必要（内部テスターは審査不要）

---

## トラブルシュート

| 症状 | 対処 |
|------|------|
| `unable to get local issuer certificate` | 手順0 の `NODE_TLS_REJECT_UNAUTHORIZED=0` を付ける |
| build で「No matching profile」 | 手順5を実行しApp Store用プロファイルを生成 |
| submit で認証エラー | `source credentials/asc.env` 済みか、`$ASC_*`（Key ID / Issuer ID / `.p8`パス）の値を再確認 |
| TestFlightに出ない | Processing中か確認。数十分待つ |
| Invalid binary（Missing compliance） | `ITSAppUsesNonExemptEncryption` が app.json に有るか確認 |
