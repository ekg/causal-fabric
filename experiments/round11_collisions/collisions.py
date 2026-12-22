"""Exact pairwise collision experiments, outcome detection and tables.

This module implements the Round-11 lane A4 collision catalogue:

* pairwise placement of two discovered excitations on a declared periodic
  background ring, direct microscopic evolution, exact detection of the first
  interaction time (first deviation from the independent free trajectories),
* exact outgoing detection by template matching against the discovered species
  table plus a residual rigid-defect search (which can identify emergent
  species with a full canonical signature), and exact growth/unresolved
  reporting,
* collision-table construction keyed by species pair + internal phases +
  separation congruence modulo the background spatial period, with separation
  scale invariance checks and strict negative controls,
* exact collision tables for Rule 54 (ether ``0001`` solitons) and Rule 184
  (alternating-flow traffic particles), and a small Rule-184 single-car
  baseline on the zero background,
* bounded 3-body / sequence composability checks against pairwise table
  entries.

All arithmetic is exact integer/rational; rows are bit integers on finite
rings.  Finite caps are declared in ``COLLISION_CAPS`` and are recorded in
``data/results.json``; no exhaustive-of-all-Rule-110 statement is made.
"""

from __future__ import annotations

from fractions import Fraction
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from . import core

COLLISION_CAPS = {
    "table_species_q_max": 8,
    "table_species_width_max": 30,
    "ring_periods": 70,
    "horizon": 220,
    "initial_margin": 14,
    "separation_scales": [0, 1],
    "verification_margin": 14,
    "backward_verify_steps": 6,
    "residual_window": 90,
    "residual_q_max": 30,
    "residual_min_checks": 15,
    "residual_span_max": 80,
    "strict_control_horizon": 220,
    "composition_horizon": 300,
    "composition_ring_periods": 90,
}

ALIGNMENT_HORIZON = 40


def _lcm(a: int, b: int) -> int:
    from math import gcd

    return a * b // gcd(a, b)


