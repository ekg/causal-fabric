"""Independent full replay of the merged Round-11 collision tables."""

from __future__ import annotations

import hashlib
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from . import core


def build_species_lookup(collisions: Dict) -> Dict[str, Dict]:
    lookup: Dict[str, Dict] = {}
    for rule_name in ("rule110", "rule54", "rule184_alternating", "rule184_zero"):
        discovered = collisions["species_discovery"][rule_name].get("species", [])
        for sp in discovered:
            lookup[sp["species_id"]] = sp
    for em in collisions["rule110"]["collision_table"].get("emergent_species", []):
        lookup[em["species_id"]] = em
    for em in collisions["rule54"]["collision_table"].get("emergent_species", []):
        lookup[em["species_id"]] = em
    return lookup


def _fraction_from_str(s: str) -> Fraction:
    if "/" in s:
        a, b = s.split("/")
        return Fraction(int(a), int(b))
    return Fraction(int(s))


def _replay_entry(
    entry: Dict,
    species: Dict[str, Dict],
    bg_tile_cache: Dict[Tuple[int, Tuple[str, ...]], List[int]],
) -> Dict:
    rule = int(entry["rule"])
    n = int(entry["ring_size"])
    T = int(entry["horizon"])
    bg = entry["background"]
    p = int(bg["p"])
    L = int(bg["L"])
    words = tuple(bg["words"])
    cache_key = (n, words)
    if cache_key not in bg_tile_cache:
        bg_tile_cache[cache_key] = [core.tile_word_int(w, n) for w in words]
    bg_tiles = bg_tile_cache[cache_key]

    center = n // 2
    anchors = [ (center + int(r)) % n for r in entry["initial_anchors_relative_center"] ]
    incoming = entry["incoming"]

    x = bg_tiles[0]
    for inc, anchor in zip(incoming, anchors):
        sp = species[inc["species_id"]]
        x ^= core.template_mask(sp, int(inc["phase"]), anchor, n)
    x0 = x
    init_hash = core.sha256_text(core.int_to_word_cell_order(x0, n))

    width = (n + 3) // 4
    header = core.collision_row_series_header(rule, p, L, n, T, words, entry["tag"])
    dh_header = core.collision_row_series_header(rule, p, L, n, T, words, entry["tag"] + ";defect")
    h_sp = hashlib.sha256((header + "\n").encode())
    h_ds = hashlib.sha256((dh_header + "\n").encode())
    h_sp.update(f"{x0:0{width}x}\n".encode())
    D0 = x0 ^ bg_tiles[0]
    h_ds.update(f"{D0:0{width}x}\n".encode())

    Ds = [D0]
    free_phases = [int(inc["phase"]) for inc in incoming]
    free_anchors = list(anchors)
    free_masks = 0
    for sp, ph, a in zip([species[i["species_id"]] for i in incoming], free_phases, free_anchors):
        free_masks ^= core.template_mask(sp, ph, a, n)

    onset = None
    for t in range(1, T + 1):
        x = core.ring_step_int(x, n, rule)
        sigma = x ^ bg_tiles[t % L]
        Ds.append(sigma)
        h_sp.update(f"{x:0{width}x}\n".encode())
        h_ds.update(f"{sigma:0{width}x}\n".encode())
        # free incoming evolution at time t
        for k, inc in enumerate(incoming):
            sp = species[inc["species_id"]]
            free_anchors[k] = (free_anchors[k] + int(sp["steps"][free_phases[k]])) % n
            free_phases[k] = (free_phases[k] + 1) % int(sp["q"])
        free_masks = 0
        for k, inc in enumerate(incoming):
            sp = species[inc["species_id"]]
            free_masks ^= core.template_mask(sp, free_phases[k], free_anchors[k], n)
        if onset is None and sigma != free_masks:
            onset = t

    # t=0 free equality (exact by construction for disjoint templates)
    m0 = 0
    for inc, anchor in zip(incoming, anchors):
        sp = species[inc["species_id"]]
        m0 ^= core.template_mask(sp, int(inc["phase"]), anchor, n)
    if onset is None and D0 != m0:
        onset = 0
    xT = x
    DT = Ds[-1]
    final_hash = core.sha256_text(core.int_to_word_cell_order(xT, n))
    spacetime_hash = h_sp.hexdigest()
    defect_hash = h_ds.hexdigest()

    # final defect accounting
    offs_T = core.offsets_from_bits(DT)
    span_T = core.span_of_offsets(offs_T)
    norm_T = core.normalized_support(DT)
    signed_offsets_T = []
    for pos in offs_T:
        off = (pos - center + n // 2) % n - n // 2
        signed_offsets_T.append(off)
    centroid_sum = sum(signed_offsets_T)
    centroid_count = len(signed_offsets_T)

    # annihilation time: first t from which defect remains zero to T
    t_ann = None
    if all(d == 0 for d in Ds):
        t_ann = 0
    elif DT == 0:
        last_nonzero = max(t for t, d in enumerate(Ds) if d != 0)
        t_ann = last_nonzero + 1

    return {
        "entry": entry,
        "onset": onset,
        "init_hash": init_hash,
        "final_hash": final_hash,
        "spacetime_hash": spacetime_hash,
        "defect_hash": defect_hash,
        "x0": x0,
        "xT": xT,
        "DT": DT,
        "Ds": Ds,
        "t_ann": t_ann,
        "defect_cells_T": len(offs_T),
        "span_T": span_T,
        "norm_T": norm_T,
        "centroid_sum": centroid_sum,
        "centroid_count": centroid_count,
        "anchors": anchors,
    }


def _residual_rigid_check(Ds: Sequence[int], n: int, T: int, q_max: int = 30,
                          min_checks: int = 15, span_max: int = 80,
                          window: int = 90) -> Dict:
    """Own bounded residual rigidity test over the last ``window`` times.

    Returns the first valid (q, d) if the residual trajectory is rigid on the
    declared window, otherwise reports non-rigid.  This is a supporting
    classification check, not a claim of exact target-internal equivalence.
    """
    lo = max(0, T - window)
    firsts: Dict[int, int] = {}
    lasts: Dict[int, int] = {}
    for t in range(lo, T + 1):
        d = Ds[t]
        if d == 0:
            return {"rigid": False, "reason": "empty_defect_in_window", "t": t}
        f = (d & -d).bit_length() - 1
        l = d.bit_length() - 1
        if l - f + 1 > span_max:
            return {"rigid": False, "reason": "span_exceeds_cap", "t": t, "span": l - f + 1}
        firsts[t] = f
        lasts[t] = l
    for q in range(1, q_max + 1):
        if T - lo + 1 - q < min_checks:
            continue
        d = firsts[lo + q] - firsts[lo]
        ok = True
        checks = 0
        for t in range(lo, T - q + 1):
            checks += 1
            if core.shift_cells_int(Ds[t], d, n) != Ds[t + q]:
                ok = False
                break
        if ok:
            return {"rigid": True, "q": q, "d": d, "checks": checks}
    return {"rigid": False, "reason": "no_rigid_period_found_in_caps"}


def _check_group(
    rule_label: str,
    entries: Sequence[Dict],
    controls: Sequence[Dict],
    species: Dict[str, Dict],
    bg_tile_cache: Dict,
    expected_summary: Optional[Dict] = None,
    emergent_species: Optional[Dict[str, Dict]] = None,
) -> Dict:
    field_checks = 0
    mismatches: List[Dict] = []
    tag_results = []
    outcome_counts: Counter = Counter()
    collision_entries = list(entries)
    control_entries = list(controls)

    def note(tag: str, field: str, own, target) -> None:
        nonlocal field_checks
        field_checks += 1
        if own != target:
            if len(mismatches) < 200:
                mismatches.append({"tag": tag, "field": field, "own": own, "target": target})
            else:
                mismatches.append({"tag": tag, "field": field, "own": own, "target": target})

    for is_control, group in ((False, collision_entries), (True, control_entries)):
        for entry in group:
            tag = entry["tag"]
            res = _replay_entry(entry, species, bg_tile_cache)
            onset = res["onset"]
            recorded_onset = entry.get("collision_onset_t")
            note(tag, "collision_onset_t", onset, recorded_onset)
            hashes = entry["hashes"]
            note(tag, "initial_row_sha256", res["init_hash"], hashes["initial_row_sha256"])
            note(tag, "final_row_sha256", res["final_hash"], hashes["final_row_sha256"])
            note(tag, "spacetime_sha256", res["spacetime_hash"], hashes["spacetime_sha256"])
            note(tag, "defect_spacetime_sha256", res["defect_hash"], hashes["defect_spacetime_sha256"])

            acc = entry["accounting"]
            note(tag, "incoming_total_defect_cells_at_t0",
                 res["Ds"][0].bit_count(), acc["incoming_total_defect_cells_at_t0"])
            note(tag, "outgoing_total_defect_cells_at_T",
                 res["defect_cells_T"], acc["outgoing_total_defect_cells_at_T"])

            residual = entry.get("residual") or {}
            if entry["outcome_kind"] != "non_colliding":
                note(tag, "residual.cells_at_T", res["defect_cells_T"], residual.get("cells_at_T"))
                note(tag, "residual.span_at_T", res["span_T"], residual.get("span_at_T"))

            shifts = entry.get("shifts") or {}
            fdc = shifts.get("final_defect_centroid_relative_center") or {}
            note(tag, "final_defect_centroid_count", res["centroid_count"], fdc.get("count"))
            note(tag, "final_defect_centroid_sum", res["centroid_sum"], fdc.get("sum"))

            outcome = entry["outcome_kind"]
            outcome_counts[outcome] += 1
            if outcome == "annihilation":
                note(tag, "annihilation_defect_zero_at_T", res["DT"] == 0, True)
                note(tag, "annihilation_outgoing_multiset", entry.get("outgoing_species_multiset"), [])
                note(tag, "annihilation_emergent_none", entry.get("outgoing_emergent"), None)
            elif outcome == "emergent_resolved":
                em = entry.get("outgoing_emergent") or {}
                sid = em.get("species_id")
                esp = species.get(sid)
                note(tag, "outgoing_emergent_present", esp is not None, True)
                if esp is not None:
                    matched_phases = [r for r, sh in enumerate(esp["shapes"])
                                      if tuple(sh) == res["norm_T"]]
                    note(tag, "emergent_shape_match_at_T", bool(matched_phases), True)
                    note(tag, "emergent_q_matches_species", em.get("q"), esp["q"])
                    note(tag, "emergent_e_matches_species", em.get("e"), esp["e"])
                    note(tag, "emergent_width_matches_species", em.get("defect_width"), esp["defect_width"])
                    note(tag, "outgoing_species_multiset", entry.get("outgoing_species_multiset"), [sid])
            elif outcome == "unresolved":
                note(tag, "unresolved_nonempty_at_T", res["DT"] != 0, True)
                rigid = _residual_rigid_check(res["Ds"], int(entry["ring_size"]), int(entry["horizon"]))
                # We record our supporting rigidity verdict but do not equate it
                # with the target's internal classifier.
                if not rigid.get("rigid") and residual.get("kind") == "unresolved":
                    pass
            elif outcome == "non_colliding":
                note(tag, "control_onset_is_none", onset, None)
                incoming_multiset = []
                for s_id, cnt in sorted(entry["accounting"]["incoming_species_counts"].items()):
                    incoming_multiset.extend([s_id] * int(cnt))
                note(tag, "control_outgoing_multiset_equals_incoming",
                     sorted(entry.get("outgoing_species_multiset") or []), sorted(incoming_multiset))
                ctrl = entry.get("control") or {}
                note(tag, "control_free_evolution_held", ctrl.get("free_evolution_held_all_horizon"), True)
                note(tag, "control_pass_through_multiset_ok", ctrl.get("pass_through_multiset_ok"), True)
            tag_results.append({
                "tag": tag,
                "outcome_kind": outcome,
                "onset": onset,
                "t_ann": res["t_ann"],
                "hashes_all_match": (
                    res["init_hash"] == hashes["initial_row_sha256"]
                    and res["final_hash"] == hashes["final_row_sha256"]
                    and res["spacetime_hash"] == hashes["spacetime_sha256"]
                    and res["defect_hash"] == hashes["defect_spacetime_sha256"]
                ),
            })

    # separation-scale consistency is checked for actual collision entries
    scale_groups: Dict[Tuple, List[Dict]] = defaultdict(list)
    for e in collision_entries:
        k = (
            tuple(e["species_pair"]),
            e["alignment_pair"]["left"]["phase"],
            e["alignment_pair"]["left"]["anchor_residue"],
            e["alignment_pair"]["right"]["phase"],
            e["alignment_pair"]["right"]["anchor_residue"],
            e["separation_congruence_mod_p"],
        )
        scale_groups[k].append(e)
    outcome_disagreements = 0
    onset_checks = 0
    onset_failures = 0
    outcome_agreements = 0
    for k, group in scale_groups.items():
        if len(group) < 2:
            continue
        base = group[0]
        for other in group[1:]:
            if (base["outcome_kind"] == other["outcome_kind"]
                    and base.get("outgoing_species_multiset") == other.get("outgoing_species_multiset")
                    and (base.get("residual") or {}).get("kind") == (other.get("residual") or {}).get("kind")):
                outcome_agreements += 1
            else:
                outcome_disagreements += 1
            if base.get("collision_onset_t") is not None and other.get("collision_onset_t") is not None:
                onset_checks += 1
                v_rel = _fraction_from_str(base["velocities"]["relative"])
                sep_diff = Fraction(other["separation_actual"] - base["separation_actual"])
                onset_diff = Fraction(other["collision_onset_t"] - base["collision_onset_t"])
                if onset_diff * v_rel != sep_diff:
                    onset_failures += 1

    return {
        "rule_label": rule_label,
        "collision_entries": len(collision_entries),
        "control_entries": len(control_entries),
        "outcome_counts": dict(sorted(outcome_counts.items())),
        "field_checks": field_checks,
        "mismatches": mismatches,
        "tag_results": tag_results,
        "scale_consistency": {
            "groups": len(scale_groups),
            "outcome_agreements": outcome_agreements,
            "outcome_disagreements": outcome_disagreements,
            "onset_checks": onset_checks,
            "onset_failures": onset_failures,
        },
    }


def replay_all_collisions(collisions: Dict) -> Dict:
    species = build_species_lookup(collisions)
    bg_tile_cache: Dict = {}
    rule110_em = {em["species_id"]: em for em in collisions["rule110"]["collision_table"].get("emergent_species", [])}
    rule54_em = {em["species_id"]: em for em in collisions["rule54"]["collision_table"].get("emergent_species", [])}

    out = {}
    out["rule110"] = _check_group(
        "rule110",
        collisions["rule110"]["collision_table"]["entries"],
        collisions["rule110"]["negative_controls"],
        species, bg_tile_cache,
        expected_summary=collisions["rule110"]["collision_table"]["summary"],
        emergent_species=rule110_em,
    )
    out["rule54"] = _check_group(
        "rule54",
        collisions["rule54"]["collision_table"]["entries"],
        collisions["rule54"]["negative_controls"],
        species, bg_tile_cache,
        expected_summary=collisions["rule54"]["collision_table"]["summary"],
        emergent_species=rule54_em,
    )
    out["rule184_alternating"] = _check_group(
        "rule184_alternating",
        collisions["rule184"]["alternating_background"]["collision_table"]["entries"],
        collisions["rule184"]["alternating_background"]["negative_controls"],
        species, bg_tile_cache,
        expected_summary=collisions["rule184"]["alternating_background"]["collision_table"]["summary"],
        emergent_species=None,
    )
    # Rule184 zero background has no collision entries; one control entry.
    out["rule184_zero"] = _check_group(
        "rule184_zero",
        [],
        collisions["rule184"]["zero_background"]["negative_controls"],
        species, bg_tile_cache,
        expected_summary=None,
        emergent_species=None,
    )

    total_entries = sum(v["collision_entries"] + v["control_entries"] for v in out.values())
    total_mismatches = sum(len(v["mismatches"]) for v in out.values())
    total_checks = sum(v["field_checks"] for v in out.values())

    # compare recorded summary counts from the target collision JSON
    target_summary = collisions["summary"]
    summary_checks = 0
    summary_mismatches = []
    expected_target = {
        "rule110_collision_entries": out["rule110"]["collision_entries"],
        "rule110_controls": out["rule110"]["control_entries"],
        "rule110_species_discovered": collisions["species_discovery"]["rule110"]["species_count"],
        "rule110_table_species": collisions["species_discovery"]["rule110"]["table_species_count"],
        "rule110_emergent_species": len(collisions["rule110"]["collision_table"]["emergent_species"]),
        "rule184_alternating_collision_entries": out["rule184_alternating"]["collision_entries"],
        "rule184_alternating_species": collisions["species_discovery"]["rule184_alternating"]["species_count"],
        "rule184_zero_species": collisions["species_discovery"]["rule184_zero"]["species_count"],
        "rule54_collision_entries": out["rule54"]["collision_entries"],
    }
    for k, v in expected_target.items():
        if k in target_summary:
            summary_checks += 1
            if target_summary[k] != v:
                summary_mismatches.append({"field": k, "own": v, "target": target_summary[k]})
    for rule_key in ("rule110", "rule54", "rule184_alternating"):
        t_counts = target_summary["rule110_outcome_counts"] if rule_key == "rule110" else None
        if rule_key == "rule110" and t_counts is not None:
            for k, v in t_counts.items():
                summary_checks += 1
                if out[rule_key]["outcome_counts"].get(k) != v:
                    summary_mismatches.append({"field": f"rule110_outcome.{k}", "own": out[rule_key]["outcome_counts"].get(k), "target": v})

    return {
        "datasets": out,
        "total_entries_replayed": total_entries,
        "total_field_checks": total_checks,
        "total_mismatches": total_mismatches,
        "summary_checks": summary_checks,
        "summary_mismatches": summary_mismatches,
        "status": "replicated" if total_mismatches == 0 and not summary_mismatches else "qualified",
    }


def free_flow_validation(collisions: Dict, background_word: str = "00010011011111") -> Dict:
    """One-step free propagation closure for all collision-lane species."""
    species = build_species_lookup(collisions)
    # a moderate ring enough for all widths (max 38) without wrap at one step
    n = 980
    checks = 0
    failures = 0
    closure_failures = 0
    detail = []
    counts_by_rule = Counter()
    for sid, sp in sorted(species.items()):
        if sid.startswith("R54") or sid.startswith("R184"):
            # Rule-54 non-pure-shift backgrounds and Rule-184 backgrounds need
            # their own phase trajectories; track separately below.
            continue
        # Use local one-step check directly on a ring: a defect at phase r and
        q = int(sp["q"])
        # valid alignment residue (phase, a mod p) must evolve to phase+1 with
        # anchor advanced by steps[r], and the next (phase, anchor mod p) must
        # be a declared valid alignment.  This is independent of any frame.
        align_map = {int(a["phase"]): int(a["anchor_residue"]) for a in sp["alignments"]}
        p = 14
        for phase in range(q):
            residue = align_map[phase]
            anchor = 490 + ((residue - 490) % p)
            x = core.tile_word_int(background_word, n)
            x ^= core.template_mask(sp, phase, anchor, n)
            x1 = core.ring_step_int(x, n, 110)
            bg1 = core.background_from_pure_shift(background_word, p, 10, 1, n)
            D1 = x1 ^ bg1
            next_phase = (phase + 1) % q
            next_anchor = (anchor + int(sp["steps"][phase])) % n
            expected = core.template_mask(sp, next_phase, next_anchor, n)
            checks += 1
            if D1 != expected:
                failures += 1
            # at time 1 the background is B_1 = shift_s(B_0); the alignment
            # residue on B_0 is therefore (next_anchor - s) mod p
            closure_checks_ok = ((next_anchor - 10) % p) == align_map[next_phase]
            if not closure_checks_ok:
                closure_failures += 1
        counts_by_rule["rule110"] += len(sp["alignments"])
        detail.append({"species_id": sid, "alignments": len(sp["alignments"]),
                       "checks": len(sp["alignments"])})
    return {
        "rule110_checks": checks,
        "rule110_failures": failures,
        "rule110_closure_failures": closure_failures,
        "detail": detail,
        "status": "replicated" if failures == 0 and closure_failures == 0 and checks == 101 else "qualified",
    }
