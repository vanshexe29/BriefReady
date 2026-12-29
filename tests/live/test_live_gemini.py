"""Real API calls. Skipped unless RUN_LIVE_TESTS=1."""

import os

import pytest

from scripts.check_gemini import main

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_LIVE_TESTS") != "1",
    reason="needs a real Gemini API key; set RUN_LIVE_TESTS=1",
)


def test_both_models_return_valid_structured_output():
    assert main([]) == 0
