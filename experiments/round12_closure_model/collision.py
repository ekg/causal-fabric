"""Exact direct collision evaluator and bounded localization scan.

Used by the Round-12 closure model for (a) discovering new persistent localized
products with exact persistence/localization certificates inside ``Phi`` and
(b) exact small replays / negative (vacuous) controls.  Everything is exact
integer/boolean arithmetic on finite rings.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import core


def template_mask(
    shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int
) -> int:
    mask = 0
    for o in shapes[phase]:
        mask |= 1 << ((anchor + int(o)) % n)
    return mask


def kinematics(
    steps: Sequence[int], q: int, phase: int, anchor: int, dt: int
) -> Tuple[int, int]:
    """Exact forward/backward phase and anchor kinematics."""
    if dt >= 0:
        for _ in range(dt):
            anchor += steps[phase]
            phase = (phase + 1) % q
    else:
        for _ in range(-dt):
            phase = (phase - 1) % q
            anchor -= steps[phase]
    return phase, anchor


def _signed_relative(anchor: int, center: int, n: int) -> int:
    return ((anchor - center + n // 2) % n) - n // 2


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return core.sha256_text(body)


def _candidate_mask(
    shape: Sequence[int], anchor: int, margin: int, n: int
) -> Tuple[int, int]:
    maxo = int(shape[-1])
    rel_tmpl = 0
    for o in shape:
        rel_tmpl |= 1 << (margin + int(o))
    rel_win = (1 << (maxo + 2 * margin + 1)) - 1
    return core.shift_int(rel_tmpl, anchor - margin, n), core.shift_int(
        rel_win, anchor - margin, n
    )


def detect_outgoing_known(
    species: Dict[str, Dict],
    D: Sequence[int],
    T: int,
    n: int,
    margin: int,
    verify_steps: int,
) -> Tuple[List[Dict], int]:
    """Exact template matching of known species at time ``T``.

    Candidate anchors are restricted to defect cells (each normalized species
    shape starts at offset 0).  A match requires exact equality inside the
    support's bounding window expanded by ``margin`` on both sides plus exact
    backward compatibility for ``verify_steps`` steps.
    """
    Dt = D[T]
    candidates: List[Dict] = []
    for anchor in core.offsets_from_int(Dt):
        for sid in sorted(species):
            rep = species[sid]
            shapes = rep["canonical_shape_cycle"]
            steps = rep["canonical_anchor_steps"]
            q = rep["temporal_period_q"]
            for phase in range(q):
                tmpl, win = _candidate_mask(shapes[phase], anchor, margin, n)
                if (Dt & win) != tmpl:
                    continue
                ok = True
                for back in range(1, verify_steps + 1):
                    t = T - back
                    if t < 0:
                        break
                    ph_b, a_b = kinematics(steps, q, phase, anchor, -back)
                    tmpl_b, win_b = _candidate_mask(shapes[ph_b], a_b, margin, n)
                    if (D[t] & win_b) != tmpl_b:
                        ok = False
                        break
                if ok:
                    candidates.append(
                        {
                            "species_id": sid,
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


def residual_arrays(
    D: Sequence[int],
    matches: Sequence[Dict],
    species: Dict[str, Dict],
    T: int,
    window: int,
    n: int,
) -> List[int]:
    """Forward-ordered residual defect masks after removing matched species."""
    V = min(window, T)
    out: List[int] = []
    for k in range(V, -1, -1):
        t = T - k
        mask = D[t]
        for m in matches:
            sp = species[m["species_id"]]
            ph, a = kinematics(
                sp["canonical_anchor_steps"],
                sp["temporal_period_q"],
                m["phase"],
                m["anchor"],
                t - T,
            )
            mask &= ~template_mask(sp["canonical_shape_cycle"], ph, a, n)
        out.append(mask)
    return out


def find_rigid_cycle(
    rows: Sequence[int],
    n: int,
    q_max: int,
    min_checks: int,
    span_max: int,
    t0_max: Optional[int] = None,
) -> Optional[Dict]:
    """Find the smallest ``(q, d)`` rigid localized cycle in defect rows.

    Searches ``t0 <= t0_max`` (default ``len(rows)-min_checks``) and requires
    ``D_{t+q} = shift_d(D_t)`` for every checked ``t``, non-empty interior
    support with span ``<= span_max`` and constant cell count.  Returns the
    exact certificate plus normalized shapes and anchor steps.
    """
    V = len(rows) - 1
    if V < 1:
        return None
    if t0_max is None:
        t0_max = V - min_checks
    if t0_max < 0:
        return None
    for t0 in range(0, t0_max + 1):
        d0 = rows[t0]
        if d0 == 0:
            continue
        f0 = core.first_bit(d0)
        l0 = d0.bit_length() - 1
        if l0 - f0 + 1 > span_max or f0 == 0 or l0 == n - 1:
            continue
        pop0 = d0.bit_count()
        q_hi = min(q_max, V - t0 - min_checks + 1)
        for q in range(1, q_hi + 1):
            d1 = rows[t0 + q]
            if d1 == 0 or d1.bit_count() != pop0:
                continue
            e = core.first_bit(d1) - f0
            if abs(e) > q:
                continue
            checks = 0
            ok = True
            for t in range(t0, V - q + 1):
                dt = rows[t]
                if dt == 0:
                    ok = False
                    break
                ft = core.first_bit(dt)
                lt = dt.bit_length() - 1
                if lt - ft + 1 > span_max or ft == 0 or lt == n - 1:
                    ok = False
                    break
                checks += 1
                if core.shift_int(dt, e, n) != rows[t + q]:
                    ok = False
                    break
            if not ok:
                continue
            raw_supports = [
                core.offsets_from_int(rows[t0 + r]) for r in range(q)
            ]
            anchors = [supp[0] for supp in raw_supports]
            shapes = [tuple(o - anchors[r] for o in raw_supports[r]) for r in range(q)]
            steps = [anchors[r + 1] - anchors[r] for r in range(q - 1)]
            steps.append(anchors[0] + e - anchors[q - 1])
            if sum(steps) != e:
                continue
            return {
                "t0": t0,
                "q": q,
                "d": e,
                "shapes": shapes,
                "steps": steps,
                "certificate": {
                    "type": "rigid_defect_cycle",
                    "horizon_rows": V + 1,
                    "t0": t0,
                    "q": q,
                    "e": e,
                    "rigidity_checks": checks,
                    "span_max": span_max,
                    "min_checks": min_checks,
                    "interior_margin_checks": checks,
                    "constant_defect_cells": pop0,
                },
            }
    return None


def _background_from_rep(rep: Dict) -> Dict:
    return canonical_background_dict(rep["background_orbit"])


def canonical_background_dict(bg: Dict) -> Dict:
    """Normalize a stored background-orbit record to the background interface."""
    return {
        "rule": int(bg["rule"]),
        "p": int(bg["p"]),
        "L": int(bg["L"]),
        "canonical_words": list(bg["canonical_words"]),
        "pure_shift": bool(bg["pure_shift"]),
        "shift_s": bg.get("shift_s"),
        "canonical_sha256": bg["canonical_sha256"],
    }


def evaluate_collision_direct(
    state,
    key: Dict,
    caps: Dict,
) -> Dict:
    """Run one exact two-species collision experiment and classify outcome.

    Returns a raw outcome record in the closure-model schema.  ``caps`` must
    declare ``ring_periods``, ``initial_margin``, ``verification_margin``,
    ``backward_verify_steps``, ``residual_window``, ``residual_q_max``,
    ``residual_min_checks`` and ``residual_span_max``.  The collision horizon
    is the key's declared horizon.
    """
    if int(key.get("arity", 2)) != 2:
        raise ValueError("direct evaluator supports declared arity-2 keys only")
    pair = key["species_pair"]
    sid_l, sid_r = pair[0], pair[1]
    sp_l = state.species[sid_l]
    sp_r = state.species[sid_r]
    bg_l = _background_from_rep(sp_l)
    bg_r = _background_from_rep(sp_r)
    if bg_l["canonical_sha256"] != bg_r["canonical_sha256"]:
        raise ValueError("collision species must share a background orbit")
    bg = bg_l
    rule = int(state.rule)
    p = bg["p"]
    ring_periods = int(caps["ring_periods"])
    n = p * ring_periods
    center = (n // 2 // p) * p
    T = int(key["horizon"])
    al = key["alignment"]
    phase_l = int(al["left"]["phase"])
    res_l = int(al["left"]["anchor_residue"])
    phase_r = int(al["right"]["phase"])
    res_r = int(al["right"]["anchor_residue"])
    separation_scale = int(key["separation_scale"])

    delta0 = (res_r - res_l) % p
    clearance = int(sp_l["minimal_window_width"]) + int(caps["initial_margin"])
    delta = delta0
    while delta < clearance:
        delta += p
    delta += separation_scale * p
    a1 = center - delta // 2
    a1 += (res_l - a1) % p
    a2 = a1 + delta
    if a2 % p != res_r % p:
        raise RuntimeError("anchor residue congruence failure")

    shapes_l = sp_l["canonical_shape_cycle"]
    shapes_r = sp_r["canonical_shape_cycle"]
    D1 = template_mask(shapes_l, phase_l, a1, n)
    D2 = template_mask(shapes_r, phase_r, a2, n)
    if D1 & D2:
        raise RuntimeError("initial excitation supports overlap")
    B = core.background_rows(bg, n, T)
    base = B[0]
    init = base ^ D1 ^ D2
    D: List[int] = [D1 ^ D2]
    cur = init
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        D.append(cur ^ B[t + 1])

    # Independent free trajectories and first interaction onset.
    steps_l = sp_l["canonical_anchor_steps"]
    q_l = sp_l["temporal_period_q"]
    steps_r = sp_r["canonical_anchor_steps"]
    q_r = sp_r["temporal_period_q"]
    ph1, an1 = phase_l, a1
    ph2, an2 = phase_r, a2
    onset: Optional[int] = None
    for t in range(T + 1):
        free = template_mask(shapes_l, ph1, an1, n) ^ template_mask(
            shapes_r, ph2, an2, n
        )
        if D[t] != free:
            onset = t
            break
        an1 += steps_l[ph1]
        ph1 = (ph1 + 1) % q_l
        an2 += steps_r[ph2]
        ph2 = (ph2 + 1) % q_r
        if t == T:
            break

    chosen, residual_mask = detect_outgoing_known(
        state.species,
        D,
        T,
        n,
        int(caps["verification_margin"]),
        int(caps["backward_verify_steps"]),
    )
    known_ids = sorted(m["species_id"] for m in chosen)
    emergent_rep: Optional[Dict] = None
    certificate: Optional[Dict] = None
    if residual_mask == 0:
        residual_info: Dict = {"cells_at_T": 0, "span_at_T": 0, "kind": "none"}
    else:
        offs = core.offsets_from_int(residual_mask)
        residual_info = {
            "cells_at_T": residual_mask.bit_count(),
            "span_at_T": offs[-1] - offs[0] + 1,
        }
        res_rows = residual_arrays(
            D, chosen, state.species, T, int(caps["residual_window"]), n
        )
        found = find_rigid_cycle(
            res_rows,
            n,
            int(caps["residual_q_max"]),
            int(caps["residual_min_checks"]),
            int(caps["residual_span_max"]),
        )
        if found is None:
            residual_info["kind"] = "unresolved"
            residual_info["last_window_sizes"] = [x.bit_count() for x in res_rows[-10:]]
        else:
            residual_info["kind"] = "rigid_emergent"
            residual_info["emergent_q"] = found["q"]
            residual_info["emergent_e"] = found["d"]
            certificate = found["certificate"]
            emergent_rep = core.canonicalize_species(
                rule=rule,
                background=bg,
                q=found["q"],
                d=found["d"],
                shapes=found["shapes"],
                steps=found["steps"],
            )
            residual_info["emergent_width"] = emergent_rep["minimal_window_width"]
            residual_info["emergent_reduced_velocity"] = emergent_rep["reduced_velocity"]

    outgoing_multiset = sorted(known_ids + (["EMERGENT"] if emergent_rep else []))
    if onset is None:
        outcome_kind = "non_colliding"
    elif emergent_rep is not None:
        outcome_kind = "emergent_resolved"
    elif residual_mask == 0 and not known_ids:
        outcome_kind = "annihilation"
    elif residual_mask == 0:
        outcome_kind = "resolved_known"
    else:
        outcome_kind = "unresolved"

    X_rows = [D[t] ^ B[t] for t in range(T + 1)]
    header = (
        f"round12_closure_model;rule={rule};p={p};L={bg['L']};"
        f"N={n};T={T};bg={','.join(bg['canonical_words'])};"
        f"key={core.canonical_json(key)}"
    )
    return {
        "key": key,
        "arity": 2,
        "outcome_kind": outcome_kind,
        "incoming": [sid_l, sid_r],
        "outgoing_known": known_ids,
        "outgoing_multiset": outgoing_multiset,
        "emergent": emergent_rep,
        "certificate": certificate,
        "residual": residual_info,
        "collision_detected": onset is not None,
        "collision_onset_t": onset,
        "separation_actual": delta,
        "ring_size": n,
        "horizon": T,
        "initial_anchors_relative_center": [
            _signed_relative(a1, center, n),
            _signed_relative(a2, center, n),
        ],
        "hashes": {
            "initial_row_sha256": core.sha256_text(core.int_to_word(init, n)),
            "final_row_sha256": core.sha256_text(core.int_to_word(X_rows[-1], n)),
            "spacetime_sha256": hash_rows(X_rows, n, header),
            "defect_spacetime_sha256": hash_rows(D, n, header + ";defect"),
        },
    }


def bounded_localized_species_scan(
    rule: int,
    background: Dict,
    caps: Dict,
) -> Dict:
    """Bounded exhaustive small-seed scan for persistent localized species.

    Declares ``ring_periods``, ``seed_len_max``, ``horizon``, ``q_max``,
    ``min_checks``, ``span_max``, ``t0_max``.  Used for vacuous controls on
    trivial/additive/negative rules and for a positive Rule-184 control.
    """
    p = background["p"]
    n = p * int(caps["ring_periods"])
    center = (n // 2 // p) * p
    T = int(caps["horizon"])
    B = core.background_rows(background, n, T)
    base = B[0]
    species: Dict[str, Dict] = {}
    seeds_tested = 0
    seeds_accepted = 0
    for length in range(1, int(caps["seed_len_max"]) + 1):
        for offset in range(p):
            pos = center + offset
            block_mask = ((1 << length) - 1) << pos
            bg_block = (base >> pos) & ((1 << length) - 1)
            for bits in range(1 << length):
                if bits == bg_block:
                    continue
                seeds_tested += 1
                init = (base & ~block_mask) | (bits << pos)
                cur = init
                D: List[int] = [init ^ base]
                for t in range(T):
                    cur = core.step_ring(cur, rule, n)
                    D.append(cur ^ B[t + 1])
                found = find_rigid_cycle(
                    D,
                    n,
                    int(caps["q_max"]),
                    int(caps["min_checks"]),
                    int(caps["span_max"]),
                    t0_max=int(caps["t0_max"]),
                )
                if found is None:
                    continue
                seeds_accepted += 1
                rep = core.canonicalize_species(
                    rule=rule,
                    background=background,
                    q=found["q"],
                    d=found["d"],
                    shapes=found["shapes"],
                    steps=found["steps"],
                )
                if rep["id"] not in species:
                    species[rep["id"]] = rep
    return {
        "rule": rule,
        "background": {
            "p": p,
            "L": background["L"],
            "canonical_words": list(background["canonical_words"]),
        },
        "caps": {
            "ring_periods": int(caps["ring_periods"]),
            "ring_size": n,
            "seed_len_max": int(caps["seed_len_max"]),
            "horizon": T,
            "q_max": int(caps["q_max"]),
            "min_checks": int(caps["min_checks"]),
            "span_max": int(caps["span_max"]),
            "t0_max": int(caps["t0_max"]),
        },
        "seeds_tested": seeds_tested,
        "seeds_accepted": seeds_accepted,
        "species_count": len(species),
        "species_ids": sorted(species),
        "species": {sid: species[sid] for sid in sorted(species)},
    }
