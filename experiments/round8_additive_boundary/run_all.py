"""Run all Round-8 lane A4 exact audit batteries and write results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import audit

ROOT = Path(__file__).resolve().parent

PARAMETERS = {
    "affine_rules": 16,
    "additive_rules": 8,
    "boundary_models": ["ring", "infinite", "open", "padded_ring", "padded_open"],
    "small_exhaustive_max_N": 5,
    "small_exhaustive_max_T": 5,
    "ring_support_bruteforce_max_N": 8,
    "ring_support_bruteforce_max_T": 8,
    "ring_support_wide_N": [9, 10, 11, 12],
    "ring_support_wide_T": [0, 1, 2, 3, 4, 5, 7, 8, 11, 15, 20],
    "ring_nilpotence_N": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16],
    "dyadic_small_H": [0, 1, 2, 3],
    "dyadic_small_T": [0, 1, 2, 3, 5, 6, 9, 17],
    "huge_times_ring_open": ["2^20", "2^20-1", "2^20+1", "2^64-1"],
    "huge_dyadic_cases": [
        [32, 60, "2^31-1"],
        [32, 90, "2^31-1"],
        [32, 150, "2^31-1"],
        [32, 170, "2^31-1"],
        [64, 90, "2^60+12345"],
        [64, 150, "2^60+12345"],
        [128, 90, "2^120-2^60+1"],
        [128, 150, "2^120-2^60+1"],
    ],
    "support_scaling_L": "1..10",
    "slp_enumeration_max_g": 6,
    "grammar_builders": ["slp_from_word", "slp_left_fold", "slp_padded_word",
                         "reflected_extension_slp", "dyadic_delta"],
    "cost_units": (
        "exact integer/Boolean/GF(2) counts: SLP node visits, SLP queries, "
        "GF(2) matrix multiplications, row-XOR operations, cyclic polynomial "
        "multiplications, cyclic XOR operations, support sizes, rule "
        "evaluations, and declared bits; no floating point, no wall-clock "
        "timing, no asymptotic extrapolation"
    ),
}


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def collect() -> dict:
    return {
        "lane": "round8_additive_boundary",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "boundary_definitions": {
            "ring": "finite periodic ring of width N; indices mod N",
            "infinite": "infinite line, initial word supported on [0,N), zero elsewhere; rule applied everywhere",
            "open": "fixed-zero block [0,N); cells outside clamped to 0 at every time step",
            "padded_ring": "encoding: embed word in width M with initial zero padding and run ring M",
            "padded_open": "encoding: embed word in width M with initial zero padding and run open M",
        },
        "minimal_witness_order": (
            "lexicographic by N, then T, then padding width M where applicable, "
            "then rule, then word bitmask, then target, over the declared "
            "bounded boxes; no unbounded search"
        ),
        "parameters": PARAMETERS,
        "checks": audit.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round8_additive_boundary.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": PARAMETERS,
        "source_sha256": {
            name: _sha256(ROOT / name)
            for name in ("core.py", "audit.py", "run_all.py")
        },
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out}")
    print(json.dumps(results["checks"]["total"], sort_keys=True))


if __name__ == "__main__":
    main()
