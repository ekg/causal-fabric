"""Run all bounded exact checks for Round 8 lane A3 and write artifacts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict

from . import checks

LANE = Path(__file__).resolve().parent
RESULTS_FILE = LANE / "data/results.json"
MANIFEST_FILE = LANE / "manifest.json"
COMMAND = "python3 -m experiments.round8_additive_bounds.run_all"


def collect() -> Dict[str, Any]:
    payload = checks.collect_checks()
    payload["lane"] = "round8-a3-additive-bounds"
    payload["declared_models"] = {
        "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
        "fixed_rules_studied": [60, 90, 102, 150],
        "monomial_or_trivial_rules": [0, 170, 204, 240, 255],
        "slp": "hash-consed binary concatenation SLP over bits; g = distinct nodes; lengths implicit",
        "horizon": "T nonnegative integer; binary encoding with O(log T) bits",
        "boundaries": ["ring (periodic)", "line (infinite zero-padded)", "open (absorbing zero)"],
        "output": "single cell bit",
        "complexity_target": "poly(g, log N, log T) deterministic time",
        "hardness_hypothesis": "P != oplusP (P != #_2P); conditional lower bound for Rules 60/90/102",
        "rule150_status": "open; in oplusP; no hardness reduction established",
    }
    return payload


def main() -> None:
    payload = collect()
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, sort_keys=True, indent=2) + "\n"
    RESULTS_FILE.write_text(text)
    data = RESULTS_FILE.read_bytes()
    manifest = {
        "command": COMMAND,
        "results_file": "results.json",
        "results_sha256": hashlib.sha256(data).hexdigest(),
        "results_bytes": len(data),
        "deterministic": True,
        "parameters": {
            "exact_arithmetic": "integer, GF(2), boolean only; no floats, no sampling",
            "bounded_caps": {
                "cnf_nvars_max": 4,
                "cnf_clauses_max": 3,
                "word_lengths_in_simulation": "<=8",
                "rule150_subcube_scan_H_max": 5,
                "rule150_all_ones_k_max": 10,
            },
        },
        "totals": payload["checks"],
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    print(
        "round8_a3_additive_bounds: "
        f"{payload['checks']['total_checks']} checks, "
        f"{payload['checks']['total_failures']} failures"
    )


if __name__ == "__main__":
    main()
