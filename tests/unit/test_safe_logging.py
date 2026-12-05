"""Tests for privacy-preserving application error logging."""

import logging

import pytest

from src.observability.safe_logging import log_safe_exception


def test_safe_log_omits_exception_message_and_returns_incident_id(caplog: pytest.LogCaptureFixture) -> None:
    secret_path = "C:/Users/example/private-audio/recording.wav"
    secret_message = f"decoder failed for {secret_path} with private payload"

    with caplog.at_level(logging.ERROR, logger="musicscope.safe"):
        incident_id = log_safe_exception("audio_analysis_failed", RuntimeError(secret_message))

    assert len(incident_id) == 12
    assert all(char in "0123456789abcdef" for char in incident_id)
    assert "event=audio_analysis_failed" in caplog.text
    assert f"incident_id={incident_id}" in caplog.text
    assert "RuntimeError" in caplog.text
    assert secret_path not in caplog.text
    assert secret_message not in caplog.text


def test_safe_log_rejects_unregistered_event_codes() -> None:
    with pytest.raises(ValueError, match="Unsupported safe-log event code"):
        log_safe_exception("user_input_was_logged", RuntimeError("private"))


def test_safe_log_rejects_non_exception_values() -> None:
    with pytest.raises(TypeError, match="must be an exception"):
        log_safe_exception("audio_analysis_failed", "not-an-exception")  # type: ignore[arg-type]
