"""Round-12 bench closure operator, exact collision probes and held-out checks.

The language state for a rule is ``L = (rule, background, S, R, C, caps,
provenance)`` where ``S`` is the canonical species set, ``R`` the exact
two-species collision table, and ``C`` the exact rational nullspace of the
resolved reaction stoichiometry matrix.  ``Phi`` recomputes the collision
table for all unordered pairs of the current species set, canonicalizes
products, adds new persistent products as species, and recomputes the
conservation nullspace.  Every search is bounded by the explicit caps in
``core.CAPS``.
"""

from __future__ import annotations

import hashlib
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

RESOLVED_REACTION_STATUSES = {
    "free_passthrough",
    "annihilation",
    "emergent_resolved",
    "emergent_new",
}
UNRESOLVED_STATUSES = {"unresolved", "foreign"}


def _cycle_shapes(sp: Dict[str, object]) -> List[Tuple[int, ...]]:
    return [tuple(sh) for _res, sh in sp["cycle"]]


def component_shape(comp: Sequence[int]) -> Tuple[int, Tuple[int, ...]]:
    anchor = comp[0]
    return anchor, tuple(x - anchor for x in comp)


def cluster_components(d_int: int, n: int, gap: int) -> List[List[int]]:
    pos = core.support_positions(d_int)
    if not pos:
        return []
    comps: List[List[int]] = [[pos[0]]]
    for p in pos[1:]:
        if p - comps[-1][-1] - 1 > gap:
            comps.append([p])
        else:
            comps[-1].append(p)
    if len(comps) > 1 and (comps[0][0] + n - comps[-1][-1] - 1) <= gap:
        merged = [p - n for p in comps[-1]] + comps[0]
        comps = [merged] + comps[1:-1]
    return comps


def precompute_isolated(
    sp: Dict[str, object], rule: int, n: int, steps: int
) -> Dict[str, object]:
    """Exact isolated trajectory of a species instantiated on a ring.

    Uses the species' canonical phase-0 patch and background residue.
    Returns lists of normalized shapes and anchors in the lab defect frame.
    """

    p = int(sp["p"])
    s = int(sp["s"])
    word = str(sp["bg"])
    b_rows = core.background_rows_int(word, p, s, n, steps)
    mask, _anchor = core.instantiate_patch(
        [int(v) for v in sp["patch0"]], int(sp["residue0"]), n // 2, p, n
    )
    x = b_rows[0] ^ mask
    shapes: List[Optional[Tuple[int, ...]]] = []
    anchors: List[Optional[int]] = []
    for t in range(steps + 1):
        d_int = x ^ b_rows[t]
        pos = core.support_positions(d_int)
        if not pos:
            shapes.append(None)
            anchors.append(None)
        else:
            arc = core.minimal_arc(pos, n)
            assert arc is not None
            _span, start, unwrapped = arc
            anchors.append(start)
            shapes.append(tuple(v - start for v in unwrapped))
        if t < steps:
            x = core.ring_step_int(x, rule, n)
    return {"shapes": shapes, "anchors": anchors}


