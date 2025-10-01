# Streamlit Chat App (UI/Logic 分離)

このプロジェクトは、Streamlit で生成 AI チャット UI を提供し、AI 呼び出し等の機能ロジックを別モジュールに分離した最小構成です。

## 構成

- `app/main.py`: Streamlit エントリーポイント（UI 層）
- `app/services/ai_client.py`: 生成 AI クライアントの抽象化（機能層）
- `app/services/chat_service.py`: チャット履歴や UI との橋渡し（機能層）
- `requirements.txt`: 依存関係

## 使い方

1. 依存関係のインストール

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt
```

2. 実行

```bash
streamlit run app/main.py
```

3. 環境変数/.env（例）

- `.env.example` を `.env` にコピーして編集
- 主なキー:
  - `AI_PROVIDER` (echo|openai)
  - `AI_MODEL` (例: gpt-4o-mini)
  - `OPENAI_API_KEY` (openai 利用時)
  - 任意: `OPENAI_BASE_URL`, `OPENAI_ORG_ID`, `AI_TEMPERATURE`, `AI_MAX_TOKENS`

## カスタマイズ

- OpenAI や他 LLM への接続は `app/services/ai_client.py` の `AIClient` 実装を差し替え。
- チャット UI の見た目・入出力形式は `app/main.py` を編集。

## 貢献 (Contributing)

貢献いただける場合は、`CONTRIBUTING.md` と `CODE_OF_CONDUCT.md` をご確認ください。Issue/PR テンプレートも用意しています。

## セキュリティ

脆弱性の報告手順は `SECURITY.md` を参照してください。公開 Issue で機密情報を共有しないでください。

## ライセンス

本プロジェクトは MIT License です。詳細は `LICENSE` を参照してください。
