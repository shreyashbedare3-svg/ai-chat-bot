import os
import streamlit as st
from streamlit import chat_message, chat_input
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

st.set_page_config(page_title="AI Chatbot", page_icon="💬")
st.title("My AI Chatbot")

api_key = os.getenv("GEMINI_API_KEY")
if not api_key or api_key == "paste_your_copied_key_here":
    st.error("Missing GEMINI_API_KEY. Add your key to the .env file or Streamlit Secrets.")
    st.stop()


@st.cache_resource
def get_client(key: str):
    return genai.Client(api_key=key)


client = get_client(api_key)

with st.sidebar:
    st.header("Settings")
    system_prompt = st.text_area(
        "System Prompt",
        value="You are a helpful, concise AI assistant.",
        height=120,
    )
    if st.button("Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pop("chat", None)
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat" not in st.session_state or st.session_state.get("system_prompt") != system_prompt:
    st.session_state.chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(system_instruction=system_prompt),
    )
    st.session_state.system_prompt = system_prompt

for msg in st.session_state.messages:
    with chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := chat_input("Ask me anything..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with chat_message("user"):
        st.markdown(prompt)

    with chat_message("assistant"):
        def stream_chunks():
            for chunk in st.session_state.chat.send_message_stream(prompt):
                if chunk.text:
                    yield chunk.text

        reply = st.write_stream(stream_chunks())

    st.session_state.messages.append({"role": "assistant", "content": reply})
