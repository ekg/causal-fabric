"""Run all Round-8 lane A2 exact checks/examples and write results + manifest."""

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
        "lane": "round8_additive_algos",
        "status_labels": (
            "proved, independently reproduced, numerically supported, "
            "conjectural, refuted"
        ),
        "cost_units": (
            "exact SLP node counts and declared program bits; exact 4x4 GF(2) "
            "matrix multiplication/addition counts and residue-key bits; exact "
            "range-query node visits; exact 2-kernel closure sizes and GF(2) "
            "span ranks; exact canonical-dyadic distinct-block counts; exact "
            "Frobenius support counts where reported; no floating point, "
            "sampling, or wall-clock claims"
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
        "command": "python3 -m experiments.round8_additive_algos.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "additive_rule_count": len(ch.r7.ADDITIVE_RULES),
            "affine_rule_count": len(ch.r7.AFFINE_RULES),
            "separator_max_k_checks": 8,
            "separator_max_k_offset_examples": 10,
            "unaligned_padded_max_k_examples": 8,
            "large_canonical_max_height": 128,
            "offset_dp_caps": {
                "max_states": 200000,
                "max_matrix_multiplications": 5000000,
            },
            "kernel_closure_cap": 100000,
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
