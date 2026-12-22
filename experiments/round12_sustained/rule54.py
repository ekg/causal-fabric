"""Rule-54 temporal-cycle-ether species catalogue, regenerative collision
certificate, and long-horizon event-driven prediction (exact, bounded).

Universe: Rule 54 ECA, temporal-cycle ether ``0001 -> 1011 -> 0100 -> 1110``
(p=4, L=4, not pure-shift).  All numbers are exact Boolean/integer arithmetic.
"""

from __future__ import annotations

import json
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from . import core

RULE = 54
ETHER_CYCLE_WORDS = ["0001", "1011", "0100", "1110"]
ETHER_P = 4
ETHER_L = 4

SCAN_CAPS = {
    "ring_periods": 60,
    "horizon": 120,
    "t0_max": 20,
    "q_max": 30,
    "span_max": 50,
    "min_checks": 20,
    "exhaustive_seed_len_max": 6,
    "lcg_trials": 4096,
    "lcg_seed": 777,
    "lcg_stride": 1,
    "lcg_bits_seed": 1000,
    "lcg_max_seed_len": 24,
}
COLLISION_CAPS = {
    "ring_periods": 250,
    "horizon": 120,
    "tail": 15,
    "initial_margin": 4,
    "separation": 40,
    "max_parts": 5,
}
LONG_HORIZON = {
    "ring_periods": 12000,
    "horizon": 10000,
    "t_verify": 300,
    "spot_times": [1000, 5000, 10000],
}

_CACHE: Dict[str, Tuple[Dict, List[Dict], List[Dict], Dict]] = {}
_SCAN_CACHE: Dict[str, Dict] = {}


# ---------------------------------------------------------------------------
# Deterministic seed scan and species discovery
# ---------------------------------------------------------------------------

def _lcg_next(state: int) -> int:
    return (state * 1103515245 + 12345) & 0x7FFFFFFF


def _lcg_bits(seed: int, length: int) -> int:
    st = seed & 0x7FFFFFFF
    x = 0
    for k in range(length):
        st = _lcg_next(st)
        if (st >> 16) & 1:
            x |= 1 << k
    return x


