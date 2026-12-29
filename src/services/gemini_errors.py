"""Turn SDK exceptions into short, readable errors.

The Interactions API raises its own exception classes, which are not subclasses
of ``google.genai.errors.APIError``. They are matched here by status code and
class name, so no private SDK module has to be imported.
"""

from __future__ import annotations


class GeminiError(Exception):
    """A failed Gemini request.

    Attributes:
        code: stable machine-readable reason, safe for the UI to branch on.
        detail: technical text for developers, with the API key removed.
    """

    def __init__(self, code: str, message: str, detail: str = "") -> None:
        super().__init__(message)
        self.code = code
        self.detail = detail


_MESSAGES = {
    "auth": "Gemini rejected the API key. Check the key and its project.",
    "bad_request": "Gemini rejected the request. See the detail for the reason.",
    "model_not_found": "The model was not found. Check the GEMINI_MODEL setting.",
    "rate_limit": "Gemini quota or rate limit reached. Wait, then try again.",
    "server": "Gemini is temporarily unavailable. Try again shortly.",
    "timeout": "Gemini took too long to answer. Try again.",
    "connection": "Could not reach Gemini. Check your internet connection.",
    "unknown": "The Gemini request failed unexpectedly.",
}


def _classify(exc: Exception) -> str:
    """Pick an error code for an SDK or network exception."""
    class_names = {cls.__name__ for cls in type(exc).__mro__}
    status = getattr(exc, "status_code", None)

    if "APITimeoutError" in class_names:
        return "timeout"
    if "APIConnectionError" in class_names:
        return "connection"
    # An invalid key can arrive as HTTP 400, not only 401 or 403.
    if status in (401, 403) or (status == 400 and "api key" in str(exc).lower()):
        return "auth"
    if status == 400:
        return "bad_request"
    if status == 404:
        return "model_not_found"
    if status == 429:
        return "rate_limit"
    if isinstance(status, int) and status >= 500:
        return "server"
    return "unknown"


def to_gemini_error(exc: Exception, api_key: str = "") -> GeminiError:
    """Convert any exception from the SDK into a ``GeminiError``."""
    code = _classify(exc)
    detail = f"{type(exc).__name__}: {exc}"
    if api_key:
        detail = detail.replace(api_key, "[redacted]")
    return GeminiError(code, _MESSAGES[code], detail[:300])
