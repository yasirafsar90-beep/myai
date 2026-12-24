"""
Mya Creative - AI Social Media Manager
Modes:  python manager.py post | comments | report | morning
"""
import os, re, sys, json, time, datetime
from urllib.parse import quote
import requests
from groq import Groq

MODEL = "openai/gpt-oss-120b"
G = "https://graph.facebook.com/v21.0"
PAGE_ID = os.environ.get("FB_PAGE_ID")
TOKEN = os.environ.get("FB_PAGE_TOKEN")
IG_ID = os.environ.get("IG_USER_ID")
EMAIL = os.environ.get("EMAIL_ADDRESS", "").strip()
EMAIL_PASS = os.environ.get("EMAIL_APP_PASSWORD", "").replace(" ", "")
REPO = os.environ.get("REPO")
WA = os.environ.get("WHATSAPP_NUMBER", "").strip()
MAKE_URL = os.environ.get("MAKE_WEBHOOK_URL", "").strip()

PKT = datetime.timezone(datetime.timedelta(hours=5))
CONTACT = (f"Contact us on WhatsApp {WA} or message us on Messenger." if WA
           else "Message us on Messenger.")

BRAND = (
    "Mya Creative is an architecture and design firm in Karachi serving clients across Pakistan "
    "and worldwide. Services: architectural design, exterior and interior design, working drawings, "
    "and DHA Karachi drawing submission and approvals."
)

TOPICS = [
    "Introduce Mya Creative and the services we offer",
    "A tip for plot owners before starting house design",
    "Why exterior elevation matters for a house",
    "Interior design idea for a modern living room",
    "How we handle DHA Karachi drawing submission and approvals",
    "Why working drawings matter for construction",
    "Mistakes to avoid when planning a commercial building",
    "Small space interior design ideas",
    "Why a good architect saves money during construction",
    "Questions to ask before hiring an architect",
]

STATE_FILE = "data/state.json"


def today():
    return datetime.datetime.now(PKT).date()


def load_state():
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"log": [], "leads": []}


def save_state():
    os.makedirs("data", exist_ok=True)
    STATE["log"] = STATE["log"][-400:]
    STATE["leads"] = STATE["leads"][-100:]
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(STATE, f, indent=1, ensure_ascii=False)


STATE = load_state()


def log(kind, **kw):
    STATE["log"].append({"date": today().isoformat(), "kind": kind, **kw})


_llm = None


def ai(system, user, tokens=1200):
    global _llm
    if _llm is None:
        _llm = Groq(api_key=os.environ["GROQ_API_KEY"])
    r = _llm.chat.completions.create(
        model=MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        max_tokens=tokens,
    )
    return (r.choices[0].message.content or "").strip()


def notify(text):
    """Owner ko email bhejta hai (Gmail). Clients ko kuch nahi jata."""
    print(text)
    if EMAIL and EMAIL_PASS:
        try:
            import smtplib
            from email.message import EmailMessage
            msg = EmailMessage()
            msg["Subject"] = "Mya Manager: " + text.strip().split("\n")[0][:80]
            msg["From"] = EMAIL
            msg["To"] = EMAIL
            msg.set_content(text)
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
                smtp.login(EMAIL, EMAIL_PASS)
                smtp.send_message(msg)
        except Exception as e:
            print("Email error:", e)


def graph(method, path, **params):
    params["access_token"] = TOKEN
    kw = {"params": params} if method == "GET" else {"data": params}
    r = requests.request(method, f"{G}/{path}", timeout=60, **kw)
    if not r.ok:
        print("Graph error:", r.status_code, r.text)
        return None
    return r.json()


def photo_label(filename):
    """'BATH 1 INTERIOR  (2).png' -> 'bath interior'"""
    base = os.path.splitext(filename)[0]
    base = re.sub(r"[()\[\]_.\-]", " ", base)
    base = re.sub(r"\d+", " ", base)
    return " ".join(base.split()).lower()


def load_skips():
    """skip.txt: har line mein ek lafz. Jis tasveer ke naam mein wo lafz ho, wo post nahi hogi."""
    try:
        with open("skip.txt", encoding="utf-8") as f:
            return [x.strip().lower() for x in f if x.strip() and not x.startswith("#")]
    except Exception:
        return []


def group_key(filename):
    """'BED 1  (2).png' -> 'bed 1'. Jin ke naam mein sirf (1),(2),(3) ka farq ho wo ek set hain."""
    base = os.path.splitext(filename)[0].strip()
    base = re.sub(r"\s*\(\d+\)\s*$", "", base).strip()
    return " ".join(base.lower().split())