def _signed_offsets(D: int, n: int, center: int) -> List[int]:
    out = []
    for i in core.offsets_from_int(D):
        out.append(((i - center + n // 2) % n) - n // 2)
    return sorted(out)


def _species_from_D(Ds: Sequence[int], n: int, center: int, T: int,
                    t0_max: int, q_max: int, span_max: int, min_checks: int) -> Optional[Dict]:
    for t0 in range(t0_max + 1):
        D0 = Ds[t0]
        if D0 == 0:
            continue
        o0 = _signed_offsets(D0, n, center)
        if not o0 or o0[-1] - o0[0] + 1 > span_max:
            continue
        for q in range(1, q_max + 1):
            if t0 + q + min_checks > T:
                break
            Dq = Ds[t0 + q]
            if Dq == 0:
                continue
            oq = _signed_offsets(Dq, n, center)
            e = oq[0] - o0[0]
            if abs(e) > q:
                continue
            if core.shift_row(D0, e, n) != Dq:
                continue
            ok = True
            for t in range(t0, T - q):
                Dt = Ds[t]
                if Dt == 0 or Ds[t + q] == 0 or core.shift_row(Dt, e, n) != Ds[t + q]:
                    ok = False
                    break
            if not ok:
                continue
            shapes = []
            anchors = []
            good = True
            for r in range(q):
                offs = _signed_offsets(Ds[t0 + r], n, center)
                if not offs or offs[-1] - offs[0] + 1 > span_max:
                    good = False
                    break
                a = offs[0]
                anchors.append(a)
                shapes.append(tuple(v - a for v in offs))
            if not good:
                continue
            steps = [anchors[(r + 1) % q] - anchors[r] for r in range(q - 1)]
            steps.append(anchors[0] + e - anchors[-1])
            if sum(steps) != e:
                continue
            width = max(max(sh) for sh in shapes) + 1
            if width > span_max:
                continue
            shapes_c, steps_c = core.canonical_shape_rotation(shapes, steps)
            return {
                "q": q,
                "e": e,
                "steps": list(steps_c),
                "shapes": [tuple(sh) for sh in shapes_c],
                "defect_width": width,
                "sizes": [len(sh) for sh in shapes_c],
                "t0": t0,
            }
    return None


def _discover_species(cycle: Dict, caps: Dict = SCAN_CAPS) -> Dict:
    ck = "|".join(cycle["words"]) + f"|{caps['horizon']}|{caps['ring_periods']}"
    if ck in _SCAN_CACHE:
        return _SCAN_CACHE[ck]
    rule = cycle["rule"]
    p = cycle["p"]
    n = p * caps["ring_periods"]
    center = (n // 2 // p) * p
    T = caps["horizon"]
    B = [core.word_to_int(cycle["words"][t % cycle["L"]], n) for t in range(T + 1)]
    base = B[0]
    seeds: List[Tuple[int, int, int]] = []
    for length in range(1, caps["exhaustive_seed_len_max"] + 1):
        for off in range(p):
            for bits in range(1 << length):
                seeds.append((length, off, bits))
    for trial in range(caps["lcg_trials"]):
        r1 = _lcg_next((caps["lcg_seed"] + trial * caps["lcg_stride"]) & 0x7FFFFFFF)
        length = 1 + (r1 % caps["lcg_max_seed_len"])
        off = (r1 >> 8) % p
        bits = _lcg_bits(caps["lcg_bits_seed"] + trial, length)
        seeds.append((length, off, bits))
    found = {}
    seeds_tested = 0
    for length, off, bits in seeds:
        pos = center + off
        bgblock = 0
        for k in range(length):
            if (base >> ((pos + k) % n)) & 1:
                bgblock |= 1 << k
        if bits == bgblock:
            continue
        seeds_tested += 1
        block = 0
        for k in range(length):
            block |= 1 << ((pos + k) % n)
        init = base & ~block
        for k in range(length):
            if (bits >> k) & 1:
                init |= 1 << ((pos + k) % n)
        cur = init
        Ds = [init ^ base]
        for t in range(T):
            cur = core.step_ring(cur, rule, n)
            Ds.append(cur ^ B[t + 1])
        if Ds[T] == 0:
            continue
        hit = _species_from_D(Ds, n, center, T, caps["t0_max"], caps["q_max"],
                              caps["span_max"], caps["min_checks"])
        if hit is None:
            continue
        sig = (hit["q"], hit["e"], tuple(hit["shapes"]), tuple(hit["steps"]))
        if sig not in found:
            hit["witness"] = {"seed_len": length, "seed_offset": off,
                              "seed_bits_int": bits, "seed_t0": hit["t0"]}
            found[sig] = hit
    species = []
    for sig in sorted(found, key=lambda s: (Fraction(s[1], s[0]), s[0], found[s]["defect_width"], s[2])):
        sp = found[sig]
        sp["reduced_velocity"] = str(Fraction(sp["e"], sp["q"]))
        sp["species_id"] = core.canonical_species_id(rule, cycle, sp)
        species.append(sp)
    out = {
        "cycle": cycle,
        "seeds_total": len(seeds),
        "seeds_tested": seeds_tested,
        "species_count": len(species),
        "species": species,
    }
    _SCAN_CACHE[ck] = out
    return out


# ---------------------------------------------------------------------------
# Reflection helper (Rule 54 is reflection symmetric)
# ---------------------------------------------------------------------------

def reflected_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if core.rule_bit(rule, h, c, l):
                    out |= 1 << (4 * l + 2 * c + h)
    return out


def mirror_species(sp: Dict, cycle: Dict) -> Dict:
    w = sp["defect_width"]
    shapes = [tuple(sorted(w - 1 - o for o in sh)) for sh in sp["shapes"]]
    steps = [-x for x in sp["steps"]]
    shapes_c, steps_c = core.canonical_shape_rotation(shapes, steps)
    out = {
        "q": sp["q"],
        "e": -sp["e"],
        "steps": list(steps_c),
        "shapes": [tuple(sh) for sh in shapes_c],
        "defect_width": max(max(sh) for sh in shapes_c) + 1,
        "sizes": [len(sh) for sh in shapes_c],
    }
    out["reduced_velocity"] = str(Fraction(out["e"], out["q"]))
    out["alignments"] = core.find_alignments(cycle, out)
    out["species_id"] = core.canonical_species_id(cycle["rule"], cycle, out)
    return out


def _mk_species(q: int, e: int, shapes, steps, cycle: Dict) -> Dict:
    sp = {
        "q": q,
        "e": e,
        "steps": list(steps),
        "shapes": [tuple(sh) for sh in shapes],
        "defect_width": max(max(sh) for sh in shapes) + 1,
        "sizes": [len(sh) for sh in shapes],
    }
    sp["reduced_velocity"] = str(Fraction(e, q))
    sp["alignments"] = core.find_alignments(cycle, sp)
    sp["species_id"] = core.canonical_species_id(cycle["rule"], cycle, sp)
    return sp


# ---------------------------------------------------------------------------
# Collision evaluator (exact ring evolution + primitive/stationary decomposition)
# ---------------------------------------------------------------------------

def _tmask(sp: Dict, phase: int, anchor: int, n: int) -> int:
    m = 0
    for o in sp["shapes"][phase % sp["q"]]:
        m |= 1 << ((anchor + o) % n)
    return m


def _kin(sp: Dict, phase: int, anchor: int, t: int) -> Tuple[int, int]:
    q = sp["q"]
    for _ in range(t % q):
        anchor += sp["steps"][phase]
        phase = (phase + 1) % q
    anchor += (t // q) * sp["e"]
    return phase, anchor


def _decompose(D: int, T: int, n: int, cycle: Dict,
               primitives: Sequence[Dict], stationaries: Sequence[Dict],
               max_parts: int = 5) -> Optional[List[Tuple[str, int, int, int]]]:
    """Exact cover of defect D at time T by disjoint templates of primitive
    movers L/R (width-2 shape (0,1)) and stationary species templates.
    Returns list of (label, e, phase, anchor) or None."""
    p = cycle["p"]
    offs = core.offsets_from_int(D)
    if not offs:
        return []
    cands = []
    for sp in primitives:
        if sp["defect_width"] != 2 or sp["q"] != 1:
            continue
        al = sp["alignments"][0]
        ph, ar = al["phase"], (al["anchor_residue"] + T * sp["e"]) % p
        for o in offs:
            if o % p != ar:
                continue
            m = _tmask(sp, ph, o, n)
            if m and (m & D) == m:
                cands.append((sp["label"], sp["e"], ph, o, m))
    for sp in stationaries:
        valid = set()
        for al in sp["alignments"]:
            ph, ar = _kin(sp, al["phase"], al["anchor_residue"], T)
            valid.add((ph, ar % p))
        for ph, ar in sorted(valid):
            for o in offs:
                if o % p != ar:
                    continue
                m = _tmask(sp, ph, o, n)
                if m and (m & D) == m:
                    cands.append((sp["label"], 0, ph, o, m))
    seen = set()
    uniq = []
    for c in cands:
        k = (c[0], c[2], c[3])
        if k not in seen:
            seen.add(k)
            uniq.append(c)

    def rec(rem, parts, start):
        if rem == 0:
            return parts
        if len(parts) >= max_parts:
            return None
        for i in range(start, len(uniq)):
            name, e, ph, o, m = uniq[i]
            if (m & rem) == m:
                r = rec(rem ^ m, parts + [(name, e, ph, o)], i + 1)
                if r is not None:
                    return r
        return None

    return rec(D, [], 0)


def _decompose_species_list(cycle: Dict, caps: Dict) -> Tuple[Dict[str, Dict], List[Dict], List[Dict]]:
    """Build the declared Rule-54 species table for collisions:
    primitives L,R, composites CR,CL, stationary P,Q,S12,S12m."""
    ck = "|".join(cycle["words"])
    if ck in _CACHE:
        return _CACHE[ck]
    # Discover species to locate primitives and wide stationary emitter S12.
    scan = _discover_species(cycle)
    sps = scan["species"]
    L = next(s for s in sps if s["q"] == 1 and s["e"] == -1 and s["defect_width"] == 2)
    R = next(s for s in sps if s["q"] == 1 and s["e"] == 1 and s["defect_width"] == 2)
    P = next(s for s in sps if s["q"] == 4 and s["e"] == 0 and s["defect_width"] == 4)
    Q = next(s for s in sps if s["q"] == 4 and s["e"] == 0 and s["defect_width"] == 7)
    S12 = next(s for s in sps if s["q"] == 4 and s["e"] == 0 and s["defect_width"] == 12
               and tuple(s["shapes"][0]) == (0, 1, 3, 7, 8, 11))
    S12m = mirror_species(S12, cycle)
    CR = _mk_species(1, 1, [(0, 1, 8, 9)], [1], cycle)
    CL = _mk_species(1, -1, [(0, 1, 8, 9)], [-1], cycle)
    for sp, label, alias in (
        (L, "L", "R54-S01"), (R, "R", "R54-S03"), (P, "P", "R54-S02"),
        (Q, "Q", "R54-N01"), (S12, "S12", None), (S12m, "S12m", None),
        (CR, "CR", None), (CL, "CL", None),
    ):
        if "alignments" not in sp:
            sp["alignments"] = core.find_alignments(cycle, sp)
        sp["label"] = label
        sp["round11_alias"] = alias
        sp["canonical_id"] = sp["species_id"]
    primitives = [L, R]
    stationaries = [P, Q, S12, S12m]
    labels = {s["label"]: s for s in (L, R, P, Q, S12, S12m, CR, CL)}
    _CACHE[ck] = (labels, primitives, stationaries)
    return labels, primitives, stationaries


def _free_forward_check(parts: Sequence[Tuple[str, int, int, int]], Ds: Sequence[int],
                        t0: int, t1: int, n: int, labels: Dict[str, Dict], cycle: Dict) -> bool:
    """Verify that XOR of freely evolved piece templates matches Ds[t] for t in [t0, t1]."""
    p = cycle["p"]
    for t in range(t0, t1 + 1):
        m = 0
        for name, e, ph, an in parts:
            sp = labels[name]
            ph_t, an_t = _kin(sp, ph, an, t - t0)
            m ^= _tmask(sp, ph_t, an_t, n)
        if m != Ds[t]:
            return False
    return True


def _run_pair_collision(cycle: Dict, left: Dict, al_l: Dict, right: Dict, al_r: Dict,
                        sep: int, caps: Dict, primitives: Sequence[Dict],
                        stationaries: Sequence[Dict], labels: Dict[str, Dict]) -> Dict:
    p = cycle["p"]
    n = p * caps["ring_periods"]
    center = (n // 2 // p) * p
    T = caps["horizon"]
    T_end = T + caps["tail"]
    delta = (al_r["anchor_residue"] - al_l["anchor_residue"]) % p
    while delta < sep:
        delta += p
    a1 = center - delta // 2
    a1 += (al_l["anchor_residue"] - a1) % p
    a2 = a1 + delta
    D1 = _tmask(left, al_l["phase"], a1, n)
    D2 = _tmask(right, al_r["phase"], a2, n)
    if D1 & D2:
        return {"overlap": True}
    B = [core.word_to_int(cycle["words"][t % cycle["L"]], n) for t in range(T_end + 1)]
    x = B[0] ^ D1 ^ D2
    Ds = [D1 ^ D2]
    for t in range(T_end):
        x = core.step_ring(x, cycle["rule"], n)
        Ds.append(x ^ B[t + 1])
    ph1, an1 = al_l["phase"], a1
    ph2, an2 = al_r["phase"], a2
    onset = None
    for t in range(T_end + 1):
        free = _tmask(left, ph1, an1, n) ^ _tmask(right, ph2, an2, n)
        if Ds[t] != free:
            onset = t
            break
        an1 += left["steps"][ph1]
        ph1 = (ph1 + 1) % left["q"]
        an2 += right["steps"][ph2]
        ph2 = (ph2 + 1) % right["q"]
        if t == T_end:
            break
    if onset is None:
        return {"kind": "non_colliding", "onset": None, "delta": delta, "a1": a1, "a2": a2}
    parts = _decompose(Ds[T], T, n, cycle, primitives, stationaries, caps["max_parts"])
    stable = False
    if parts is not None and _free_forward_check(parts, Ds, T, T_end, n, labels, cycle):
        stable = True
    if parts is None or not stable:
        return {"kind": "unresolved_or_other", "onset": onset, "delta": delta, "a1": a1, "a2": a2,
                "D_T_size": Ds[T].bit_count()}
    # relative anchors for provenance
    rel = []
    for name, e, ph, an in parts:
        rel.append({"label": name, "e": e, "phase": ph, "anchor_rel_center": ((an - center + n // 2) % n) - n // 2})
    if len(parts) == 0:
        kind = "annihilation"
    elif len(parts) == 1:
        kind = "absorption"
    else:
        kind = "creation"
    return {
        "kind": kind,
        "onset": onset,
        "settle_time": T,
        "delta": delta,
        "a1": a1,
        "a2": a2,
        "parts_relative": rel,
        "outgoing_multiset": sorted(x["label"] for x in rel),
        "D_settle_size": Ds[T].bit_count(),
        "entry_center": center,
        "entry_ring_n": n,
    }


def build_collision_certificate() -> Dict:
    cycles = core.enumerate_cycles(RULE, 4, 4)
    cycle = next(c for c in cycles if c["words"] == ETHER_CYCLE_WORDS)
    labels, primitives, stationaries = _decompose_species_list(cycle, COLLISION_CAPS)
    # Declared certified pair interactions (approaching order, first valid alignment pair)
    pairs = [
        ("L", "R"),          # L faster-left? v_L=-1 < v_R=+1 so ordered (R,L)
    ]
    # Build explicit ordered approaching pairs among declared species labels
    order = ["R", "CR", "P", "Q", "S12", "S12m", "L", "CL"]
    # velocities: CR/R = +1, P/Q/S12/S12m = 0, L/CL = -1
    entries = []
    for li, right in enumerate(order):
        for rname in order:
            left = labels[right]
            other = labels[rname]
            if Fraction(left["e"], left["q"]) <= Fraction(other["e"], other["q"]):
                continue
            # skip composite CL/CR as left/right where not needed? include all in declared table
            for al_l in left["alignments"]:
                for al_r in other["alignments"]:
                    res = _run_pair_collision(
                        cycle, left, al_l, other, al_r, COLLISION_CAPS["separation"],
                        COLLISION_CAPS, primitives, stationaries, labels)
                    if res.get("overlap"):
                        continue
                    entries.append({
                        "left": right,
                        "right": rname,
                        "alignment_left": al_l,
                        "alignment_right": al_r,
                        "kind": res["kind"],
                        "onset": res.get("onset"),
                        "settle_time": res.get("settle_time"),
                        "outgoing_multiset": res.get("outgoing_multiset"),
                        "parts_relative": res.get("parts_relative"),
                        "separation": res.get("delta"),
                        "entry_center": res.get("entry_center"),
                        "entry_ring_n": res.get("entry_ring_n"),
                    })
    # Extract key witness entries
    def find(lab, rlabel):
        for e in entries:
            if e["left"] == lab and e["right"] == rlabel and e["kind"] in ("creation", "absorption", "annihilation"):
                return e
        return None
    witnesses = {
        "regenerative_S12_L": find("L", "S12"),   # left=L? approaching order for S12+L is S12 left, L right -> left label "S12", right "L"
        "mirror_S12m_R": find("R", "S12m"),
    }
    # fix lookup keys by explicit search
    reg = next((e for e in entries if e["left"] == "S12" and e["right"] == "L" and e["kind"] == "creation"), None)
    reg_m = next((e for e in entries if e["left"] == "R" and e["right"] == "S12m" and e["kind"] == "creation"), None)
    annih = next((e for e in entries if e["left"] == "R" and e["right"] == "L" and e["kind"] == "annihilation"), None)
    absorb = next((e for e in entries if e["kind"] == "absorption"), None)
    witnesses = {
        "regenerative_S12_plus_L": reg,
        "mirror_S12m_plus_R": reg_m,
        "annihilation_R_plus_L": annih,
        "absorption_example": absorb,
    }
    from collections import Counter
    kinds = Counter(e["kind"] for e in entries)
    return {
        "rule": RULE,
        "ether_cycle": cycle,
        "reflected_rule_max_4": reflected_rule(RULE),
        "reflection_symmetric": reflected_rule(RULE) == RULE,
        "species": {
            lab: {
                "canonical_id": labels[lab]["canonical_id"],
                "round11_alias": labels[lab].get("round11_alias"),
                "q": labels[lab]["q"],
                "d": labels[lab]["e"],
                "reduced_velocity": labels[lab]["reduced_velocity"],
                "defect_width": labels[lab]["defect_width"],
                "alignments": labels[lab]["alignments"],
            } for lab in ("L", "R", "P", "Q", "S12", "S12m", "CR", "CL")
        },
        "caps": COLLISION_CAPS,
        "entry_count": len(entries),
        "kind_counts": dict(kinds),
        "witnesses": witnesses,
        "entries": entries,
    }


# ---------------------------------------------------------------------------
# Long-horizon event-driven prediction for the declared Rule-54 configuration
# ---------------------------------------------------------------------------

def long_horizon_configuration(certificate: Dict) -> Dict:
    """Declared interacting configuration on N=48000:
    one S12 stationary emitter at the ring centre and one L mover placed to its
    right with the certified (S12, L) alignment residues and separation 40.
    One collision occurs in the prelude; afterwards three particles (one L, two
    R) separate freely and (on this ring) do not meet again before T=10000.
    This is a genuine interacting trajectory with one certified collision; it
    is NOT a >=2-collision periodic schedule.
    """
    cycle = certificate["ether_cycle"]
    labels, primitives, stationaries = _decompose_species_list(cycle, COLLISION_CAPS)
    S12 = labels["S12"]
    L = labels["L"]
    p = ETHER_P
    n = p * LONG_HORIZON["ring_periods"]
    center = (n // 2 // p) * p
    al_S = S12["alignments"][0]
    al_L = L["alignments"][0]
    # certified collision witness for S12 + L
    e_reg = certificate["witnesses"]["regenerative_S12_plus_L"]
    sep = e_reg["separation"]
    a_s = center - (sep // 2)
    a_s += (al_S["anchor_residue"] - a_s) % p
    a_l = a_s + sep
    a_l += (al_L["anchor_residue"] - a_l) % p
    # initial row
    B0 = core.word_to_int(cycle["words"][0], n)
    D0 = _tmask(S12, al_S["phase"], a_s, n) ^ _tmask(L, al_L["phase"], a_l, n)
    row0 = B0 ^ D0
    # outcome particle list from certified entry (translated to big ring)
    # entry relative parts are relative to entry center; entry center offset
    entry_center = e_reg["entry_center"]  # entry ring center in units of p
    # shift: align entry's initial S12 anchor a_s_entry to our a_s
    # We recovered S12 anchor in entry from its relative output? Instead use
    # translation from entry's ring centre: our ring centre corresponds to
    # entry ring centre, and the declared separation equals entry separation.
    shift = center - e_reg.get("entry_center", 0)
    # Better: recompute entry S12 anchor from entry_center - sep//2 adjusted? The
    # entry helper placed a1 = center - delta//2 adjusted to residue; same
    # formula as above with center=entry_center. So translation = center - entry_center.
    t_onset = e_reg["onset"]
    t_settle = e_reg["settle_time"]
    outgoing = []
    for part in e_reg["parts_relative"]:
        sp = labels[part["label"]]
        ph = part["phase"]
        an = (center + part["anchor_rel_center"]) % n
        outgoing.append({"label": part["label"], "species_id": sp["canonical_id"],
                         "phase": ph, "anchor": an})
    outgoing.sort(key=lambda x: (x["label"], x["anchor"]))

    def current_particles(t: int) -> List[Dict]:
        if t <= t_onset:
            particles = [
                {"label": "S12", "species_id": S12["canonical_id"],
                 "phase": _kin(S12, al_S["phase"], a_s, t)[0],
                 "anchor": _kin(S12, al_S["phase"], a_s, t)[1] % n},
                {"label": "L", "species_id": L["canonical_id"],
                 "phase": _kin(L, al_L["phase"], a_l, t)[0],
                 "anchor": _kin(L, al_L["phase"], a_l, t)[1] % n},
            ]
        elif t >= t_settle:
            particles = []
            for op in outgoing:
                sp = labels[op["label"]]
                ph2, an2 = _kin(sp, op["phase"], op["anchor"], t - t_settle)
                particles.append({"label": op["label"], "species_id": op["species_id"],
                                  "phase": ph2, "anchor": an2 % n})
        else:
            return []
        particles.sort(key=lambda x: (x["label"], x["anchor"]))
        return particles

    def predicted_row(t: int) -> int:
        if t_onset <= t < t_settle:
            return None
        Bt = core.word_to_int(cycle["words"][t % cycle["L"]], n)
        D = 0
        for part in current_particles(t):
            sp = labels[part["label"]]
            D ^= _tmask(sp, part["phase"], part["anchor"], n)
        return Bt ^ D

    # direct verification on prefix T_verify = 300
    t_verify = LONG_HORIZON["t_verify"]
    direct_rows = [row0]
    x = row0
    for t in range(1, t_verify + 1):
        x = core.step_ring(x, 54, n)
        direct_rows.append(x)
    mismatches = 0
    first_mismatch = None
    rows_compared = 0
    for t in range(t_verify + 1):
        pred = predicted_row(t)
        if pred is None:
            continue
        rows_compared += 1
        if pred != direct_rows[t]:
            mismatches += 1
            if first_mismatch is None:
                first_mismatch = {"t": t, "mismatch_cells": (pred ^ direct_rows[t]).bit_count()}
    # spot checks by direct evolution to horizon
    horizon = LONG_HORIZON["horizon"]
    spot = []
    spot_mismatches = 0
    x = direct_rows[t_verify]
    cur = t_verify
    for tt in LONG_HORIZON["spot_times"]:
        while cur < tt:
            x = core.step_ring(x, 54, n)
            cur += 1
        pred = predicted_row(tt)
        match = pred == x
        if not match:
            spot_mismatches += 1
        spot.append({"t": tt, "match": match,
                     "row_sha256": core.sha256_text("".join("1" if (x >> i) & 1 else "0" for i in range(n)))})
    # free-flow separation certificate: check predicted particles stay disjoint and separating for all sampled times
    sep_checks = 0
    sep_failures = 0
    for t in [t_settle, t_settle + 10, 500, 1000, 2000, 5000, 10000]:
        parts = current_particles(t)
        masks = []
        for part in parts:
            sp = labels[part["label"]]
            masks.append(_tmask(sp, part["phase"], part["anchor"], n))
        for i in range(len(masks)):
            for j in range(i + 1, len(masks)):
                sep_checks += 1
                if masks[i] & masks[j]:
                    sep_failures += 1
    # negative control: overlap initial placement rejected / perturbation
    # perturbation: flip one cell in the collision-free background far from particles
    x_bad = row0 ^ (1 << ((center + 500) % n))
    bad_first = None
    for t in range(1, 60):
        x_bad = core.step_ring(x_bad, 54, n)
        pred = predicted_row(t)
        if pred is not None and x_bad != pred:
            bad_first = {"t": t, "mismatch_cells": (x_bad ^ pred).bit_count()}
            break
    # control: declared placement is disjoint; an explicitly overlapping
    # placement (L anchor at S12 anchor, residue-adjusted to L's alignment) has
    # positive mask overlap and is rejected by the declared placement invariant.
    declared_overlap_bits = (
        _tmask(S12, al_S["phase"], a_s, n) & _tmask(L, al_L["phase"], a_l, n)
    ).bit_count()
    # L template anchored at the S12 anchor (not alignment-valid; used only to
    # demonstrate that the disjointness of the declared placement is non-vacuous)
    overlap_a = a_s
    overlap_placement_bits = (
        _tmask(S12, al_S["phase"], a_s, n)
        & _tmask(L, al_L["phase"], overlap_a, n)
    ).bit_count()
    assert declared_overlap_bits == 0, "declared initial placement must be disjoint"
    assert overlap_placement_bits > 0, "overlapping control placement must overlap"
    return {
        "rule": RULE,
        "ether_word_cycle": ETHER_CYCLE_WORDS,
        "ring_n": n,
        "initial_particles": [
            {"label": "S12", "species_id": S12["canonical_id"], "phase": al_S["phase"], "anchor": a_s},
            {"label": "L", "species_id": L["canonical_id"], "phase": al_L["phase"], "anchor": a_l},
        ],
        "initial_row_sha256": core.sha256_text("".join("1" if (row0 >> i) & 1 else "0" for i in range(n))),
        "collision_schedule": {
            "prelude_events": [{"t_onset": t_onset, "t_settle": t_settle,
                                "incoming": ["S12", "L"],
                                "outgoing": [p["label"] for p in outgoing],
                                "outgoing_particles": outgoing}],
            "event_count": 1,
            "survivors": [p["label"] for p in outgoing],
            "collision_recurrent": False,
            "period": None,
            "collisions_per_period": 0,
            "statement": ("prelude with one regenerative collision S12+L -> L+2R; "
                          "then exact collision-free separation of one L and two R particles; "
                          "NOT a >=2-collision periodic schedule"),
        },
        "direct_verification": {
            "t_verify": t_verify,
            "rows_compared_outside_collision_window": rows_compared,
            "collision_window": [t_onset, t_settle],
            "mismatches": mismatches,
            "first_mismatch": first_mismatch,
            "exact": mismatches == 0,
        },
        "spot_checks": spot,
        "spot_mismatches": spot_mismatches,
        "predicted_final_particles": current_particles(horizon),
        "predicted_final_row_sha256": core.sha256_text(
            "".join("1" if (predicted_row(horizon) >> i) & 1 else "0" for i in range(n))
        ),
        "separation_checks": {"checks": sep_checks, "failures": sep_failures},
        "negative_controls": {
            "far_cell_flip_first_mismatch": bad_first,
            "declared_placement_mask_overlap_bits": declared_overlap_bits,
            "overlapping_placement_mask_overlap_bits": overlap_placement_bits,
            "overlapping_placement_rejected": (
                overlap_placement_bits > 0 and declared_overlap_bits == 0
            ),
        },
        "cost": {
            "hypothetical_direct_cell_steps": n * horizon,
            "direct_verification_cell_steps": n * t_verify,
            "direct_horizon_cell_steps_used": n * horizon,
            "event_driven_collision_lookups": 1,
            "event_driven_particle_advances": 2 + 3 * 3,
            "predictor_base_lattice_steps": 0,
        },
    }


def run_rule54() -> Dict:
    cert = build_collision_certificate()
    long_cfg = long_horizon_configuration(cert)
    return {"collision_certificate": cert, "long_horizon": long_cfg}
