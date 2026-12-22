"""Fresh exact organizational-closure pipeline primitives (Round-14 bench).

Stdlib only; no sibling-lane imports.  All operations are exact integer /
Boolean / finite-set enumeration plus SHA-256.  No floating point is used.

Declared pipeline (the object being benchmarked):
  1. discovery of localized molecules (rigid comoving defects) and sharp
     interfaces (line domain walls) under explicit finite caps;
  2. reaction probes between molecules via exact comoving superposition,
     giving a bounded reaction relation with explicit outcome classes;
  3. algebraic closure (`P_{n+1} = P_n union Products(P_n,P_n)`) and exact
     self-sustaining core pruning;
  4. realization search (CA witnesses per discovered object; declared
     embedding search for abstract grammars);
  5. maintenance / perturbation / repair / recruitment / reproduction proxies
     as operational finite-cap tests.

Nothing here is a theorem about unbounded spacetime or biological organization.
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import eca


def sha256_json(obj: object) -> str:
    data = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def velocity_string(num: int, den: int) -> str:
    if den < 0:
        num, den = -num, -den
    g = math.gcd(abs(num), den)
    return f"{num // g}/{den // g}"


# ---------------------------------------------------------------------------
# Comoving defect helpers
# ---------------------------------------------------------------------------

def support_positions(x: int, n: int) -> List[int]:
    return [i for i in range(n) if (x >> i) & 1]


def leftmost_pos(x: int, n: int) -> Optional[int]:
    if x == 0:
        return None
    low = x & -x
    return low.bit_length() - 1


def rightmost_pos(x: int, n: int) -> Optional[int]:
    if x == 0:
        return None
    return x.bit_length() - 1


def defect_span(x: int) -> Optional[int]:
    if x == 0:
        return None
    lo = leftmost_pos(x, 0)
    hi = rightmost_pos(x, 0)
    assert lo is not None and hi is not None
    return hi - lo + 1


def defect_components(x: int, n: int, gap_min: int) -> List[int]:
    """Maximal linear runs of set bits separated by zero gaps >= gap_min."""
    pos = support_positions(x, n)
    if not pos:
        return []
    runs: List[List[int]] = [[pos[0]]]
    for a, b in zip(pos, pos[1:]):
        if b - a <= gap_min:
            runs[-1].append(b)
        else:
            runs.append([b])
    masks = []
    for r in runs:
        m = 0
        for i in r:
            m |= 1 << i
        masks.append(m)
    return masks


def normalize_mask(x: int) -> Tuple[int, int]:
    """Return (leftmost, normalized mask with leftmost at bit 0)."""
    lo = leftmost_pos(x, 0)
    if lo is None:
        return 0, 0
    return lo, x >> lo


# ---------------------------------------------------------------------------
# Rigid molecule detection and canonicalization
# ---------------------------------------------------------------------------

def detect_rigid(
    e_hist: Sequence[int],
    n: int,
    q_max: int,
    t0_max: int,
    min_checks: int,
    span_max: int,
    e_bound: int,
) -> Optional[Tuple[int, int, int]]:
    """Find (t0, q, e) with ``E_{t+q+k} = shift_e(E_{t+k})`` for checks.

    Deterministic search order: smallest t0, then smallest q; ``e`` is derived
    exactly from the leftmost support displacement (no search over e).
    """
    horizon = len(e_hist) - 1
    for t0 in range(0, t0_max + 1):
        if e_hist[t0] == 0:
            continue
        span0 = defect_span(e_hist[t0])
        if span0 is None or span0 > span_max:
            continue
        for q in range(1, q_max + 1):
            if t0 + q + min_checks - 1 > horizon:
                continue
            l0 = leftmost_pos(e_hist[t0], n)
            l1 = leftmost_pos(e_hist[t0 + q], n)
            if l0 is None or l1 is None:
                continue
            e = l1 - l0
            if abs(e) > e_bound:
                continue
            ok = True
            for k in range(min_checks):
                if e_hist[t0 + q + k] != eca.shift_int(e_hist[t0 + k], e, n):
                    ok = False
                    break
            if not ok:
                continue
            phase_ok = True
            for r in range(q):
                er = e_hist[t0 + r]
                sp = defect_span(er)
                if er == 0 or sp is None or sp > span_max:
                    phase_ok = False
                    break
            if phase_ok:
                return t0, q, e
    return None


def canonical_molecule(
    rule: int,
    bg: Dict[str, object],
    e_hist: Sequence[int],
    t0: int,
    q: int,
    e: int,
    n: int,
) -> Dict[str, object]:
    """Canonical translation/time-origin signature of one rigid defect cycle."""
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    phase_masks: List[int] = []
    phase_lefts: List[int] = []
    for r in range(q):
        er = e_hist[t0 + r]
        lo = leftmost_pos(er, n)
        assert lo is not None
        phase_lefts.append(lo)
        phase_masks.append(er >> lo)
    # Canonicalize over cyclic time-origin rotations.  Crossing the cycle
    # boundary adds the net displacement ``e`` (since E_{t+q} = shift_e(E_t)),
    # so rotated offsets must use the extended cycle positions.
    best = None
    for j in range(q):
        base_left = phase_lefts[j]
        rotated_masks = [phase_masks[(j + r) % q] for r in range(q)]
        rotated_offsets = []
        for r in range(q):
            idx = j + r
            wrap = idx // q
            left_r = phase_lefts[idx % q] + wrap * e
            rotated_offsets.append(left_r - base_left)
        anchor = base_left % p
        candidate = (anchor, tuple(rotated_offsets), tuple(rotated_masks))
        if best is None or candidate < best:
            best = candidate
    assert best is not None
    anchor, offsets, masks = best
    anchors = [(anchor + off) % p for off in offsets]
    key = {
        "rule": rule,
        "kind": "molecule",
        "background_id": bg["background_id"],
        "word": word,
        "p": p,
        "s": s,
        "q": q,
        "e_ether": e,
        "d_lab": e + s * q,
        "ether_residue_mod_p": e % p,
        "anchor_residue": anchor,
        "phase_masks": list(masks),
        "phase_offsets": list(offsets),
        "phase_anchors": anchors,
        "phase_spans": [int(m).bit_length() for m in masks],
    }
    digest = sha256_json(key)
    return {
        "id": f"R{rule}-M-{digest[:12]}",
        "canonical_key_sha256": digest,
        "rule": rule,
        "kind": "molecule",
        "background_id": bg["background_id"],
        "word": word,
        "p": p,
        "s": s,
        "q": q,
        "e_ether": e,
        "d_lab": e + s * q,
        "lab_velocity": velocity_string(e + s * q, q),
        "ether_velocity": velocity_string(e, q),
        "ether_residue_mod_p": e % p,
        "anchor_residue": anchor,
        "phase_masks": list(masks),
        "phase_offsets": list(offsets),
        "phase_anchors": anchors,
        "phase_spans": [int(m).bit_length() for m in masks],
        "max_span": max(int(m).bit_length() for m in masks),
    }


def discovery_ring_width(p: int, s: int, caps: Dict[str, int]) -> int:
    horizon = caps["discovery_horizon"]
    seed_max = caps["molecule_seed_len_max"]
    speed = max(abs(s) + 1, 2)
    need = 2 * (horizon * speed + seed_max + 2 * p + 8)
    return ((need + p - 1) // p) * p


def discovery_base_position(p: int, s: int, n: int, caps: Dict[str, int]) -> int:
    horizon = caps["discovery_horizon"]
    seed_max = caps["molecule_seed_len_max"]
    speed = max(abs(s) + 1, 2)
    base = horizon * speed + seed_max + 2 * p + 8
    base = ((base + p - 1) // p) * p
    assert base + p + seed_max + horizon * speed < n
    return base


def discover_molecules(
    rule: int,
    bg: Dict[str, object],
    caps: Dict[str, int],
) -> Dict[str, object]:
    """Bounded scan of localized seed defects for rigid comoving molecules.

    Seeds are all non-empty bit patterns with leftmost defect at offset 0 and
    span ``1..molecule_seed_len_max``, placed at every anchor residue
    ``0..p-1`` (the residual translation symmetry is a multiple of ``p``).
    """
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    n = discovery_ring_width(p, s, caps)
    wring = eca.periodic_word_int(word, n)
    base = discovery_base_position(p, s, n, caps)
    horizon = caps["discovery_horizon"]
    q_max = caps["q_max"]
    t0_max = caps["t0_max"]
    min_checks = caps["min_checks"]
    span_max = caps["molecule_span_max"]
    e_bound = q_max * (abs(s) + 2)
    max_species = caps["max_discovered_species"]

    species: Dict[str, Dict[str, object]] = {}
    aliases = 0
    seeds_tested = 0
    accepted_trajectories = 0
    time_slices = 0
    cell_steps = 0
    truncated = False
    rejected_nonrigid = 0
    rejected_span = 0

    stop = False
    for seed_len in range(1, caps["molecule_seed_len_max"] + 1):
        for pattern in range(1 << (seed_len - 1), 1 << seed_len):
            # leftmost bit is bit 0 by construction (bit_length == seed_len)
            for x0 in range(p):
                pos = base + x0
                e0 = eca.shift_int(pattern, pos, n)
                y = wring ^ e0
                e_hist = [e0]
                cell_steps += n
                for _ in range(horizon):
                    y = eca.comoving_step_int(y, rule, s, n)
                    e_hist.append(y ^ wring)
                    cell_steps += n
                    time_slices += 1
                seeds_tested += 1
                res = detect_rigid(
                    e_hist, n, q_max, t0_max, min_checks, span_max, e_bound
                )
                if res is None:
                    # classify rejection cause for diagnostics
                    max_sp = 0
                    for er in e_hist:
                        sp = defect_span(er)
                        if sp is not None and sp > max_sp:
                            max_sp = sp
                    if max_sp > span_max:
                        rejected_span += 1
                    else:
                        rejected_nonrigid += 1
                    continue
                t0, q, e = res
                accepted_trajectories += 1
                spec = canonical_molecule(rule, bg, e_hist, t0, q, e, n)
                spec["origin"] = "seed"
                spec["witness"] = {
                    "seed_len": seed_len,
                    "seed_mask": pattern,
                    "seed_anchor_residue": x0,
                    "t0": t0,
                    "ring_width": n,
                }
                if spec["id"] in species:
                    aliases += 1
                else:
                    if len(species) >= max_species:
                        truncated = True
                        stop = True
                        break
                    species[spec["id"]] = spec
            if stop:
                break
        if stop:
            break

    ordered = [species[k] for k in sorted(species)]
    return {
        "rule": rule,
        "background_id": bg["background_id"],
        "p": p,
        "s": s,
        "ring_width": n,
        "base_position": base,
        "seeds_tested": seeds_tested,
        "accepted_trajectories": accepted_trajectories,
        "species": ordered,
        "species_count": len(ordered),
        "seed_aliases": aliases,
        "rejected_nonrigid": rejected_nonrigid,
        "rejected_span": rejected_span,
        "discovery_truncated": truncated,
        "time_slices_simulated": time_slices,
        "discovery_cell_steps": cell_steps,
    }


# ---------------------------------------------------------------------------
# Sharp interface discovery on a finite line with exact phase padding
# ---------------------------------------------------------------------------

def interface_line_width(p: int, caps: Dict[str, int]) -> int:
    horizon = caps["interface_horizon"]
    margin = horizon + 2 * p + 4
    need = 2 * margin + 1
    return ((need + p - 1) // p) * p


def _piecewise_row(left: int, right: int, cut: int, width: int) -> int:
    low = left & ((1 << cut) - 1)
    high = right & ~((1 << cut) - 1)
    return low | high


def _exact_cut_interval(
    row: int, left: int, right: int, width: int
) -> Optional[Tuple[int, int]]:
    """Cuts c with row == left on [0,c) and right on [c,width)."""
    mismatch_left = row ^ left
    mismatch_right = row ^ right
    # c <= min(mismatch_left positions), c > max(mismatch_right positions)
    if mismatch_left == 0:
        c_max = width
    else:
        c_max = leftmost_pos(mismatch_left, width)
    if mismatch_right == 0:
        c_min = 0
    else:
        c_min = rightmost_pos(mismatch_right, width) + 1
    if c_min > c_max:
        return None
    return c_min, c_max


def discover_interfaces(
    rule: int,
    bg: Dict[str, object],
    caps: Dict[str, int],
) -> Dict[str, object]:
    """Scan declared sharp/1-cell-cut domain walls on polynomial-length lines.

    For each relative phase delta in 1..p-1 and each cut seed (sharp wall,
    flip left boundary cell, flip right boundary cell), evolve the exact CA on
    a finite line with declared infinite far-phase padding and test whether
    the sharp cut interval is rigid: there are q, d with
    ``cut_min(t+q) - cut_min(t) = d`` and ``cut_max(t+q) - cut_max(t) = d``
    over ``min_checks`` checks and the Lemma-2 residue ``d = s*q (mod p)``.
    """
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    width = interface_line_width(p, caps)
    center = width // 2
    center -= center % p
    horizon = caps["interface_horizon"]
    min_checks = caps["interface_min_checks"]
    q_max = caps["interface_q_max"]
    t0_max = caps["interface_t0_max"]
    max_species = caps["max_discovered_interfaces"]
    e_bound = q_max * (abs(s) + 2)

    species: Dict[str, Dict[str, object]] = {}
    seeds_tested = 0
    accepted_trajectories = 0
    time_slices = 0
    cell_steps = 0
    truncated = False
    unresolved = 0
    non_sharp_rows = 0

    for delta in range(1, p):
        for seed_kind in ("sharp", "flip_left", "flip_right"):
            # Initial row: left phase 0, right phase delta, cut at center.
            left0 = eca.phase_row_int(word, 0, width)
            right0 = eca.phase_row_int(word, delta, width)
            row = _piecewise_row(left0, right0, center, width)
            if seed_kind == "flip_left":
                row ^= 1 << (center - 1)
            elif seed_kind == "flip_right":
                row ^= 1 << center
            seeds_tested += 1
            rows = [row]
            cell_steps += width
            for t in range(horizon):
                # cell -1 of phase_{s*t}: word[(-1 - s*t) mod p]
                left_bit = 1 if word[(-1 - s * t) % p] == "1" else 0
                # cell width of phase_{delta + s*t}: word[(width - delta - s*t) mod p]
                right_bit = 1 if word[(width - delta - s * t) % p] == "1" else 0
                row = eca.line_step_int(row, rule, width, left_bit, right_bit)
                rows.append(row)
                cell_steps += width
                time_slices += 1

            # Per-time exact cut interval under the evolving far phases.
            intervals: List[Optional[Tuple[int, int]]] = []
            for t in range(horizon + 1):
                left = eca.phase_row_int(word, (s * t) % p, width)
                right = eca.phase_row_int(word, (delta + s * t) % p, width)
                iv = _exact_cut_interval(rows[t], left, right, width)
                if iv is not None and (iv[0] <= 0 or iv[1] >= width):
                    iv = None
                intervals.append(iv)
                if iv is None:
                    non_sharp_rows += 1

            found = None
            for t0 in range(0, t0_max + 1):
                if intervals[t0] is None:
                    continue
                for q in range(1, q_max + 1):
                    if t0 + q + min_checks - 1 > horizon:
                        continue
                    iv0 = intervals[t0]
                    ivq = intervals[t0 + q]
                    if iv0 is None or ivq is None:
                        continue
                    d = ivq[0] - iv0[0]
                    dm = ivq[1] - iv0[1]
                    if d != dm or abs(d) > e_bound:
                        continue
                    if (d - s * q) % p != 0:
                        continue
                    ok = True
                    for k in range(min_checks):
                        a = intervals[t0 + k]
                        b = intervals[t0 + q + k]
                        if a is None or b is None:
                            ok = False
                            break
                        if b[0] - a[0] != d or b[1] - a[1] != d:
                            ok = False
                            break
                    if ok:
                        found = (t0, q, d, iv0, ivq)
                        break
                if found is not None:
                    break
            if found is None:
                unresolved += 1
                continue
            t0, q, d, iv0, ivq = found
            accepted_trajectories += 1
            key = {
                "rule": rule,
                "kind": "interface",
                "background_id": bg["background_id"],
                "word": word,
                "p": p,
                "s": s,
                "charge": delta,
                "q": q,
                "d_lab": d,
                "d_mod_p": d % p,
                "residue_relation_ok": (d - s * q) % p == 0,
            }
            digest = sha256_json(key)
            sid = f"R{rule}-I-{digest[:12]}"
            if sid not in species:
                if len(species) >= max_species:
                    truncated = True
                    continue
                species[sid] = {
                    "id": sid,
                    "canonical_key_sha256": digest,
                    "rule": rule,
                    "kind": "interface",
                    "background_id": bg["background_id"],
                    "word": word,
                    "p": p,
                    "s": s,
                    "charge": delta,
                    "q": q,
                    "d_lab": d,
                    "d_mod_p": d % p,
                    "lab_velocity": velocity_string(d, q),
                    "residue_compatible": True,
                    "anchor_residue": center % p,
                    "witness": {
                        "seed_kind": seed_kind,
                        "t0": t0,
                        "cut_min_t0": iv0[0],
                        "cut_max_t0": iv0[1],
                        "line_width": width,
                    },
                    "max_span": 0,
                }
    ordered = [species[k] for k in sorted(species)]
    return {
        "rule": rule,
        "background_id": bg["background_id"],
        "p": p,
        "s": s,
        "line_width": width,
        "seeds_tested": seeds_tested,
        "accepted_trajectories": accepted_trajectories,
        "species": ordered,
        "species_count": len(ordered),
        "unresolved_seed_trajectories": unresolved,
        "non_sharp_rows": non_sharp_rows,
        "discovery_truncated": truncated,
        "time_slices_simulated": time_slices,
        "interface_cell_steps": cell_steps,
    }


# ---------------------------------------------------------------------------
# Reaction probes between molecules (exact comoving superposition)
# ---------------------------------------------------------------------------

def probe_ring_width(
    p: int, s: int, max_span: int, caps: Dict[str, int]
) -> Tuple[int, int, int]:
    """Return (ring_width, base0, min_separation)."""
    horizon = caps["reaction_horizon"]
    new_probe_steps = caps["q_max"] + caps["min_checks"]
    total_horizon = horizon + new_probe_steps
    speed = abs(s) + 1
    probe_gap = caps["probe_gap"]
    min_sep = max_span + probe_gap
    left_margin = total_horizon * speed + max_span + 2 * p + 8
    base0 = ((left_margin + p - 1) // p) * p
    max_sep = min_sep + p - 1
    needed = (
        base0 + p + max_sep + max_span + total_horizon * speed + 2 * p + 8
    )
    width = ((needed + p - 1) // p) * p
    return width, base0, min_sep


def _match_mask_to_species(
    mask: int, vocabulary: Dict[str, Dict[str, object]], p: int
) -> Optional[Tuple[str, int]]:
    """Match an absolute defect mask to a known species phase + alignment."""
    lo = leftmost_pos(mask, 0)
    if lo is None:
        return None
    norm = mask >> lo
    residue = lo % p
    for sid in sorted(vocabulary):
        spec = vocabulary[sid]
        if spec["kind"] != "molecule":
            continue
        for r, template in enumerate(spec["phase_masks"]):
            if template == norm and spec["phase_anchors"][r] == residue:
                return sid, r
    return None


def _precompute_single_trajectories(
    rule: int,
    bg: Dict[str, object],
    vocabulary: Dict[str, Dict[str, object]],
    width: int,
    base0: int,
    total_horizon: int,
) -> Dict[str, List[int]]:
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    wring = eca.periodic_word_int(word, width)
    traj: Dict[str, List[int]] = {}
    for sid in sorted(vocabulary):
        spec = vocabulary[sid]
        if spec["kind"] != "molecule":
            continue
        anchor = int(spec["anchor_residue"])
        mask = int(spec["phase_masks"][0])
        x = base0 + anchor
        e0 = eca.shift_int(mask, x, width)
        y = wring ^ e0
        hist = [e0]
        for _ in range(total_horizon):
            y = eca.comoving_step_int(y, rule, s, width)
            hist.append(y ^ wring)
        traj[sid] = hist
    return traj


def reaction_probes(
    rule: int,
    bg: Dict[str, object],
    vocabulary: Dict[str, Dict[str, object]],
    caps: Dict[str, int],
) -> Dict[str, object]:
    """Exact pair probes for every unordered molecule pair (with repetition).

    Outcome classes:
      * ``free``: exact superposition holds for the whole horizon (no interaction);
      * ``annihilation``: final defect empty after an interaction;
      * ``emergent_known``: final components all match known species phases with
        exact alignment residues;
      * ``emergent_new``: final single component is certified rigid and not in
        the vocabulary (candidate new species);
      * ``foreign``: final defect outside the declared span cap;
      * ``unresolved``: none of the above (preserved, never forced).
    """
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    molecules = [sid for sid in sorted(vocabulary) if vocabulary[sid]["kind"] == "molecule"]
    max_span = max((int(vocabulary[sid]["max_span"]) for sid in molecules), default=1)
    width, base0, min_sep = probe_ring_width(p, s, max_span, caps)
    wring = eca.periodic_word_int(word, width)
    horizon = caps["reaction_horizon"]
    new_probe_steps = caps["q_max"] + caps["min_checks"]
    total_horizon = horizon + new_probe_steps
    q_max = caps["q_max"]
    min_checks = caps["min_checks"]
    span_max = caps["molecule_span_max"]
    e_bound = q_max * (abs(s) + 2)
    gap_min = caps["component_gap_min"]
    comp_cap = caps["max_final_components"]

    traj = _precompute_single_trajectories(
        rule, bg, vocabulary, width, base0, total_horizon
    )
    precompute_cell_steps = len(traj) * (total_horizon + 1) * width
    results: List[Dict[str, object]] = []
    counts = {
        "free": 0,
        "annihilation": 0,
        "emergent_known": 0,
        "emergent_new": 0,
        "foreign": 0,
        "unresolved": 0,
    }
    cell_steps = 0
    time_slices = 0
    new_candidates: Dict[str, Dict[str, object]] = {}

    def _velocity_cmp(a: Dict[str, object], b: Dict[str, object]) -> int:
        diff = int(a["d_lab"]) * int(b["q"]) - int(b["d_lab"]) * int(a["q"])
        return (diff > 0) - (diff < 0)

    for ia, aid in enumerate(molecules):
        for ib in range(ia, len(molecules)):
            bid = molecules[ib]
            a = vocabulary[aid]
            b = vocabulary[bid]
            # Canonical approaching order: the object with larger laboratory
            # velocity is placed on the left (behind); ties keep (aid, bid).
            if _velocity_cmp(a, b) < 0:
                left_id, right_id = bid, aid
            else:
                left_id, right_id = aid, bid
            left = vocabulary[left_id]
            right = vocabulary[right_id]
            span_l = int(left["max_span"])
            span_r = int(right["max_span"])
            anchor_l = int(left["anchor_residue"])
            anchor_r = int(right["anchor_residue"])
            min_sep_pair = max(span_l, span_r) + caps["probe_gap"]
            k = (min_sep_pair - (anchor_r - anchor_l) + p - 1) // p
            if k < 0:
                k = 0
            sep = (anchor_r - anchor_l) + k * p
            assert sep >= min_sep_pair
            x_l = base0 + anchor_l
            x_r = x_l + sep
            # right object is placed at base0 + anchor_r + k*p, so its base
            # trajectory is translated by k*p.
            shift_r = k * p
            e_l = traj[left_id][0]
            e_r = eca.shift_int(traj[right_id][0], shift_r, width)
            y_sup = wring ^ e_l ^ e_r
            e_sup = [y_sup ^ wring]
            for _ in range(total_horizon):
                y_sup = eca.comoving_step_int(y_sup, rule, s, width)
                e_sup.append(y_sup ^ wring)
            cell_steps += (total_horizon + 1) * width
            time_slices += total_horizon + 1

            first_interaction = None
            for t in range(1, horizon + 1):
                expected = traj[left_id][t] ^ eca.shift_int(
                    traj[right_id][t], shift_r, width
                )
                if e_sup[t] != expected:
                    first_interaction = t
                    break

            entry: Dict[str, object] = {
                "pair": [aid, bid],
                "left_id": left_id,
                "right_id": right_id,
                "left_velocity": left["lab_velocity"],
                "right_velocity": right["lab_velocity"],
                "separation": sep,
                "shift_right": shift_r,
                "x_left": x_l,
                "x_right": x_r,
                "first_interaction_time": first_interaction,
            }
            if first_interaction is None:
                status = "free"
                entry["products"] = {}
            else:
                e_t = e_sup[horizon]
                if e_t == 0:
                    status = "annihilation"
                    entry["products"] = {}
                else:
                    components = defect_components(e_t, width, gap_min)
                    whole = _match_mask_to_species(e_t, vocabulary, p)
                    if whole is not None and len(components) == 1:
                        status = "emergent_known"
                        entry["products"] = {whole[0]: 1}
                        entry["matched_phase"] = whole[1]
                    elif components and len(components) <= comp_cap:
                        matched = []
                        ok_all = True
                        for cm in components:
                            m = _match_mask_to_species(cm, vocabulary, p)
                            if m is None:
                                ok_all = False
                                break
                            matched.append(m[0])
                        if ok_all:
                            prod: Dict[str, int] = {}
                            for sid in matched:
                                prod[sid] = prod.get(sid, 0) + 1
                            status = "emergent_known"
                            entry["products"] = prod
                        else:
                            # Try a new rigid single-component species at T.
                            tail = e_sup[horizon:]
                            res = detect_rigid(
                                tail, width, q_max, 0, min_checks, span_max, e_bound
                            )
                            if res is not None and len(components) == 1:
                                t0, q, e = res
                                assert t0 == 0
                                spec = canonical_molecule(
                                    rule, bg, tail, 0, q, e, width
                                )
                                spec["origin"] = "product"
                                if int(spec["max_span"]) > span_max:
                                    status = "foreign"
                                    entry["products"] = {}
                                else:
                                    status = "emergent_new"
                                    new_candidates[spec["id"]] = spec
                                    entry["products"] = {spec["id"]: 1}
                                    entry["new_species"] = spec
                            else:
                                sp = defect_span(e_t)
                                if sp is not None and sp > span_max:
                                    status = "foreign"
                                else:
                                    status = "unresolved"
                                entry["products"] = {}
                    else:
                        sp = defect_span(e_t)
                        if (len(components) > comp_cap) or (
                            sp is not None and sp > span_max
                        ):
                            status = "foreign"
                        else:
                            status = "unresolved"
                        entry["products"] = {}
            entry["status"] = status
            e_final = e_sup[horizon]
            entry["final_defect_count"] = bin(e_final).count("1")
            entry["final_span"] = defect_span(e_final) or 0
            entry["final_component_count"] = len(
                defect_components(e_final, width, gap_min)
            )
            counts[status] += 1
            results.append(entry)

    return {
        "rule": rule,
        "background_id": bg["background_id"],
        "ring_width": width,
        "base0": base0,
        "min_separation": min_sep,
        "probes": len(results),
        "status_counts": counts,
        "results": results,
        "new_candidates": [new_candidates[k] for k in sorted(new_candidates)],
        "precompute_cell_steps": precompute_cell_steps,
        "reaction_cell_steps": cell_steps,
        "reaction_time_slices": time_slices,
        "total_cell_steps": precompute_cell_steps + cell_steps,
    }


# ---------------------------------------------------------------------------
# Algebraic closure, self-sustaining cores, interface charge closure
# ---------------------------------------------------------------------------

def closure_abstract(
    initial: Sequence[object],
    product_fn,
    max_rounds: int,
    width_fn=None,
    width_cap: Optional[int] = None,
    max_species: Optional[int] = None,
) -> Dict[str, object]:
    """Iterate P_{n+1} = P_n union Products(P_n,P_n) with declared caps."""
    P: Set[object] = set(initial)
    history_sizes = [len(P)]
    new_per_round: List[int] = []
    round_log: List[Dict[str, object]] = []
    fixed_point = False
    cap_truncated = False
    width_truncated = False
    rounds_run = 0
    for _ in range(max_rounds):
        rounds_run += 1
        products: Set[object] = set()
        width_rejected: Set[object] = set()
        for a in sorted(P):
            for b in sorted(P):
                p = product_fn(a, b)
                if p is None:
                    continue
                if width_fn is not None and width_cap is not None:
                    if width_fn(p) > width_cap:
                        width_rejected.add(p)
                        continue
                products.add(p)
        if width_rejected:
            width_truncated = True
        new = products - P
        if not new:
            fixed_point = True
            round_log.append(
                {
                    "round": rounds_run,
                    "proposed_new": 0,
                    "added": 0,
                    "size_after": len(P),
                    "width_rejected": len(width_rejected),
                    "fixed_point_confirmation": True,
                }
            )
            break
        added = sorted(new)
        if max_species is not None and len(P) + len(added) > max_species:
            cap_truncated = True
            room = max_species - len(P)
            added = added[: max(0, room)]
            if not added:
                round_log.append(
                    {
                        "round": rounds_run,
                        "proposed_new": len(new),
                        "added": 0,
                        "size_after": len(P),
                        "cap_truncated": True,
                    }
                )
                break
        P |= set(added)
        new_per_round.append(len(added))
        history_sizes.append(len(P))
        round_log.append(
            {
                "round": rounds_run,
                "proposed_new": len(new),
                "added": len(added),
                "size_after": len(P),
                "cap_truncated": cap_truncated,
                "width_rejected": len(width_rejected),
            }
        )
    return {
        "initial_size": len(set(initial)),
        "closure_size": len(P),
        "closure": sorted(P),
        "history_sizes": history_sizes,
        "strict_growth_rounds": len(new_per_round),
        "new_per_round": new_per_round,
        "rounds_run": rounds_run,
        "max_rounds": max_rounds,
        "fixed_point_reached": fixed_point,
        "cap_truncated": cap_truncated,
        "width_truncated": width_truncated,
        "round_log": round_log,
    }


def ground_table_construct() -> Dict[str, object]:
    rules = {
        ("a", "a"): "b",
        ("a", "b"): "c",
        ("b", "b"): None,
        ("a", "c"): "c",
        ("b", "c"): None,
        ("c", "c"): None,
    }

    def product_fn(a: str, b: str):
        key = tuple(sorted((a, b)))
        return rules.get(key)

    res = closure_abstract(["a", "b"], product_fn, max_rounds=8)
    res.update(
        {
            "name": "abstract_ground_table",
            "kind": "abstract_grammar",
            "elementary": ["a", "b"],
            "rules": [
                {"inputs": ["a", "a"], "output": "b"},
                {"inputs": ["a", "b"], "output": "c"},
                {"inputs": ["a", "c"], "output": "c"},
            ],
            "generating_grammar_size": 2 + 3,
        }
    )
    return res


def unary_concatenation_construct(max_untruncated_rounds: int = 6) -> Dict[str, object]:
    res = closure_abstract(
        [1], lambda x, y: x + y, max_rounds=max_untruncated_rounds
    )
    capped = closure_abstract(
        [1],
        lambda x, y: x + y,
        max_rounds=max_untruncated_rounds,
        width_fn=lambda x: x,
        width_cap=2,
    )
    # One untruncated step from the width-capped closure state.
    next_untruncated = sorted(
        {x + y for x in [1, 2] for y in [1, 2]} - {1, 2}
    )
    res.update(
        {
            "name": "abstract_unary_concatenation",
            "kind": "abstract_grammar",
            "elementary": [1],
            "rules": [{"inputs": [1, 1], "output": 2}],
            "generating_grammar_size": 2,
            "width_cap_variant": {
                "width_cap": 2,
                **{k: v for k, v in capped.items() if k != "closure"},
                "next_untruncated_products": next_untruncated,
                "truncated_fixed_point_not_global": bool(next_untruncated),
            },
        }
    )
    return res


def chain_grammar_construct(n: int) -> Dict[str, object]:
    def product_fn(a: int, b: int):
        if a == b and a + 1 < n:
            return a + 1
        return None

    res = closure_abstract([0], product_fn, max_rounds=n + 2)
    res.update(
        {
            "name": f"abstract_chain_grammar_n{n}",
            "kind": "abstract_grammar",
            "initial": [0],
            "species_universe": list(range(n)),
            "rules": [
                {"inputs": [i, i], "output": i + 1} for i in range(n - 1)
            ],
            "generating_grammar_size": n + (n - 1),
            "tightness_rounds_expected": n - 1,
        }
    )
    return res


def core_pruning_abstract() -> Dict[str, object]:
    rules = [
        {"inputs": ["p", "p"], "outputs": ["p"]},
        {"inputs": ["q", "p"], "outputs": ["p", "q"]},
        {"inputs": ["r", "p"], "outputs": ["p"]},
        {"inputs": ["s", "r"], "outputs": ["s"]},
    ]
    return {
        "name": "abstract_core_pruning",
        "kind": "abstract_grammar",
        "species": ["p", "q", "r", "s"],
        "rules": rules,
        "core": core_pruning(["p", "q", "r", "s"], rules),
    }


def core_pruning(
    species: Sequence[str], resolved_rules: Sequence[Dict[str, object]]
) -> Dict[str, object]:
    """Greatest self-sustaining subset by exact iterative pruning.

    A species ``x`` survives a sweep iff some resolved rule lists ``x`` in its
    output multiset and every reactant of that rule is in the current set.
    """
    S: Set[str] = set(species)
    history_sizes = [len(S)]
    sweeps_run = 0
    confirmed = False
    for _ in range(len(species) + 2):
        sweeps_run += 1
        new_S: Set[str] = set()
        for x in sorted(S):
            produced = False
            for rule in resolved_rules:
                outputs = rule["outputs"]
                if x not in outputs:
                    continue
                if all(inp in S for inp in rule["inputs"]):
                    produced = True
                    break
            if produced:
                new_S.add(x)
        if new_S == S:
            confirmed = True
            break
        S = new_S
        history_sizes.append(len(S))
    core_species = sorted(S)
    internal = 0
    leaks = 0
    for rule in resolved_rules:
        if all(inp in S for inp in rule["inputs"]):
            if all(out in S for out in rule["outputs"]):
                internal += 1
            else:
                leaks += 1
    return {
        "initial_size": len(species),
        "core_size": len(core_species),
        "core_species": core_species,
        "history_sizes": history_sizes,
        "pruning_rounds": len(history_sizes) - 1,
        "sweeps_run": sweeps_run,
        "confirmed_fixed_point": confirmed,
        "changed_rounds": sum(
            1 for a, b in zip(history_sizes, history_sizes[1:]) if a != b
        ),
        "internal_rules": internal,
        "product_leaks": leaks,
        "fixed_point_product_closed": leaks == 0,
    }


def probes_to_rules(probe_result: Dict[str, object]) -> List[Dict[str, object]]:
    rules: List[Dict[str, object]] = []
    for entry in probe_result["results"]:
        status = entry["status"]
        if status not in ("annihilation", "emergent_known", "emergent_new"):
            continue
        aid, bid = entry["pair"]
        inputs = sorted([aid, bid])
        prods = entry["products"]
        outputs: List[str] = []
        for sid in sorted(prods):
            outputs.extend([sid] * int(prods[sid]))
        rules.append(
            {
                "inputs": inputs,
                "outputs": sorted(outputs),
                "status": status,
                "source_pair": [aid, bid],
            }
        )
    return rules


def interface_charge_closure(
    charges: Sequence[int], p: int, max_rounds: int = 64
) -> Dict[str, object]:
    base = sorted(set(c % p for c in charges))
    res = closure_abstract(base, lambda a, b: (a + b) % p, max_rounds=max_rounds)
    g = 0
    for c in base:
        g = math.gcd(g, c)
    if not base:
        formula = 0
    else:
        g = math.gcd(g, p)
        formula = p // g if g else 1
    multiples = sorted(set((k * g) % p for k in range(p // g))) if (base and g) else (
        sorted(set((k * p) % p for k in range(1))) if base else []
    )
    ok = (len(res["closure"]) == formula) and list(res["closure"]) == multiples
    res.update(
        {
            "p": p,
            "base_charges": base,
            "subgroup_size_formula": formula,
            "subgroup_formula_verified": ok,
        }
    )
    return res


# ---------------------------------------------------------------------------
# Maintenance / perturbation / repair / recruitment / reproduction proxies
# ---------------------------------------------------------------------------

def proxy_ring_width(
    p: int, s: int, max_span: int, caps: Dict[str, int]
) -> Tuple[int, int]:
    """Return (ring_width, base0) for the finite-cap proxy tests."""
    total_horizon = caps["proxy_horizon"] + caps["q_max"] + caps["min_checks"]
    speed = abs(s) + 1
    left_margin = total_horizon * speed + max_span + 2 * p + 8
    base0 = ((left_margin + p - 1) // p) * p
    sep_max = max_span + caps["probe_gap"] + p - 1
    needed = (
        base0
        + p
        + sep_max
        + max_span
        + total_horizon * speed
        + 2 * p
        + 8
        + caps["proxy_extra_room"]
    )
    width = ((needed + p - 1) // p) * p
    return width, base0


def _evolve_comoving(
    y0: int, rule: int, s: int, width: int, steps: int
) -> List[int]:
    """Return list ``Y_0 .. Y_steps``."""
    ys = [y0]
    y = y0
    for _ in range(steps):
        y = eca.comoving_step_int(y, rule, s, width)
        ys.append(y)
    return ys


def _classify_proxy_state(
    rule: int,
    bg: Dict[str, object],
    e_hist: Sequence[int],
    classify_time: int,
    width: int,
    vocabulary: Dict[str, Dict[str, object]],
    caps: Dict[str, int],
) -> Dict[str, object]:
    """Classify a proxy trajectory at ``classify_time``; exact and bounded."""
    p = int(bg["p"])
    s = int(bg["s"])
    q_max = caps["q_max"]
    min_checks = caps["min_checks"]
    span_max = caps["molecule_span_max"]
    e_bound = q_max * (abs(s) + 2)
    e_t = e_hist[classify_time]
    if e_t == 0:
        return {"outcome": "decayed", "species": None}
    max_span_observed = 0
    for t in range(0, classify_time + 1):
        sp = defect_span(e_hist[t])
        if sp is not None and sp > max_span_observed:
            max_span_observed = sp
    match = _match_mask_to_species(e_t, vocabulary, p)
    if max_span_observed > span_max:
        return {
            "outcome": "spreading",
            "species": match[0] if match else None,
            "max_span": max_span_observed,
        }
    if match is not None:
        return {
            "outcome": "known_species",
            "species": match[0],
            "phase": match[1],
            "max_span": max_span_observed,
        }
    tail = e_hist[classify_time:]
    res = detect_rigid(tail, width, q_max, 0, min_checks, span_max, e_bound)
    if res is not None:
        _, q, e = res
        spec = canonical_molecule(rule, bg, tail, 0, q, e, width)
        spec["origin"] = "proxy"
        return {
            "outcome": "new_rigid",
            "species": spec["id"],
            "spec": spec,
            "max_span": max_span_observed,
        }
    return {"outcome": "unresolved", "species": None, "max_span": max_span_observed}


def run_proxies(
    rule: int,
    bg: Dict[str, object],
    vocabulary: Dict[str, Dict[str, object]],
    probe_result: Dict[str, object],
    caps: Dict[str, int],
) -> Dict[str, object]:
    """Operational maintenance/perturbation/repair/recruitment/reproduction tests."""
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    molecules = [sid for sid in sorted(vocabulary) if vocabulary[sid]["kind"] == "molecule"]
    max_span = max((int(vocabulary[sid]["max_span"]) for sid in molecules), default=1)
    width, base0 = proxy_ring_width(p, s, max_span, caps)
    wring = eca.periodic_word_int(word, width)
    extra = caps["q_max"] + caps["min_checks"]
    horizon = caps["proxy_horizon"]
    total_horizon = horizon + extra
    span_max = caps["molecule_span_max"]
    gap_min = caps["component_gap_min"]

    tested = molecules[: caps["max_proxy_species"]]
    proxy_truncated = len(molecules) > len(tested)
    cell_steps = 0
    records: List[Dict[str, object]] = []
    perturbation_outcomes = {
        "restored": 0,
        "decayed": 0,
        "spreading": 0,
        "other_persistent": 0,
        "unresolved": 0,
    }
    region_outcomes = dict(perturbation_outcomes)
    recruitment_outcomes = {
        "independent": 0,
        "resource_absorbed_same_object": 0,
        "transformed_to_known": 0,
        "co_present": 0,
        "annihilated": 0,
        "unresolved": 0,
    }
    neighbor_outcomes = {
        "regenerated_pair": 0,
        "single_survivor": 0,
        "lost": 0,
        "other": 0,
    }
    maintenance_checks = 0
    maintenance_failures = 0
    perturbation_tests = 0
    region_tests = 0
    neighbor_tests = 0
    recruitment_tests = 0
    reproduction_checks = 0
    duplication_count = 0

    def _sim_from_defect(e0: int, steps: int) -> List[int]:
        nonlocal cell_steps
        ys = _evolve_comoving(wring ^ e0, rule, s, width, steps)
        cell_steps += (steps + 1) * width
        return [y ^ wring for y in ys]

    for sid in tested:
        spec = vocabulary[sid]
        anchor = int(spec["anchor_residue"])
        mask = int(spec["phase_masks"][0])
        span = int(spec["max_span"])
        x = base0 + anchor
        e0 = eca.shift_int(mask, x, width)
        base_hist = _sim_from_defect(e0, total_horizon)

        # --- maintenance ---
        pers_ok = True
        for t in range(0, horizon + 1):
            maintenance_checks += 1
            sp = defect_span(base_hist[t])
            if base_hist[t] == 0 or sp is None or sp > span_max:
                pers_ok = False
                maintenance_failures += 1
        # Rigidity + canonical id reproduction (bounded tail from T).
        tail = base_hist[horizon:]
        rigid = detect_rigid(
            tail, width, caps["q_max"], 0, caps["min_checks"], span_max,
            caps["q_max"] * (abs(s) + 2),
        )
        signature_ok = False
        if rigid is not None:
            _, q, e = rigid
            re_spec = canonical_molecule(rule, bg, tail, 0, q, e, width)
            signature_ok = re_spec["id"] == sid
        maintenance_checks += 1
        if not signature_ok:
            maintenance_failures += 1

        # --- reproduction copy check (free evolution from one object) ---
        reproduction_checks += 1
        e_final = base_hist[horizon]
        components = defect_components(e_final, width, gap_min)
        copies = 0
        for cm in components:
            m = _match_mask_to_species(cm, {sid: spec}, p)
            if m is not None:
                copies += 1
        duplicated = copies >= 2
        if duplicated:
            duplication_count += 1

        # --- single-cell perturbations ---
        support = support_positions(e0, width)
        pert_cells = support[: caps["max_perturb_cells"]]
        pert_records = []
        for pos in pert_cells:
            perturbation_tests += 1
            hist = _sim_from_defect(e0 ^ (1 << pos), total_horizon)
            cls = _classify_proxy_state(
                rule, bg, hist, horizon, width, vocabulary, caps
            )
            if cls["outcome"] == "decayed":
                oc = "decayed"
            elif cls["outcome"] == "spreading":
                oc = "spreading"
            elif cls["outcome"] == "known_species" and cls["species"] == sid:
                oc = "restored"
            elif cls["outcome"] in ("known_species", "new_rigid"):
                oc = "other_persistent"
            else:
                oc = "unresolved"
            perturbation_outcomes[oc] += 1
            pert_records.append(
                {
                    "flip_cell": pos,
                    "classification": cls["outcome"],
                    "outcome": oc,
                    "species": cls.get("species"),
                }
            )

        # --- region damage (autonomous repair proxy) ---
        region_len = min(caps["region_perturb_len"], span)
        region_mask = ((1 << region_len) - 1) << x
        region_tests += 1
        hist = _sim_from_defect(e0 ^ region_mask, total_horizon)
        cls = _classify_proxy_state(rule, bg, hist, horizon, width, vocabulary, caps)
        if cls["outcome"] == "decayed":
            oc = "decayed"
        elif cls["outcome"] == "spreading":
            oc = "spreading"
        elif cls["outcome"] == "known_species" and cls["species"] == sid:
            oc = "restored"
        elif cls["outcome"] in ("known_species", "new_rigid"):
            oc = "other_persistent"
        else:
            oc = "unresolved"
        region_outcomes[oc] += 1
        autonomous_repair = oc == "restored"

        # --- neighbor repair proxy: two copies, damage left copy ---
        sep = ((span + caps["probe_gap"] + p - 1) // p) * p
        x2 = x + sep
        e0_pair = e0 | eca.shift_int(mask, x2, width)
        neighbor_tests += 1
        hist_pair = _sim_from_defect(e0_pair ^ (1 << x), total_horizon)
        comps_pair = defect_components(hist_pair[horizon], width, gap_min)
        n_original = 0
        for cm in comps_pair:
            if _match_mask_to_species(cm, {sid: spec}, p) is not None:
                n_original += 1
        if len(comps_pair) == 0:
            nb = "lost"
        elif n_original == 2 and len(comps_pair) == 2:
            nb = "regenerated_pair"
        elif n_original == 1:
            nb = "single_survivor"
        else:
            nb = "other"
        neighbor_outcomes[nb] += 1

        # --- recruitment proxy: exogenous single-cell resource to the right ---
        res_residue = caps["recruitment_resource_residue"]
        delta_min = span + caps["probe_gap"]
        delta = delta_min + ((res_residue - (x + delta_min)) % p)
        x_res = x + delta
        e0_res = e0 | (1 << x_res)
        recruitment_tests += 1
        hist_res = _sim_from_defect(e0_res, total_horizon)
        hist_res_alone = _sim_from_defect(1 << x_res, total_horizon)
        independent = all(
            hist_res[t] == (base_hist[t] ^ hist_res_alone[t])
            for t in range(0, total_horizon + 1)
        )
        if independent:
            rc = "independent"
        else:
            e_rt = hist_res[horizon]
            if e_rt == 0:
                rc = "annihilated"
            else:
                comps_res = defect_components(e_rt, width, gap_min)
                n_self = 0
                n_known = 0
                for cm in comps_res:
                    if _match_mask_to_species(cm, {sid: spec}, p) is not None:
                        n_self += 1
                    elif _match_mask_to_species(cm, vocabulary, p) is not None:
                        n_known += 1
                if len(comps_res) == 1 and n_self == 1:
                    rc = "resource_absorbed_same_object"
                elif n_self == 0 and n_known == len(comps_res):
                    rc = "transformed_to_known"
                elif n_self >= 1 and len(comps_res) >= 2:
                    rc = "co_present"
                else:
                    rc = "unresolved"
        recruitment_outcomes[rc] += 1

        records.append(
            {
                "species": sid,
                "anchor_residue": anchor,
                "span": span,
                "q": spec["q"],
                "lab_velocity": spec["lab_velocity"],
                "maintenance_persistent": pers_ok,
                "maintenance_signature_ok": signature_ok,
                "maintenance_components_at_T": len(components),
                "maintenance_copies_of_species": copies,
                "reproduction_duplication": duplicated,
                "perturbation_cells": pert_cells,
                "perturbation_records": pert_records,
                "region_damage_outcome": oc,
                "autonomous_repair": autonomous_repair,
                "neighbor_repair_outcome": nb,
                "recruitment_outcome": rc,
            }
        )

    # --- reaction-multiplicity reproduction proxy from the probe table ---
    amplification_rules = 0
    synthesis_rules = 0
    resolved_rule_count = 0
    for entry in probe_result["results"]:
        if entry["status"] not in ("annihilation", "emergent_known", "emergent_new"):
            continue
        resolved_rule_count += 1
        aid, bid = entry["pair"]
        in_counts: Dict[str, int] = {}
        for s_id in (aid, bid):
            in_counts[s_id] = in_counts.get(s_id, 0) + 1
        prods = entry["products"]
        amp = False
        syn = False
        for s_id, cnt in prods.items():
            if cnt > in_counts.get(s_id, 0):
                if in_counts.get(s_id, 0) >= 1:
                    amp = True
                else:
                    syn = True
        if amp:
            amplification_rules += 1
        if syn:
            synthesis_rules += 1

    return {
        "rule": rule,
        "background_id": bg["background_id"],
        "ring_width": width,
        "base0": base0,
        "species_tested": tested,
        "proxy_truncated": proxy_truncated,
        "records": records,
        "maintenance_checks": maintenance_checks,
        "maintenance_failures": maintenance_failures,
        "perturbation_tests": perturbation_tests,
        "perturbation_outcomes": perturbation_outcomes,
        "region_damage_tests": region_tests,
        "region_damage_outcomes": region_outcomes,
        "autonomous_repair_count": region_outcomes["restored"],
        "neighbor_repair_tests": neighbor_tests,
        "neighbor_repair_outcomes": neighbor_outcomes,
        "recruitment_tests": recruitment_tests,
        "recruitment_outcomes": recruitment_outcomes,
        "reproduction_checks": reproduction_checks,
        "duplication_count": duplication_count,
        "resolved_rule_count": resolved_rule_count,
        "amplification_rules": amplification_rules,
        "synthesis_rules": synthesis_rules,
        "proxy_cell_steps": cell_steps,
    }
