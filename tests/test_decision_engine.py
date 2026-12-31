import pytest

from src.core.decision_engine import classify_slot
from src.models.extraction import ExtractedItem


def make_item(
    value="Modern design",
    quote="I want a modern design",
    negated=False,
    ambiguous=False,
    ambiguity_reason="",
):
    return ExtractedItem(
        slot="design_direction",
        value=value,
        quote=quote,
        negated=negated,
        ambiguous=ambiguous,
        ambiguity_reason=ambiguity_reason,
    )


def test_missing_requirement():
    result = classify_slot("design_direction", "Design direction", "important", [])

    assert result.status == "missing"
    assert result.value is None


def test_confirmed_requirement():
    item = make_item()

    result = classify_slot(
        "design_direction", "Design direction", "important", [item]
    )

    assert result.status == "confirmed"
    assert result.value == "Modern design"


def test_unclear_requirement():
    item = make_item(
        ambiguous=True,
        ambiguity_reason="Style is not specific enough."
    )

    result = classify_slot(
        "design_direction", "Design direction", "important", [item]
    )

    assert result.status == "unclear"


def test_excluded_requirement():
    item = make_item(
        value="Online payment",
        quote="I do not want online payment",
        negated=True,
    )

    result = classify_slot(
        "design_direction", "Design direction", "important", [item]
    )

    assert result.status == "excluded"


def test_conflicting_positive_and_negative_requirements():
    positive = make_item()
    negative = make_item(
        value="Modern design",
        quote="I do not want a modern design",
        negated=True,
    )

    result = classify_slot(
        "design_direction",
        "Design direction",
        "important",
        [positive, negative],
    )

    assert result.status == "conflict"


def test_conflicting_values():
    first = make_item(value="Modern design")
    second = make_item(
        value="Minimal design",
        quote="I want a minimal design",
    )

    result = classify_slot(
        "design_direction",
        "Design direction",
        "important",
        [first, second],
    )

    assert result.status == "confirmed"


def test_same_value_with_different_spacing_is_not_conflict():
    first = make_item(value="Modern design")
    second = make_item(
        value="  modern   design ",
        quote="Please make it modern",
    )

    result = classify_slot(
        "design_direction",
        "Design direction",
        "important",
        [first, second],
    )

    assert result.status == "confirmed"
