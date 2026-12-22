"""Run all Round-8 lane B1 checks and write deterministic results + manifest."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import checks as c
from . import hypotheses as h

ROOT = Path(__file__).resolve().parent


def _sha256(path: Path) -> str:
    hsh = hashlib.sha256()
    hsh.update(path.read_bytes())
    return hsh.hexdigest()


def collect() -> dict:
    return {
        "lane": "round8_rule110_h1",
        "status_labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        "cost_units": (
            "exact integer node counts, declared SLP bits, ring/window lengths, "
            "causal-cone counts and bit-length arithmetic; no floating point, "
            "random sampling, wall-clock claims, heuristic search, or bounded "
            "search used as proof of an asymptotic statement"
        ),
        "models": {
            "ids": h.MODEL_IDS,
            "definitions": h.MODEL_DEFINITIONS,
            "axes": h.MODEL_AXES,
            "complexity_table": h.complexity_table(),
        },
        "upper_bounds": h.UPPER_BOUNDS,
        "core_lemmas": h.CORE_LEMMAS,
        "hypotheses": h.HYPOTHESES,
        "theorems": h.THEOREMS,
        "obstructions": h.OBSTRUCTIONS,
        "refuted_variants": h.REFUTED_VARIANTS,
        "required_conditions": h.REQUIRED_CONDITIONS,
        "checks": c.collect_checks(),
    }


def main() -> None:
    results = collect()
    out_dir = ROOT / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    manifest = {
        "command": "python3 -m experiments.round8_rule110_h1.run_all",
        "results_file": "results.json",
        "results_sha256": _sha256(out),
        "results_bytes": out.stat().st_size,
        "parameters": {
            "all_rules_exhaustive_n_max": 4,
            "window_horizon_max": 2,
            "focus_rules": [0, 30, 90, 110, 124, 137, 193, 204, 255],
            "tightness_n_max": 7,
            "tightness_t_max": 7,
            "smoke_periodic_counts": ["2^20", "2^40", "2^15", "2^30", "2^25"],
            "single_pad_L_max": 6,
            "block_dilation_b_max": 8,
            "lifting_n_max": 4,
            "lifting_degrees": [1, 2, 3],
            "qary_trace_tape_lengths": [4, 5],
            "qary_trace_steps_max": 3,
            "qary_wrapper_T_max": 3,
        },
    }
    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
