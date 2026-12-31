
import streamlit as st
import textwrap
from src.core.brief_service import analyze_brief

st.set_page_config(
    page_title="BriefReady",
    page_icon="📋",
    layout="wide"
)

# ---------------- DESIGN AND ANIMATION ----------------

css = """
@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@700&family=Newsreader:opsz,wght@6..72,400;6..72,700&display=swap');

.stApp {
    background: #dfe5e2;
    color: #141414;
    font-family: 'Newsreader', Georgia, serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.stApp h1, .stApp h2, .stApp h3,
.stApp p, .stApp label {
    color: #141414;
    font-family: 'Newsreader', Georgia, serif;
}

.stTextArea textarea {
    background: #fff !important;
    color: #141414 !important;
    -webkit-text-fill-color: #141414;
    border: 1px solid #141414 !important;
    border-radius: 2px !important;
}

.stButton button {
    background: #141414;
    border: 0;
    border-radius: 2px;
    padding: .7rem 1.6rem;
    box-shadow: 5px 5px 0 #d6f23c;
    transition: .15s;
}

.stButton button p {
    color: #fff;
    font-weight: 700;
}

.stButton button:hover {
    transform: translate(3px, 3px);
    box-shadow: 2px 2px 0 #d6f23c;
}

[data-testid="stAlert"] * {
    color: #141414 !important;
}

.sheet {
    background: #fff;
    padding: clamp(20px, 5vw, 56px);
    box-shadow: 0 18px 40px #14141426;
    margin-bottom: 24px;
}

.brand {
    font-size: clamp(2.6rem, 7vw, 5rem);
    font-weight: 700;
    line-height: 1;
    letter-spacing: -.03em;
}

.tagline {
    margin-top: 14px;
    font-size: 1.15rem;
    color: #555;
}

.from {
    margin: 8px 0 28px;
    border-bottom: 2px solid #141414;
    padding-bottom: 12px;
}

.line {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 4px 24px;
    padding: 14px 0;
    font-size: clamp(1.15rem, 2.6vw, 1.7rem);
}

.hl {
    background: linear-gradient(var(--c), var(--c)) no-repeat 0 80% / 0% 70%;
    animation: mark .7s ease-out forwards;
}

@keyframes mark {
    to {
        background-size: 100% 70%;
    }
}

.pen {
    font: 700 clamp(1.25rem, 2.4vw, 1.6rem) 'Caveat', cursive;
    color: #d3212c;
    transform: rotate(-2deg);
    clip-path: inset(0 100% 0 0);
    animation: write .9s steps(24) forwards;
}

@keyframes write {
    to {
        clip-path: inset(-20% -5% -20% 0);
    }
}

.stamp {
    display: inline-block;
    padding: 4px 16px;
    border: 3px double #d3212c;
    color: #d3212c;
    font-weight: 700;
    font-size: 1.4rem;
    transform: rotate(-5deg);
    animation: slam .4s cubic-bezier(.2, 1.6, .4, 1);
}

.seal {
    margin-top: 20px;
    animation-delay: 5.4s;
    animation-fill-mode: both;
}

@keyframes slam {
    from {
        opacity: 0;
        transform: scale(2.5) rotate(10deg);
    }
}

@media (prefers-reduced-motion: reduce) {
    .hl, .pen, .stamp {
        animation: none;
    }

    .hl {
        background-size: 100% 70%;
    }

    .pen {
        clip-path: none;
    }
}
"""

st.markdown(
    f"<style>{textwrap.dedent(css)}</style>",
    unsafe_allow_html=True
)


# ---------------- HEADER ----------------

header_html = """
<div class="sheet">
    <div class="brand">BriefReady</div>
    <div class="tagline">
        From vague client requests to execution-ready project briefs.
    </div>
    <br>
    <div class="stamp seal">ASK BEFORE YOU BUILD</div>
</div>
"""

st.markdown(
    textwrap.dedent(header_html),
    unsafe_allow_html=True
)


# ---------------- INTRODUCTION ----------------

st.subheader("Turn unclear requests into clear requirements.")

st.write(
    "Paste a client's project description. "
    "BriefReady extracts requirements, identifies missing decisions, "
    "and prepares questions before development begins."
)

st.divider()


# ---------------- ANIMATED EXAMPLE ----------------

demo = [
    ("We need a website for our college event.", "#d6f23c", "✓ confirmed"),
    ("Students should sign up for different events.", "#d6f23c", "✓ confirmed"),
    ("Maybe we take payment online?", "#ffc2dc", "unclear, ask them!"),
    ("Make it look modern.", "#ffc2dc", "what does modern mean?"),
    ("We need it soon.", "#bfe3ff", "missing: exact date")
]

lines = "".join(
    f'<div class="line">'
    f'<div><span class="hl" style="--c:{color};animation-delay:{i * 1.1:.1f}s">{statement}</span></div>'
    f'<div class="pen" style="animation-delay:{i * 1.1 + .5:.1f}s">{note}</div>'
    f'</div>'
    for i, (statement, color, note) in enumerate(demo)
)

