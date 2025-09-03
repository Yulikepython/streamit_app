from __future__ import annotations

import os
import json
from dataclasses import dataclass
from typing import Iterable, List, Optional

import httpx

# 1メッセージの型（UI層には依存しない）


@dataclass
class AIMessage:
    role: str  # "user" | "assistant" | "system"
    content: str


class AIClient:
    """
    生成AIクライアントの抽象化。最小限：
    - send(messages): 同期一括応答
    - stream(messages): 応答のストリーム（チャンク文字列のイテレータ）

    provider="echo" の場合はダミー応答。
    provider="openai" の場合はOpenAI互換API（環境変数 OPENAI_API_KEY 必須）。
    """

    def __init__(self, provider: str = "echo", api_key: Optional[str] = None, model: Optional[str] = None,
                 *, base_url: Optional[str] = None, org_id: Optional[str] = None,
                 temperature: Optional[float] = None, max_tokens: Optional[int] = None):
        self.provider = provider
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self.org_id = org_id
        self.temperature = temperature
        self.max_tokens = max_tokens

    # ---- 同期応答 ----
    def send(self, messages: List[AIMessage]) -> str:
        if self.provider == "echo":
            last_user = next((m.content for m in reversed(
                messages) if m.role == "user"), "")
            return f"Echo: {last_user}"
        elif self.provider == "openai":
            return self._send_openai(messages)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    # ---- ストリーム応答 ----
    def stream(self, messages: List[AIMessage]) -> Iterable[str]:
        if self.provider == "echo":
            text = self.send(messages)
            for ch in text:
                yield ch
            return
        elif self.provider == "openai":
            yield from self._stream_openai(messages)
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")

    # ---- OpenAI互換 ----
    def _send_openai(self, messages: List[AIMessage]) -> str:
        """簡易HTTP呼び出し（非公式）。公式SDKに置き換え可。"""
        api_key = self.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY が未設定です")

        payload = {
            "model": self.model or "gpt-4o-mini",
            "messages": [m.__dict__ for m in messages],
            "stream": False,
        }
        if self.temperature is not None and self.temperature != 1.0:
            payload["temperature"] = self.temperature
        if self.max_tokens is not None:
            payload["max_tokens"] = self.max_tokens
        headers = {"Authorization": f"Bearer {api_key}",
                   "Content-Type": "application/json"}
        if self.org_id:
            headers["OpenAI-Organization"] = self.org_id
        url = (self.base_url or "https://api.openai.com/v1") + \
            "/chat/completions"
        with httpx.Client(timeout=60) as client:
            resp = client.post(url, json=payload, headers=headers)
            try:
                resp.raise_for_status()
            except httpx.HTTPStatusError as e:
                msg = None
                try:
                    details = resp.json()
                    msg = details.get("error", {}).get(
                        "message") or str(details)
                except Exception:
                    msg = resp.text
                raise httpx.HTTPStatusError(
                    f"{e}. Details: {msg}", request=e.request, response=e.response)
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    def _stream_openai(self, messages: List[AIMessage]) -> Iterable[str]:
        api_key = self.api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY が未設定です")

        payload = {
            "model": self.model or "gpt-4o-mini",
            "messages": [m.__dict__ for m in messages],
            "stream": True,
        }
        if self.temperature is not None and self.temperature != 1.0:
            payload["temperature"] = self.temperature
        if self.max_tokens is not None:
            payload["max_tokens"] = self.max_tokens
        headers = {"Authorization": f"Bearer {api_key}",
                   "Content-Type": "application/json"}
        if self.org_id:
            headers["OpenAI-Organization"] = self.org_id
        url = (self.base_url or "https://api.openai.com/v1") + \
            "/chat/completions"
        with httpx.Client(timeout=None) as client:
            with client.stream("POST", url, json=payload, headers=headers) as resp:
                try:
                    resp.raise_for_status()
                except httpx.HTTPStatusError as e:
                    # 本文を明示的に読み取り、詳細を抽出
                    content_bytes = b""
                    try:
                        content_bytes = resp.read()
                    except Exception:
                        pass
                    msg = None
                    if content_bytes:
                        try:
                            details = json.loads(
                                content_bytes.decode("utf-8", errors="ignore"))
                            msg = details.get("error", {}).get(
                                "message") or str(details)
                        except Exception:
                            msg = content_bytes.decode(
                                "utf-8", errors="ignore")
                    if not msg:
                        msg = str(e)
                    raise httpx.HTTPStatusError(
                        f"{e}. Details: {msg}", request=e.request, response=e.response)
                for line in resp.iter_lines():
                    if not line:
                        continue
                    if isinstance(line, bytes):
                        line = line.decode("utf-8")
                    if not line.startswith("data: "):
                        continue
                    data = line[len("data: "):]
                    if data == "[DONE]":
                        break
                    try:
                        obj = json.loads(data)
                        delta = obj.get("choices", [{}])[0].get(
                            "delta", {}).get("content")
                        if delta:
                            yield delta
                    except Exception:
                        # 不正なチャンクはスキップ
                        continue
