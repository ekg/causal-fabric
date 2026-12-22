"""Exact direct collision evaluator, rigid-cycle finder and alignment tests.

Lane ``rule110-closure``.  All operations are exact integer/boolean arithmetic
on finite rings; no floating point.  Collision outcomes are classified into
``annihilation``, ``non_colliding``, ``resolved_known``, ``emergent_resolved``
(subkinds ``known`` / ``new``), ``unresolved`` and ``foreign`` (cap escape).

Every search declares finite caps (ring periods, horizon, margins, residual
window, residual period/span caps, alignment horizon).  Bounded scans never
establish unbounded claims.
"""

from __future__ import annotations

from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

from . import core


# ---------------------------------------------------------------------------
# Template masks and kinematics
# ---------------------------------------------------------------------------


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


def _rotl_bits(x: int, shift: int, n: int, mask: int) -> int:
    shift %= n
    if shift == 0:
        return x
    return ((x << shift) & mask) | (x >> (n - shift))


def hash_rows(rows: Sequence[int], n: int, header: str) -> str:
    width = (n + 3) // 4
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in rows)
    return core.sha256_text(body)


# Per (species canonical sha, margin) precomputed phase templates.
_SPECIES_TEMPLATES_CACHE: Dict[Tuple[str, int], List[Tuple[int, int, int, int, int]]] = {}


def species_phase_templates(rep: Dict, margin: int) -> List[Tuple[int, int, int, int, int]]:
    """Return one ``(phase, rel_tmpl, bits, rel_win, pop)`` row per phase."""
    key = (rep["sha256"], int(margin))
    cached = _SPECIES_TEMPLATES_CACHE.get(key)
    if cached is not None:
        return cached
    rows: List[Tuple[int, int, int, int, int]] = []
    shapes = rep["canonical_shape_cycle"]
    for phase in range(int(rep["temporal_period_q"])):
        shape = shapes[phase]
        maxo = int(shape[-1])
        rel_tmpl = 0
        for o in shape:
            rel_tmpl |= 1 << (margin + int(o))
        bits = maxo + 2 * margin + 1
        rel_win = (1 << bits) - 1
        rows.append((phase, rel_tmpl, bits, rel_win, len(shape)))
    _SPECIES_TEMPLATES_CACHE[key] = rows
    return rows


def _masked_match_at(rel_tmpl: int, bits: int, rel_win: int, anchor: int, margin: int, Dt: int, n: int, full_mask: int) -> bool:
    """Exact test that ``Dt`` inside ``[anchor-margin, anchor-margin+bits-1]`` equals template."""
    sh = anchor - margin
    if 0 <= sh and sh + bits <= n:
        return ((Dt >> sh) & rel_win) == rel_tmpl
    rot_win = _rotl_bits(rel_win, sh, n, full_mask)
    rot_tmpl = _rotl_bits(rel_tmpl, sh, n, full_mask)
    return (Dt & rot_win) == rot_tmpl


