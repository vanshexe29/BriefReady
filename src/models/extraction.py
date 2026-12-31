"""What Gemini is allowed to return: proposals only.

There is deliberately no status, readiness, score, task or deliverable field.
Those are decided by Python and by the human reviewer.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

#: Fixed checklist slots. The Module 1 template must use exactly these IDs.
SlotId = Literal[
    "purpose",
    "pages",
    "functionality",
    "product_catalogue",
    "payment_provider",
    "currency",
    "design_direction",
    "content_and_images",
    "mobile_support",
    "shipping",
    "hosting_and_domain",
    "budget",
    "deadline",
]

ProjectType = Literal["website", "online_store", "unsupported"]


class ExtractedItem(BaseModel):
    """One statement found in the client's message."""

    model_config = ConfigDict(extra="forbid")

    slot: SlotId
    value: str = Field(min_length=1, max_length=300, description="What the client asked for.")
    quote: str = Field(
        min_length=2,
        max_length=500,
        description="Text copied character for character from the message.",
    )
    negated: bool = Field(description="True if the client says they do NOT want this.")
    ambiguous: bool = Field(description="True if the statement is not specific enough to build.")
    ambiguity_reason: str = Field(max_length=300, description="Empty if not ambiguous.")


class Extraction(BaseModel):
    """The complete model reply."""

    model_config = ConfigDict(extra="forbid")

    project_type: ProjectType
    items: list[ExtractedItem] = Field(max_length=40)