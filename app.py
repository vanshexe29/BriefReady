import streamlit as st

st.set_page_config(page_title="BriefReady", page_icon="📋", layout="wide")

# ---------------- LOOK AND ANIMATION ----------------
css = """
@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@700&family=Newsreader:opsz,wght@6..72,400;6..72,700&display=swap');
.stApp { background:#dfe5e2; color:#141414; font-family:'Newsreader',Georgia,serif; }
header[data-testid="stHeader"] { background:transparent; }
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label { color:#141414; font-family:'Newsreader',Georgia,serif; }
.stApp p,.stApp label { font-size:1.12rem; }
.stTextArea textarea { background:#fff !important; color:#141414 !important; -webkit-text-fill-color:#141414; border:1px solid #141414 !important; border-radius:2px !important; }
.stButton button { background:#141414; border:0; border-radius:2px; padding:.7rem 1.6rem; box-shadow:5px 5px 0 #d6f23c; transition:.15s; }
.stButton button p { color:#fff; font-weight:700; }
.stButton button:hover { transform:translate(3px,3px); box-shadow:2px 2px 0 #d6f23c; }
[data-testid="stAlert"] * { color:#141414 !important; }
[data-testid="stCode"] pre { background:#fff !important; }
[data-testid="stCode"] code,[data-testid="stCode"] code span { color:#141414 !important; }

.sheet { background:#fff; padding:clamp(20px,5vw,56px); box-shadow:0 18px 40px #14141426; margin-bottom:24px; }
.brand { font-size:clamp(2.6rem,7vw,5rem); font-weight:700; line-height:1; letter-spacing:-.03em; }
.from { margin:8px 0 28px; border-bottom:2px solid #141414; padding-bottom:12px; }
.line { display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:4px 24px; padding:14px 0; font-size:clamp(1.15rem,2.6vw,1.7rem); }
.hl { background:linear-gradient(var(--c),var(--c)) no-repeat 0 80% / 0% 70%; animation:mark .7s ease-out forwards; }
@keyframes mark { to { background-size:100% 70%; } }
.pen { font:700 clamp(1.25rem,2.4vw,1.6rem) 'Caveat',cursive; color:#d3212c; transform:rotate(-2deg); clip-path:inset(0 100% 0 0); animation:write .9s steps(24) forwards; }
@keyframes write { to { clip-path:inset(-20% -5% -20% 0); } }
.stamp { display:inline-block; padding:4px 16px; border:3px double #d3212c; color:#d3212c; font-weight:700; font-size:1.4rem; transform:rotate(-5deg); animation:slam .4s cubic-bezier(.2,1.6,.4,1); }
.seal { margin-top:20px; animation-delay:5.4s; animation-fill-mode:both; }
@keyframes slam { from { opacity:0; transform:scale(2.5) rotate(10deg); } }
@media (prefers-reduced-motion:reduce) {
.hl { animation:none; background-size:100% 70%; }
.pen { animation:none; clip-path:none; }
.stamp { animation:none; }
}
"""

demo = [("We need a website for our college event.", "#d6f23c", "✓ confirmed"),
        ("Students should sign up for different events.", "#d6f23c", "✓ confirmed"),
        ("Maybe we take payment online?", "#ffc2dc", "unclear, ask them!"),
        ("Make it look modern.", "#ffc2dc", "what does modern mean?"),
        ("We need it soon.", "#bfe3ff", "missing: exact date")]
lines = "".join(
    f'<div class="line"><div><span class="hl" style="--c:{c};animation-delay:{i * 1.1:.1f}s">{text}</span></div>'
    f'<div class="pen" style="animation-delay:{i * 1.1 + .5:.1f}s">{note}</div></div>'
    for i, (text, c, note) in enumerate(demo)
)

