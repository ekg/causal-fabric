"""Round-3 adversarial follow-up on merged contextual witnesses (lane 7).

This module is self-contained apart from exact rank/charpoly helpers already
owned by this lane (``experiments.contextual_adversarial.gluing``).  It does
not import any Round-3 lane module.  It re-implements from the stated
definitions:

- open-block and closed-ring finite-horizon quotients (lane-2 convention:
  trace at t=0 before update, final x^h after h updates; and lane-4
  open-stream endpoint-only convention used for the 1/127 witness);
- exact 7-cut spectra, MPO and time-cut ranks for w=2,h=1;
- closed-ring graph party cuts and tripartite g for affine rules;
- conventional output-map baselines (image, rank, entropy/histogram,
  bijectivity, functional graph);
- the 51 lane-2 w=2,h=1 contexts and the N=3 ring contexts, used to scan
  lane-2 collision-group lists read from the main data directory only.

All ranks are exact rational/Fraction; output entropy comparisons are
certified by integer histogram equality (decimal entropy is illustrative).
"""

from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .gluing import charpoly_fraction, rank_q


# ---------------------------------------------------------------------------
# Rule and block primitives


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def affine_form(rule: int):
    """Return (a,b,d,e) if f(l,c,h)=a*l^b*c^d*h^e over GF(2), else None."""
    for a in (0, 1):
        for b in (0, 1):
            for d in (0, 1):
                for e in (0, 1):
                    if all(
                        rule_bit(rule, l, c, h) == ((a * l) ^ (b * c) ^ (d * h) ^ e)
                        for l in (0, 1)
                        for c in (0, 1)
                        for h in (0, 1)
                    ):
                        return (a, b, d, e)
    return None


def reflection_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                out |= rule_bit(rule, h, c, l) << (4 * l + 2 * c + h)
    return out


def dual_rule(rule: int) -> int:
    """Bit-complement dual D(r)(l,c,h)=1 xor r(1-l,1-c,1-h)."""
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                out |= (1 ^ rule_bit(rule, 1 - l, 1 - c, 1 - h)) << (
                    4 * l + 2 * c + h
                )
    return out


def block_step(rule: int, w: int, x: int, b: int) -> int:
    L = (b >> 1) & 1
    R = b & 1
    y = 0
    for i in range(w):
        left = L if i == 0 else (x >> (i - 1)) & 1
        center = (x >> i) & 1
        right = R if i == w - 1 else (x >> (i + 1)) & 1
        y |= rule_bit(rule, left, center, right) << i
    return y


def endpoint_pair(x: int, w: int) -> int:
    return ((x & 1) << 1) | ((x >> (w - 1)) & 1)


def ring_step(rule: int, N: int, x: int) -> int:
    y = 0
    for i in range(N):
        l = (x >> ((i - 1) % N)) & 1
        c = (x >> i) & 1
        r = (x >> ((i + 1) % N)) & 1
        y |= rule_bit(rule, l, c, r) << i
    return y


def gf2_rank(rows: Iterable[int]) -> int:
    basis: Dict[int, int] = {}
    for row in rows:
        x = int(row)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return len(basis)