sample_html = f"""
<div class="sheet">
    <div style="font-size:1.6rem;font-weight:700;">
        A sample client message, checked line by line
    </div>
    <div class="from">
        How BriefReady understands a vague request
    </div>
    {lines}
    <div class="stamp seal">Ask before you build</div>
</div>
"""

st.markdown(
    textwrap.dedent(sample_html),
    unsafe_allow_html=True
)


# ---------------- USER INPUT ----------------

st.header("Submit Your Client Request")

client_request = st.text_area(
    "Paste the project description here",
    placeholder="Example: I need an e-commerce website with online payments...",
    height=200
)

if st.button("Generate Project Brief", type="primary"):
    if client_request.strip():
        st.session_state.generated_brief = True
        st.session_state.pop("edited_brief", None)
        st.session_state.pop("analysis_result", None)
        st.session_state.pop("analysed_request", None)
    else:
        st.warning("Please enter a client request first.")


# ---------------- BRIEF GENERATION ----------------

if st.session_state.get("generated_brief", False):

    if st.session_state.get("analysed_request") != client_request:

        try:
            with st.spinner("Analysing your brief with Gemini..."):
                st.session_state.analysis_result = analyze_brief(client_request)
                st.session_state.analysed_request = client_request
                st.session_state.edited_brief = ""

        except Exception as exc:
            st.session_state.analysis_result = None
            st.error(f"Analysis failed: {exc}")

    brief = st.session_state.get("analysis_result")

    if brief:

        st.divider()
        st.header("Project Brief Analysis")

        # READINESS

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Readiness", brief.readiness.value)

        with col2:
            st.metric("Checklist Coverage", f"{brief.coverage_percent}%")

        st.progress(brief.coverage_percent / 100)

        st.caption(f"Project type: {brief.project_type}")

        st.divider()

        # CONFIRMED REQUIREMENTS

        st.subheader("Confirmed Requirements")

        if brief.confirmed_requirements:
            for item in brief.confirmed_requirements:

                st.write(f"**{item.title}:** {item.value}")

                for quote_id in item.quote_ids:
                    quote = next(
                        (q for q in brief.original_quotes if q.id == quote_id),
                        None
                    )

                    if quote:
                        st.caption(f'Original evidence: "{quote.text}"')
        else:
            st.info("No confirmed requirements yet.")

        st.divider()

        # UNCLEAR DETAILS

        st.subheader("Unclear Details")

        if brief.unclear_details:
            for item in brief.unclear_details:
                st.warning(f"**{item.title}:** {item.reason}")
        else:
            st.success("No unclear details detected.")

        st.divider()

        # MISSING DECISIONS

        st.subheader("Missing Decisions")

        if brief.missing_decisions:
            for item in brief.missing_decisions:
                st.write(f"• {item.title} — {item.criticality.value}")
        else:
            st.success("No missing decisions detected.")

        st.divider()

        # DELIVERABLES

        st.subheader("Deliverables Checklist")

        for item in brief.deliverables:
            label = (
                f"{item.title} — "
                f"{item.task_state.replace('_', ' ')}"
            )

            st.checkbox(label, key=f"task_{item.id}")

        st.divider()

        # CLIENT QUESTIONS

        st.subheader("Questions for the Client")

        if brief.client_questions:
            for i, question in enumerate(brief.client_questions, 1):
                st.write(f"{i}. {question.text}")
        else:
            st.success("No questions currently required.")

        st.divider()

        # REVIEW NOTES

        st.subheader("Review Notes")

        for note in brief.review_notes:
            st.caption(note)

        st.divider()

        # EDITABLE FINAL BRIEF

        st.header("Editable Final Brief")

        generated = [
            f"PROJECT TYPE: {brief.project_type}",
            f"READINESS: {brief.readiness.value}",
            "",
            "CONFIRMED REQUIREMENTS:"
        ]

        generated += [
            f"- {x.title}: {x.value}"
            for x in brief.confirmed_requirements
        ]

        generated += ["", "UNCLEAR DETAILS:"]

        generated += [
            f"- {x.title}: {x.reason}"
            for x in brief.unclear_details
        ]

        generated += ["", "MISSING DECISIONS:"]

        generated += [
            f"- {x.title}"
            for x in brief.missing_decisions
        ]

        generated += ["", "DELIVERABLES:"]

        generated += [
            f"- {x.title} [{x.task_state}]"
            for x in brief.deliverables
        ]

        generated += ["", "QUESTIONS FOR CLIENT:"]

        generated += [
            f"- {x.text}"
            for x in brief.client_questions
        ]

        if not st.session_state.get("edited_brief"):
            st.session_state.edited_brief = "\n".join(generated)

        st.text_area(
            "Edit and finalise your brief",
            key="edited_brief",
            height=400
        )

        st.caption(
            "Select the final brief text and press Ctrl+C to copy it."
        )
