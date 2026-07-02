from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Bedrock API キー（= boto3 の aws_session_token として使用）。
    # 未設定なら None となり、boto3 が ~/.aws/credentials / IAMロール等の
    # 標準クレデンシャルチェーンで認証する。push通知検証時は不要。
    bedrock_api_key: str | None = None
    #aws_access_key_id: str
    #aws_secret_access_key: str

    aws_region: str = "ap-northeast-1"
    bedrock_model_id: str = "jp.anthropic.claude-sonnet-4-5-20250929-v1:0"
    port: int = 3000

    # ── APNs（Apple Push Notification service）─────────────
    # トークンベース認証（.p8 Auth Key）用の設定。
    # apns_key_p8 に .p8 の中身を直接入れるか、apns_key_path にファイルパスを指定する。
    apns_key_p8: str | None = None        # -----BEGIN PRIVATE KEY----- ... の本文
    apns_key_path: str | None = None      # 例: ./secrets/AuthKey_ABC123DEFG.p8
    apns_key_id: str | None = None        # Auth Key の Key ID（10桁）
    apns_team_id: str | None = None       # Apple Developer の Team ID（10桁）
    apns_bundle_id: str = "com.yourcompany.customersupport"  # apns-topic（アプリのBundle ID）
    apns_use_sandbox: bool = True         # 開発ビルド=True / 本番・TestFlight=False
    # 社内TLSインスペクション(MITMプロキシ)下で APNs への HTTPS が
    # CERTIFICATE_VERIFY_FAILED になる場合に false にして検証を無効化する。
    # ⚠️ 開発・検証用の回避策。本番では true（または社内CAバンドルを使用）。
    apns_verify_ssl: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def load_apns_private_key(self) -> str | None:
        """.p8 の秘密鍵本文を返す（apns_key_p8 優先、無ければ apns_key_path から読み込む）"""
        if self.apns_key_p8:
            # .env の1行に \n をエスケープして入れているケースを救済
            return self.apns_key_p8.replace("\\n", "\n")
        if self.apns_key_path:
            with open(self.apns_key_path, "r", encoding="utf-8") as f:
                return f.read()
        return None


settings = Settings()  # type: ignore[call-arg]