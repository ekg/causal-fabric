"""Generate ``data/results.json`` and ``manifest.json`` for lane round13_refdom_formalism."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import core
from . import formalism as fm
from . import reclassify
from . import witness

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round13_refdom_formalism/__init__.py",
    "experiments/round13_refdom_formalism/core.py",
    "experiments/round13_refdom_formalism/formalism.py",
    "experiments/round13_refdom_formalism/witness.py",
    "experiments/round13_refdom_formalism/reclassify.py",
    "experiments/round13_refdom_formalism/run_all.py",
    "experiments/round13_refdom_formalism/notes.md",
    "experiments/round13_refdom_formalism/claims.tsv",
    "tests/test_round13_refdom_formalism.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_results() -> Dict[str, object]:
    orbits = core.enumerate_pure_shift_backgrounds(
        witness.WITNESS_RULE, p_max=fm.FORMALISM_CAPS["background_p_max"]
    )
    ether = core.select_maximal_period_pure_shift(orbits)
    background_census = {
        "rule": witness.WITNESS_RULE,
        "p_max": fm.FORMALISM_CAPS["background_p_max"],
        "canonical_pure_shift_orbit_count": len(orbits),
        "orbits": [
            {
                "p": o.p,
                "word": o.word,
                "s_raw": o.s_raw,
                "s_signed": o.s_signed,
                "L": o.L,
            }
            for o in orbits
        ],
        "selected_ether": {
            "word": ether.word,
            "p": ether.p,
            "s_raw": ether.s_raw,
            "s_signed": ether.s_signed,
            "L": ether.L,
            "phase_formula_validation": ether.validate(
                range(0, 29), witness.WITNESS_RING_SIZE, 0
            ),
        },
    }
    # data-only comparison with committed Round-11 background data
    round11_data, round11_sha = reclassify.load_round11_results()
    r11_selected = round11_data["background_discovery"]["rule110"]["selected_cycle"]
    r11_verification = round11_data["background_discovery"]["rule110"]["verification"]
    r11_word = r11_verification.get("words", [None])[0]
    round11_comparison = {
        "source_path": reclassify.RECLASSIFY_CAPS["round11_results_path"],
        "source_sha256": round11_sha,
        "round11_ether_word": r11_word,
        "round11_canonical_word": r11_selected.get("canonical_word"),
        "round11_p": r11_selected.get("p"),
        "round11_s": r11_selected.get("shift_s"),
        "round11_L": r11_selected.get("L"),
        "ether_word_matches": r11_word == ether.word,
        "ether_canonical_word_matches": r11_selected.get("canonical_word")
        == ether.canonical_word,
        "ether_p_matches": r11_selected.get("p") == ether.p,
        "ether_s_matches": r11_selected.get("shift_s") == ether.s_raw,
        "ether_L_matches": r11_selected.get("L") == ether.L,
    }
    witness_cert = witness.run_witness_certificate(ether)
    reclassification = reclassify.reclassify_unresolved_entries(
        orbit=ether
    )
    small_checks = fm.run_small_checks(ether)
    census = fm.assumption_census(ether)
    expected = {
        "ether_word": witness_cert["ether"]["word"] == "00010011011111",
        "ether_p": witness_cert["ether"]["p"] == 14,
        "ether_s_raw": witness_cert["ether"]["s_raw"] == 10,
        "ether_s_signed": witness_cert["ether"]["s_signed"] == -4,
        "ether_L": witness_cert["ether"]["L"] == 7,
        "initial_diff_cells_11": witness_cert["initial_diff_cells"] == 11,
        "declared_diff_counts_match": witness_cert["defect_detector"][
            "all_declared_counts_match"
        ],
        "piecewise_prediction_exact": witness_cert["piecewise_prediction"][
            "mismatch_cells"
        ]
        == 0
        and witness_cert["piecewise_prediction"]["mismatch_rows"] == 0,
        "charges_are_6_and_8_sum_zero_mod_14": witness_cert["charges"]["charges"]
        == [6, 8]
        and witness_cert["charges"]["charge_sum_mod_p"] == 0,
        "charge_lifts_sum_zero": witness_cert["charges"]["lift_sum"] == 0,
        "left_velocity_minus_half": witness_cert["piecewise_prediction"][
            "left_interface"
        ]["velocity"]
        == "-1/2",
        "right_velocity_plus_two_thirds": witness_cert["piecewise_prediction"][
            "right_interface"
        ]["velocity"]
        == "2/3",
        "endpoint_congruences_exact": witness_cert["piecewise_prediction"][
            "left_interface"
        ]["endpoint_congruence_failures"]
        == 0
        and witness_cert["piecewise_prediction"]["right_interface"][
            "endpoint_congruence_failures"
        ]
        == 0,
        "reference_free_two_cores_two_simple_interfaces_all_times": witness_cert[
            "reference_free"
        ]["all_times_have_two_cores_and_two_simple_interfaces"],
        "prediction_hash_matches_spacetime": witness_cert["hashes"][
            "prediction_matches_spacetime"
        ],
        "phase_union_all_cells_all_times": witness_cert["phase_union_row_failures"]
        == 0,
        "background_phase_formula_exact": witness_cert[
            "background_phase_formula_failures"
        ]
        == 0,
        "reclassification_all_210_hash_authenticated": reclassification[
            "hash_authentication"
        ]["all_four_hashes_match_all_entries"],
        "reclassification_cause_counts_sum_210": sum(
            reclassification["cause_counts"].values()
        )
        == 210,
        "reclassification_charge_balance_all_210": reclassification[
            "exact_checks"
        ]["all_entries_charge_balanced_mod_p"],
        "small_checks_all_pass": all(
            v
            for k, v in small_checks.items()
            if isinstance(v, bool)
            and k
            not in (
                "rule_reflection_symmetric",
                "orbit_reflection_invariant",
                "reflection_quotiented",
            )
        )
        and small_checks["rule_reflection_symmetric"] is False
        and small_checks["orbit_reflection_invariant"] is False
        and small_checks["reflection_quotiented"] is False,
    }
    caps = {
        "formalism": dict(fm.FORMALISM_CAPS),
        "witness": {
            "rule": witness.WITNESS_RULE,
            "ring_size": witness.WITNESS_RING_SIZE,
            "horizon": witness.WITNESS_HORIZON,
            "interval": list(witness.WITNESS_INTERVAL),
            "lookup_shift": witness.WITNESS_LOOKUP_SHIFT,
            "inside_phase": witness.WITNESS_INSIDE_PHASE,
            "left_interface": dict(witness.LEFT_INTERFACE),
            "right_interface": dict(witness.RIGHT_INTERFACE),
            "declared_times": list(witness.WITNESS_DECLARED_TIMES),
            "declared_counts": list(witness.WITNESS_DECLARED_COUNTS),
        },
        "reclassification": dict(reclassify.RECLASSIFY_CAPS),
    }
    summary = {
        "ether_word": ether.word,
        "ether_p": ether.p,
        "ether_s_raw": ether.s_raw,
        "ether_s_signed": ether.s_signed,
        "ether_L": ether.L,
        "witness_initial_diff_cells": witness_cert["initial_diff_cells"],
        "witness_declared_diff_counts": [
            s["diff_cells"]
            for s in witness_cert["defect_detector"]["declared_times"]
        ],
        "witness_charges": witness_cert["charges"]["charges"],
        "witness_charge_sum_mod_p": witness_cert["charges"]["charge_sum_mod_p"],
        "witness_piecewise_mismatch_cells": witness_cert["piecewise_prediction"][
            "mismatch_cells"
        ],
        "witness_reference_free_all_times_ok": witness_cert["reference_free"][
            "all_times_have_two_cores_and_two_simple_interfaces"
        ],
        "reclassification_cause_counts": reclassification["cause_counts"],
        "reclassification_explained_count": reclassification[
            "explained_by_coexisting_phase_domains"
        ]["count"],
        "reclassification_unresolved_total": reclassification[
            "hash_authentication"
        ]["entries_checked"],
        "all_expected_checks_pass": all(expected.values()),
    }
    return {
        "lane": "round13_refdom_formalism",
        "round": 13,
        "evidence_type": (
            "exact integer/boolean/rational arithmetic on finite rings plus "
            "SHA-256 over declared deterministic serializations; no floating point"
        ),
        "conventions": {
            "rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "ring": "cell i bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i]=w[(i-s) mod p] (pattern moves right for s>0)",
            "phase": "X_t[i]=w[(i - s t - phi) mod p]",
            "charge": "Q = phi_right - phi_left (mod p)",
            "lift": "principal lift in (-p/2, p/2]; winding = sum(lifts)/p is lift-dependent",
            "gauge": "translation and temporal origin shifts shift all phases equally; reflection not quotiented for Rule 110",
            "reflection": "Rule 110 and its ether are not reflection symmetric (exact check); no reflection quotient",
        },
        "caps": caps,
        "background_census": background_census,
        "round11_data_comparison": round11_comparison,
        "witness_certificate": witness_cert,
        "reclassification": reclassification,
        "small_checks": small_checks,
        "assumption_census": census,
        "expected_checks": expected,
        "summary": summary,
    }


def main() -> None:
    results = build_results()
    results_path = BASE / "data/results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    missing = [rel for rel in SOURCE_FILES if not (ROOT / rel).exists()]
    if missing:
        raise SystemExit(f"missing source files for manifest: {missing}")
    source_hashes = {rel: sha256_file(ROOT / rel) for rel in SOURCE_FILES}
    manifest = {
        "lane": "round13_refdom_formalism",
        "command": "python3 -m experiments.round13_refdom_formalism.run_all",
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_hashes,
        "parameters": results["caps"],
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    s = results["summary"]
    print(
        "round13_refdom_formalism",
        "ether=",
        s["ether_word"],
        "witness_counts=",
        s["witness_declared_diff_counts"],
        "cause_counts=",
        s["reclassification_cause_counts"],
        "explained=",
        s["reclassification_explained_count"],
        "all_expected_checks_pass=",
        s["all_expected_checks_pass"],
        "results_sha256=",
        manifest["results_sha256"],
    )


if __name__ == "__main__":
    main()
