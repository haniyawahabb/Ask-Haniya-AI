import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Ask Haniya AI", page_icon="🤖", layout="centered")

# ---------- Theme (dark purple/pink) ----------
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
[data-testid="stChatMessage"] {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 16px;
    padding: 0.9rem 1rem;
    margin-bottom: 0.7rem;
}
.stButton > button {
    background: linear-gradient(90deg, #7c3aed, #db2777);
    color: white; border: none; border-radius: 12px; font-weight: 600;
    padding: 0.55rem 0.8rem; width: 100%;
}
.stButton > button:hover { filter: brightness(1.15); color: white; }
[data-testid="stChatInput"] { border-radius: 14px; }
.user-msg { display: none; }
[data-testid="stElementContainer"]:has(.user-msg):not(:has([data-testid="stChatMessage"])) { display: none; }
[data-testid="stChatMessage"]:has(.user-msg) {
    flex-direction: row-reverse;
    text-align: right;
    margin-left: 18%;
    background: linear-gradient(135deg, rgba(124,58,237,0.38), rgba(219,39,119,0.32));
    border-radius: 16px 16px 4px 16px;
}
[data-testid="stChatMessage"]:not(:has(.user-msg)) {
    margin-right: 18%;
    border-radius: 16px 16px 16px 4px;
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
if not st.session_state.messages:
    cols = st.columns(2)
    for i, ex in enumerate(EXAMPLES):
        if cols[i % 2].button(ex, key=f"ex{i}"):
            st.session_state.pending = ex
            st.rerun()

# ---------- Chat history ----------
for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="🧑‍💻" if m["role"] == "user" else "🤖"):
        if m["role"] == "user":
            st.markdown('<span class="user-msg"></span>', unsafe_allow_html=True)
        st.markdown(m["content"])

# ---------- Input ----------
pending = st.session_state.pop("pending", None)
prompt = st.chat_input("Apna sawal likhein...") or pending

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown('<span class="user-msg"></span>', unsafe_allow_html=True)
        st.markdown(prompt)

    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part(text=m["content"])],
        )
        for m in st.session_state.messages
    ]

    with st.chat_message("assistant", avatar="🤖"):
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
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
