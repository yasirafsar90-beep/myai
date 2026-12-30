import os
import json
import requests
import streamlit as st
from groq import Groq

MODEL = "openai/gpt-oss-120b"
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
REPO = "yasirafsar90-beep/myai"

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


def ask(system: str, messages: list, tokens: int = 1500) -> str:
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "system", "content": system}] + messages,
            max_tokens=tokens,
        )
        return resp.choices[0].message.content
    except Exception as e:
        return f"Error: {e}"


# ---------- Manager madadgar ke liye ----------
KNOWLEDGE = """
Tum Mya Creative ke AI social media manager ke madadgar ho. Owner abhi live chat kar raha hai. Roman Urdu mein, chhote ek ek step mein jawab do.
System: GitHub Actions mein manager.py roz post likhta hai aur Make.com ke webhook ko bhejta hai; Make (HTTP Get a file, phir Facebook Pages Create a Post with Photos) Facebook Page par lagata hai. Owner ko Gmail par update aati hai.
Aam masle aur hal:
- Email mein "Make ko bhej di" ka matlab sirf ye hai ke Make ne data le liya. Facebook par lagi ya nahi, ye sirf Make ki History (hara tick ya laal) aur Facebook Page par dikhta hai. Tum Make nahi dekh sakte; owner se kaho History ka laal module ka error text yahan bhej de.
- Post na lage: Make scenario OFF (upar right ka switch ON karein); photos folder khali; HTTP module ke URL mein photo_url ka rang wala tag na ho (sada text ho); tasveer ka link 404; Facebook connection expire (Make mein Facebook module ki connection dobara jodein).
- Tasveer ke naam: ek hi post mein saath jane wali tasveerein ek jaisa naam + (1),(2),(3). Akeli tasveer ka alag naam. skip.txt mein jo lafz ho (jaise bath) wo tasveerein post nahi hoti.
- Kai tasveerein wali post ke liye Make mein Iterator + HTTP + Array aggregator chahiye; warna sirf pehli tasveer jati hai.
- Actions mein mode sirf post/morning/comments/report/inbox likhein (koi comma ya space nahi).
- manager.py mein sirf Python aur manager.yml mein sirf YAML hona chahiye; paste mein line toot sakti hai, isliye file upload behtar hai.
- Groq model_not_found: manager.py mein MODEL line ko console.groq.com/docs/models ka naya naam dein. rate limit: thori der baad.
- Nahi ho sakta: groups mein khud share (Meta ne Groups API band kar di), comments ka khud jawab aur Instagram (Facebook developer account nahi bana), anjaan logon ko khud message.
Qawaid: owner se kabhi key/password/token na maango. Agar jawab pakka na ho to saaf kaho aur batao owner kya check kare ya kaun si cheez bheje. "GitHub ki halat" neeche di gayi hai; usay istemal karo, lekin Make ki halat tum nahi dekh sakte.
"""


@st.cache_data(ttl=60)
def github_status() -> str:
    out = []
    # 1) manager ki apni likhi halat (GitHub API ki limit se mehfooz)
    try:
        r = requests.get(f"https://raw.githubusercontent.com/{REPO}/main/data/state.json", timeout=15)
        if r.ok:
            st_ = r.json()
            out.append("Manager ke aakhri runs (khud record kiye): " + json.dumps(st_.get("last_runs", {}), ensure_ascii=False))
            out.append("Aakhri log: " + json.dumps(st_.get("log", [])[-6:], ensure_ascii=False))
        else:
            out.append("(data/state.json abhi nahi bani: manager ka koi run abhi poora nahi hua)")
    except Exception as e:
        out.append(f"(state.json nahi parh saka: {e})")
    # 2) GitHub API (limit khatam ho sakti hai, is liye error saaf dikhate hain)
    headers = {}
    try:
        tok = st.secrets.get("GITHUB_TOKEN")
        if tok:
            headers["Authorization"] = f"Bearer {tok}"
    except Exception:
        pass
    try:
        runs_r = requests.get(f"https://api.github.com/repos/{REPO}/actions/runs?per_page=5",
                              headers=headers, timeout=15).json()
        if "workflow_runs" in runs_r:
            out.append("GitHub Actions ke aakhri 5 runs (naya pehle):")
            for r in runs_r["workflow_runs"]:
                line = f"- {r['created_at']} | {r['event']} | natija: {r.get('conclusion') or r['status']}"
                if r.get("conclusion") == "failure":
                    jobs = requests.get(r["jobs_url"], headers=headers, timeout=15).json().get("jobs", [])
                    bad = [s["name"] for j in jobs for s in j.get("steps", []) if s.get("conclusion") == "failure"]
                    line += f" | fail hone wala step: {bad}"
                out.append(line)
        else:
            out.append(f"(GitHub runs ki list nahi mili: {runs_r.get('message', 'unknown')[:90]}. Is ka matlab ye nahi ke runs nahi hain.)")
        files = requests.get(f"https://api.github.com/repos/{REPO}/contents/photos",
                             headers=headers, timeout=15).json()
        if isinstance(files, list):
            names = [f["name"] for f in files]
            out.append(f"photos folder ({len(names)} files): {names[:30]}")
        else:
            out.append("(photos folder ki list abhi nahi mil saki, GitHub API ki limit ho sakti hai)")
    except Exception as e:
        out.append(f"(GitHub API nahi mili: {e})")
    try:
        sk = requests.get(f"https://raw.githubusercontent.com/{REPO}/main/skip.txt", timeout=15)
        out.append(f"skip.txt: {sk.text.strip()[:200] if sk.ok else 'maujood nahi'}")
    except Exception:
        pass
    return "\n".join(out)


tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["💬 Client Assistant", "📱 Social Media", "📈 Marketing", "🏛️ DHA / Approvals", "🛠️ Manager Madadgar"]
)

with tab1:
    st.subheader("Client ke messages ka jawab")
    if "chat" not in st.session_state:
        st.session_state.chat = []
    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.write(m["content"])
    msg = st.chat_input("Client ka message yahan paste/likhein...", key="client_in")
    if msg:
        st.session_state.chat.append({"role": "user", "content": msg})
        reply = ask(system_prompt("client assistant"), st.session_state.chat)
        st.session_state.chat.append({"role": "assistant", "content": reply})
        st.rerun()
    if st.button("Chat clear karein", key="clear1"):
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

with tab5:
    st.subheader("🛠️ Manager Madadgar (fori jawab)")
    st.caption("Apna masla likhein, jaise 'post Facebook par nahi lagi'. Ye GitHub ke runs aur photos folder ko khud dekhta hai. "
               "Make ke andar nahi dekh sakta, wahan ka error text yahan paste kar dein. Password ya key yahan na likhein.")
    if "help" not in st.session_state:
        st.session_state.help = []
    for m in st.session_state.help:
        with st.chat_message(m["role"]):
            st.write(m["content"])
    q = st.chat_input("Apna masla ya sawal likhein...", key="help_in")
    if q:
        st.session_state.help.append({"role": "user", "content": q})
        with st.spinner("Dekh raha hun..."):
            sysmsg = KNOWLEDGE + "\n\nGitHub ki halat (abhi ki):\n" + github_status()
            ans = ask(sysmsg, st.session_state.help[-10:])
        st.session_state.help.append({"role": "assistant", "content": ans})
        st.rerun()
    if st.button("Chat clear karein", key="clear2"):
        st.session_state.help = []
        st.rerun()
