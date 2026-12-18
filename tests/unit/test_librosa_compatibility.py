"""Regression guard for the librosa release used by the audio pipeline.

librosa 1.1.0 currently breaks beat tracking for some valid short signals in
our supported NumPy/SciPy matrix. Keep this guard until an upstream-compatible
release is verified by the end-to-end audio fixture.
"""
from __future__ import annotations

import librosa
from packaging.version import Version


def test_librosa_version_stays_within_verified_beat_tracking_range() -> None:
    version = Version(librosa.__version__)
    assert Version("1.0.1") <= version < Version("1.1.0"), (
        "The audio pipeline currently supports the verified librosa 1.0.x "
        f"series; got librosa {version}. Update only after the end-to-end "
        "GTZAN-style fixture passes across all supported Python versions."
    )