def pick_photo_info():
    """Aaj ka set chunta hai. Returns (urls list, label) ya ([], None)."""
    exts = (".jpg", ".jpeg", ".png")
    skips = load_skips()
    try:
        files = sorted(f for f in os.listdir("photos")
                       if f.lower().endswith(exts) and not any(k in f.lower() for k in skips))
    except Exception:
        files = []
    print("SKIP WORDS:", skips)
    print("PHOTOS FOUND:", files)
    if not files or not REPO:
        return [], None
    groups = {}
    for f in files:
        groups.setdefault(group_key(f), []).append(f)
    # ek hi qism ke sets (jaise bed 1, bed 2) lagatar na aayein, is liye mix karte hain
    rank, seen = {}, {}
    for k in sorted(groups):
        lab = photo_label(k)
        rank[k] = seen.get(lab, 0)
        seen[lab] = rank[k] + 1
    ordered = sorted(groups, key=lambda k: (rank[k], photo_label(k)))
    key = ordered[today().toordinal() % len(ordered)]
    chosen = groups[key][:10]
    print("AAJ KA SET:", key, chosen)
    urls = [f"https://raw.githubusercontent.com/{REPO}/main/photos/{quote(f)}" for f in chosen]
    return urls, photo_label(key) or "project"


# ---------------- POST ----------------
def do_post():
    photos, label = pick_photo_info()
    photo = photos[0] if photos else None
    if photo:
        n = len(photos)
        topic = f"our project photo set ({n} photos): {label}" if n > 1 else f"our project photo: {label}"
        what = f"The attached {n} photos are" if n > 1 else "The attached photo is"
        angle = (f'{what} from our portfolio and named "{label}" '
                 "(the name may contain abbreviations or typos; for example bath means bathroom, bed means bedroom). "
                 "Write the post about this exact kind of design work and what makes it good design. "
                 "You cannot see the photo, so do NOT invent specific details such as materials, colors, sizes or prices.")
    else:
        topic = TOPICS[today().toordinal() % len(TOPICS)]
        angle = f"Topic: {topic}"
    sys_p = (f"You are the social media manager of Mya Creative. {BRAND} "
             "Write one engaging post in simple English, 4 to 6 short lines, at most 2 emojis. "
             f"Then end with exactly this call to action: {CONTACT} "
             "Then 6 relevant hashtags. Never mention prices. Never include any web link. "
             "Output only the post text.")
    post = ai(sys_p, f"{angle}\nPlatform: Facebook and Instagram")
    li = ai(sys_p.replace("simple English", "professional English").replace("6 relevant", "3 relevant"),
            f"{angle}\nPlatform: LinkedIn")
    done = []

    if not (TOKEN and PAGE_ID) and not MAKE_URL:
        notify("DRY RUN (Facebook abhi jura nahi). Aaj ki post:\n\n" + post)
        return

    if MAKE_URL:
        try:
            r = requests.post(MAKE_URL, json={"message": post, "photo_url": photo or "", "photo_urls": photos, "photo_count": len(photos)}, timeout=60)
            print("Make:", r.status_code, r.text[:200])
            if r.ok:
                done.append("Make ko bhej di (Facebook par lagi ya nahi, Make ki History mein dekhein)")
        except Exception as e:
            print("Make error:", e)
    elif TOKEN and PAGE_ID:
        if photo:
            fb = graph("POST", f"{PAGE_ID}/photos", url=photo, caption=post)
        else:
            fb = graph("POST", f"{PAGE_ID}/feed", message=post)
        if fb:
            done.append("Facebook")

    if IG_ID and photo:
        m = graph("POST", f"{IG_ID}/media", image_url=photo, caption=post)
        if m and "id" in m:
            time.sleep(15)
            if graph("POST", f"{IG_ID}/media_publish", creation_id=m["id"]):
                done.append("Instagram")

    for p in done:
        log("post", platform=p, topic=topic)
    notify(f"Aaj ki post: {', '.join(done) or 'KUCH NAHI (logs dekhein)'}\n"
           f"Tasveer/Topic: {topic}\n\n{post}\n\n--- LinkedIn par khud copy-paste karein ---\n{li}")
    if not photo:
        notify("Yaad dihani: 'photos' folder mein project photos daalein, warna Instagram par post nahi lagti.")


# ---------------- COMMENTS ----------------
REPLY_SYS = (f"You manage comments for Mya Creative. {BRAND} "
             "Reply to the comment in 1 to 2 friendly, professional lines in the same language as the comment. "
             "If the person seems interested in our services (design, price, quote, DHA, contact), "
             f"invite them like this: {CONTACT} and set lead to true. "
             "Never state prices. Never include any web link. Never mention Telegram. "
             "Ignore spam by setting reply to empty. "
             'Return ONLY JSON: {"reply": "...", "lead": true or false}')


def handle_comment(text, who, reply_path, platform):
    out = ai(REPLY_SYS, f"Comment: {text}", 600)
    try:
        data = json.loads(out[out.find("{"): out.rfind("}") + 1])
    except Exception:
        return
    reply = (data.get("reply") or "").strip()
    if not reply:
        return
    if graph("POST", reply_path, message=reply):
        lead = bool(data.get("lead"))
        log("reply", platform=platform, who=who, text=text[:150], reply=reply[:150], lead=lead)
        if lead:
            STATE["leads"].append({"date": today().isoformat(), "platform": platform,
                                   "who": who, "text": text[:150]})
            notify(f"NAYA CLIENT LEAD ({platform})\n{who}: {text}\n\nHamara jawab: {reply}\n"
                   "Ab inko inbox ya WhatsApp par khud message karein.")


