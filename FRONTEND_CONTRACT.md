# Frontend contract, version 1.0 (for Suhana)

Source of truth: `src/models/response.py`. A ready example to build screens against is
`data/sample_response.json`. It is **hand-written**, not AI output or rule engine output,
and it is shortened (a real brief lists every open slot and task).

```python
import json
from pathlib import Path
from src.models.response import BriefResponse

brief = BriefResponse.model_validate(json.loads(Path("data/sample_response.json").read_text(encoding="utf-8")))
for item in brief.confirmed_requirements:
    print(item.title, item.value)
```

Every field is always present. `str | None` means the value can be `None`. Lists can be empty, never `None`.

## Top level: `BriefResponse`

| Field | Type |
| --- | --- |
| `schema_version` | `"1.0"` |
| `project_type` | `"website"`, `"online_store"`, `"unsupported"` |
| `readiness` | `"READY"`, `"PARTLY_READY"`, `"BLOCKED"`, `"NEEDS_REVIEW"` |
| `is_provisional` | `bool` |
| `coverage_percent` | `int`, 0 to 100 |
| `review_notes` | `list[str]` |
| `sources` | `list[SourceDocument]` |
| `confirmed_requirements` | `list[ConfirmedRequirement]` |
| `unclear_details` | `list[UnclearDetail]` |
| `missing_decisions` | `list[MissingDecision]` |
| `original_quotes` | `list[OriginalQuote]` |
| `deliverables` | `list[Deliverable]` |
| `client_questions` | `list[ClientQuestion]` |
| `pending_review` | `list[PendingItem]` |

`pending_review` is an addition to the six sections: AI proposals awaiting approval must not appear as confirmed.

## Nested objects

| Object | Fields |
| --- | --- |
| `SourceDocument` | `id: str`, `kind: "client_message" / "client_reply" / "freelancer_note"`, `text: str` |
| `OriginalQuote` | `id: str`, `source_id: str`, `text: str`, `start: int`, `end: int` (exclusive) |
| `ConfirmedRequirement` | `id: str`, `slot_id: SlotId`, `title: str`, `value: str`, `quote_ids: list[str]` (at least 1) |
| `UnclearDetail` | `id: str`, `slot_id: SlotId`, `title: str`, `stated_value: str / None`, `reason: str`, `criticality: Criticality`, `quote_ids: list[str]` (at least 1), `question_ids: list[str]` |
| `MissingDecision` | `id: str`, `slot_id: SlotId`, `title: str`, `criticality: Criticality`, `question_ids: list[str]` |
| `PendingItem` | `id: str`, `slot_id: SlotId`, `title: str`, `proposed_value: str`, `quote_ids: list[str]`, `problem: str / None` |
| `Deliverable` | `id: str`, `title: str`, `description: str`, `source: "template" / "human"`, `task_state: "start_now" / "blocked"`, `blocked_reason: "needs_client_answer" / "after_another_task" / None`, `waiting_on_slot_ids: list[SlotId]`, `depends_on: list[str]`, `definition_of_done: list[str]` |
| `ClientQuestion` | `id: str`, `slot_id: SlotId`, `text: str`, `rank: int` (1 first), `unblocks_deliverable_ids: list[str]`, `affects_deliverable_ids: list[str]` |

`Criticality`: `"gate"`, `"blocker"`, `"important"`, `"optional"`.

`SlotId`: `purpose`, `pages`, `product_catalogue`, `payment_provider`, `currency`, `design_direction`,
`content_and_images`, `mobile_support`, `shipping`, `hosting_and_domain`, `budget`, `deadline`.

## Notes

- Show quotes by looking up `quote_ids` in `original_quotes`.
- Escape client text before putting it into HTML.
- Do not calculate readiness or task state in the UI. Display what you receive.
