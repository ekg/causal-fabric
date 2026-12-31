"""Run Stage-4 studies and write exact data artifacts."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import stochastic_pomdp  # noqa: E402
import infinite_site_uniformity  # noqa: E402
import fabric_response_law  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    data_dir = HERE / "data"; data_dir.mkdir(parents=True, exist_ok=True)
    pom = stochastic_pomdp.build_study()
    isu = infinite_site_uniformity.build_study()
    frl = fabric_response_law.build_study()
    raw = {
        "schema": "necessary_fabric_stage4_v1",
        "stochastic_pomdp": pom,
        "infinite_site_uniformity": isu,
        "fabric_response_law": frl,
    }
    raw_path = data_dir / "raw.json"
    raw_path.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    summary = {
        "stage": "necessary_fabric_stage4",
        "pomdp_horizon_values": {
            label: w["horizon_values"] for label, w in pom["worlds"].items()
        },
        "pomdp_pre_memory_comparison": pom["pre_memory_comparison_p1_4"],
        "pomdp_lesson": pom["lesson"],
        "infinite_site_rows": isu["line_repair_rows"],
        "infinite_site_statement": isu["no_uniform_budget_statement"],
        "fabric_law_exhaustive": frl["exhaustive_small_graphs"],
        "fabric_law_counterexamples": frl["eccentricity_gt_2_counterexamples"],
        "fabric_law_statement": frl["theorem_statement"],
        "lean_theorems": [
            "bounded_counter_no_uniform_finite_depth",
            "bounded_counter_separating_word",
        ],
        "scope": "Stage-4 exact finite-horizon POMDP, infinite-site finite-n nonuniformity, and bounded-eccentricity shortcut response theorem; no physical/quantum/gravity claim; general infinite-state/stochastic/shared-fabric laws remain open/scoped.",
    }
    results = {
        "schema": "necessary_fabric_stage4_results_v1",
        "summary": summary,
        "data_files": {"raw.json": sha256_file(raw_path)},
    }
    (data_dir / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
