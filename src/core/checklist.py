"""Deterministic checklist definitions for Module 1.

Gemini extracts client statements.
This module defines which decisions apply to each project type.
Python uses these rules to calculate brief readiness.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from src.models.extraction import ProjectType, SlotId


Criticality = Literal["gate", "blocker", "important", "optional"]


@dataclass(frozen=True)
class SlotRule:
    """Definition of one checklist decision."""

    slot_id: SlotId
    title: str
    criticality: Criticality
    applies_to: tuple[ProjectType, ...]


# Single source of truth for all 13 checklist slots.
CHECKLIST: tuple[SlotRule, ...] = (
    SlotRule(
        "purpose",
        "Project purpose",
        "gate",
        ("website", "online_store"),
    ),
    SlotRule(
        "pages",
        "Required pages",
        "blocker",
        ("website", "online_store"),
    ),
    SlotRule(
        "functionality",
        "Required functionality",
        "blocker",
        ("website", "online_store"),
    ),
    SlotRule(
        "product_catalogue",
        "Product catalogue",
        "important",
        ("online_store",),
    ),
    SlotRule(
        "payment_provider",
        "Payment provider",
        "blocker",
        ("online_store",),
    ),
    SlotRule(
        "currency",
        "Currency",
        "important",
        ("online_store",),
    ),
    SlotRule(
        "design_direction",
        "Design direction",
        "important",
        ("website", "online_store"),
    ),
    SlotRule(
        "content_and_images",
        "Content and images",
        "important",
        ("website", "online_store"),
    ),
    SlotRule(
        "mobile_support",
        "Mobile support",
        "important",
        ("website", "online_store"),
    ),
    SlotRule(
        "shipping",
        "Shipping requirements",
        "blocker",
        ("online_store",),
    ),
    SlotRule(
        "hosting_and_domain",
        "Hosting and domain",
        "important",
        ("website", "online_store"),
    ),
    SlotRule(
        "budget",
        "Budget",
        "important",
        ("website", "online_store"),
    ),
    SlotRule(
        "deadline",
        "Deadline",
        "important",
        ("website", "online_store"),
    ),
)


def get_checklist(project_type: ProjectType) -> tuple[SlotRule, ...]:
    """Return only checklist rules applicable to the project type."""

    if project_type == "unsupported":
        raise ValueError(
            "Unsupported project types do not have a website checklist."
        )

    return tuple(
        rule
        for rule in CHECKLIST
        if project_type in rule.applies_to
    )


def get_slot_rule(slot_id: SlotId) -> SlotRule:
    """Find the definition for one checklist slot."""

    for rule in CHECKLIST:
        if rule.slot_id == slot_id:
            return rule

    raise ValueError(f"Unknown checklist slot: {slot_id}")


def get_applicable_slot_ids(project_type: ProjectType) -> tuple[SlotId, ...]:
    """Return applicable slot IDs in checklist order."""

    return tuple(
        rule.slot_id
        for rule in get_checklist(project_type)
    )