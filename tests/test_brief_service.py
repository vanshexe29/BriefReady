from src.core.brief_service import analyze_brief
from src.models.extraction import Extraction, ExtractedItem


def test_website_payment_mention_creates_matching_deliverable(monkeypatch):
    client_message = (
        "We need a website for our college event. "
        "Students should register. "
        "Maybe we should accept online payments."
    )

    extraction = Extraction(
        project_type="website",
        items=[
            ExtractedItem(
                slot="purpose",
                value="Website for college event",
                quote="We need a website for our college event.",
                negated=False,
                ambiguous=False,
                ambiguity_reason="",
            ),
            ExtractedItem(
                slot="functionality",
                value="Student registration",
                quote="Students should register.",
                negated=False,
                ambiguous=False,
                ambiguity_reason="",
            ),
            ExtractedItem(
                slot="payment_provider",
                value="Online payments",
                quote="Maybe we should accept online payments.",
                negated=False,
                ambiguous=True,
                ambiguity_reason="The client is undecided about online payments.",
            ),
        ],
    )

    monkeypatch.setattr(
        "src.core.brief_service.generate_structured",
        lambda *args, **kwargs: extraction,
    )

    brief = analyze_brief(
        client_message,
        settings=object(),
        client=object(),
    )

    payment_deliverable = next(
        d for d in brief.deliverables
        if d.id == "deliverable-payment_provider"
    )

    payment_question = next(
        q for q in brief.client_questions
        if q.id == "question-payment_provider"
    )

    assert payment_deliverable.task_state == "blocked"
    assert "payment_provider" in payment_deliverable.waiting_on_slot_ids

    assert payment_question.unblocks_deliverable_ids == [
        "deliverable-payment_provider"
    ]