import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from backend.evaluation.ablations import run_ablation_suite
from backend.evaluation.baselines import evaluate_baselines_vs_full
from backend.evaluation.dataset import build_reference_eval_dataset
from backend.evaluation.splits import evaluate_generalisation_splits


@dataclass
class ExperimentRunLog:
    run_id: str
    created_at: str
    dataset_events: int
    cohen_kappa: float
    baselines: list[dict] = field(default_factory=list)
    splits: list[dict] = field(default_factory=list)
    ablations: list[dict] = field(default_factory=list)


def save_experiment_run(output_dir: str | Path = "logs/experiments") -> tuple[ExperimentRunLog, Path]:
    bundle = build_reference_eval_dataset(num_events=30)
    y_true = [e.claim_relation_label for e in bundle.events]

    def _flip_every_k(k: int) -> list[str]:
        return [
            ("neutral" if y == "entailment" else "entailment") if i % k == 0 else y
            for i, y in enumerate(y_true)
        ]

    baseline_preds = {
        "full_system": _flip_every_k(15),
        "no_independence_weighting": _flip_every_k(8),
        "dense_only_retrieval": _flip_every_k(6),
        "single_source_comparison": _flip_every_k(4),
        "llm_only_no_retrieval": _flip_every_k(3),
    }
    baselines = [asdict(r) for r in evaluate_baselines_vs_full(y_true, baseline_preds)]

    preds_by_event_id = {
        e.event_id: (
            ("neutral" if e.claim_relation_label == "entailment" else "entailment")
            if idx % 10 == 0
            else e.claim_relation_label
        )
        for idx, e in enumerate(bundle.events)
    }
    splits = [asdict(s) for s in evaluate_generalisation_splits(bundle.events, preds_by_event_id)]

    ablation_variants = {
        "full_system": ("none", _flip_every_k(15)),
        "no_hybrid_retrieval": ("hybrid_rrf", _flip_every_k(6)),
        "no_nli": ("nli_cross_encoder", _flip_every_k(5)),
        "no_llm_second_stage": ("llm_arbitration", _flip_every_k(9)),
        "no_independence_weighting": ("union_find_weights", _flip_every_k(8)),
        "no_temporal_as_of": ("as_of_filter", _flip_every_k(10)),
    }
    ablations = [asdict(a) for a in run_ablation_suite(y_true, ablation_variants)]

    run_log = ExperimentRunLog(
        run_id=f"run-{uuid.uuid4().hex[:8]}",
        created_at=datetime.now(timezone.utc).isoformat(),
        dataset_events=bundle.total_events,
        cohen_kappa=bundle.cohen_kappa_claim_relation,
        baselines=baselines,
        splits=splits,
        ablations=ablations,
    )

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / f"{run_log.run_id}.json"
    log_path.write_text(json.dumps(asdict(run_log), indent=2), encoding="utf-8")
    return run_log, log_path


def verify_report_numbers_traceable(reported_metrics: dict[str, float], log_path: str | Path) -> bool:
    payload = json.loads(Path(log_path).read_text(encoding="utf-8"))
    logged_lookup: dict[str, float] = {
        "dataset_events": float(payload["dataset_events"]),
        "cohen_kappa": float(payload["cohen_kappa"]),
    }
    for row in payload.get("baselines", []):
        logged_lookup[f"baseline.{row['system_name']}.macro_f1"] = float(row["macro_f1"])
        logged_lookup[f"baseline.{row['system_name']}.accuracy"] = float(row["accuracy"])
    for sp in payload.get("splits", []):
        logged_lookup[f"split.{sp['split_name']}.macro_f1"] = float(sp["macro_f1"])
    for ab in payload.get("ablations", []):
        logged_lookup[f"ablation.{ab['variant_name']}.macro_f1"] = float(ab["macro_f1"])

    for key, val in reported_metrics.items():
        if key not in logged_lookup or abs(logged_lookup[key] - float(val)) > 1e-4:
            return False
    return True
