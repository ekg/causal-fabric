"""Deterministic driver for Round-12 lane A3 ``panel-closure``.

Run from the repository root::

    python3 -m experiments.round12_panel_closure.run_all

Writes ``data/results.json`` and ``manifest.json``.  Every number is produced
by exact Boolean / integer / rational (``fractions.Fraction``) enumeration and
SHA-256 over deterministic ASCII serializations; no floating point is used.
Finite caps are declared in ``core.SCAN_CAPS`` / ``core.COLLISION_CAPS`` and
the expanded-cap witness; bounded scans never prove unbounded claims.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.round12_closure_model import collision as closure_collision
from experiments.round12_closure_model import core as closure_core
from experiments.round12_closure_model import language as closure_language

from . import closure, core

LANE = "round12-panel-closure"
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
OWNED_SOURCE_FILES = [
    "experiments/round12_panel_closure/__init__.py",
    "experiments/round12_panel_closure/core.py",
    "experiments/round12_panel_closure/closure.py",
    "experiments/round12_panel_closure/run_all.py",
    "experiments/round12_panel_closure/notes.md",
    "experiments/round12_panel_closure/claims.tsv",
    "tests/test_round12_panel_closure.py",
]

ROUND11_FILES = {
    "vacuum_discovery": "experiments/round11_vacuum_discovery/data/results.json",
    "object_discovery": "experiments/round11_object_discovery/data/results.json",
    "intrinsic_boundaries": "experiments/round11_intrinsic_boundaries/data/results.json",
    "collisions": "experiments/round11_collisions/data/results.json",
    "conserved": "experiments/round11_conserved/data/results.json",
}
A1_RESULTS = "experiments/round12_closure_model/data/results.json"
A1_SOURCES = [
    "experiments/round12_closure_model/core.py",
    "experiments/round12_closure_model/collision.py",
    "experiments/round12_closure_model/language.py",
    "experiments/round12_closure_model/data/results.json",
]


def _load_json(rel: str) -> Tuple[Dict, Dict]:
    path = ROOT / rel
    data = json.loads(path.read_text())
    meta = {
        "path": rel,
        "sha256": core.sha256_file(path),
        "bytes": path.stat().st_size,
    }
    return data, meta


def _background_interface(primary: Dict, rule: int) -> Dict:
    return {
        "rule": int(rule),
        "p": int(primary["p"]),
        "L": int(primary["L"]),
        "canonical_words": list(primary["canonical_words"]),
        "pure_shift": bool(primary["pure_shift"]),
        "shift_s": primary.get("shift_s"),
        "canonical_sha256": primary["canonical_sha256"],
    }


def _species_table_row(
    rec: Dict, alignments: Sequence[Dict], decomposable: Dict
) -> Dict:
    out = core.species_record(rec["rep"], rec["occurrences"], rec["first_hit"])
    out["alignments"] = list(alignments)
    out["alignment_count"] = len(alignments)
    out["decomposable"] = out["id"] in decomposable
    return out


def _discover_rule(rule: int) -> Dict:
    census = core.census_backgrounds(rule)
    primary = core.select_primary_background(rule, census)
    primary["census"] = census
    return primary


# ---------------------------------------------------------------------------
# Structural lemmas and exact checks
# ---------------------------------------------------------------------------


def _fast_step_checks() -> Dict:
    checks = 0
    failures = 0
    for rule in core.PANEL:
        for n in (1, 2, 3, 4, 5):
            for x in range(1 << n):
                checks += 1
                if core.fast_ring_step(x, rule, n) != closure_core.step_ring(
                    x, rule, n
                ):
                    failures += 1
    shift_ok = (
        closure_core.int_to_word(core.shift_int(closure_core.word_to_int("001", 3), 1, 3), 3)
        == "100"
        and closure_core.int_to_word(
            core.shift_int(closure_core.word_to_int("100", 3), -1, 3), 3
        )
        == "001"
    )
    return {
        "checks": checks,
        "failures": failures,
        "shift_convention_ok": shift_ok,
    }


def _affine_and_superposition_lemma() -> Dict:
    affine = []
    nonlinear = []
    superposition_rows = []
    checks = 0
    failures = 0
    n = 3
    n_states = 1 << n
    for rule in core.PANEL:
        rep = core.affine_representation(rule)
        if rep is not None:
            affine.append({"rule": rule, "coefficients": rep})
            row_checks = 0
            row_failures = 0
            for x in range(n_states):
                fx = core.fast_ring_step(x, rule, n)
                for y in range(n_states):
                    fxy = core.fast_ring_step(x ^ y, rule, n)
                    fy = core.fast_ring_step(y, rule, n)
                    for b in range(n_states):
                        checks += 1
                        row_checks += 1
                        lhs = core.fast_ring_step(x ^ y ^ b, rule, n)
                        rhs = fx ^ fy ^ core.fast_ring_step(b, rule, n)
                        if lhs != rhs:
                            failures += 1
                            row_failures += 1
            superposition_rows.append(
                {
                    "rule": rule,
                    "affine": True,
                    "ring_width": n,
                    "triples_checked": row_checks,
                    "failures": row_failures,
                }
            )
        else:
            witness = None
            for x in range(n_states):
                fx = core.fast_ring_step(x, rule, n)
                for y in range(n_states):
                    fy = core.fast_ring_step(y, rule, n)
                    for b in range(n_states):
                        lhs = core.fast_ring_step(x ^ y ^ b, rule, n)
                        rhs = fx ^ fy ^ core.fast_ring_step(b, rule, n)
                        if lhs != rhs and witness is None:
                            witness = {"x": x, "y": y, "b": b, "lhs": lhs, "rhs": rhs}
            nonlinear.append({"rule": rule, "superposition_witness": witness})
            superposition_rows.append(
                {
                    "rule": rule,
                    "affine": False,
                    "ring_width": n,
                    "superposition_witness": witness,
                    "failures": None,
                }
            )
    return {
        "affine_rules": affine,
        "nonlinear_rules": nonlinear,
        "superposition_rows": superposition_rows,
        "checks": checks,
        "failures": failures,
    }


def _species_cell_charge(
    rule: int,
    background: Dict,
    alignments: Sequence[Dict],
    rep: Dict,
) -> int:
    """Signed cell-count change when the species is placed on its background."""
    if not alignments:
        raise ValueError("species has no valid alignment")
    al = alignments[0]
    phase = int(al["phase"])
    anchor_residue = int(al["anchor_residue"])
    p = int(background["p"])
    words = background["canonical_words"]
    word0 = words[0]
    shape = rep["canonical_shape_cycle"][phase]
    charge = 0
    for off in shape:
        bg_bit = int(word0[(anchor_residue + int(off)) % p])
        charge += 1 - 2 * bg_bit
    return charge


def _rule184_lemma(results_by_rule: Dict[int, Dict], primary_infos: Dict[int, Dict]) -> Dict:
    rule = 184
    # Exact microscopic particle-number conservation on rings n = 1..8.
    checks = 0
    failures = 0
    for n in range(1, 9):
        for x in range(1 << n):
            checks += 1
            if (
                core.fast_ring_step(x, rule, n).bit_count()
                != x.bit_count()
            ):
                failures += 1
    # Signed-device charge conservation relative to the alternating background.
    alt_bg = closure_core.canonicalize_background_from_pure_shift(184, "01", 1)
    microscopic_checks = 0
    microscopic_failures = 0
    for n in (2, 4, 6):
        if n % 2:
            continue
        background_ones = n // 2
        for x in range(1 << n):
            cur = x
            for _ in range(4):
                microscopic_checks += 1
                if cur.bit_count() - background_ones != x.bit_count() - background_ones:
                    microscopic_failures += 1
                cur = core.fast_ring_step(cur, rule, n)
    result = results_by_rule[rule]
    primary = primary_infos[rule]
    background = _background_interface(result["primary_background"], rule)
    raw_final = result["closure"]["final_species"]
    min_final = result["closure_minimized"]["final_species"]

    def charge_vector(species_list: Sequence[Dict], alignments: Dict) -> List[int]:
        out = []
        for sp in species_list:
            rep = primary["species"][sp["id"]]["rep"]
            out.append(
                _species_cell_charge(rule, background, alignments[sp["id"]], rep)
            )
        return out

    raw_charges = charge_vector(raw_final, primary["alignments"])
    min_charges = charge_vector(min_final, primary["alignments"])
    raw_basis = result["closure"]["conservation"]["a1_stored_basis_vectors"]
    min_basis = result["closure_minimized"]["conservation"][
        "a1_stored_basis_vectors"
    ]

    def basis_matches_charges(
        basis: Sequence[Sequence[str]], charges: Sequence[int]
    ) -> Dict:
        if len(basis) != 1:
            return {"basis_dimension": len(basis), "matches_species_charge": False}
        vec = [Fraction(x) for x in basis[0]]
        nonzero = [v for v in vec if v != 0]
        if not nonzero:
            return {"basis_dimension": 1, "matches_species_charge": False}
        scale = nonzero[0]
        normalized = [v / scale for v in vec]
        charge_fracs = [Fraction(c) for c in charges]
        if any(c != 0 for c in charge_fracs):
            cscale = next(c for c in charge_fracs if c != 0)
            charge_normalized = [c / cscale for c in charge_fracs]
        else:
            charge_normalized = charge_fracs
        return {
            "basis_dimension": 1,
            "basis_vector": list(basis[0]),
            "species_cell_charges": list(charges),
            "basis_normalized": [str(v) for v in normalized],
            "charge_normalized": [str(v) for v in charge_normalized],
            "matches_species_charge": normalized == charge_normalized,
        }

    return {
        "microscopic_particle_number": {
            "rings_n": "1..8 exhaustive",
            "checks": checks,
            "failures": failures,
            "conserved": failures == 0,
            "statement": "bit_count(F_184(x)) = bit_count(x) for every ring state checked (telescoping identity for traffic rule 184)",
        },
        "microscopic_signed_background_charge": {
            "background": "alternating 01/10, n even, ring widths 2,4,6, horizon 4",
            "checks": microscopic_checks,
            "failures": microscopic_failures,
            "conserved": microscopic_failures == 0,
            "statement": "bit_count(X_t) - n/2 equals bit_count(X_0) - n/2 because background phase has n/2 ones and particle number is conserved",
        },
        "raw_table": {
            "species_count": len(raw_final),
            "conservation_nullity": result["closure"]["conservation"][
                "a1_stored_nullity"
            ],
            "species_cell_charges": raw_charges,
            "charge_match": basis_matches_charges(raw_basis, raw_charges),
        },
        "minimized_table": {
            "species_count": len(min_final),
            "species_ids": [sp["id"] for sp in min_final],
            "conservation_rank": result["closure_minimized"]["conservation"][
                "a1_stored_rank"
            ],
            "conservation_nullity": result["closure_minimized"]["conservation"][
                "a1_stored_nullity"
            ],
            "species_cell_charges": min_charges,
            "charge_match": basis_matches_charges(min_basis, min_charges),
        },
    }


def _resolved_row_multiset(
    entry: Dict, idx: Dict[str, int], n_vars: int
) -> Optional[List[Fraction]]:
    kind = entry["outcome_kind"]
    if kind not in closure_language.RESOLVED_KINDS:
        return None
    incoming = [str(s) for s in entry.get("incoming", [])]
    outgoing = [str(s) for s in entry.get("outgoing_known", [])]
    if kind == "emergent_resolved" and entry.get("emergent_id") is not None:
        outgoing.append(str(entry["emergent_id"]))
    if any(s not in idx for s in incoming) or any(s not in idx for s in outgoing):
        return None
    row = [Fraction(0) for _ in range(n_vars)]
    for sid in incoming:
        row[idx[sid]] -= 1
    for sid in outgoing:
        row[idx[sid]] += 1
    return row


def _rule54_lemma(results_by_rule: Dict[int, Dict]) -> Dict:
    result = results_by_rule[54]
    min_result = result["closure_minimized"]
    species = min_result["final_species"]
    species_by_id = {sp["id"]: sp for sp in species}
    # Re-run the minimized closure once to access the full final reaction table.
    primary = _discover_rule(54)
    caps = closure.collision_caps_for_background(
        core.COLLISION_CAPS, _background_interface(result["primary_background"], 54)
    )
    state = closure.build_language_state(
        54,
        _background_interface(result["primary_background"], 54),
        primary["species"],
        primary["alignments"],
        caps,
    )
    iter_res = closure_language.iterate_closure(
        state,
        closure_collision.evaluate_collision_direct,
        caps=caps,
        max_rounds=core.MAX_ROUNDS,
        minimize=True,
    )
    final_state = iter_res["final_state"]
    order = sorted(final_state.species)
    idx = {sid: i for i, sid in enumerate(order)}
    # Naive particle number / velocity-sum violations on resolved rows.
    count_rows = 0
    count_violations = 0
    velocity_rows = 0
    velocity_violations = 0
    for kstr in sorted(final_state.reaction_table):
        entry = final_state.reaction_table[kstr]
        row = _resolved_row_multiset(entry, idx, len(order))
        if row is None:
            continue
        count_rows += 1
        incoming = [str(s) for s in entry.get("incoming", [])]
        outgoing = [str(s) for s in entry.get("outgoing_known", [])]
        if entry["outcome_kind"] == "emergent_resolved" and entry.get("emergent_id") is not None:
            outgoing.append(str(entry["emergent_id"]))
        if len(incoming) != len(outgoing):
            count_violations += 1
        velocity_rows += 1
        vin = sum(
            Fraction(
                int(final_state.species[sid]["displacement_d"]),
                int(final_state.species[sid]["temporal_period_q"]),
            )
            for sid in incoming
        )
        vout = sum(
            Fraction(
                int(final_state.species[sid]["displacement_d"]),
                int(final_state.species[sid]["temporal_period_q"]),
            )
            for sid in outgoing
        )
        if vin != vout:
            velocity_violations += 1
    # Exact conservation row check on minimized table basis.
    basis_check = core.basis_vector_check(
        min_result["conservation"]["a1_stored_basis_vectors"],
        final_state.reaction_table,
        order,
    )
    # All stationary (d=0) species vs the Round-11 stationary-content subset
    # {R54-N01 (q4,w7), R54-S02 (q4,w4)}.  The extra bounded stationary
    # species R54-fb68 (q4,w8) is discovered here and carries zero weight in
    # the exact table-relative charge.
    stationary_indicator_all = [
        1 if int(species_by_id[sid]["d"]) == 0 else 0 for sid in order
    ]
    bg54 = _background_interface(result["primary_background"], 54)
    round11_collisions, _meta = _load_json(ROUND11_FILES["collisions"])
    round11_n01 = round11_collisions["rule54"]["collision_table"][
        "emergent_species"
    ][0]
    n01_rep = closure_core.canonicalize_species(
        rule=54,
        background=bg54,
        q=int(round11_n01["q"]),
        d=int(round11_n01["e"]),
        shapes=round11_n01["shapes"],
        steps=round11_n01["steps"],
    )
    round11_id_map = {
        "R54-N01": n01_rep["id"],
        "R54-S01": "R54-17802c6b1eaa",
        "R54-S02": "R54-ae7824a19380",
        "R54-S03": "R54-8f61ae9554d1",
    }
    round11_stationary_ids = [
        round11_id_map["R54-N01"],
        round11_id_map["R54-S02"],
    ]
    round11_indicator = [
        1 if sid in round11_stationary_ids else 0 for sid in order
    ]
    basis = min_result["conservation"]["a1_stored_basis_vectors"]
    basis_vector = basis[0] if len(basis) == 1 else None

    def vector_matches_indicator(
        basis_row: Optional[Sequence[str]], indicator: Sequence[int]
    ) -> bool:
        if basis_row is None:
            return False
        vec = [Fraction(x) for x in basis_row]
        ind = [Fraction(x) for x in indicator]
        nz = [v for v in vec if v != 0]
        nz_ind = [v for v in ind if v != 0]
        if not nz or not nz_ind:
            return not nz and not nz_ind
        scale = nz[0]
        ind_scale = nz_ind[0]
        return [v / scale for v in vec] == [v / ind_scale for v in ind]

    return {
        "baseline_raw": {
            "primary": result["closure"]["primary"],
            "species_count": result["closure"]["final_species_count"],
            "conservation_rank": result["closure"]["conservation"]["a1_stored_rank"],
            "conservation_nullity": result["closure"]["conservation"][
                "a1_stored_nullity"
            ],
            "basis_vectors": result["closure"]["conservation"][
                "a1_stored_basis_vectors"
            ],
        },
        "minimized": {
            "primary": min_result["primary"],
            "species_count": len(order),
            "species_ids": order,
            "species_parameters": [
                [
                    sid,
                    int(final_state.species[sid]["temporal_period_q"]),
                    int(final_state.species[sid]["displacement_d"]),
                    int(final_state.species[sid]["minimal_window_width"]),
                ]
                for sid in order
            ],
            "conservation_rank": min_result["conservation"]["a1_stored_rank"],
            "conservation_nullity": min_result["conservation"]["a1_stored_nullity"],
            "basis_vector": basis_vector,
            "basis_row_check": basis_check,
            "stationary_indicator_all_d0": stationary_indicator_all,
            "basis_equals_all_stationary_content": vector_matches_indicator(
                basis_vector, stationary_indicator_all
            ),
            "round11_stationary_subset_ids": round11_stationary_ids,
            "round11_stationary_indicator": round11_indicator,
            "basis_equals_round11_stationary_content": vector_matches_indicator(
                basis_vector, round11_indicator
            ),
            "extra_bounded_stationary_species_zero_weight": [
                sid
                for sid, weight in zip(order, round11_indicator)
                if weight == 0 and int(species_by_id[sid]["d"]) == 0
            ],
        },
        "naive_observables": {
            "resolved_rows": count_rows,
            "naive_particle_number_violations": count_violations,
            "velocity_rows": velocity_rows,
            "naive_velocity_sum_violations": velocity_violations,
            "note": "exact counts on the declared minimized resolved subtable; table-relative only",
        },
        "round11_stationary_charge_comparison": {
            "round11_species_order": ["R54-N01", "R54-S01", "R54-S02", "R54-S03"],
            "round11_basis": ["1", "0", "1", "0"],
            "round11_interpretation": "stationary content N01+S02",
            "round11_to_canonical_id_map": round11_id_map,
            "our_basis_equals_round11_stationary_content": vector_matches_indicator(
                basis_vector, round11_indicator
            ),
            "our_basis_equals_all_stationary_content": vector_matches_indicator(
                basis_vector, stationary_indicator_all
            ),
        },
    }


def _rule110_lemma(
    results_by_rule: Dict[int, Dict],
    round11_mapping_ids: Dict[str, Dict],
) -> Dict:
    result = results_by_rule[110]
    species = result["closure"]["final_species"]
    ids = [sp["id"] for sp in species]
    matched = {
        sid: round11_mapping_ids[sid]
        for sid in ids
        if sid in round11_mapping_ids
    }
    return {
        "primary_verdict": result["closure"]["primary"],
        "initial_species_ids": [sp["id"] for sp in result["discovery"]["species"]],
        "final_species_ids": ids,
        "approaching_pair_keys": result["closure"]["status"]["coverage"]["expected_keys"],
        "outcome_counts": result["closure"]["collision_class_summary"],
        "rounds_run": result["closure"]["rounds_run"],
        "round_fixed_point": result["closure"]["status"]["round_fixed_point"],
        "canonical_id_matches_in_a1_round11_mapping": matched,
        "all_final_species_in_a1_mapping": len(matched) == len(ids),
        "round11_rule110_collision_obstruction": {
            "committed_entries": 544,
            "unresolved": 210,
            "resolved_known_elastic": 0,
        },
    }


def _cap_and_equivalence_witnesses(
    results_by_rule: Dict[int, Dict],
    primary_infos: Dict[int, Dict],
) -> Dict:
    witnesses: Dict[str, Dict] = {}

    # ---- Rule 110 q_max=4 cap witness: only the q=3 moving species is
    # discovered, the stationary q=7 species is excluded, the declared
    # approaching-pair domain becomes empty, and the verdict changes
    # weak_closure -> strong_closure. ----
    r110_primary = primary_infos[110]
    r110_bg = _background_interface(
        results_by_rule[110]["primary_background"], 110
    )
    scan_caps_q4 = dict(core.SCAN_CAPS)
    scan_caps_q4["q_max"] = 4
    scan_q4 = core.scan_species_on_background(110, r110_bg, scan_caps_q4)
    align_q4 = {}
    for sid in sorted(scan_q4["species"]):
        al = core.valid_alignments(
            110,
            r110_bg,
            scan_q4["species"][sid]["rep"],
            int(scan_q4["ring_width"]),
        )
        align_q4[sid] = al["alignments"]
    prim_q4 = {
        "primary_background": results_by_rule[110]["primary_background"],
        "species": scan_q4["species"],
        "alignments": align_q4,
        "scan": scan_q4,
        "ring_width": int(scan_q4["ring_width"]),
    }
    closure_q4 = closure.run_panel_closure(
        110, prim_q4, core.COLLISION_CAPS, core.MAX_ROUNDS, minimize=False
    )
    witnesses["rule110_scan_q_max_4"] = {
        "baseline_caps": {"q_max": core.SCAN_CAPS["q_max"]},
        "variant_caps": {"q_max": 4},
        "baseline": {
            "primary": results_by_rule[110]["closure"]["primary"],
            "species_count": results_by_rule[110]["discovery"]["species_count"],
            "approaching_keys": results_by_rule[110]["closure"]["status"]["coverage"][
                "expected_keys"
            ],
            "outcome_counts": results_by_rule[110]["closure"][
                "collision_class_summary"
            ],
        },
        "variant": {
            "primary": closure_q4["primary"],
            "species_count": closure_q4["final_species_count"],
            "species_ids": closure_q4["final_species_ids"],
            "approaching_keys": closure_q4["status"]["coverage"]["expected_keys"],
            "outcome_counts": closure_q4["collision_class_summary"],
        },
        "verdict_changed": results_by_rule[110]["closure"]["primary"]
        != closure_q4["primary"],
    }

    # ---- Rule 110 background-choice witness: the fixed-0 background supports
    # no persistent localized species under the same scan caps (vacuous),
    # whereas the ether background gives weak_closure. ----
    census110 = r110_primary["census"]
    bg0 = next(
        bg for bg in census110["orbits"] if bg["p"] == 1 and bg["canonical_words"] == ["0"]
    )
    scan_bg0 = core.scan_species_on_background(110, bg0, core.SCAN_CAPS)
    witnesses["rule110_background_choice_zero"] = {
        "baseline_background": {
            "p": results_by_rule[110]["primary_background"]["p"],
            "canonical_words": results_by_rule[110]["primary_background"][
                "canonical_words"
            ],
            "primary": results_by_rule[110]["closure"]["primary"],
            "species_count": results_by_rule[110]["discovery"]["species_count"],
        },
        "variant_background": {
            "p": int(bg0["p"]),
            "canonical_words": list(bg0["canonical_words"]),
            "species_count": int(scan_bg0["species_count"]),
            "primary": "vacuous" if int(scan_bg0["species_count"]) == 0 else "non_vacuous",
        },
        "verdict_changed": results_by_rule[110]["closure"]["primary"] != "vacuous",
    }

    # ---- Rule 54 width_max=7 cap witness: the width-8 emergent product is
    # converted to foreign with an exact escape witness -> non_closure. ----
    r54_primary = primary_infos[54]
    caps_w7 = dict(core.COLLISION_CAPS)
    caps_w7["width_max"] = 7
    closure_w7 = closure.run_panel_closure(
        54, r54_primary, caps_w7, core.MAX_ROUNDS, minimize=False
    )
    witnesses["rule54_width_max_7"] = {
        "baseline_caps": {"width_max": core.COLLISION_CAPS["width_max"]},
        "variant_caps": {"width_max": 7},
        "baseline_primary": results_by_rule[54]["closure"]["primary"],
        "variant_primary": closure_w7["primary"],
        "variant_outcome_counts": closure_w7["collision_class_summary"],
        "escape_witnesses": closure_w7["status"].get("escape_witnesses", []),
        "new_species_widths_per_round": [
            h["new_species_widths"] for h in closure_w7["per_round"]
        ],
        "verdict_changed": results_by_rule[54]["closure"]["primary"]
        != closure_w7["primary"],
    }

    # ---- Rule 54 expanded caps witness: longer collision horizon and larger
    # residual/width caps expose non-closing species growth (hierarchy within
    # the declared finite 4-round cap). ----
    caps_expanded = dict(core.COLLISION_CAPS)
    caps_expanded.update(
        {
            "horizon": 64,
            "ring_width_min": 320,
            "initial_margin": 12,
            "verification_margin": 4,
            "residual_window": 32,
            "residual_q_max": 16,
            "residual_min_checks": 8,
            "residual_span_max": 30,
            "q_max": 16,
            "width_max": 32,
        }
    )
    closure_expanded = closure.run_panel_closure(
        54, r54_primary, caps_expanded, max_rounds=4, minimize=False
    )
    witnesses["rule54_expanded_caps_hierarchy"] = {
        "baseline_caps": {
            "horizon": core.COLLISION_CAPS["horizon"],
            "residual_window": core.COLLISION_CAPS["residual_window"],
            "residual_q_max": core.COLLISION_CAPS["residual_q_max"],
            "residual_span_max": core.COLLISION_CAPS["residual_span_max"],
            "q_max": core.COLLISION_CAPS["q_max"],
            "width_max": core.COLLISION_CAPS["width_max"],
            "max_rounds": core.MAX_ROUNDS,
        },
        "variant_caps": {
            "horizon": 64,
            "ring_width_min": 320,
            "initial_margin": 12,
            "verification_margin": 4,
            "residual_window": 32,
            "residual_q_max": 16,
            "residual_min_checks": 8,
            "residual_span_max": 30,
            "q_max": 16,
            "width_max": 32,
            "max_rounds": 4,
        },
        "baseline_primary": results_by_rule[54]["closure"]["primary"],
        "variant_primary": closure_expanded["primary"],
        "variant_rounds_run": closure_expanded["rounds_run"],
        "variant_termination": closure_expanded["termination"],
        "variant_final_species_count": closure_expanded["final_species_count"],
        "new_species_ids_widths_per_round": [
            [
                [sp["id"], sp["width"]]
                for sp in h["new_species"]
            ]
            for h in closure_expanded["per_round"]
        ],
        "growth": closure_expanded["growth"],
        "hierarchy": closure_expanded["status"].get("hierarchy"),
        "bounded_evidence_only": True,
        "verdict_changed": results_by_rule[54]["closure"]["primary"]
        != closure_expanded["primary"],
    }

    # ---- Background-family convention witness: restrict the census to
    # pure-shift backgrounds only; Rule 54 then selects a different primary
    # background with a single velocity class and strong_closure. ----
    census54 = r54_primary["census"]
    pure_orbits = [bg for bg in census54["orbits"] if bg["pure_shift"]]
    pure_census = {
        "rule": 54,
        "stats": {
            "pure_shift_only_subset": True,
            "orbits_total": len(pure_orbits),
        },
        "orbits": pure_orbits,
    }
    prim_pure = core.select_primary_background(54, pure_census)
    closure_pure = closure.run_panel_closure(
        54, prim_pure, core.COLLISION_CAPS, core.MAX_ROUNDS, minimize=False
    )
    witnesses["rule54_pure_shift_background_family_only"] = {
        "baseline_primary_background": results_by_rule[54]["primary_background"],
        "baseline_primary": results_by_rule[54]["closure"]["primary"],
        "variant_primary_background": prim_pure["primary_background"],
        "variant_species_count": prim_pure["scan"]["species_count"],
        "variant_species": [
            core.species_record(
                rec["rep"], rec["occurrences"], rec["first_hit"]
            )
            for rec in prim_pure["species"].values()
        ],
        "variant_primary": closure_pure["primary"],
        "variant_outcome_counts": closure_pure["collision_class_summary"],
        "verdict_changed": results_by_rule[54]["closure"]["primary"]
        != closure_pure["primary"],
    }

    # ---- Reflection equivalence witness on symmetric Rule 54. ----
    r54_bg = _background_interface(
        results_by_rule[54]["primary_background"], 54
    )
    scan_refl = core.scan_species_on_background(
        54, r54_bg, core.SCAN_CAPS, allow_reflection=True
    )
    align_refl = {}
    for sid in sorted(scan_refl["species"]):
        al = core.valid_alignments(
            54,
            r54_bg,
            scan_refl["species"][sid]["rep"],
            int(scan_refl["ring_width"]),
        )
        align_refl[sid] = al["alignments"]
    prim_refl = {
        "primary_background": results_by_rule[54]["primary_background"],
        "species": scan_refl["species"],
        "alignments": align_refl,
        "scan": scan_refl,
        "ring_width": int(scan_refl["ring_width"]),
    }
    closure_refl = closure.run_panel_closure(
        54, prim_refl, core.COLLISION_CAPS, core.MAX_ROUNDS, minimize=False
    )
    left_id = "R54-17802c6b1eaa"
    right_id = "R54-8f61ae9554d1"
    left_rep = closure_core.canonicalize_species(
        rule=54,
        background=r54_bg,
        q=1,
        d=-1,
        shapes=[[0, 1]],
        steps=[-1],
        allow_reflection=True,
    )
    right_rep = closure_core.canonicalize_species(
        rule=54,
        background=r54_bg,
        q=1,
        d=1,
        shapes=[[0, 1]],
        steps=[1],
        allow_reflection=True,
    )
    witnesses["rule54_reflection_equivalence"] = {
        "rule_reflection_symmetric": closure_core.is_reflection_symmetric(54),
        "baseline_declared_equivalence_reflection": False,
        "baseline_initial_species_count": results_by_rule[54]["discovery"][
            "species_count"
        ],
        "variant_initial_species_count": int(scan_refl["species_count"]),
        "variant_initial_species_ids": sorted(scan_refl["species"]),
        "left_right_mover_ids_without_reflection": [left_id, right_id],
        "left_right_mover_merged_id_under_reflection": left_rep["id"],
        "left_right_mover_ids_equal_under_reflection": left_rep["id"]
        == right_rep["id"],
        "left_and_right_present_in_baseline_species": left_id
        in results_by_rule[54]["closure"]["final_species_ids"]
        and right_id in results_by_rule[54]["closure"]["final_species_ids"],
        "baseline_primary": results_by_rule[54]["closure"]["primary"],
        "variant_primary": closure_refl["primary"],
        "baseline_outcome_counts": results_by_rule[54]["closure"][
            "collision_class_summary"
        ],
        "variant_outcome_counts": closure_refl["collision_class_summary"],
        "variant_final_species_count": closure_refl["final_species_count"],
        "note": "reflection quotient merges opposite-velocity mirror partners; the A1 alignment schema carries no orientation field, so only canonical-orientation placements enter the collision domain",
    }

    # ---- Window / readout convention witnesses (exact, no closure change). ----
    r110_species = primary_infos[110]["species"]
    r110_rep = r110_species["R110-d0db176d2662"]["rep"]
    readout_alt = closure_core.canonicalize_species(
        rule=110,
        background=_background_interface(
            results_by_rule[110]["primary_background"], 110
        ),
        q=int(r110_rep["temporal_period_q"]),
        d=int(r110_rep["displacement_d"]),
        shapes=r110_rep["canonical_shape_cycle"],
        steps=r110_rep["canonical_anchor_steps"],
        readout="window_word_cycle",
        window_convention=r110_rep["window_width_convention"],
    )
    stationary = primary_infos[110]["species"]["R110-36c51d6909ef"]["rep"]
    shapes = [tuple(int(o) for o in sh) for sh in stationary["canonical_shape_cycle"]]
    steps = [int(x) for x in stationary["canonical_anchor_steps"]]
    anchors = [0]
    for r in range(len(shapes) - 1):
        anchors.append(anchors[-1] + steps[r])
    absolute_supports = [
        tuple(anchors[r] + o for o in shapes[r]) for r in range(len(shapes))
    ]
    balanced = closure_core.balanced_min_window_width(
        absolute_supports,
        int(stationary["temporal_period_q"]),
        int(stationary["displacement_d"]),
    )
    witnesses["window_and_readout_conventions"] = {
        "rule110_species_id_default_readout": r110_rep["id"],
        "rule110_species_id_changed_readout": readout_alt["id"],
        "readout_changes_species_id": readout_alt["id"] != r110_rep["id"],
        "readout_change_preserves_q_d_width": (
            int(readout_alt["temporal_period_q"]) == int(r110_rep["temporal_period_q"])
            and int(readout_alt["displacement_d"]) == int(r110_rep["displacement_d"])
            and int(readout_alt["minimal_window_width"])
            == int(r110_rep["minimal_window_width"])
        ),
        "rule110_stationary_periodic_min_width": int(
            stationary["minimal_window_width"]
        ),
        "rule110_stationary_balanced_min_width": int(balanced["width"]),
    }
    return witnesses


def _canonicalization_checks(results: List[Dict]) -> Dict:
    checks = 0
    failures = 0
    for res in results:
        for sp in res["discovery"]["species"]:
            sid = sp["id"]
            rep = closure_core.canonicalize_species(
                rule=res["rule"],
                background=_background_interface(res["primary_background"], res["rule"]),
                q=int(sp["q"]),
                d=int(sp["d"]),
                shapes=sp["canonical_shape_cycle"],
                steps=sp["canonical_anchor_steps"],
                readout="defect_support_cycle",
            )
            checks += 1
            if rep["id"] != sid:
                failures += 1
            if len(sp["canonical_anchor_steps"]) != int(sp["q"]) or sum(
                int(x) for x in sp["canonical_anchor_steps"]
            ) != int(sp["d"]):
                failures += 1
            checks += 1
    return {"checks": checks, "failures": failures}


# ---------------------------------------------------------------------------
# Round-11 / A1 comparison
# ---------------------------------------------------------------------------


def _round11_comparison(
    results_by_rule: Dict[int, Dict], witnesses: Dict
) -> Dict:
    data: Dict[str, Dict] = {}
    provenance = {}
    for key, rel in ROUND11_FILES.items():
        payload, meta = _load_json(rel)
        data[key] = payload
        provenance[key] = meta
    a1, a1_meta = _load_json(A1_RESULTS)
    provenance["a1_results"] = a1_meta
    mapping = a1["round11_reconciliation"]["mapping_table"]
    mapping_by_canonical: Dict[str, Dict] = {}
    for row in mapping:
        mapping_by_canonical[str(row["canonical_id"])] = {
            "canonical_id": row["canonical_id"],
            "round11_catalog_ids": sorted(row.get("round11_catalog_ids", [])),
            "round11_collision_ids": sorted(row.get("round11_collision_ids", [])),
            "round11_labels": row.get("round11_labels", {}),
            "q": row.get("temporal_period_q"),
            "d": row.get("displacement_d"),
            "width": row.get("minimal_window_width"),
            "reduced_velocity": row.get("reduced_velocity"),
        }
    vacuum_panel = {int(r["rule"]): r for r in data["vacuum_discovery"]["panel"]}
    vacuum_scan = {
        int(r["rule"]): r for r in data["vacuum_discovery"]["background_scan"]
    }
    object_primary = {
        int(k): v for k, v in data["object_discovery"]["primary_rules"].items()
    }
    object_negative = {
        int(k): v for k, v in data["object_discovery"]["negative_rules"].items()
    }
    intrinsic_agreement = data["intrinsic_boundaries"]["agreement"]
    intrinsic_by_rule = {
        110: ["r110_glider_a", "r110_stationary"],
        54: ["r54_glider"],
        184: ["r184_car"],
        30: ["r30_spread"],
    }
    tool_rows = []
    for rule in core.PANEL:
        res = results_by_rule[rule]
        row: Dict = {
            "rule": rule,
            "wolfram_class_reported": res["wolfram_class_reported"],
            "our_closure_primary": res["closure"]["primary"],
            "our_species_count": res["discovery"]["species_count"],
            "our_initial_species_ids": [
                sp["id"] for sp in res["discovery"]["species"]
            ],
        }
        vp = vacuum_panel.get(rule)
        if vp is not None:
            vs = vacuum_scan[rule]
            row["round11_vacuum"] = {
                "role": vp["role"],
                "background_classes_total": int(vs["classes_total"]),
                "background_classes_certified": int(vs["classes_certified"]),
                "by_kind": vs["class_counts"]["by_kind"],
            }
        if rule in object_primary:
            od = object_primary[rule]["object_discovery"]
            row["round11_object_discovery"] = {
                "classification": "primary_rule",
                "species_count": int(od["species_count"]),
                "seeds_tested": int(od["seeds_tested"]),
                "seeds_accepted": int(od["seeds_accepted"]),
            }
        elif rule in object_negative:
            od = object_negative[rule]["object_discovery"]
            row["round11_object_discovery"] = {
                "classification": "negative_rule",
                "species_count": int(od["species_count"]),
            }
        else:
            row["round11_object_discovery"] = {
                "classification": "not_tested_in_round11_panel",
                "species_count": None,
            }
        if rule in intrinsic_by_rule:
            row["round11_intrinsic_boundaries"] = {
                name: {
                    "c1_intrinsic_constant_window_width": intrinsic_agreement[name][
                        "c1_intrinsic_constant_window_width"
                    ],
                    "c1_rigid": intrinsic_agreement[name]["c1_rigid"],
                    "c1_steady_max_hull_width": intrinsic_agreement[name][
                        "c1_steady_max_hull_width"
                    ],
                }
                for name in intrinsic_by_rule[rule]
            }
        # canonical ID overlap with A1 Round-11 mapping
        our_ids = row["our_initial_species_ids"]
        row["canonical_id_overlap_with_a1_round11_mapping"] = {
            sid: mapping_by_canonical[sid]
            for sid in our_ids
            if sid in mapping_by_canonical
        }
        tool_rows.append(row)

    # Qualitative Wolfram-class split (reported labels, not a predictor).
    class_split: Dict[str, Dict] = {}
    for row in tool_rows:
        key = str(row["wolfram_class_reported"])
        entry = class_split.setdefault(
            key, {"rules": [], "closure_primaries": {}, "species_counts": {}}
        )
        entry["rules"].append(row["rule"])
        entry["closure_primaries"][str(row["rule"])] = row["our_closure_primary"]
        entry["species_counts"][str(row["rule"])] = row["our_species_count"]
    return {
        "input_provenance": provenance,
        "row_table": tool_rows,
        "wolfram_class_split": class_split,
        "round11_negative_vs_ours": {
            "round11_negative_rules_with_zero_species": [22, 30, 45, 90],
            "our_bounded_discoveries_on_those_rules": {
                str(rule): results_by_rule[rule]["discovery"]["species_count"]
                for rule in (22, 30, 45, 90)
            },
            "note": "Round-11 object discovery used ring 168, T=30, q<=4 on selected backgrounds; this lane uses general temporal-cycle backgrounds, T=28, q<=8; Rule-45 and Rule-22 species here are bounded new discoveries on higher-period temporal backgrounds, not contradictions of the Round-11 bounded negatives.",
        },
        "a1_canonical_mapping_species_count": len(mapping_by_canonical),
        "intrinsic_w2_background_dependence_agreement": {
            "round11_r110_glider_under_background_zero": [
                row
                for row in data["intrinsic_boundaries"]["identifiability"][
                    "w2_background_dependence"
                ]
                if row["presentation"] == "r110_glider_a"
            ],
            "our_rule110_background_zero_witness": witnesses[
                "rule110_background_choice_zero"
            ],
        },
    }


def _counts(
    results: List[Dict],
    witnesses: Dict,
    round11_comp: Dict,
) -> Dict:
    status_counts: Dict[str, int] = {}
    for res in results:
        key = res["closure"]["primary"]
        status_counts[key] = status_counts.get(key, 0) + 1
    species_total_raw = sum(
        res["closure"]["final_species_count"] for res in results
    )
    species_total_min = sum(
        res["closure_minimized"]["final_species_count"] for res in results
    )
    initial_species_total = sum(
        res["discovery"]["species_count"] for res in results
    )
    non_vacuous = [res["rule"] for res in results if res["discovery"]["species_count"] > 0]
    vacuous = [res["rule"] for res in results if res["discovery"]["species_count"] == 0]
    return {
        "rules_total": len(results),
        "non_vacuous_rules": non_vacuous,
        "vacuous_rules": vacuous,
        "degenerate_strong_closure_rules": [
            res["rule"]
            for res in results
            if res["closure"]["primary"] == "strong_closure"
            and bool(res["closure"]["interaction_domain_empty"])
        ],
        "closure_status_counts": {k: status_counts[k] for k in sorted(status_counts)},
        "initial_species_total": initial_species_total,
        "final_species_total_raw": species_total_raw,
        "final_species_total_minimized": species_total_min,
        "rounds_total_raw": sum(res["closure"]["rounds_run"] for res in results),
        "collision_keys_total_raw": sum(
            int(res["closure"]["status"]["coverage"]["expected_keys"] or 0)
            for res in results
        ),
        "discovery_edges_total_raw": sum(
            int(res["closure"]["provenance"]["discovery_edge_count"])
            for res in results
        ),
        "outcome_counts_total_raw_final_tables": {
            key: sum(
                int(res["closure"]["collision_class_summary"].get(key, 0))
                for res in results
            )
            for key in (
                "annihilation",
                "emergent_resolved",
                "resolved_known",
                "non_colliding",
                "unresolved",
                "foreign",
            )
        },
        "seeds_tested_total": sum(
            res["discovery"]["seeds_tested"] for res in results
        ),
        "seeds_accepted_total": sum(
            res["discovery"]["seeds_accepted"] for res in results
        ),
        "background_orbits_total": sum(
            res["background_census"]["orbits_total"] for res in results
        ),
        "background_states_enumerated_total": sum(
            res["background_census"]["states_enumerated"] for res in results
        ),
        "backgrounds_scanned_total": sum(
            res["backgrounds_scanned"] for res in results
        ),
        "cap_witness_verdict_changes": {
            name: bool(w.get("verdict_changed", False))
            for name, w in sorted(witnesses.items())
            if "verdict_changed" in w
        },
        "round11_comparison_rows": len(round11_comp["row_table"]),
    }


def collect() -> Dict:
    primary_infos: Dict[int, Dict] = {}
    results: List[Dict] = []
    for rule in core.PANEL:
        primary = _discover_rule(rule)
        primary_infos[rule] = primary
        species = primary["species"]
        reps = {sid: rec["rep"] for sid, rec in sorted(species.items())}
        decomposable_initial = closure_language.decomposable_species(reps)
        initial_species = [
            _species_table_row(
                species[sid],
                primary["alignments"][sid],
                decomposable_initial,
            )
            for sid in sorted(
                species,
                key=lambda s: (
                    int(species[s]["rep"]["temporal_period_q"]),
                    int(species[s]["rep"]["minimal_window_width"]),
                    abs(int(species[s]["rep"]["displacement_d"])),
                    int(species[s]["rep"]["displacement_d"]),
                    s,
                ),
            )
        ]
        closure_raw = closure.run_panel_closure(
            rule, primary, core.COLLISION_CAPS, core.MAX_ROUNDS, minimize=False
        )
        closure_min = closure.run_panel_closure(
            rule, primary, core.COLLISION_CAPS, core.MAX_ROUNDS, minimize=True
        )
        result = {
            "rule": int(rule),
            "wolfram_class_reported": core.WOLFRAM_CLASS_REPORTED[int(rule)],
            "background_census": primary["census"]["stats"],
            "background_scan": primary["background_scan"],
            "backgrounds_scanned": primary["backgrounds_scanned"],
            "backgrounds_skipped": primary["backgrounds_skipped"],
            "primary_background": primary["primary_background"],
            "primary_score": primary["primary_score"],
            "discovery": {
                "ring_width": primary["ring_width"],
                "seeds_tested": int(primary["scan"]["seeds_tested"]),
                "seeds_accepted": int(primary["scan"]["seeds_accepted"]),
                "species_count": len(initial_species),
                "patch_consistency_failures": int(
                    primary["scan"]["patch_consistency_failures"]
                ),
                "alignment_validity_checks": int(
                    primary["alignment_validity_checks"]
                ),
                "species_with_zero_valid_alignments": sum(
                    1 for sp in initial_species if sp["alignment_count"] == 0
                ),
                "species": initial_species,
                "decomposable_initial_ids": sorted(decomposable_initial),
                "primitive_initial_ids": sorted(
                    sid for sid in reps if sid not in decomposable_initial
                ),
            },
            "closure": closure_raw,
            "closure_minimized": closure_min,
            "symmetry_metadata": {
                "reflected_rule": closure_core.reflected_rule(rule),
                "reflection_symmetric": closure_core.is_reflection_symmetric(rule),
            },
        }
        result["rule_table_sha256"] = closure.rule_table_hash(result)
        results.append(result)
    results_by_rule = {int(r["rule"]): r for r in results}

    fast_checks = _fast_step_checks()
    affine_lemma = _affine_and_superposition_lemma()
    canonical_checks = _canonicalization_checks(results)
    rule184 = _rule184_lemma(results_by_rule, primary_infos)
    rule54 = _rule54_lemma(results_by_rule)
    witnesses = _cap_and_equivalence_witnesses(results_by_rule, primary_infos)
    round11_comp = _round11_comparison(results_by_rule, witnesses)
    mapping = round11_comp["row_table"]
    a1_mapping_ids = {}
    for row in mapping:
        for sid, info in row["canonical_id_overlap_with_a1_round11_mapping"].items():
            a1_mapping_ids[sid] = info
    rule110 = _rule110_lemma(results_by_rule, a1_mapping_ids)

    conservation_mismatches = 0
    conservation_rows_checked = 0
    for res in results:
        for key in ("closure", "closure_minimized"):
            block = res[key]["conservation"]
            if not block["basis_matches_a1_stored"]:
                conservation_mismatches += 1
            conservation_rows_checked += int(
                block["exact_multiset_basis_check"]["checks"]
            )
    non_colliding_audit_failures = sum(
        res["closure"]["non_colliding_residual_audit"][
            "non_colliding_with_nonzero_residual"
        ]
        + res["closure_minimized"]["non_colliding_residual_audit"][
            "non_colliding_with_nonzero_residual"
        ]
        for res in results
    )
    alignment_failures = sum(
        res["discovery"]["species_with_zero_valid_alignments"] for res in results
    )
    patch_failures = sum(
        res["discovery"]["patch_consistency_failures"] for res in results
    )
    background_canonicalization_failures = sum(
        res["background_census"]["canonicalization_failures"] for res in results
    )
    input_prov = {}
    for rel in A1_SOURCES:
        path = ROOT / rel
        input_prov[rel] = core.sha256_file(path)
    input_prov.update(
        {
            meta["path"]: meta["sha256"]
            for meta in round11_comp["input_provenance"].values()
        }
    )
    counts = _counts(results, witnesses, round11_comp)
    results_doc = {
        "lane": LANE,
        "round": 12,
        "owner": "round12-panel-closure",
        "evidence_type": "exact finite Boolean/integer/rational (Fraction) enumeration and SHA-256 over deterministic ASCII serializations; no floating point",
        "panel": list(core.PANEL),
        "caps": {
            "scan": dict(core.SCAN_CAPS),
            "collision": dict(core.COLLISION_CAPS),
            "max_rounds": core.MAX_ROUNDS,
            "minimize_primary": core.MINIMIZE,
        },
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i; cell 0 leftmost; neighbours i-1,i+1 mod n",
            "shift": "shift_s(w)[i] = w[(i-s) mod p]; patterns move right for s>0",
            "background_family": "general minimal temporal cycles of F_R on minimal spatial period p<=p_max, temporal period L<=L_max, canonicalized under uniform spatial rotation and temporal origin shift (A1 core.canonicalize_background_orbit); includes non-pure-shift cycles such as Rule-54 0001->1011->0100->1110",
            "primary_background_selection": "scan at most backgrounds_scan_max orbits in canonical (p, canonical_words) order; maximize (velocity_class_count, species_count, -p, canonical_words)",
            "defect_species": "D_t = X_t XOR B_t; rigid localized species accepted by A1 collision.find_rigid_cycle with constant displacement d over at least min_checks consecutive times, span<=span_max; canonicalized by A1 core.canonicalize_species",
            "species_equivalence": "A1 canonical representative equivalence: spatial translation/anchor choice, temporal phase shift and background-orbit phase/spatial rotation always quotiented; reflection only when allow_reflection=True and reflected_rule(R)=R; readout and window convention part of canonical payload",
            "alignment": "exact placement (phase, anchor_residue mod p) for which placing the canonical phase template on the canonical background row B_0 evolves exactly as the canonical shape/anchor-step cycle for max(16,q+2) steps",
            "collision_domain": "A1 Phi declared keys: ordered species pairs with lab velocity v_left > v_right (approaching_only), one separation scale, declared horizon; exact evaluator A1 collision.evaluate_collision_direct; ring width smallest multiple of p >= ring_width_min",
            "conservation": "A1 compute_conservation_basis on the declared resolved reaction subtable; cross-checked against this lane's exact multiplicity-aware multiset nullspace (revealed equal for the declared approaching_only domain)",
            "closure_primary_precedence": "A1 evaluate_closure_modalities: vacuous > non_closure > hierarchy > strong_closure > weak_closure > undetermined_within_caps",
            "wolfram_classes": "commonly reported qualitative Wolfram classes from Round-11 source metadata (R11-S01/R11-S02); reported for qualitative comparison only and never used as an exact closure predictor",
        },
        "panel_results": results,
        "counts": counts,
        "checks_summary": {
            "fast_step_vs_a1_checks": fast_checks["checks"],
            "fast_step_vs_a1_failures": fast_checks["failures"],
            "shift_convention_ok": fast_checks["shift_convention_ok"],
            "affine_superposition_checks": affine_lemma["checks"],
            "affine_superposition_failures": affine_lemma["failures"],
            "canonicalization_checks": canonical_checks["checks"],
            "canonicalization_failures": canonical_checks["failures"],
            "alignment_zero_valid_species": alignment_failures,
            "patch_consistency_failures": patch_failures,
            "background_canonicalization_failures": background_canonicalization_failures,
            "conservation_crosscheck_mismatches": conservation_mismatches,
            "conservation_basis_rows_checked": conservation_rows_checked,
            "non_colliding_residual_audit_failures": non_colliding_audit_failures,
            "rule184_particle_number_checks": rule184["microscopic_particle_number"][
                "checks"
            ],
            "rule184_particle_number_failures": rule184["microscopic_particle_number"][
                "failures"
            ],
            "rule184_signed_charge_checks": rule184[
                "microscopic_signed_background_charge"
            ]["checks"],
            "rule184_signed_charge_failures": rule184[
                "microscopic_signed_background_charge"
            ]["failures"],
        },
        "lemmas": {
            "affine_superposition": affine_lemma,
            "rule184_particle_hole_conservation": rule184,
            "rule54_charges_and_closure": rule54,
            "rule110_obstruction": rule110,
        },
        "counterexamples": [
            {
                "id": "CE1",
                "target_claim": "affine/additive rule implies vacuous closure",
                "witness": "Affine rules 170 and 204 are strong_closure (8 raw species each); affine rules 90,60,102 are vacuous.",
            },
            {
                "id": "CE2",
                "target_claim": "vacuous closure implies affine/additive rule",
                "witness": "Nonlinear Rule 30 is vacuous (0 species under caps); affine rule 204 is strong_closure.",
            },
            {
                "id": "CE3",
                "target_claim": "rich background/ether family implies particles or non-vacuous closure",
                "witness": "Rule 90 has 30 canonical background orbits under p<=14,L<=12 and is vacuous; Rule 30 has 6 orbits and is vacuous.",
            },
            {
                "id": "CE4",
                "target_claim": "baseline weak_closure fixed point proves true language closure",
                "witness": "Rule 54 changes weak_closure -> hierarchy under expanded caps (4 growth rounds, final 14 species, max new widths [8,14,12,30]) and weak_closure -> non_closure under width_max=7 (4 foreign escape rows).",
            },
            {
                "id": "CE5",
                "target_claim": "Rule-54 naive particle number and velocity sum are conserved",
                "witness": "On 7 resolved minimized rows naive particle number fails 7/7 and velocity sum fails 6/7; exact charge is stationary content N01+S02 only.",
            },
            {
                "id": "CE6",
                "target_claim": "Wolfram class determines the closure verdict",
                "witness": "Class 3 splits vacuous {30,90,60,102} vs degenerate strong_closure {45,22}; class 4 {110,54} is baseline weak_closure but Rule 54 is cap-dependent hierarchy/non_closure.",
            },
            {
                "id": "CE7",
                "target_claim": "declaring reflection equivalence does not change the collision table",
                "witness": "Rule 54 reflection merges R54-17802c6b1eaa and R54-8f61ae9554d1; collision counts change from annihilation 2/resolved_known 14/unresolved 4 to annihilation 0/resolved_known 6/unresolved 2.",
            },
            {
                "id": "CE8",
                "target_claim": "the declared panel classification is independent of scan/collision caps and background family",
                "witness": "Rule-110 q_max=4 changes weak_closure -> strong_closure; fixed-0 background changes weak_closure -> vacuous; pure-shift-only Rule 54 changes weak_closure -> strong_closure.",
            },
        ],
        "cap_and_equivalence_witnesses": witnesses,
        "round11_comparison": round11_comp,
        "input_provenance": input_prov,
        "limitations": [
            "All classifications are exact only within the declared finite caps (p_max, L_max, seed/horizon/period/span scan caps, collision horizon/separation/residual caps, max_rounds); bounded scans do not prove asymptotic completeness, unbounded hierarchy or non-closure.",
            "The declared approaching_only pair domain omits non-approaching pairs; with same-velocity rigid species the domain is empty and strong_closure is degenerate (flagged by interaction_domain_empty).",
            "Species canonicalization quotients background-orbit phase/spatial rotation and temporal cycle rotation but not reflection by default; a reflection quotient on symmetric Rule 54 merges mirror movers and lacks an orientation field in A1 alignments.",
            "Decomposable composite species are retained in the primary inflationary Phi (minimize=False) and removed in the declared minimized variant; raw and minimized conservation nullities can differ (Rule 54 raw nullity 0 vs minimized nullity 1).",
            "Rule-45 and Rule-22 species are bounded discoveries on higher-period temporal backgrounds under this lane's caps; Round-11 negative results used different caps/background selection and are not contradicted.",
            "Wolfram classes are qualitative reported labels, not derived or used as exact predictors; the comparison demonstrates they do not determine the closure verdict.",
            "A1 conservation_basis uses deduplicated outgoing_species; this lane cross-checks with exact multiset conservation and found exact agreement for the declared approaching_only domain, but under an all-ordered self-pair domain that A1 field can undercount multiplicity.",
        ],
    }
    return results_doc


def results_sha256(results: Dict) -> str:
    data = json.dumps(results, indent=2, sort_keys=True) + "\n"
    return hashlib.sha256(data.encode()).hexdigest()


def main() -> None:
    results = collect()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    results_text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(results_text)
    results_hash = hashlib.sha256(results_text.encode()).hexdigest()
    source_hashes = {}
    missing = []
    for rel in OWNED_SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            source_hashes[rel] = core.sha256_file(path)
        else:
            missing.append(rel)
    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round12_panel_closure.run_all",
        "results_file": "data/results.json",
        "results_sha256": results_hash,
        "parameters": {
            "panel": list(core.PANEL),
            "scan_caps": dict(core.SCAN_CAPS),
            "collision_caps": dict(core.COLLISION_CAPS),
            "max_rounds": core.MAX_ROUNDS,
            "minimize_primary": core.MINIMIZE,
        },
        "source_sha256": source_hashes,
        "missing_source_files": missing,
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(
        "round12_panel_closure: results_sha256="
        + results_hash
        + " closing_counts="
        + json.dumps(results["counts"]["closure_status_counts"], sort_keys=True)
    )


if __name__ == "__main__":
    main()