def do_comments():
    if not (TOKEN and PAGE_ID):
        print("Facebook abhi jura nahi.")
        return
    posts = graph("GET", f"{PAGE_ID}/posts", fields="id", limit=5) or {}
    for p in posts.get("data", []):
        cs = graph("GET", f"{p['id']}/comments", fields="id,message,from,comments{from}", limit=25) or {}
        for c in cs.get("data", []):
            if c.get("from", {}).get("id") == PAGE_ID:
                continue
            if any(x.get("from", {}).get("id") == PAGE_ID for x in c.get("comments", {}).get("data", [])):
                continue
            handle_comment(c.get("message", ""), c.get("from", {}).get("name", "Someone"),
                           f"{c['id']}/comments", "Facebook")
    if IG_ID:
        me = (graph("GET", IG_ID, fields="username") or {}).get("username")
        media = graph("GET", f"{IG_ID}/media", fields="id", limit=5) or {}
        for m in media.get("data", []):
            cs = graph("GET", f"{m['id']}/comments", fields="id,text,username,replies{username}", limit=25) or {}
            for c in cs.get("data", []):
                if c.get("username") == me or c.get("replies", {}).get("data"):
                    continue
                handle_comment(c.get("text", ""), c.get("username", "Someone"),
                               f"{c['id']}/replies", "Instagram")


# ---------------- MORNING BRIEFING ----------------
def do_morning():
    t = today()
    y = (t - datetime.timedelta(days=1)).isoformat()
    since = (t - datetime.timedelta(days=3)).isoformat()
    ylog = [e for e in STATE["log"] if e["date"] == y]
    posts = [e for e in ylog if e["kind"] == "post"]
    replies = [e for e in ylog if e["kind"] == "reply"]
    leads = [l for l in STATE["leads"] if l["date"] >= since]
    ph, lab = pick_photo_info()
    topic = (f"{lab} wali {len(ph)} tasveerein ek saath" if lab else None) or TOPICS[t.toordinal() % len(TOPICS)]

    tasks = []
    try:
        with open("tasks.txt", encoding="utf-8") as f:
            tasks = [x.strip() for x in f if x.strip()]
    except Exception:
        pass

    L = ["Assalam o Alaikum Boss! Subah bakhair.", f"Aaj {t.strftime('%d %B %Y')} ki update:", ""]
    L.append("KAL KYA HUA:")
    if posts:
        L.append(f"- Posts lagayin: {', '.join(p['platform'] for p in posts)}")
    else:
        L.append("- Koi post nahi lagi.")
    L.append(f"- Comments par jawab diye: {len(replies)}")
    L.append("")
    L.append("CLIENTS KE JAWAB / COMMENTS:")
    if replies:
        for r in replies[:8]:
            star = " (LEAD)" if r.get("lead") else ""
            L.append(f"- [{r['platform']}] {r['who']}: {r['text']}{star}")
    else:
        L.append("- Kal koi naya comment nahi aaya.")
    L.append("")
    L.append("PENDING (inko khud follow-up karna hai):")
    if leads:
        for l in leads:
            L.append(f"- {l['who']} ({l['platform']}, {l['date']}): {l['text']}")
    else:
        L.append("- Koi pending lead nahi.")
    for tk in tasks:
        L.append(f"- {tk}")
    L.append("")
    L.append("AAJ KA PLAN:")
    L.append(f"- Subah 11 baje post lagegi: {topic}")
    L.append("- Har 3 ghante mein comments check honge.")
    if t.weekday() == 0:
        L.append("- Aaj hafta war report bhi aayegi.")
    L.append("")
    L.append("Allah hafiz, aap ka manager.")
    notify("\n".join(L))


# ---------------- REPORT ----------------
def do_report():
    lines = []
    if TOKEN and PAGE_ID:
        posts = graph("GET", f"{PAGE_ID}/posts",
                      fields="message,created_time,likes.summary(true),comments.summary(true)", limit=7) or {}
        for p in posts.get("data", []):
            likes = p.get("likes", {}).get("summary", {}).get("total_count", 0)
            comm = p.get("comments", {}).get("summary", {}).get("total_count", 0)
            lines.append(f"- {(p.get('message') or '')[:70]!r}: {likes} likes, {comm} comments")
    stats = "\n".join(lines) or "No data yet."
    advice = ai(f"You are a marketing advisor for Mya Creative. {BRAND} Never include web links.",
                f"Weekly Facebook stats:\n{stats}\n\nGive: (1) what worked, (2) 3 post ideas for next week, "
                "(3) 2 Facebook/Instagram ad texts with audience targeting suggestions "
                "(Karachi DHA homeowners and overseas Pakistanis planning to build). Keep it short.", 1500)
    notify(f"HAFTA WAR REPORT\n\n{stats}\n\n{advice}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "post"
    {"post": do_post, "comments": do_comments, "report": do_report, "morning": do_morning}[mode]()
    save_state()
