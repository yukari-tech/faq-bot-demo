# FAQ自動応答ボット デモ

Claude APIを使って、店舗・サービスのFAQに基づいた問い合わせ自動応答を行うデモアプリです。
生成AIを使った業務自動化(問い合わせ対応・カスタマーサポート)の実装サンプルとして作成しました。

## できること

- あらかじめ用意したFAQ(`data/faq.json`)の内容だけを根拠に、お客様の質問にAIが自動で回答します
- FAQに載っていない質問には、憶測で答えずに「サポート窓口へ」と案内します(ハルシネーション対策)
- FastAPI製のシンプルなチャットUI付きで、その場で動作を確認できます

このリポジトリのFAQはサンプルの架空オンラインショップ向けですが、`data/faq.json`を差し替えるだけで、どんな業種のFAQ対応にも応用できます。

## セットアップ

```bash
git clone <このリポジトリのURL>
cd faq-bot-demo
uv sync

cp .env.example .env
# .env を開いて ANTHROPIC_API_KEY に自分のAPIキーを設定してください

uv run uvicorn app.main:app --reload
```

依存関係の管理には [uv](https://docs.astral.sh/uv/) を使用しています。`uv sync` で `pyproject.toml` に基づいた仮想環境が自動的に作成されます。

起動後、ブラウザで http://localhost:8000 を開くとチャットUIが表示されます。

## APIとして直接呼び出す場合

```bash
curl -X POST http://localhost:8000/api/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "返品できますか？"}'
```

## 技術構成

- Python / FastAPI（パッケージ管理: uv）
- Anthropic Claude API (`claude-sonnet-5`)
- フロントエンドはReact(CDN読み込み、ビルド不要)

## 補足

これはポートフォリオ・提案用のデモです。実際の案件では、FAQデータの量や更新頻度に応じて、検索(RAG)やベクトルDBの導入もご提案可能です。
