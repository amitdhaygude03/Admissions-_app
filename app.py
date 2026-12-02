"""🎓 Stream & Career Predictor — after 10th and after 12th.

Run with:  streamlit run app.py
"""
from html import escape

import streamlit as st

from data import INTERESTS, STREAMS_10, STREAMS_12, SUBJECTS_10
from engine import predict_after_10th, predict_after_12th

from images_data import IMAGES

st.set_page_config(page_title="Stream & Career Predictor", page_icon="🎓", layout="centered")


# ----------------------------------------------------------------------------
# Styling / images
# ----------------------------------------------------------------------------
def svg_uri(name: str) -> str:
    """Return a data-URI for an embedded image ('' if missing, so the app never crashes)."""
    b64 = IMAGES.get(name)
    return f"data:image/svg+xml;base64,{b64}" if b64 else ""


def inject_css():
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stApp {{ font-family: 'Poppins', system-ui, sans-serif; }}

/* full-page illustrated background */
.stApp {{
  background-image: url("{svg_uri('bg_pattern.svg')}");
  background-size: cover; background-attachment: fixed; background-position: center;
}}
[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{ padding-top: 1.2rem; padding-bottom: 3rem; max-width: 860px; }}

/* hero banners */
.hero {{
  position: relative; border-radius: 24px; padding: 34px 30px; margin-bottom: 18px;
  background-size: cover; background-position: center; color: #fff; overflow: hidden;
  box-shadow: 0 18px 40px -14px rgba(49,46,129,.55);
}}
.hero h1 {{ margin: 0 0 6px 0; font-size: 2rem; line-height: 1.15; font-weight: 800; color:#fff; padding:0; }}
.hero p {{ margin: 0; max-width: 58%; font-size: .98rem; opacity: .92; color:#fff; }}
.hero .pill {{ display:inline-block; background: rgba(255,255,255,.18); border:1px solid rgba(255,255,255,.35);
  padding: 3px 12px; border-radius: 999px; font-size: .74rem; margin-bottom: 10px; letter-spacing:.04em; }}
@media (max-width: 640px) {{ .hero p {{ max-width: 100%; }} .hero h1 {{ font-size: 1.5rem; }} .hero {{ padding: 24px 20px; }} }}

/* glass panels (forms & containers) */
[data-testid="stForm"], div[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stForm"]) {{
  background: rgba(255,255,255,.78); backdrop-filter: blur(10px);
  border: 1px solid rgba(99,102,241,.18); border-radius: 20px; padding: 18px 18px 8px 18px;
  box-shadow: 0 10px 30px -14px rgba(79,70,229,.35);
}}
.glass {{
  background: rgba(255,255,255,.82); backdrop-filter: blur(10px); border: 1px solid rgba(99,102,241,.18);
  border-radius: 18px; padding: 18px 20px; margin: 10px 0; box-shadow: 0 8px 26px -14px rgba(79,70,229,.35);
}}

/* result cards */
.rcard {{ background: rgba(255,255,255,.92); border-radius: 18px; padding: 16px 18px; margin: 10px 0;
  border: 1px solid rgba(99,102,241,.16); box-shadow: 0 8px 24px -14px rgba(30,27,75,.4); }}
.rcard.top {{ border: 2px solid #6366f1; background: linear-gradient(135deg, #fff 0%, #eef2ff 100%); }}
.rcard h3 {{ margin: 0; font-size: 1.08rem; font-weight: 700; color: #1e1b4b; }}
.rcard .meta {{ font-size: .82rem; color: #4b5563; margin-top: 8px; line-height: 1.55; }}
.rcard .meta b {{ color: #1e1b4b; }}
.badge {{ display:inline-block; padding: 2px 10px; border-radius: 999px; font-size: .72rem; font-weight: 600; margin-right: 6px; }}
.b-best {{ background:#4f46e5; color:#fff; }}
.b-lvl {{ background:#e0e7ff; color:#3730a3; }}
.b-warn {{ background:#fef3c7; color:#92400e; }}
.b-ok {{ background:#d1fae5; color:#065f46; }}
.bar {{ height: 9px; border-radius: 99px; background:#e5e7eb; overflow:hidden; margin-top: 10px; }}
.bar > span {{ display:block; height:100%; border-radius:99px; background: linear-gradient(90deg,#6366f1,#22d3ee); }}
.score {{ float:right; font-weight:800; font-size:1.25rem; color:#4f46e5; }}
.chip {{ display:inline-block; background:#eef2ff; color:#3730a3; border-radius:999px; padding:2px 10px; font-size:.72rem; margin:2px 4px 0 0; }}

/* feature tiles on home */
.tile {{ background: rgba(255,255,255,.88); border:1px solid rgba(99,102,241,.16); border-radius:18px;
  padding: 18px; height: 100%; box-shadow: 0 8px 24px -14px rgba(79,70,229,.4); }}
.tile h4 {{ margin: 6px 0 4px 0; color:#1e1b4b; }}
.tile p {{ margin:0; font-size:.88rem; color:#4b5563; }}

/* buttons */
.stButton > button, [data-testid="stFormSubmitButton"] > button {{
  background: linear-gradient(90deg,#4f46e5,#7c3aed); color:#fff; border:0; border-radius: 14px;
  padding: .65rem 1.2rem; font-weight: 600; width: 100%; box-shadow: 0 10px 22px -10px rgba(79,70,229,.8);
}}
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {{ filter: brightness(1.08); color:#fff; }}

/* top navigation */
.st-key-nav [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; gap: .4rem; }}
.st-key-nav [data-testid="stColumn"] {{ min-width: 0 !important; flex: 1 1 0 !important; }}
.st-key-nav button {{ padding: .5rem .2rem; font-size: .85rem; white-space: nowrap; border-radius: 12px; }}
.st-key-nav button[kind="secondary"], .st-key-nav button[data-testid="stBaseButton-secondary"] {{
  background: rgba(255,255,255,.85); color:#3730a3; border: 1px solid rgba(99,102,241,.3); box-shadow:none; }}
.st-key-nav button[kind="secondary"] p, .st-key-nav button[data-testid="stBaseButton-secondary"] p {{ color:#3730a3; }}
.st-key-nav button[kind="primary"] p, .st-key-nav button[data-testid="stBaseButton-primary"] p {{ color:#fff; }}
h2, h3 {{ color:#1e1b4b; }}
.footer {{ text-align:center; font-size:.82rem; color:#4b5563; margin-top: 28px; }}
</style>
""",
        unsafe_allow_html=True,
    )


def hero(img: str, pill: str, title: str, text: str):
    st.markdown(
        f'<div class="hero" style="background-image:url(\'{svg_uri(img)}\')">'
        f'<span class="pill">{escape(pill)}</span><h1>{title}</h1><p>{escape(text)}</p></div>',
        unsafe_allow_html=True,
    )


def chips(items):
    return "".join(f'<span class="chip">{escape(i)}</span>' for i in items)


# ----------------------------------------------------------------------------
# Result renderers
# ----------------------------------------------------------------------------
def render_summary(title_value: str, confidence: str, msg: str):
    tone = {"High": "b-ok", "Medium": "b-lvl", "Close call": "b-warn"}[confidence]
    st.markdown(
        f'<div class="glass"><b>{escape(title_value)}</b><br>'
        f'<span class="badge {tone}">Confidence: {escape(confidence)}</span>'
        f'<span style="font-size:.85rem;color:#4b5563">{escape(msg)}</span></div>',
        unsafe_allow_html=True,
    )


def render_10th(res: dict):
    st.markdown("## 🎯 Your result")
    best = res["results"][0]
    st.success(f"✅ Recommended path: **{best['emoji']} {best['name']}**")
    render_summary(f"Your average: {res['average']}%", res["confidence"], res["confidence_msg"])
    if res["science_hint"]:
        st.info("💡 " + res["science_hint"])

    for i, r in enumerate(res["results"]):
        top = i == 0
        lvl_cls = "b-best" if top else "b-lvl"
        label = "★ Best match" if top else ("Runner-up" if i == 1 else "Option")
        extra = ""
        if r["strong_subjects"]:
            extra += f"<br><b>Your strong subjects here:</b> {escape(', '.join(r['strong_subjects']))}"
        if r["weak_subjects"]:
            extra += f"<br><span class='badge b-warn'>Improve</span> {escape(', '.join(r['weak_subjects']))} (needs ~{STREAMS_10[r['key']]['min_key']}%+ for this path)"
        if r["matched_interests"]:
            extra += "<br><b>Matches your interests:</b><br>" + chips(r["matched_interests"])
        st.markdown(
            f'<div class="rcard {"top" if top else ""}">'
            f'<span class="score">{r["score"]:.0f}%</span>'
            f'<span class="badge {lvl_cls}">{label}</span><span class="badge b-lvl">{r["level"]}</span>'
            f'<h3>{r["emoji"]} {escape(r["name"])}</h3>'
            f'<div class="bar"><span style="width:{max(r["score"], 3):.0f}%"></span></div>'
            f'<div class="meta">{escape(r["tagline"])}'
            f'<br><b>Leads to:</b> {escape(r["next"])}'
            f'<br><b>Careers:</b> {escape(r["careers"])}{extra}</div></div>',
            unsafe_allow_html=True,
        )
    st.caption("Fit % is a guidance score from your marks and interests — not a guarantee. "
               "Talk to a teacher or career counsellor before deciding.")


def render_12th(res: dict, stream_name: str):
    st.markdown("## 🎯 Your result")
    results = res["results"]
    best = results[0]
    st.success(f"✅ Top match: **{best['emoji']} {best['name']}**")
    render_summary(f"{stream_name} — your average: {res['overall']}%", res["confidence"], res["confidence_msg"])

    st.markdown("### ⭐ Best fits for you")
    shown = results[:8]
    for i, r in enumerate(shown):
        top = i < 3
        exam_badge = {0: ("Merit-based admission", "b-ok"), 1: ("Entrance score helps", "b-lvl"),
                      2: ("Tough entrance exam", "b-warn")}[r["exam_level"]]
        extra = ""
        if r["strong_subjects"]:
            extra += f"<br><b>Your strong subjects here:</b> {escape(', '.join(r['strong_subjects']))}"
        if r["notes"]:
            extra += "<br><span class='badge b-warn'>Heads-up</span> " + escape("; ".join(r["notes"]))
        if r["matched_interests"]:
            extra += "<br><b>Matches your interests:</b><br>" + chips(r["matched_interests"])
        yrs = f"{r['years']:g} years"
        st.markdown(
            f'<div class="rcard {"top" if top else ""}">'
            f'<span class="score">{r["score"]:.0f}%</span>'
            f'<span class="badge {"b-best" if top else "b-lvl"}">{"★ Top " + str(i + 1) if top else "Also consider"}</span>'
            f'<span class="badge b-lvl">{r["level"]}</span>'
            f'<h3>{r["emoji"]} {escape(r["name"])}</h3>'
            f'<div class="bar"><span style="width:{max(r["score"], 3):.0f}%"></span></div>'
            f'<div class="meta"><span class="badge {exam_badge[1]}">{exam_badge[0]}</span>'
            f'<span class="badge b-lvl">⏱ {yrs}</span>'
            f'<br><b>Entrance / exams:</b> {escape(r["exams"])}'
            f'<br><b>Careers:</b> {escape(r["careers"])}{extra}</div></div>',
            unsafe_allow_html=True,
        )

    if res["backup"] and res["backup"] not in shown[:3]:
        b = res["backup"]
        st.info(f"🛟 **Safe backup option (merit-based admission):** {b['emoji']} {b['name']}")
    with st.expander(f"See the remaining {max(0, len(results) - len(shown))} options" if len(results) > len(shown) else "All options ranked"):
        for r in results[len(shown):] or results:
            st.write(f"{r['emoji']} **{r['name']}** — {r['score']:.0f}% ({r['level']})")
    st.caption("Fit % is a guidance score from your marks, interests and preferences — not a guarantee. "
               "Cut-offs and exams change every year, so always check the official websites.")


# ----------------------------------------------------------------------------
# Pages
# ----------------------------------------------------------------------------
def page_home():
    hero("hero_home.svg", "🎓 FREE · INSTANT · NO LOGIN", "Find the right stream & career for you",
         "Enter your marks, pick your interests, and get a clear, explainable recommendation — after 10th or after 12th.")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="tile"><div style="font-size:2rem">🎓</div><h4>After 10th</h4>'
                    '<p>Science (PCM / PCB), Commerce, Arts, Diploma or ITI — which path suits your marks and interests?</p></div>',
                    unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="tile"><div style="font-size:2rem">🚀</div><h4>After 12th</h4>'
                    '<p>Engineering, Medical, CA, Law, Design, Defence, Management and 30+ more — ranked for your stream.</p></div>',
                    unsafe_allow_html=True)
    st.markdown("")
    st.markdown("""
<div class="glass">
<b>How the prediction works</b><br>
<span style="font-size:.9rem;color:#4b5563">
1️⃣ Your marks are compared with what each path really demands (weighted by subject).<br>
2️⃣ We check where your <i>strengths</i> lie, not only your total.<br>
3️⃣ Your interests add to the score; weak must-have subjects and cut-offs reduce it.<br>
4️⃣ You see a ranked list with reasons, exams, duration and careers.
</span></div>""", unsafe_allow_html=True)
    st.caption("👆 Use the buttons at the top to choose **10th** or **12th**.")


def interests_picker(key: str):
    return st.multiselect(
        "Pick up to 4 things you enjoy (optional, but makes the result more accurate)",
        options=list(INTERESTS), format_func=lambda k: INTERESTS[k], max_selections=4, key=key,
    )


def page_10th():
    hero("hero_10th.svg", "AFTER 10th", "Which stream should I take?",
         "Enter your 10th marks (out of 100) and your interests to compare Science, Commerce, Arts, Diploma and ITI.")
    with st.form("form10"):
        st.subheader("📋 Your 10th marks")
        cols = st.columns(2)
        marks = {}
        for i, (k, label) in enumerate(SUBJECTS_10.items()):
            with cols[i % 2]:
                marks[k] = st.number_input(label, 0, 100, 60, key=f"m10_{k}")
        interests = interests_picker("int10")
        go = st.form_submit_button("🔍 Predict my stream")
    if go:
        render_10th(predict_after_10th(marks, interests))


def page_12th():
    hero("hero_12th.svg", "AFTER 12th", "What should I do after 12th?",
         "Choose the stream you studied, enter your marks, and see the best courses & careers ranked for you.")
    stream = st.selectbox("📚 Which stream did you study in 12th?", list(STREAMS_12),
                          format_func=lambda k: f"{STREAMS_12[k]['emoji']}  {STREAMS_12[k]['name']}", key="s12")
    subjects = STREAMS_12[stream]["subjects"]
    with st.form(f"form12_{stream}"):
        st.subheader("📋 Your 12th marks (out of 100)")
        cols = st.columns(2)
        marks = {}
        for i, (k, label) in enumerate(subjects.items()):
            with cols[i % 2]:
                marks[k] = st.number_input(label, 0, 100, 60, key=f"m12_{stream}_{k}")
        interests = interests_picker(f"int12_{stream}")
        c1, c2 = st.columns(2)
        with c1:
            comfort = st.select_slider("Comfort with tough entrance-exam preparation",
                                       options=["Low", "Medium", "High"], value="Medium", key=f"cmf_{stream}")
        with c2:
            length = st.radio("Preferred course length", ["Any", "Short"], horizontal=True,
                              format_func=lambda x: "Any (5+ yrs is fine)" if x == "Any" else "Shorter (≤ 4 yrs)",
                              key=f"len_{stream}")
        go = st.form_submit_button("🚀 Predict my best options")
    if go:
        render_12th(predict_after_12th(stream, marks, interests, comfort, length), STREAMS_12[stream]["name"])


def page_about():
    hero("hero_home.svg", "ABOUT", "How accurate is this?",
         "A transparent scoring model — you can always see why an option ranked where it did.")
    st.markdown("""
<div class="glass" style="font-size:.92rem;color:#374151">
<b>What it is</b><br>
A rule-based, weighted scoring system built from how each stream / course really selects students
(key subjects, typical cut-offs, entrance-exam difficulty, course length).<br><br>
<b>What it is not</b><br>
It is not trained on real admission data and cannot know your abilities, family situation, budget or exact
cut-offs in your state this year. Treat it as a smart starting point and confirm with a teacher, a counsellor
and the official admission websites.<br><br>
<b>Scoring formula</b><br>
<code>Fit = 75% × (marks match − penalties) + 25% × interests</code><br>
Marks match = 65% weighted marks + 35% "are your strengths in the subjects this path needs".
</div>""", unsafe_allow_html=True)


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
inject_css()

PAGES = {
    "home": ("🏠 Home", page_home),
    "after-10th": ("🎓 10th", page_10th),
    "after-12th": ("🚀 12th", page_12th),
    "about": ("ℹ️ About", page_about),
}


def go_to(page_key: str):
    st.session_state["page"] = page_key
    st.query_params["page"] = page_key


# first load: honour ?page=after-10th style links, otherwise Home
if "page" not in st.session_state:
    wanted = st.query_params.get("page", "home")
    st.session_state["page"] = wanted if wanted in PAGES else "home"

current = st.session_state["page"]
with st.container(key="nav"):
    for col, (key, (label, _)) in zip(st.columns(len(PAGES)), PAGES.items()):
        with col:
            st.button(label, key=f"nav_{key}", on_click=go_to, args=(key,),
                      type="primary" if key == current else "secondary", use_container_width=True)

PAGES[current][1]()

st.markdown(
    '<div class="footer">📱 <b>App made by:</b> Amit Dhaygude &nbsp;|&nbsp; '
    '📧 <a href="mailto:amitdhaygude22@gmail.com">amitdhaygude22@gmail.com</a></div>',
    unsafe_allow_html=True,
)
