"""Run all Stage-1 lanes and write exact data artifacts."""
from __future__ import annotations
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import lane_a, lane_b, lane_c, lane_c_discovery, lane_d, lane_e, lane_f  # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def main() -> None:
    data_dir = HERE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    a = lane_a.build_lane()
    b = lane_b.build_lane()
    c = lane_c.build_lane(data_dir)
    c2 = lane_c_discovery.build_lane(data_dir)
    d = lane_d.build_lane()
    e = lane_e.build_lane()
    f = lane_f.build_lane(a, b, c, d)
    raw = {
        "schema": "necessary_fabric_stage1_v1",
        "lane_a": a,
        "lane_b": b,
        "lane_c": c,
        "lane_c_discovery": c2,
        "lane_d": d,
        "lane_e": e,
        "lane_f": f,
    }
    raw_path = data_dir / "raw.json"
    raw_path.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    summary = {
        "stage": "necessary_fabric_stage1",
        "lane_profiles": a["summary"],
        "necessary_organization_result": {
            "theorem_id": b["theorem_id"],
            "theorem_statement": b["theorem_statement"],
            "positive_witness_distinct_damaged": b["positive_witness"]["distinct_damaged_states"],
            "collapse_boundary_universal_repair_exists": b["boundary_counterexample"]["universal_repair_word_up_to_length_3"] is not None,
            "finite_enumeration": b["finite_enumeration"],
        },
        "observer_equivalence": b["observer_equivalence_pair"]["bisimulation"],
        "blinded_lab": {
            "query_count": c["lab_evaluator"]["query_count"],
            "correct": c["lab_evaluator"]["correct"],
            "accuracy": c["lab_evaluator"]["accuracy"],
            "reveal_after_commitment": c["lab_evaluator"]["reveal_after_commitment"],
            "confident_wrong_count": len(c["lab_evaluator"]["confident_wrong"]),
            "learned_tree": c["lab_observer"]["learned_tree"],
        },
        "diverse_rule_discovery": c2["discovery_summary"],
        "richer_operational_profiles": a["richer_profiles"],
        "resource_lower_bound": {
            "theorem_id": b["resource_lower_bound_study"]["theorem_id"],
            "uniform": b["resource_lower_bound_study"]["uniform_cost_model"],
            "weighted": b["resource_lower_bound_study"]["weighted_cost_model_site1_2_site2_3"],
            "redundant": b["resource_lower_bound_study"]["redundant_storage_tradeoff"],
            "cost_model_comparison": b["resource_lower_bound_study"]["cost_model_comparison"],
        },
        "geometry_response": d["geometry_response_finding"],
        "geometry_layer_distinction": d["layer_distinction"],
        "lift_scope": {
            "all_physical_claims_unclaimed": e["all_physical_claims_unclaimed"],
            "lift_count": len(e["lifts"]),
        },
        "adversarial_attack_count": len(f["attacks"]),
        "adversarial_verdicts": {x["id"]: x["verdict"] for x in f["attacks"]},
    }
    results = {
        "schema": "necessary_fabric_stage1_results_v1",
        "summary": summary,
        "data_files": {
            "raw.json": sha256_file(raw_path),
            "lab_public_train.json": sha256_file(data_dir / "lab/public/train.json"),
            "lab_public_queries.json": sha256_file(data_dir / "lab/public/queries.json"),
            "lab_private_hidden.json": sha256_file(data_dir / "lab/private/hidden.json"),
            "lab_commitment.json": sha256_file(data_dir / "lab/observer/commitment.json"),
            "lab_predictions.json": sha256_file(data_dir / "lab/observer/predictions.json"),
            "discovery_public_train.json": sha256_file(data_dir / "lab_discovery/public/train.json"),
            "discovery_public_queries.json": sha256_file(data_dir / "lab_discovery/public/queries.json"),
            "discovery_private_hidden.json": sha256_file(data_dir / "lab_discovery/private/hidden.json"),
            "discovery_commitment.json": sha256_file(data_dir / "lab_discovery/observer/commitment.json"),
            "discovery_predictions.json": sha256_file(data_dir / "lab_discovery/observer/predictions.json"),
        },
    }
    (data_dir / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
