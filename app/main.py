import sys
from pathlib import Path
import streamlit as st

# Add project root to sys.path so `import app.*` works even when Streamlit sets cwd to this folder
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


try:
    from app.services.chat_service import ChatService
    from app.services.ai_client import AIClient
    from app.config.settings import settings
except ModuleNotFoundError:
    # Fallback when executed without package context
    from services.chat_service import ChatService
    from services.ai_client import AIClient
    from config.settings import settings

# --- ページ設定 ---
st.set_page_config(page_title="AI Chat", page_icon="💬", layout="centered")

# --- 依存の初期化（セッションスコープ） ---
if "chat_service" not in st.session_state:
    ai_client = AIClient(
        provider=settings.ai_provider,
        api_key=settings.openai_api_key,
        model=settings.ai_model,
        base_url=getattr(settings, "openai_base_url", None),
        org_id=getattr(settings, "openai_org_id", None),
        temperature=getattr(settings, "ai_temperature", None),
        max_tokens=getattr(settings, "ai_max_tokens", None),
    )
    st.session_state.chat_service = ChatService(ai_client)

service: ChatService = st.session_state.chat_service

# --- ヘッダー ---
st.title("生成AIチャット")
st.caption("UIと機能ロジックを分離したサンプル")

# --- サイドバー ---
with st.sidebar:
    st.header("設定")
    model = st.text_input("モデル名", value=service.ai_client.model or "")
    provider = st.selectbox(
        "プロバイダ", ["echo", "openai"], index=0 if service.ai_client.provider == "echo" else 1)
    if st.button("適用"):
        service.update_client(provider=provider, model=model or None)
        st.toast("設定を更新しました", icon="✅")

# --- チャット履歴 ---
for msg in service.get_messages():
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 入力ボックス ---
prompt = st.chat_input("メッセージを入力...")

if prompt:
    # ユーザーの発言をUIに先出し
    st.chat_message("user").markdown(prompt)
    # サービスに発話を記録
    service.add_user_message(prompt)

    # AI応答（ストリーム表示の簡易実装）
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_text = ""
        for chunk in service.stream_assistant_reply():
            full_text += chunk
            placeholder.markdown(full_text)
        service.add_assistant_message(full_text)

# --- クリア操作 ---
with st.sidebar:
    if st.button("履歴クリア", type="secondary"):
        service.clear()
        st.rerun()
