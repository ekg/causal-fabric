"""Run all Round-6 lane-6 exact examples/checks and write results + manifest."""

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
        "lane": "round6_query_bounds",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "cost_units": (
            "exact SLP node counts and declared serialization bits; exact DFA/Mealy "
            "transition-table lookups; exact ROBDD widths and residual class counts; "
            "exact CA rule-evaluation and SLP node-inspection counters; no floating "
            "point certificates and no wall-clock claims"
        ),
        "examples": ex.collect_examples(),
        "checks": c.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round6_query_bounds.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "doubling_max_g": 12,
            "periodic_word_k_max": 9,
            "obdd_n": 8,
            "ca_spacetime_ring_width": 32,
            "ca_spacetime_horizon": 64,
            "ca_cone_ring_width": 32,
            "ca_cone_t_max": 8,
            "query_class_boundary_rows": len(ex.query_class_boundaries()),
        },
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
