"""Multi-label and single-label classification pipelines, benchmarks, and leakage controls."""

from src.classification.benchmark import (
    check_optional_backends,
    get_experiment_dir,
    load_saved_evaluation_report,
    run_dataset_benchmark,
)
from src.classification.multilabel import (
    assert_artist_and_track_disjoint,
    build_candidate_pipelines,
    encode_multilabel_targets,
    parse_genre_lists,
    save_verified_model_bundle,
    select_train_genre_vocabulary,
    train_and_evaluate_multilabel_suite,
    tune_thresholds_on_validation,
)

__all__ = [
    "assert_artist_and_track_disjoint",
    "build_candidate_pipelines",
    "check_optional_backends",
    "encode_multilabel_targets",
    "get_experiment_dir",
    "load_saved_evaluation_report",
    "parse_genre_lists",
    "run_dataset_benchmark",
    "save_verified_model_bundle",
    "select_train_genre_vocabulary",
    "train_and_evaluate_multilabel_suite",
    "tune_thresholds_on_validation",
]
