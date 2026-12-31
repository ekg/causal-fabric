"""Run Stage-5 studies and write exact data artifacts."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path: sys.path.insert(0, str(HERE))
import infinite_horizon_pomdp  # noqa: E402
import shortcut_response_formula  # noqa: E402
import infinite_site_limit  # noqa: E402


def sha(p: Path) -> str: return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    data = HERE / "data"; data.mkdir(parents=True, exist_ok=True)
    ih = infinite_horizon_pomdp.build_study()
    sf = shortcut_response_formula.build_study()
    isl = infinite_site_limit.build_study()
    raw = {"schema": "necessary_fabric_stage5_v1",
           "infinite_horizon_pomdp": ih,
           "shortcut_response_formula": sf,
           "infinite_site_limit": isl}
    rp = data / "raw.json"
    rp.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    summary = {
        "stage": "necessary_fabric_stage5",
        "plateau": ih["plateau_explanation"],
        "majority_p1_4": ih["majority_probe_values_p1_4"],
        "infinite_horizon_limit": ih["majority_limit"],
        "pre_memory_infinite": ih["pre_memory_infinite"],
        "continuous_observation_scope": ih["continuous_observation_scope"],
        "shortcut_formula": sf["theorem_statement"],
        "shortcut_exhaustive": sf["exhaustive_checks"],
        "shortcut_structured": sf["structured_families"],
        "infinite_site_symbolic": isl["infinite_limit"],
        "infinite_site_assumptions": isl["required_assumptions_for_infinite_site_claims"],
        "scope": "Exact Stage-5 infinite-horizon noisy-probe value analysis, exact one-shortcut formula for all directed graphs n<=4, symbolic infinite-site limit; general continuous-observation/infinite-horizon POMDPs and general shared-fabric laws remain open/scoped; no physical/quantum/gravity claim.",
    }
    results = {"schema": "necessary_fabric_stage5_results_v1", "summary": summary,
               "data_files": {"raw.json": sha(rp)}}
    (data / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__": main()
