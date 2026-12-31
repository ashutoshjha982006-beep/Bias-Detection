from pathlib import Path

from backend.reporting.experiment_registry import save_experiment_run, verify_report_numbers_traceable


def test_day15_logged_experiment_run_and_docs_exist(tmp_path: Path):
    run_log, log_path = save_experiment_run(output_dir=tmp_path)
    assert log_path.exists()
    assert run_log.dataset_events == 30
    assert 0.80 <= run_log.cohen_kappa <= 1.0

    full_baseline = next(r for r in run_log.baselines if r["system_name"] == "full_system")
    reported = {
        "dataset_events": run_log.dataset_events,
        "cohen_kappa": run_log.cohen_kappa,
        "baseline.full_system.macro_f1": full_baseline["macro_f1"],
    }
    assert verify_report_numbers_traceable(reported, log_path) is True

    # Tampered metric MUST fail traceability check
    reported["baseline.full_system.macro_f1"] = 0.9999
    assert verify_report_numbers_traceable(reported, log_path) is False

    for doc_path in (
        Path("docs/METHODOLOGY_AND_ARCHITECTURE.md"),
        Path("docs/RESULTS_AND_LIMITATIONS.md"),
        Path("docs/INTERVIEW_AND_DEMO_GUIDE.md"),
    ):
        assert doc_path.exists()
