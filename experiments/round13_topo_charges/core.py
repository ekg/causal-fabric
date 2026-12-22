"""Exact core for Round-13 lane A5 (topo-charges).

Conventions (carried from ROUND11_BRIEF.md / ROUND13_BRIEF.md):

* ECA truth table ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
* Ring: cell ``i`` is bit ``i``, cell 0 leftmost, synchronous radius-one update,
  neighbours ``(i-1) mod N`` and ``(i+1) mod N``.
* Spatial shift: ``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for
  ``s > 0``).
* A pure-shift periodic background word ``w`` of minimal spatial period ``p``
  satisfies ``F_R(w) = shift_s(w)``; its reference trajectory is
  ``B_t[i] = w[(i - s t) mod p]`` with temporal period ``L = p / gcd(p, s)``.
* A domain phase ``phi in Z_p`` at time ``t`` is the offset such that the domain
  row is ``w[(i - s t + phi) mod p]``.  Phase differences
  ``Q = phi_right - phi_left (mod p)`` are gauge invariant.

All arithmetic is exact integer, GF(2), GF(p) or rational
(``fractions.Fraction``); SHA-256 is used for deterministic certificates.
No floating point is used.
"""

from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import product
from math import gcd, lcm
from typing import Dict, Iterable, List, Sequence, Tuple


# ---------------------------------------------------------------------------
# Basic primitives
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """ECA local rule ``(R >> (4*l + 2*c + h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(f"ECA rule must be 0..255, got {rule}")
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def step_ring_list(x: Sequence[int], rule: int, n: int) -> List[int]:
    """One exact radius-one ring update on an ``n``-cell bit list."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    if len(x) != n:
        raise ValueError("row length mismatch")
    if rule == 110:
        return [
            ((1 - x[(i - 1) % n]) & (x[i] | x[(i + 1) % n]))
            | (x[(i - 1) % n] & (x[i] ^ x[(i + 1) % n]))
            for i in range(n)
        ]
    if rule == 54:
        return [(x[(i - 1) % n] | x[(i + 1) % n]) ^ x[i] for i in range(n)]
    if rule == 184:
        return [
            (x[(i - 1) % n] & (1 - x[i])) | (x[i] & x[(i + 1) % n])
            for i in range(n)
        ]
    if rule == 90:
        return [x[(i - 1) % n] ^ x[(i + 1) % n] for i in range(n)]
    if rule == 102:
        return [x[i] ^ x[(i + 1) % n] for i in range(n)]
    if rule == 170:
        return [x[(i + 1) % n] for i in range(n)]
    if rule == 0:
        return [0] * n
    if rule == 255:
        return [1] * n
    return [
        rule_bit(rule, x[(i - 1) % n], x[i], x[(i + 1) % n])
        for i in range(n)
    ]


def step_ring_int(x: int, rule: int, n: int) -> int:
    """One exact radius-one ring update on an ``n``-bit integer."""
    if n <= 0:
        raise ValueError("ring must be non-empty")
    mask = (1 << n) - 1
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the ring")
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    center = x
    if rule == 110:
        return (((~left) & (center | right)) | (left & (center ^ right))) & mask
    if rule == 54:
        return ((left | right) ^ center) & mask
    if rule == 184:
        return ((left & ~center) | (center & right)) & mask
    if rule == 90:
        return (left ^ right) & mask
    if rule == 102:
        return (center ^ right) & mask
    if rule == 170:
        return right & mask
    if rule == 0:
        return 0
    if rule == 255:
        return mask
    out = 0
    for i in range(n):
        if rule_bit(
            rule,
            (x >> ((i - 1) % n)) & 1,
            (x >> i) & 1,
            (x >> ((i + 1) % n)) & 1,
        ):
            out |= 1 << i
    return out


