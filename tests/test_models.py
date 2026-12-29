import json

import pytest
from pydantic import ValidationError

from src.models.extraction import Extraction
from src.models.response import BriefResponse
from src.utils.config import PROJECT_ROOT

SECTIONS = {
    "confirmed_requirements",
    "unclear_details",
    "missing_decisions",
    "original_quotes",
    "deliverables",
    "client_questions",
}


def sample() -> dict:
    return json.loads((PROJECT_ROOT / "data" / "sample_response.json").read_text(encoding="utf-8"))


def test_sample_matches_contract():
    response = BriefResponse.model_validate(sample())
    assert SECTIONS <= set(response.model_dump())


def test_extraction_schema_cannot_carry_decisions():
    schema = json.dumps(Extraction.model_json_schema()).lower()
    for word in ("readiness", "status", "confirmed", "deliverable", "coverage"):
        assert word not in schema


@pytest.mark.parametrize(
    "damage",
    [
        lambda d: d["original_quotes"][0].update(start=0),
        lambda d: d["confirmed_requirements"][0].update(quote_ids=["nope"]),
        lambda d: d["deliverables"][0].update(depends_on=["nope"]),
        lambda d: d.update(extra_field=1),
        lambda d: d.pop("client_questions"),
    ],
)
def test_broken_responses_are_rejected(damage):
    data = sample()
    damage(data)
    with pytest.raises(ValidationError):
        BriefResponse.model_validate(data)
