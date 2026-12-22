"""Deterministic driver: write data/results.json and manifest.json.

Run from the repository root::

    python3 -m experiments.round11_intrinsic_boundaries.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import core as C
from . import experiments as E

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

LANE = "round11_intrinsic_boundaries"
COMMAND = "python3 -m experiments.round11_intrinsic_boundaries.run_all"

SOURCE_FILES = [
    f"experiments/{LANE}/__init__.py",
    f"experiments/{LANE}/core.py",
    f"experiments/{LANE}/criteria.py",
    f"experiments/{LANE}/experiments.py",
    f"experiments/{LANE}/run_all.py",
    f"experiments/{LANE}/notes.md",
    f"experiments/{LANE}/claims.tsv",
    f"tests/test_{LANE}.py",
]

C3_CONFIG: Dict[str, Dict] = {
    "r110_glider_a": {
        "frames": [(3, 2), (6, 4), (3, 0), (3, 1), (3, 3)],
        "widths": list(range(1, 9)),
        "anchors": list(range(148, 157)),
        "readouts": ["word"],
    },
    "r54_glider": {
        "frames": [(1, 1), (1, 0), (2, 2)],
        "widths": [1, 2, 3, 4],
        "anchors": [0, 1, 2, 3],
        "readouts": ["word"],
    },
    "r184_car": {
        "frames": [(1, 1), (1, 0)],
        "widths": [1, 2, 3, 4],
        "anchors": [-1, 0, 1, 2, 3],
        "readouts": ["word"],
    },
}

C3_SKIPPED = {
    "r110_stationary": (
        "intrinsic block frame q=7 needs 2q=14 input bits; the declared "
        "machine-entry cap 262144 exceeds the candidate budget"
    ),
    "r30_spread": "no localized component in C1 (negative control)",
}

C3_READOUT_SWEEP = {
    "r54_glider": {"frames": [(1, 1)], "widths": [1, 2, 3, 4], "anchors": [0, 1]},
    "r184_car": {"frames": [(1, 1)], "widths": [1, 2, 3, 4], "anchors": [0]},
}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def presentation_summary(prep: Dict) -> Dict:
    preset = prep["preset"]
    best = prep["best"]
    sel = prep["selection"]
    return {
        "id": preset["id"],
        "rule": preset["rule"],
        "ring_n": preset["n"],
        "horizon": preset["horizon"],
        "construction": preset["construction"],
        "x0_hex": f"{preset['x0']:x}",
        "trajectory_sha256": E.sha256_json([f"{r:x}" for r in prep["rows"]]),
        "background_selection": {
            "n_enumerated_orbits": sel["n_enumerated"],
            "n_admissible_orbits": sel["n_candidates"],
            "best": best,
            "ranking_top": sel["ranking"][:5],
        },
        "background_rows_sha256": E.sha256_json(
            [f"{r:x}" for r in prep["bg"]]
        ),
        "background_basin": {
            "p": prep["orbit"]["p"],
            "ring_states": 1 << prep["orbit"]["p"],
            "basin_size": C.orbit_basin_size(
                prep["preset"]["rule"], prep["orbit"]
            ),
            "basis": (
                "states of the p-ring whose forward orbit meets the shift "
                "closure of the temporal cycle"
            ),
        },
        "defect_sizes_by_time": [d.bit_count() for d in prep["defects"]],
        "defects_sha256": E.sha256_json([f"{d:x}" for d in prep["defects"]]),
    }


def build_results() -> Dict:
    orbit_cache: Dict[int, List[Dict]] = {}
    background_family = E.e1_background_family(orbit_cache)
    presets = E.default_presets()
    preps: Dict[str, Dict] = {}
    for preset in presets:
        preps[preset["id"]] = E.prepare_presentation(preset, orbit_cache)

    c1 = {pid: E.c1_for_presentation(p) for pid, p in preps.items()}
    c2 = {pid: E.c2_for_presentation(p) for pid, p in preps.items()}
    c3: Dict[str, Dict] = {}
    for pid, cfg in C3_CONFIG.items():
        c3[pid] = E.c3_objective_for_presentation(
            preps[pid],
            cfg["frames"],
            cfg["widths"],
            cfg["anchors"],
            cfg["readouts"],
        )
        c3[pid]["cap_notes"] = CAP_NOTES["c3"]
    readout_sweep: Dict[str, Dict] = {}
    for pid, cfg in C3_READOUT_SWEEP.items():
        sweep = E.c3_objective_for_presentation(
            preps[pid],
            cfg["frames"],
            cfg["widths"],
            cfg["anchors"],
            E.CAPS["c3_readouts"],
        )
        readout_sweep[pid] = sweep
    static = E.e5_static_partitions()
    gauge = E.e6_gauge()
    ident = E.e7_identifiability(preps, orbit_cache)
    agreement = E.e8_agreement(preps, c1, c2, c3)

    checks = {
        "c1_r110_glider_a_rigid_q3_d2": (
            c1["r110_glider_a"]["components"][-1]["rigid"] or {}
        ).get("q")
        == 3
        and (
            c1["r110_glider_a"]["components"][-1]["rigid"] or {}
        ).get("d")
        == 2,
        "c1_r110_stationary_rigid_q7_d0": any(
            (comp["rigid"] or {}).get("q") == 7
            and (comp["rigid"] or {}).get("d") == 0
            for comp in c1["r110_stationary"]["components"]
        ),
        "c1_r54_rigid_q1_d1": any(
            (comp["rigid"] or {}).get("q") == 1
            and (comp["rigid"] or {}).get("d") == 1
            for comp in c1["r54_glider"]["components"]
        ),
        "c1_r184_rigid_q1_d1": any(
            (comp["rigid"] or {}).get("q") == 1
            and (comp["rigid"] or {}).get("d") == 1
            for comp in c1["r184_car"]["components"]
        ),
        "c1_r30_not_localized": all(
            not comp["localized"] for comp in c1["r30_spread"]["components"]
        ),
        "c2_dilation_identity_all": all(
            agreement[pid]["c2_dilation_identity_all_depths"] for pid in preps
        ),
        "c2_residual_identity_k0_all": all(
            agreement[pid]["c2_residual_walls_equal_defect_boundary_k0"]
            for pid in preps
        ),
        "c2_residual_identity_fails_some_k1": any(
            not agreement[pid]["c2_residual_walls_equal_defect_boundary_k1"]
            for pid in preps
        ),
        "c3_r54_threshold_gamma_1": ident["w3_weight_dependence_r54"][
            "gamma_table"
        ]["1/2"]["widths"]
        == [1]
        and ident["w3_weight_dependence_r54"]["gamma_table"]["3/2"]["widths"]
        == [2],
        "c3_r184_profile_collision": ident["w4_profile_collision_r184"][
            "profiles_equal"
        ],
        "static_collapse_all_rules": all(
            static[r]["minimizers_by_beta"]["1/2"]["n_nontrivial"] == 0
            for r in static
        ),
        "static_beta0_gauge_all_rules": all(
            static[r]["minimizers_by_beta"]["0"]["n_minimizers"] == 16
            for r in static
        ),
        "gauge_translation_all_shifts": all(
            row["defect_supports_are_shifted"]
            and row["hull_widths_equal"]
            and row["profile_sha256"]
            == gauge["translation"][0]["profile_sha256"]
            for row in gauge["translation"]
        ),
        "gauge_background_phase_ties": gauge["background_phase"][
            "n_minimal_phases"
        ]
        > 1
        and gauge["background_phase"]["hull_width_sequences_cyclically_permuted"],
        "gauge_reflection_word_equal": all(
            row["profiles_equal"]
            for row in gauge["reflection"]
            if row["readout"] == "word"
        ),
        "gauge_reflection_leading_asymmetric": all(
            not row["profiles_equal"]
            for row in gauge["reflection"]
            if row["readout"] == "leading" and row["rule"] != 90
        )
        and all(
            row["profiles_equal"]
            for row in gauge["reflection"]
            if row["readout"] == "leading" and row["rule"] == 90
        ),
        "ident_w1_all_widths_leak_zero": ident[
            "w1_width_anchor_ambiguity_r184"
        ]["widths_with_zero_leak"]
        == [1, 2, 3, 4],
        "ident_w1_anchor_bundling": (
            lambda rows: [
                r["program_bits"]
                for r in rows
                if r["width"] == 2 and r["anchor"] in (-1, 0)
            ]
            == [40, 40]
            and all(
                r["max_leak"] == 0
                for r in rows
                if r["width"] == 2 and r["anchor"] in (-1, 0)
            )
        )(ident["w1_width_anchor_ambiguity_r184"]["rows"]),
        "ident_w2_background_flips_verdict": any(
            row["any_localized_rigid"] is False
            for row in ident["w2_background_dependence"]
        ),
        "ident_w5_hull_tie": ident["w5_hull_tie"]["hull"]["tie"] is True,
        "ident_w8_causal_state_blind": all(
            row["n_other_members"] > 0
            for row in ident["w8_causal_state_blindness"]["rows"]
        ),
    }
    return {
        "lane": LANE,
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring_convention": (
                "cell i is bit i of an integer, cell 0 leftmost, synchronous "
                "radius-one update with neighbours i-1, i+1 mod N"
            ),
            "shift_convention": "shift_s(w)[i] = w[(i - s) mod p]",
            "evidence_type": (
                "exact integer / Boolean / Fraction arithmetic; bounded finite "
                "scans; no floating point"
            ),
            "boundary_models": {
                "c1": "periodic ring of declared size N with the discovered background trajectory",
                "c2": (
                    "periodic ring; declared sufficient past word X_t[i-2k..i+2k] "
                    "and declared future readout X_{t+k}[i-k..i+k]"
                ),
                "c3_object": (
                    "block-time moving frame (w, q, d): state = window word, "
                    "input = 2q external conic cells, readout option word/edge/"
                    "leading/trailing"
                ),
                "c3_static": (
                    "open chain of 5 cells, zero padding, block readout = edge pair, "
                    "inputs = the two unpinned adjacent neighbours"
                ),
            },
        },
        "caps": E.CAPS,
        "background_family": background_family,
        "presentations": {
            pid: presentation_summary(prep) for pid, prep in preps.items()
        },
        "c1_symmetry_defect": c1,
        "c2_causal_state": c2,
        "c3_objective": c3,
        "c3_objective_skipped": C3_SKIPPED,
        "c3_readout_sweep": readout_sweep,
        "c3_static_partitions": static,
        "gauge": gauge,
        "identifiability": ident,
        "agreement": agreement,
        "checks": checks,
        "check_summary": {
            "n_checks": len(checks),
            "n_passed": sum(1 for v in checks.values() if v),
            "failures": [k for k, v in checks.items() if not v],
        },
    }


CAP_NOTES = {
    "c3": (
        "candidates capped at width <= 8 and machine entries 2^w * 2^(2q) <= "
        "262144; gamma grid declared in caps; beta multiplies input_bits_per_step"
    )
}


def main() -> Dict:
    results = build_results()
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    blob = json.dumps(results, sort_keys=True, indent=1).encode()
    results_path.write_bytes(blob)
    results_sha = hashlib.sha256(results_path.read_bytes()).hexdigest()
    index = {
        "lane": LANE,
        "command": COMMAND,
        "test_command": f"python3 -m pytest -q tests/test_{LANE}.py",
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "notes_file": f"experiments/{LANE}/notes.md",
        "claims_file": f"experiments/{LANE}/claims.tsv",
        "source_sha256": {
            rel: sha256_file(ROOT / rel)
            for rel in SOURCE_FILES
            if (ROOT / rel).exists()
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(index, sort_keys=True, indent=1) + "\n"
    )
    return {"results_sha256": results_sha, "check_summary": results["check_summary"]}


if __name__ == "__main__":
    info = main()
    print(json.dumps(info, sort_keys=True, indent=1))