def detect_outgoing_known(
    species: Dict[str, Dict],
    D: Sequence[int],
    T: int,
    n: int,
    margin: int,
    verify_steps: int,
) -> Tuple[List[Dict], int]:
    """Exact template matching of known species at time ``T``."""
    Dt = D[T]
    full_mask = (1 << n) - 1
    pop_dt = Dt.bit_count()
    candidates: List[Dict] = []
    offsets = core.offsets_from_int(Dt)
    for sid in sorted(species):
        rep = species[sid]
        tmpls = species_phase_templates(rep, margin)
        steps = rep["canonical_anchor_steps"]
        q = int(rep["temporal_period_q"])
        for anchor in offsets:
            for phase, rel_tmpl, bits, rel_win, pop in tmpls:
                if pop > pop_dt:
                    continue
                sh = anchor - margin
                if 0 <= sh and sh + bits <= n:
                    if ((Dt >> sh) & rel_win) != rel_tmpl:
                        continue
                else:
                    if not _masked_match_at(rel_tmpl, bits, rel_win, anchor, margin, Dt, n, full_mask):
                        continue
                ok = True
                ph_b = phase
                a_b = anchor
                for back in range(1, verify_steps + 1):
                    t = T - back
                    if t < 0:
                        break
                    ph_b = (ph_b - 1) % q
                    a_b -= steps[ph_b]
                    row = tmpls[ph_b]
                    sh_b = a_b - margin
                    if 0 <= sh_b and sh_b + row[2] <= n:
                        if ((D[t] >> sh_b) & row[3]) != row[1]:
                            ok = False
                            break
                    elif not _masked_match_at(row[1], row[2], row[3], a_b, margin, D[t], n, full_mask):
                        ok = False
                        break
                if ok:
                    candidates.append(
                        {
                            "species_id": sid,
                            "phase": phase,
                            "anchor": anchor,
                            "template": template_mask(
                                rep["canonical_shape_cycle"], phase, anchor, n
                            ),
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


# ---------------------------------------------------------------------------
# Rigid cycle finder (optimized, exact)
# ---------------------------------------------------------------------------


def find_rigid_cycle(
    rows: Sequence[int],
    n: int,
    q_max: int,
    min_checks: int,
    span_max: int,
    t0_max: Optional[int] = None,
) -> Optional[Dict]:
    """Find the smallest ``(q, d)`` rigid localized cycle in defect rows.

    Returns the exact certificate plus normalized shape cycle and anchor steps.
    Checks ``D_{t+q} = shift_e(D_t)`` for every ``t`` in ``[t0, V-q]`` with
    non-empty interior support of span ``<= span_max``.
    """
    V = len(rows) - 1
    if V < 1:
        return None
    if t0_max is None:
        t0_max = V - min_checks
    if t0_max < 0:
        return None
    if t0_max > V - min_checks:
        t0_max = V - min_checks
    if t0_max < 0:
        return None

    # Precompute row invariants for fast rejection.
    pre: List[Optional[Tuple[int, int, int, int, bool]]] = []
    for dt in rows:
        if dt == 0:
            pre.append(None)
        else:
            f = core.first_bit(dt)
            l = dt.bit_length() - 1
            pop = dt.bit_count()
            span = l - f + 1
            ok = (span <= span_max) and (f != 0) and (l != n - 1)
            pre.append((f, l, pop, span, ok))

    for t0 in range(0, t0_max + 1):
        p0 = pre[t0]
        if p0 is None or not p0[4]:
            continue
        f0, _l0, pop0, _sp0, _ok0 = p0
        q_hi = min(q_max, V - t0 - min_checks + 1)
        if q_hi < 1:
            continue
        for q in range(1, q_hi + 1):
            p1 = pre[t0 + q]
            if p1 is None or p1[2] != pop0:
                continue
            e = p1[0] - f0
            if abs(e) > q:
                continue
            ok = True
            checks = 0
            for t in range(t0, V - q + 1):
                pt = pre[t]
                if pt is None or not pt[4]:
                    ok = False
                    break
                pn = pre[t + q]
                if pn is None or pn[2] != pt[2]:
                    ok = False
                    break
                if core.shift_int(rows[t], e, n) != rows[t + q]:
                    ok = False
                    break
                checks += 1
            if not ok:
                continue
            raw_supports = [core.offsets_from_int(rows[t0 + r]) for r in range(q)]
            anchors = [supp[0] for supp in raw_supports]
            shapes = [
                tuple(o - anchors[r] for o in raw_supports[r]) for r in range(q)
            ]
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


# ---------------------------------------------------------------------------
# Exact finite placement (alignment) test
# ---------------------------------------------------------------------------


_ALIGN_CACHE: Dict[Tuple[str, int, int, int], List[Dict]] = {}


def find_alignments(
    rule: int,
    background: Dict,
    rep: Dict,
    align_ring_periods: int = 16,
    align_min_ring: int = 160,
) -> List[Dict]:
    """Exact bounded test of every ``(phase, anchor_residue)`` placement.

    A placement is valid iff starting from the species shape at that phase and
    anchor residue on ``B_0`` reproduces the whole species cycle exactly for
    the declared alignment horizon ``max(2*q + 2*L + 10, 30)``.
    """
    bg = core.canonical_background_dict(background)
    p = bg["p"]
    q = int(rep["temporal_period_q"])
    align_horizon = max(2 * q + 2 * bg["L"] + 10, 30)
    cache_key = (rep["sha256"], int(rule), int(align_ring_periods), int(align_horizon))
    cached = _ALIGN_CACHE.get(cache_key)
    if cached is not None:
        return cached
    n = max(p * int(align_ring_periods), int(align_min_ring))
    if n % p != 0:
        n += p - (n % p)
    B = core.background_rows(bg, n, align_horizon)
    base = B[0]
    center = (n // 2 // p) * p
    shapes = [tuple(int(o) for o in sh) for sh in rep["canonical_shape_cycle"]]
    steps = [int(x) for x in rep["canonical_anchor_steps"]]
    out: List[Dict] = []
    for phase0 in range(q):
        for a0 in range(p):
            anchor = center + a0
            D0 = 0
            for o in shapes[phase0]:
                D0 |= 1 << ((anchor + o) % n)
            cur = base ^ D0
            ok = True
            for t in range(align_horizon + 1):
                D = cur ^ B[t]
                ph = phase0
                a = anchor
                for _ in range(t):
                    a += steps[ph]
                    ph = (ph + 1) % q
                expect = 0
                for o in shapes[ph]:
                    expect |= 1 << ((a + o) % n)
                if D != expect:
                    ok = False
                    break
                if t < align_horizon:
                    cur = core.step_ring(cur, rule, n)
            if ok:
                out.append({"phase": phase0, "anchor_residue": a0})
    out.sort(key=lambda a: (a["phase"], a["anchor_residue"]))
    _ALIGN_CACHE[cache_key] = out
    return out


# ---------------------------------------------------------------------------
# Collision experiments (arity 2 and declared arity 3 probes)
# ---------------------------------------------------------------------------


def _background_from_rep(rep: Dict) -> Dict:
    return core.canonical_background_dict(rep["background_orbit"])


def _classify_outcome(
    state_species: Dict[str, Dict],
    D: List[int],
    T: int,
    n: int,
    rule: int,
    bg: Dict,
    init: int,
    onset: Optional[int],
    caps: Dict,
    key: Dict,
    header: str,
) -> Dict:
    chosen, residual_mask = detect_outgoing_known(
        state_species,
        D,
        T,
        n,
        int(caps["verification_margin"]),
        int(caps["backward_verify_steps"]),
    )
    known_ids = sorted(m["species_id"] for m in chosen)
    emergent_rep: Optional[Dict] = None
    certificate: Optional[Dict] = None
    escape: Optional[Dict] = None
    if residual_mask == 0:
        residual_info: Dict = {"cells_at_T": 0, "span_at_T": 0, "kind": "none"}
    else:
        offs = core.offsets_from_int(residual_mask)
        residual_info = {
            "cells_at_T": residual_mask.bit_count(),
            "span_at_T": offs[-1] - offs[0] + 1,
        }
        res_rows = residual_arrays(
            D, chosen, state_species, T, int(caps["residual_window"]), n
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
            residual_info["emergent_id"] = emergent_rep["id"]
            residual_info["emergent_width"] = emergent_rep["minimal_window_width"]
            residual_info["emergent_reduced_velocity"] = emergent_rep["reduced_velocity"]

    q_cap = caps.get("q_max")
    w_cap = caps.get("width_max")
    exceeds = emergent_rep is not None and (
        (q_cap is not None and emergent_rep["temporal_period_q"] > int(q_cap))
        or (w_cap is not None and emergent_rep["minimal_window_width"] > int(w_cap))
    )
    if exceeds:
        escape = {
            "type": "persistent_product_exceeds_declared_caps",
            "emergent_id": emergent_rep["id"],
            "q": emergent_rep["temporal_period_q"],
            "d": emergent_rep["displacement_d"],
            "width": emergent_rep["minimal_window_width"],
            "q_cap": q_cap,
            "width_cap": w_cap,
            "producer_key_json": core.canonical_json(key),
        }

    if onset is None:
        outcome_kind = "non_colliding"
    elif escape is not None:
        outcome_kind = "foreign"
    elif emergent_rep is not None:
        outcome_kind = "emergent_resolved"
    elif residual_mask == 0 and not known_ids:
        outcome_kind = "annihilation"
    elif residual_mask == 0:
        outcome_kind = "resolved_known"
    else:
        outcome_kind = "unresolved"

    outgoing_multiset = sorted(known_ids + (["EMERGENT"] if emergent_rep else []))
    B_rows = core.background_rows(bg, n, T)
    X_rows = [D[t] ^ B_rows[t] for t in range(T + 1)]
    return {
        "key": key,
        "arity": int(key.get("arity", 2)),
        "outcome_kind": outcome_kind,
        "outgoing_known": known_ids,
        "outgoing_multiset": outgoing_multiset,
        "emergent": emergent_rep,
        "certificate": certificate,
        "escape_witness": escape,
        "residual": residual_info,
        "collision_detected": onset is not None,
        "collision_onset_t": onset,
        "ring_size": n,
        "horizon": T,
        "hashes": {
            "initial_row_sha256": core.sha256_text(core.int_to_word(init, n)),
            "final_row_sha256": core.sha256_text(core.int_to_word(X_rows[-1], n)),
            "spacetime_sha256": hash_rows(X_rows, n, header),
            "defect_spacetime_sha256": hash_rows(D, n, header + ";defect"),
        },
    }


def evaluate_pair_collision(state, key: Dict, caps: Dict) -> Dict:
    """Exact two-species collision experiment on the shared background ring."""
    if int(key.get("arity", 2)) != 2:
        raise ValueError("evaluate_pair_collision supports arity-2 keys only")
    sid_l, sid_r = key["species_pair"]
    sp_l = state.species[sid_l]
    sp_r = state.species[sid_r]
    bg_l = _background_from_rep(sp_l)
    bg_r = _background_from_rep(sp_r)
    if bg_l["canonical_sha256"] != bg_r["canonical_sha256"]:
        raise ValueError("collision species must share a background orbit")
    bg = bg_l
    rule = int(state.rule)
    p = bg["p"]
    n = p * int(caps["ring_periods"])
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
    init = B[0] ^ D1 ^ D2
    D: List[int] = [D1 ^ D2]
    cur = init
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        D.append(cur ^ B[t + 1])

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

    header = (
        f"round12_rule110_closure;rule={rule};p={p};L={bg['L']};"
        f"N={n};T={T};bg={','.join(bg['canonical_words'])};"
        f"key={core.canonical_json(key)}"
    )
    out = _classify_outcome(
        state.species, D, T, n, rule, bg, init, onset, caps, key, header
    )
    out.update(
        {
            "separation_actual": delta,
            "initial_anchors_relative_center": [
                _signed_relative(a1, center, n),
                _signed_relative(a2, center, n),
            ],
        }
    )
    return out


def evaluate_multi_collision(state, key: Dict, caps: Dict) -> Dict:
    """Exact declared arity-3 probe on the shared background ring.

    Species are placed left-to-right in the declared order at anchors with
    consecutive separation ``delta_k`` (smallest value congruent to the anchor
    residue difference modulo ``p`` and at least
    ``width(prev) + initial_margin + scale_k * p``); the first anchor is
    centred on the ring.  Classification uses the same exact rules as arity-2.
    """
    if int(key.get("arity", 2)) != 3:
        raise ValueError("evaluate_multi_collision supports arity-3 keys only")
    sids = list(key["species"])
    reps = [state.species[s] for s in sids]
    bg = _background_from_rep(reps[0])
    for rep in reps[1:]:
        if _background_from_rep(rep)["canonical_sha256"] != bg["canonical_sha256"]:
            raise ValueError("probe species must share a background orbit")
    rule = int(state.rule)
    p = bg["p"]
    n = p * int(caps["ring_periods"])
    center = (n // 2 // p) * p
    T = int(key["horizon"])
    aligns = key["alignment"]
    scales = key["separation_scales"]
    if len(aligns) != len(sids) or len(scales) != len(sids) - 1:
        raise ValueError("arity-3 probe alignment/separation count mismatch")

    deltas: List[int] = []
    for k in range(1, len(sids)):
        res_prev = int(aligns[k - 1]["anchor_residue"])
        res_cur = int(aligns[k]["anchor_residue"])
        d0 = (res_cur - res_prev) % p
        clearance = int(reps[k - 1]["minimal_window_width"]) + int(caps["initial_margin"])
        d = d0
        while d < clearance:
            d += p
        d += int(scales[k - 1]) * p
        deltas.append(d)
    total = sum(deltas)
    a0 = center - total // 2
    a0 += (int(aligns[0]["anchor_residue"]) - a0) % p
    anchors = [a0]
    for d in deltas:
        anchors.append(anchors[-1] + d)
    for k in range(len(sids)):
        if anchors[k] % p != int(aligns[k]["anchor_residue"]) % p:
            raise RuntimeError("arity-3 anchor residue congruence failure")

    D0 = 0
    for k, rep in enumerate(reps):
        Dk = template_mask(
            rep["canonical_shape_cycle"],
            int(aligns[k]["phase"]),
            anchors[k],
            n,
        )
        if Dk & D0:
            raise RuntimeError("initial probe excitation supports overlap")
        D0 |= Dk
    B = core.background_rows(bg, n, T)
    init = B[0] ^ D0
    D: List[int] = [D0]
    cur = init
    for t in range(T):
        cur = core.step_ring(cur, rule, n)
        D.append(cur ^ B[t + 1])

    # Independent free trajectories of all probe participants.
    states = [
        (
            int(aligns[k]["phase"]),
            anchors[k],
            reps[k]["canonical_anchor_steps"],
            int(reps[k]["temporal_period_q"]),
            reps[k]["canonical_shape_cycle"],
        )
        for k in range(len(sids))
    ]
    onset: Optional[int] = None
    for t in range(T + 1):
        free = 0
        nxt_states = []
        for ph, an, steps, q, shapes in states:
            free ^= template_mask(shapes, ph, an, n)
            nxt_states.append((ph, an, steps, q, shapes))
        if D[t] != free:
            onset = t
            break
        states = [
            ((ph + 1) % q, an + steps[ph], steps, q, shapes)
            for ph, an, steps, q, shapes in states
        ]
        if t == T:
            break

    header = (
        f"round12_rule110_closure;rule={rule};p={p};L={bg['L']};"
        f"N={n};T={T};bg={','.join(bg['canonical_words'])};"
        f"key={core.canonical_json(key)}"
    )
    out = _classify_outcome(
        state.species, D, T, n, rule, bg, init, onset, caps, key, header
    )
    out.update(
        {
            "separation_actuals": deltas,
            "initial_anchors_relative_center": [
                _signed_relative(a, center, n) for a in anchors
            ],
        }
    )
    return out


# ---------------------------------------------------------------------------
# Bounded localized-species scan (rule-derived seed discovery / controls)
# ---------------------------------------------------------------------------


def bounded_localized_species_scan(
    rule: int, background: Dict, caps: Dict, seed_iter=None
) -> Dict:
    """Bounded exhaustive or declared-seed scan for persistent localized species."""
    p = background["p"]
    n = p * int(caps["ring_periods"])
    center = (n // 2 // p) * p
    T = int(caps["horizon"])
    B = core.background_rows(background, n, T)
    base = B[0]
    species: Dict[str, Dict] = {}
    seeds_tested = 0
    seeds_accepted = 0
    seeds_empty_at_T = 0
    witnesses: Dict[str, Dict] = {}

    if seed_iter is None:
        seed_list = []
        for length in range(1, int(caps["seed_len_max"]) + 1):
            for offset in range(p):
                for bits in range(1 << length):
                    seed_list.append((length, offset, bits))
    else:
        seed_list = list(seed_iter)

    for length, offset, bits in seed_list:
        pos = center + offset
        block_mask = ((1 << length) - 1) << pos
        bg_block = (base >> pos) & ((1 << length) - 1)
        if bits == bg_block:
            continue
        seeds_tested += 1
        init = (base & ~block_mask) | (bits << pos)
        cur = init
        D: List[int] = [init ^ base]
        for t in range(T):
            cur = core.step_ring(cur, rule, n)
            D.append(cur ^ B[t + 1])
        if D[T] == 0:
            seeds_empty_at_T += 1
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
            witnesses[rep["id"]] = {
                "seed_len": length,
                "seed_offset": offset,
                "seed_bits_int": bits,
                "seed_word": "".join(
                    "1" if (bits >> k) & 1 else "0" for k in range(length)
                ),
                "t0": found["t0"],
                "q": found["q"],
                "d": found["d"],
                "ring_size": n,
                "horizon": T,
            }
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
            "seed_len_max": int(caps.get("seed_len_max", 0)),
            "horizon": T,
            "q_max": int(caps["q_max"]),
            "min_checks": int(caps["min_checks"]),
            "span_max": int(caps["span_max"]),
            "t0_max": int(caps["t0_max"]),
        },
        "seeds_tested": seeds_tested,
        "seeds_accepted": seeds_accepted,
        "seeds_empty_at_T": seeds_empty_at_T,
        "species_count": len(species),
        "species_ids": sorted(species),
        "species": {sid: species[sid] for sid in sorted(species)},
        "witnesses": {sid: witnesses[sid] for sid in sorted(witnesses)},
    }


def lcg_next(state: int) -> int:
    return (1103515245 * state + 12345) & 0x7FFFFFFF


def lcg_bits(seed: int, length: int) -> int:
    state = seed & 0x7FFFFFFF
    x = 0
    for k in range(length):
        state = lcg_next(state)
        if (state >> 16) & 1:
            x |= 1 << k
    return x


def lcg_seeds(caps: Dict, p: int) -> List[Tuple[int, int, int]]:
    out: List[Tuple[int, int, int]] = []
    for trial in range(int(caps["lcg_trials"])):
        r1 = lcg_next(
            (int(caps["lcg_seed"]) + trial * int(caps["lcg_stride"])) & 0x7FFFFFFF
        )
        length = 1 + (r1 % int(caps["lcg_max_seed_len"]))
        off = (r1 >> 8) % p
        bits = lcg_bits(int(caps["lcg_bits_seed"]) + trial, length)
        out.append((length, off, bits))
    return out
