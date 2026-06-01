import json
import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import APIRouter, HTTPException
from app.backend.models.schemas import ChatRequest, ChatResponse
from app.backend.core.config import settings

router = APIRouter()

# 認証情報は boto3 の標準クレデンシャルチェーンで解決する
#   ローカル開発: ~/.aws/credentials（aws configure）
#   本番環境（EC2/ECS/Lambda）: IAM ロール
# どちらもコード変更なしで自動的に切り替わる
bedrock = boto3.client(
    service_name="bedrock-runtime",
    region_name=settings.aws_region,
)

MODEL_ID = settings.bedrock_model_id

SYSTEM_PROMPT = """あなたはカスタマーサポート担当のAIアシスタントです。
ユーザーの問題を親切・丁寧・迅速に解決することが役割です。
日本語で回答してください。
わからない場合は正直に伝え、必要に応じて担当者への引き継ぎを提案してください。"""


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """AWS Bedrock経由でClaudeにメッセージを送信して返答を返す"""
    if not request.messages:
        raise HTTPException(status_code=400, detail="messages is required")

    payload = {
        "system": [{"text": SYSTEM_PROMPT}],
        "messages": [
            {"role": m.role, "content": [{"text": m.content}]}
            for m in request.messages
        ],
        "inferenceConfig": {
            "maxTokens": 1024,
            "temperature": 0.7,
        },
    }

    try:
        response = bedrock.converse(
            modelId=MODEL_ID,
            **payload,
        )
        text = response["output"]["message"]["content"][0]["text"]
        return ChatResponse(content=text)

    except ClientError as e:
        code = e.response["Error"]["Code"]
        msg  = e.response["Error"]["Message"]
        raise HTTPException(status_code=502, detail=f"Bedrock ClientError [{code}]: {msg}")
    except BotoCoreError as e:
        raise HTTPException(status_code=502, detail=f"Bedrock error: {e}")