def gf2_nullspace(rows: Sequence[int], ncols: int) -> List[int]:
    mat = [int(r) for r in rows if int(r)]
    pivots: List[int] = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(mat)):
            if (mat[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            continue
        mat[r], mat[piv] = mat[piv], mat[r]
        for i in range(len(mat)):
            if i != r and ((mat[i] >> c) & 1):
                mat[i] ^= mat[r]
        pivots.append(c)
        r += 1
        if r == len(mat):
            break
    free = [c for c in range(ncols) if c not in set(pivots)]
    basis = []
    for f in free:
        v = 1 << f
        for row_idx, pcol in enumerate(pivots):
            if (mat[row_idx] >> f) & 1:
                v |= 1 << pcol
        basis.append(v)
    return basis


# ---------------------------------------------------------------------------
# Exact static spectra, MPO and time cuts for w=2,h=1


PORT_ORDER = ("I", "L", "R", "F", "LT", "RT")
FOUR_PARTY_BLOCKS = {
    "left_wall": (("L", 0), ("LT", 0)),
    "right_wall": (("R", 0), ("RT", 0)),
    "bottom": (("I", 0), ("I", 1)),
    "top": (("F", 0), ("F", 1)),
}
FOUR_PARTY_CUTS = {
    "left_wall": ("left_wall",),
    "right_wall": ("right_wall",),
    "bottom": ("bottom",),
    "top": ("top",),
    "left_wall+right_wall": ("left_wall", "right_wall"),
    "left_wall+bottom": ("left_wall", "bottom"),
    "left_wall+top": ("left_wall", "top"),
}


def all_ports_w2h1() -> List[Tuple[str, int]]:
    ports: List[Tuple[str, int]] = []
    for group in PORT_ORDER:
        n = 2 if group in ("I", "F") else 1
        for i in range(n):
            ports.append((group, i))
    return ports


def open_entries_w2h1(rule: int) -> List[Dict[Tuple[str, int], int]]:
    entries = []
    for x in range(4):
        for b in range(4):
            L = (b >> 1) & 1
            R = b & 1
            y = block_step(rule, 2, x, b)
            entries.append(
                {
                    ("I", 0): (x >> 0) & 1,
                    ("I", 1): (x >> 1) & 1,
                    ("L", 0): L,
                    ("R", 0): R,
                    ("LT", 0): (x >> 0) & 1,
                    ("RT", 0): (x >> 1) & 1,
                    ("F", 0): (y >> 0) & 1,
                    ("F", 1): (y >> 1) & 1,
                }
            )
    return entries


def flatten_entries(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    ports_a: Sequence[Tuple[str, int]],
    ports_b: Sequence[Tuple[str, int]],
) -> List[List[int]]:
    def enc(vals, ports):
        idx = 0
        for k, p in enumerate(ports):
            idx |= (vals[p] & 1) << k
        return idx

    rows = [[0] * (1 << len(ports_b)) for _ in range(1 << len(ports_a))]
    seen = set()
    for vals in entries:
        key = tuple(sorted(vals.items()))
        if key in seen:
            continue
        seen.add(key)
        rows[enc(vals, ports_a)][enc(vals, ports_b)] = 1
    return rows


def cut_signature(matrix: Sequence[Sequence[object]]) -> dict:
    d = len(matrix)
    r = len(matrix[0]) if matrix else 0
    gram = [
        [sum(matrix[i][k] * matrix[j][k] for k in range(r)) for j in range(d)]
        for i in range(d)
    ]
    return {
        "shape": [d, r],
        "rank": rank_q(matrix),
        "gram_charpoly": [str(c) for c in charpoly_fraction(gram)],
    }


def open_w2h1_spectrum(rule: int) -> dict:
    entries = open_entries_w2h1(rule)
    all_ports = all_ports_w2h1()
    out = {}
    for cname, names in FOUR_PARTY_CUTS.items():
        side_a: List[Tuple[str, int]] = []
        for name in names:
            side_a.extend(FOUR_PARTY_BLOCKS[name])
        side_b = [p for p in all_ports if p not in set(side_a)]
        out[cname] = cut_signature(flatten_entries(entries, side_a, side_b))
    return out


def mpo_profile_w2h1(rule: int) -> dict:
    order = [
        ("I", 0),
        ("I", 1),
        ("L", 0),
        ("R", 0),
        ("LT", 0),
        ("RT", 0),
        ("F", 0),
        ("F", 1),
    ]
    entries = open_entries_w2h1(rule)
    cuts = []
    for k in range(1, len(order)):
        M = flatten_entries(entries, order[:k], order[k:])
        cuts.append(rank_q(M))
    return {"ranks": cuts, "max": max(cuts)}


def time_cut_ranks_w2h1(rule: int) -> List[int]:
    entries = open_entries_w2h1(rule)
    I = [("I", 0), ("I", 1)]
    L = [("L", 0)]
    R = [("R", 0)]
    LT = [("LT", 0)]
    RT = [("RT", 0)]
    F = [("F", 0), ("F", 1)]
    t0_a = I
    t0_b = L + R + LT + RT + F
    t1_a = I + L + R + LT + RT
    t1_b = F
    return [
        rank_q(flatten_entries(entries, t0_a, t0_b)),
        rank_q(flatten_entries(entries, t1_a, t1_b)),
    ]


# ---------------------------------------------------------------------------
# Closed-ring graph cuts and tripartite g for affine rules


def ring_graph_entries(rule: int, N: int = 3) -> List[Dict[Tuple[str, int], int]]:
    entries = []
    for x in range(1 << N):
        y = ring_step(rule, N, x)
        vals = {}
        for i in range(N):
            vals[("x", i)] = (x >> i) & 1
            vals[("y", i)] = (y >> i) & 1
        entries.append(vals)
    return entries


def ring_party_signature(rule: int, N: int = 3) -> List[dict]:
    entries = ring_graph_entries(rule, N)
    all_ports = []
    for i in range(N):
        all_ports.extend([("x", i), ("y", i)])
    out = []
    for cell in range(N):
        side_a = [("x", cell), ("y", cell)]
        side_b = [p for p in all_ports if p not in set(side_a)]
        out.append(cut_signature(flatten_entries(entries, side_a, side_b)))
    return out


def _ring_linear_rows(rule: int, N: int = 3) -> List[int]:
    f0 = ring_step(rule, N, 0)
    cols = [ring_step(rule, N, 1 << i) ^ f0 for i in range(N)]
    rows = []
    for out_bit in range(N):
        mask = 0
        for i, col in enumerate(cols):
            if (col >> out_bit) & 1:
                mask |= 1 << i
        rows.append(mask)
    return rows


def graph_g(rule: int, N: int = 3) -> dict:
    """Tripartite BFM g for the one-step ring graph tensor of an affine rule."""
    rows = _ring_linear_rows(rule, N)
    # Support code C_F = {(x, F_lin x)} in 2N coordinates.
    support = []
    for i in range(N):
        fe_i = 0
        for out_bit in range(N):
            if (rows[out_bit] >> i) & 1:
                fe_i |= 1 << out_bit
        support.append((1 << i) | (fe_i << N))
    orth = gf2_nullspace(support, 2 * N)
    gens = support + [d << (2 * N) for d in orth]
    l_dim = gf2_rank(gens)
    party_spaces = []
    for cell in range(N):
        constraints = []
        for q in (cell, N + cell):
            x_row = 0
            z_row = 0
            for k, g in enumerate(gens):
                if (g >> q) & 1:
                    x_row |= 1 << k
                if (g >> (2 * N + q)) & 1:
                    z_row |= 1 << k
            if x_row:
                constraints.append(x_row)
            if z_row:
                constraints.append(z_row)
        coeff_basis = gf2_nullspace(constraints, len(gens))
        party_spaces.append(
            [
                _xor_selected(gens, alpha)
                for alpha in coeff_basis
            ]
        )
    all_party_vectors = [v for space in party_spaces for v in space]
    sum_dim = gf2_rank(all_party_vectors)
    # s_bits from exact party cut ranks (powers of two).
    s_bits = []
    for sig in ring_party_signature(rule, N):
        rk = sig["rank"]
        s_bits.append(rk.bit_length() - 1)
    return {
        "g": l_dim - sum_dim,
        "s_bits": s_bits,
        "dim_L": l_dim,
        "dim_local_trivial_sum": sum_dim,
        "affine_form": list(affine_form(rule)),
    }


def _xor_selected(gens: Sequence[int], alpha: int) -> int:
    v = 0
    for k, g in enumerate(gens):
        if (alpha >> k) & 1:
            v ^= g
    return v


# ---------------------------------------------------------------------------
# Finite-horizon contextual quotients (independent implementations)


def open_trace_label(mode: str, x: int, w: int) -> int:
    if mode == "pair":
        return endpoint_pair(x, w)
    if mode == "left":
        return x & 1
    if mode == "right":
        return (x >> (w - 1)) & 1
    if mode == "parity":
        return (x & 1) ^ ((x >> (w - 1)) & 1)
    if mode == "none":
        return 0
    raise KeyError(mode)


def open_final_label(mode: str, x: int, w: int) -> int:
    if mode == "full":
        return x
    if mode == "parity":
        return x.bit_count() & 1
    if mode == "site0":
        return x & 1
    if mode == "siteR":
        return (x >> (w - 1)) & 1
    if mode == "none":
        return 0
    raise KeyError(mode)


OPEN_OBS_MODES = {
    "trace+final": ("pair", "full"),
    "trace_only": ("pair", "none"),
    "left_trace+final": ("left", "full"),
    "right_trace+final": ("right", "full"),
    "parity_trace+final": ("parity", "full"),
    "final_only": ("none", "full"),
    "parity_trace+parity_final": ("parity", "parity"),
    "left_trace+parity_final": ("left", "parity"),
    "empty": ("none", "none"),
}


def open_h1_quotient(
    rule: int,
    w: int,
    alphabet: Sequence[int],
    trace_mode: str,
    final_mode: str,
) -> Tuple[int, int, Tuple[int, int]]:
    """Lane-2 h=1 convention: trace emitted before update, final after update."""
    A = tuple(alphabet)
    S0 = tuple(range(1 << w))
    S1 = sorted({block_step(rule, w, x, b) for x in S0 for b in A})
    final_classes: Dict[int, int] = {}
    label_ids: Dict[int, int] = {}
    for x in S1:
        lab = open_final_label(final_mode, x, w)
        if lab not in label_ids:
            label_ids[lab] = len(label_ids)
        final_classes[x] = label_ids[lab]
    sigs = set()
    for x in S0:
        sigs.add(
            (
                open_trace_label(trace_mode, x, w),
                tuple(final_classes[block_step(rule, w, x, b)] for b in A),
            )
        )
    c0 = len(sigs)
    c1 = len(label_ids)
    m = max(c0, c1)
    return (ceil_log2_int(m), m, (c0, c1))


def ceil_log2_int(n: int) -> int:
    return (n - 1).bit_length() if n > 1 else 0


def ring_obs(x: int, N: int, mode: str) -> int:
    if mode == "full":
        return x
    if mode == "parity":
        return x.bit_count() & 1
    if mode == "site0":
        return x & 1
    if mode == "ends":
        return ((x & 1) << 1) | ((x >> (N - 1)) & 1)
    if mode == "none":
        return 0
    raise KeyError(mode)


RING_OBS_MODES = {
    "full": ("full", "full"),
    "parity": ("parity", "parity"),
    "site0": ("site0", "site0"),
    "ends": ("ends", "ends"),
    "final_full": ("none", "full"),
    "final_parity": ("none", "parity"),
    "ends+final_full": ("ends", "full"),
    "empty": ("none", "none"),
}


def ring_h1_quotient(
    rule: int,
    N: int,
    trace_mode: str,
    final_mode: str,
) -> Tuple[int, int, Tuple[int, int]]:
    S0 = tuple(range(1 << N))
    F = {x: ring_step(rule, N, x) for x in S0}
    S1 = sorted(set(F.values()))
    label_ids: Dict[int, int] = {}
    final_classes = {}
    for x in S1:
        lab = ring_obs(x, N, final_mode)
        if lab not in label_ids:
            label_ids[lab] = len(label_ids)
        final_classes[x] = label_ids[lab]
    sigs = {(ring_obs(x, N, trace_mode), final_classes[F[x]]) for x in S0}
    c0 = len(sigs)
    c1 = len(label_ids)
    m = max(c0, c1)
    return (ceil_log2_int(m), m, (c0, c1))


FEEDBACK_MODES = (
    "delay_right_to_left",
    "parity_same_memory",
    "memoryless_left_to_right",
    "memoryless_parity_same",
    "memoryless_cross",
)


def feedback_step_lane2(rule: int, w: int, x: int, q: int, mode: str):
    left = x & 1
    right = (x >> (w - 1)) & 1
    if mode == "delay_right_to_left":
        b = (q << 1) | 0
        q_next = right
    elif mode == "parity_same_memory":
        b = 3 * q
        q_next = left ^ right
    elif mode == "memoryless_left_to_right":
        b = left
        q_next = 0
    elif mode == "memoryless_parity_same":
        p = left ^ right
        b = 3 * p
        q_next = 0
    elif mode == "memoryless_cross":
        b = (right << 1) | left
        q_next = 0
    else:
        raise KeyError(mode)
    return b, block_step(rule, w, x, b), q_next


def feedback_h1_quotient(rule: int, mode: str, w: int = 2):
    q0s = (0, 1) if mode in ("delay_right_to_left", "parity_same_memory") else (0,)
    traces = set()
    finals = set()
    for x in range(1 << w):
        traces.add(endpoint_pair(x, w))
        for q in q0s:
            _, y, _ = feedback_step_lane2(rule, w, x, q, mode)
            finals.add(y)
    c0 = len(traces)
    c1 = len(finals)
    m = max(c0, c1)
    return (ceil_log2_int(m), m, (c0, c1))


def ring_homogeneous_h1_quotient(rule: int, N: int, w: int = 2):
    # h=1, all global initial states, trace+final pair/full.
    traces = set()
    finals = set()
    for g in range(1 << N):
        x = g & ((1 << w) - 1)
        L = (g >> ((0 - 1) % N)) & 1
        R = (g >> w) & 1
        b = (L << 1) | R
        y = block_step(rule, w, x, b)
        traces.add(endpoint_pair(x, w))
        finals.add(y)
    c0 = len(traces)
    c1 = len(finals)
    m = max(c0, c1)
    return (ceil_log2_int(m), m, (c0, c1))


def ringzero_h1_quotient(rule: int, w: int = 2):
    # N=3=T, block width 2 with block-zero initial and all exterior states.
    # One exterior cell gives b=(e<<1)|e in {0,3}; block trace fixed (0,0);
    # reachable block state at layer 0 is only 0 (one class).
    finals = {block_step(rule, w, 0, b) for b in (0, 3)}
    c0 = 1
    c1 = len(finals)
    m = max(c0, c1)
    return (ceil_log2_int(m), m, (c0, c1))


# ---------------------------------------------------------------------------
# Conventional output-map baselines


def map_descriptor(
    rule: int, w: int, b: int, output_mode: str = "full"
) -> dict:
    n = 1 << w
    out_vals = []
    for x in range(n):
        y = block_step(rule, w, x, b)
        out_vals.append(y if output_mode == "full" else endpoint_pair(y, w))
    cnt = Counter(out_vals)
    out_space = 1 << (w if output_mode == "full" else 2)
    c0 = out_vals[0]
    lin_cols = []
    for i in range(w):
        # Output map is not necessarily affine; this is the GF(2) rank of
        # the difference columns (affine-part rank proxy), reported as such.
        lin_cols.append(out_vals[1 << i] ^ c0)
    lin_rank = gf2_rank(lin_cols)
    hist = tuple(cnt.get(y, 0) for y in range(out_space))
    # Functional graph properties (only meaningful for full-state output).
    cycles: List[int] = []
    max_depth = 0
    if output_mode == "full":
        cyc_nodes = set()
        for s in range(n):
            cur = s
            seen = set()
            while cur not in seen and cur not in cyc_nodes:
                seen.add(cur)
                cur = out_vals[cur]
            if cur in seen:
                start = cur
                while True:
                    cyc_nodes.add(cur)
                    cur = out_vals[cur]
                    if cur == start:
                        break
        visited = set()
        for s in sorted(cyc_nodes):
            if s in visited:
                continue
            cur = s
            L = 0
            while cur not in visited:
                visited.add(cur)
                L += 1
                cur = out_vals[cur]
            cycles.append(L)
        for s in range(n):
            cur = s
            d = 0
            while cur not in cyc_nodes:
                cur = out_vals[cur]
                d += 1
            max_depth = max(max_depth, d)
    entropy = (
        sum(-(c / n) * math.log2(c / n) for c in cnt.values()) if n else 0.0
    )
    return {
        "image_size": len(cnt),
        "gf2_affine_rank": lin_rank,
        "entropy_bits_decimal": round(entropy, 12),
        "histogram": hist,
        "preimage_multiset": tuple(sorted(cnt.values(), reverse=True)),
        "bijective": len(cnt) == n and output_mode == "full",
        "labeled_map": tuple(out_vals),
        "cycles": tuple(sorted(cycles)),
        "max_depth": max_depth,
    }


def free_output_descriptor(rule: int, w: int, output_mode: str = "full") -> dict:
    n = 1 << w
    out_vals = []
    per_boundary_images = []
    for b in range(4):
        vals = []
        for x in range(n):
            y = block_step(rule, w, x, b)
            v = y if output_mode == "full" else endpoint_pair(y, w)
            vals.append(v)
            out_vals.append(v)
        per_boundary_images.append(len(set(vals)))
    cnt = Counter(out_vals)
    out_space = 1 << (w if output_mode == "full" else 2)
    hist = tuple(cnt.get(y, 0) for y in range(out_space))
    entropy = sum(
        -(c / len(out_vals)) * math.log2(c / len(out_vals))
        for c in cnt.values()
    )
    return {
        "image_size": len(cnt),
        "histogram": hist,
        "preimage_multiset": tuple(sorted(cnt.values(), reverse=True)),
        "entropy_bits_decimal": round(entropy, 12),
        "per_boundary_image_sizes": tuple(per_boundary_images),
    }


def ring_descriptor(rule: int, N: int = 3) -> dict:
    n = 1 << N
    vals = [ring_step(rule, N, x) for x in range(n)]
    cnt = Counter(vals)
    c0 = vals[0]
    lin_rank = gf2_rank([vals[1 << i] ^ c0 for i in range(N)])
    hist = tuple(cnt.get(y, 0) for y in range(n))
    entropy = sum(-(c / n) * math.log2(c / n) for c in cnt.values())
    cyc_nodes = set()
    for s in range(n):
        cur = s
        seen = set()
        while cur not in seen and cur not in cyc_nodes:
            seen.add(cur)
            cur = vals[cur]
        if cur in seen:
            start = cur
            while True:
                cyc_nodes.add(cur)
                cur = vals[cur]
                if cur == start:
                    break
    visited = set()
    cycles = []
    for s in sorted(cyc_nodes):
        if s in visited:
            continue
        cur = s
        L = 0
        while cur not in visited:
            visited.add(cur)
            L += 1
            cur = vals[cur]
        cycles.append(L)
    max_depth = 0
    for s in range(n):
        cur = s
        d = 0
        while cur not in cyc_nodes:
            cur = vals[cur]
            d += 1
        max_depth = max(max_depth, d)
    return {
        "image_size": len(cnt),
        "gf2_affine_rank": lin_rank,
        "entropy_bits_decimal": round(entropy, 12),
        "histogram": hist,
        "preimage_multiset": tuple(sorted(cnt.values(), reverse=True)),
        "bijective": len(cnt) == n,
        "labeled_map": tuple(vals),
        "cycles": tuple(sorted(cycles)),
        "max_depth": max_depth,
    }


def observed_response_descriptor(
    rule: int,
    w: int,
    alphabet: Sequence[int],
    trace_mode: str,
    final_mode: str,
) -> dict:
    """Full initial-state-indexed observed response descriptor for h=1.

    For each initial state x, the response is
    (trace_label(x), tuple(final_label(F_b(x)) for b in alphabet)).
    Its support size is exactly the layer-0 quotient class count in the
    lane-2 h=1 convention; the distinct final labels give the layer-1 count.
    The marginal pair distribution over (x,b) is reported separately.
    """
    A = tuple(alphabet)
    responses = []
    final_labels = set()
    marginal_pairs = []
    for x in range(1 << w):
        trace = open_trace_label(trace_mode, x, w)
        resp = []
        for b in A:
            y = block_step(rule, w, x, b)
            fl = open_final_label(final_mode, y, w)
            resp.append(fl)
            final_labels.add(fl)
            marginal_pairs.append((trace, fl))
        responses.append((trace, tuple(resp)))
    rcnt = Counter(responses)
    mcnt = Counter(marginal_pairs)
    n = len(responses)
    mn = len(marginal_pairs)
    return {
        "response_support_size": len(rcnt),
        "layer1_label_count": len(final_labels),
        "response_histogram_key": tuple(sorted(rcnt.items())),
        "response_entropy_bits_decimal": round(
            sum(-(c / n) * math.log2(c / n) for c in rcnt.values()), 12
        ),
        "marginal_support_size": len(mcnt),
        "marginal_counts": {str(k): v for k, v in sorted(mcnt.items())},
        "marginal_histogram_key": tuple(sorted(mcnt.items())),
        "marginal_entropy_bits_decimal": round(
            sum(-(c / mn) * math.log2(c / mn) for c in mcnt.values()), 12
        ),
    }


def ring_observed_response_descriptor(
    rule: int, N: int, trace_mode: str, final_mode: str
) -> dict:
    responses = []
    marginal = []
    final_labels = set()
    for x in range(1 << N):
        tr = ring_obs(x, N, trace_mode)
        fl = ring_obs(ring_step(rule, N, x), N, final_mode)
        responses.append((tr, fl))
        marginal.append((tr, fl))
        final_labels.add(fl)
    rcnt = Counter(responses)
    n = len(responses)
    return {
        "response_support_size": len(rcnt),
        "layer1_label_count": len(final_labels),
        "response_histogram_key": tuple(sorted(rcnt.items())),
        "response_entropy_bits_decimal": round(
            sum(-(c / n) * math.log2(c / n) for c in rcnt.values()), 12
        ),
    }


# ---------------------------------------------------------------------------
# Specific merged witnesses


def verify_rules_90_vs_150():
    specs = {}
    for r in (90, 150):
        specs[str(r)] = {
            "affine_form": list(affine_form(r)),
            "open_7cut_spectrum": open_w2h1_spectrum(r),
            "mpo_profile": mpo_profile_w2h1(r),
            "time_cut_ranks": time_cut_ranks_w2h1(r),
            "graph_g": graph_g(r, 3),
        }
    spectra_equal = specs["90"]["open_7cut_spectrum"] == specs["150"]["open_7cut_spectrum"]
    contexts = {}
    for r in (90, 150):
        contexts[str(r)] = {
            "zero_final_only": open_h1_quotient(r, 2, (0,), "none", "full"),
            "zero_trace_final": open_h1_quotient(r, 2, (0,), "pair", "full"),
        }
    baselines = {}
    for r in (90, 150):
        baselines[str(r)] = {
            "zero_boundary_full_state_output": map_descriptor(r, 2, 0, "full"),
            "zero_boundary_endpoint_output": map_descriptor(r, 2, 0, "endpoint"),
            "free_boundary_full_state_output": free_output_descriptor(r, 2, "full"),
            "joint_zero_final_only": observed_response_descriptor(r, 2, (0,), "none", "full"),
        }
    # Determine whether conventional output baselines already separate the pair.
    b90 = baselines["90"]["zero_boundary_full_state_output"]
    b150 = baselines["150"]["zero_boundary_full_state_output"]
    separates = {
        "image_size": b90["image_size"] != b150["image_size"],
        "gf2_affine_rank": b90["gf2_affine_rank"] != b150["gf2_affine_rank"],
        "entropy_or_hist": b90["histogram"] != b150["histogram"],
        "bijective": b90["bijective"] != b150["bijective"],
        "labeled_map": b90["labeled_map"] != b150["labeled_map"],
    }
    return {
        "rules": [90, 150],
        "affine_forms": {"90": specs["90"]["affine_form"], "150": specs["150"]["affine_form"]},
        "both_affine": affine_form(90) is not None and affine_form(150) is not None,
        "g_90": specs["90"]["graph_g"],
        "g_150": specs["150"]["graph_g"],
        "spectra_equal": spectra_equal,
        "mpo_profile_90": specs["90"]["mpo_profile"],
        "mpo_profile_150": specs["150"]["mpo_profile"],
        "mpo_equal": specs["90"]["mpo_profile"] == specs["150"]["mpo_profile"],
        "time_cut_equal": specs["90"]["time_cut_ranks"] == specs["150"]["time_cut_ranks"],
        "contexts": contexts,
        "baselines": baselines,
        "conventional_baseline_separates": separates,
        "explained_by_conventional_baseline": all(separates.values()),
        "verdict": (
            "Collapse: under zero-boundary final_only, C=ceil(log2 |image F_0|) "
            "exactly; image sizes 4 vs 2, entropy 2 vs 1, affine rank 2 vs 1, "
            "bijective vs non-bijective already separate Rules 90 and 150."
        ),
    }


def verify_rules_102_vs_170():
    specs = {}
    for r in (102, 170):
        specs[str(r)] = {
            "affine_form": list(affine_form(r)),
            "ring_party_signatures": ring_party_signature(r, 3),
            "ring_g": graph_g(r, 3),
            "ring_descriptor": ring_descriptor(r, 3),
        }
    contexts = {
        str(r): {
            "final_full": ring_h1_quotient(r, 3, "none", "full"),
            "parity": ring_h1_quotient(r, 3, "parity", "parity"),
        }
        for r in (102, 170)
    }
    d102, d170 = specs["102"]["ring_descriptor"], specs["170"]["ring_descriptor"]
    separates = {
        "image_size": d102["image_size"] != d170["image_size"],
        "gf2_affine_rank": d102["gf2_affine_rank"] != d170["gf2_affine_rank"],
        "entropy_or_hist": d102["histogram"] != d170["histogram"],
        "bijective": d102["bijective"] != d170["bijective"],
        "labeled_map": d102["labeled_map"] != d170["labeled_map"],
        "functional_graph": (d102["cycles"], d102["max_depth"])
        != (d170["cycles"], d170["max_depth"]),
    }
    return {
        "rules": [102, 170],
        "party_spectra_equal": specs["102"]["ring_party_signatures"]
        == specs["170"]["ring_party_signatures"],
        "g_102": specs["102"]["ring_g"],
        "g_170": specs["170"]["ring_g"],
        "contexts": contexts,
        "ring_descriptor_102": d102,
        "ring_descriptor_170": d170,
        "conventional_baseline_separates": separates,
        "explained_by_conventional_baseline": all(
            separates[k] for k in ("image_size", "gf2_affine_rank", "entropy_or_hist", "bijective", "labeled_map")
        ),
        "verdict": (
            "Collapse: closed-ring final_full C is ceil(log2 |image F|) and "
            "class_counts=[|image|,|image|]; Rule102 image4/rank2/entropy2/"
            "nonbijective vs Rule170 image8/rank3/entropy3/bijective."
        ),
    }


def reversal_80_vs_95():
    contexts = {}
    for r in (80, 95):
        contexts[str(r)] = {
            "alpha_0_default_trace_final": open_h1_quotient(r, 3, (0,), "pair", "full"),
            "alpha_1_default_trace_final": open_h1_quotient(r, 3, (1,), "pair", "full"),
        }
    out_baselines = {}
    for r in (80, 95):
        out_baselines[str(r)] = {
            "b0_full": map_descriptor(r, 3, 0, "full"),
            "b1_full": map_descriptor(r, 3, 1, "full"),
        }
    def img(r, b):
        return out_baselines[str(r)][f"b{b}_full"]["image_size"]
    reversal = (
        contexts["80"]["alpha_0_default_trace_final"][0]
        > contexts["95"]["alpha_0_default_trace_final"][0]
        and contexts["80"]["alpha_1_default_trace_final"][0]
        < contexts["95"]["alpha_1_default_trace_final"][0]
    )
    return {
        "rules": [80, 95],
        "affine_80": affine_form(80),
        "affine_95": affine_form(95),
        "contexts": contexts,
        "baselines_b0_b1": out_baselines,
        "image_sizes_b0": [img(80, 0), img(95, 0)],
        "image_sizes_b1": [img(80, 1), img(95, 1)],
        "image_size_reverses": img(80, 0) > img(95, 0) and img(80, 1) < img(95, 1),
        "verdict": (
            "Persistent-bit reversal reproduced (80: 3->2 bits, 95: 2->3 bits), "
            "but it is exactly the reversal of the full fixed-boundary output "
            "image size (b0: 4 vs2; b1: 2 vs4) and entropy; the reversal is "
            "already predicted by conventional one-step output baselines."
        ),
        "reversal_reproduced": reversal,
    }


def reversal_90_vs_170():
    contexts = {}
    for r in (90, 170):
        contexts[str(r)] = {
            "zero_final_only": open_h1_quotient(r, 2, (0,), "none", "full"),
            "zero_parity_trace_parity_final": open_h1_quotient(
                r, 2, (0,), "parity", "parity"
            ),
            "zero_trace_final": open_h1_quotient(r, 2, (0,), "pair", "full"),
        }
    base = {
        str(r): {
            "zero_full_map": map_descriptor(r, 2, 0, "full"),
            "zero_endpoint_map": map_descriptor(r, 2, 0, "endpoint"),
            "joint_zero_final_only": observed_response_descriptor(
                r, 2, (0,), "none", "full"
            ),
            "joint_zero_parity_trace_parity_final": observed_response_descriptor(
                r, 2, (0,), "parity", "parity"
            ),
        }
        for r in (90, 170)
    }
    reversal = (
        contexts["90"]["zero_final_only"][0] > contexts["170"]["zero_final_only"][0]
        and contexts["90"]["zero_parity_trace_parity_final"][0]
        < contexts["170"]["zero_parity_trace_parity_final"][0]
    )
    return {
        "rules": [90, 170],
        "contexts": contexts,
        "baselines": base,
        "reversal_reproduced": reversal,
        "final_only_image_sizes": [
            base["90"]["zero_full_map"]["image_size"],
            base["170"]["zero_full_map"]["image_size"],
        ],
        "parity_observed_support_sizes": [
            base["90"]["joint_zero_parity_trace_parity_final"]["marginal_support_size"],
            base["170"]["joint_zero_parity_trace_parity_final"]["marginal_support_size"],
        ],
        "verdict": (
            "Reversal reproduced: final_only gives 2 vs1 bits and "
            "parity_trace+parity_final gives 1 vs2 bits. It is exactly the "
            "output-baseline reversal: zero-boundary map image 4 vs2 under "
            "final_only, while the observed parity-pair output support is 2 vs4 "
            "under parity_trace+parity_final. It is a trivial observation-mode "
            "change on the same zero-boundary map, fully tracked by the "
            "task-relevant output distribution."
        ),
    }


def reversal_lane4_1_vs_127():
    def endpoint_quotient_T2(rule: int, alphabet: Sequence[int]):
        A = tuple(alphabet)
        w = 3
        T = 2
        layers = [set(range(1 << w))]
        for _ in range(T):
            nxt = set()
            for x in layers[-1]:
                for b in A:
                    nxt.add(block_step(rule, w, x, b))
            layers.append(nxt)
        sigs = [dict() for _ in range(T + 1)]
        for x in layers[T]:
            sigs[T][x] = ()
        for t in range(T - 1, -1, -1):
            for x in layers[t]:
                trans = []
                for b in A:
                    y = block_step(rule, w, x, b)
                    trans.append((b, endpoint_pair(y, w), sigs[t + 1][y]))
                sigs[t][x] = tuple(trans)
        classes = []
        for t in range(T + 1):
            groups = {}
            for x in sorted(layers[t]):
                groups.setdefault(sigs[t][x], []).append(x)
            classes.append(len(groups))
        m = max(classes)
        return {
            "persistent_bits": ceil_log2_int(m),
            "max_class_count": m,
            "class_counts": classes,
        }

    contexts = {
        str(r): {
            "fixed0": endpoint_quotient_T2(r, (0,)),
            "fixed3": endpoint_quotient_T2(r, (3,)),
            "free": endpoint_quotient_T2(r, (0, 1, 2, 3)),
        }
        for r in (1, 127)
    }
    cut_profiles = {
        str(r): {
            "ring_party_cuts": ring_party_signature(r, 3),
            "ring_map": ring_descriptor(r, 3),
            "affine_form": affine_form(r),
        }
        for r in (1, 127)
    }
    endpoint_base = {
        str(r): {
            "fixed0_endpoint": map_descriptor(r, 3, 0, "endpoint"),
            "fixed3_endpoint": map_descriptor(r, 3, 3, "endpoint"),
        }
        for r in (1, 127)
    }
    # Complement duality check: D(1)=127, D(127)=1 and open-block
    # conjugacy F_{D(r)}(not x, not b) = not F_r(x,b).
    duality = {
        "dual_1": dual_rule(1),
        "dual_127": dual_rule(127),
        "reflection_1": reflection_rule(1),
        "reflection_127": reflection_rule(127),
        "conjugacy_holds": True,
    }
    for r in (1, 127):
        for x in range(8):
            for b in range(4):
                lhs = block_step(dual_rule(r), 3, x ^ 7, b ^ 3)
                rhs = block_step(r, 3, x, b) ^ 7
                if lhs != rhs:
                    duality["conjugacy_holds"] = False
    classes = contexts
    reversal = (
        classes["1"]["fixed0"]["persistent_bits"]
        > classes["127"]["fixed0"]["persistent_bits"]
        and classes["1"]["fixed3"]["persistent_bits"]
        < classes["127"]["fixed3"]["persistent_bits"]
    )
    return {
        "rules": [1, 127],
        "contexts": contexts,
        "cut_profiles": cut_profiles,
        "party_spectra_equal": cut_profiles["1"]["ring_party_cuts"]
        == cut_profiles["127"]["ring_party_cuts"],
        "endpoint_output_baselines": endpoint_base,
        "endpoint_image_sizes_fixed0": [
            endpoint_base["1"]["fixed0_endpoint"]["image_size"],
            endpoint_base["127"]["fixed0_endpoint"]["image_size"],
        ],
        "endpoint_image_sizes_fixed3": [
            endpoint_base["1"]["fixed3_endpoint"]["image_size"],
            endpoint_base["127"]["fixed3_endpoint"]["image_size"],
        ],
        "duality": duality,
        "reversal_reproduced": reversal,
        "verdict": (
            "Reversal reproduced, but fully explained: (i) endpoint output "
            "image sizes are 4 vs1 under fixed0 and 1 vs4 under fixed3, "
            "exactly matching class counts [4,4,1] vs [1,1,1]; (ii) Rule127 "
            "is the bit-complement dual D(1) and boundary3 is the complement "
            "of boundary0 with F_D(x^7,b^3)=F(x,b)^7, so the two rows of the "
            "table are the same rule under a bijective input/output relabeling."
        ),
    }


# ---------------------------------------------------------------------------
# Context tables and collision-group scan


def _all_nonempty_alphabet_subsets():
    alphas = []
    for mask in range(1, 16):
        A = tuple(b for b in range(4) if (mask >> b) & 1)
        alphas.append(A)
    return alphas


def build_context_tables():
    """Independently reproduce all 51 lane-2 w=2,h=1 context cost tables."""
    rules = range(256)
    tables: Dict[str, Dict[int, Tuple[int, int, Tuple[int, int]]]] = {}
    for A in _all_nonempty_alphabet_subsets():
        name = "alphabet[alpha_" + "_".join(str(b) for b in A) + "]|pair/full"
        tables[name] = {
            r: open_h1_quotient(r, 2, A, "pair", "full") for r in rules
        }
    for base_name, A in (
        ("zero", (0,)),
        ("free_all", (0, 1, 2, 3)),
        ("alpha_0_3", (0, 3)),
    ):
        for mode, (tm, fm) in OPEN_OBS_MODES.items():
            name = f"obs[{base_name}:{mode}]"
            tables[name] = {
                r: open_h1_quotient(r, 2, A, tm, fm) for r in rules
            }
    for mode in FEEDBACK_MODES:
        name = f"feedback[{mode}]|pair/full"
        tables[name] = {r: feedback_h1_quotient(r, mode) for r in rules}
    for N in (3, 4, 5):
        name = f"ring[N{N}_all]|pair/full"
        tables[name] = {r: ring_homogeneous_h1_quotient(r, N) for r in rules}
    tables["ringzero[N3_all]|pair/full"] = {
        r: ringzero_h1_quotient(r) for r in rules
    }
    return tables


def build_ring_context_tables():
    return {
        mode: {r: ring_h1_quotient(r, 3, tm, fm) for r in range(256)}
        for mode, (tm, fm) in RING_OBS_MODES.items()
    }


def find_lane2_data_dir() -> Optional[Path]:
    candidates = [
        Path(__file__).resolve().parents[2] / "experiments" / "contextual_ca" / "data",
        Path("/home/erikg/causal-fabric/experiments/contextual_ca/data"),
    ]
    for p in candidates:
        if (p / "cut_spectra_w2h1.json").exists() and (
            p / "ring_n3_graph_spectra.json"
        ).exists():
            return p
    return None


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _same_fields(d1: dict, d2: dict, fields: Sequence[str]) -> bool:
    return all(d1[k] == d2[k] for k in fields)


def _jsonable(value):
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    return value


def compare_lane2_context_tables(data_dir: Path, open_ctx, ring_ctx) -> dict:
    """Compare our independently built tables against lane-2 JSON artifacts."""
    w2 = json.loads((data_dir / "all256_w2h1.json").read_text())["sections"]
    ring = json.loads((data_dir / "all256_closed_ring.json").read_text())["sections"]["N3_h1"]
    mismatches = []
    checked = 0

    def lane_tuple(v):
        return (v["pb"], v["mcc"], tuple(v["cc"]))

    # Build lane-2 table names exactly matching build_context_tables.
    lane_tables = {}
    for aname, per in w2["alphabets_default_trace_final"].items():
        lane_tables[f"alphabet[{aname}]|pair/full"] = {
            int(r): lane_tuple(v) for r, v in per.items()
        }
    for base, per_base in w2["observation_restrictions"].items():
        for mode, per in per_base.items():
            lane_tables[f"obs[{base}:{mode}]"] = {
                int(r): lane_tuple(v) for r, v in per.items()
            }
    for mode, per in w2["feedback"].items():
        lane_tables[f"feedback[{mode}]|pair/full"] = {
            int(r): lane_tuple(v) for r, v in per.items()
        }
    for N in (3, 4, 5):
        lane_tables[f"ring[N{N}_all]|pair/full"] = {
            int(r): lane_tuple(v)
            for r, v in w2["periodic_homogeneous_ring"][f"N{N}_all"].items()
        }
    lane_tables["ringzero[N3_all]|pair/full"] = {
        int(r): lane_tuple(v)
        for r, v in w2["periodic_ring_block_zero_ext_all"]["N3_all"].items()
    }
    for name, ours in open_ctx.items():
        for r in range(256):
            checked += 1
            if ours[r] != lane_tables[name][r]:
                mismatches.append(
                    {"model": "w2h1", "context": name, "rule": r,
                     "ours": list(ours[r]), "lane2": list(lane_tables[name][r])}
                )
    for mode, ours in ring_ctx.items():
        for r in range(256):
            checked += 1
            if ours[r] != lane_tuple(ring[mode][str(r)]):
                mismatches.append(
                    {"model": "ring_N3", "context": mode, "rule": r,
                     "ours": list(ours[r]), "lane2": list(lane_tuple(ring[mode][str(r)]))}
                )
    return {
        "checked_rule_context_entries": checked,
        "mismatches": len(mismatches),
        "first_mismatches": mismatches[:10],
    }


def scan_collision_groups(data_dir: Optional[Path] = None):
    """Scan lane-2 collision groups with independent cost and baseline tables."""
    if data_dir is None:
        data_dir = find_lane2_data_dir()
    if data_dir is None:
        raise FileNotFoundError("lane-2 collision data directory not found")
    data_dir = Path(data_dir)
    cut_file = data_dir / "cut_spectra_w2h1.json"
    ring_file = data_dir / "ring_n3_graph_spectra.json"
    cut_data = json.loads(cut_file.read_text())
    ring_data = json.loads(ring_file.read_text())
    open_groups = cut_data["full_7cut"]["collision_groups"]
    ring_groups = ring_data["collision_groups"]

    # Independent context tables and baseline descriptors.
    open_ctx = build_context_tables()
    ring_ctx = build_ring_context_tables()
    zero_desc = {r: map_descriptor(r, 2, 0, "full") for r in range(256)}
    free_desc = {r: free_output_descriptor(r, 2, "full") for r in range(256)}
    ring_desc = {r: ring_descriptor(r, 3) for r in range(256)}

    # Context classification: reflection-symmetric observation/boundary pairs.
    symmetric_contexts = set()
    for name in open_ctx:
        if name.startswith("alphabet["):
            inner = name.split("[", 1)[1].split("]", 1)[0]
            A = tuple(int(x) for x in inner.replace("alpha_", "").split("_"))
            if A in ((0,), (0, 1, 2, 3), (0, 3)):
                symmetric_contexts.add(name)
        elif name.startswith("obs["):
            base = name.split("[", 1)[1].split(":", 1)[0]
            mode = name.split(":", 1)[1][:-1]
            if base in ("zero", "free_all", "alpha_0_3") and mode in (
                "final_only",
                "trace+final",
                "parity_trace+final",
                "parity_trace+parity_final",
                "empty",
            ):
                symmetric_contexts.add(name)

    def cost_diff(r1: int, r2: int, ctx):
        diffs = []
        for name, table in ctx.items():
            if table[r1] != table[r2]:
                diffs.append((name, table[r1], table[r2]))
        pb_diffs = [d for d in diffs if d[1][0] != d[2][0]]
        sym_diffs = [d for d in diffs if d[0] in symmetric_contexts]
        sym_pb = [d for d in sym_diffs if d[1][0] != d[2][0]]
        return {
            "any": diffs,
            "pb": pb_diffs,
            "symmetric": sym_diffs,
            "symmetric_pb": sym_pb,
        }

    # Baseline equality levels.
    fields_zero = [
        "image_size",
        "gf2_affine_rank",
        "entropy_bits_decimal",
        "bijective",
        "histogram",
        "preimage_multiset",
    ]
    fields_zero_strong = fields_zero + ["labeled_map"]

    def zero_summary_eq(r1, r2):
        return _same_fields(zero_desc[r1], zero_desc[r2], fields_zero)

    def zero_map_eq(r1, r2):
        return _same_fields(zero_desc[r1], zero_desc[r2], fields_zero_strong)

    def free_summary_eq(r1, r2):
        return zero_summary_eq(r1, r2) and _same_fields(
            free_desc[r1],
            free_desc[r2],
            [
                "image_size",
                "histogram",
                "preimage_multiset",
                "entropy_bits_decimal",
                "per_boundary_image_sizes",
            ],
        )

    # A strong task-output equality check for the differing context.
    def joint_eq_for_context(r1, r2, context_name):
        # Decode the observation context for open-stream contexts.
        if context_name.startswith("obs["):
            inner = context_name[4:-1]
            base, mode = inner.split(":", 1)
            A = {"zero": (0,), "free_all": (0, 1, 2, 3), "alpha_0_3": (0, 3)}[base]
            tm, fm = OPEN_OBS_MODES[mode]
            return (
                observed_response_descriptor(r1, 2, A, tm, fm)[
                    "response_histogram_key"
                ]
                == observed_response_descriptor(r2, 2, A, tm, fm)[
                    "response_histogram_key"
                ]
            )
        if context_name.startswith("alphabet["):
            inner = context_name.split("[", 1)[1].split("]", 1)[0]
            A = tuple(int(x) for x in inner.replace("alpha_", "").split("_"))
            return (
                observed_response_descriptor(r1, 2, A, "pair", "full")[
                    "response_histogram_key"
                ]
                == observed_response_descriptor(r2, 2, A, "pair", "full")[
                    "response_histogram_key"
                ]
            )
        return None

    # --- Open w=2,h=1 collision groups ---
    open_stats = Counter()
    survivors = {
        "zero_summary": [],
        "zero_map": [],
        "zero_and_free_summary": [],
        "zero_and_free_summary_symmetric": [],
        "zero_and_free_summary_symmetric_pb": [],
        "zero_summary_symmetric_pb": [],
        "joint_equal_but_cost_diff": [],
        "joint_equal_symmetric_but_cost_diff": [],
    }
    for group in open_groups:
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                r1, r2 = group[i], group[j]
                open_stats["pairs"] += 1
                dif = cost_diff(r1, r2, open_ctx)
                lane2_ctx = {
                    k: v for k, v in open_ctx.items() if not k.startswith("ringzero")
                }
                dif_lane2 = cost_diff(r1, r2, lane2_ctx)
                if not dif["any"]:
                    continue
                open_stats["pairs_with_any_cost_diff"] += 1
                if dif["pb"]:
                    open_stats["pairs_with_pb_diff"] += 1
                if dif_lane2["any"]:
                    open_stats["pairs_with_any_cost_diff_lane2_50ctx"] += 1
                if dif_lane2["pb"]:
                    open_stats["pairs_with_pb_diff_lane2_50ctx"] += 1
                zs = zero_summary_eq(r1, r2)
                zm = zero_map_eq(r1, r2)
                zf = free_summary_eq(r1, r2)
                if zs:
                    open_stats["pairs_with_same_zero_summary_and_cost_diff"] += 1
                    survivors["zero_summary"].append(
                        {"rules": [r1, r2], "pb": dif["pb"], "any": dif["any"]}
                    )
                    if dif["symmetric"]:
                        open_stats["pairs_same_zero_summary_symmetric_diff"] += 1
                    if dif["symmetric_pb"]:
                        open_stats["pairs_same_zero_summary_symmetric_pb_diff"] += 1
                        survivors["zero_summary_symmetric_pb"].append(
                            {"rules": [r1, r2], "pb": dif["symmetric_pb"]}
                        )
                if zm:
                    open_stats["pairs_with_same_zero_labeled_map_and_cost_diff"] += 1
                    survivors["zero_map"].append({"rules": [r1, r2], "any": dif["any"]})
                if zf:
                    open_stats["pairs_same_zero_free_summary_and_cost_diff"] += 1
                    survivors["zero_and_free_summary"].append(
                        {"rules": [r1, r2], "pb": dif["pb"], "any": dif["any"]}
                    )
                    if dif["symmetric"]:
                        open_stats["pairs_same_zero_free_summary_symmetric_diff"] += 1
                        survivors["zero_and_free_summary_symmetric"].append(
                            {"rules": [r1, r2], "diff": dif["symmetric"]}
                        )
                    if dif["symmetric_pb"]:
                        open_stats["pairs_same_zero_free_summary_symmetric_pb_diff"] += 1
                        survivors["zero_and_free_summary_symmetric_pb"].append(
                            {"rules": [r1, r2], "diff": dif["symmetric_pb"]}
                        )
                # Joint/task-output equality at each differing context.
                joint_equal_any = []
                joint_equal_sym = []
                for name, v1, v2 in dif["any"]:
                    jeq = joint_eq_for_context(r1, r2, name)
                    if jeq is True:
                        joint_equal_any.append((name, v1, v2))
                        if name in symmetric_contexts:
                            joint_equal_sym.append((name, v1, v2))
                if joint_equal_any:
                    open_stats["pairs_with_joint_output_equal_some_diff_context"] += 1
                    survivors["joint_equal_but_cost_diff"].append(
                        {"rules": [r1, r2], "contexts": joint_equal_any}
                    )
                if joint_equal_sym:
                    open_stats["pairs_with_joint_output_equal_symmetric_diff_context"] += 1
                    survivors["joint_equal_symmetric_but_cost_diff"].append(
                        {"rules": [r1, r2], "contexts": joint_equal_sym}
                    )

    # --- Ring N=3 graph collision groups ---
    ring_stats = Counter()
    ring_survivors = {
        "same_ring_summary": [],
        "same_ring_summary_pb": [],
        "same_ring_summary_symmetric_pb": [],
        "joint_equal_but_cost_diff": [],
    }
    ring_fields = [
        "image_size",
        "gf2_affine_rank",
        "entropy_bits_decimal",
        "bijective",
        "histogram",
        "preimage_multiset",
    ]

    def same_joint_ring(r1, r2, mode):
        tm, fm = RING_OBS_MODES[mode]
        return (
            ring_observed_response_descriptor(r1, 3, tm, fm)[
                "response_histogram_key"
            ]
            == ring_observed_response_descriptor(r2, 3, tm, fm)[
                "response_histogram_key"
            ]
        )

    for group in ring_groups:
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                r1, r2 = group[i], group[j]
                ring_stats["pairs"] += 1
                difs = [
                    (mode, ring_ctx[mode][r1], ring_ctx[mode][r2])
                    for mode in ring_ctx
                    if ring_ctx[mode][r1] != ring_ctx[mode][r2]
                ]
                if not difs:
                    continue
                ring_stats["pairs_with_any_cost_diff"] += 1
                pbd = [d for d in difs if d[1][0] != d[2][0]]
                if pbd:
                    ring_stats["pairs_with_pb_diff"] += 1
                if _same_fields(ring_desc[r1], ring_desc[r2], ring_fields):
                    ring_stats["pairs_same_ring_summary_and_cost_diff"] += 1
                    ring_survivors["same_ring_summary"].append(
                        {"rules": [r1, r2], "diffs": difs}
                    )
                    if pbd:
                        ring_stats["pairs_same_ring_summary_pb_diff"] += 1
                        ring_survivors["same_ring_summary_pb"].append(
                            {"rules": [r1, r2], "diffs": pbd}
                        )
                jequal = [d for d in difs if same_joint_ring(r1, r2, d[0])]
                if jequal:
                    ring_stats["pairs_with_joint_output_equal_diff_context"] += 1
                    ring_survivors["joint_equal_but_cost_diff"].append(
                        {"rules": [r1, r2], "diffs": jequal}
                    )

    reproduction = compare_lane2_context_tables(data_dir, open_ctx, ring_ctx)

    # Verify exact spectra for the published witness/survivor groups.
    published_pairs = {
        "90_vs_150": (90, 150),
        "102_vs_170_ring_cuts": (102, 170),
        "30_vs_135": (30, 135),
        "57_vs_108": (57, 108),
        "24_vs_66": (24, 66),
        "1_vs_127_ring_cuts": (1, 127),
    }
    exact_spectra_verified = {}
    for label, (r1, r2) in published_pairs.items():
        if "ring_cuts" in label:
            p1 = ring_party_signature(r1, 3)
            p2 = ring_party_signature(r2, 3)
        else:
            p1 = open_w2h1_spectrum(r1)
            p2 = open_w2h1_spectrum(r2)
        exact_spectra_verified[label] = {
            "rules": [r1, r2],
            "spectra_equal": p1 == p2,
        }

    for zero_key in (
        "pairs_with_any_cost_diff",
        "pairs_with_pb_diff",
        "pairs_with_same_zero_summary_and_cost_diff",
        "pairs_same_zero_free_summary_and_cost_diff",
        "pairs_same_zero_free_summary_symmetric_diff",
        "pairs_same_zero_free_summary_symmetric_pb_diff",
        "pairs_same_zero_summary_symmetric_diff",
        "pairs_same_zero_summary_symmetric_pb_diff",
        "pairs_with_joint_output_equal_some_diff_context",
        "pairs_with_joint_output_equal_symmetric_diff_context",
    ):
        open_stats.setdefault(zero_key, 0)
    open_survivor_summary = {
        "counts": dict(open_stats),
        "smallest_zero_summary": _summarize_survivor_list(
            survivors["zero_summary"], zero_desc, open_ctx
        ),
        "smallest_zero_and_free_summary": _summarize_survivor_list(
            survivors["zero_and_free_summary"], zero_desc, open_ctx
        ),
        "smallest_zero_and_free_symmetric": _summarize_survivor_list(
            survivors["zero_and_free_summary_symmetric"], zero_desc, open_ctx
        ),
        "smallest_zero_and_free_symmetric_pb": _summarize_survivor_list(
            survivors["zero_and_free_summary_symmetric_pb"], zero_desc, open_ctx
        ),
        "smallest_zero_symmetric_pb": _summarize_survivor_list(
            survivors["zero_summary_symmetric_pb"], zero_desc, open_ctx
        ),
        "zero_labeled_map_survivors": [
            s["rules"] for s in survivors["zero_map"]
        ],
        "joint_output_equal_but_cost_diff": _summarize_joint_survivors(
            survivors["joint_equal_but_cost_diff"]
        ),
        "joint_output_equal_symmetric_but_cost_diff": _summarize_joint_survivors(
            survivors["joint_equal_symmetric_but_cost_diff"]
        ),
    }
    ring_survivor_summary = {
        "counts": dict(ring_stats),
        "smallest_same_ring_summary": [
            {
                "rules": s["rules"],
                "diffs": [_jsonable(d) for d in s["diffs"]],
            }
            for s in sorted(ring_survivors["same_ring_summary"], key=lambda z: z["rules"])[:8]
        ],
        "same_ring_summary_pb_survivors": ring_survivors["same_ring_summary_pb"],
        "joint_output_equal_but_cost_diff": _summarize_joint_survivors(
            ring_survivors["joint_equal_but_cost_diff"]
        ),
    }
    return {
        "lane2_data_dir": str(data_dir),
        "data_file_sha256": {
            "cut_spectra_w2h1.json": _sha256(cut_file),
            "ring_n3_graph_spectra.json": _sha256(ring_file),
        },
        "context_counts": {
            "open_w2h1_contexts": len(open_ctx),
            "ring_N3_contexts": len(ring_ctx),
            "symmetric_open_contexts": len(symmetric_contexts),
        },
        "open_collision_groups": {
            "num_groups": len(open_groups),
            "num_pairs": sum(len(g) * (len(g) - 1) // 2 for g in open_groups),
        },
        "ring_collision_groups": {
            "num_groups": len(ring_groups),
            "num_pairs": sum(len(g) * (len(g) - 1) // 2 for g in ring_groups),
        },
        "open_scan": open_survivor_summary,
        "ring_scan": ring_survivor_summary,
        "exact_spectra_verified": exact_spectra_verified,
        "lane2_context_table_comparison": reproduction,
        "published_pair_details": {
            "30_vs_135": _jsonable(pair_detail(30, 135, open_ctx)),
            "57_vs_108": _jsonable(pair_detail(57, 108, open_ctx)),
            "24_vs_66": _jsonable(pair_detail(24, 66, open_ctx)),
        },
    }


def pair_detail(r1: int, r2: int, open_ctx) -> dict:
    """Detailed marginal/fixed/response baseline data for a collision pair."""
    out = {
        "rules": [r1, r2],
        "dual_rules": {"r1": dual_rule(r1), "r2": dual_rule(r2)},
        "reflection_rules": {
            "r1": reflection_rule(r1),
            "r2": reflection_rule(r2),
        },
    }
    for label, r in (("r1", r1), ("r2", r2)):
        out[label] = {
            "zero_full_map": map_descriptor(r, 2, 0, "full"),
            "free_output": free_output_descriptor(r, 2, "full"),
            "fixed_boundary_maps_full": {
                str(b): map_descriptor(r, 2, b, "full") for b in range(4)
            },
            "response_zero_final_only": observed_response_descriptor(
                r, 2, (0,), "none", "full"
            ),
            "response_zero_parity_trace_final": observed_response_descriptor(
                r, 2, (0,), "parity", "full"
            ),
            "response_zero_parity_trace_parity_final": observed_response_descriptor(
                r, 2, (0,), "parity", "parity"
            ),
            "response_zero_parity_trace_final_alpha03": observed_response_descriptor(
                r, 2, (0, 3), "parity", "full"
            ),
            "response_alpha03_parity_trace_parity_final": observed_response_descriptor(
                r, 2, (0, 3), "parity", "parity"
            ),
        }
    out["differing_contexts"] = [
        {"context": name, "r1": open_ctx[name][r1], "r2": open_ctx[name][r2]}
        for name in sorted(open_ctx)
        if open_ctx[name][r1] != open_ctx[name][r2]
    ]
    return out


def _summarize_survivor_list(entries, zero_desc, open_ctx, limit=8):
    out = []
    for e in sorted(entries, key=lambda z: tuple(z["rules"]))[:limit]:
        r1, r2 = e["rules"]
        dif = e.get("pb") or e.get("diff") or e.get("any") or []
        out.append(
            {
                "rules": [r1, r2],
                "diff_count": len(dif),
                "first_diffs": [
                    {"context": d[0], "r1": _jsonable(d[1]), "r2": _jsonable(d[2])}
                    for d in dif[:6]
                ],
                "zero_image_rank_entropy_bij": {
                    "r1": [
                        zero_desc[r1]["image_size"],
                        zero_desc[r1]["gf2_affine_rank"],
                        zero_desc[r1]["entropy_bits_decimal"],
                        zero_desc[r1]["bijective"],
                    ],
                    "r2": [
                        zero_desc[r2]["image_size"],
                        zero_desc[r2]["gf2_affine_rank"],
                        zero_desc[r2]["entropy_bits_decimal"],
                        zero_desc[r2]["bijective"],
                    ],
                },
            }
        )
    return out


def _summarize_joint_survivors(entries, limit=10):
    out = []
    for e in sorted(entries, key=lambda z: tuple(z["rules"]))[:limit]:
        out.append(
            {
                "rules": e["rules"],
                "contexts": [
                    {"name": d[0], "r1": d[1], "r2": d[2]} for d in e["contexts"]
                ],
            }
        )
    return out


# ---------------------------------------------------------------------------
# Aggregate results entry point


def build_results() -> dict:
    return {
        "lane": "round3-l7-contextual-adversarial-followup",
        "witness_90_vs_150": verify_rules_90_vs_150(),
        "witness_102_vs_170": verify_rules_102_vs_170(),
        "reversal_80_vs_95": reversal_80_vs_95(),
        "reversal_90_vs_170": reversal_90_vs_170(),
        "reversal_lane4_1_vs_127": reversal_lane4_1_vs_127(),
        "collision_group_scan": scan_collision_groups(),
    }


def main() -> None:
    out = build_results()
    path = Path(__file__).resolve().parent / "round3_followup_results.json"
    path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
