"""Run all Round-7 lane-5 exact checks/examples and write results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as ch
from . import examples as ex

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect() -> dict:
    return {
        "lane": "round7_slp_algorithms",
        "status_labels": (
            "proved, independently reproduced, numerically supported, "
            "conjectural, refuted"
        ),
        "cost_units": (
            "exact SLP node counts and declared serialization bits; exact "
            "4x4 GF(2) matrix/row operation counts; exact Frobenius support/"
            "update counts and SLP node-inspection counts; exact expanded-row "
            "simulation rule evaluations; no floating point, sampling, or "
            "wall-clock claims"
        ),
        "examples": ex.collect_examples(),
        "checks": ch.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round7_slp_algorithms.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "additive_rule_count": len(ch.c.ADDITIVE_RULES),
            "affine_rule_count": len(ch.c.AFFINE_RULES),
            "small_max_ring_non_dyadic": 12,
            "dyadic_validation_max_height": 5,
            "large_delta_max_height": 128,
            "large_periodic_max_height": 96,
            "time_cap_cone_factor": "T+1 <= max_cells",
            "term_caps": {"max_terms": 200000, "max_updates": 20000000},
        },
        "source_files": {
            name: _sha256(ROOT / name)
            for name in ("core.py", "checks.py", "examples.py", "run_all.py")
        },
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out} ({out.stat().st_size} bytes)")
    totals = results["checks"]["total"]
    print(f"checks={totals['checks']} failures={totals['failures']}")


if __name__ == "__main__":
    main()
