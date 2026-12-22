"""Run all Round-7 lane-7 checks and write deterministic results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as c
from . import examples as ex

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def collect() -> dict:
    return {
        "lane": "round7_hardness",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "cost_units": (
            "exact SLP node counts and declared serialization bits; exact CA local "
            "rule evaluation counts, SLP point-query counts and node visits; exact "
            "integer input-size and succinct-lift bounds; no floating-point "
            "certificates, no heuristic search and no wall-clock claims"
        ),
        "examples": {
            "all_rule_orbits": ex.all_rule_orbits(),
            "focus_rules_structural_table": ex.focus_rules_structural_table(),
            "additive_rule_table": ex.additive_rule_table(),
            "explicit_to_slp": ex.explicit_to_slp_examples(),
            "doubling_chain": ex.doubling_chain_examples(12),
            "slp_transform": ex.slp_transform_examples(),
            "periodic_slp": ex.periodic_slp_examples(),
            "periodic_seed_slp": ex.periodic_seed_slp_example(),
            "constant_period_collapse": ex.constant_period_collapse_examples(),
            "input_size_table": ex.input_size_table(max_k=20),
            "lift_table": ex.lift_table(),
            "model_matrix": ex.model_matrix(),
            "citation_boundary_table": ex.citation_boundary_table(),
            "reduction_certificate_table": ex.reduction_certificate_table(),
        },
        "checks": c.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round7_hardness.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "explicit_to_slp_exhaustive_n_max": 4,
            "explicit_to_slp_exhaustive_t_max": 2,
            "window_exhaustive_rule_count": 256,
            "periodic_blocks_p_max": 3,
            "periodic_steps": [0, 1, 3, 17],
            "huge_t_values": ["2^20", "2^40+12345"],
            "input_size_max_k": 20,
            "lift_n_items": 4,
            "lift_overhead_degrees": [4, 6],
        },
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
