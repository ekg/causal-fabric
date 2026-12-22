"""Run all Round-7B lane-7 exact checks and write results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as c
from . import reductions as rd
from . import theorems as th

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def collect() -> dict:
    return {
        "lane": "round7b_hardness",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "cost_units": (
            "exact finite CA/TM/SLP enumeration and symbolic reduction statements; "
            "no floating point, no wall-clock claims, no asymptotic exponent from finite fits"
        ),
        "theorems": th.collect_theorems(),
        "reduction_catalog": rd.reduction_catalog(),
        "checks": c.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round7b_hardness.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "slp_doubling_max_g": 10,
            "seed_padding_doubling_k_max": 16,
            "cone_rules_all": 256,
            "cone_selected_rules": 9,
            "cone_widths_max": 8,
            "cone_horizon_max": 4,
            "cone_qary_predictions": 56,
            "tm_ca_tape_lengths": [3, 4],
            "tm_ca_steps_max": 4,
            "cvp_circuits": 5,
            "succinct_m_max": 2,
            "wang_width_height_max": [3, 3],
            "compressed_word_dfas": 2,
            "compressed_word_small_length_max": 5,
            "periodic_block_len_max": 4,
            "periodic_repeats_max": 3,
            "periodic_steps_max": 3,
            "huge_periodic_width_exponent": 20,
            "huge_seed_padding_width_exponent": 40,
        },
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
