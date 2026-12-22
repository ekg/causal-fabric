"""Run all Round-7B lane-6 exact checks and write data/results.json."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as ch
from . import rules as rl

ROOT = Path(__file__).resolve().parent


def collect() -> dict:
    classification = ch.check_classification_and_properties()
    coverage = rl.coverage_summary()
    checks = {
        "slp_monoid": ch.check_slp_monoid_battery(),
        "classification": classification,
        "eventual_period_nilpotence": ch.check_eventual_period_and_nilpotence_witnesses(),
        "family_battery": ch.check_family_battery(),
        "larger_width_selected": ch.check_larger_width_selected(),
        "large_time_small_rings": ch.check_large_time_small_rings(),
        "large_compressed_periodic_rows": ch.check_large_compressed_periodic_rows(),
        "affine_support_shortcuts": ch.check_affine_support_and_shortcuts(),
        "block_ca": ch.check_block_ca_battery(),
        "uncovered_permutivity": ch.check_uncovered_and_permutivity(),
    }
    failure_fields = []
    for name, value in checks.items():
        if isinstance(value, dict) and "failures" in value:
            failure_fields.append(value["failures"])
        if name == "larger_width_selected" and "result" in value:
            failure_fields.append(value["result"]["failures"])
    return {
        "lane": "round7b_nonlinear_families",
        "status_labels": (
            "proved, independently reproduced, numerically supported, "
            "conjectural, refuted"
        ),
        "model": {
            "rule_convention": "f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1",
            "boundary": "periodic ring of width N; row indices modulo N",
            "slp_size_g": (
                "number of stored SLP nodes including terminals; binary "
                "concatenation; hash-consed builders used"
            ),
            "time": (
                "T >= 0 arbitrary exact integer; bit complexity treats T and "
                "N as binary inputs"
            ),
            "slp_bit_encoding": (
                "terminal 3 bits; cat 2 + 2*max(1,ceil_log2(g)); root ref "
                "ref bits; length header ceil_log2(N+1) bits"
            ),
            "cost_units": (
                "exact SLP node visits/point queries, monoid combine counts, "
                "matrix multiplications and exact integers; no wall-clock "
                "timing or floating point"
            ),
        },
        "classification": classification,
        "coverage": {
            "methods": coverage["methods"],
            "counts": coverage["counts"],
            "covered_count": coverage["covered_count"],
            "uncovered_count": coverage["uncovered_count"],
        },
        "checks": checks,
        "summary": {
            "family_rule_count": len(ch.covered_family_rules()),
            "algorithm_covered_rules": coverage["covered_count"],
            "uncovered_rules": coverage["uncovered_count"],
            "failure_fields": failure_fields,
            "all_checks_zero_failures": all(x == 0 for x in failure_fields),
        },
    }


def _source_hashes() -> dict:
    files = [
        "slp.py",
        "monoids.py",
        "rules.py",
        "queries.py",
        "block_ca.py",
        "checks.py",
        "run_all.py",
    ]
    out = {}
    for name in files:
        path = ROOT / name
        out[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def main() -> None:
    results = collect()
    out = ROOT / "data" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode()
    out.write_bytes(raw)
    manifest = {
        "lane": "round7b_nonlinear_families",
        "results_file": "results.json",
        "results_bytes": len(raw),
        "results_sha256": hashlib.sha256(raw).hexdigest(),
        "source_sha256": _source_hashes(),
        "parameters": {
            "family_battery_widths": [1, 2, 3, 4, 5],
            "family_battery_time_max": 5,
            "large_time_widths": [3, 4, 5, 6],
            "large_compressed_repeats": 1 << 30,
            "block_ca_block_bits": 3,
            "block_ca_pair_ring_width": 8,
        },
    }
    manifest_path = ROOT / "data" / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out} ({len(raw)} bytes)")
    print(f"wrote {manifest_path}")


if __name__ == "__main__":
    main()
