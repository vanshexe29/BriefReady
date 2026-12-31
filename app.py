import streamlit as st
from src.core.brief_service import analyze_brief

st.set_page_config(
    page_title="BriefReady",
    page_icon="📋",
    layout="wide"
)

# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,700&display=swap');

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
    border: 1px solid #141414 !important;
    border-radius: 3px !important;
}

.stButton button {
    background: #141414;
    color: white;
    border: 0;
    border-radius: 3px;
    padding: .7rem 1.6rem;
    box-shadow: 5px 5px 0 #d6f23c;
}

.stButton button p {
    color: white;
    font-weight: 700;
}

.stButton button:hover {
    transform: translate(2px, 2px);
    box-shadow: 2px 2px 0 #d6f23c;
}

[data-testid="stAlert"] * {
    color: #141414 !important;
}

.sheet {
    background: white;
    padding: clamp(24px, 5vw, 56px);
    box-shadow: 0 18px 40px #14141426;
    margin-bottom: 28px;
}

.brand {
    font-size: clamp(3rem, 7vw, 5rem);
    font-weight: 700;
    line-height: 1;
    letter-spacing: -.04em;
}

.tagline {
    font-size: 1.15rem;
    margin-top: 14px;
    color: #555;
}

.stamp {
    display: inline-block;
    padding: 5px 14px;
    border: 2px solid #d3212c;
    color: #d3212c;
    font-weight: 700;
    letter-spacing: 1px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div class="sheet">
    <div class="brand">BriefReady</div>
    <div class="tagline">
        From vague client requests to execution-ready project briefs.
    </div>
    <br>
    <div class="stamp">ASK BEFORE YOU BUILD</div>
</div>
""", unsafe_allow_html=True)


# ---------------- INTRODUCTION ----------------

st.subheader("Turn unclear requests into clear requirements.")

st.write(
    "Paste a client's project description. "
    "BriefReady extracts requirements, identifies missing decisions, "
    "and prepares questions before development begins."
)

st.divider()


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