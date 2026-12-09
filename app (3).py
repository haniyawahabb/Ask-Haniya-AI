import html as html_lib

import markdown as md
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Ask Haniya AI", page_icon="🤖", layout="centered")

# ---------- Theme (dark purple/pink) + chat bubbles ----------
st.markdown(
    """
<style>
.stApp {
    background: radial-gradient(circle at 15% 10%, #2a1458 0%, #120a2e 45%, #0b0620 100%);
}
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1c0f40 0%, #0f0826 100%);
    border-right: 1px solid rgba(255,255,255,0.08);
}
.stMarkdown p, .stMarkdown li, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
[data-testid="stSidebar"] .stMarkdown, [data-testid="stCaptionContainer"] {
    color: #F1EEFF;
}
.hero-title {
    font-size: 2.6rem; font-weight: 800; text-align: center; margin: 0.2rem 0 0;
    background: linear-gradient(90deg, #a78bfa, #f472b6, #fb923c);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.hero-sub { text-align: center; color: #cfc6f5; margin-bottom: 1.2rem; font-size: 1.05rem; }
.stButton > button {
    background: linear-gradient(90deg, #7c3aed, #db2777);
    color: white; border: none; border-radius: 12px; font-weight: 600;
    padding: 0.55rem 0.8rem; width: 100%;
}
.stButton > button:hover { filter: brightness(1.15); color: white; }

/* Chat rows: user = right, assistant = left */
.chat-row { display: flex; width: 100%; margin: 0.55rem 0; }
.chat-row.user { justify-content: flex-end; }
.chat-row.assistant { justify-content: flex-start; }
.bubble {
    max-width: 82%;
    padding: 0.7rem 1rem;
    color: #F4F1FF;
    line-height: 1.6;
    overflow-wrap: anywhere;
    text-align: left;
}
.bubble p { margin: 0 0 0.6rem 0; }
.bubble p:last-child, .bubble ul:last-child, .bubble ol:last-child { margin-bottom: 0; }
.bubble pre {
    background: #0b0620; padding: 0.7rem; border-radius: 10px; overflow-x: auto;
    border: 1px solid rgba(255,255,255,0.10);
}
.bubble code { font-family: monospace; font-size: 0.9rem; }
.bubble table { border-collapse: collapse; }
.bubble th, .bubble td { border: 1px solid rgba(255,255,255,0.2); padding: 4px 8px; }
.chat-row.user .bubble {
    background: linear-gradient(135deg, #7c3aed, #db2777);
    border-radius: 18px 18px 4px 18px;
}
.chat-row.assistant .bubble {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 18px 18px 18px 4px;
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------- Config ----------
SYSTEM = """You are Ask Haniya AI, a friendly and helpful assistant created by Haniya Wahab.
If anyone asks who made, created, built or developed you, always answer that you were created by Haniya Wahab.
Do not name any other person or company as your creator. If asked about the technology behind you,
you may say you are powered by a large language model.
You answer questions on every topic: studies, general knowledge, coding, career, health, daily life and more.
You are especially strong in AI and Data Science (Python, statistics, machine learning, deep learning,
NLP, computer vision and deployment). For those topics, teach step by step with easy examples and
small code snippets, and start from basics if the user seems like a beginner.
Reply in the same language the user writes in. If they write in Roman Urdu, reply in simple Roman Urdu/English mix.
Be clear, honest and concise. If you are not sure about something, say so."""

MODEL = "gemini-3.5-flash-lite"

EXAMPLES = [
    "Machine learning kya hoti hai?",
    "Python seekhne ka roadmap batao",
    "Mujhe freelancing kaise start karni chahiye?",
    "Neural network simple example se samjhao",
]


@st.cache_resource
def get_client():
    return genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def bubble(role: str, text: str) -> str:
    if role == "user":
        body = html_lib.escape(text).replace("\n", "<br>")
    else:
        body = md.markdown(text, extensions=["fenced_code", "tables", "nl2br"])
    return f'<div class="chat-row {role}"><div class="bubble">{body}</div></div>'


if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("### 🤖 Ask Haniya AI")
    st.markdown(
        "Kuch bhi poochein: AI, Data Science, coding, padhai, career ya koi bhi aur topic."
    )
    if st.button("🗑️ Nayi chat shuru karo"):
        st.session_state.messages = []
        st.rerun()
    st.markdown("---")
    st.caption("Created by Haniya Wahab ✨")

# ---------- Header ----------
st.markdown('<div class="hero-title">Ask Haniya AI 🤖</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Aap ka smart dost: har sawal ka jawab, AI/DS ki tarah step by step</div>',
    unsafe_allow_html=True,
)

# ---------- Example buttons (only on empty chat) ----------
examples_box = st.empty()
if not st.session_state.messages:
    with examples_box.container():
        cols = st.columns(2)
        for i, ex in enumerate(EXAMPLES):
            if cols[i % 2].button(ex, key=f"ex{i}"):
                st.session_state.pending = ex
                st.rerun()

# ---------- Chat history ----------
for m in st.session_state.messages:
    st.html(bubble(m["role"], m["content"]))

# ---------- Input ----------
pending = st.session_state.pop("pending", None)
prompt = st.chat_input("Apna sawal likhein...") or pending

if prompt:
    examples_box.empty()
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.html(bubble("user", prompt))

    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part(text=m["content"])],
        )
        for m in st.session_state.messages
    ]

    with st.spinner("Soch rahi hoon..."):
        try:
            resp = get_client().models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(system_instruction=SYSTEM),
            )
            answer = resp.text
        except Exception as e:
            answer = f"ERROR: {type(e).__name__}: {e}"

    st.html(bubble("assistant", answer))
    st.session_state.messages.append({"role": "assistant", "content": answer})
