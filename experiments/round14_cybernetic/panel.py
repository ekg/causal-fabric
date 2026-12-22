"""Declared ECA panel test for Round-14 lane B4 (``cybernetic``).

The panel is tested on our own declared finite organization models with
explicit caps (not by importing Stage-A lane code).  Stage-A panel data is
compared read-only in ``run_all.py``.

Uniform declared model (per rule):
- background: declared pure-shift word (verified by own code); ring width is
  the least multiple of the background period that is >= 12;
- seed: background row at t=0 with the single center cell flipped (a single
  localized defect);
- declared organization class: defect count relative to the exact background
  row equals exactly 1;
- required structure: single-cell defect species "1"; required reaction is the
  exact one-step defect reaction of the seed (reactant placement + observed
  maximal defect-run products), realized iff the exact masks match and every
  product species lies in the algebraic vocabulary;
- algebraic closure: syntactic concatenation grammar over in-house computed
  rule-active elementary defect words (length <= 2), word cap 4, 2 rounds;
- perturbations: single-cell flips at center offsets [-2, -1, +1, +2];
- damages: erase the defect cell; erase the defect cell and flip both
  neighbours;
- recruitment: add one exogenous single-cell defect at offsets [-3, -2, +2, +3]
  and require the trajectory to enter the declared class within T and stay;
- reproduction: plain ECA trajectory has no declared heritable mark channel;
  the declared trace is the single seed entity with ``allowed_variation={}``.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from . import core

PANEL_REQUIRED = (110, 54, 184, 30, 45, 22, 90, 0, 255)
PANEL_CONTROLS = (8, 170, 204, 102, 60)
PANEL_ALL = PANEL_REQUIRED + PANEL_CONTROLS

PANEL_BACKGROUNDS = {
    110: "00010011011111",
    54: "00010111",
    184: "01",
    45: "001",
    255: "1",
}

PANEL_ROLES = {
    110: "primary_chaotic_ether",
    54: "solitary_wave_ether",
    184: "particle_hole_traffic",
    30: "spreading_chaotic_control",
    45: "spreading_control",
    22: "spreading_control",
    90: "additive_spreading_control",
    0: "absorbing_zero_vacuous_control",
    255: "absorbing_one_vacuous_control",
    8: "decaying_control",
    170: "shift_control",
    204: "identity_control",
    102: "additive_spreading_control",
    60: "additive_spreading_control",
}

PANEL_CAPS = {
    "ring_width_min": 12,
    "horizon": 32,
    "recover_T": 8,
    "recover_horizon": 32,
    "repair_T": 8,
    "repair_horizon": 32,
    "recruit_T": 8,
    "recruit_horizon": 32,
    "cycle_cap": 100000,
    "elementary_word_len_max": 2,
    "grammar_word_len_max": 4,
    "grammar_max_rounds": 2,
    "perturbation_offsets": [-2, -1, 1, 2],
    "recruitment_offsets": [-3, -2, 2, 3],
    "reproduction_min_copies": 2,
}


def _all_nonempty_binary_words(max_len: int) -> List[str]:
    words: List[str] = []
    for length in range(1, max_len + 1):
        for value in range(1, 1 << length):
            words.append(core.int_to_word(value, length))
    return words


def elementary_active_words(
    rule: int,
    background: Dict[str, Any],
    n: int,
    center: int,
    max_len: int,
) -> Dict[str, Any]:
    """Rule-active defect words relative to the declared background phase 0."""
    word = background["word"]
    p = int(background["p"])
    s = int(background["shift_s_raw"])
    b0 = core.background_row(word, s, 0, n)
    b1 = core.background_row(word, s, 1, n)
    active: List[str] = []
    witnesses: Dict[str, Any] = {}
    tested = 0
    for candidate in _all_nonempty_binary_words(max_len):
        tested += 1
        for offset in range(p):
            pos = (center + offset) % n
            mask = 0
            for j, ch in enumerate(candidate):
                if ch == "1":
                    mask |= 1 << ((pos + j) % n)
            d1 = core.ring_step(b0 ^ mask, rule, n) ^ b1
            if d1 != 0:
                active.append(candidate)
                witnesses[candidate] = {
                    "offset": offset,
                    "one_step_defect_cells": core.popcount(d1),
                }
                break
    return {
        "tested_words": tested,
        "active_words": sorted(active),
        "active_count": len(active),
        "witnesses": witnesses,
    }


def build_panel_model(rule: int) -> Dict[str, Any]:
    word = PANEL_BACKGROUNDS.get(rule, "0")
    background = core.pure_shift_background(rule, word)
    if not background["pure_shift"]:
        raise ValueError(f"declared background for rule {rule} is not pure-shift")
    n = core.ring_width_for_period(int(background["p"]), PANEL_CAPS["ring_width_min"])
    center = n // 2
    s = int(background["shift_s_raw"])
    b0 = core.background_row(word, s, 0, n)
    b1 = core.background_row(word, s, 1, n)
    initial = b0 ^ (1 << center)

    elem = elementary_active_words(
        rule, background, n, center, PANEL_CAPS["elementary_word_len_max"]
    )
    grammar = core.grammar_closure(
        elem["active_words"],
        max_width=PANEL_CAPS["grammar_word_len_max"],
        max_rounds=PANEL_CAPS["grammar_max_rounds"],
        max_species=None,
        required_structures=["1"],
    )

    # Exact one-step defect reaction witness for required structure "1".
    d0 = core.defect_row(initial, word, s, 0, n)
    x1 = core.ring_step(initial, rule, n)
    d1 = core.defect_row(x1, word, s, 1, n)
    runs = core.defect_runs(d1, n)
    product_multiset = [run_word for _start, run_word in sorted(runs)]
    product_placements = []
    for start, run_word in sorted(runs):
        cells = [(start + j) % n for j in range(len(run_word))]
        product_placements.append([run_word, cells])
    reactant_placements = []
    if core.popcount(d0) == 1:
        reactant_placements = [["1", core.occupied(d0, n)]]
    realization = {
        "reaction_id": f"rule{rule}_seed_reaction",
        "reactant_placements": reactant_placements,
        "product_placements": product_placements,
        "product_multiset": product_multiset,
    }

    perturbations = [
        {
            "id": f"flip_{offset:+d}",
            "cells": [(center + offset) % n],
        }
        for offset in PANEL_CAPS["perturbation_offsets"]
    ]
    damages = [
        {"id": "erase_defect", "cells": [center]},
        {
            "id": "erase_defect_plus_neighbours",
            "cells": [(center - 1) % n, center, (center + 1) % n],
        },
    ]
    recruitments = [
        {
            "id": f"add_exogenous_{offset:+d}",
            "cells": [(center + offset) % n],
        }
        for offset in PANEL_CAPS["recruitment_offsets"]
    ]
    return {
        "id": f"panel_rule_{rule}",
        "description": f"declared single-defect panel model for ECA rule {rule}",
        "rule": rule,
        "geometry": "ring",
        "n": n,
        "background": background,
        "initial_row": initial,
        "horizon": PANEL_CAPS["horizon"],
        "organization_class": {"kind": "defect_count_equals", "value": 1},
        "repair_target_class": {"kind": "defect_count_equals", "value": 1},
        "required_structure_species": ["1"],
        "vocabulary": grammar["final_species"],
        "realization": realization,
        "perturbations": perturbations,
        "damages": damages,
        "recruitments": recruitments,
        "closure_flags": grammar["flags"],
        "closure_trace": grammar,
        "elementary": elem,
        "caps": {
            "recover_T": PANEL_CAPS["recover_T"],
            "recover_horizon": PANEL_CAPS["recover_horizon"],
            "repair_T": PANEL_CAPS["repair_T"],
            "repair_horizon": PANEL_CAPS["repair_horizon"],
            "recruit_T": PANEL_CAPS["recruit_T"],
            "recruit_horizon": PANEL_CAPS["recruit_horizon"],
            "cycle_cap": PANEL_CAPS["cycle_cap"],
            "reproduction_min_copies": PANEL_CAPS["reproduction_min_copies"],
        },
    }


def classify(predicates: Dict[str, bool]) -> str:
    """Panel classification precedence from evaluated base predicates."""
    if predicates["MAINTAIN"]:
        return "organizational_self_maintaining"
    if predicates["REAL"] and predicates["PERSIST"]:
        return "dynamically_closed_no_maintenance"
    if predicates["NONEMPTY"]:
        return "algebraic_only"
    if not predicates["NONEMPTY"] and not predicates["REAL"]:
        return "vacuous"
    return "unclassified"


def run_panel() -> Dict[str, Any]:
    records = []
    for rule in PANEL_ALL:
        model = build_panel_model(rule)
        evaluation = core.evaluate_ca_organization(model)
        pred = {**evaluation["predicates"], **evaluation["derived"]}
        category = classify(pred)
        records.append(
            {
                "rule": rule,
                "role": PANEL_ROLES[rule],
                "required": rule in PANEL_REQUIRED,
                "background": model["background"],
                "n": model["n"],
                "center": model["n"] // 2,
                "initial_row": model["initial_row"],
                "initial_word": evaluation["initial_word"],
                "elementary_active_words": model["elementary"]["active_words"],
                "algebraic_closure": {
                    "flags": model["closure_flags"],
                    "final_species": model["closure_trace"]["final_species"],
                    "final_count": model["closure_trace"]["final_count"],
                    "rounds_run": model["closure_trace"]["rounds_run"],
                    "escape_counts": model["closure_trace"]["escape_counts"],
                },
                "defect_counts": evaluation["defect_counts"],
                "class_trace": evaluation["class_trace"],
                "cycle": evaluation["cycle"],
                "all_time_persistence_certified": evaluation["all_time_persistence_certified"],
                "predicates": evaluation["predicates"],
                "derived": evaluation["derived"],
                "classification": category,
                "details": evaluation["details"],
            }
        )
    counts: Dict[str, int] = {}
    for rec in records:
        counts[rec["classification"]] = counts.get(rec["classification"], 0) + 1
    return {
        "caps": dict(PANEL_CAPS),
        "required_rules": list(PANEL_REQUIRED),
        "control_rules": list(PANEL_CONTROLS),
        "all_rules": list(PANEL_ALL),
        "classification_precedence": [
            "organizational_self_maintaining: MAINTAIN",
            "dynamically_closed_no_maintenance: REAL and PERSIST and not MAINTAIN",
            "algebraic_only: NONEMPTY and not (REAL and PERSIST)",
            "vacuous: not NONEMPTY and not REAL",
        ],
        "records": records,
        "category_counts": counts,
    }
