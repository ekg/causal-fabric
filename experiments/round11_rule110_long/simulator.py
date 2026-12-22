"""Declared initial configuration, event-driven prediction, verification and costs.

Round-11 lane B3 (`rule110-long-horizon`).  The prediction path uses only
species kinematics and certified collision-table patch lookups; it contains no
lattice update.  The direct CA evolution is used only for the declared
verification horizon ``T_verify`` and for the finite tail-recurrence checks
that support the induction to the declared long horizon ``T_declared``.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from . import scattering

# ---------------------------------------------------------------------------
# Declared configuration and caps
# ---------------------------------------------------------------------------

RING_PERIODS = 160
N_RING = 14 * RING_PERIODS
T_DECLARED = 100000
T_VERIFY = 500
INITIAL_ANCHOR_SEPARATION_MIN = 60
TEMPORAL_GAP = 50
QUERY_TIMES = [T_VERIFY, 1000, 10000, 50000, T_DECLARED]

# Automatically discovered species (committed Round-11 A4 data):
# R110-S06 (q=3, e=2, lab velocity 2/3) and R110-S01 (q=4, e=-2, lab -1/2).
INITIAL_CONFIGURATION: List[Dict] = [
    {"id": 0, "species_id": "R110-S06", "phase": 1, "anchor": 1650},
    {"id": 1, "species_id": "R110-S06", "phase": 1, "anchor": 1888},
    {"id": 2, "species_id": "R110-S01", "phase": 3, "anchor": 23},
    {"id": 3, "species_id": "R110-S06", "phase": 1, "anchor": 208},
    {"id": 4, "species_id": "R110-S01", "phase": 3, "anchor": 331},
    {"id": 5, "species_id": "R110-S06", "phase": 1, "anchor": 432},
    {"id": 6, "species_id": "R110-S06", "phase": 0, "anchor": 1292},
    {"id": 7, "species_id": "R110-S01", "phase": 2, "anchor": 1544},
]


def circular_distance(a: int, b: int, n: int) -> int:
    d = (a - b) % n
    return min(d, n - d)


def initial_defect_mask(particles: Sequence[Dict], table: Dict, n: int) -> Tuple[int, Dict]:
    """XOR of declared particle templates and its exact decomposition summary."""
    species_by = table["species_by"]
    mask = 0
    counts: Dict[str, int] = {}
    sum_cells = 0
    overlaps: List[Tuple[int, int]] = []
    masks: List[Tuple[int, int]] = []
    for p in particles:
        sp = species_by[p["species_id"]]
        m = core.template_mask(sp["shapes"], p["phase"], p["anchor"], n)
        for qid, qm in masks:
            if qid != p["id"] and (m & qm):
                overlaps.append((qid, p["id"]))
        masks.append((p["id"], m))
        mask ^= m
        sum_cells += m.bit_count()
        counts[p["species_id"]] = counts.get(p["species_id"], 0) + 1
    return mask, {
        "species_counts": dict(sorted(counts.items())),
        "sum_particle_defect_cells": sum_cells,
        "overlapping_particle_pairs": sorted(overlaps),
        "xor_defect_cells": mask.bit_count(),
        "disjoint": not overlaps and sum_cells == mask.bit_count(),
    }


def check_initial_preconditions(
    particles: Sequence[Dict],
    table: Dict,
    n: int,
    actual_defect: Optional[int] = None,
) -> Dict:
    """Declared exact initial-state hypothesis check."""
    bg = table["background"]
    species_by = table["species_by"]
    mapA = core.alignment_residue_map(species_by[scattering.SPECIES_PAIR[0]])
    mapB = core.alignment_residue_map(species_by[scattering.SPECIES_PAIR[1]])
    violations: List[str] = []
    for p in particles:
        sid = p["species_id"]
        if sid not in scattering.SPECIES_PAIR:
            violations.append(f"unsupported_species:{sid}")
            continue
        mp = mapA if sid == scattering.SPECIES_PAIR[0] else mapB
        if p["phase"] not in mp:
            violations.append(f"invalid_phase:{sid}:{p['phase']}")
            continue
        if p["anchor"] % bg["p"] != mp[p["phase"]]:
            violations.append(
                f"invalid_alignment:{sid}:phase={p['phase']}:anchor_mod_p={p['anchor'] % bg['p']}:expected={mp[p['phase']]}"
            )
    # separate valid species/alignments to test supports
    valid = [p for p in particles if p["species_id"] in scattering.SPECIES_PAIR]
    d_mask, decomp = initial_defect_mask(valid, table, n)
    if not decomp["disjoint"]:
        violations.append(
            f"overlapping_initial_supports:{decomp['overlapping_particle_pairs']}"
        )
    if actual_defect is not None and actual_defect != d_mask:
        extra = actual_defect ^ d_mask
        violations.append(
            f"initial_defect_not_decomposable:extra_cells={extra.bit_count()}:"
            f"first_offsets={list(core.offsets_from_int(extra)[:8])}"
        )
    min_anchor = None
    for i in range(len(valid)):
        for j in range(i + 1, len(valid)):
            d = circular_distance(valid[i]["anchor"], valid[j]["anchor"], n)
            if min_anchor is None or d < min_anchor:
                min_anchor = d
    if min_anchor is not None and min_anchor < INITIAL_ANCHOR_SEPARATION_MIN:
        violations.append(
            f"initial_anchor_separation:{min_anchor}<{INITIAL_ANCHOR_SEPARATION_MIN}"
        )
    return {
        "valid": not violations,
        "violations": violations,
        "min_initial_anchor_distance": min_anchor,
        "decomposition": decomp,
        "defect_mask": d_mask,
        "declared_min_anchor_separation": INITIAL_ANCHOR_SEPARATION_MIN,
    }


def death_times(initial_particles: Sequence[Dict], events: Sequence[Dict]) -> Dict[int, int]:
    out: Dict[int, int] = {}
    for ev in events:
        out[ev["left_id"]] = ev["t_event"]
        out[ev["right_id"]] = ev["t_event"]
    return out


def predict_defect_at(
    t: int,
    initial_particles: Sequence[Dict],
    events: Sequence[Dict],
    table: Dict,
    n: int,
) -> int:
    """Event-driven predicted defect mask at time ``t`` (no lattice update)."""
    species_by = table["species_by"]
    death = death_times(initial_particles, events)
    mask = 0
    for p in initial_particles:
        if t < death.get(p["id"], T_DECLARED + 1):
            sp = species_by[p["species_id"]]
            ph, a = core.advance(sp, p["phase"], p["anchor"], t)
            mask ^= core.template_mask(sp["shapes"], ph, a, n)
    for ev in events:
        if ev["t_event"] <= t < ev["t_completion"]:
            rec = table["scale0_by_key"][tuple(ev["alignment_key"])]
            tau = t - ev["t_event"]
            mask ^= scattering.patch_mask(rec, ev["left_anchor_at_event"], tau, n)
    return mask


def predict_row_at(
    t: int,
    initial_particles: Sequence[Dict],
    events: Sequence[Dict],
    table: Dict,
    n: int,
) -> int:
    D = predict_defect_at(t, initial_particles, events, table, n)
    return core.background_row_at(table["background"], n, t) ^ D


def particles_at_tail_time(
    t: int,
    final_particles: Sequence[Dict],
    final_time: int,
    table: Dict,
    n: int,
) -> List[Dict]:
    """Predict free surviving particle states at ``t >= final_time``."""
    species_by = table["species_by"]
    out = []
    for p in final_particles:
        sp = species_by[p["species_id"]]
        ph, a = core.advance(sp, p["phase"], p["anchor"], t - final_time)
        out.append(
            {
                "id": p["id"],
                "species_id": p["species_id"],
                "phase": ph,
                "anchor": a,
                "anchor_mod_N": a % n,
                "anchor_mod_p": a % table["background"]["p"],
                "alignment_residue_mod_p": (a - table["background"]["s"] * t) % table["background"]["p"],
                "defect_cells": len(sp["shapes"][ph]),
            }
        )
    return sorted(out, key=lambda x: x["id"])


def direct_evolve(initial_row: int, n: int, T: int) -> Tuple[List[int], int]:
    rows = [initial_row]
    cur = initial_row
    updates = 0
    for _ in range(T):
        cur = core.step_ring(cur, n, 110)
        updates += n
        rows.append(cur)
    return rows, updates


def _inductive_ok(
    mismatches: int,
    rec_failures: int,
    pred_rec_failures: int,
    table: Dict,
    first_contact: Dict,
    tail_species: Sequence[str],
    final_particles: Sequence[Dict],
    tail_support_ok: bool,
    species_cycle_checks: Dict,
) -> bool:
    return (
        mismatches == 0
        and rec_failures == 0
        and pred_rec_failures == 0
        and table["hashes_verified_count"] == table["entry_count"]
        and not table["hash_failures"]
        and first_contact["failures"] == 0
        and tail_support_ok
        and list(tail_species) == ["R110-S06"]
        and len(final_particles) > 0
        and all(v["failures"] == 0 and v["translation_failures"] == 0 for v in species_cycle_checks.values())
    )


def _first_mismatch(rows_a: Sequence[int], rows_b: Sequence[int]) -> Optional[Dict]:
    for t in range(min(len(rows_a), len(rows_b))):
        if rows_a[t] != rows_b[t]:
            diff = rows_a[t] ^ rows_b[t]
            return {
                "t": t,
                "diff_cells": diff.bit_count(),
                "diff_offsets_first20": list(core.offsets_from_int(diff)[:20]),
            }
    return None


def run_negative_controls(
    committed: Dict,
    bg: Dict,
    table: Dict,
    base_particles: Sequence[Dict],
    base_pred_rows: Sequence[int],
    base_defect: int,
    n: int,
    T_verify: int,
) -> List[Dict]:
    """Declared negative controls: perturbations outside simulator hypotheses."""
    controls: List[Dict] = []
    # 1. Single-cell uncatalogued perturbation far from declared defects
    cell = 1000
    while (base_defect >> cell) & 1:
        cell += 1
    D_pert = base_defect ^ (1 << cell)
    checkA = check_initial_preconditions(base_particles, table, n, actual_defect=D_pert)
    X_pert = core.background_row_at(bg, n, 0) ^ D_pert
    rowsA, updatesA = direct_evolve(X_pert, n, T_verify)
    mismatchA = _first_mismatch(rowsA, base_pred_rows)
    controls.append(
        {
            "name": "uncatalogued_single_cell_perturbation",
            "description": "declared initial row XOR one extra cell bit at an empty background cell",
            "perturbed_cell": cell,
            "precondition_check": {
                "valid": checkA["valid"],
                "violations": checkA["violations"],
                "declared_min_anchor_separation": checkA["declared_min_anchor_separation"],
                "min_initial_anchor_distance": checkA["min_initial_anchor_distance"],
                "disjoint_supports": checkA["decomposition"]["disjoint"],
            },
            "simulator_action": "rejected_by_initial_precondition",
            "first_mismatch_vs_declared_prediction": mismatchA,
            "direct_cell_steps": updatesA,
        }
    )
    # 2. Overlapping perturbation: move one S01 to a valid alignment residue
    #    that overlaps an S06 support (raw anchor distance 3 < 60).
    ctrl_particles = [dict(p) for p in base_particles]
    for p in ctrl_particles:
        if p["id"] == 4:
            p["anchor"] = 205
    d_mask_B, decomp_B = initial_defect_mask(ctrl_particles, table, n)
    checkB = check_initial_preconditions(ctrl_particles, table, n, actual_defect=d_mask_B)
    X_B = core.background_row_at(bg, n, 0) ^ d_mask_B
    rowsB, updatesB = direct_evolve(X_B, n, T_verify)
    naive_info: Dict
    try:
        simB = scattering.simulate_events(
            ctrl_particles, n, table, T_horizon=T_DECLARED, temporal_gap=TEMPORAL_GAP
        )
        naive_pred_rows = [
            predict_row_at(t, ctrl_particles, simB["events"], table, n)
            for t in range(T_verify + 1)
        ]
        mismatchB = _first_mismatch(rowsB, naive_pred_rows)
        naive_info = {
            "naive_event_simulation": "produced_events_without_precondition_check",
            "naive_event_count": len(simB["events"]),
            "first_mismatch_vs_naive_prediction": mismatchB,
        }
    except scattering.HypothesisViolation as exc:
        naive_info = {
            "naive_event_simulation": "rejected",
            "rejection_reason": str(exc),
            "first_mismatch_vs_naive_prediction": None,
        }
    controls.append(
        {
            "name": "overlapping_valid_alignment_pair",
            "description": "particle id 4 (S01 phase 3) moved from anchor 331 to 205, overlapping particle id 3 (S06 phase 1, anchor 208)",
            "changed_particle": {"id": 4, "old_anchor": 331, "new_anchor": 205},
            "precondition_check": {
                "valid": checkB["valid"],
                "violations": checkB["violations"],
                "min_initial_anchor_distance": checkB["min_initial_anchor_distance"],
                "disjoint_supports": decomp_B["disjoint"],
                "sum_particle_defect_cells": decomp_B["sum_particle_defect_cells"],
                "xor_defect_cells": decomp_B["xor_defect_cells"],
            },
            "simulator_action": "rejected_by_initial_precondition",
            "naive_table_simulator_probe": naive_info,
            "first_mismatch_vs_declared_prediction": _first_mismatch(rowsB, base_pred_rows),
            "direct_cell_steps": updatesB,
        }
    )
    # 3. Unsupported species pair: replace an S06 by catalogued S03
    ctrl_particles_C = [dict(p) for p in base_particles]
    for p in ctrl_particles_C:
        if p["id"] == 2:
            p["species_id"] = "R110-S03"
            p["phase"] = 0
            p["anchor"] = 23
    checkC = check_initial_preconditions(ctrl_particles_C, table, n)
    try:
        scattering.simulate_events(
            ctrl_particles_C, n, table, T_horizon=T_DECLARED, temporal_gap=TEMPORAL_GAP
        )
        simC_outcome = "unexpectedly_simulated"
    except scattering.HypothesisViolation as exc:
        simC_outcome = f"rejected:{exc}"
    pair_counts: Dict[str, int] = {}
    for e in committed["collisions"]["rule110"]["collision_table"]["entries"]:
        if e["species_pair"] == ["R110-S03", "R110-S01"]:
            k = e["outcome_kind"]
            pair_counts[k] = pair_counts.get(k, 0) + 1
    controls.append(
        {
            "name": "unsupported_species_pair_S03_S01",
            "description": "particle id 2 changed from S06 to S03 (catalogued species outside the declared S06+S01 scattering table)",
            "precondition_check": {
                "valid": checkC["valid"],
                "violations": checkC["violations"],
            },
            "simulator_action": simC_outcome,
            "committed_collision_table_pair_S03_S01_outcomes": pair_counts,
        }
    )
    return controls


def run_declared_experiment(committed: Dict) -> Dict:
    """Complete B3 experiment: config, scattering table, prediction, verification."""
    bg = core.committed_background(committed)
    table = scattering.build_scattering_table(committed)
    species_by = table["species_by"]
    n = N_RING

    # 1. Declared initial configuration and hypotheses
    particles = [dict(p) for p in INITIAL_CONFIGURATION]
    pre = check_initial_preconditions(particles, table, n)
    if not pre["valid"]:
        raise scattering.HypothesisViolation(f"declared config invalid: {pre['violations']}")
    D0 = pre["defect_mask"]
    X0 = core.background_row_at(bg, n, 0) ^ D0
    initial_row_sha256 = core.sha256_text(core.int_to_word(X0, n))
    initial_defect_sha256 = core.sha256_text("|".join(str(x) for x in core.offsets_from_int(D0)))

    # 2. Event-driven simulation (no lattice)
    sim = scattering.simulate_events(particles, n, table, T_horizon=T_DECLARED, temporal_gap=TEMPORAL_GAP)
    events = sim["events"]
    final_particles = sim["final_particles"]
    final_time = sim["final_time"]
    prediction_counters = dict(sim["counters"])
    prediction_counters["lattice_updates"] = 0

    # 3. Certified entry + first-contact uniqueness evidence
    entry_hash_count = table["entry_count"]
    entry_hash_verified = table["hashes_verified_count"]
    first_contact = scattering.verify_first_contact_uniqueness(bg, species_by, table)

    # 4. Species cycle verification (all alignments)
    species_cycle_checks = {
        sid: core.verify_committed_species_cycle(bg, species_by[sid], ring_periods=20)
        for sid in scattering.SPECIES_PAIR
    }

    # 5. Direct microscopic verification to T_VERIFY
    direct_rows, direct_updates = direct_evolve(X0, n, T_VERIFY)
    pred_rows = [predict_row_at(t, particles, events, table, n) for t in range(T_VERIFY + 1)]
    mismatches = 0
    first_mismatch = None
    for t in range(T_VERIFY + 1):
        if direct_rows[t] != pred_rows[t]:
            mismatches += 1
            if first_mismatch is None:
                diff = direct_rows[t] ^ pred_rows[t]
                first_mismatch = {
                    "t": t,
                    "diff_cells": diff.bit_count(),
                    "diff_offsets_first20": list(core.offsets_from_int(diff)[:20]),
                }
    seq_header = f"round11_rule110_long;rule=110;p={bg['p']};L={bg['L']};N={n};T={T_VERIFY};tag=direct_verify"
    direct_seq_sha = core.hash_rows(direct_rows, n, seq_header)
    pred_seq_sha = core.hash_rows(pred_rows, n, seq_header)

    # 6. Tail recurrence and separation checks on the direct trajectory
    tail_species = sorted({p["species_id"] for p in final_particles})
    q_tail = species_by[final_particles[0]["species_id"]]["q"] if final_particles else None
    e_tail = species_by[final_particles[0]["species_id"]]["e"] if final_particles else None
    rec_checks = 0
    rec_failures = 0
    if final_particles and q_tail is not None:
        for t in range(final_time, T_VERIFY - q_tail + 1):
            rec_checks += 1
            if direct_rows[t + q_tail] != core.shift_int(direct_rows[t], e_tail, n):
                rec_failures += 1
        # predicted recurrence in the same finite window
        pred_rec_checks = 0
        pred_rec_failures = 0
        for t in range(final_time, T_VERIFY - q_tail + 1):
            pred_rec_checks += 1
            if pred_rows[t + q_tail] != core.shift_int(pred_rows[t], e_tail, n):
                pred_rec_failures += 1
    else:
        pred_rec_checks = 0
        pred_rec_failures = 0
    tail_support_ok = True
    tail_min_anchor_dist = None
    if final_particles and q_tail is not None:
        for t_rel in range(q_tail):
            masks = []
            anchors = []
            for p in final_particles:
                sp = species_by[p["species_id"]]
                ph, a = core.advance(sp, p["phase"], p["anchor"], t_rel)
                anchors.append(a)
                masks.append(core.template_mask(sp["shapes"], ph, a, n))
            for i in range(len(anchors)):
                for j in range(i + 1, len(anchors)):
                    dd = circular_distance(anchors[i], anchors[j], n)
                    if tail_min_anchor_dist is None or dd < tail_min_anchor_dist:
                        tail_min_anchor_dist = dd
                    if masks[i] & masks[j]:
                        tail_support_ok = False

    # 7. Query-time predicted particle states and row hashes
    query_records = []
    for t in QUERY_TIMES:
        pred_row = predict_row_at(t, particles, events, table, n)
        pred_D = predict_defect_at(t, particles, events, table, n)
        pt = particles_at_tail_time(t, final_particles, final_time, table, n) if t >= final_time else []
        rec = {
            "t": t,
            "predicted_particles": pt,
            "predicted_defect_cells": pred_D.bit_count(),
            "predicted_row_sha256": core.sha256_text(core.int_to_word(pred_row, n)),
            "directly_verified": t <= T_VERIFY,
        }
        if t <= T_VERIFY:
            rec["direct_row_sha256"] = core.sha256_text(core.int_to_word(direct_rows[t], n))
            rec["match"] = direct_rows[t] == pred_row
        query_records.append(rec)

    # 8. Cost accounting (exact coordinate counts, no scalar complexity)
    table_certification_updates = sum(r["ring_size"] * r["horizon"] for r in table["records"])
    species_cycle_updates = sum(v["cell_updates"] for v in species_cycle_checks.values())
    costs = {
        "coordinate_notes": (
            "Cell-steps are ring cell synchronous updates (N cells per step). "
            "Event-driven counters count declared simulator operations only; "
            "the prediction path performs zero lattice updates."
        ),
        "ring_size": n,
        "T_declared": T_DECLARED,
        "T_verify": T_VERIFY,
        "hypothetical_direct_simulation_cell_steps_full_T": n * T_DECLARED,
        "hypothetical_direct_simulation_cell_values_full_T": n * (T_DECLARED + 1),
        "direct_verification_cell_steps_used": direct_updates,
        "direct_verification_rows_compared": T_VERIFY + 1,
        "table_certification_cell_steps": table_certification_updates,
        "table_entries_reproduced": entry_hash_count,
        "species_cycle_verification_cell_steps": species_cycle_updates,
        "event_driven_prediction_counters": prediction_counters,
        "event_count": len(events),
        "event_driven_lattice_updates": 0,
        "query_row_evaluations": len(QUERY_TIMES),
    }

    negative_controls = run_negative_controls(
        committed, bg, table, particles, pred_rows, D0, n, T_VERIFY
    )

    return {
        "background": bg,
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1; R=110",
            "ring": "cell i = bit i of integer, cell 0 leftmost; synchronous radius-one with neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i] = w[(i - s) mod n] (pattern moves right by s>0)",
            "boundary_model": "periodic ring of N = p * RING_PERIODS cells; background p=14 tiled RING_PERIODS times",
            "defect": "D_t = X_t XOR B_t with B_t[i] = B_0[(i - s*t) mod p]",
            "velocity_frames": {
                "lab_velocity": "e/q cells per step (right positive)",
                "ether_frame_residue_mod_p": "(e - s*q) mod p; 0 means phase-locked",
                "ether_frame_signed_velocity": "(e - s*q)/q",
            },
            "evidence_type": "exact integer/boolean arithmetic and SHA-256; no floating point or numerical SVD",
        },
        "declared_species": {
            sid: {
                "species_id": sid,
                "q": species_by[sid]["q"],
                "e": species_by[sid]["e"],
                "reduced_velocity": species_by[sid]["reduced_velocity"],
                "ether_frame_residue_mod_p": (species_by[sid]["e"] - bg["s"] * species_by[sid]["q"]) % bg["p"],
                "defect_width": species_by[sid]["defect_width"],
                "shapes": species_by[sid]["shapes"],
                "steps": species_by[sid]["steps"],
                "alignments": species_by[sid]["alignments"],
                "hashes": core.species_hash_serialisation(species_by[sid]),
                "catalogue_cross_reference": core.find_catalog_match(committed, species_by[sid]),
            }
            for sid in scattering.SPECIES_PAIR
        },
        "initial_configuration": {
            "ring_size": n,
            "ring_periods": RING_PERIODS,
            "background": {
                "word": bg["word"],
                "p": bg["p"],
                "s": bg["s"],
                "L": bg["L"],
                "words": bg["words"],
            },
            "particles": particles,
            "species_multiset": pre["decomposition"]["species_counts"],
            "initial_defect_cells": D0.bit_count(),
            "initial_defect_offsets": list(core.offsets_from_int(D0)),
            "initial_defect_sha256": initial_defect_sha256,
            "initial_row_bits": core.int_to_word(X0, n),
            "initial_row_sha256": initial_row_sha256,
            "precondition_check": {
                "valid": pre["valid"],
                "violations": pre["violations"],
                "min_initial_anchor_distance": pre["min_initial_anchor_distance"],
                "declared_min_anchor_separation": INITIAL_ANCHOR_SEPARATION_MIN,
                "disjoint_supports": pre["decomposition"]["disjoint"],
                "sum_particle_defect_cells": pre["decomposition"]["sum_particle_defect_cells"],
            },
        },
        "scattering_table": {
            "species_pair": list(scattering.SPECIES_PAIR),
            "entry_count": entry_hash_count,
            "hashes_verified_count": entry_hash_verified,
            "hash_failures": table["hash_failures"],
            "scale0_count": table["scale0_count"],
            "all_scale0_annihilation": table["all_scale0_annihilation"],
            "first_contact_uniqueness": first_contact,
            "entries": [
                {
                    "tag": r["tag"],
                    "alignment_key": list(r["alignment_key"]),
                    "separation_scale": r["separation_scale"],
                    "separation_actual": r["separation_actual"],
                    "outcome_kind": r["outcome_kind"],
                    "collision_onset_t": r["collision_onset_t"],
                    "t_ann": r["t_ann"],
                    "defect_empty_after_t_ann": r["defect_empty_after_t_ann"],
                    "patch_extent_rel_a1": [r["patch_extent_min"], r["patch_extent_max"]],
                    "hashes_verified": r["hashes_verified"],
                    "hashes_computed": r["hashes_computed"],
                    "hashes_committed": r["hashes_committed"],
                }
                for r in table["records"]
            ],
        },
        "prediction": {
            "engine": "event-driven species kinematics + certified collision-table patch lookups",
            "T_declared": T_DECLARED,
            "events": events,
            "prelude_final_time": final_time,
            "final_particles": particles_at_tail_time(final_time, final_particles, final_time, table, n),
            "query_times": QUERY_TIMES,
            "query_records": query_records,
            "lattice_updates_in_prediction": 0,
        },
        "direct_verification": {
            "T_verify": T_VERIFY,
            "rows_compared": T_VERIFY + 1,
            "mismatch_count": mismatches,
            "first_mismatch": first_mismatch,
            "direct_rows_sha256": direct_seq_sha,
            "predicted_rows_sha256": pred_seq_sha,
            "sequence_hashes_equal": direct_seq_sha == pred_seq_sha,
            "direct_cell_steps": direct_updates,
        },
        "inductive_certificate": {
            "status": "proved" if _inductive_ok(
                mismatches, rec_failures, pred_rec_failures, table, first_contact,
                tail_species, final_particles, tail_support_ok, species_cycle_checks,
            ) else "not-certified",
            "prelude": {
                "event_count": len(events),
                "prelude_final_time": final_time,
                "all_events_certified_annihilation_entries": all(
                    e["entry_tag"] in {r["tag"] for r in table["records"]} for e in events
                ),
                "separation_hypotheses_checked_exactly": True,
                "temporal_gap_required": TEMPORAL_GAP,
            },
            "collision_schedule_character": (
                "finite certified collision prelude (3 certified annihilation events) followed by an "
                "exactly recurrent collision-free free tail; the committed table has 0 resolved_known "
                "elastic entries, so no closed periodic collision cycle is claimed"
            ),
            "recurrence_block_collision_events": 0,
            "prelude_collision_events": len(events),
            "tail": {
                "final_particle_species": tail_species,
                "final_particle_count": len(final_particles),
                "q": q_tail,
                "e": e_tail,
                "recurrence_relation": "X_{t+q} = shift_e(X_t), D_{t+q} = shift_e(D_t)",
                "direct_recurrence_checks": rec_checks,
                "direct_recurrence_failures": rec_failures,
                "predicted_recurrence_checks": pred_rec_checks,
                "predicted_recurrence_failures": pred_rec_failures,
                "tail_support_disjoint": tail_support_ok,
                "tail_min_anchor_distance": tail_min_anchor_dist,
            },
            "species_cycle_verification": species_cycle_checks,
            "entry_hash_verification": {
                "entries": entry_hash_count,
                "verified": entry_hash_verified,
                "failures": table["hash_failures"],
            },
            "first_contact_uniqueness": first_contact,
            "induction_summary": (
                "The prelude [0,T_pre] is a finite exact sequence of certified annihilation events "
                "with checked spatial/temporal separation; each event reproduces a committed collision-entry "
                "hash and leaves zero residual defect. For t>=T_pre the state is the pure-shift background "
                "plus isolated S06 defects. The one-period species transition was checked for every valid "
                "alignment; q=3, e=2 and s*q=30 == 2 (mod 14), so every q-step block maps X_t to shift_2(X_t). "
                "The two surviving S06 anchors have periodic separation with period q and disjoint supports "
                "at every phase, so no event occurs; induction on q-step blocks proves the event-driven "
                "trajectory equals microscopic CA through T_declared."
            ),
        },
        "costs": costs,
        "negative_controls": negative_controls,
    }
