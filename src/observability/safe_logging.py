"""Privacy-preserving application error logging."""

from __future__ import annotations

import logging
import re
import uuid

_ALLOWED_EVENTS = frozenset({
    "audio_analysis_failed",
    "audio_temp_cleanup_failed",
})
_SAFE_ERROR_TYPE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,63}$")
_LOGGER = logging.getLogger("musicscope.safe")


def log_safe_exception(event_code: str, error: BaseException) -> str:
    """Log a safe event identifier without exception text, paths, or user data.

    Returns a short correlation ID that can be shown to the user for support.
    """
    if event_code not in _ALLOWED_EVENTS:
        raise ValueError("Unsupported safe-log event code.")
    if not isinstance(error, BaseException):
        raise TypeError("error must be an exception.")

    incident_id = uuid.uuid4().hex[:12]
    error_type = type(error).__name__
    if not _SAFE_ERROR_TYPE.fullmatch(error_type):
        error_type = "Exception"
    _LOGGER.error(
        "event=%s incident_id=%s error_type=%s",
        event_code,
        incident_id,
        error_type,
    )
    return incident_id
