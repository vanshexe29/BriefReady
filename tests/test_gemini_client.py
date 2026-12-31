"""Runs the real SDK against a fake HTTP transport. No network, no key."""

import json

import httpx2
import pytest

from src.models.extraction import Extraction
from src.services.gemini_client import create_client, generate_structured
from src.services.gemini_errors import GeminiError
from src.utils.config import Settings

SETTINGS = Settings(api_key="test-key-123", max_attempts=1)
VALID = {
    "project_type": "website",
    "items": [
        {
            "slot": "mobile_support",
            "value": "Mobile-friendly",
            "quote": "mobile-friendly",
            "negated": False,
            "ambiguous": False,
            "ambiguity_reason": "",
        }
    ],
}


def completed(text: str, status: str = "completed") -> dict:
    step = {"type": "model_output", "content": [{"type": "text", "text": text}]}
    return {"id": "i1", "status": status, "steps": [step] if text else []}


def call(handler, settings=SETTINGS, text="Make it mobile-friendly."):
    client = create_client(settings, httpx2.Client(transport=httpx2.MockTransport(handler)))
    return generate_structured(
        client, settings, system_instruction="extract", user_text=text, schema=Extraction
    )


def test_valid_reply_and_request_shape():
    sent = []

    def handler(request):
        sent.append(json.loads(request.content))
        return httpx2.Response(200, json=completed(json.dumps(VALID)))

    assert call(handler).items[0].slot == "mobile_support"
    assert sent[0]["store"] is False
    assert sent[0]["model"] == "gemini-3.5-flash-lite"
    assert sent[0]["response_format"]["schema"]["additionalProperties"] is False


@pytest.mark.parametrize(
    ("status", "message", "code"),
    [
        (400, "API key not valid", "auth"),
        (400, "bad field", "bad_request"),
        (403, "denied", "auth"),
        (404, "no model", "model_not_found"),
        (429, "quota", "rate_limit"),
        (503, "busy", "server"),
    ],
)
def test_http_errors(status, message, code):
    with pytest.raises(GeminiError) as caught:
        call(lambda _: httpx2.Response(status, json={"error": {"message": message}}))
    assert caught.value.code == code


@pytest.mark.parametrize(
    ("error", "code"),
    [(httpx2.ConnectTimeout, "timeout"), (httpx2.ConnectError, "connection")],
)
def test_network_errors(error, code):
    def handler(request):
        raise error("boom", request=request)

    with pytest.raises(GeminiError) as caught:
        call(handler)
    assert caught.value.code == code


def test_sdk_retries_up_to_max_attempts():
    calls = []

    def handler(request):
        calls.append(request)
        return httpx2.Response(429, json={"error": {"message": "quota"}})

    with pytest.raises(GeminiError):
        call(handler, Settings(api_key="k", max_attempts=2))
    assert len(calls) == 2


def test_api_key_is_redacted():
    body = {"error": {"message": "bad key test-key-123"}}
    with pytest.raises(GeminiError) as caught:
        call(lambda _: httpx2.Response(403, json=body))
    assert "test-key-123" not in caught.value.detail


@pytest.mark.parametrize(
    ("reply", "code"),
    [
        (completed("not json"), "invalid_output"),
        (completed(json.dumps({**VALID, "readiness": "READY"})), "invalid_output"),
        (completed("", "failed"), "no_output"),
        (completed(json.dumps(VALID), "incomplete"), "no_output"),
    ],
)
def test_bad_replies(reply, code):
    with pytest.raises(GeminiError) as caught:
        call(lambda _: httpx2.Response(200, json=reply))
    assert caught.value.code == code


@pytest.mark.parametrize(("text", "code"), [("  ", "empty_input"), ("a" * 8001, "input_too_long")])
def test_bad_input_is_rejected_before_any_request(text, code):
    def handler(_):
        raise AssertionError("no request expected")

    with pytest.raises(GeminiError) as caught:
        call(handler, text=text)
    assert caught.value.code == code


def test_outgoing_schema_drops_only_the_array_limit():
    sent = []

    def handler(request):
        sent.append(json.loads(request.content)["response_format"]["schema"])
        return httpx2.Response(200, json=completed(json.dumps(VALID)))

    call(handler)
    local = Extraction.model_json_schema()
    assert local["properties"]["items"].pop("maxItems") == 40
    assert sent[0] == local


def test_item_limit_is_still_enforced_locally():
    too_many = {**VALID, "items": VALID["items"] * 41}
    with pytest.raises(GeminiError) as caught:
        call(lambda _: httpx2.Response(200, json=completed(json.dumps(too_many))))
    assert caught.value.code == "invalid_output"
