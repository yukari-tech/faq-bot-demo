"""
FAQ自動応答ボット デモ
======================
Claude APIを使って、店舗・サービスのFAQに基づいた問い合わせ自動応答を行うデモアプリです。

起動方法:
    uvicorn app.main:app --reload

環境変数:
    ANTHROPIC_API_KEY - Anthropic の APIキー (.env に設定してください)
"""

import json
import os
from pathlib import Path

from anthropic import Anthropic
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
FAQ_PATH = BASE_DIR / "data" / "faq.json"
STATIC_INDEX = BASE_DIR / "static" / "index.html"

MODEL_NAME = "claude-sonnet-5"

app = FastAPI(title="FAQ自動応答ボット デモ")


def load_faq() -> list[dict]:
    with open(FAQ_PATH, encoding="utf-8") as f:
        return json.load(f)


def build_system_prompt(faq_items: list[dict]) -> str:
    faq_text = "\n".join(
        f"Q: {item['question']}\nA: {item['answer']}" for item in faq_items
    )
    return (
        "あなたはあるオンラインショップのカスタマーサポート担当です。\n"
        "以下のFAQに書かれている内容だけを根拠にして、お客様の質問に日本語で簡潔に答えてください。\n"
        "FAQに書かれていない内容を聞かれた場合は、憶測で答えずに"
        "「恐れ入りますが、その内容につきましてはサポート窓口までお問い合わせください」"
        "と案内してください。\n\n"
        f"--- FAQ ---\n{faq_text}\n--- FAQここまで ---"
    )


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str


@app.get("/")
def index():
    return FileResponse(STATIC_INDEX)


@app.get("/api/faq")
def get_faq():
    return load_faq()


@app.post("/api/ask", response_model=AskResponse)
def ask(payload: AskRequest):
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="question は必須です")

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail=(
                "ANTHROPIC_API_KEY が設定されていません。"
                ".env ファイルに設定してください(.env.example を参照)。"
            ),
        )

    faq_items = load_faq()
    system_prompt = build_system_prompt(faq_items)

    client = Anthropic(api_key=api_key)
    message = client.messages.create(
        model=MODEL_NAME,
        max_tokens=500,
        system=system_prompt,
        messages=[{"role": "user", "content": question}],
    )

    answer_text = "".join(
        block.text for block in message.content if block.type == "text"
    )
    return AskResponse(answer=answer_text)
