from __future__ import annotations

from typing import List, Dict, Iterable

try:
    from app.services.ai_client import AIClient, AIMessage
except ModuleNotFoundError:
    from .ai_client import AIClient, AIMessage


class ChatService:
    """
    UIと生成AIを仲介するサービスクラス。
    - メッセージ履歴の管理（UIは辞書として使う）
    - AIClientの委譲
    """

    def __init__(self, ai_client: AIClient):
        self.ai_client = ai_client
        self._messages: List[Dict[str, str]] = []
        # 初期システムプロンプト（任意）
        self._messages.append(
            {"role": "system", "content": "You are a helpful assistant."})

    def get_messages(self) -> List[Dict[str, str]]:
        return [m for m in self._messages if m["role"] != "system"]

    def add_user_message(self, content: str) -> None:
        self._messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str) -> None:
        self._messages.append({"role": "assistant", "content": content})

    def clear(self) -> None:
        self._messages = [
            {"role": "system", "content": "You are a helpful assistant."}]

    # ---- AI呼び出し ----
    def _to_ai_messages(self) -> List[AIMessage]:
        return [AIMessage(**m) for m in self._messages]

    def reply(self) -> str:
        return self.ai_client.send(self._to_ai_messages())

    def stream_assistant_reply(self) -> Iterable[str]:
        return self.ai_client.stream(self._to_ai_messages())

    def update_client(self, *, provider: str | None = None, model: str | None = None) -> None:
        if provider:
            self.ai_client.provider = provider
        if model:
            self.ai_client.model = model
