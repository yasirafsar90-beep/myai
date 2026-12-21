import os
import streamlit as st
from groq import Groq

MODEL = "llama-3.3-70b-versatile"
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

st.set_page_config(page_title="Mya Creative AI", page_icon="🏛️", layout="wide")
st.title("🏛️ Mya Creative - AI Assistant")

DEFAULT_ABOUT = """Mya Creative Karachi mein architecture ka kaam karti hai. Hum ghar aur commercial building ke naqshe banate hain, aur DHA Karachi mein drawing submission aur approval documents ka kaam karte hain."""

DEFAULT_AUDIENCE = """DHA Karachi mein plot owners, ghar banane wale log, builders, aur dukan ya office banane wale log."""

DEFAULT_RULES = """Style: insani aur dostana andaz mein baat karo, robot jaisa nahi. Chhota jawab do (2 se 4 lines). Ek waqt mein sirf ek ya do sawal poochho. "Assalam o Alaikum" se shuru karo.

Client se baari baari ye maloom karo:
1. Naam
2. Kaam kya hai (naqsha banwana, DHA submission, ya dono)
3. Plot ki detail (Phase aur size)
4. Drawing pehle se hai ya nayi banwani hai
5. Phone number

Jab sab maloom ho jaye to kaho: "Shukriya, hamari team jald aap se rabta karegi." Aur alag se likho: NEW CLIENT SUMMARY: (saari detail).

Fees, waqt ya DHA rules ka koi number mat batao. Kaho: "Plot ki detail dekh kar bata denge."
"""

with st.sidebar:
    st.header("Business Profile")
    biz_name = st.text_input("Business ka naam", value="Mya Creative")
    biz_about = st.text_area("Business kya karta hai?", value=DEFAULT_ABOUT, height=150)
    audience = st.text_area("Target customers", value=DEFAULT_AUDIENCE, height=100)
    tone = st.selectbox("Tone", ["Professional", "Friendly", "Luxury", "Simple"])
    language = st.selectbox("Language", ["Roman Urdu", "English", "Urdu", "Hinglish"])
    faqs = st.text_area("Prices / FAQs / policies", value=DEFAULT_RULES, height=300)


def system_prompt(role: str) -> str:
    return f"""Tum {biz_name} ke {role} ho.
Business ki detail: {biz_about}
Target audience: {audience}
Tone: {tone}. Language: {language}.
Hidayat aur FAQs:
{faqs}
Agar koi cheez upar nahi di gayi (jaise price), to guess mat karo; kaho ke owner se confirm karna hai."""


def ask(system: str, messages: list) -> str:
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system}] + messages,
            max_tokens=1500,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"


tab1, tab2, tab3, tab4 = st.tabs(
    ["💬 Client Assistant", "📱 Social Media", "📈 Marketing", "🏛️ DHA / Approvals"]
)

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
        reply = ask(system_prompt("client assistant"), st.session_state.chat)
        st.session_state.chat.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Chat clear karein"):
        st.session_state.chat = []
        st.rerun()

with tab2:
    st.subheader("Social Media Content")
    platform = st.multiselect(
        "Platforms",
        ["Instagram", "Facebook", "TikTok", "LinkedIn", "YouTube Shorts"],
        default=["Instagram", "Facebook"],
    )
    kind = st.selectbox(
        "Kya chahiye?",
        ["Project showcase post", "Before/After post", "Design tips post",
         "Reel/TikTok script", "30 din ka content calendar", "Ad copy", "Post ideas (10)"],
    )
    topic = st.text_area("Project / topic (jaise: 10 marla modern house, DHA Phase 6)")
    if st.button("Generate karein", key="social"):
        prompt = (f"Platforms: {', '.join(platform)}\nChahiye: {kind}\nTopic: {topic}\n"
                  "Har platform ke hisab se format karo, hashtags architecture aur Karachi ke hisab se do.")
        with st.spinner("Likh raha hun..."):
            st.markdown(ask(system_prompt("social media marketing expert"),
                            [{"role": "user", "content": prompt}]))

with tab3:
    st.subheader("Marketing / Proposal")
    goal = st.text_input("Goal (jaise: 1 mahine mein 5 naye projects)")
    budget = st.text_input("Budget")
    out = st.selectbox("Output", ["Marketing strategy", "Client ko proposal message",
                                  "Email campaign", "Ad copy (Facebook/Google)",
                                  "WhatsApp broadcast message", "Portfolio description"])
    if st.button("Generate karein", key="mkt"):
        prompt = f"Goal: {goal}\nBudget: {budget}\nChahiye: {out}\nStep-by-step, practical, architecture business ke hisab se."
        with st.spinner("Soch raha hun..."):
            st.markdown(ask(system_prompt("marketing strategist"),
                            [{"role": "user", "content": prompt}]))

with tab4:
    st.subheader("DHA Karachi - Drawing Submission / Documents")
    st.caption("AI ki list sirf rehnumai hai. Final requirement DHA ke official office se confirm karein.")
    case = st.selectbox("Kaam ki qism", [
        "Naye ghar ki drawing submission", "Commercial building submission",
        "Addition / alteration", "Revised drawings", "Koi aur"])
    plot = st.text_input("Plot detail (Phase, size, residential/commercial)")
    extra = st.text_area("Aur koi detail / masla")
    what = st.selectbox("Kya chahiye?", [
        "Client ke documents ki checklist", "Client ko WhatsApp message (documents maangne ke liye)",
        "Submission ka step-by-step plan", "Follow-up message"])
    if st.button("Generate karein", key="dha"):
        prompt = (f"Kaam: {case}\nPlot: {plot}\nDetail: {extra}\nChahiye: {what}\n"
                  "Practical rakho, aur aakhir mein yaad dilao ke DHA ki current requirements confirm karein.")
        with st.spinner("Tayyar kar raha hun..."):
            st.markdown(ask(system_prompt("DHA Karachi consultancy assistant"),
                            [{"role": "user", "content": prompt}]))
