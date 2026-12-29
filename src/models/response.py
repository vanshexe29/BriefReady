"""The response contract between the backend and the Streamlit frontend.

Every field is always present. "Optional" means the value may be ``None``.
Lists may be empty but are never ``None``.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.models.extraction import ProjectType, SlotId


class Readiness(StrEnum):
    """Overall state, set only by the Python rule engine."""

    READY = "READY"
    PARTLY_READY = "PARTLY_READY"
    BLOCKED = "BLOCKED"
    NEEDS_REVIEW = "NEEDS_REVIEW"


class Criticality(StrEnum):
    """How much an open slot matters, taken from the checklist template."""

    GATE = "gate"
    BLOCKER = "blocker"
    IMPORTANT = "important"
    OPTIONAL = "optional"


class _Strict(BaseModel):
    """Base class that rejects misspelled or unknown fields."""

    model_config = ConfigDict(extra="forbid")


class SourceDocument(_Strict):
    id: str
    kind: Literal["client_message", "client_reply", "freelancer_note"]
    text: str


class OriginalQuote(_Strict):
    """A verified quote. ``source.text[start:end] == text`` always holds."""

    id: str
    source_id: str
    text: str = Field(min_length=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0, description="Exclusive end position.")


class ConfirmedRequirement(_Strict):
    id: str
    slot_id: SlotId
    title: str
    value: str
    quote_ids: list[str] = Field(min_length=1)


class UnclearDetail(_Strict):
    id: str
    slot_id: SlotId
    title: str
    stated_value: str | None
    reason: str
    criticality: Criticality
    quote_ids: list[str] = Field(min_length=1)
    question_ids: list[str]


class MissingDecision(_Strict):
    id: str
    slot_id: SlotId
    title: str
    criticality: Criticality
    question_ids: list[str]


class PendingItem(_Strict):
    """An AI proposal that a human has not yet accepted, edited or rejected."""

    id: str
    slot_id: SlotId
    title: str
    proposed_value: str
    quote_ids: list[str]
    problem: str | None = Field(description="Why it needs attention, such as an unverified quote.")


class Deliverable(_Strict):
    """A task from the checklist template, or one a human added."""

    id: str
    title: str
    description: str
    source: Literal["template", "human"]
    task_state: Literal["start_now", "blocked"]
    blocked_reason: Literal["needs_client_answer", "after_another_task"] | None
    waiting_on_slot_ids: list[SlotId]
    depends_on: list[str] = Field(description="IDs of other deliverables.")
    definition_of_done: list[str]


class ClientQuestion(_Strict):
    id: str
    slot_id: SlotId
    text: str
    rank: int = Field(ge=1, description="1 is the most useful question to ask.")
    unblocks_deliverable_ids: list[str]
    affects_deliverable_ids: list[str]


class BriefResponse(_Strict):
    """Everything the frontend needs to draw one brief."""

    schema_version: Literal["1.0"]
    project_type: ProjectType
    readiness: Readiness
    is_provisional: bool
    coverage_percent: int = Field(ge=0, le=100, description="Checklist coverage, not accuracy.")
    review_notes: list[str]
    sources: list[SourceDocument]

    # The six sections the frontend asked for.
    confirmed_requirements: list[ConfirmedRequirement]
    unclear_details: list[UnclearDetail]
    missing_decisions: list[MissingDecision]
    original_quotes: list[OriginalQuote]
    deliverables: list[Deliverable]
    client_questions: list[ClientQuestion]

    pending_review: list[PendingItem]

    @model_validator(mode="after")
    def _check_references(self) -> "BriefResponse":
        """Reject duplicate IDs, dangling IDs and quotes that do not match."""

        def unique_ids(rows: list, label: str) -> set[str]:
            ids = {row.id for row in rows}
            if len(ids) != len(rows):
                raise ValueError(f"duplicate id in {label}")
            return ids

        sources = {source.id: source.text for source in self.sources}
        unique_ids(self.sources, "sources")
        quote_ids = unique_ids(self.original_quotes, "original_quotes")
        question_ids = unique_ids(self.client_questions, "client_questions")
        deliverable_ids = unique_ids(self.deliverables, "deliverables")

        for quote in self.original_quotes:
            text = sources.get(quote.source_id)
            if text is None or text[quote.start : quote.end] != quote.text:
                raise ValueError(f"quote {quote.id} does not match its source")

        for row in [*self.confirmed_requirements, *self.unclear_details, *self.pending_review]:
            if not set(row.quote_ids) <= quote_ids:
                raise ValueError(f"{row.id} refers to an unknown quote")
        for row in [*self.unclear_details, *self.missing_decisions]:
            if not set(row.question_ids) <= question_ids:
                raise ValueError(f"{row.id} refers to an unknown question")
        for row in self.deliverables:
            if not set(row.depends_on) <= deliverable_ids:
                raise ValueError(f"{row.id} depends on an unknown deliverable")
        for row in self.client_questions:
            used = {*row.unblocks_deliverable_ids, *row.affects_deliverable_ids}
            if not used <= deliverable_ids:
                raise ValueError(f"{row.id} refers to an unknown deliverable")
        return self
