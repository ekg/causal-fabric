"""Run exact autonomous-organization study and write data artifacts."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import autonomy_worlds  # noqa: E402


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    data_dir = HERE / "data"; data_dir.mkdir(parents=True, exist_ok=True)
    study = autonomy_worlds.build_study()
    raw = {"schema": "autonomous_organization_v1", "study": study}
    rp = data_dir / "raw.json"
    rp.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    inv = study["topology_comparison"]["invariance_summary"]
    summary = {
        "study": "autonomous_organization_refocus",
        "topology_invariance": inv,
        "path6_intact_witness": study["topology_comparison"]["by_topology"]["path"]["intact"]["optimal"]["witness"],
        "path6_growth_trace": study["topology_comparison"]["by_topology"]["path"]["intact"]["growth_trace"],
        "rule_variant_goal_summary": {
            k: {
                "goal_reachable": v.get("goal_reachable"),
                "goal_min_events": v.get("goal_min_events"),
                "max_scaffold": v.get("max_scaffold"),
                "max_role": v.get("max_role"),
            }
            for k, v in study["rule_variants_path6_and_grid"].items()
            if isinstance(v, dict) and "goal_reachable" in v
        },
        "role_direct_raw_prev_first_role": study["rule_variants_path6_and_grid"]["path_role_direct_raw_prevented"]["first_role"],
        "representation_variant": study["representation_variant"],
        "scale": {
            "checks_total": study["scale_study"]["checks_total"],
            "all_schedules_optimal": study["scale_study"]["all_schedules_optimal"],
            "exact_n6_all_match": study["scale_study"]["exact_n6_all_match"],
            "principle": study["scale_study"]["principle"],
        },
        "counterexamples": study["counterexamples"],
        "scope": study["scope"],
        "lean_theorems": ["first_writer_necessity", "autonomous_accumulation_lower_bound"],
    }
    results = {"schema": "autonomous_organization_results_v1", "summary": summary,
               "data_files": {"raw.json": sha(rp)}}
    (data_dir / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
