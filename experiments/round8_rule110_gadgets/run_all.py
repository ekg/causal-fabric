"""Run Round-8 lane-B2 bounded Rule-110 gadget checks; write results+manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as c
from . import examples as ex

ROOT = Path(__file__).resolve().parent


def collect() -> dict:
    return {
        "lane": "round8_rule110_gadgets",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "evidence_type": (
            "exact bounded finite enumeration and integer/boolean arithmetic; "
            "no floating point, sampling, wall-clock timing or fitted asymptotics"
        ),
        "model": ex.model_record(),
        "h1_coverage": ex.h1_coverage(),
        "obstruction_record": ex.obstruction_record(),
        "phase_arithmetic": ex.phase_arithmetic(),
        "checks": c.collect_checks(),
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round8_rule110_gadgets.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "background_census_p_max": 14,
            "glider_seed_len_max": 8,
            "glider_horizon": 60,
            "glider_ring_periods": 16,
            "glider_seed_center": 112,
            "glider_span_max": 50,
            "glider_q_max": 20,
            "glider_t0_candidates": [0, 5, 10, 20],
            "glider_min_rigid_checks": 30,
            "glider_extended_horizon": 120,
            "glider_extended_ring_periods": 32,
            "cone_exhaustive_steps_max": 4,
            "padding_steps_max": 4,
            "outside_flip_steps_max": 4,
            "ether_window_steps_max": 10,
            "slp_small_n_max": 8,
            "uniformity_k_values": [8, 16, 24, 32],
            "uniformity_degrees": [1, 2, 4, 6],
            "uniformity_machine_factors": [1, 2],
        },
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
