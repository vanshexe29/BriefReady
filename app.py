
import streamlit as st

from src.core.brief_service import analyze_brief, apply_review
from src.utils.config import ConfigError, load_settings
from src.services.gemini_errors import GeminiError


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="BriefReady",
    page_icon="📋",
    layout="wide"
)


# ---------------- LOOK AND ANIMATION ----------------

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

.stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label {
    color: #141414;
    font-family: 'Newsreader', Georgia, serif;
}

.stApp p, .stApp label {
    font-size: 1.12rem;
}

.stTextArea textarea, .stTextInput input {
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

/* ALERT CONTRAST FIX */

[data-testid="stAlert"] {
    background-color: #ffffff !important;
    color: #141414 !important;
    border: 1px solid #b8c2bd !important;
    border-radius: 4px !important;
}

[data-testid="stAlert"] > div {
    background-color: #ffffff !important;
    color: #141414 !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div {
    color: #141414 !important;
    -webkit-text-fill-color: #141414 !important;
}

[data-testid="stAlert"] svg {
    fill: #141414 !important;
}

[data-testid="stCode"] pre {
    background: #fff !important;
}

[data-testid="stCode"] code,
[data-testid="stCode"] code span {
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
    .hl {
        animation: none;
        background-size: 100% 70%;
    }

    .pen {
        animation: none;
        clip-path: none;
    }

    .stamp {
        animation: none;
    }
}
"""

demo = [
    ("We need a website for our college event.", "#d6f23c", "✓ confirmed"),
    ("Students should sign up for different events.", "#d6f23c", "✓ confirmed"),
    ("Maybe we take payment online?", "#ffc2dc", "unclear, ask them!"),
    ("Make it look modern.", "#ffc2dc", "what does modern mean?"),
    ("We need it soon.", "#bfe3ff", "missing: exact date")
]

lines = "".join(
    f'<div class="line"><div><span class="hl" style="--c:{color};animation-delay:{i * 1.1:.1f}s">{text}</span></div>'
    f'<div class="pen" style="animation-delay:{i * 1.1 + .5:.1f}s">{note}</div></div>'
    for i, (text, color, note) in enumerate(demo)
)

st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

st.markdown(
    f'<div class="sheet"><div class="brand">BriefReady</div>'
    f'<div class="from">A sample client message, checked line by line</div>'
    f'{lines}<div class="stamp seal">Ask before you build</div></div>',
    unsafe_allow_html=True
)


# ---------------- INTRODUCTION ----------------

st.subheader("From vague requests to execution-ready projects.")

st.write(
    "Turn unclear client requests into structured requirements "
    "and actionable project briefs."
)

st.divider()


# ---------------- HELPER FUNCTIONS ----------------

def enum_value(value):
    return value.value if hasattr(value, "value") else str(value)


def format_brief(brief, original_request):
    sections = [
        "BRIEFREADY — PROJECT BRIEF",
        "",
        f"Project type: {enum_value(brief.project_type)}",
        f"Readiness: {enum_value(brief.readiness)}",
        f"Coverage: {brief.coverage_percent}%",
        f"Provisional: {'Yes' if brief.is_provisional else 'No'}",
        "",
        "1. CONFIRMED REQUIREMENTS"
    ]

    for item in brief.confirmed_requirements:
        sections.append(f"- {item.title}: {item.value}")

    sections.extend(["", "2. UNCLEAR DETAILS"])

    for item in brief.unclear_details:
        sections.append(f"- {item.title}")

        if item.stated_value:
            sections.append(f"  Stated value: {item.stated_value}")

        sections.append(f"  Reason: {item.reason}")
        sections.append(
            f"  Criticality: {enum_value(item.criticality)}"
        )

    sections.extend(["", "3. MISSING DECISIONS"])

    for item in brief.missing_decisions:
        sections.append(
            f"- {item.title} ({enum_value(item.criticality)})"
        )

    sections.extend(["", "4. ORIGINAL REQUEST", original_request])
    sections.extend(["", "5. ORIGINAL REQUEST EVIDENCE"])

    for quote in brief.original_quotes:
        sections.append(f'- "{quote.text}"')

    sections.extend(["", "6. DELIVERABLES CHECKLIST"])

    for item in brief.deliverables:
        status = (
            "Ready to start"
            if item.task_state == "start_now"
            else "Blocked"
        )

        sections.append(f"- [ ] {item.title} — {status}")
        sections.append(f"  {item.description}")

        if item.blocked_reason:
            sections.append(
                f"  Blocked because: {enum_value(item.blocked_reason)}"
            )

        for criterion in item.definition_of_done:
            sections.append(f"  - Done when: {criterion}")

    sections.extend(["", "7. QUESTIONS FOR CLIENT"])

    for question in brief.client_questions:
        sections.append(f"- {question.text}")

    sections.extend(["", "8. PENDING HUMAN REVIEW"])

    if brief.pending_review:
        for item in brief.pending_review:
            sections.append(
                f"- {item.title}: {item.proposed_value}"
            )

            if item.problem:
                sections.append(f"  Attention: {item.problem}")
    else:
        sections.append("No pending proposals.")

    if brief.review_notes:
        sections.extend(["", "9. REVIEW NOTES"])

        for note in brief.review_notes:
            sections.append(f"- {note}")

    return "\n".join(sections)


def show_evidence(quote_ids, quote_map):
    for quote_id in quote_ids:
        quote = quote_map.get(quote_id)

        if quote:
            st.caption(f'Original evidence: "{quote}"')


# ---------------- USER INPUT ----------------

st.header("Submit Your Client Request")

client_request = st.text_area(
    "Paste the project description here",
    placeholder="Example: I need an event registration website...",
    height=200
)


# ---------------- GENERATE BRIEF ----------------

if st.button("Generate Project Brief", type="primary"):

    if not client_request.strip():
        st.warning("Please enter a client request first.")

    else:
        try:
            with st.spinner(
                "Analysing your request and preparing your brief..."
            ):
                settings = load_settings()

                response = analyze_brief(
                    client_request.strip(),
                    settings=settings
                )

            # Clear old review widget values.
            for key in list(st.session_state.keys()):
                if key.startswith("review_"):
                    del st.session_state[key]

            new_brief_text = format_brief(
                response,
                client_request.strip()
            )

            st.session_state.brief_response = response
            st.session_state.original_request = client_request.strip()
            st.session_state.edited_brief = new_brief_text
            st.session_state.final_brief_editor = new_brief_text

            st.success("Your project brief has been generated!")

        except ConfigError as exc:
            st.error(f"Configuration problem: {exc}")

            st.info(
                "Check that your Gemini API key is configured "
                "in .streamlit/secrets.toml."
            )

        except GeminiError as exc:
            st.error(str(exc))

            if exc.detail:
                with st.expander("Technical details"):
                    st.code(exc.detail)

        except ValueError as exc:
            st.error(str(exc))

        except Exception as exc:
            st.error("Something went wrong while generating the brief.")

            with st.expander("Technical details"):
                st.code(f"{type(exc).__name__}: {exc}")


# ---------------- DISPLAY REAL BACKEND RESPONSE ----------------

if "brief_response" in st.session_state:

    brief = st.session_state.brief_response
    original_request = st.session_state.original_request

    st.divider()
    st.header("Generated Project Brief")

    st.markdown(
        '<div class="stamp">Backend analysis complete</div>',
        unsafe_allow_html=True
    )

    # -------- OVERVIEW --------

    st.subheader("Project Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Readiness",
        enum_value(brief.readiness).replace("_", " ")
    )

    col2.metric(
        "Coverage",
        f"{brief.coverage_percent}%"
    )

    col3.metric(
        "Project Type",
        enum_value(brief.project_type).replace("_", " ")
    )

    if brief.is_provisional:
        st.warning(
            "This brief is provisional. Some requirements still need "
            "clarification or human review."
        )

    for note in brief.review_notes:
        st.info(note)

    quote_map = {
        quote.id: quote.text
        for quote in brief.original_quotes
    }

    # -------- CONFIRMED REQUIREMENTS --------

    st.subheader("1. Confirmed Requirements")

    if brief.confirmed_requirements:
        for item in brief.confirmed_requirements:
            with st.container(border=True):
                st.markdown(f"**{item.title}**")
                st.write(item.value)
                show_evidence(item.quote_ids, quote_map)
    else:
        st.info("No confirmed requirements identified.")

    # -------- UNCLEAR DETAILS --------

    st.subheader("2. Unclear Details")

    if brief.unclear_details:
        for item in brief.unclear_details:
            with st.container(border=True):
                st.markdown(f"**{item.title}**")

                if item.stated_value:
                    if "\nClient rejects: " in item.stated_value:
                        wants, rejects = item.stated_value.split(
                            "\nClient rejects: ", 1
                        )

                        st.markdown(f"**{wants}**")
                        st.markdown(f"**Client rejects:** {rejects}")

                    else:
                        st.markdown(
                            f"**Client's stated requirement:** "
                            f"{item.stated_value}"
                        )

                st.write(f"Why unclear: {item.reason}")

                st.caption(
                    f"Criticality: {enum_value(item.criticality)}"
                )

                show_evidence(item.quote_ids, quote_map)

    else:
        st.success("No unclear details identified.")

    # -------- MISSING DECISIONS --------

    st.subheader("3. Missing Decisions")

    if brief.missing_decisions:
        for item in brief.missing_decisions:
            with st.container(border=True):
                st.markdown(f"**{item.title}**")

                st.caption(
                    f"Criticality: {enum_value(item.criticality)}"
                )

    else:
        st.success("No missing decisions identified.")

    # -------- ORIGINAL EVIDENCE --------

    st.subheader("4. Original Request Evidence")

    st.caption(
        "These are verified excerpts from the submitted source message."
    )

    if brief.original_quotes:
        for quote in brief.original_quotes:
            st.info(quote.text)

    else:
        st.write("No evidence excerpts returned.")

    # -------- DELIVERABLES --------

    st.subheader("5. Deliverables Checklist")

    if brief.deliverables:
        for item in brief.deliverables:
            with st.container(border=True):
                st.markdown(f"**{item.title}**")
                st.write(item.description)

                if item.task_state == "start_now":
                    st.success("Ready to start")

                else:
                    st.warning("Blocked — needs further action")

                if item.blocked_reason:
                    st.caption(
                        f"Reason: {enum_value(item.blocked_reason)}"
                    )

                if item.definition_of_done:
                    st.markdown("**Definition of done**")

                    for criterion in item.definition_of_done:
                        st.write(f"- {criterion}")

                if item.waiting_on_slot_ids:
                    st.caption(
                        "Waiting on: "
                        + ", ".join(
                            str(slot)
                            for slot in item.waiting_on_slot_ids
                        )
                    )

                if item.depends_on:
                    st.caption(
                        "Depends on: " + ", ".join(item.depends_on)
                    )

    else:
        st.info("No deliverables returned.")

    # -------- CLIENT QUESTIONS --------

    st.subheader("6. Questions for Client")

    questions = sorted(
        brief.client_questions,
        key=lambda question: question.rank
    )

    if questions:
        for question in questions:
            st.markdown(
                f"**{question.rank}. {question.text}**"
            )

    else:
        st.write("No client questions generated.")

    # -------- CONFLICTS AND CLARIFICATIONS --------

    st.subheader("7. Conflicts & Important Clarifications")

    if brief.unclear_details:
        st.warning(
            "These requirements need clarification before they "
            "can be treated as implementation-ready."
        )

        for item in brief.unclear_details:
            with st.container(border=True):
                st.markdown(f"**{item.title}**")

                if item.stated_value:
                    if "\nClient rejects: " in item.stated_value:
                        wants, rejects = item.stated_value.split(
                            "\nClient rejects: ", 1
                        )

                        st.markdown(f"**{wants}**")
                        st.markdown(f"**Client rejects:** {rejects}")

                    else:
                        st.write(
                            f"**Client's stated requirement:** "
                            f"{item.stated_value}"
                        )

                st.write(
                    f"**Why clarification is needed:** {item.reason}"
                )

                st.caption(
                    f"Criticality: {enum_value(item.criticality)}"
                )

                show_evidence(item.quote_ids, quote_map)

    else:
        st.success("No unclear requirements identified.")

    # -------- PENDING REVIEW --------

    st.subheader("8. Pending Human Review")

    if brief.pending_review:
        st.warning(
            "These are AI proposals. They are not confirmed requirements "
            "until reviewed."
        )

        for item in brief.pending_review:
            with st.container(border=True):
                st.markdown(f"**{item.title}**")
                st.write(item.proposed_value)

                if item.problem:
                    st.caption(item.problem)

                show_evidence(item.quote_ids, quote_map)

    else:
        st.success("No pending proposals.")

    # -------- HUMAN REVIEW / EDITING --------

    st.divider()
    st.subheader("Review Confirmed Requirements")

    st.write(
        "You can edit confirmed requirement values before preparing "
        "your final brief."
    )

    # Reset review widgets before they are created on this run.
    if st.session_state.pop("reset_review_fields", False):
        for key in list(st.session_state.keys()):
            if key.startswith("review_"):
                del st.session_state[key]

    if brief.confirmed_requirements:

        with st.form("requirement_review_form"):

            edited_values = {}

            for item in brief.confirmed_requirements:
                edited_values[item.id] = st.text_input(
                    item.title,
                    value=item.value,
                    key=f"review_{item.id}"
                )

            submitted = st.form_submit_button(
                "Apply Requirement Changes"
            )

        if submitted:

            decisions = {
                item_id: {
                    "action": "edit",
                    "value": edited_value
                }
                for item_id, edited_value in edited_values.items()
                if edited_value.strip()
                and edited_value != next(
                    item.value
                    for item in brief.confirmed_requirements
                    if item.id == item_id
                )
            }

            if decisions:
                try:
                    updated_brief = apply_review(
                        brief,
                        decisions
                    )

                    new_brief_text = format_brief(
                        updated_brief,
                        original_request
                    )

                    st.session_state.brief_response = updated_brief
                    st.session_state.edited_brief = new_brief_text
                    st.session_state.final_brief_editor = new_brief_text

                    # Clear review fields on the next rerun.
                    st.session_state.reset_review_fields = True

                    st.success(
                        "Your requirement changes have been applied."
                    )

                    st.rerun()

                except ValueError as exc:
                    st.error(str(exc))

            else:
                st.info("No changes detected.")

    else:
        st.info("There are no confirmed requirements to edit yet.")

    # -------- FINAL EDITABLE BRIEF --------

    st.divider()
    st.subheader("9. Final Brief — Ready to Copy")

    st.write(
        "Review the generated document below. You can make additional "
        "manual edits before copying it."
    )

    # Initialize the editor only if it does not already exist.
    if "final_brief_editor" not in st.session_state:
        st.session_state.final_brief_editor = format_brief(
            brief,
            original_request
        )

    st.text_area(
        "Edit your final project brief",
        height=500,
        key="final_brief_editor"
    )

    st.session_state.edited_brief = (
        st.session_state.final_brief_editor
    )

    st.caption(
        "The final text is editable above. Copy it when you're satisfied."
    )
