"""Live check: one structured request to each candidate model.

Run from the project root:  python -m scripts.check_gemini
This uses your real API key and quota.
"""

from __future__ import annotations

import argparse
import sys
import time

from src.models.extraction import Extraction
from src.services.gemini_client import create_client, generate_structured
from src.services.gemini_errors import GeminiError
from src.utils.config import CANDIDATE_MODELS, PROJECT_ROOT, ConfigError, load_settings

SAMPLE_MESSAGE = (
    "I want a website for my college fest. "
    "Students should register for events. "
    "We may need online payments, but we haven't decided yet."
)


def main(argv: list[str] | None = None) -> int:
    """Return 0 if all models pass, 1 if any fails, 2 for a setup problem."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", action="append", help="model ID (repeatable)")
    models = parser.parse_args(argv).model or list(CANDIDATE_MODELS)

    try:
        settings = load_settings()
    except ConfigError as exc:
        print(f"SETUP ERROR: {exc}")
        return 2

    prompt = (PROJECT_ROOT / "prompts" / "module0_smoke_test.txt").read_text(encoding="utf-8")
    client = create_client(settings)
    failures = 0

    for model in models:
        started = time.perf_counter()
        try:
            result = generate_structured(
                client,
                settings,
                system_instruction=prompt,
                user_text=SAMPLE_MESSAGE,
                schema=Extraction,
                model=model,
            )
        except GeminiError as exc:
            failures += 1
            print(f"FAIL  {model}  [{exc.code}] {exc}\n      {exc.detail}")
            continue

        seconds = time.perf_counter() - started
        print(f"PASS  {model}  {seconds:.1f}s  type={result.project_type}  items={len(result.items)}")
        for item in result.items:
            print(f"      {item.slot:<20} ambiguous={item.ambiguous!s:<5} quote={item.quote!r}")

    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
