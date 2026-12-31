"""Run Stage-3 studies and write exact data artifacts."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import adaptive_policy_synthesis  # noqa: E402
import stochastic_local  # noqa: E402
import infinite_boundary  # noqa: E402
import fabric_families  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    data_dir = HERE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    ap = adaptive_policy_synthesis.build_study()
    st = stochastic_local.build_study()
    ib = infinite_boundary.build_study()
    ff = fabric_families.build_study()
    raw = {
        "schema": "necessary_fabric_stage3_v1",
        "adaptive_policy_synthesis": ap,
        "stochastic_local": st,
        "infinite_boundary": ib,
        "fabric_families": ff,
    }
    raw_path = data_dir / "raw.json"
    raw_path.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    summary = {
        "stage": "necessary_fabric_stage3",
        "adaptive_policy_summary": ap["summary"],
        "adaptive_lesson": ap["lesson"],
        "stochastic_contrasts": st["contrasts"],
        "stochastic_growth": st["stochastic_growth"],
        "bounded_counter_statement": ib["for_all_B_statement"],
        "bounded_counter_pairs": ib["pairs"],
        "fabric_family_summary": ff["family_summary"],
        "interface_scaling_summary": {
            "restricted_formula": ff["interface_scaling"]["restricted_relation_formula"],
            "all_rows_restricted_3n": all(r["restricted_formula_3n"] for r in ff["interface_scaling"]["rows"]),
            "full_interface_sizes": sorted(set(r["full_relation_size"] for r in ff["interface_scaling"]["rows"])),
            "full_witnesses": sorted(set(str(r["full_witness_word"]) for r in ff["interface_scaling"]["rows"])),
            "flag_relation_sizes": sorted(set(r["flag_relation_size"] for r in ff["interface_scaling"]["rows"])),
        },
        "lean_theorems": ["history_policy_collapsed_prefix_cannot_restore_distinguishable"],
        "scope": "Finite exact Stage-3 policy/stochastic/bounded-boundary/fabric computations; no physical/quantum/gravity claim; general infinite-state/stochastic/adaptive/shared-fabric laws remain open/scoped.",
    }
    results = {
        "schema": "necessary_fabric_stage3_results_v1",
        "summary": summary,
        "data_files": {"raw.json": sha256_file(raw_path)},
    }
    (data_dir / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