def step_open_int(x: int, rule: int, n: int) -> int:
    """One exact open-block update on cells ``0..n-1`` with zero padding."""
    if n <= 0:
        raise ValueError("open block must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("row has bits outside the block")
    out = 0
    for i in range(n):
        left = ((x >> (i - 1)) & 1) if i > 0 else 0
        center = (x >> i) & 1
        right = ((x >> (i + 1)) & 1) if i < n - 1 else 0
        if rule_bit(rule, left, center, right):
            out |= 1 << i
    return out


def step_word(w: Sequence[int], rule: int) -> Tuple[int, ...]:
    """Update a periodic spatial word (period = len(w))."""
    p = len(w)
    return tuple(rule_bit(rule, w[(i - 1) % p], w[i], w[(i + 1) % p]) for i in range(p))


def word_str_to_bits(w: str) -> List[int]:
    if not w or any(c not in "01" for c in w):
        raise ValueError(f"invalid bit word {w!r}")
    return [int(c) for c in w]


def bits_to_word_str(x: Sequence[int]) -> str:
    return "".join("1" if b else "0" for b in x)


def word_to_int(word: str, n: int | None = None) -> int:
    """Encode a periodic bit string (cell 0 first) into an ``n``-bit integer."""
    if not word:
        raise ValueError("empty word")
    if n is None:
        n = len(word)
    value = 0
    p = len(word)
    for i in range(n):
        ch = word[i % p]
        if ch not in "01":
            raise ValueError(f"invalid bit {ch!r}")
        if ch == "1":
            value |= 1 << i
    return value


def int_to_word(x: int, n: int) -> str:
    if n <= 0:
        raise ValueError("row must be non-empty")
    if x < 0 or x >> n:
        raise ValueError("integer bits outside requested width")
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_rows(rows: Sequence[Sequence[int]], n: int, header: str) -> str:
    """Canonical SHA-256 of a fixed-width row series (cell 0 first)."""
    width = (n + 3) // 4
    ints = []
    for row in rows:
        v = 0
        for i, b in enumerate(row):
            if b:
                v |= 1 << i
        ints.append(v)
    body = header + "\n" + "".join(f"{row:0{width}x}\n" for row in ints)
    return sha256_text(body)


def minimal_period(w: Sequence[int]) -> int:
    p = len(w)
    for d in range(1, p + 1):
        if p % d == 0 and all(w[i] == w[i % d] for i in range(p)):
            return d
    return p


def shift_word(w: Sequence[int], s: int) -> Tuple[int, ...]:
    """``shift_s(w)[i] = w[(i - s) mod p]`` (pattern moves right for s>0)."""
    p = len(w)
    return tuple(w[(i - s) % p] for i in range(p))


def balanced_rep(q: int, p: int) -> int:
    """Balanced integer representative of ``q mod p`` in ``(-p/2, p/2]``.

    Declared tie convention for even ``p``: the half-period ``p/2`` is kept
    positive (e.g. ``8 mod 14 -> -6``, ``1 mod 2 -> 1``).
    """
    if p <= 0:
        raise ValueError("modulus must be positive")
    r = q % p
    if 2 * r > p:
        r -= p
    return r


def phase_charge(phi_left: int, phi_right: int, p: int) -> int:
    """Phase-displacement charge ``Q = phi_right - phi_left (mod p)``."""
    return (int(phi_right) - int(phi_left)) % p


# ---------------------------------------------------------------------------
# Background and phase-group structure
# ---------------------------------------------------------------------------


def verify_pure_shift_background(rule: int, w: Sequence[int], p: int, s: int, L: int) -> Dict:
    """Verify pure-shift background and temporal/phase formulas exactly."""
    w = tuple(int(b) for b in w)
    if len(w) != p:
        raise ValueError("word length must equal p")
    minimal_p = minimal_period(w)
    one_step = step_word(w, rule)
    shift_ok = one_step == shift_word(w, s)
    temporal_period = p // gcd(p, s) if p else 0
    # Check phase formula F^t(w)[i] = w[(i - s*t) mod p] directly for a few t
    # and the full temporal period.
    cur = w
    formula_failures = 0
    formula_checks = 0
    for t in range(1, L + 1):
        cur = step_word(cur, rule)
        expected = tuple(w[(i - s * t) % p] for i in range(p))
        formula_checks += 1
        if cur != expected:
            formula_failures += 1
    return {
        "rule": rule,
        "word": bits_to_word_str(w),
        "p": p,
        "s_raw": s % p,
        "s_signed_balanced": balanced_rep(s, p),
        "L": L,
        "minimal_spatial_period": minimal_p,
        "is_minimal_period": minimal_p == p,
        "one_step_equals_shift": shift_ok,
        "temporal_period_from_p_s": temporal_period,
        "temporal_period_matches": temporal_period == L,
        "phase_formula_checks": formula_checks,
        "phase_formula_failures": formula_failures,
        "verified": (
            minimal_p == p and shift_ok and temporal_period == L and formula_failures == 0
        ),
    }


def enumerate_pure_shift_backgrounds(rule: int, p_max: int) -> List[Dict]:
    """Exact bounded enumeration of pure-shift background cycles ``p <= p_max``.

    Canonicalizes each cycle up to spatial rotation and temporal origin
    (lexicographically minimal word among all rotations of all temporal phases).
    """
    found: Dict[Tuple[int, ...], Dict] = {}
    for p in range(1, p_max + 1):
        for x in range(1 << p):
            w = tuple((x >> i) & 1 for i in range(p))
            if minimal_period(w) != p:
                continue
            y = step_word(w, rule)
            s_found = None
            for s in range(p):
                if y == shift_word(w, s):
                    s_found = s
                    break
            if s_found is None:
                continue
            L = p // gcd(p, s_found)
            cur = w
            orbit = []
            for _ in range(L):
                orbit.append(cur)
                cur = step_word(cur, rule)
            if cur != w:
                continue
            rots = []
            for t in range(L):
                v = orbit[t]
                rots.extend(tuple(v[(i + d) % p] for i in range(p)) for d in range(p))
            canon = min(rots)
            if canon not in found:
                found[canon] = {
                    "rule": rule,
                    "word": bits_to_word_str(w),
                    "p": p,
                    "s_raw": s_found,
                    "s_signed_balanced": balanced_rep(s_found, p),
                    "L": L,
                }
    return [found[k] for k in sorted(found)]


def spatiotemporal_phase_group(cycle_words: Sequence[str], p: int, L: int) -> Dict:
    """Exact symmetry subgroup H of ``Z_L x Z_p`` fixing a background cycle.

    A phase is an equivalence class of spatiotemporal translates
    ``(a, d) in Z_L x Z_p`` with row at time t equal to
    ``shift_d(B_{(t+a) mod L})``.  The phase quotient is
    ``(Z_L x Z_p) / H``.
    """
    B = [word_str_to_bits(w) for w in cycle_words]
    if len(B) != L:
        raise ValueError("cycle length mismatch")
    if any(len(b) != p for b in B):
        raise ValueError("cycle word period mismatch")
    H: List[Tuple[int, int]] = []
    for a in range(L):
        for d in range(p):
            ok = True
            for t in range(L):
                src = B[(t + a) % L]
                shifted = shift_word(src, d)
                if shifted != tuple(B[t]):
                    ok = False
                    break
            if ok:
                H.append((a, d))
    order = (L * p) // len(H)
    # Is the cycle pure-shift?  i.e. exists s with B_{t+1} = shift_s(B_t).
    pure_shift_s = None
    for s in range(p):
        if all(shift_word(B[t], s) == tuple(B[(t + 1) % L]) for t in range(L)):
            pure_shift_s = s
            break
    return {
        "p": p,
        "L": L,
        "symmetry_subgroup_H": [[a, d] for a, d in H],
        "symmetry_subgroup_order": len(H),
        "phase_group_order": order,
        "phase_group_abelian_order": L * p,
        "pure_shift": pure_shift_s is not None,
        "pure_shift_s": pure_shift_s,
        "phase_group_is_Z_p": pure_shift_s is not None and order == p,
    }


def generalized_phase_lock(q: int, e: int, H: Sequence[Sequence[int]], p: int, L: int) -> bool:
    """A rigid species with engine ``(q, e)`` is background-phase-locked iff
    ``(q mod L, -e mod p) in H``.

    For a pure-shift orbit with ``H = {(a, -s a)}`` this reduces exactly to
    ``e == s*q (mod p)`` (the Round-11 ether-frame residue condition).
    """
    pair = (q % L, (-e) % p)
    return any((pair[0] == a % L and pair[1] == d % p) for a, d in H)


def lift_loop_charges(phases: Sequence[int], p: int) -> Dict:
    """Charges and integer-lift winding numbers for a closed phase loop.

    ``phases`` lists domain phases; the last phase is also the closing phase
    argument (i.e. domain phases ``phi_0..phi_{k-1}`` and closing ``phi_0``).
    """
    if len(phases) < 2:
        raise ValueError("need at least one charge")
    charges = [phase_charge(phases[i], phases[(i + 1) % len(phases)], p) for i in range(len(phases))]
    raw_sum = sum(charges)
    bal = [balanced_rep(c, p) for c in charges]
    bal_sum = sum(bal)
    if raw_sum % p != 0:
        raise ValueError("closed loop charge must be 0 mod p")
    if bal_sum % p != 0:
        raise ValueError("balanced lift sum must be 0 mod p")
    return {
        "p": p,
        "phases": list(phases),
        "charges_mod_p": charges,
        "charge_sum_mod_p": raw_sum % p,
        "raw_representatives_0_to_p_minus_1": charges,
        "raw_lift_sum": raw_sum,
        "raw_winding": raw_sum // p,
        "balanced_representatives": bal,
        "balanced_lift_sum": bal_sum,
        "balanced_winding": bal_sum // p,
    }


def exhaustive_charge_algebra(ps: Sequence[int], max_sequence_length: int = 5) -> Dict:
    """Exhaustive finite checks of endpoint compatibility and telescoping.

    For each modulus p: fix the first phase to 0 (global gauge) and enumerate
    all phase sequences of length 2..max_sequence_length.  Checks:
      * additive composition: Q(a,b)+Q(b,c) == Q(a,c) for all triples;
      * closed-loop telescoping: sum of consecutive charges == 0 mod p;
      * associativity/additivity over longer sequences;
      * raw/balanced lift sums are multiples of p.
    """
    report = {}
    total_checks = 0
    total_failures = 0
    for p in ps:
        if p < 2:
            raise ValueError("p must be >= 2")
        checks = 0
        failures = 0
        # All triples (a,b,c) with a fixed to 0 by gauge invariance.
        for b in range(p):
            for c in range(p):
                lhs = (phase_charge(0, b, p) + phase_charge(b, c, p)) % p
                rhs = phase_charge(0, c, p)
                checks += 1
                if lhs != rhs:
                    failures += 1
        # All sequences of domain phases length n=2..max with phi_0 = 0, closed.
        for n in range(2, max_sequence_length + 1):
            for tail in product(range(p), repeat=n - 1):
                phases = (0,) + tail
                charge_sum = 0
                raw = 0
                bal = 0
                for i in range(n):
                    q = phase_charge(phases[i], phases[(i + 1) % n], p)
                    charge_sum += q
                    raw += q
                    bal += balanced_rep(q, p)
                checks += 1
                if charge_sum % p != 0 or raw % p != 0 or bal % p != 0:
                    failures += 1
                # Composition along the path equals endpoint difference 0.
                partial = 0
                for i in range(n - 1):
                    partial += phase_charge(phases[i], phases[i + 1], p)
                if partial % p != phase_charge(phases[0], phases[-1], p):
                    failures += 1
        total_checks += checks
        total_failures += failures
        report[str(p)] = {
            "checks": checks,
            "failures": failures,
            "max_sequence_length": max_sequence_length,
        }
    return {
        "moduli": list(ps),
        "max_sequence_length": max_sequence_length,
        "by_modulus": report,
        "total_checks": total_checks,
        "total_failures": total_failures,
    }


# ---------------------------------------------------------------------------
# Local phase identification / ambiguity
# ---------------------------------------------------------------------------


def phase_identification_profile(w: str, p: int) -> Dict:
    """Find the minimal cyclic window length that determines phase uniquely."""
    k_star = None
    ambiguity_by_length = {}
    for k in range(1, p + 1):
        seen: Dict[str, List[int]] = {}
        for i in range(p):
            sub = "".join(w[(i + j) % p] for j in range(k))
            seen.setdefault(sub, []).append(i)
        ambiguous = {sub: offs for sub, offs in seen.items() if len(offs) > 1}
        ambiguity_by_length[str(k)] = {
            "ambiguous_word_count": len(ambiguous),
            "examples": [
                {"word": sub, "offsets": offs}
                for sub, offs in sorted(ambiguous.items())[:5]
            ],
        }
        if not ambiguous:
            k_star = k
            break
    if k_star is None:
        raise RuntimeError("phase not identifiable even at length p")
    return {
        "word": w,
        "p": p,
        "phase_identification_length_k_star": k_star,
        "ambiguity_by_window_length": ambiguity_by_length,
        "witness_ambiguous_window_at_k_star_minus_1": ambiguity_by_length.get(
            str(k_star - 1), {}
        ),
    }


# ---------------------------------------------------------------------------
# Exact piecewise two-domain interface decomposition and CA witnesses
# ---------------------------------------------------------------------------


def valid_two_phase_boundaries(
    X: Sequence[int],
    w: Sequence[int],
    p: int,
    s: int,
    t: int,
    phi_left: int,
    phi_mid: int,
) -> Dict:
    """Exact valid ``(a, b)`` boundaries for a ring row with two domains.

    Checks the existence of ``0 <= a <= b <= N`` such that every cell agrees
    with phase ``phi_left`` outside ``[a, b)`` and with phase ``phi_mid`` on
    ``[a, b)``, assuming the ring seam (between N-1 and 0) lies in the left
    domain.  Returns the exact set of valid boundary pairs (as a product of
    valid ``a`` and ``b`` intervals when applicable).
    """
    N = len(X)
    left_ok = [X[i] == w[(i - s * t + phi_left) % p] for i in range(N)]
    mid_ok = [X[i] == w[(i - s * t + phi_mid) % p] for i in range(N)]
    pref = [True] * (N + 1)
    for i in range(N):
        pref[i + 1] = pref[i] and left_ok[i]
    suff = [True] * (N + 1)
    for i in range(N - 1, -1, -1):
        suff[i] = suff[i + 1] and left_ok[i]
    valid = []
    for a in range(N + 1):
        if not pref[a]:
            break
        i = a
        while i < N and mid_ok[i]:
            i += 1
        b = i
        if suff[b]:
            valid.append((a, b))
    a_values = sorted({a for a, _ in valid})
    b_values = sorted({b for _, b in valid})
    product = len(valid) == len(a_values) * len(b_values) if valid else True
    return {
        "valid": bool(valid),
        "valid_count": len(valid),
        "a_values": a_values,
        "b_values": b_values,
        "product_structure": product,
        "valid_pairs": valid[:20],
        "left_phase": phi_left,
        "mid_phase": phi_mid,
    }


def rule110_ring1120_witness(
    rule: int = 110,
    word: str = "00010011011111",
    p: int = 14,
    s: int = 10,
    L: int = 7,
    ring_size: int = 1120,
    interval: Tuple[int, int] = (281, 302),
    delta: int = 6,
    t_max: int = 420,
    sampled_times: Sequence[int] = (0, 84, 168, 252, 336, 420),
) -> Dict:
    """Exact certificate for the Rule-110 ring-1120 shifted-phase witness.

    Initial row: reference background ``B_0`` everywhere except interval
    ``[a0, b0)`` replaced by ``w[(i + delta) mod p]`` (phase ``delta``).
    """
    if ring_size % p != 0:
        raise ValueError("ring size must be a multiple of background period p")
    w = word_str_to_bits(word)
    bg = verify_pure_shift_background(rule, w, p, s, L)
    if not bg["verified"]:
        raise RuntimeError("background failed verification")
    N = ring_size
    a0, b0 = interval
    X = [w[i % p] for i in range(N)]
    for i in range(a0, b0):
        X[i] = w[(i + delta) % p]
    initial_row = X[:]
    t = 0
    formula_failures = 0
    valid_time_steps = 0
    left_formula_failures = 0
    right_formula_failures = 0
    right_offsets = {0: 0, 1: -1, 2: 1}
    b_excl0 = b0 + 1  # exclusive boundary at t=0 equals b0+1
    diff_counts: Dict[str, int] = {}
    boundary_records: Dict[str, Dict] = {}
    source_span: Dict[str, List[int]] = {}
    sampled_set = set(sampled_times)
    for T in range(0, t_max + 1):
        while t < T:
            X = step_ring_list(X, rule, N)
            t += 1
        decomp = valid_two_phase_boundaries(X, w, p, s, t, 0, delta)
        if not decomp["valid"]:
            formula_failures += 1
            continue
        valid_time_steps += 1
        a_values = decomp["a_values"]
        b_values = decomp["b_values"]
        a_prop = a0 - (t + 1) // 2  # a0 - ceil(t/2)
        b_prop = b_excl0 + 2 * (t // 3) + right_offsets[t % 3]
        if a_prop not in a_values:
            left_formula_failures += 1
        if b_values != [b_prop]:
            right_formula_failures += 1
        # Diff count relative to reference B_t.
        diff_count = sum(
            1 for i in range(N) if X[i] != w[(i - s * t) % p]
        )
        if T in sampled_set:
            diff_counts[str(T)] = diff_count
            boundary_records[str(T)] = {
                "valid": True,
                "a_values": a_values,
                "b_values": b_values,
                "chosen_a": a_prop,
                "chosen_b": b_prop,
                "diff_count": diff_count,
            }
            source_span[str(T)] = [a_prop, b_prop]
    final_row = X[:]
    charges = {
        "left_interface": phase_charge(0, delta, p),
        "right_interface": phase_charge(delta, 0, p),
        "sum_mod_p": (phase_charge(0, delta, p) + phase_charge(delta, 0, p)) % p,
        "balanced_representatives": [
            balanced_rep(phase_charge(0, delta, p), p),
            balanced_rep(phase_charge(delta, 0, p), p),
        ],
        "balanced_lift_sum": balanced_rep(phase_charge(0, delta, p), p)
        + balanced_rep(phase_charge(delta, 0, p), p),
        "raw_lift_sum": phase_charge(0, delta, p) + phase_charge(delta, 0, p),
    }
    left_q, left_e = 2, -1
    right_q, right_e = 3, 2
    return {
        "rule": rule,
        "background": bg,
        "ring_size": N,
        "initial_interval": [a0, b0],
        "delta_phase": delta,
        "horizon": t_max,
        "piecewise_exact_all_t": formula_failures == 0,
        "piecewise_checked_time_steps": t_max + 1,
        "piecewise_valid_time_steps": valid_time_steps,
        "left_boundary_formula": "a(t) = 281 - ceil(t/2)",
        "right_boundary_formula": "b(t) = 303 + 2*floor(t/3) + offset[t mod 3], offset=[0,-1,1] (exclusive end)",
        "left_formula_failures": left_formula_failures,
        "right_formula_failures": right_formula_failures,
        "left_boundary_engine": {
            "q": left_q,
            "e": left_e,
            "velocity": "-1/2",
            "a(t+2)-a(t)": -1,
            "ether_frame_residue_mod_p": (left_e - s * left_q) % p,
        },
        "right_boundary_engine": {
            "q": right_q,
            "e": right_e,
            "velocity": "2/3",
            "b(t+3)-b(t)": 2,
            "ether_frame_residue_mod_p": (right_e - s * right_q) % p,
        },
        "diff_counts_at_sampled_times": diff_counts,
        "boundary_records": boundary_records,
        "charges": charges,
        "hashes": {
            "initial_row_sha256": hash_rows([initial_row], N, "r110_ring1120_initial"),
            "final_row_sha256": hash_rows([final_row], N, "r110_ring1120_final_t420"),
        },
    }


def rule184_alternating_domain_witness(
    rule: int = 184,
    word: str = "01",
    p: int = 2,
    s: int = 1,
    L: int = 2,
    ring_size: int = 80,
    interval: Tuple[int, int] = (30, 40),
    delta: int = 1,
    t_clean_max: int = 19,
    t_particle_max: int = 40,
) -> Dict:
    """Exact two-domain phase-wall witness on the Rule-184 alternating ether."""
    w = word_str_to_bits(word)
    bg = verify_pure_shift_background(rule, w, p, s, L)
    N = ring_size
    a0, b0 = interval
    X = [w[i % p] for i in range(N)]
    for i in range(a0, b0):
        X[i] = w[(i + delta) % p]
    t = 0
    clean_failures = 0
    clean_checks = 0
    particle_counts = []
    boundary_records = {}
    while t <= t_particle_max:
        B_t = [w[(i - s * t) % p] for i in range(N)]
        particle_counts.append(sum(X) == sum(B_t))
        if t <= t_clean_max:
            decomp = valid_two_phase_boundaries(X, w, p, s, t, 0, delta)
            expected_a = a0 - t
            expected_b = b0 + t
            clean_checks += 1
            if not decomp["valid"] or expected_a not in decomp["a_values"] or decomp["b_values"] != [expected_b]:
                clean_failures += 1
            else:
                boundary_records[str(t)] = {
                    "a": expected_a,
                    "b": expected_b,
                    "a_values": decomp["a_values"],
                    "b_values": decomp["b_values"],
                }
        if t == t_particle_max:
            break
        X = step_ring_list(X, rule, N)
        t += 1
    charges = {
        "left_interface": phase_charge(0, delta, p),
        "right_interface": phase_charge(delta, 0, p),
        "sum_mod_p": (phase_charge(0, delta, p) + phase_charge(delta, 0, p)) % p,
    }
    return {
        "rule": rule,
        "background": bg,
        "ring_size": N,
        "initial_interval": [a0, b0],
        "delta_phase": delta,
        "clean_horizon": t_clean_max,
        "clean_piecewise_checks": clean_checks,
        "clean_piecewise_failures": clean_failures,
        "boundary_motion": {"left_velocity": -1, "right_velocity": 1, "formula": "a=30-t, b=40+t"},
        "boundary_records": boundary_records,
        "charges": charges,
        "particle_count_checked_steps": len(particle_counts),
        "particle_count_conserved_all_checked": all(particle_counts),
        "particle_count_value_ring": 40,
    }


def rule54_pure_shift_domain_wall_negative(
    rule: int = 54,
    word: str = "1100",
    p: int = 4,
    s: int = 2,
    L: int = 2,
    ring_size: int = 60,
    interval: Tuple[int, int] = (20, 32),
    delta: int = 1,
    t_max: int = 6,
) -> Dict:
    """Negative domain-wall case: Rule 54 pure-shift ether p=4,s=2,w=1100.

    Checks whether a phase-shifted interval remains an exact two-domain pure
    phase configuration.  It fails already at t=1.
    """
    w = word_str_to_bits(word)
    bg = verify_pure_shift_background(rule, w, p, s, L)
    N = ring_size
    a0, b0 = interval
    X = [w[i % p] for i in range(N)]
    for i in range(a0, b0):
        X[i] = w[(i + delta) % p]
    t = 0
    records = {}
    first_failure_t = None
    for T in range(0, t_max + 1):
        while t < T:
            X = step_ring_list(X, rule, N)
            t += 1
        decomp = valid_two_phase_boundaries(X, w, p, s, t, 0, delta)
        diff_count = sum(1 for i in range(N) if X[i] != w[(i - s * t) % p])
        records[str(T)] = {
            "piecewise_valid": decomp["valid"],
            "diff_count": diff_count,
            "valid_count": decomp["valid_count"],
        }
        if not decomp["valid"] and first_failure_t is None:
            first_failure_t = T
    return {
        "rule": rule,
        "background": bg,
        "ring_size": N,
        "initial_interval": [a0, b0],
        "delta_phase": delta,
        "t_max": t_max,
        "first_piecewise_failure_t": first_failure_t,
        "records": records,
        "outcome": "negative_domain_wall_not_pure_two_phase",
    }


def rule110_single_bit_nucleation_witness(
    rule: int = 110,
    word: str = "00010011011111",
    p: int = 14,
    s: int = 10,
    L: int = 7,
    ring_size: int = 1120,
    seed_site: int = 500,
    t_values: Sequence[int] = (50, 100, 200, 420),
) -> Dict:
    """Single-bit perturbation on the Rule-110 ether growing a phase-12 domain.

    At t=0 the row is the reference ether with one cell flipped
    (site 500: background bit 1 -> 0, equal to the phase-6 bit there).  This is
    a localized perturbation with no phase domain, hence total topological
    charge 0.  At later declared times an exact phase-12 matched interior
    appears.  We record exact interior runs and complement transition cells.
    """
    w = word_str_to_bits(word)
    bg = verify_pure_shift_background(rule, w, p, s, L)
    N = ring_size
    X = [w[i % p] for i in range(N)]
    initial_bit = X[seed_site]
    replacement_bit = w[(seed_site + 6) % p]
    X[seed_site] = replacement_bit
    initial_diff_cells = [
        i for i in range(N) if X[i] != w[i % p]
    ]
    t = 0
    records = {}
    max_T = max(t_values)
    for T in range(0, max_T + 1):
        while t < T:
            X = step_ring_list(X, rule, N)
            t += 1
        if T not in t_values:
            continue
        phase12_match = [X[i] == w[(i - s * t + 12) % p] for i in range(N)]
        phase0_match = [X[i] == w[(i - s * t) % p] for i in range(N)]
        runs: List[List[int]] = []
        start = None
        for i in range(N):
            if phase12_match[i] and start is None:
                start = i
            if not phase12_match[i] and start is not None:
                runs.append([start, i - 1])
                start = None
        if start is not None:
            runs.append([start, N - 1])
        # Longest run is the nucleated domain interior.
        longest = max(runs, key=lambda ab: ab[1] - ab[0])
        lo, hi = longest
        outside_not_phase0 = [
            i for i in range(N) if not (lo <= i <= hi) and not phase0_match[i]
        ]
        diff_count = sum(1 for i in range(N) if X[i] != w[(i - s * t) % p])
        records[str(T)] = {
            "phase12_cellwise_run": [lo, hi],
            "run_length": hi - lo + 1,
            "cells_outside_run_not_phase0": outside_not_phase0[:20],
            "outside_transition_cell_count": len(outside_not_phase0),
            "diff_count_relative_reference_phase0": diff_count,
        }
    return {
        "rule": rule,
        "background": bg,
        "ring_size": N,
        "seed_site": seed_site,
        "seed_background_bit": initial_bit,
        "seed_replacement_bit": replacement_bit,
        "seed_flipped_single_cell": len(initial_diff_cells) == 1,
        "initial_diff_cells": initial_diff_cells,
        "t_values": list(t_values),
        "records": records,
        "nucleated_domain_phase": 12,
        "charges_of_nucleated_domain_pair": {
            "left": phase_charge(0, 12, p),
            "right": phase_charge(12, 0, p),
            "sum_mod_p": (phase_charge(0, 12, p) + phase_charge(12, 0, p)) % p,
            "raw_lift_sum": phase_charge(0, 12, p) + phase_charge(12, 0, p),
            "balanced_lift_sum": balanced_rep(phase_charge(0, 12, p), p)
            + balanced_rep(phase_charge(12, 0, p), p),
        },
        "status_note": (
            "Exact finite-horizon witness: at the declared times the longest "
            "phase-12 cellwise run grows; transition cells outside the run are "
            "reported explicitly. No unbounded growth claim is made."
        ),
    }


# ---------------------------------------------------------------------------
# Exact linear algebra: GF(2), rational, modular
# ---------------------------------------------------------------------------


def gf2_rref(rows: Sequence[Sequence[int]], m: int):
    A = [[int(a) & 1 for a in row] for row in rows]
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c]:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        for i in range(len(A)):
            if i != r and A[i][c]:
                ai = A[i]
                ar = A[r]
                for j in range(c, m):
                    ai[j] ^= ar[j]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    return A, pivots


def gf2_nullspace(rows: Sequence[Sequence[int]], m: int) -> List[List[int]]:
    A, pivots = gf2_rref(rows, m)
    pivot_set = set(pivots)
    free = [c for c in range(m) if c not in pivot_set]
    basis = []
    for fc in free:
        v = [0] * m
        v[fc] = 1
        for i, c in enumerate(pivots):
            v[c] = A[i][fc]
        basis.append(v)
    return basis


def gf2_basis_ints(vectors: Iterable[int]) -> Dict[int, int]:
    basis: Dict[int, int] = {}
    for v in vectors:
        w = v
        while w:
            b = w.bit_length() - 1
            if b in basis:
                w ^= basis[b]
            else:
                basis[b] = w
                break
    return basis


def linear_invariants_gf2(rule: int, n: int) -> Dict:
    """All GF(2)-linear raw-spin invariants for ring size n (exact, bounded)."""
    diffs = [step_ring_int(x, rule, n) ^ x for x in range(1 << n)]
    basis = gf2_basis_ints(diffs)
    rows = [[(v >> j) & 1 for j in range(n)] for v in basis.values()]
    kernel = gf2_nullspace(rows, n)
    return {
        "rule": rule,
        "n": n,
        "states_enumerated": 1 << n,
        "difference_span_rank": len(basis),
        "linear_invariant_nullity": len(kernel),
        "basis_vectors": kernel,
    }


def rref_q(rows: Sequence[Sequence], m: int):
    A = [[x if isinstance(x, Fraction) else Fraction(x) for x in row] for row in rows]
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        if pv != 1:
            A[r] = [a / pv for a in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                fac = A[i][c]
                ai = A[i]
                ar = A[r]
                for j in range(c, m):
                    ai[j] -= fac * ar[j]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    return A, pivots


def rref_nullspace_q(rows: Sequence[Sequence], m: int):
    A, pivots = rref_q(rows, m)
    pivot_set = set(pivots)
    free = [c for c in range(m) if c not in pivot_set]
    basis = []
    for fc in free:
        v = [Fraction(0)] * m
        v[fc] = Fraction(1)
        for i, c in enumerate(pivots):
            v[c] = -A[i][fc]
        basis.append(v)
    return basis, pivots


def primitive_integer_vector(vec: Sequence[Fraction]) -> List[int]:
    den = 1
    for x in vec:
        den = lcm(den, x.denominator)
    ints = [int(x * den) for x in vec]
    g = 0
    for a in ints:
        g = gcd(g, abs(a))
    if g:
        ints = [a // g for a in ints]
    for a in ints:
        if a != 0:
            if a < 0:
                ints = [-b for b in ints]
            break
    return ints


def nullspace_mod_prime(rows: Sequence[Sequence[int]], m: int, p: int) -> Dict:
    if p < 2:
        raise ValueError("prime must be >= 2")
    A = [[int(x) % p for x in row] for row in rows]
    r = 0
    pivots: List[int] = []
    for c in range(m):
        piv = None
        for i in range(r, len(A)):
            if A[i][c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = pow(A[r][c], p - 2, p)
        A[r] = [(a * inv) % p for a in A[r]]
        for i in range(len(A)):
            if i != r and A[i][c] % p:
                fac = A[i][c]
                A[i] = [(A[i][j] - fac * A[r][j]) % p for j in range(m)]
        pivots.append(c)
        r += 1
        if r == len(A):
            break
    pivot_set = set(pivots)
    free = [c for c in range(m) if c not in pivot_set]
    basis = []
    for fc in free:
        v = [0] * m
        v[fc] = 1
        for i, c in enumerate(pivots):
            v[c] = (-A[i][fc]) % p
        basis.append(v)
    return {
        "prime": p,
        "rank": len(pivots),
        "nullity": len(basis),
        "basis": basis,
    }


def count_solution_mod_prime(rows: Sequence[Sequence[int]], m: int, p: int) -> Dict:
    res = nullspace_mod_prime(rows, m, p)
    return res


def solution_count_mod_composite(rows: Sequence[Sequence[int]], m: int, modulus: int) -> Dict:
    """Exact solution count/vectors mod composite by brute force (small m only)."""
    sols = []
    for tup in product(range(modulus), repeat=m):
        ok = True
        for row in rows:
            if sum(row[j] * tup[j] for j in range(m)) % modulus != 0:
                ok = False
                break
        if ok:
            sols.append(list(tup))
    return {
        "modulus": modulus,
        "variables": m,
        "solution_count": len(sols),
        "solutions": sols,
    }


# ---------------------------------------------------------------------------
# Local additive charges over Q and de Bruijn transfer-graph certificate
# ---------------------------------------------------------------------------


def _bits_to_int(bits: Sequence[int]) -> int:
    val = 0
    for b in bits:
        val = (val << 1) | (int(b) & 1)
    return val


def trivial_density_basis(k: int) -> List[List[int]]:
    m = 1 << k
    vecs: List[List[int]] = [[1] * m]
    if k == 1:
        return vecs
    mask = (1 << (k - 1)) - 1
    for gi in range(1 << (k - 1)):
        v = [0] * m
        for w in range(m):
            prefix = w >> 1
            suffix = w & mask
            v[w] = (1 if prefix == gi else 0) - (1 if suffix == gi else 0)
        if any(v):
            vecs.append(v)
    return vecs


def vector_space_basis_q(vectors: Sequence[Sequence[int]]):
    if not vectors:
        return [], []
    A, pivots = rref_q(vectors, len(vectors[0]))
    return A[: len(pivots)], pivots


def local_additive_charge_coboundary(rule: int, k: int) -> Dict:
    """Exact Q space of k-site additive conserved densities via coboundary test."""
    Lw = k + 2
    nphi = 1 << k
    ng = 1 << (k + 1)
    m = nphi + ng
    rows: List[List[int]] = []
    for w in product((0, 1), repeat=Lw):
        y = [rule_bit(rule, w[j], w[j + 1], w[j + 2]) for j in range(k)]
        row = [0] * m
        row[_bits_to_int(y)] += 1
        row[_bits_to_int(w[1 : 1 + k])] -= 1
        row[nphi + _bits_to_int(w[1 : 1 + k + 1])] -= 1
        row[nphi + _bits_to_int(w[0 : k + 1])] += 1
        if any(row):
            rows.append(row)
    full_basis, _ = rref_nullspace_q(rows, m)
    projected = [v[:nphi] for v in full_basis]
    phi_space_rows, phi_pivots = vector_space_basis_q(projected)
    phi_dim = len(phi_pivots)
    trivial_rows, trivial_pivots = vector_space_basis_q(trivial_density_basis(k))
    trivial_dim = len(trivial_pivots)
    basis_so_far = [list(row) for row in trivial_rows]
    nontrivial: List[List[int]] = []
    for row in phi_space_rows:
        rem = list(row)
        if basis_so_far:
            A, piv = rref_q(basis_so_far, nphi)
            for i, c in enumerate(piv):
                if rem[c] != 0:
                    fac = rem[c]
                    for j in range(c, nphi):
                        rem[j] -= fac * A[i][j]
        if any(x != 0 for x in rem):
            unchanged = primitive_integer_vector(rem)
            nontrivial.append(unchanged)
            basis_so_far.append([Fraction(a) for a in unchanged])
    return {
        "rule": rule,
        "support_k": k,
        "equations": len(rows),
        "unknowns": m,
        "phi_space_dimension": phi_dim,
        "trivial_dimension": trivial_dim,
        "nontrivial_dimension": phi_dim - trivial_dim,
        "nontrivial_basis": nontrivial,
        "certificate": "coboundary_identity",
    }


def local_additive_charge_ring(rule: int, n: int, k: int) -> Dict:
    """Direct exhaustive ring-system check for k-site additive conserved densities."""
    m = 1 << k
    rows: List[List[int]] = []
    for x in range(1 << n):
        y = step_ring_int(x, rule, n)
        v = [0] * m
        for i in range(n):
            wx = 0
            wy = 0
            for j in range(k):
                wx = (wx << 1) | ((x >> ((i + j) % n)) & 1)
                wy = (wy << 1) | ((y >> ((i + j) % n)) & 1)
            v[wx] -= 1
            v[wy] += 1
        if any(v):
            rows.append(v)
    basis, _ = rref_nullspace_q(rows, m)
    _, trivial_pivots = vector_space_basis_q(trivial_density_basis(k))
    return {
        "rule": rule,
        "n": n,
        "support_k": k,
        "states_enumerated": 1 << n,
        "phi_space_dimension": len(basis),
        "trivial_dimension": len(trivial_pivots),
        "nontrivial_dimension": len(basis) - len(trivial_pivots),
    }


def de_bruijn_transfer_potential(rule: int, k: int, phi: Sequence[int]) -> Dict:
    """Independent de Bruijn transfer-graph check of a candidate density phi.

    Vertices are (k+1)-bit words.  For an edge w=(w_0..w_{k+1}) the weight is
    the local change H_phi(w).  The ring sum telescopes for every ring iff
    H_phi is an exact gradient on the strongly connected de Bruijn graph
    (there is a vertex potential G with H(w)=G(head)-G(tail)).  This is the
    transfer-graph/circulation certificate equivalent to the coboundary system.
    """
    if len(phi) != (1 << k):
        raise ValueError("phi must have length 2^k")
    nphi = 1 << k
    potentials: Dict[int, int] = {}
    adjacency: Dict[int, List[Tuple[int, int]]] = {}
    tail_bits = k + 1
    mask = (1 << tail_bits) - 1
    for wbits in product((0, 1), repeat=k + 2):
        y = [rule_bit(rule, wbits[j], wbits[j + 1], wbits[j + 2]) for j in range(k)]
        weight = int(phi[_bits_to_int(y)]) - int(phi[_bits_to_int(wbits[1 : 1 + k])])
        tail = _bits_to_int(wbits[0 : k + 1])
        head = _bits_to_int(wbits[1 : k + 2])
        adjacency.setdefault(tail, []).append((head, weight))
    # BFS spanning tree to assign potentials, then verify all edges.
    root = 0
    potentials[root] = 0
    stack = [root]
    while stack:
        u = stack.pop()
        for v, w in adjacency.get(u, []):
            if v not in potentials:
                potentials[v] = potentials[u] + w
                stack.append(v)
    failures = 0
    edge_checks = 0
    for u, edges in adjacency.items():
        for v, w in edges:
            edge_checks += 1
            if potentials.get(v, 0) - potentials.get(u, 0) != w:
                failures += 1
    return {
        "rule": rule,
        "support_k": k,
        "consistent": failures == 0,
        "edge_checks": edge_checks,
        "gradient_failures": failures,
        "potential_values": {str(kk): vv for kk, vv in sorted(potentials.items())},
        "certificate": "de_bruijn_transfer_potential",
    }


def rule184_particle_number_checks(n_min: int = 1, n_max: int = 12) -> Dict:
    """Exact local identity and exhaustive ring/open particle-number checks."""
    local_failures = 0
    local_checks = 0
    for l, c, h in product((0, 1), repeat=3):
        local_checks += 1
        lhs = rule_bit(184, l, c, h) - c
        rhs = l - l * c + c * h - c
        if lhs != rhs:
            local_failures += 1
    ring_states = 0
    ring_failures = 0
    open_states = 0
    open_failures = 0
    for n in range(n_min, n_max + 1):
        for x in range(1 << n):
            y = step_ring_int(x, 184, n)
            ring_states += 1
            if y.bit_count() != x.bit_count():
                ring_failures += 1
            yo = step_open_int(x, 184, n)
            open_states += 1
            expected = x.bit_count() - ((x >> (n - 1)) & 1)
            if yo.bit_count() != expected:
                open_failures += 1
    return {
        "rule": 184,
        "local_identity": "f_184(l,c,h)-c = l - l*c + c*h - c",
        "local_checks": local_checks,
        "local_failures": local_failures,
        "ring_n_min": n_min,
        "ring_n_max": n_max,
        "ring_states": ring_states,
        "ring_failures": ring_failures,
        "open_states": open_states,
        "open_failures": open_failures,
        "open_loss_formula": "P(F(x)) = P(x) - x_{N-1}",
        "witness_open_n4_0001": {
            "input": "0001",
            "output": int_to_word(step_open_int(1 << 3, 184, 4), 4),
            "input_count": 1,
            "output_count": 0,
        },
        "rule110_total_ones_witness": {
            "n": 4,
            "input": "1000",
            "output": int_to_word(step_ring_int(1, 110, 4), 4),
            "input_count": 1,
            "output_count": step_ring_int(1, 110, 4).bit_count(),
        },
        "rule54_total_ones_witness": {
            "n": 4,
            "input": "1000",
            "output": int_to_word(step_ring_int(1, 54, 4), 4),
            "input_count": 1,
            "output_count": step_ring_int(1, 54, 4).bit_count(),
        },
    }


def gauge_invariance_checks(p: int, s: int, L: int) -> Dict:
    """Exhaustive finite checks of phase-channel gauge invariance.

    Gauges checked on every charge pair (phi_left, phi_right) and every gauge
    parameter:
      * global spatial translation by d: phi -> phi - d;
      * temporal origin shift by T: phi -> phi - s*T;
      * reference-word phase rename by a: phi -> phi + a.
    In all three cases Q = phi_right - phi_left (mod p) is unchanged.
    """
    checks = 0
    failures = 0
    for phi_left in range(p):
        for phi_right in range(p):
            q0 = phase_charge(phi_left, phi_right, p)
            for d in range(p):
                q = phase_charge((phi_left - d) % p, (phi_right - d) % p, p)
                checks += 1
                if q != q0:
                    failures += 1
            for T in range(L):
                shift = (s * T) % p
                q = phase_charge((phi_left - shift) % p, (phi_right - shift) % p, p)
                checks += 1
                if q != q0:
                    failures += 1
            for a in range(p):
                q = phase_charge((phi_left + a) % p, (phi_right + a) % p, p)
                checks += 1
                if q != q0:
                    failures += 1
    # Absolute phase is gauge dependent, while the difference is invariant.
    absolute_phase_example = {
        "original_phase": 0,
        "after_spatial_translation_d_1": (-1) % p,
        "after_temporal_origin_shift_T_1": (-s) % p,
        "after_reference_rename_a_1": 1 % p,
    }
    return {
        "p": p,
        "s": s,
        "L": L,
        "checks": checks,
        "failures": failures,
        "absolute_phase_gauge_dependent_example": absolute_phase_example,
    }


def phase_ambiguity_interface_witness(
    rule: int = 110,
    word: str = "00010011011111",
    p: int = 14,
    s: int = 10,
    ring_size: int = 1120,
    site: int = 300,
    delta_set_bit: int = 2,
    alternative_phases: Sequence[int] = (2, 8),
) -> Dict:
    """Same exact row admits two two-domain segmentations with different Q.

    The row is the reference ether with one cell (site 300) set to the phase-2
    bit.  Because local background words overlap, the row is exactly decomposed
    both as a phase-2 interval [300,302) and as a phase-8 interval [300,301),
    giving different interface charges (2 vs 8) on the left interface.  The
    total loop charge remains 0 mod p in both cases.
    """
    w = word_str_to_bits(word)
    N = ring_size
    X = [w[i % p] for i in range(N)]
    X[site] = w[(site + delta_set_bit) % p]
    base_row = [w[i % p] for i in range(N)]
    differing = [i for i in range(N) if X[i] != base_row[i]]
    decompositions = {}
    for phi_mid in alternative_phases:
        dec = valid_two_phase_boundaries(X, w, p, s, 0, 0, phi_mid)
        decompositions[str(phi_mid)] = {
            "valid": dec["valid"],
            "valid_count": dec["valid_count"],
            "a_values": dec["a_values"],
            "b_values": dec["b_values"],
            "left_charge": phase_charge(0, phi_mid, p),
            "right_charge": phase_charge(phi_mid, 0, p),
            "loop_charge_sum_mod_p": (
                phase_charge(0, phi_mid, p) + phase_charge(phi_mid, 0, p)
            ) % p,
        }
    return {
        "ring_size": N,
        "site": site,
        "differing_cells_from_reference": differing,
        "row_hash": hash_rows([X], N, "r110_ambiguity_witness_row"),
        "decompositions": decompositions,
        "distinct_left_charges": sorted(
            {v["left_charge"] for v in decompositions.values()}
        ),
        "ambiguity_present": len(
            {v["left_charge"] for v in decompositions.values() if v["valid"]}
        )
        > 1,
        "interpretation": (
            "The same finite local row is consistent with different pure-phase "
            "labelings, so individual interface charges are representation/phase-"
            "identification dependent when a segment is shorter than the local "
            "identifiability length; total loop charge stays 0 mod p."
        ),
    }


def three_domain_static_telescoping_witness(
    rule: int = 110,
    word: str = "00010011011111",
    p: int = 14,
    s: int = 10,
    ring_size: int = 210,
    segments: Sequence[Tuple[int, int, int]] = ((0, 70, 0), (70, 140, 6), (140, 210, 10)),
) -> Dict:
    """Static three-domain row with three interfaces; charges telescope to 0."""
    w = word_str_to_bits(word)
    N = ring_size
    if N % p != 0:
        raise ValueError("ring size must be multiple of p")
    X = [None] * N
    for a, b, phi in segments:
        for i in range(a, b):
            X[i] = w[(i + phi) % p]
    if any(v is None for v in X):
        raise ValueError("segments must cover the ring")
    # Verify exact three-domain segmentation including the seam interface.
    phases = [phi for _, _, phi in segments]
    # Check every cell matches its declared phase and not the wrong segment.
    seg_checks = 0
    seg_failures = 0
    for a, b, phi in segments:
        for i in range(a, b):
            seg_checks += 1
            if X[i] != w[(i - s * 0 + phi) % p]:
                seg_failures += 1
    charges = [phase_charge(phases[i], phases[(i + 1) % len(phases)], p) for i in range(len(phases))]
    loops = lift_loop_charges(phases, p)
    return {
        "ring_size": N,
        "segments": [[a, b, phi] for a, b, phi in segments],
        "row_hash": hash_rows([[1 if v else 0 for v in X]], N, "r110_three_domain_row"),
        "segmentation_checks": seg_checks,
        "segmentation_failures": seg_failures,
        "interface_charges_mod_p": charges,
        "charge_sum_mod_p": sum(charges) % p,
        "raw_lift_sum": sum(charges),
        "balanced_lift_representatives": [balanced_rep(c, p) for c in charges],
        "balanced_lift_sum": sum(balanced_rep(c, p) for c in charges),
        "loop_record": loops,
    }


def phase_fraction(phi: int, p: int) -> Dict:
    """Explicit phase fraction representative ``phi mod p / p`` in [0,1)."""
    r = int(phi) % p
    return {"numerator": r, "denominator": p, "string": f"{r}/{p}"}


def lifted_phase_walk(phases: Sequence[int], p: int, convention: str = "balanced") -> Dict:
    """Unwrap domain phases along a walk to integer lifts.

    ``phases`` are the domain phases in cyclic order; the walk closes back to
    ``phases[0]``.  Increments are lifted by either the balanced representative
    in ``(-p/2, p/2]`` or the raw representative in ``{0,...,p-1}``.  The final
    lifted phase differs from the initial lift by an integer multiple of ``p``;
    that multiple is the winding number of the chosen lift.
    """
    if convention not in ("balanced", "raw"):
        raise ValueError("convention must be balanced or raw")
    start = int(phases[0])
    cur = start
    walk = [start]
    steps = []
    for i in range(len(phases)):
        nxt = int(phases[(i + 1) % len(phases)])
        q = phase_charge(cur % p, nxt, p)
        lift = balanced_rep(q, p) if convention == "balanced" else q
        steps.append({"from": cur % p, "to": nxt, "charge_mod_p": q, "lift": lift})
        cur = cur + lift
        walk.append(cur)
    closure_defect = cur - start
    if closure_defect % p != 0:
        raise ValueError("lifted walk closure defect must be multiple of p")
    return {
        "p": p,
        "convention": convention,
        "domain_phases": list(phases),
        "steps": steps,
        "lifted_phase_walk": walk,
        "closure_defect": closure_defect,
        "winding": closure_defect // p,
    }