st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
st.markdown(
    f'<div class="sheet"><div class="brand">BriefReady</div>'
    f'<div class="from">A sample client message, checked line by line</div>{lines}'
    f'<div class="stamp seal">Ask before you build</div></div>',
    unsafe_allow_html=True
)

# ---------------- INTRODUCTION ----------------
st.subheader("From vague requests to execution-ready projects.")
st.write("Turn unclear client requests into structured requirements and actionable project briefs.")
st.divider()

# ---------------- USER INPUT ----------------
st.header("Submit Your Client Request")
client_request = st.text_area(
    "Paste the project description here",
    placeholder="Example: I need an event registration website...",
    height=200
)

if st.button("Generate Project Brief", type="primary"):
    if client_request.strip():
        st.session_state.generated_brief = True
        st.session_state.pop("edited_brief", None)
    else:
        st.warning("Please enter a client request first.")

# ---------------- BRIEF GENERATION ----------------
if st.session_state.get("generated_brief", False):
    st.subheader("Generated Project Brief")
    st.markdown('<div class="stamp">Sample brief ready</div>', unsafe_allow_html=True)

    # Temporary sample data.
    # This will later be replaced by Vansh's backend response.
    brief_data = {
        "confirmed_requirements": ["Event registration website", "Participant registration",
                                   "Admin can view registrations"],
        "unclear_details": ["Confirmation method is not specified",
                            "Online payment requirement is unclear",
                            "Registration limits are not decided"],
        "missing_decisions": ["Project deadline", "Admin access permissions",
                              "Maximum registrations per event"],
        "original_quotes": ["Students should be able to register for different events",
                            "An admin should be able to see all registrations",
                            "Online payment may be required"],
        "deliverables": ["Registration page", "Confirmation system",
                         "Registration data storage"],
        "client_questions": ["Is online payment required?",
                             "How should participants receive confirmation?",
                             "Is there a registration limit?"]
    }

    def format_brief(data, original_request):
        def bullets(key, mark="- "):
            return "\n".join(mark + item for item in data[key])

        questions = "\n".join(f"{i}. {q}" for i, q in enumerate(data["client_questions"], 1))
        return (
            f"CONFIRMED REQUIREMENTS\n{bullets('confirmed_requirements')}\n\n"
            f"UNCLEAR DETAILS\n{bullets('unclear_details')}\n\n"
            f"MISSING DECISIONS\n{bullets('missing_decisions')}\n\n"
            f"ORIGINAL REQUEST\n{original_request}\n\n"
            f"ORIGINAL REQUEST EVIDENCE\n{bullets('original_quotes')}\n\n"
            f"DELIVERABLES CHECKLIST\n{bullets('deliverables', '- [ ] ')}\n\n"
            f"QUESTIONS FOR CLIENT\n{questions}"
        )

    st.markdown("### 1. Confirmed Requirements")
    for item in brief_data["confirmed_requirements"]:
        st.write("✓", item)

    st.markdown("### 2. Unclear Details")
    for item in brief_data["unclear_details"]:
        st.warning(item)

    st.markdown("### 3. Missing Decisions")
    for item in brief_data["missing_decisions"]:
        st.write("•", item)

    st.markdown("### 4. Original Request Evidence (sample)")
    for quote in brief_data["original_quotes"]:
        st.info(quote)

    st.markdown("### 5. Deliverables Checklist")
    for i, item in enumerate(brief_data["deliverables"]):
        st.checkbox(item, key=f"deliverable_{i}")

    st.markdown("### 6. Questions for Client")
    for i, question in enumerate(brief_data["client_questions"], 1):
        st.write(f"{i}. {question}")

    st.divider()
    st.markdown("### Edit Your Project Brief")
    if "edited_brief" not in st.session_state:
        st.session_state.edited_brief = format_brief(brief_data, client_request)

    st.text_area("Make changes to your brief", height=450, key="edited_brief")

    st.markdown("### Final Brief — Ready to Copy")
    st.code(st.session_state.edited_brief, language="text")