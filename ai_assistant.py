import os
import anthropic
import streamlit as st

MODEL = "claude-sonnet-4-6"
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

st.set_page_config(page_title="Mera AI Assistant", page_icon="🤖", layout="wide")
st.title("🤖 Mera AI Business Assistant")

# ---------- Business profile (sidebar) ----------
with st.sidebar:
    st.header("Business Profile")
    biz_name = st.text_input("Business ka naam")
    biz_about = st.text_area("Business kya karta hai? (services/products)", height=100)
    audience = st.text_area("Target customers kaun hain?", height=70)
    tone = st.selectbox("Tone", ["Friendly", "Professional", "Funny", "Luxury", "Simple"])
    language = st.selectbox("Language", ["Roman Urdu", "Urdu", "English", "Hinglish"])
    faqs = st.text_area("Prices / FAQs / policies", height=150)


def system_prompt(role: str) -> str:
    return f"""Tum {biz_name or 'is business'} ke {role} ho.
Business ki detail: {biz_about}
Target audience: {audience}
Tone: {tone}. Language: {language}.
Prices/FAQs/policies: {faqs}
Agar koi cheez upar nahi di gayi (jaise price), to guess mat karo; kaho ke owner se confirm karna hai."""


def ask(system: str, messages: list) -> str:
    try:
        resp = client.messages.create(
            model=MODEL, max_tokens=1500, system=system, messages=messages
        )
        return resp.content[0].text
    except Exception as e:
        return f"Error: {e}"


tab1, tab2, tab3 = st.tabs(["💬 Client Assistant", "📱 Social Media", "📈 Marketing Plan"])

# ---------- Tab 1: Client assistant ----------
with tab1:
    st.subheader("Client ke messages ka jawab")
    if "chat" not in st.session_state:
        st.session_state.chat = []
    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.write(m["content"])
    msg = st.chat_input("Client ka message yahan paste/likhein...")
    if msg:
        st.session_state.chat.append({"role": "user", "content": msg})
        reply = ask(system_prompt("client support assistant"), st.session_state.chat)
        st.session_state.chat.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Chat clear karein"):
        st.session_state.chat = []
        st.rerun()

# ---------- Tab 2: Social media ----------
with tab2:
    st.subheader("Social Media Content")
    platform = st.multiselect(
        "Platforms",
        ["Instagram", "Facebook", "TikTok", "LinkedIn", "X (Twitter)", "YouTube Shorts"],
        default=["Instagram", "Facebook"],
    )
    kind = st.selectbox(
        "Kya chahiye?",
        ["Single post + caption + hashtags", "30 din ka content calendar",
         "Reel/TikTok video script", "Ad copy", "Post ideas (10)"],
    )
    topic = st.text_area("Topic / offer / product (optional)")
    if st.button("Generate karein", key="social"):
        prompt = (f"Platforms: {', '.join(platform)}\nChahiye: {kind}\nTopic: {topic}\n"
                  "Har platform ke hisab se format karo.")
        with st.spinner("Likh raha hun..."):
            st.markdown(ask(system_prompt("social media marketing expert"),
                            [{"role": "user", "content": prompt}]))

# ---------- Tab 3: Marketing plan ----------
with tab3:
    st.subheader("Marketing Plan / Email / Ads")
    goal = st.text_input("Goal (jaise: 1 mahine mein 50 naye clients)")
    budget = st.text_input("Budget")
    out = st.selectbox("Output", ["Marketing strategy", "Email campaign", "Ad copy (Facebook/Google)",
                                  "Competitor analysis framework", "WhatsApp broadcast message"])
    if st.button("Generate karein", key="mkt"):
        prompt = f"Goal: {goal}\nBudget: {budget}\nChahiye: {out}\nStep-by-step, practical, mere business ke hisab se."
        with st.spinner("Soch raha hun..."):
            st.markdown(ask(system_prompt("marketing strategist"),
                            [{"role": "user", "content": prompt}]))
