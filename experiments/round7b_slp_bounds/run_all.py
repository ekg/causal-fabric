"""Run all Round-7B lane-5 exact examples/checks and write results + manifest."""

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
        "lane": "round7b_slp_bounds",
        "status_labels": "proved, numerically supported, conjectural, refuted",
        "cost_units": (
            "exact SLP node-record inspections, output bit writes, rule "
            "evaluations, base SLP point queries, and GF(2) support counts; "
            "no floating point, no wall-clock certificates, no asymptotic "
            "extrapolation from bounded checks"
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
        "command": "python3 -m experiments.round7b_slp_bounds.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "doubling_max_g": 12,
            "doubling_census_max_g": 9,
            "window_battery_max_n": 7,
            "exhaustive_slp_max_g": 6,
            "exhaustive_window_max_g": 6,
            "cone_batch_ring_width": 32,
            "cone_batch_time": 8,
            "cone_batch_wrap_ring_width": 8,
            "additive_ring_widths": [2, 4, 8, 16],
            "nonlinear_ring_widths": [6, 8],
            "nonlinear_time_max": 3,
        },
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