def collision_probe(
    rule: int,
    bg: Dict[str, object],
    sp_a: Dict[str, object],
    sp_b: Dict[str, object],
    species_list: Sequence[Dict[str, object]],
    precomp: Dict[str, Dict[str, object]],
    caps: Dict[str, object],
) -> Dict[str, object]:
    """Exact two-species collision probe with outcome classification."""

    word = str(bg["word"])
    p = int(bg["p"])
    s = int(bg["s"])
    horizon = int(caps["collision_horizon"])
    n = p * ((int(caps["collision_ring_width_min"]) + p - 1) // p)
    b_rows = core.background_rows_int(word, p, s, n, horizon)
    b0 = b_rows[0]
    sep = p * ((int(caps["collision_separation"]) + p - 1) // p)
    center = n // 2
    pos_a = center - sep // 2
    pos_b = pos_a + sep
    mask_a, anchor_a = core.instantiate_patch(
        [int(v) for v in sp_a["patch0"]], int(sp_a["residue0"]), pos_a, p, n
    )
    mask_b, anchor_b = core.instantiate_patch(
        [int(v) for v in sp_b["patch0"]], int(sp_b["residue0"]), pos_b, p, n
    )
    base_row = {
        "species_a": sp_a["id"],
        "species_b": sp_b["id"],
        "ring_width": n,
        "separation": sep,
        "a_anchor": anchor_a,
        "b_anchor": anchor_b,
        "horizon": horizon,
    }
    if mask_a & mask_b:
        return {
            **base_row,
            "status": "unresolved",
            "reason": "initial_patch_overlap",
            "interaction_time": None,
            "checks": 0,
            "failures": 0,
            "outgoing": [],
            "new_species": [],
            "tail_component_counts": [],
            "final_defect_count": 0,
            "final_component_count": 0,
        }

    def sim(x0: int) -> List[int]:
        rows = [x0]
        x = x0
        for _ in range(horizon):
            x = core.ring_step_int(x, rule, n)
            rows.append(x)
        return rows

    x_a = sim(b0 ^ mask_a)
    x_b = sim(b0 ^ mask_b)
    x_probe = sim(b0 ^ mask_a ^ mask_b)
    first_interaction: Optional[int] = None
    superposition_checks = 0
    for t in range(horizon + 1):
        superposition_checks += 1
        expected = x_a[t] ^ x_b[t] ^ b_rows[t]
        if x_probe[t] != expected and first_interaction is None:
            first_interaction = t
    d_rows = [x_probe[t] ^ b_rows[t] for t in range(horizon + 1)]
    if first_interaction is None:
        return {
            **base_row,
            "status": "free_passthrough",
            "reason": None,
            "interaction_time": None,
            "checks": superposition_checks,
            "failures": 0,
            "outgoing": [],
            "new_species": [],
            "tail_component_counts": [],
            "final_defect_count": len(core.support_positions(d_rows[-1])),
            "final_component_count": len(
                cluster_components(d_rows[-1], n, int(caps["component_gap"]))
            ),
        }

    gap = int(caps["component_gap"])
    tail_len = int(caps["tail_len"])
    tail_times = list(range(horizon - tail_len + 1, horizon + 1))
    comp_table: List[List[Tuple[int, Tuple[int, ...]]]] = []
    counts: List[int] = []
    seam = False
    for t in tail_times:
        comps = cluster_components(d_rows[t], n, gap)
        counts.append(len(comps))
        cs: List[Tuple[int, Tuple[int, ...]]] = []
        for comp in comps:
            anchor, shape = component_shape(comp)
            if anchor < 8 or anchor + shape[-1] > n - 8:
                seam = True
            cs.append((anchor, shape))
        comp_table.append(cs)
    base_out = {
        **base_row,
        "interaction_time": first_interaction,
        "checks": superposition_checks,
        "failures": 0,
        "tail_component_counts": counts,
        "final_defect_count": len(core.support_positions(d_rows[-1])),
        "final_component_count": counts[-1],
    }
    if len(set(counts)) != 1:
        return {
            **base_out,
            "status": "unresolved",
            "reason": "varying_component_count",
            "outgoing": [],
            "new_species": [],
        }
    k = counts[0]
    if k == 0:
        annihilation_time = None
        for t in range(first_interaction, horizon + 1):
            if d_rows[t] == 0:
                annihilation_time = t
                break
        return {
            **base_out,
            "status": "annihilation",
            "reason": None,
            "annihilation_time": annihilation_time,
            "outgoing": [],
            "new_species": [],
        }
    if k > int(caps["max_outgoing_components"]):
        return {
            **base_out,
            "status": "unresolved",
            "reason": "too_many_components",
            "outgoing": [],
            "new_species": [],
        }
    if seam:
        return {
            **base_out,
            "status": "unresolved",
            "reason": "seam_contact",
            "outgoing": [],
            "new_species": [],
        }
    outgoing: List[Dict[str, object]] = []
    unknown = False
    ambiguous = False
    for j in range(k):
        seq = [(comp_table[i][j][0], comp_table[i][j][1]) for i in range(len(tail_times))]
        matches: List[Tuple[str, int]] = []
        for sp in species_list:
            pre = precomp[str(sp["id"])]
            shapes = pre["shapes"]
            anchors = pre["anchors"]
            q = int(sp["q"])
            for phase in range(q):
                ok = True
                for i in range(len(tail_times)):
                    if seq[i][1] != shapes[phase + i]:
                        ok = False
                        break
                    if seq[i][0] - seq[0][0] != anchors[phase + i] - anchors[phase]:
                        ok = False
                        break
                if ok:
                    matches.append((str(sp["id"]), phase))
        ids = sorted({m[0] for m in matches})
        if len(ids) == 1:
            outgoing.append(
                {"species": ids[0], "phases": sorted({m[1] for m in matches})}
            )
        elif not ids:
            unknown = True
            outgoing.append({"species": None, "phases": []})
        else:
            ambiguous = True
            outgoing.append({"species": None, "matches": ids})
    if ambiguous:
        return {
            **base_out,
            "status": "unresolved",
            "reason": "ambiguous_match",
            "outgoing": outgoing,
            "new_species": [],
        }
    if not unknown:
        return {
            **base_out,
            "status": "emergent_resolved",
            "reason": None,
            "outgoing": outgoing,
            "new_species": [],
        }
    # one unknown component: try to certify a NEW localized species
    if k == 1:
        sub = d_rows[first_interaction:]
        sub_steps = horizon - first_interaction
        res = core.find_periodicity(
            sub,
            n,
            int(caps["q_max"]),
            int(caps["d_max"]),
            int(caps["span_max"]),
            int(caps["min_rigid_checks"]),
            sub_steps,
        )
        if res is not None:
            tt0, q, d = res
            sp_new = core.canonical_species_from_trajectory(
                d_rows,
                rule,
                bg,
                n,
                first_interaction + tt0,
                q,
                d,
                int(caps["span_max"]),
            )
            if sp_new is not None:
                known_ids = {str(sp["id"]) for sp in species_list}
                if str(sp_new["id"]) in known_ids:
                    return {
                        **base_out,
                        "status": "emergent_resolved",
                        "reason": "canonical_match_existing",
                        "outgoing": [
                            {"species": str(sp_new["id"]), "phases": []}
                        ],
                        "new_species": [],
                    }
                sp_new = dict(sp_new)
                sp_new["occurrences"] = 1
                sp_new["first_hit"] = {
                    "seed_len": None,
                    "seed_bits_int": None,
                    "phase": None,
                    "t0": first_interaction + tt0,
                }
                return {
                    **base_out,
                    "status": "emergent_new",
                    "reason": None,
                    "outgoing": outgoing,
                    "new_species": [sp_new],
                }
        # localized single component that escapes the declared period/width caps
        comp_spans = [
            (comp_table[i][0][1][-1] + 1)
            for i in range(len(tail_times))
            if comp_table[i]
        ]
        if k == 1 and comp_spans and max(comp_spans) <= int(caps["span_max"]):
            return {
                **base_out,
                "status": "foreign",
                "reason": "period_or_alignment_outside_caps",
                "outgoing": outgoing,
                "new_species": [],
            }
        if any(shape[-1] + 1 > int(caps["span_max"]) for _a, shape in comp_table[-1]):
            return {
                **base_out,
                "status": "foreign",
                "reason": "width_exceeds_span_cap",
                "outgoing": outgoing,
                "new_species": [],
            }
    return {
        **base_out,
        "status": "unresolved",
        "reason": "unmatched_outgoing",
        "outgoing": outgoing,
        "new_species": [],
    }


def stoichiometry_row(
    row: Dict[str, object], species_order: Sequence[str]
) -> Optional[List[int]]:
    """Exact reaction vector for a resolved collision row, else ``None``."""

    status = str(row["status"])
    if status not in RESOLVED_REACTION_STATUSES:
        return None
    index = {sid: i for i, sid in enumerate(species_order)}
    vec = [0] * len(species_order)
    reactants = [str(row["species_a"]), str(row["species_b"])]
    products: List[str] = []
    if status == "free_passthrough":
        products = list(reactants)
    elif status == "annihilation":
        products = []
    elif status == "emergent_resolved":
        products = [str(o["species"]) for o in row["outgoing"] if o.get("species")]
    elif status == "emergent_new":
        products = [str(sp["id"]) for sp in row["new_species"]]
    for sid in reactants:
        if sid in index:
            vec[index[sid]] -= 1
    for sid in products:
        if sid in index:
            vec[index[sid]] += 1
    return vec


def conservation_for_round(
    rows: Sequence[Dict[str, object]], species_ids: Sequence[str]
) -> Dict[str, object]:
    order = sorted(species_ids)
    matrix = []
    excluded = 0
    for row in rows:
        vec = stoichiometry_row(row, order)
        if vec is None:
            excluded += 1
        else:
            matrix.append(vec)
    null = core.rational_nullspace(matrix, len(order))
    null["species_order"] = order
    null["resolved_rows"] = len(matrix)
    null["excluded_rows"] = excluded
    return null


def canonicalization_checks_for_species(
    sp: Dict[str, object], rule: int, caps: Dict[str, object]
) -> Dict[str, int]:
    """Idempotence, temporal-phase invariance and period-translation checks."""

    p = int(sp["p"])
    s = int(sp["s"])
    word = str(sp["bg"])
    q = int(sp["q"])
    d = int(sp["d"])
    n = p * ((int(caps["ring_width_min"]) + p - 1) // p)
    horizon = q + 3
    b_rows = core.background_rows_int(word, p, s, n, horizon)
    checks = 0
    failures = 0

    def trajectory(shift_multiple: int) -> List[int]:
        anchor_target = n // 2 + shift_multiple * p
        mask, _a = core.instantiate_patch(
            [int(v) for v in sp["patch0"]],
            int(sp["residue0"]),
            anchor_target,
            p,
            n,
        )
        x = b_rows[0] ^ mask
        d_rows = [x ^ b_rows[0]]
        for t in range(horizon):
            x = core.ring_step_int(x, rule, n)
            d_rows.append(x ^ b_rows[t + 1])
        return d_rows

    base = trajectory(0)
    shifted = trajectory(1)
    for label, rows, t0 in (
        ("idempotence", base, 0),
        ("phase_shift", base, 1),
        ("translate_p", shifted, 0),
    ):
        checks += 1
        sp2 = core.canonical_species_from_trajectory(
            rows, rule, {"word": word, "p": p, "s": s}, n, t0, q, d, int(caps["span_max"])
        )
        if sp2 is None or str(sp2["id"]) != str(sp["id"]):
            failures += 1
    return {"checks": checks, "failures": failures}


def transducer_summary(trans: Dict[str, object], build: Dict[str, object]) -> Dict[str, object]:
    return {k: trans[k] for k in trans if k != "transitions"} | {
        "built": bool(build.get("built", True)),
        "skip_reason": build.get("skip_reason"),
    }


def validate_transducer(
    rule: int,
    sp: Dict[str, object],
    trans: Dict[str, object],
    caps: Dict[str, object],
) -> Dict[str, int]:
    """Replay a built block transducer against a direct ring trajectory."""

    q = int(sp["q"])
    d = int(sp["d"])
    w = int(trans["w"])
    p = int(sp["p"])
    s = int(sp["s"])
    word = str(sp["bg"])
    n = p * ((192 + p - 1) // p)
    blocks = 3
    steps = blocks * q
    b_rows = core.background_rows_int(word, p, s, n, steps)
    mask, anchor = core.instantiate_patch(
        [int(v) for v in sp["patch0"]], int(sp["residue0"]), n // 2, p, n
    )
    x = b_rows[0] ^ mask
    a0 = anchor
    state = (x >> a0) & ((1 << w) - 1)
    input_bits = int(trans["input_bits"])
    n_l = int(trans["n_L"])
    min_pos = d - q
    row_len = w + input_bits
    transitions = trans["transitions"]
    checks = 0
    failures = 0
    for k in range(blocks):
        x_k = x
        a_k = a0 + k * d
        # input exterior bits from the current ring state around window a_k
        u = 0
        for idx in range(row_len):
            pos = min_pos + idx
            bit = (x_k >> ((a_k + pos) % n)) & 1
            if pos < 0:
                u |= bit << (pos - min_pos)
            elif pos >= w:
                u |= bit << (n_l + (pos - w))
        # direct q-step evolution
        x_next = x_k
        for _ in range(q):
            x_next = core.ring_step_int(x_next, rule, n)
        a_next = a_k + d
        next_state = (x_next >> (a_next % n)) & ((1 << w) - 1)
        pred = transitions[(state << input_bits) | u]
        checks += 1
        if pred != next_state:
            failures += 1
        state = next_state
        x = x_next
    return {"checks": checks, "failures": failures}


def run_rule(
    rule: int,
    caps: Dict[str, object],
    discovery: Optional[Dict[str, object]] = None,
) -> Dict[str, object]:
    """Run initial discovery and iterated ``Phi`` for one rule under ``caps``."""

    if discovery is None:
        discovery = core.discover_primary(rule, caps)
    primary = discovery["primary_background"]
    max_species = int(caps["max_species"])
    max_rounds = int(caps["max_rounds"])
    all_found = discovery["species"]
    selected = sorted(all_found.values(), key=core.species_sort_key)[:max_species]
    dropped_initial = len(all_found) - len(selected)
    species_records: Dict[str, Dict[str, object]] = {}
    transducer_summaries: Dict[str, Dict[str, object]] = {}
    for sp in selected:
        rec = dict(sp)
        rec["first_round"] = 0
        rec["discovery_kind"] = "seed_scan"
        species_records[str(rec["id"])] = rec
    transducer_holdout_checks = 0
    transducer_holdout_failures = 0
    canonical_checks_total = 0
    canonical_failures_total = 0
    if not selected or primary is None:
        return {
            "rule": rule,
            "background_census": discovery["background_census"],
            "background_scan": discovery["background_scan"],
            "primary_background": primary,
            "initial_discovery": {
                "seeds_tested": discovery["scan_totals"]["seeds_tested"],
                "seeds_accepted": discovery["scan_totals"]["seeds_accepted"],
                "other_background_seeds_accepted": discovery["scan_totals"]["other_background_seeds_accepted"],
                "primary_seeds_tested": discovery["primary_scan"]["seeds_tested"],
                "primary_seeds_accepted": discovery["primary_scan"]["seeds_accepted"],
                "primary_occurrences_total": discovery["primary_scan"]["occurrences_total"],
                "species_discovered": len(all_found),
                "species_selected": len(selected),
                "species_dropped_by_cap": dropped_initial,
                "discovery_dedup_events": int(discovery["primary_scan"]["seeds_accepted"])
                - len(all_found),
                "patch_consistency_failures": discovery["scan_totals"]["patch_consistency_failures"],
                "species": [species_records[k] for k in sorted(species_records)],
            },
            "rounds": [],
            "species_records": [],
            "closure": {
                "status": "vacuous",
                "fixed_point_reached": True,
                "rounds_executed": 0,
                "species_total": 0,
                "final_species_ids": [],
                "unresolved_total_final": 0,
                "foreign_total_final": 0,
                "new_species_per_round": [],
                "unresolved_per_round": [],
                "max_width_per_round": [],
                "width_growth_events": 0,
                "unresolved_growth": False,
                "species_dropped_by_cap": dropped_initial,
                "cap_hit": False,
                "dedup_events": 0,
                "discovery_dedup_events": int(discovery["primary_scan"]["seeds_accepted"])
                - len(all_found),
            },
            "heldout_canonicalization": {"checks": 0, "failures": 0},
            "transducer_holdout": {"checks": 0, "failures": 0},
            "event_driven_holdout": {"checks": 0, "failures": 0, "rows": []},
            "costs": {
                "seed_scan": {
                    "backgrounds_scanned": discovery["background_census"]["backgrounds_scanned"],
                    "seeds_tested": discovery["scan_totals"]["seeds_tested"],
                    "seeds_accepted": discovery["scan_totals"]["seeds_accepted"],
                    "primary_seeds_tested": discovery["primary_scan"]["seeds_tested"],
                    "primary_seeds_accepted": discovery["primary_scan"]["seeds_accepted"],
                    "other_background_seeds_accepted": discovery["scan_totals"]["other_background_seeds_accepted"],
                    "species_unique": 0,
                },
                "collision_probe": {
                    "probes_total": 0,
                    "detected_total": 0,
                    "checks_total": 0,
                },
                "patch": {
                    "initial_species_patch_cells": 0,
                    "probe_patch_payload_cells_total": 0,
                    "max_species_width": 0,
                },
                "transducer": {
                    "built_total": 0,
                    "skipped_total": 0,
                    "transition_entries_total": 0,
                    "quotient_states_total": 0,
                    "build_rule_evaluations_total": 0,
                },
                "conservation": {"matrices_total": 0, "max_dimension": 0, "max_rank": 0},
            },
        }

    # build transducers and canonicalization checks for initial selected species
    def ensure_species_assets(sp: Dict[str, object]) -> None:
        nonlocal transducer_holdout_checks, transducer_holdout_failures
        nonlocal canonical_checks_total, canonical_failures_total
        sid = str(sp["id"])
        if sid not in transducer_summaries:
            q = int(sp["q"])
            d = int(sp["d"])
            w = int(sp["width"])
            if q <= int(caps["transducer_q_max"]) and w <= int(caps["transducer_w_max"]):
                trans = core.build_block_transducer(
                    rule, q, d, w, int(caps["transducer_entries_max"])
                )
                if trans is None:
                    transducer_summaries[sid] = {
                        "built": False,
                        "q": q,
                        "d": d,
                        "w": w,
                        "skip_reason": "entries_exceed_cap",
                    }
                else:
                    summary = transducer_summary(trans, {"built": True})
                    transducer_summaries[sid] = summary
                    val = validate_transducer(rule, sp, trans, caps)
                    transducer_holdout_checks += int(val["checks"])
                    transducer_holdout_failures += int(val["failures"])
            else:
                transducer_summaries[sid] = {
                    "built": False,
                    "q": q,
                    "d": d,
                    "w": w,
                    "skip_reason": "q_or_w_exceeds_cap",
                }
        chk = canonicalization_checks_for_species(sp, rule, caps)
        canonical_checks_total += int(chk["checks"])
        canonical_failures_total += int(chk["failures"])

    for sp in selected:
        ensure_species_assets(sp)

    current_ids = {str(sp["id"]) for sp in selected}
    rounds: List[Dict[str, object]] = []
    fixed_point = False
    cap_hit = False
    new_species_per_round: List[int] = []
    unresolved_per_round: List[int] = []
    max_width_per_round: List[int] = []
    dedup_events = 0
    all_probe_rows_total = 0
    detected_total = 0
    checks_total = 0
    probe_patch_cells_total = 0
    matrices_total = 0
    max_dimension = 0
    max_rank = 0
    dropped_new_total = 0

    for round_index in range(max_rounds):
        current = sorted(
            (species_records[sid] for sid in current_ids), key=core.species_sort_key
        )
        p = int(primary["p"])
        n_coll = p * ((int(caps["collision_ring_width_min"]) + p - 1) // p)
        precomp = {
            str(sp["id"]): precompute_isolated(
                sp, rule, n_coll, int(caps["collision_horizon"])
            )
            for sp in current
        }
        rows: List[Dict[str, object]] = []
        status_counts: Dict[str, int] = {}
        new_candidates: Dict[str, Dict[str, object]] = {}
        probe_checks = 0
        probe_detected = 0
        probe_patch_cells = 0
        for i in range(len(current)):
            for j in range(i, len(current)):
                sp_a = current[i]
                sp_b = current[j]
                row = collision_probe(
                    rule, primary, sp_a, sp_b, current, precomp, caps
                )
                rows.append(row)
                status = str(row["status"])
                status_counts[status] = status_counts.get(status, 0) + 1
                probe_checks += int(row["checks"])
                if row["interaction_time"] is not None:
                    probe_detected += 1
                probe_patch_cells += len(sp_a["patch0"]) + len(sp_b["patch0"])
                for new_sp in row.get("new_species", []):
                    sid = str(new_sp["id"])
                    if sid in current_ids or sid in new_candidates:
                        dedup_events += 1
                        continue
                    rec = dict(new_sp)
                    rec["first_round"] = round_index + 1
                    rec["discovery_kind"] = "collision"
                    rec["provenance"] = {
                        "round": round_index,
                        "species_a": sp_a["id"],
                        "species_b": sp_b["id"],
                    }
                    new_candidates[sid] = rec
        all_probe_rows_total += len(rows)
        detected_total += probe_detected
        checks_total += probe_checks
        probe_patch_cells_total += probe_patch_cells
        new_sorted = sorted(new_candidates.values(), key=core.species_sort_key)
        accepted_new: List[Dict[str, object]] = []
        for rec in new_sorted:
            if len(current_ids) + len(accepted_new) < max_species:
                accepted_new.append(rec)
            else:
                dropped_new_total += 1
                cap_hit = True
        # register accepted new species and build assets
        for rec in accepted_new:
            sid = str(rec["id"])
            species_records[sid] = rec
            ensure_species_assets(rec)
        round_species_universe = sorted(
            current_ids | {str(rec["id"]) for rec in new_sorted}
        )
        conservation = conservation_for_round(rows, round_species_universe)
        matrices_total += 1
        max_dimension = max(max_dimension, int(conservation["dimension"]))
        max_rank = max(max_rank, int(conservation["rank"]))
        new_ids = [str(rec["id"]) for rec in accepted_new]
        unresolved_final = status_counts.get("unresolved", 0)
        foreign_final = status_counts.get("foreign", 0)
        widths = [int(sp["width"]) for sp in current]
        round_record = {
            "round": round_index,
            "input_species_ids": sorted(current_ids),
            "species_ids_after_round": sorted(current_ids | set(new_ids)),
            "new_species_ids": new_ids,
            "new_species_records": accepted_new,
            "collision_rows": rows,
            "collision_status_counts": dict(sorted(status_counts.items())),
            "conservation": conservation,
            "costs": {
                "collision_probes": len(rows),
                "collision_checks": probe_checks,
                "collision_detected": probe_detected,
                "patch_payload_cells": probe_patch_cells,
                "species_count": len(current),
                "new_species_count": len(new_ids),
                "transducer_entries_species_total": sum(
                    int(transducer_summaries[str(sp["id"])].get("transition_entries", 0))
                    if transducer_summaries[str(sp["id"])].get("built")
                    else 0
                    for sp in current
                ),
                "conservation_matrix_rows": int(conservation["n_rows"]),
                "conservation_matrix_cols": int(conservation["n_cols"]),
                "conservation_dimension": int(conservation["dimension"]),
            },
        }
        rounds.append(round_record)
        new_species_per_round.append(len(new_ids))
        unresolved_per_round.append(unresolved_final)
        max_width_per_round.append(max(widths) if widths else 0)
        if not new_ids:
            fixed_point = True
            break
        current_ids |= set(new_ids)
        if cap_hit:
            break

    final_row_counts = rounds[-1]["collision_status_counts"] if rounds else {}
    unresolved_final = int(final_row_counts.get("unresolved", 0))
    foreign_final = int(final_row_counts.get("foreign", 0))
    if not rounds:
        status = "vacuous"
    elif foreign_final > 0 or cap_hit:
        status = "non_closure_bounded"
    elif fixed_point and unresolved_final == 0:
        status = "strong_closure"
    elif fixed_point and unresolved_final > 0:
        status = "weak_closure"
    elif not fixed_point:
        status = "hierarchy_bounded"
    else:
        status = "unresolved"

    width_growth_events = sum(
        1
        for i in range(1, len(max_width_per_round))
        if max_width_per_round[i] > max_width_per_round[i - 1]
    )
    unresolved_growth = any(
        unresolved_per_round[i] > unresolved_per_round[i - 1]
        for i in range(1, len(unresolved_per_round))
    )
    species_list = sorted(species_records.values(), key=core.species_sort_key)
    built_transducers = [
        transducer_summaries[str(sp["id"])]
        for sp in species_list
        if transducer_summaries.get(str(sp["id"]), {}).get("built")
    ]
    skipped_transducers = [
        transducer_summaries[str(sp["id"])]
        for sp in species_list
        if not transducer_summaries.get(str(sp["id"]), {}).get("built")
    ]

    # Event-driven holdout: single-species free flight and resolved pair outcomes
    event_checks = 0
    event_failures = 0
    event_rows: List[Dict[str, object]] = []
    event_species = sorted(selected, key=core.species_sort_key)[:2]
    for sp in event_species:
        res = event_single_species_holdout(rule, sp, caps)
        event_checks += int(res["checks"])
        event_failures += int(res["failures"])
        event_rows.append({**res, "kind": "single_species", "species": sp["id"]})
    final_rows = rounds[-1]["collision_rows"] if rounds else []
    resolved_by_status: List[Dict[str, object]] = []
    for status_name in ("annihilation", "emergent_resolved", "free_passthrough"):
        for row in final_rows:
            if str(row["status"]) == status_name:
                resolved_by_status.append(row)
                break
    species_by_id = {str(sp["id"]): sp for sp in species_list}
    for row in resolved_by_status:
        sp_a = species_by_id.get(str(row["species_a"]))
        sp_b = species_by_id.get(str(row["species_b"]))
        if sp_a is None or sp_b is None:
            continue
        res = event_pair_holdout(rule, primary, sp_a, sp_b, row, caps)
        event_checks += int(res["checks"])
        event_failures += int(res["failures"])
        event_rows.append(
            {
                **res,
                "kind": "resolved_pair",
                "species_a": row["species_a"],
                "species_b": row["species_b"],
                "table_status": row["status"],
            }
        )
    unresolved_rows = [row for row in final_rows if row["status"] == "unresolved"]
    event_unresolved_blocked = len(unresolved_rows)

    return {
        "rule": rule,
        "background_census": discovery["background_census"],
        "background_scan": discovery["background_scan"],
        "primary_background": primary,
        "initial_discovery": {
            "seeds_tested": discovery["scan_totals"]["seeds_tested"],
            "seeds_accepted": discovery["scan_totals"]["seeds_accepted"],
            "other_background_seeds_accepted": discovery["scan_totals"]["other_background_seeds_accepted"],
            "primary_seeds_tested": discovery["primary_scan"]["seeds_tested"],
            "primary_seeds_accepted": discovery["primary_scan"]["seeds_accepted"],
            "primary_occurrences_total": discovery["primary_scan"]["occurrences_total"],
            "species_discovered": len(all_found),
            "species_selected": len(selected),
            "species_dropped_by_cap": dropped_initial,
            "discovery_dedup_events": int(discovery["primary_scan"]["seeds_accepted"])
            - len(all_found),
            "patch_consistency_failures": discovery["scan_totals"]["patch_consistency_failures"],
            "occurrences_total": discovery["scan_totals"]["occurrences_total"],
            "species": [species_records[str(sp["id"])] for sp in selected],
        },
        "rounds": rounds,
        "species_records": [
            {**sp, "transducer": transducer_summaries.get(str(sp["id"]))}
            for sp in species_list
        ],
        "closure": {
            "status": status,
            "fixed_point_reached": fixed_point,
            "rounds_executed": len(rounds),
            "species_total": len(species_records),
            "final_species_ids": sorted(current_ids | set()),
            "unresolved_total_final": unresolved_final,
            "foreign_total_final": foreign_final,
            "new_species_per_round": new_species_per_round,
            "unresolved_per_round": unresolved_per_round,
            "max_width_per_round": max_width_per_round,
            "width_growth_events": width_growth_events,
            "unresolved_growth": unresolved_growth,
            "species_dropped_by_cap": dropped_initial + dropped_new_total,
            "cap_hit": cap_hit,
            "dedup_events": dedup_events,
            "discovery_dedup_events": int(discovery["primary_scan"]["seeds_accepted"])
            - len(all_found),
        },
        "heldout_canonicalization": {
            "checks": canonical_checks_total,
            "failures": canonical_failures_total,
        },
        "transducer_holdout": {
            "checks": transducer_holdout_checks,
            "failures": transducer_holdout_failures,
        },
        "event_driven_holdout": {
            "checks": event_checks,
            "failures": event_failures,
            "rows": event_rows,
            "unresolved_table_rows_no_prediction": event_unresolved_blocked,
        },
        "costs": {
            "seed_scan": {
                "backgrounds_scanned": discovery["background_census"]["backgrounds_scanned"],
                "seeds_tested": discovery["scan_totals"]["seeds_tested"],
                "seeds_accepted": discovery["scan_totals"]["seeds_accepted"],
                "primary_seeds_tested": discovery["primary_scan"]["seeds_tested"],
                "primary_seeds_accepted": discovery["primary_scan"]["seeds_accepted"],
                "other_background_seeds_accepted": discovery["scan_totals"]["other_background_seeds_accepted"],
                "species_unique": len(all_found),
            },
            "collision_probe": {
                "probes_total": all_probe_rows_total,
                "detected_total": detected_total,
                "checks_total": checks_total,
            },
            "patch": {
                "initial_species_patch_cells": sum(
                    len(sp["patch0"]) for sp in selected
                ),
                "probe_patch_payload_cells_total": probe_patch_cells_total,
                "max_species_width": max(
                    (int(sp["width"]) for sp in species_list), default=0
                ),
            },
            "transducer": {
                "built_total": len(built_transducers),
                "skipped_total": len(skipped_transducers),
                "transition_entries_total": sum(
                    int(t.get("transition_entries", 0)) for t in built_transducers
                ),
                "quotient_states_total": sum(
                    int(t.get("quotient_states", 0)) for t in built_transducers
                ),
                "build_rule_evaluations_total": sum(
                    int(t.get("build_rule_evaluations", 0)) for t in built_transducers
                ),
                "skipped": skipped_transducers,
            },
            "conservation": {
                "matrices_total": matrices_total,
                "max_dimension": max_dimension,
                "max_rank": max_rank,
            },
        },
    }


def _to_int_row(row: Sequence[int]) -> int:
    return sum((1 << i) for i, b in enumerate(row) if b)


def event_single_species_holdout(
    rule: int, sp: Dict[str, object], caps: Dict[str, object]
) -> Dict[str, object]:
    """Independent tuple simulation of a single species free-flight holdout."""

    p = int(sp["p"])
    s = int(sp["s"])
    word = str(sp["bg"])
    q = int(sp["q"])
    n = p * ((96 + p - 1) // p)
    steps = min(int(caps["horizon"]), q + 4)
    b_rows_int = core.background_rows_int(word, p, s, n, steps)
    mask, _anchor = core.instantiate_patch(
        [int(v) for v in sp["patch0"]], int(sp["residue0"]), n // 2, p, n
    )
    x0_int = b_rows_int[0] ^ mask
    checks = 0
    failures = 0
    # bitwise vs independent tuple simulation
    bit_rows = [x0_int]
    xb = x0_int
    for _ in range(steps):
        xb = core.ring_step_int(xb, rule, n)
        bit_rows.append(xb)
    tuple_rows = core.tuple_ring_sim(
        [(x0_int >> i) & 1 for i in range(n)], rule, steps
    )
    for t in range(steps + 1):
        checks += 1
        if _to_int_row(tuple_rows[t]) != bit_rows[t]:
            failures += 1
    # canonical cycle match from the independent tuple trajectory
    shapes = []
    for t in range(q):
        d_int = _to_int_row(tuple_rows[t]) ^ b_rows_int[t]
        pos = core.support_positions(d_int)
        if not pos:
            shapes.append(None)
        else:
            arc = core.minimal_arc(pos, n)
            assert arc is not None
            shapes.append(tuple(v - arc[1] for v in arc[2]))
    cyc = _cycle_shapes(sp)
    ok = any(
        all(shapes[t] == cyc[(t + k) % q] for t in range(q))
        for k in range(q)
    )
    checks += 1
    if not ok:
        failures += 1
    return {
        "checks": checks,
        "failures": failures,
        "ring_width": n,
        "steps": steps,
    }


def event_pair_holdout(
    rule: int,
    bg: Dict[str, object],
    sp_a: Dict[str, object],
    sp_b: Dict[str, object],
    table_row: Dict[str, object],
    caps: Dict[str, object],
) -> Dict[str, object]:
    """Direct tuple simulation of a holdout pair geometry vs table outcome.

    The holdout changes the separation (``+2p``) and ring width; the table
    row's resolved outcome supplies the event-driven prediction:

    * ``free_passthrough`` -> superposition identity holds for all checked t.
    * ``annihilation`` -> superposition fails at some t and the final defect
      set at the holdout horizon is empty.
    """

    word = str(bg["word"])
    p = int(bg["p"])
    s = int(bg["s"])
    horizon = min(int(caps["collision_horizon"]), 32)
    n = p * ((128 + p - 1) // p)
    b_rows_int = core.background_rows_int(word, p, s, n, horizon)
    sep = p * ((int(caps["collision_separation"]) + 2 * p + p - 1) // p)
    center = n // 2
    pos_a = center - sep // 2
    pos_b = pos_a + sep
    mask_a, _aa = core.instantiate_patch(
        [int(v) for v in sp_a["patch0"]], int(sp_a["residue0"]), pos_a, p, n
    )
    mask_b, _ab = core.instantiate_patch(
        [int(v) for v in sp_b["patch0"]], int(sp_b["residue0"]), pos_b, p, n
    )
    b0 = b_rows_int[0]
    xa = b0 ^ mask_a
    xb = b0 ^ mask_b
    xp = b0 ^ mask_a ^ mask_b

    def sim_tuple(x0: int) -> List[int]:
        row = [(x0 >> i) & 1 for i in range(n)]
        out = [row]
        for _ in range(horizon):
            out.append(core.tuple_ring_step(out[-1], rule))
        return [_to_int_row(r) for r in out]

    ta = sim_tuple(xa)
    tb = sim_tuple(xb)
    tp = sim_tuple(xp)
    status = str(table_row["status"])
    checks = 0
    failures = 1 if (mask_a & mask_b) else 0
    first_violation = None
    for t in range(horizon + 1):
        checks += 1
        if tp[t] != (ta[t] ^ tb[t] ^ b_rows_int[t]) and first_violation is None:
            first_violation = t
    if status == "free_passthrough":
        checks += 1
        if first_violation is not None:
            failures += 1
    elif status == "annihilation":
        checks += 2
        if first_violation is None:
            failures += 1
        final_defect = tp[-1] ^ b_rows_int[-1]
        if final_defect != 0:
            failures += 1
    elif status == "emergent_resolved":
        checks += 2
        if first_violation is None:
            failures += 1
        final_defect = tp[-1] ^ b_rows_int[-1]
        final_comps = cluster_components(
            final_defect, n, int(caps["component_gap"])
        )
        expected_components = len(
            [o for o in table_row.get("outgoing", []) if o.get("species")]
        )
        if len(final_comps) != expected_components:
            failures += 1
    return {
        "checks": checks,
        "failures": failures,
        "ring_width": n,
        "separation": sep,
        "horizon": horizon,
        "interaction_time": first_violation,
        "predicted_status": status,
    }


def rule90_light_cone_control() -> Dict[str, object]:
    """Exact failure control: Rule-90 single-seed light cone grows past caps."""

    rule = 90
    n = 64
    horizon = 15
    seed_cell = 32
    x = 1 << seed_cell
    spans = []
    bit_rows = [x]
    for _ in range(horizon):
        x = core.ring_step_int(x, rule, n)
        bit_rows.append(x)
    for row in bit_rows:
        pos = core.support_positions(row ^ core.word_to_int("0"))
        if not pos:
            spans.append(0)
        else:
            arc = core.minimal_arc(pos, n)
            assert arc is not None
            spans.append(arc[0])
    tuple_rows = core.tuple_ring_sim([1 if i == seed_cell else 0 for i in range(n)], rule, horizon)
    tuple_matches = all(
        _to_int_row(tuple_rows[t]) == bit_rows[t] for t in range(horizon + 1)
    )
    cap = int(core.CAPS["span_max"])
    first_exceeds = None
    for t, span in enumerate(spans):
        if span > cap:
            first_exceeds = t
            break
    return {
        "rule": rule,
        "ring_width": n,
        "horizon": horizon,
        "seed_cell": seed_cell,
        "span_sequence": spans,
        "span_cap": cap,
        "first_span_exceeds_cap_time": first_exceeds,
        "tuple_simulation_matches": tuple_matches,
        "certificate_accepted": False,
    }


def _strip_for_json(obj):
    if isinstance(obj, dict):
        return {k: _strip_for_json(v) for k, v in obj.items() if k != "transitions"}
    if isinstance(obj, (list, tuple)):
        return [_strip_for_json(v) for v in obj]
    return obj


def collect() -> Dict[str, object]:
    """Run the full declared panel benchmark and held-out controls."""

    caps = dict(core.CAPS)
    panel_results = [run_rule(rule, caps) for rule in core.PANEL]
    by_rule = {int(r["rule"]): r for r in panel_results}

    # failure/aliasing variants
    verdict_target = 110
    caps_reduced_horizon = dict(caps)
    caps_reduced_horizon["collision_horizon"] = 16
    reduced_horizon_result = run_rule(verdict_target, caps_reduced_horizon)
    caps_reduced_q = dict(caps)
    caps_reduced_q["q_max"] = 2
    reduced_q_result = run_rule(verdict_target, caps_reduced_q)
    cap_verdict_change = {
        "rule": verdict_target,
        "full_caps": {
            "collision_horizon": caps["collision_horizon"],
            "collision_status": by_rule[verdict_target]["closure"]["status"],
            "species_total": by_rule[verdict_target]["closure"]["species_total"],
            "unresolved_total_final": by_rule[verdict_target]["closure"]["unresolved_total_final"],
        },
        "reduced_collision_horizon_caps": {
            "collision_horizon": 16,
            "collision_status": reduced_horizon_result["closure"]["status"],
            "species_total": reduced_horizon_result["closure"]["species_total"],
            "unresolved_total_final": reduced_horizon_result["closure"]["unresolved_total_final"],
        },
        "reduced_q_max_caps": {
            "q_max": 2,
            "collision_status": reduced_q_result["closure"]["status"],
            "species_total": reduced_q_result["closure"]["species_total"],
            "unresolved_total_final": reduced_q_result["closure"]["unresolved_total_final"],
        },
        "status_changed": by_rule[verdict_target]["closure"]["status"]
        != reduced_horizon_result["closure"]["status"],
    }

    vacuous_rules = sorted(
        int(r["rule"])
        for r in panel_results
        if r["closure"]["status"] == "vacuous"
    )
    r90 = rule90_light_cone_control()
    failure_cases = {
        "cap_verdict_change": cap_verdict_change,
        "no_particle_rules": vacuous_rules,
        "rule90_light_cone": r90,
        "width_growth_observed": any(
            int(r["closure"]["width_growth_events"]) > 0 for r in panel_results
        ),
        "unresolved_growth_observed": any(
            bool(r["closure"]["unresolved_growth"]) for r in panel_results
        ),
        "rule_reflection_symmetry": {
            str(rule): core.rule_reflection_symmetric(rule) for rule in core.PANEL
        },
        "canonicalization_includes_reflection": False,
        "dedup_events_by_rule": {
            str(r["rule"]): int(r["closure"]["dedup_events"]) for r in panel_results
        },
        "patch_consistency_failures_total": sum(
            int(r["initial_discovery"]["patch_consistency_failures"])
            for r in panel_results
        ),
    }

    def total(key: str) -> int:
        return sum(int(r["closure"][key]) for r in panel_results)

    counts = {
        "rules_total": len(panel_results),
        "rules_with_species": sum(
            1 for r in panel_results if r["closure"]["species_total"] > 0
        ),
        "vacuous_rules_total": len(vacuous_rules),
        "species_unique_total": sum(
            int(r["initial_discovery"]["species_discovered"]) for r in panel_results
        ),
        "species_selected_total": sum(
            int(r["initial_discovery"]["species_selected"]) for r in panel_results
        ),
        "seeds_tested_total": sum(
            int(r["initial_discovery"]["seeds_tested"]) for r in panel_results
        ),
        "seeds_accepted_total": sum(
            int(r["initial_discovery"]["seeds_accepted"]) for r in panel_results
        ),
        "primary_seeds_tested_total": sum(
            int(r["initial_discovery"]["primary_seeds_tested"]) for r in panel_results
        ),
        "primary_seeds_accepted_total": sum(
            int(r["initial_discovery"]["primary_seeds_accepted"]) for r in panel_results
        ),
        "other_background_seeds_accepted_total": sum(
            int(r["initial_discovery"]["other_background_seeds_accepted"])
            for r in panel_results
        ),
        "primary_discovery_dedup_events_total": sum(
            int(r["initial_discovery"]["discovery_dedup_events"])
            for r in panel_results
        ),
        "rounds_total": sum(int(r["closure"]["rounds_executed"]) for r in panel_results),
        "collision_probes_total": sum(
            int(r["costs"]["collision_probe"]["probes_total"]) for r in panel_results
        ),
        "collision_checks_total": sum(
            int(r["costs"]["collision_probe"]["checks_total"]) for r in panel_results
        ),
        "collision_detected_total": sum(
            int(r["costs"]["collision_probe"]["detected_total"]) for r in panel_results
        ),
        "transducers_built_total": sum(
            int(r["costs"]["transducer"]["built_total"]) for r in panel_results
        ),
        "transducers_skipped_total": sum(
            int(r["costs"]["transducer"]["skipped_total"]) for r in panel_results
        ),
        "canonicalization_checks_total": sum(
            int(r["heldout_canonicalization"]["checks"]) for r in panel_results
        ),
        "canonicalization_failures_total": sum(
            int(r["heldout_canonicalization"]["failures"]) for r in panel_results
        ),
        "transducer_holdout_checks_total": sum(
            int(r["transducer_holdout"]["checks"]) for r in panel_results
        ),
        "transducer_holdout_failures_total": sum(
            int(r["transducer_holdout"]["failures"]) for r in panel_results
        ),
        "event_driven_checks_total": sum(
            int(r["event_driven_holdout"]["checks"]) for r in panel_results
        ),
        "event_driven_failures_total": sum(
            int(r["event_driven_holdout"]["failures"]) for r in panel_results
        ),
        "background_census_minimal_words_total": sum(
            int(r["background_census"]["minimal_words_tested"]) for r in panel_results
        ),
        "background_census_candidate_orbits_total": sum(
            int(r["background_census"]["candidate_orbits"]) for r in panel_results
        ),
        "background_census_phase_checks_total": sum(
            int(r["background_census"]["phase_checks"]) for r in panel_results
        ),
        "background_census_failures_total": sum(
            int(r["background_census"]["failures"]) for r in panel_results
        ),
        "closure_status_counts": {
            s: sum(
                1 for r in panel_results if r["closure"]["status"] == s
            )
            for s in sorted({str(r["closure"]["status"]) for r in panel_results})
        },
        "width_growth_events_total": total("width_growth_events"),
        "unresolved_growth_rules_total": sum(
            1 for r in panel_results if r["closure"]["unresolved_growth"]
        ),
    }

    results = {
        "lane": "round12_bench",
        "round": 12,
        "evidence_type": "exact finite Boolean/integer/rational bounded enumeration; no floating point",
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i; cell 0 leftmost; neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i] = w[(i-s) mod n]; pattern moves right for s>0",
            "background": "pure-shift minimal-period word with F_R(w)=shift_s(w); temporal period L=p/gcd(p,s); B_t=shift_{s*t}(B_0)",
            "defect": "D_t = X_t XOR B_t; comoving E_t = shift_{-s*t}(D_t)",
            "species_equivalence": "temporal phase rotation of the comoving phase cycle and spatial translation by multiples of the background period p (reflection excluded for all rules)",
            "collision_superposition": "X_probe(t) = X_A(t) XOR X_B(t) XOR B_t on a ring, aligned background phase residues",
            "closure_strong": "fixed point reached and every declared pair resolved (no unresolved/foreign outcomes)",
            "closure_weak": "fixed point reached with unresolved outcomes remaining",
            "closure_hierarchy_bounded": "new canonical species still appear at the declared max_rounds cap",
            "closure_non_closure_bounded": "foreign outcome or species cap escape within declared caps",
            "closure_vacuous": "no persistent localized species discovered under declared caps",
            "conservation": "exact rational nullspace of resolved reaction stoichiometry",
        },
        "caps": caps,
        "panel_results": panel_results,
        "failure_cases_and_controls": failure_cases,
        "counts": counts,
    }
    return _strip_for_json(results)


def results_sha256(results: Dict[str, object]) -> str:
    import json

    data = json.dumps(results, indent=2, sort_keys=True) + "\n"
    return hashlib.sha256(data.encode()).hexdigest()
