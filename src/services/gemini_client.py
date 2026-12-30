"""A thin wrapper around the Gemini Interactions API."""

from __future__ import annotations

from typing import Any, TypeVar

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from src.services.gemini_errors import GeminiError, to_gemini_error
from src.utils.config import Settings

SchemaT = TypeVar("SchemaT", bound=BaseModel)


def create_client(settings: Settings, http_client: Any = None) -> genai.Client:
    """Create a client with a timeout and the SDK's built-in retries.

    Args:
        settings: loaded project settings.
        http_client: replacement HTTP client, used by tests to avoid the network.
    """
    options = types.HttpOptions(
        timeout=settings.timeout_seconds * 1000,  # the SDK expects milliseconds
        retry_options=types.HttpRetryOptions(attempts=settings.max_attempts),
        httpx_client=http_client,
    )
    return genai.Client(api_key=settings.api_key, http_options=options)


def schema_for_gemini(model: type[BaseModel]) -> dict[str, Any]:
    """Return the model's JSON schema without ``maxItems``.

    Gemini rejects our schema with "too many states" when the array limit is
    included. The Pydantic model still enforces the limit on every reply.
    """

    def strip(node: Any) -> Any:
        if isinstance(node, list):
            return [strip(value) for value in node]
        if not isinstance(node, dict):
            return node
        return {
            key: strip(value)
            for key, value in node.items()
            # An integer value means the keyword, not a field with this name.
            if not (key == "maxItems" and isinstance(value, int))
        }

    return strip(model.model_json_schema())


def generate_structured(
    client: genai.Client,
    settings: Settings,
    *,
    system_instruction: str,
    user_text: str,
    schema: type[SchemaT],
    model: str | None = None,
) -> SchemaT:
    """Send one stateless request and validate the JSON reply.

    Raises:
        GeminiError: for bad input, API failures or output that fails validation.
    """
    if not user_text.strip():
        raise GeminiError("empty_input", "The message is empty.")
    if len(user_text) > settings.max_input_chars:
        raise GeminiError(
            "input_too_long",
            f"The message is longer than {settings.max_input_chars} characters.",
        )

    try:
        interaction = client.interactions.create(
            model=model or settings.model,
            system_instruction=system_instruction,
            input=user_text,
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": schema_for_gemini(schema),
            },
            store=False,
        )
    except Exception as exc:  # one boundary for every SDK and network error
        raise to_gemini_error(exc, settings.api_key) from None

    if interaction.status != "completed" or not interaction.output_text:
        raise GeminiError(
            "no_output",
            "Gemini returned no complete answer.",
            f"status={interaction.status}",
        )
    try:
        return schema.model_validate_json(interaction.output_text)
    except ValidationError as exc:
        fields = ", ".join(
            ".".join(str(part) for part in error["loc"]) or "(root)"
            for error in exc.errors()[:5]
        )
        raise GeminiError(
            "invalid_output",
            "Gemini's answer did not match the expected format.",
            f"invalid fields: {fields}",
        ) from None