def _counts(items: Iterable[str]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for it in items:
        out[it] = out.get(it, 0) + 1
    return dict(sorted(out.items()))


def template_mask(shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int) -> int:
    mask = 0
    for o in shapes[phase]:
        mask |= 1 << ((anchor + o) % n)
    return mask


def kinematics(steps: Sequence[int], q: int, phase: int, anchor: int, t: int) -> Tuple[int, int]:
    """Exact forward/backward phase and anchor kinematics."""
    if t >= 0:
        for _ in range(t):
            anchor += steps[phase]
            phase = (phase + 1) % q
    else:
        for _ in range(-t):
            phase = (phase - 1) % q
            anchor -= steps[phase]
    return phase, anchor


def velocity_string(sp: Dict) -> str:
    return sp["reduced_velocity"]["string"]


def velocity_fraction(sp: Dict) -> Fraction:
    return Fraction(sp["reduced_velocity"]["numerator"], sp["reduced_velocity"]["denominator"])


def _signed_relative(anchor: int, center: int, n: int) -> int:
    return ((anchor - center + n // 2) % n) - n // 2


def _stage_masks(shapes: Sequence[Sequence[int]], margin: int) -> List[Tuple[int, int]]:
    out = []
    for shape in shapes:
        maxo = max(shape)
        rel_tmpl = 0
        for o in shape:
            rel_tmpl |= 1 << (margin + o)
        rel_win = (1 << (maxo + 2 * margin + 1)) - 1
        out.append((rel_tmpl, rel_win))
    return out


class Matcher:
    """Precomputed template masks for fast exact outgoing matching."""

    def __init__(self, species_list: Sequence[Dict], n: int, margin: int):
        self.species_list = list(species_list)
        self.n = n
        self.margin = margin
        self.masks = {sp["species_id"]: _stage_masks(sp["shapes"], margin) for sp in self.species_list}

    def check(self, sp: Dict, phase: int, anchor: int, D: int, margin: int, n: int) -> Optional[int]:
        if margin == self.margin and n == self.n:
            rel_tmpl, rel_win = self.masks[sp["species_id"]][phase]
        else:
            shapes = [sp["shapes"][phase]]
            rel_tmpl, rel_win = _stage_masks(shapes, margin)[0]
        shift = (anchor - margin) % n
        tmpl = core.shift_int(rel_tmpl, shift, n)
        win = core.shift_int(rel_win, shift, n)
        if (D & win) != tmpl:
            return None
        return tmpl


def detect_outgoing(
    species_list: Sequence[Dict],
    D: Sequence[int],
    T: int,
    n: int,
    margin: int,
    verify_steps: int,
) -> Tuple[List[Dict], int]:
    """Exact template matching of known species at time ``T``.

    Candidate anchors are restricted to defect cells (each normalized species
    template starts at offset 0).  A match requires exact equality inside the
    template's bounding window expanded by ``margin`` on both sides and exact
    backward compatibility for ``verify_steps`` steps.
    """
    Dt = D[T]
    matcher = Matcher(species_list, n, margin)
    candidates: List[Dict] = []
    for anchor in core.offsets_from_int(Dt):
        for sp in species_list:
            q = sp["q"]
            for phase in range(q):
                tmpl = matcher.check(sp, phase, anchor, Dt, margin, n)
                if tmpl is None:
                    continue
                ok = True
                for back in range(1, verify_steps + 1):
                    t = T - back
                    if t < 0:
                        break
                    ph_b, a_b = kinematics(sp["steps"], q, phase, anchor, -back)
                    tmpl_b = matcher.check(sp, ph_b, a_b, D[t], margin, n)
                    if tmpl_b is None:
                        ok = False
                        break
                if ok:
                    candidates.append(
                        {
                            "species": sp,
                            "species_id": sp["species_id"],
                            "phase": phase,
                            "anchor": anchor,
                            "template": tmpl,
                        }
                    )
    candidates.sort(key=lambda m: (m["anchor"], m["species_id"], m["phase"]))
    chosen: List[Dict] = []
    covered = 0
    for c in candidates:
        if c["template"] & covered:
            continue
        chosen.append(c)
        covered |= c["template"]
    return chosen, Dt & ~covered


def _residual_arrays(
    D: Sequence[int], matches: Sequence[Dict], T: int, window: int, n: int
) -> List[int]:
    V = min(window, T)
    out: List[int] = []
    for k in range(V, -1, -1):
        t = T - k
        mask = D[t]
        for m in matches:
            sp = m["species"]
            ph, a = kinematics(sp["steps"], sp["q"], m["phase"], m["anchor"], t - T)
            mask &= ~template_mask(sp["shapes"], ph, a, n)
        out.append(mask)
    return out


def _emerging_species_from_residual(
    res: Sequence[int],
    n: int,
    T_index: int,
    caps: Dict,
) -> Optional[Tuple[int, int, Dict]]:
    V = len(res) - 1
    if V < caps["residual_min_checks"] + 1:
        return None
    final = res[-1]
    if final == 0:
        return None
    offs = core.offsets_from_int(final)
    span = offs[-1] - offs[0] + 1
    if span > caps["residual_span_max"]:
        return None
    max_t0 = V - caps["residual_min_checks"]
    for t0 in range(0, max_t0 + 1):
        r = core.find_rigid_defect(
            res,
            n,
            t0,
            V,
            caps["residual_q_max"],
            caps["residual_min_checks"],
            caps["residual_span_max"],
        )
        if r is not None:
            q, e = r
            sp = core.species_from_trajectory(res, t0, q, e, n)
            sp["residual_t0"] = t0
            return q, e, sp
    return None


def _hash_rows_header(cycle: Dict, n: int, T: int, tag: str) -> str:
    return (
        f"round11_collisions;rule={cycle['rule']};p={cycle['p']};L={cycle['L']};"
        f"N={n};T={T};bg={','.join(cycle['words'])};tag={tag}"
    )


def run_collision_experiment(
    cycle: Dict,
    sp_left: Dict,
    align_left: Dict,
    sp_right: Dict,
    align_right: Dict,
    separation_scale: int,
    caps: Dict,
    species_list: Sequence[Dict],
    T_override: Optional[int] = None,
    ring_periods_override: Optional[int] = None,
    tag: str = "pair",
) -> Dict:
    """Run one exact two-excitation collision experiment and classify outcome."""
    rule = cycle["rule"]
    p = cycle["p"]
    ring_periods = ring_periods_override or caps["ring_periods"]
    n = p * ring_periods
    center = (n // 2 // p) * p
    T = T_override or caps["horizon"]
    margin_initial = caps["initial_margin"]
    phase_l = align_left["phase"]
    phase_r = align_right["phase"]
    res_l = align_left["anchor_residue"]
    res_r = align_right["anchor_residue"]
    delta0 = (res_r - res_l) % p
    clearance = sp_left["defect_width"] + margin_initial
    delta = delta0
    while delta < clearance:
        delta += p
    delta += separation_scale * p
    # place left species at a1 such that pair is centred near ring centre
    a1 = center - delta // 2
    a1 += (res_l - a1) % p
    a2 = a1 + delta
    if a2 % p != res_r % p:
        raise RuntimeError("anchor residue congruence failure")
    D1 = template_mask(sp_left["shapes"], phase_l, a1, n)
    D2 = template_mask(sp_right["shapes"], phase_r, a2, n)
    if D1 & D2:
        raise RuntimeError("initial excitation supports overlap")
    B = core.background_rows(cycle, n, T)
    base = B[0]
    init = base ^ D1 ^ D2
    D: List[int] = [D1 ^ D2]
    cur = init
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        D.append(cur ^ B[t + 1])

    # Free independent trajectories and first deviation (interaction onset)
    ph1, an1 = phase_l, a1
    ph2, an2 = phase_r, a2
    onset = None
    for t in range(T + 1):
        free = template_mask(sp_left["shapes"], ph1, an1, n) ^ template_mask(
            sp_right["shapes"], ph2, an2, n
        )
        if D[t] != free:
            onset = t
            break
        an1 += sp_left["steps"][ph1]
        ph1 = (ph1 + 1) % sp_left["q"]
        an2 += sp_right["steps"][ph2]
        ph2 = (ph2 + 1) % sp_right["q"]
        if t == T:
            break
    approaching = velocity_fraction(sp_left) > velocity_fraction(sp_right)
    rel_vel = velocity_fraction(sp_left) - velocity_fraction(sp_right)

    chosen, residual_mask = detect_outgoing(
        species_list,
        D,
        T,
        n,
        caps["verification_margin"],
        caps["backward_verify_steps"],
    )
    outgoing_known = []
    for m in chosen:
        sp = m["species"]
        aw = _signed_relative(m["anchor"], center, n)
        # exact expected phase if the species had been extrapolated from time 0
        outgoing_known.append(
            {
                "species_id": sp["species_id"],
                "reduced_velocity": velocity_string(sp),
                "q": sp["q"],
                "e": sp["e"],
                "phase_at_detection": m["phase"],
                "anchor_at_detection_mod_N": m["anchor"],
                "anchor_relative_center": aw,
                "defect_cells": sp["sizes"][m["phase"]],
            }
        )

    residual_info: Dict
    emergent_species: Optional[Dict] = None
    if residual_mask == 0:
        residual_info = {"cells_at_T": 0, "span_at_T": 0, "kind": "none"}
    else:
        offs = core.offsets_from_int(residual_mask)
        span = offs[-1] - offs[0] + 1
        residual_info = {"cells_at_T": residual_mask.bit_count(), "span_at_T": span}
        res_arrays = _residual_arrays(D, chosen, T, caps["residual_window"], n)
        found = _emerging_species_from_residual(res_arrays, n, T, caps)
        if found is not None:
            q, e, sp = found
            sp["species_id_temp"] = None
            emergent_species = sp
            residual_info["kind"] = "rigid_emergent"
            residual_info["emergent_q"] = q
            residual_info["emergent_e"] = e
            residual_info["emergent_width"] = sp["defect_width"]
            residual_info["emergent_reduced_velocity"] = sp["reduced_velocity"]["string"]
        else:
            residual_info["kind"] = "unresolved"
            residual_info["last_window_sizes"] = [x.bit_count() for x in res_arrays[-10:]]

    # Outcome classification and outgoing multiset
    known_ids = [o["species_id"] for o in outgoing_known]
    outgoing_multiset = sorted(known_ids)
    if emergent_species is not None:
        outgoing_multiset = sorted(outgoing_multiset + ["EMERGENT"])
    if onset is None:
        outcome_kind = "non_colliding"
    elif emergent_species is not None:
        outcome_kind = "emergent_resolved"
    elif not outgoing_multiset and residual_mask == 0:
        outcome_kind = "annihilation"
    elif residual_mask == 0:
        outcome_kind = "resolved_known"
    else:
        outcome_kind = "unresolved"

    # exact accounting observables (not claimed conserved)
    in_cells = sp_left["sizes"][phase_l] + sp_right["sizes"][phase_r]
    out_vel_sum = Fraction(0)
    by_id = {sp_next["species_id"]: sp_next for sp_next in species_list}
    for sid in known_ids:
        out_vel_sum += velocity_fraction(by_id[sid])
    if emergent_species is not None:
        out_vel_sum += Fraction(
            emergent_species["reduced_velocity"]["numerator"],
            emergent_species["reduced_velocity"]["denominator"],
        )
    centroid_num = 0
    centroid_count = 0
    for off in core.offsets_from_int(D[T]):
        centroid_num += _signed_relative(off, center, n)
        centroid_count += 1

    X_rows = [D[t] ^ B[t] for t in range(T + 1)]
    header = _hash_rows_header(cycle, n, T, tag)
    entry = {
        "rule": rule,
        "tag": tag,
        "key": {
            "species_pair": [sp_left["species_id"], sp_right["species_id"]],
            "left_phase": phase_l,
            "left_anchor_residue": res_l,
            "right_phase": phase_r,
            "right_anchor_residue": res_r,
            "separation_congruence_mod_p": delta0,
            "separation_scale": separation_scale,
            "pair_period_lcm": _lcm(sp_left["q"], sp_right["q"]),
        },
        "pair_period_lcm": _lcm(sp_left["q"], sp_right["q"]),
        "ring_size": n,
        "horizon": T,
        "background": {
            "p": cycle["p"],
            "L": cycle["L"],
            "words": cycle["words"],
            "pure_shift": cycle["pure_shift"],
            "shift_s": cycle["shift_s"],
        },
        "species_pair": [sp_left["species_id"], sp_right["species_id"]],
        "alignment_pair": {
            "left": {"phase": phase_l, "anchor_residue": res_l},
            "right": {"phase": phase_r, "anchor_residue": res_r},
        },
        "separation_scale": separation_scale,
        "separation_actual": delta,
        "separation_congruence_mod_p": delta0,
        "initial_anchors_relative_center": [
            _signed_relative(a1, center, n),
            _signed_relative(a2, center, n),
        ],
        "incoming": [
            {
                "species_id": sp_left["species_id"],
                "phase": phase_l,
                "anchor_residue": res_l,
                "defect_width": sp_left["defect_width"],
                "reduced_velocity": velocity_string(sp_left),
                "defect_cells_at_t0": sp_left["sizes"][phase_l],
            },
            {
                "species_id": sp_right["species_id"],
                "phase": phase_r,
                "anchor_residue": res_r,
                "defect_width": sp_right["defect_width"],
                "reduced_velocity": velocity_string(sp_right),
                "defect_cells_at_t0": sp_right["sizes"][phase_r],
            },
        ],
        "velocities": {
            "left": velocity_string(sp_left),
            "right": velocity_string(sp_right),
            "relative": f"{rel_vel.numerator}/{rel_vel.denominator}",
        },
        "approaching": approaching,
        "collision_detected": onset is not None,
        "collision_onset_t": onset,
        "outcome_kind": outcome_kind,
        "outgoing_known": outgoing_known,
        "outgoing_known_species_multiset": sorted(known_ids),
        "outgoing_emergent": None
        if emergent_species is None
        else {
            "q": emergent_species["q"],
            "e": emergent_species["e"],
            "reduced_velocity": emergent_species["reduced_velocity"],
            "shapes": emergent_species["shapes"],
            "steps": emergent_species["steps"],
            "sizes": emergent_species["sizes"],
            "defect_width": emergent_species["defect_width"],
        },
        "outgoing_species_multiset": outgoing_multiset,
        "residual": residual_info,
        "shifts": {
            "collision_onset_t": onset,
            "detection_time_T": T,
            "post_collision_horizon_T_minus_onset": (T - onset) if onset is not None else None,
            "incoming_anchor_sum_relative_center": _signed_relative(a1, center, n)
            + _signed_relative(a2, center, n),
            "outgoing_anchor_sum_relative_center_known": sum(
                o["anchor_relative_center"] for o in outgoing_known
            ),
            "final_defect_centroid_relative_center": {
                "sum": centroid_num,
                "count": centroid_count,
                "fraction": str(Fraction(centroid_num, centroid_count)) if centroid_count else None,
            },
            "outgoing_phase_vector": [
                [o["species_id"], o["phase_at_detection"]] for o in outgoing_known
            ],
            "outgoing_anchor_relative_center_vector": {
                o["species_id"]: o["anchor_relative_center"] for o in outgoing_known
            },
        },
        "accounting": {
            "incoming_species_counts": _counts([sp_left["species_id"], sp_right["species_id"]]),
            "outgoing_species_counts": _counts(outgoing_multiset),
            "incoming_total_defect_cells_at_t0": in_cells,
            "outgoing_total_defect_cells_at_T": D[T].bit_count(),
            "incoming_velocity_sum": str(velocity_fraction(sp_left) + velocity_fraction(sp_right)),
            "outgoing_velocity_sum": str(out_vel_sum),
        },
        "hashes": {
            "initial_row_sha256": core.sha256_text(core.int_to_word(init, n)),
            "final_row_sha256": core.sha256_text(core.int_to_word(X_rows[-1], n)),
            "spacetime_sha256": core.hash_rows(X_rows, n, header),
            "defect_spacetime_sha256": core.hash_rows(
                D, n, _hash_rows_header(cycle, n, T, tag + ";defect")
            ),
        },
    }
    if emergent_species is not None:
        entry["_emergent_signature_key"] = (
            emergent_species["q"],
            emergent_species["e"],
            tuple(tuple(sh) for sh in emergent_species["shapes"]),
        )
    return entry


def register_emergent(entry: Dict, emergent_registry: Dict[Tuple, Dict], prefix: str) -> Optional[str]:
    """Assign a stable emergent-species ID if an emergent species was found."""
    key = entry.get("_emergent_signature_key")
    if key is None:
        return None
    if key not in emergent_registry:
        sid = f"{prefix}-N{len(emergent_registry) + 1:02d}"
        emergent_registry[key] = {
            "species_id": sid,
            "q": key[0],
            "e": key[1],
            "shapes": [list(sh) for sh in key[2]],
            "steps": None,
            "defect_width": max(max(sh) for sh in key[2]) + 1,
            "sizes": [len(sh) for sh in key[2]],
            "discovered_in": [],
        }
    if emergent_registry[key]["steps"] is None:
        oe = entry.get("outgoing_emergent") or {}
        emergent_registry[key]["steps"] = oe.get("steps")
    sid = emergent_registry[key]["species_id"]
    emergent_registry[key]["discovered_in"].append(
        {
            "species_pair": entry["species_pair"],
            "alignment_pair": entry["alignment_pair"],
            "separation_scale": entry["separation_scale"],
        }
    )
    return sid


def finalize_entry_emergent(entry: Dict, emergent_registry: Dict) -> None:
    key = entry.pop("_emergent_signature_key", None)
    if key is None:
        return
    sid = emergent_registry[key]["species_id"]
    oe = entry["outgoing_emergent"]
    entry["outgoing_emergent"] = {
        "species_id": sid,
        "q": oe["q"],
        "e": oe["e"],
        "reduced_velocity": oe["reduced_velocity"],
        "defect_width": oe["defect_width"],
    }
    if "EMERGENT" in entry["outgoing_species_multiset"]:
        entry["outgoing_species_multiset"] = sorted(
            sid if x == "EMERGENT" else x for x in entry["outgoing_species_multiset"]
        )
    entry["accounting"]["outgoing_species_counts"] = entry["outgoing_species_multiset"]


def build_pair_table(
    cycle: Dict,
    species_list: Sequence[Dict],
    caps: Dict,
    tag_prefix: str,
    emergent_prefix: str,
    table_species: Optional[Sequence[Dict]] = None,
    include_non_approaching: bool = False,
    separation_scales: Optional[Sequence[int]] = None,
) -> Dict:
    """Build the full pair/phase/separation-congruence collision table."""
    table_species = list(table_species or species_list)
    scales = list(separation_scales if separation_scales is not None else caps["separation_scales"])
    entries: List[Dict] = []
    emergent_registry: Dict[Tuple, Dict] = {}
    counter = 0
    for sp_l in table_species:
        for sp_r in table_species:
            if not include_non_approaching and not (velocity_fraction(sp_l) > velocity_fraction(sp_r)):
                continue
            for al in sp_l["alignments"]:
                for ar in sp_r["alignments"]:
                    for scale in scales:
                        counter += 1
                        entry = run_collision_experiment(
                            cycle=cycle,
                            sp_left=sp_l,
                            align_left=al,
                            sp_right=sp_r,
                            align_right=ar,
                            separation_scale=scale,
                            caps=caps,
                            species_list=species_list,
                            tag=f"{tag_prefix}-{counter:05d}",
                        )
                        register_emergent(entry, emergent_registry, emergent_prefix)
                        finalize_entry_emergent(entry, emergent_registry)
                        entries.append(entry)
    return {
        "entries": entries,
        "count": len(entries),
        "emergent_species": list(emergent_registry.values()),
        "emergent_count": len(emergent_registry),
    }


def summarize_table(entries: Sequence[Dict]) -> Dict:
    by_outcome: Dict[str, int] = {}
    by_pair: Dict[str, int] = {}
    resolved = 0
    for e in entries:
        by_outcome[e["outcome_kind"]] = by_outcome.get(e["outcome_kind"], 0) + 1
        pair_key = f"{e['species_pair'][0]}+{e['species_pair'][1]}"
        by_pair[pair_key] = by_pair.get(pair_key, 0) + 1
        if e["outcome_kind"] in ("resolved_known", "annihilation", "emergent_resolved", "non_colliding"):
            resolved += 1
    return {
        "entries": len(entries),
        "by_outcome_kind": dict(sorted(by_outcome.items())),
        "by_species_pair": dict(sorted(by_pair.items())),
        "resolved_or_control_entries": resolved,
        "unresolved_entries": by_outcome.get("unresolved", 0),
    }


def separation_scale_consistency(entries: Sequence[Dict]) -> Dict:
    """Check that outcome kinds/multisets agree across separation scales.

    Entries are grouped by (species pair, alignment pair); scale 0 and scale 1
    should yield the same collision outcome multiset and collision-onset parity
    modulo the background period when the ring is large enough.  We report
    exact agreement/disagreement counts and list disagreements.
    """
    groups: Dict[Tuple, List[Dict]] = {}
    for e in entries:
        key = (
            e["species_pair"][0],
            e["species_pair"][1],
            e["alignment_pair"]["left"]["phase"],
            e["alignment_pair"]["left"]["anchor_residue"],
            e["alignment_pair"]["right"]["phase"],
            e["alignment_pair"]["right"]["anchor_residue"],
        )
        groups.setdefault(key, []).append(e)
    checked = 0
    agree = 0
    disagreements: List[Dict] = []
    scale_onset_shift = 0
    exact_scaling = 0
    shift_checks = 0
    for key, group in sorted(groups.items()):
        if len(group) < 2:
            continue
        group = sorted(group, key=lambda e: e["separation_scale"])
        base = group[0]
        for other in group[1:]:
            checked += 1
            same_multiset = base["outgoing_species_multiset"] == other["outgoing_species_multiset"]
            same_kind = base["outcome_kind"] == other["outcome_kind"]
            same_residual = base["residual"]["kind"] == other["residual"]["kind"]
            if same_multiset and same_kind and same_residual:
                agree += 1
            else:
                disagreements.append(
                    {
                        "group": list(key),
                        "scales": [base["separation_scale"], other["separation_scale"]],
                        "base": {
                            "outcome_kind": base["outcome_kind"],
                            "outgoing": base["outgoing_species_multiset"],
                            "residual_kind": base["residual"]["kind"],
                        },
                        "other": {
                            "outcome_kind": other["outcome_kind"],
                            "outgoing": other["outgoing_species_multiset"],
                            "residual_kind": other["residual"]["kind"],
                        },
                    }
                )
            if base["collision_onset_t"] is not None and other["collision_onset_t"] is not None:
                shift_checks += 1
                delta_sep = other["separation_actual"] - base["separation_actual"]
                rel = Fraction(*map(int, base["velocities"]["relative"].split("/")))
                d_onset = other["collision_onset_t"] - base["collision_onset_t"]
                if Fraction(d_onset) * rel == Fraction(delta_sep):
                    exact_scaling += 1
                else:
                    scale_onset_shift += 1
    return {
        "groups_compared": checked,
        "outcome_agreements": agree,
        "outcome_disagreements": disagreements,
        "onset_velocity_scaling_exact": exact_scaling,
        "onset_scaling_failures": scale_onset_shift,
        "onset_checks": shift_checks,
    }


# ---------------------------------------------------------------------------
# Multi-object experiments and bounded pairwise-composition tests
# ---------------------------------------------------------------------------


def run_multi_experiment(
    cycle: Dict,
    objects: Sequence[Dict],
    caps: Dict,
    species_list: Sequence[Dict],
    T: Optional[int] = None,
    ring_periods: Optional[int] = None,
    tag: str = "multi",
) -> Dict:
    """Exact direct evolution of a declared multi-excitation configuration.

    ``objects`` is a list of ``{species, alignment, separation_from_previous}``
    where the first object has no separation field.  Each separation must
    satisfy the anchor-residue congruence modulo the background period.
    """
    rule = cycle["rule"]
    p = cycle["p"]
    ring_periods = ring_periods or caps.get("composition_ring_periods", caps["ring_periods"])
    T = T or caps.get("composition_horizon", caps["horizon"])
    n = p * ring_periods
    center = (n // 2 // p) * p
    # first anchor: place leftmost object at a safe left margin around centre
    first = objects[0]
    a0 = center - (n // 4)
    a0 += (first["alignment"]["anchor_residue"] - a0) % p
    anchors = [a0]
    for i in range(1, len(objects)):
        prev = objects[i - 1]
        cur = objects[i]
        sep = cur["separation_from_previous"]
        delta0 = (cur["alignment"]["anchor_residue"] - prev["alignment"]["anchor_residue"]) % p
        if sep % p != delta0:
            raise ValueError(f"separation {sep} violates congruence {delta0} mod {p}")
        anchors.append(anchors[-1] + sep)
    if anchors[-1] >= n - T - 64:
        raise ValueError("multi configuration exceeds declared ring/padding caps")
    D0 = 0
    for obj, anchor in zip(objects, anchors):
        sp = obj["species"]
        tmpl = template_mask(sp["shapes"], obj["alignment"]["phase"], anchor, n)
        if D0 & tmpl:
            raise RuntimeError("multi-object initial supports overlap")
        D0 |= tmpl
    B = core.background_rows(cycle, n, T)
    base = B[0]
    cur = base ^ D0
    D: List[int] = [D0]
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        D.append(cur ^ B[t + 1])
    # free trajectories and first deviation
    state = [
        [obj["species"], obj["alignment"]["phase"], anchor] for obj, anchor in zip(objects, anchors)
    ]
    onset = None
    for t in range(T + 1):
        free = 0
        for sp, ph, an in state:
            free ^= template_mask(sp["shapes"], ph, an, n)
        if D[t] != free:
            onset = t
            break
        for st in state:
            sp, ph, an = st
            st[2] = an + sp["steps"][ph]
            st[1] = (ph + 1) % sp["q"]
        if t == T:
            break
    chosen, residual_mask = detect_outgoing(
        species_list, D, T, n, caps["verification_margin"], caps["backward_verify_steps"]
    )
    outgoing_known = []
    for m in chosen:
        sp = m["species"]
        outgoing_known.append(
            {
                "species_id": sp["species_id"],
                "reduced_velocity": velocity_string(sp),
                "q": sp["q"],
                "e": sp["e"],
                "phase_at_detection": m["phase"],
                "anchor_at_detection_mod_N": m["anchor"],
                "anchor_relative_center": _signed_relative(m["anchor"], center, n),
                "defect_cells": sp["sizes"][m["phase"]],
            }
        )
    residual_info: Dict
    emergent_species: Optional[Dict] = None
    if residual_mask == 0:
        residual_info = {"cells_at_T": 0, "span_at_T": 0, "kind": "none"}
    else:
        offs = core.offsets_from_int(residual_mask)
        residual_info = {"cells_at_T": residual_mask.bit_count(), "span_at_T": offs[-1] - offs[0] + 1}
        res_arrays = _residual_arrays(D, chosen, T, caps["residual_window"], n)
        found = _emerging_species_from_residual(res_arrays, n, T, caps)
        if found is not None:
            q, e, sp = found
            emergent_species = sp
            residual_info.update(
                {
                    "kind": "rigid_emergent",
                    "emergent_q": q,
                    "emergent_e": e,
                    "emergent_width": sp["defect_width"],
                    "emergent_reduced_velocity": sp["reduced_velocity"]["string"],
                }
            )
        else:
            residual_info["kind"] = "unresolved"
            residual_info["last_window_sizes"] = [x.bit_count() for x in res_arrays[-10:]]
    known_ids = sorted(o["species_id"] for o in outgoing_known)
    outgoing_multiset = list(known_ids)
    emergent_summary = None
    if emergent_species is not None:
        emergent_summary = {
            "q": emergent_species["q"],
            "e": emergent_species["e"],
            "reduced_velocity": emergent_species["reduced_velocity"],
            "shapes": emergent_species["shapes"],
            "steps": emergent_species["steps"],
            "sizes": emergent_species["sizes"],
            "defect_width": emergent_species["defect_width"],
        }
        outgoing_multiset = sorted(outgoing_multiset + ["EMERGENT"])
    X_rows = [D[t] ^ B[t] for t in range(T + 1)]
    header = _hash_rows_header(cycle, n, T, tag)
    return {
        "rule": rule,
        "tag": tag,
        "ring_size": n,
        "horizon": T,
        "background": {
            "p": cycle["p"],
            "L": cycle["L"],
            "words": cycle["words"],
            "pure_shift": cycle["pure_shift"],
            "shift_s": cycle["shift_s"],
        },
        "incoming": [
            {
                "species_id": obj["species"]["species_id"],
                "phase": obj["alignment"]["phase"],
                "anchor_residue": obj["alignment"]["anchor_residue"],
                "anchor_relative_center": _signed_relative(anchor, center, n),
                "separation_from_previous": obj.get("separation_from_previous"),
            }
            for obj, anchor in zip(objects, anchors)
        ],
        "collision_detected": onset is not None,
        "collision_onset_t": onset,
        "outgoing_known": outgoing_known,
        "outgoing_known_species_multiset": known_ids,
        "outgoing_emergent": emergent_summary,
        "outgoing_species_multiset": outgoing_multiset,
        "residual": residual_info,
        "hashes": {
            "initial_row_sha256": core.sha256_text(core.int_to_word(base ^ D0, n)),
            "final_row_sha256": core.sha256_text(core.int_to_word(X_rows[-1], n)),
            "spacetime_sha256": core.hash_rows(X_rows, n, header),
        },
        "_emergent_signature_key": None
        if emergent_species is None
        else (
            emergent_species["q"],
            emergent_species["e"],
            tuple(tuple(sh) for sh in emergent_species["shapes"]),
        ),
    }


def index_pair_table(entries: Sequence[Dict]) -> Dict[Tuple, Dict]:
    idx: Dict[Tuple, Dict] = {}
    for e in entries:
        key = (
            e["species_pair"][0],
            e["species_pair"][1],
            e["alignment_pair"]["left"]["phase"],
            e["alignment_pair"]["left"]["anchor_residue"],
            e["alignment_pair"]["right"]["phase"],
            e["alignment_pair"]["right"]["anchor_residue"],
            e["separation_scale"],
        )
        idx[key] = e
    return idx


def _pair_prediction_tokens(entry: Dict) -> Optional[List[str]]:
    """Tokens predicted by one pair-table entry; None if not capturable."""
    if entry["outcome_kind"] == "unresolved":
        return None
    if entry["outcome_kind"] in ("annihilation",):
        return []
    tokens = list(entry["outgoing_known_species_multiset"])
    if entry["outgoing_emergent"] is not None:
        oe = entry["outgoing_emergent"]
        sig = f"EMERGENT(q={oe['q']},e={oe['e']},w={oe['defect_width']})"
        tokens.append(sig)
    return sorted(tokens)


def _multi_tokens(multi: Dict) -> List[str]:
    tokens = list(multi["outgoing_known_species_multiset"])
    if multi["_emergent_signature_key"] is not None:
        q, e, shapes = multi["_emergent_signature_key"]
        w = max(max(sh) for sh in shapes) + 1
        tokens.append(f"EMERGENT(q={q},e={e},w={w})")
    elif multi["residual"]["kind"] == "unresolved":
        tokens.append("UNRESOLVED")
    return sorted(tokens)


def run_rule110_composition_suite(
    cycle: Dict,
    species_list: Sequence[Dict],
    pair_table: Dict,
    caps: Dict,
) -> Dict:
    """Bounded 3-body / sequence composability experiments for Rule 110.

    Declared experiments use exact pair-table entries as building blocks.
    Predictions are species-multiset compositions of the pair entries involved
    (and untouched spectators); results are compared against direct evolution
    of the full multi-object initial configuration.  Cases where a pair entry is
    unresolved are reported as not captured by pairwise composition.
    """
    by_id = {s["species_id"]: s for s in species_list}
    idx = index_pair_table(pair_table["entries"])
    experiments: List[Dict] = []

    def align(sp, phase=0):
        for al in sp["alignments"]:
            if al["phase"] == phase:
                return al
        return sp["alignments"][0]

    def pair_entry(sp1, al1, sp2, al2, scale=0):
        return idx[
            (
                sp1["species_id"],
                sp2["species_id"],
                al1["phase"],
                al1["anchor_residue"],
                al2["phase"],
                al2["anchor_residue"],
                scale,
            )
        ]

    def separation_for(sp1, al1, sp2, al2, scale):
        e = pair_entry(sp1, al1, sp2, al2, scale)
        return e["separation_actual"], e

    # Annihilation pair + untouched spectator
    S05 = by_id["R110-S05"]
    S06 = by_id["R110-S06"]
    S01 = by_id["R110-S01"]
    S03 = by_id["R110-S03"]
    aS05, aS06, aS01, aS03 = align(S05), align(S06), align(S01), align(S03)
    sep_ann, e_ann = separation_for(S05, aS05, S01, aS01, 0)
    # spectator S06 placed far to the right, residue-congruent
    p = cycle["p"]
    gap = p * 12
    sep_gap = gap + ((aS06["anchor_residue"] - aS01["anchor_residue"]) % p - gap % p) % p
    multi = run_multi_experiment(
        cycle,
        [
            {"species": S05, "alignment": aS05},
            {"species": S01, "alignment": aS01, "separation_from_previous": sep_ann},
            {"species": S06, "alignment": aS06, "separation_from_previous": sep_gap},
        ],
        caps,
        species_list,
        tag="comp-annihilation-plus-spectator",
    )
    pred = _pair_prediction_tokens(e_ann)
    if pred is not None:
        pred = sorted(pred + [S06["species_id"]])
    experiments.append(
        {
            "name": "annihilation_pair_plus_spectator",
            "incoming_species": [S05["species_id"], S01["species_id"], S06["species_id"]],
            "pair_entries_used": ["S05+S01 scale0 annihilation"],
            "pairwise_prediction_tokens": pred,
            "direct_tokens": _multi_tokens(multi),
            "pairwise_captured": pred is not None,
            "matches": None if pred is None else (pred == _multi_tokens(multi)),
            "direct": {k: multi[k] for k in ("collision_onset_t", "outgoing_known_species_multiset", "residual", "hashes")},
        }
    )

    # Two independent annihilation pairs
    sep_ann2, e_ann2 = separation_for(S06, aS06, S01, aS01, 0)
    gap_pair = p * 16
    sep_between = gap_pair + ((aS06["anchor_residue"] - aS01["anchor_residue"]) % p - gap_pair % p) % p
    multi2 = run_multi_experiment(
        cycle,
        [
            {"species": S05, "alignment": aS05},
            {"species": S01, "alignment": aS01, "separation_from_previous": sep_ann},
            {"species": S06, "alignment": aS06, "separation_from_previous": sep_between},
            {"species": S01, "alignment": aS01, "separation_from_previous": sep_ann2},
        ],
        caps,
        species_list,
        tag="comp-two-annihilation-pairs",
    )
    pred2_tokens = _pair_prediction_tokens(e_ann)
    if pred2_tokens is not None:
        pred2b = _pair_prediction_tokens(e_ann2)
        pred2_tokens = None if pred2b is None else sorted(pred2_tokens + pred2b)
    experiments.append(
        {
            "name": "two_independent_annihilation_pairs",
            "incoming_species": [S05["species_id"], S01["species_id"], S06["species_id"], S01["species_id"]],
            "pair_entries_used": ["S05+S01 annihilation", "S06+S01 annihilation"],
            "pairwise_prediction_tokens": pred2_tokens,
            "direct_tokens": _multi_tokens(multi2),
            "pairwise_captured": pred2_tokens is not None,
            "matches": None if pred2_tokens is None else (pred2_tokens == _multi_tokens(multi2)),
            "direct": {k: multi2[k] for k in ("collision_onset_t", "outgoing_known_species_multiset", "residual", "hashes")},
        }
    )

    # Emergent pair + untouched spectator
    sep_em, e_em = separation_for(S03, aS03, S01, aS01, 0)
    sep_gap_em = gap + ((aS06["anchor_residue"] - aS01["anchor_residue"]) % p - gap % p) % p
    multi3 = run_multi_experiment(
        cycle,
        [
            {"species": S03, "alignment": aS03},
            {"species": S01, "alignment": aS01, "separation_from_previous": sep_em},
            {"species": S06, "alignment": aS06, "separation_from_previous": sep_gap_em},
        ],
        caps,
        species_list,
        tag="comp-emergent-plus-spectator",
    )
    pred3 = _pair_prediction_tokens(e_em)
    if pred3 is not None:
        pred3 = sorted(pred3 + [S06["species_id"]])
    experiments.append(
        {
            "name": "emergent_pair_plus_spectator",
            "incoming_species": [S03["species_id"], S01["species_id"], S06["species_id"]],
            "pair_entries_used": ["S03+S01 emergent"],
            "pairwise_prediction_tokens": pred3,
            "direct_tokens": _multi_tokens(multi3),
            "pairwise_captured": pred3 is not None,
            "matches": None if pred3 is None else (pred3 == _multi_tokens(multi3)),
            "direct": {k: multi3[k] for k in ("collision_onset_t", "outgoing_known_species_multiset", "residual", "hashes")},
        }
    )

    # Non-pairwise case: unresolved pair S05+S03 with S01 nearby
    sep_un, e_un = separation_for(S05, aS05, S03, aS03, 0)
    sep_next = p * 5
    sep_next += (aS01["anchor_residue"] - aS03["anchor_residue"] - sep_next) % p
    multi4 = run_multi_experiment(
        cycle,
        [
            {"species": S05, "alignment": aS05},
            {"species": S03, "alignment": aS03, "separation_from_previous": sep_un},
            {"species": S01, "alignment": aS01, "separation_from_previous": sep_next},
        ],
        caps,
        species_list,
        tag="comp-unresolved-three-body",
    )
    pred4 = _pair_prediction_tokens(e_un)
    experiments.append(
        {
            "name": "unresolved_pair_plus_third",
            "incoming_species": [S05["species_id"], S03["species_id"], S01["species_id"]],
            "pair_entries_used": ["S05+S03 unresolved"],
            "pairwise_prediction_tokens": pred4,
            "direct_tokens": _multi_tokens(multi4),
            "pairwise_captured": pred4 is not None,
            "matches": None if pred4 is None else (pred4 == _multi_tokens(multi4)),
            "not_captured_reason": None
            if pred4 is not None
            else "pair-table entry for the first collision (S05+S03) is unresolved (growing residual)",
            "direct": {k: multi4[k] for k in ("collision_onset_t", "outgoing_known_species_multiset", "residual", "hashes")},
        }
    )

    # Sequence with two collisions sharing the middle object (S01 passes through / catches S06)
    # S01 moves left; place it right of S06, with S05 far left of S06.
    sep_s5 = p * 6
    sep_s5 += (aS06["anchor_residue"] - aS05["anchor_residue"] - sep_s5) % p
    sep_s6 = p * 4
    sep_s6 += (aS01["anchor_residue"] - aS06["anchor_residue"] - sep_s6) % p
    multi5 = run_multi_experiment(
        cycle,
        [
            {"species": S05, "alignment": aS05},
            {"species": S06, "alignment": aS06, "separation_from_previous": sep_s5},
            {"species": S01, "alignment": aS01, "separation_from_previous": sep_s6},
        ],
        caps,
        species_list,
        tag="comp-sequence-three",
    )
    # Pairwise prediction: S06+S01 annihilation (front pair), S05 spectator
    pred5 = _pair_prediction_tokens(e_ann2)
    if pred5 is not None:
        pred5 = sorted(pred5 + [S05["species_id"]])
    experiments.append(
        {
            "name": "sequence_pair_annihilation_then_spectator",
            "incoming_species": [S05["species_id"], S06["species_id"], S01["species_id"]],
            "pair_entries_used": ["S06+S01 annihilation", "S05 spectator"],
            "pairwise_prediction_tokens": pred5,
            "direct_tokens": _multi_tokens(multi5),
            "pairwise_captured": pred5 is not None,
            "matches": None if pred5 is None else (pred5 == _multi_tokens(multi5)),
            "direct": {k: multi5[k] for k in ("collision_onset_t", "outgoing_known_species_multiset", "residual", "hashes")},
        }
    )

    return {
        "experiments": experiments,
        "count": len(experiments),
        "captured_count": sum(1 for e in experiments if e["pairwise_captured"]),
        "not_captured_count": sum(1 for e in experiments if not e["pairwise_captured"]),
        "matching_captured_count": sum(1 for e in experiments if e["matches"] is True),
        "mismatching_captured_count": sum(1 for e in experiments if e["matches"] is False),
    }


def run_negative_control(
    cycle: Dict,
    sp_left: Dict,
    align_left: Dict,
    sp_right: Dict,
    align_right: Dict,
    separation_scale: int,
    caps: Dict,
    species_list: Sequence[Dict],
    expected_collision: bool,
    label: str,
) -> Dict:
    entry = run_collision_experiment(
        cycle=cycle,
        sp_left=sp_left,
        align_left=align_left,
        sp_right=sp_right,
        align_right=align_right,
        separation_scale=separation_scale,
        caps=caps,
        species_list=species_list,
        tag=f"control-{label}",
    )
    entry["control"] = {
        "label": label,
        "expected_collision": expected_collision,
        "collision_detected": entry["collision_detected"],
        "free_evolution_held_all_horizon": entry["collision_onset_t"] is None,
        "pass_through_multiset_ok": entry["outgoing_known_species_multiset"]
        == sorted([sp_left["species_id"], sp_right["species_id"]]),
        "residual_zero": entry["residual"]["cells_at_T"] == 0,
    }
    return entry


def build_negative_controls_rule110(
    cycle: Dict,
    species_list: Sequence[Dict],
    table_species: Sequence[Dict],
    caps: Dict,
) -> List[Dict]:
    controls: List[Dict] = []
    by_id = {s["species_id"]: s for s in species_list}
    # 1. Same-species pass-through (all table species)
    for sp in table_species:
        al = sp["alignments"][0]
        controls.append(
            run_negative_control(
                cycle, sp, al, sp, al, 1, caps, species_list, False, f"same-species-{sp['species_id']}"
            )
        )
    # 2. Different species with equal velocity (same-direction pass-through)
    equal_pairs = [
        ("R110-S05", "R110-S06"),
        ("R110-S05", "R110-S07"),
        ("R110-S05", "R110-S08"),
        ("R110-S06", "R110-S07"),
        ("R110-S06", "R110-S08"),
        ("R110-S07", "R110-S08"),
        ("R110-S03", "R110-S04"),
    ]
    for id1, id2 in equal_pairs:
        s1, s2 = by_id[id1], by_id[id2]
        controls.append(
            run_negative_control(
                cycle,
                s1,
                s1["alignments"][0],
                s2,
                s2["alignments"][0],
                1,
                caps,
                species_list,
                False,
                f"equal-velocity-{id1}-{id2}",
            )
        )
    # 3. Separating pairs (left slower than right)
    separating = [
        ("R110-S03", "R110-S05"),
        ("R110-S01", "R110-S05"),
        ("R110-S01", "R110-S03"),
        ("R110-S04", "R110-S06"),
    ]
    for id1, id2 in separating:
        s1, s2 = by_id[id1], by_id[id2]
        controls.append(
            run_negative_control(
                cycle,
                s1,
                s1["alignments"][0],
                s2,
                s2["alignments"][0],
                1,
                caps,
                species_list,
                False,
                f"separating-{id1}-{id2}",
            )
        )
    # 4. Approaching pair placed beyond the declared horizon (finite-horizon control)
    s5, s3 = by_id["R110-S05"], by_id["R110-S03"]
    controls.append(
        run_negative_control(
            cycle,
            s5,
            s5["alignments"][0],
            s3,
            s3["alignments"][0],
            20,
            caps,
            species_list,
            False,
            "beyond-horizon-R110-S05-R110-S03",
        )
    )
    return controls


def build_negative_controls_generic(
    cycle: Dict,
    species_list: Sequence[Dict],
    caps: Dict,
    same_species: bool = True,
    separating_pairs: Optional[Sequence[Tuple[str, str]]] = None,
    label_prefix: str = "control",
) -> List[Dict]:
    controls: List[Dict] = []
    by_id = {s["species_id"]: s for s in species_list}
    if same_species:
        for sp in species_list:
            al = sp["alignments"][0]
            controls.append(
                run_negative_control(
                    cycle,
                    sp,
                    al,
                    sp,
                    al,
                    1,
                    caps,
                    species_list,
                    False,
                    f"{label_prefix}-same-{sp['species_id']}",
                )
            )
    for id1, id2 in separating_pairs or []:
        s1, s2 = by_id[id1], by_id[id2]
        controls.append(
            run_negative_control(
                cycle,
                s1,
                s1["alignments"][0],
                s2,
                s2["alignments"][0],
                1,
                caps,
                species_list,
                False,
                f"{label_prefix}-separating-{id1}-{id2}",
            )
        )
    return controls


def rule184_adjacent_cluster_experiment(caps: Dict) -> Dict:
    """Exact Rule-184 zero-background two-adjacent-car relaxation witness."""
    n = 61
    center = n // 2
    init = (1 << (center - 1)) | (1 << center)
    rows = [init]
    cur = init
    T = 12
    for _ in range(T):
        cur = core.step_ring(cur, 184, n)
        rows.append(cur)
    supports = [[i - center for i in core.offsets_from_int(r)] for r in rows]
    # after one step the adjacent pair is already two separated cars with gap 1
    separated_from_t1 = supports[1] == [-1, 1]
    moving_right = all(s == [t - 2, t] for t, s in enumerate(supports) if t >= 1)
    return {
        "rule": 184,
        "background": "0",
        "ring_size": n,
        "horizon": T,
        "initial_support_relative_center": supports[0],
        "supports_by_t_relative_center": supports,
        "separated_from_t1": separated_from_t1,
        "moving_right_with_gap1": moving_right,
        "hashes": {
            "initial_row_sha256": core.sha256_text(core.int_to_word(rows[0], n)),
            "final_row_sha256": core.sha256_text(core.int_to_word(rows[-1], n)),
            "spacetime_sha256": core.hash_rows(
                rows, n, f"round11_collisions;rule=184;N={n};T={T};tag=adjacent-car-cluster"
            ),
        },
    }
