from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv  # type: ignore[import-not-found]
except Exception:  # 型チェッカや未インストール環境向けのフォールバック
    def load_dotenv(_path=None):  # type: ignore
        return False

# 1) .env 読み込み（プロジェクトルート基準）
ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT / ".env"
load_dotenv(ENV_PATH)  # 既に読み込まれていてもOK


@dataclass(frozen=True)
class Settings:
    ai_provider: str
    ai_model: str
    openai_api_key: str | None
    openai_base_url: str | None
    openai_org_id: str | None
    ai_temperature: float | None
    ai_max_tokens: int | None

    @staticmethod
    def load() -> "Settings":
        return Settings(
            ai_provider=os.getenv("AI_PROVIDER", "echo"),
            ai_model=os.getenv("AI_MODEL", "gpt-4o-mini"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            openai_base_url=os.getenv("OPENAI_BASE_URL"),
            openai_org_id=os.getenv("OPENAI_ORG_ID"),
            ai_temperature=float(os.getenv("AI_TEMPERATURE")) if os.getenv(
                "AI_TEMPERATURE") else None,
            ai_max_tokens=int(os.getenv("AI_MAX_TOKENS")) if os.getenv(
                "AI_MAX_TOKENS") else None,
        )


# シングルトン的に一度だけロード
settings = Settings.load()
