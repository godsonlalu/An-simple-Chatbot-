import json
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
# -----------------------------
# 1. Basic setup
# -----------------------------
APP_DIR = Path(__file__).parent
HISTORY_FILE = APP_DIR / "chat_history.json"

load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")
#GROQ_API_KEY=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


MODELS = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "meta-llama/llama-4-scout-17b-16e-instruct",
]

PERSONAS = {
    "Friendly": "You are a warm, helpful, friendly chatbot.",
    "Coding tutor": "You are a patient coding tutor. Explain step by step.",
    "Study helper": "You are a study helper. Explain things simply.",
} 

st.set_page_config(page_title="Simple  Chatbot", page_icon="💬")
st.title("💬 Simple  Chatbot")

# -----------------------------
# 2. Helper functions
# -----------------------------
def save_history(messages):
    HISTORY_FILE.write_text(json.dumps(messages, indent=2))


def load_history():
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text())        
    return []


# -----------------------------
# 3. Set up memory (session state)
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = load_history()



  
model_name = st.sidebar.selectbox("Model", MODELS)
persona_name = st.sidebar.selectbox("Personality", list(PERSONAS.keys()))
system_prompt = PERSONAS[persona_name]

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    save_history([])
    st.rerun()

st.sidebar.download_button(
    "Download Chat",
    data=json.dumps(st.session_state.messages, indent=2),
    file_name="chat_history.json",
)

# -----------------------------
# 5. Check API key
# -----------------------------
if not groq_api_key:
    st.error("Missing GROQ_API_KEY. Add it to a .env file.")
    st.stop()

client = OpenAI(api_key=groq_api_key, base_url="https://api.groq.com/openai/v1")    

# -----------------------------
# 6. Build the messages to send (preprocessing step)
# -----------------------------
def build_messages(user_input):
    api_messages = [{"role": "system", "content": system_prompt}]
    api_messages += st.session_state.messages[-10:]  # last 5 exchanges
    api_messages.append({"role": "user", "content": user_input})
    return api_messages


# -----------------------------
# 7. Call the Groq API
# -----------------------------
def get_reply(user_input):
    response = client.chat.completions.create(
        model=model_name,
        messages=build_messages(user_input),
        temperature=0.5,
    )
    return response.choices[0].message.content


# -----------------------------
# 8. Show existing chat history
# -----------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------
# 9. Handle new user input
# -----------------------------
user_input = st.chat_input("Type a message..")

if user_input:
    # Show user message
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Get and show bot reply
    with st.chat_message("assistant"):
        try:
            reply = get_reply(user_input)
            st.markdown(reply)
        except Exception as e:
            reply = None
            st.error(f"Error: {e}")

    if reply:
        st.session_state.messages.append({"role": "assistant", "content": reply})
        
    save_history(st.session_state.messages)
