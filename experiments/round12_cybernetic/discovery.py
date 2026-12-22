"""Exact species discovery, pair collision probes and the closure operator Phi.

This module is the lane-local implementation of the objects declared in
ROUND12_BRIEF.md Section 2: canonical species discovery on a declared
pure-shift background, a pair collision probe with exact outcome classes
(``free_passthrough``, ``annihilation``, ``emergent_resolved``, ``emergent_new``,
``unresolved``, ``foreign``), and the iterated closure operator ``Phi``.

Every search is bounded by the caps passed in (see ``core.CAPS``); no unbounded
or asymptotic statement is derived here.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import core

RESOLVED_STATUSES = (
    "free_passthrough",
    "annihilation",
    "emergent_resolved",
    "emergent_new",
)


def species_sort_key(sp: Dict[str, object]) -> Tuple[object, ...]:
    return (int(sp["q"]), int(sp["width"]), abs(int(sp["d"])), int(sp["d"]), str(sp["id"]))


def scan_species(
    rule: int, bg: Dict[str, object], caps: Dict[str, object]
) -> Tuple[Dict[str, Dict[str, object]], Dict[str, object]]:
    """Deterministic seed scan on one background over all background phases.

    Every seed word of length ``1..seed_len_max`` is XORed onto ``B_0`` at every
    placement residue ``0..p-1``; the trajectory is evolved for ``horizon``
    steps and tested for an exact rigid cycle with span ``<= span_max``.
    """

    word = str(bg["word"])
    p = int(bg["p"])
    s = int(bg["s"])
    n = p * ((int(caps["ring_width_min"]) + p - 1) // p)
    horizon = int(caps["horizon"])
    b_rows = core.background_rows(word, p, s, n, horizon)
    b0 = b_rows[0]
    centre = n // 2 + 1
    found: Dict[str, Dict[str, object]] = {}
    seeds_tested = 0
    seeds_accepted = 0
    patch_failures = 0
    for length in range(1, int(caps["seed_len_max"]) + 1):
        for bits in range(1, 1 << length):
            for phase in range(p):
                seeds_tested += 1
                x = b0 ^ (bits << (centre + phase - length // 2))
                d_rows = [x ^ b_rows[0]]
                for t in range(horizon):
                    x = core.ring_step(x, rule, n)
                    d_rows.append(x ^ b_rows[t + 1])
                cyc = core.find_rigid_cycle(
                    d_rows,
                    n,
                    int(caps["q_max"]),
                    int(caps["d_max"]),
                    int(caps["span_max"]),
                    int(caps["min_rigid_checks"]),
                    horizon,
                )
                if cyc is None:
                    continue
                t0, q, d = cyc
                sp = core.canonical_species(
                    d_rows, rule, bg, n, t0, q, d, int(caps["span_max"])
                )
                if sp is None:
                    continue
                seeds_accepted += 1
                sid = str(sp["id"])
                rec = found.get(sid)
                if rec is None:
                    rec = dict(sp)
                    rec["occurrences"] = 1
                    rec["first_hit"] = {
                        "seed_len": length,
                        "seed_bits_int": bits,
                        "phase": phase,
                        "t0": t0,
                    }
                    found[sid] = rec
                else:
                    rec["occurrences"] = int(rec["occurrences"]) + 1
                    if (
                        list(rec["patch0"]) != list(sp["patch0"])
                        or int(rec["residue0"]) != int(sp["residue0"])
                    ):
                        patch_failures += 1
    return found, {
        "ring_width": n,
        "seeds_tested": seeds_tested,
        "seeds_accepted": seeds_accepted,
        "species_unique": len(found),
        "patch_consistency_failures": patch_failures,
    }


def discover(rule: int, caps: Dict[str, object], background: Optional[str] = None) -> Dict[str, object]:
    """Background census, declared primary-background selection and discovery.

    The primary background maximizes ``(velocity_class_count, species_count,
    -p)`` over at most ``backgrounds_scan_max`` orbits in canonical
    ``(p, word)`` order, ties broken by smallest ``(p, word)``.  A rule with no
    species on any scanned background keeps the smallest orbit.  Passing
    ``background`` forces the declared primary background word (used for the
    representation-dependence witnesses).
    """

    census = core.census_backgrounds(rule, int(caps["p_max"]))
    candidates = list(census["candidates"])
    scanned = candidates[: int(caps["backgrounds_scan_max"])]
    rows = []
    total_seeds = 0
    total_accepted = 0
    total_pcf = 0
    best = None
    best_scan: Dict[str, object] = {}
    for bg in scanned:
        found, stats = scan_species(rule, bg, caps)
        total_seeds += int(stats["seeds_tested"])
        total_accepted += int(stats["seeds_accepted"])
        total_pcf += int(stats["patch_consistency_failures"])
        vclasses = sorted({(int(sp["q"]), int(sp["d"])) for sp in found.values()})
        score = (len(vclasses), len(found), -int(bg["p"]))
        rows.append(
            {
                "word": bg["word"],
                "p": bg["p"],
                "s": bg["s"],
                "signed_s": bg["signed_s"],
                "temporal_period": bg["temporal_period"],
                "kind": bg["kind"],
                "velocity_class_count": len(vclasses),
                "velocity_classes": [[q, d] for q, d in vclasses],
                "species_count": len(found),
                "seeds_tested": stats["seeds_tested"],
                "seeds_accepted": stats["seeds_accepted"],
                "patch_consistency_failures": stats["patch_consistency_failures"],
            }
        )
        tie = (int(bg["p"]), str(bg["word"]))
        if background is None and (best is None or score > best[0] or (score == best[0] and tie < best[1])):
            best = (score, tie, bg, found, stats)
            best_scan = {
                "seeds_tested": stats["seeds_tested"],
                "seeds_accepted": stats["seeds_accepted"],
                "species_unique": len(found),
                "occurrences_total": sum(int(v["occurrences"]) for v in found.values()),
                "patch_consistency_failures": stats["patch_consistency_failures"],
            }
    primary: Optional[Dict[str, object]] = None
    species: Dict[str, Dict[str, object]] = {}
    if background is not None:
        matches = [c for c in candidates if str(c["word"]) == background]
        if not matches:
            raise KeyError("background %r is not a declared pure-shift orbit" % background)
        primary = matches[0]
        species, stats = scan_species(rule, primary, caps)
        best_scan = {
            "seeds_tested": stats["seeds_tested"],
            "seeds_accepted": stats["seeds_accepted"],
            "species_unique": len(species),
            "occurrences_total": sum(int(v["occurrences"]) for v in species.values()),
            "patch_consistency_failures": stats["patch_consistency_failures"],
        }
    elif best is not None:
        _, _, primary, species, _ = best
    elif candidates:
        primary = candidates[0]
    return {
        "rule": rule,
        "background_census": {
            "p_max": census["p_max"],
            "minimal_words_tested": census["minimal_words_tested"],
            "candidate_orbits": census["candidate_orbits"],
            "phase_checks": census["phase_checks"],
            "failures": census["failures"],
            "backgrounds_scanned": len(scanned),
            "backgrounds_skipped": len(candidates) - len(scanned),
        },
        "background_scan": rows,
        "primary_background": primary,
        "species": species,
        "primary_scan": best_scan,
        "scan_totals": {
            "seeds_tested": total_seeds,
            "seeds_accepted": total_accepted,
            "other_background_seeds_accepted": total_accepted - int(best_scan.get("seeds_accepted", 0)),
            "patch_consistency_failures": total_pcf,
        },
    }


def isolated_trajectory(
    sp: Dict[str, object], rule: int, n: int, steps: int
) -> Dict[str, object]:
    """Exact isolated trajectory of a species instantiated on an ``n``-ring.

    Only the phase-0 patch is instantiated (declared placement, anchor residue
    ``residue0`` near ``n // 2``); normalized shapes and lab anchors are
    recorded for ``t = 0..steps``.
    """

    p = int(sp["p"])
    s = int(sp["s"])
    word = str(sp["bg"])
    b_rows = core.background_rows(word, p, s, n, steps)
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
            shapes.append(tuple(v - start for v in unwrapped))
            anchors.append(start)
        if t < steps:
            x = core.ring_step(x, rule, n)
    return {"shapes": shapes, "anchors": anchors}


def cluster_components(d_int: int, n: int, gap: int) -> List[List[int]]:
    """Clusters of defect cells separated by more than ``gap`` empty cells."""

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


def probe(
    rule: int,
    bg: Dict[str, object],
    placements: Sequence[Tuple[Dict[str, object], int]],
    species_list: Sequence[Dict[str, object]],
    precomp: Dict[str, Dict[str, object]],
    n: int,
    horizon: int,
    caps: Dict[str, object],
) -> Dict[str, object]:
    """Exact probe of a declared configuration of species placements.

    Each placement is ``(species, anchor)`` with
    ``anchor % p == species["residue0"]``.  The superposition identity
    ``X_probe(t) = B_t XOR XOR_i X_{i,t}`` is checked exactly for every
    ``t <= horizon``; the first violation is the interaction onset.  The tail
    outcome is classified from the last ``tail_len`` times:

    * 0 components -> ``annihilation``;
    * every component matched to exactly one known species (normalized shape
      and relative anchor drift) -> ``emergent_resolved``;
    * a single unmatched component with a certified rigid cycle -> either
      ``emergent_resolved`` (canonical match) or ``emergent_new``;
    * unmatched component within width cap but outside period/alignment caps ->
      ``foreign``;
    * otherwise -> ``unresolved`` (exact reason recorded).
    """

    word = str(bg["word"])
    p = int(bg["p"])
    s = int(bg["s"])
    b_rows = core.background_rows(word, p, s, n, horizon)
    b0 = b_rows[0]
    masks: List[int] = []
    anchors: List[int] = []
    for sp, anchor in placements:
        if int(anchor) % p != int(sp["residue0"]):
            raise ValueError("placement anchor residue does not match species residue0")
        mask = 0
        for off in sp["patch0"]:
            bit = (int(anchor) + int(off)) % n
            if (mask >> bit) & 1:
                return {
                    "status": "unresolved",
                    "reason": "self_overlap_patch",
                    "checks": 0,
                    "failures": 0,
                    "interaction_time": None,
                    "outgoing": [],
                    "new_species": [],
                    "anchors": [int(a) for a in anchors],
                }
            mask |= 1 << bit
        masks.append(mask)
        anchors.append(int(anchor))
    union = 0
    for m in masks:
        union |= m
    if sum(bin(m).count("1") for m in masks) != bin(union).count("1"):
        return {
            "status": "unresolved",
            "reason": "initial_patch_overlap",
            "checks": 0,
            "failures": 0,
            "interaction_time": None,
            "outgoing": [],
            "new_species": [],
            "anchors": anchors,
        }

    def sim(x0: int) -> List[int]:
        rows = [x0]
        x = x0
        for _ in range(horizon):
            x = core.ring_step(x, rule, n)
            rows.append(x)
        return rows

    parts = [sim(b0 ^ m) for m in masks]
    x_probe = sim(b0 ^ union)
    first_interaction: Optional[int] = None
    super_checks = 0
    for t in range(horizon + 1):
        super_checks += 1
        expected = b_rows[t]
        for pt in parts:
            expected ^= pt[t]
        if x_probe[t] != expected and first_interaction is None:
            first_interaction = t
    d_rows = [x_probe[t] ^ b_rows[t] for t in range(horizon + 1)]
    base = {
        "anchors": anchors,
        "ring_width": n,
        "horizon": horizon,
        "checks": super_checks,
        "failures": 0,
        "final_defect_count": len(core.support_positions(d_rows[-1])),
    }
    if first_interaction is None:
        return {
            **base,
            "status": "free_passthrough",
            "reason": None,
            "interaction_time": None,
            "outgoing": [],
            "new_species": [],
            "tail_component_counts": [],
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
            anchor = comp[0]
            shape = tuple(v - anchor for v in comp)
            if anchor < 8 or anchor + shape[-1] > n - 8:
                seam = True
            cs.append((anchor, shape))
        comp_table.append(cs)
    out = {
        **base,
        "interaction_time": first_interaction,
        "tail_component_counts": counts,
        "final_component_count": counts[-1],
    }
    if len(set(counts)) != 1:
        return {**out, "status": "unresolved", "reason": "varying_component_count",
                "outgoing": [], "new_species": []}
    k = counts[0]
    if k == 0:
        ann_time = None
        for t in range(first_interaction, horizon + 1):
            if d_rows[t] == 0:
                ann_time = t
                break
        return {**out, "status": "annihilation", "reason": None,
                "annihilation_time": ann_time, "outgoing": [], "new_species": []}
    if k > int(caps["max_outgoing_components"]):
        return {**out, "status": "unresolved", "reason": "too_many_components",
                "outgoing": [], "new_species": []}
    if seam:
        return {**out, "status": "unresolved", "reason": "seam_contact",
                "outgoing": [], "new_species": []}
    outgoing: List[Dict[str, object]] = []
    unknown = False
    ambiguous = False
    for j in range(k):
        seq = [(comp_table[i][j][0], comp_table[i][j][1]) for i in range(len(tail_times))]
        matches: List[Tuple[str, int]] = []
        for sp in species_list:
            pre = precomp[str(sp["id"])]
            shapes = pre["shapes"]
            anc = pre["anchors"]
            for phase in range(int(sp["q"])):
                ok = True
                for i in range(len(tail_times)):
                    if seq[i][1] != shapes[phase + i]:
                        ok = False
                        break
                    if seq[i][0] - seq[0][0] != anc[phase + i] - anc[phase]:
                        ok = False
                        break
                if ok:
                    matches.append((str(sp["id"]), phase))
        ids = sorted({m[0] for m in matches})
        if len(ids) == 1:
            outgoing.append(
                {
                    "species": ids[0],
                    "phases": sorted({m[1] for m in matches}),
                    "offset_from_first_anchor": seq[0][0] - anchors[0],
                    "offset_at_last_tail": comp_table[-1][j][0] - anchors[0],
                    "last_tail_time": tail_times[-1],
                }
            )
        elif not ids:
            unknown = True
            outgoing.append({"species": None, "phases": []})
        else:
            ambiguous = True
            outgoing.append({"species": None, "matches": ids})
    if ambiguous:
        return {**out, "status": "unresolved", "reason": "ambiguous_match",
                "outgoing": outgoing, "new_species": []}
    if not unknown:
        return {**out, "status": "emergent_resolved", "reason": None,
                "outgoing": outgoing, "new_species": []}
    if k == 1:
        sub = d_rows[first_interaction:]
        sub_steps = horizon - first_interaction
        cyc = core.find_rigid_cycle(
            sub, n, int(caps["q_max"]), int(caps["d_max"]),
            int(caps["span_max"]), int(caps["min_rigid_checks"]), sub_steps,
        )
        if cyc is not None:
            tt0, q, d = cyc
            sp_new = core.canonical_species(
                d_rows, rule, bg, n, first_interaction + tt0, q, d, int(caps["span_max"])
            )
            if sp_new is not None:
                known = {str(sp["id"]) for sp in species_list}
                if str(sp_new["id"]) in known:
                    return {**out, "status": "emergent_resolved",
                            "reason": "canonical_match_existing",
                            "outgoing": [{"species": str(sp_new["id"]), "phases": [],
                                          "offset_from_first_anchor":
                                              comp_table[0][0][0] - anchors[0],
                                          "offset_at_last_tail":
                                              comp_table[-1][0][0] - anchors[0],
                                          "last_tail_time": tail_times[-1]}],
                            "new_species": []}
                sp_new = dict(sp_new)
                sp_new["occurrences"] = 1
                sp_new["first_hit"] = {"t0": first_interaction + tt0}
                return {**out, "status": "emergent_new", "reason": None,
                        "outgoing": outgoing, "new_species": [sp_new]}
        comp_spans = [comp_table[i][0][1][-1] + 1 for i in range(len(tail_times)) if comp_table[i]]
        if comp_spans and max(comp_spans) <= int(caps["span_max"]):
            return {**out, "status": "foreign", "reason": "period_or_alignment_outside_caps",
                    "outgoing": outgoing, "new_species": []}
        if any(shape[-1] + 1 > int(caps["span_max"]) for _a, shape in comp_table[-1]):
            return {**out, "status": "foreign", "reason": "width_exceeds_span_cap",
                    "outgoing": outgoing, "new_species": []}
    return {**out, "status": "unresolved", "reason": "unmatched_outgoing",
            "outgoing": outgoing, "new_species": []}


def pair_probe(
    rule: int,
    bg: Dict[str, object],
    sp_a: Dict[str, object],
    sp_b: Dict[str, object],
    species_list: Sequence[Dict[str, object]],
    precomp: Dict[str, Dict[str, object]],
    caps: Dict[str, object],
    separation: Optional[int] = None,
    horizon: Optional[int] = None,
) -> Dict[str, object]:
    """Declared-separation pair probe used by the closure operator ``Phi``."""

    p = int(bg["p"])
    hz = int(caps["collision_horizon"]) if horizon is None else int(horizon)
    n = p * ((int(caps["collision_ring_width_min"]) + p - 1) // p)
    sep_raw = int(caps["collision_separation"]) if separation is None else int(separation)
    sep = p * ((sep_raw + p - 1) // p)
    centre = n // 2
    pos_a = centre - sep // 2
    mask_a, anchor_a = core.instantiate_patch(
        [int(v) for v in sp_a["patch0"]], int(sp_a["residue0"]), pos_a, p, n
    )
    mask_b, anchor_b = core.instantiate_patch(
        [int(v) for v in sp_b["patch0"]], int(sp_b["residue0"]), anchor_a + sep, p, n
    )
    row = probe(
        rule,
        bg,
        [(sp_a, anchor_a), (sp_b, anchor_b)],
        species_list,
        precomp,
        n,
        hz,
        caps,
    )
    return {
        **row,
        "species_a": sp_a["id"],
        "species_b": sp_b["id"],
        "separation": sep,
        "a_anchor": anchor_a,
        "b_anchor": anchor_b,
        "initial_patch_overlap": bool(mask_a & mask_b),
    }


def stoichiometry_row(row: Dict[str, object], order: Sequence[str]) -> Optional[List[int]]:
    status = str(row["status"])
    if status not in RESOLVED_STATUSES:
        return None
    index = {sid: i for i, sid in enumerate(order)}
    vec = [0] * len(order)
    for sid in (str(row["species_a"]), str(row["species_b"])):
        if sid in index:
            vec[index[sid]] -= 1
    if status == "free_passthrough":
        products = [str(row["species_a"]), str(row["species_b"])]
    elif status == "annihilation":
        products = []
    elif status == "emergent_resolved":
        products = [str(o["species"]) for o in row["outgoing"] if o.get("species")]
    else:  # emergent_new
        products = [str(sp["id"]) for sp in row["new_species"]]
    for sid in products:
        if sid in index:
            vec[index[sid]] += 1
    return vec


def conservation_basis(rows: Sequence[Dict[str, object]], species_ids: Sequence[str]) -> Dict[str, object]:
    """Exact rational nullspace of the resolved reaction stoichiometry matrix."""

    order = sorted(species_ids)
    matrix: List[List[int]] = []
    excluded = 0
    for row in rows:
        vec = stoichiometry_row(row, order)
        if vec is None:
            excluded += 1
        else:
            matrix.append(vec)
    out = core.rational_nullspace(matrix, len(order))
    out["species_order"] = order
    out["resolved_rows"] = len(matrix)
    out["excluded_rows"] = excluded
    return out


def closure_for_rule(
    rule: int, caps: Dict[str, object], background: Optional[str] = None
) -> Dict[str, object]:
    """Initial discovery plus iterated ``Phi`` for one rule under ``caps``.

    One ``Phi`` round probes all unordered pairs of the current species set at
    the declared separation, canonicalizes emergent products, adds genuinely new
    products as species (subject to ``max_species``), and recomputes the
    conservation nullspace.  Iteration stops at a round fixed point or at
    ``max_rounds``.
    """

    disc = discover(rule, caps, background=background)
    primary = disc["primary_background"]
    max_species = int(caps["max_species"])
    max_rounds = int(caps["max_rounds"])
    all_found: Dict[str, Dict[str, object]] = disc["species"]
    selected = sorted(all_found.values(), key=species_sort_key)[:max_species]
    dropped_initial = len(all_found) - len(selected)
    records: Dict[str, Dict[str, object]] = {}
    for sp in selected:
        rec = dict(sp)
        rec["first_round"] = 0
        rec["discovery_kind"] = "seed_scan"
        records[str(rec["id"])] = rec
    rounds: List[Dict[str, object]] = []
    current_ids = {str(sp["id"]) for sp in selected}
    fixed_point = False
    cap_hit = False
    dropped_new = 0
    new_per_round: List[int] = []
    unresolved_per_round: List[int] = []
    max_width_per_round: List[int] = []
    new_max_width_per_round: List[int] = []
    probes_total = 0
    checks_total = 0
    detected_total = 0
    if primary is None or not selected:
        return {
            "rule": rule,
            "discovery": disc,
            "primary_background": primary,
            "rounds": [],
            "species_records": [],
            "closure": {
                "status": "vacuous",
                "fixed_point_reached": True,
                "rounds_executed": 0,
                "species_total": 0,
                "final_species_ids": [],
                "new_species_per_round": [],
                "unresolved_per_round": [],
                "max_width_per_round": [],
                "new_species_max_width_per_round": [],
                "unresolved_total_final": 0,
                "foreign_total_final": 0,
                "species_dropped_by_cap": dropped_initial,
                "cap_hit": False,
                "dedup_events": 0,
            },
            "costs": {
                "probes_total": 0,
                "checks_total": 0,
                "detected_total": 0,
                "rounds_executed": 0,
            },
        }

    p = int(primary["p"])
    n_coll = p * ((int(caps["collision_ring_width_min"]) + p - 1) // p)
    dedup_events = 0
    for round_index in range(max_rounds):
        current = sorted((records[sid] for sid in current_ids), key=species_sort_key)
        precomp = {
            str(sp["id"]): isolated_trajectory(sp, rule, n_coll, int(caps["collision_horizon"]))
            for sp in current
        }
        rows: List[Dict[str, object]] = []
        counts: Dict[str, int] = {}
        new_candidates: Dict[str, Dict[str, object]] = {}
        r_probes = 0
        r_checks = 0
        r_detected = 0
        for i in range(len(current)):
            for j in range(i, len(current)):
                row = pair_probe(rule, primary, current[i], current[j], current, precomp, caps)
                rows.append(row)
                r_probes += 1
                r_checks += int(row["checks"])
                if row["interaction_time"] is not None:
                    r_detected += 1
                status = str(row["status"])
                counts[status] = counts.get(status, 0) + 1
                for sp_new in row.get("new_species", []):
                    sid = str(sp_new["id"])
                    if sid in current_ids or sid in new_candidates:
                        dedup_events += 1
                        continue
                    rec = dict(sp_new)
                    rec["first_round"] = round_index + 1
                    rec["discovery_kind"] = "collision"
                    rec["provenance"] = {
                        "round": round_index,
                        "species_a": current[i]["id"],
                        "species_b": current[j]["id"],
                    }
                    new_candidates[sid] = rec
        probes_total += r_probes
        checks_total += r_checks
        detected_total += r_detected
        new_sorted = sorted(new_candidates.values(), key=species_sort_key)
        accepted: List[Dict[str, object]] = []
        for rec in new_sorted:
            if len(current_ids) + len(accepted) < max_species:
                accepted.append(rec)
            else:
                dropped_new += 1
                cap_hit = True
        for rec in accepted:
            records[str(rec["id"])] = rec
        universe = sorted(current_ids | {str(rec["id"]) for rec in new_sorted})
        cons = conservation_basis(rows, universe)
        new_ids = [str(rec["id"]) for rec in accepted]
        rounds.append(
            {
                "round": round_index,
                "input_species_ids": sorted(current_ids),
                "new_species_ids": new_ids,
                "new_species_max_width": max(
                    (int(records[sid]["width"]) for sid in new_ids), default=0
                ),
                "collision_rows": rows,
                "collision_status_counts": dict(sorted(counts.items())),
                "conservation": cons,
                "costs": {
                    "probes": r_probes,
                    "checks": r_checks,
                    "detected": r_detected,
                    "species_count": len(current),
                    "new_species_count": len(new_ids),
                },
            }
        )
        new_per_round.append(len(new_ids))
        unresolved_per_round.append(int(counts.get("unresolved", 0)))
        max_width_per_round.append(max(int(sp["width"]) for sp in current) if current else 0)
        new_max_width_per_round.append(
            max((int(records[sid]["width"]) for sid in new_ids), default=0)
        )
        if not new_ids:
            fixed_point = True
            break
        current_ids |= set(new_ids)
        if cap_hit:
            break

    final_counts = rounds[-1]["collision_status_counts"] if rounds else {}
    unresolved_final = int(final_counts.get("unresolved", 0))
    foreign_final = int(final_counts.get("foreign", 0))
    if not rounds:
        status = "vacuous"
    elif foreign_final > 0 or cap_hit:
        status = "non_closure_bounded"
    elif fixed_point and unresolved_final == 0:
        status = "strong_closure"
    elif fixed_point:
        status = "weak_closure"
    else:
        status = "hierarchy_bounded"
    species_list = sorted(records.values(), key=species_sort_key)
    return {
        "rule": rule,
        "discovery": disc,
        "primary_background": primary,
        "rounds": rounds,
        "species_records": [
            {k: v for k, v in sp.items() if k != "canonical_key_json"} for sp in species_list
        ],
        "closure": {
            "status": status,
            "fixed_point_reached": fixed_point,
            "rounds_executed": len(rounds),
            "species_total": len(records),
            "final_species_ids": sorted(current_ids),
            "new_species_per_round": new_per_round,
            "unresolved_per_round": unresolved_per_round,
            "max_width_per_round": max_width_per_round,
            "new_species_max_width_per_round": new_max_width_per_round,
            "unresolved_total_final": unresolved_final,
            "foreign_total_final": foreign_final,
            "species_dropped_by_cap": dropped_initial + dropped_new,
            "cap_hit": cap_hit,
            "dedup_events": dedup_events,
        },
        "costs": {
            "probes_total": probes_total,
            "checks_total": checks_total,
            "detected_total": detected_total,
            "rounds_executed": len(rounds),
        },
    }


def rule_closure_sha256(result: Dict[str, object]) -> str:
    """Deterministic hash of a rule-closure record (collision rows included)."""

    payload = {
        "rule": result["rule"],
        "primary_background": result["primary_background"],
        "species_ids": [sp["id"] for sp in result["species_records"]],
        "rounds": [
            {
                "round": r["round"],
                "new_species_ids": r["new_species_ids"],
                "collision_status_counts": r["collision_status_counts"],
                "row_keys": [
                    [row["species_a"], row["species_b"], row["status"], row["interaction_time"]]
                    for row in r["collision_rows"]
                ],
            }
            for r in result["rounds"]
        ],
        "closure": result["closure"],
    }
    return core.sha256_json(payload)
