from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 認証情報は boto3 の標準チェーンで解決する
    # （ローカル: ~/.aws/credentials, 本番: IAM ロール）
    aws_region: str = "ap-northeast-1"
    bedrock_model_id: str = "jp.anthropic.claude-sonnet-4-5-20250929-v1:0"
    port: int = 3000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()  # type: ignore[call-arg]