from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Bedrock API キー（短期・長期どちらでも可）
    bedrock_api_key: str
    #aws_access_key_id: str
    #aws_secret_access_key: str

    aws_region: str = "ap-northeast-1"
    bedrock_model_id: str = "jp.anthropic.claude-sonnet-4-5-20250929-v1:0"
    port: int = 3000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()  # type: ignore[call-arg]