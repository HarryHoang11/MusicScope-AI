"""Health monitoring and graceful-degradation behavior tests."""

from __future__ import annotations

from types import SimpleNamespace

import src.observability.health as health


def _platform(**overrides):
    values = {
        "metadata_available": True,
        "metadata_tracks_count": 55609,
        "audio_status": "BLOCKED",
        "local_audio_files_count": 0,
        "trained_model_available": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_health_report_degrades_without_real_audio_or_trained_model(monkeypatch):
    monkeypatch.setattr(health, "inspect_platform_status", lambda: _platform())
    report = health.build_health_report()

    assert report["overall"] == "DEGRADED"
    assert report["data_mode"] == "REAL_METADATA_ONLY"
    assert report["model_trained"] is False
    states = {item["component"]: item["status"] for item in report["checks"]}
    assert states["verified_metadata"] == "PASS"
    assert states["real_audio_pipeline"] == "BLOCKED"
    assert states["trained_model"] == "NOT_TRAINED"


def test_health_report_recovers_when_all_required_stages_are_verified(monkeypatch):
    monkeypatch.setattr(
        health,
        "inspect_platform_status",
        lambda: _platform(
            audio_status="VERIFIED",
            local_audio_files_count=12,
            trained_model_available=True,
        ),
    )
    report = health.build_health_report()

    assert report["overall"] == "HEALTHY"
    assert report["model_trained"] is True
    assert all(item["status"] in {"PASS", "DISABLED"} for item in report["checks"])


def test_missing_metadata_marks_application_unavailable(monkeypatch):
    monkeypatch.setattr(
        health,
        "inspect_platform_status",
        lambda: _platform(metadata_available=False, metadata_tracks_count=0),
    )
    report = health.build_health_report()

    assert report["overall"] == "UNAVAILABLE"
    assert report["checks"][0]["status"] == "UNAVAILABLE"


def test_health_error_does_not_expose_exception_message_or_path(monkeypatch):
    secret = "C:/private/user/audio-secret.wav"

    def fail():
        raise RuntimeError(secret)

    monkeypatch.setattr(health, "inspect_platform_status", fail)
    report = health.build_health_report()
    rendered = repr(report)

    assert report["overall"] == "UNAVAILABLE"
    assert secret not in rendered
    assert "RuntimeError" in rendered
