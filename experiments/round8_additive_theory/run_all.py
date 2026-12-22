"""Run all Round-8 lane A1 exact checks/examples and write results + manifest."""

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
        "lane": "round8_additive_theory",
        "status_labels": (
            "proved, independently reproduced, numerically supported, "
            "conjectural, refuted"
        ),
        "cost_units": (
            "exact SLP node counts, exact GF(2) matrix/vector operations, "
            "exact Frobenius submask sizes, exact subset-sum items/counts; "
            "no floating point, sampling, or wall-clock claims"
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
        "command": "python3 -m experiments.round8_additive_theory.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "rule": 102,
            "boundary": "zero-padded infinite line",
            "mask_dfa_states": 4,
            "mask_slp_states_per_level_bound": 16,
            "subset_sum_gadget_k_max": 3,
            "circuit_parity_max_inputs": 12,
            "circuit_subset_items_max": 16,
            "all_residues_k_max": 5,
            "shift_span_H_max": 4,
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
