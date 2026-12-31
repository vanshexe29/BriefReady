"""Deterministic decision engine for extracted client requirements.

Gemini extracts statements.
Python classifies each applicable checklist slot.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from src.core.checklist import get_checklist, get_slot_rule
from src.models.extraction import Extraction, ExtractedItem, SlotId


DecisionStatus = Literal[
    "confirmed",
    "unclear",
    "missing",
    "excluded",
    "conflict",
]


@dataclass(frozen=True)
class SlotDecision:
    slot_id: SlotId
    title: str
    criticality: str
    status: DecisionStatus
    value: str | None
    items: tuple[ExtractedItem, ...]
    reason: str | None = None


def _normalize(value: str) -> str:
    """Normalize text for comparing extracted values."""
    return " ".join(value.casefold().split())


def classify_slot(
    slot_id: SlotId,
    title: str,
    criticality: str,
    items: list[ExtractedItem],
) -> SlotDecision:
    """Classify all extracted statements belonging to one checklist slot."""

    if not items:
        return SlotDecision(
            slot_id=slot_id,
            title=title,
            criticality=criticality,
            status="missing",
            value=None,
            items=(),
            reason="The client has not mentioned this requirement.",
        )

    positive = [item for item in items if not item.negated]
    negative = [item for item in items if item.negated]

    if positive and negative:
        return SlotDecision(
            slot_id=slot_id,
            title=title,
            criticality=criticality,
            status="conflict",
            value=None,
            items=tuple(items),
            reason="The client has both requested and rejected this requirement.",
        )

    if negative:
        return SlotDecision(
            slot_id=slot_id,
            title=title,
            criticality=criticality,
            status="excluded",
            value=None,
            items=tuple(items),
            reason="The client explicitly rejected this requirement.",
        )

    multi_value_slots = {
        "pages",
        "functionality",
        "product_catalogue",
        "content_and_images",
        "shipping",
        "design_direction",
    }

    normalized_values = {
        _normalize(item.value) for item in positive
    }

    if len(normalized_values) > 1 and slot_id not in multi_value_slots:
        return SlotDecision(
            slot_id=slot_id,
            title=title,
            criticality=criticality,
            status="conflict",
            value=None,
            items=tuple(items),
            reason="Multiple different values were provided for this requirement.",
        )

    ambiguous_items = [
        item for item in positive if item.ambiguous
    ]

    if ambiguous_items:
        reasons = list(
            dict.fromkeys(
                item.ambiguity_reason.strip()
                for item in ambiguous_items
                if item.ambiguity_reason.strip()
            )
        )

        return SlotDecision(
            slot_id=slot_id,
            title=title,
            criticality=criticality,
            status="unclear",
            value="; ".join(
                dict.fromkeys(item.value for item in positive)
            ) if positive else None,
            items=tuple(items),
            reason=" ".join(reasons)
            or "The client's statement needs clarification.",
        )

    return SlotDecision(
        slot_id=slot_id,
        title=title,
        criticality=criticality,
        status="confirmed",
        value="; ".join(
            dict.fromkeys(item.value for item in positive)
        ),
        items=tuple(items),
    )


def classify_extraction(
    extraction: Extraction,
) -> tuple[SlotDecision, ...]:
    """Classify every applicable checklist slot for the project."""

    if extraction.project_type == "unsupported":
        raise ValueError(
            "Unsupported project types cannot be processed by the website checklist."
        )

    decisions = []

    rules = list(get_checklist(extraction.project_type))

    # Include payment only when mentioned in a website brief.
    if extraction.project_type == "website" and any(
        item.slot == "payment_provider" for item in extraction.items
    ):
        rules.append(get_slot_rule("payment_provider"))

    for rule in rules:
        matching_items = [
            item
            for item in extraction.items
            if item.slot == rule.slot_id
        ]

        decision = classify_slot(
            slot_id=rule.slot_id,
            title=rule.title,
            criticality=rule.criticality,
            items=matching_items,
        )

        decisions.append(decision)

    return tuple(decisions)