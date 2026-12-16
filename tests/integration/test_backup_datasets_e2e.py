"""End-to-end integration tests for backup datasets (audio -> cache -> ML benchmark -> UI services)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf
from streamlit.testing.v1 import AppTest

from src.classification.benchmark import run_dataset_benchmark
from src.data.adapters import GTZANAdapter, build_cross_dataset_summary_df, inspect_all_datasets
from src.feature_extraction.pipeline import extract_and_cache_dataset_features
from src.services.backup_dataset_service import (
    get_backup_benchmark_report,
    get_backup_feature_status_map,
    load_failed_tracks_log,
    load_real_cached_features,
)


def test_end_to_end_gtzan_style_backup_pipeline(tmp_path: Path) -> None:
    data_root = tmp_path / "gtzan_e2e"
    cache_root = tmp_path / "cache"
    exp_root = tmp_path / "experiments"
    sr = 22050
    t = np.linspace(0, 1.5, int(sr * 1.5), endpoint=False, dtype=np.float32)

    genres = ("blues", "classical", "jazz")
    freqs = {"blues": 220.0, "classical": 550.0, "jazz": 990.0}
    for genre in genres:
        gdir = data_root / "genres" / genre
        gdir.mkdir(parents=True, exist_ok=True)
        for idx in range(7):
            wav = 0.25 * np.sin(2.0 * np.pi * (freqs[genre] + idx * 9.0) * t)
            sf.write(gdir / f"{genre}.{idx:05d}.wav", wav, sr)

    # Inject one corrupt audio file cleanly handled end-to-end
    (data_root / "genres" / "jazz" / "jazz.00006.wav").write_bytes(b"corrupt")

    adapter = GTZANAdapter(root_dir=data_root)
    manifest = adapter.inspect_status(verify_audio=True)
    assert manifest.audio_files_valid == 20
    assert manifest.audio_files_corrupted == 1

    catalog = adapter.load_metadata(clean_only=False)
    fe_status = extract_and_cache_dataset_features(
        dataset_id="gtzan",
        catalog_df=catalog,
        cache_root=cache_root,
        target_sr=sr,
        extract_mel=True,
        n_mels=64,
        target_mel_frames=64,
    )
    assert fe_status["extracted_count"] == 20, (
        "Expected all 20 audio files that passed adapter validation to produce features; "
        f"got extracted_count={fe_status['extracted_count']}, "
        f"failed_count={fe_status['failed_count']}. "
        f"Failure records: {load_failed_tracks_log('gtzan', cache_root=cache_root).to_dict(orient='records')}"
    )
    assert fe_status["failed_count"] == 1

    feat_status_map = get_backup_feature_status_map(cache_root=cache_root)
    assert feat_status_map["gtzan"]["cache_available"] is True
    df_feat = load_real_cached_features("gtzan", cache_root=cache_root)
    assert df_feat is not None and len(df_feat) == 20
    assert len(load_failed_tracks_log("gtzan", cache_root=cache_root)) == 1

    report = run_dataset_benchmark(
        dataset_id="gtzan",
        df_features=df_feat,
        task_type="single_label",
        taxonomy_name="gtzan_3_genre_fixture",
        mel_npz_path=Path(fe_status["mel_npz"]),
        seed=42,
        allow_synthetic=False,
        experiments_root=exp_root,
        save_artifacts=True,
    )
    assert report["verified_real_data"] is True
    assert get_backup_benchmark_report("gtzan", experiments_root=exp_root) is not None

    # Registry summary should never mark cross-taxonomy scores comparable
    summary_df = build_cross_dataset_summary_df(inspect_all_datasets(verify_audio=False, custom_roots={"gtzan": data_root}))
    assert not bool(summary_df["cross_taxonomy_comparable"].any())


def test_streamlit_backup_dataset_pages_render_and_gate_missing_models() -> None:
    repo_root = Path(__file__).resolve().parents[2]

    at1 = AppTest.from_file(str(repo_root / "pages/01_Overview.py"), default_timeout=45)
    at1.run()
    assert not at1.exception
    assert any("Dataset Status & Comparison" in s.value for s in at1.subheader)
    assert at1.warning, "Cross-taxonomy caveat warning must remain visible on Overview page"

    at3 = AppTest.from_file(str(repo_root / "pages/03_Audio_Features.py"), default_timeout=45)
    at3.run()
    assert not at3.exception
    assert any("Trạng thái Trích xuất Đặc trưng Audio Thực tế" in s.value for s in at3.subheader)

    at8 = AppTest.from_file(str(repo_root / "pages/08_Genre_Classification.py"), default_timeout=45)
    at8.run()
    assert not at8.exception
    assert any("Tập Dự phòng" in s.value for s in at8.subheader)

    # Selecting magnatagatune (no extracted audio / no trained artifact) MUST NOT show trained model state
    seg8 = next(w for w in at8.segmented_control if w.key == "ml_backup_ds_classification")
    seg8.set_value("magnatagatune").run()
    assert not at8.exception
    assert any("CHƯA CÓ MÔ HÌNH ĐƯỢC HUẤN LUYỆN" in w.value for w in at8.warning)

    at9 = AppTest.from_file(str(repo_root / "pages/09_Model_Evaluation.py"), default_timeout=45)
    at9.run()
    assert not at9.exception
    assert any("Ma trận Nhầm lẫn trên Dữ liệu Audio Thật" in s.value for s in at9.subheader)
