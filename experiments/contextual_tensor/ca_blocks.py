"""Exact open-rectangle CA tensors, closures, gluing, and rank certificates.

The definitions match ``experiments/transducer/rectangle.py``:
for width ``w`` and horizon ``h`` the ports are ``I`` (w bits), ``L`` (h bits),
``R`` (h bits), ``F`` (w bits), ``LT`` (h bits), ``RT`` (h bits).  The tensor
is the 0/1 indicator of the deterministic synchronous relation
``(I,L,R) -> (F,LT,RT)``.  All ranks and characteristic polynomials here are
exact over Q (0/1 indicator entries); linear transfer maps over GF(2) are
computed separately and exact.

This module also supports heterogeneous cells for explicit neighbor gluing:
``rules`` is a list of length ``w`` giving the radius-one rule at each cell.
"""

from __future__ import annotations

from collections import defaultdict
from itertools import permutations, product
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

from .exact_linalg import (
    apply_rows_gf2,
    charpoly_int_gram,
    gram_matrix,
    rank_fraction,
    rank_gf2_rows,
)

# Port groups and the seven four-party bipartitions used by the transducer
# lane, in the same canonical order.
FOUR_PARTY_CUTS: Dict[str, Tuple[str, ...]] = {
    "left_wall": ("left_wall",),
    "right_wall": ("right_wall",),
    "bottom": ("bottom",),
    "top": ("top",),
    "left_wall+right_wall": ("left_wall", "right_wall"),
    "left_wall+bottom": ("left_wall", "bottom"),
    "left_wall+top": ("left_wall", "top"),
}
PARTY_GROUPS: Dict[str, Tuple[str, ...]] = {
    "left_wall": ("L", "LT"),
    "right_wall": ("R", "RT"),
    "bottom": ("I",),
    "top": ("F",),
}
PORT_ORDER: Tuple[str, ...] = ("I", "L", "R", "F", "LT", "RT")
CLOSURE_FNS = {
    "zero": lambda x: 0,
    "one": lambda x: 1,
    "id": lambda x: x,
    "not": lambda x: 1 - x,
}


def port_lengths(w: int, h: int) -> Dict[str, int]:
    return {"I": w, "L": h, "R": h, "F": w, "LT": h, "RT": h}


def port_list(w: int, h: int) -> List[Tuple[str, int]]:
    lengths = port_lengths(w, h)
    return [(g, i) for g in PORT_ORDER for i in range(lengths[g])]


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    """Elementary radius-one rule: bit index 4*left + 2*centre + right."""
    return (rule >> (4 * left + 2 * centre + right)) & 1


# ---------------------------------------------------------------------------
# Deterministic relations, entries, and heterogeneous cells
# ---------------------------------------------------------------------------

def relation_for_rules(
    rules: Sequence[int], w: int, h: int
) -> Dict[Tuple[int, int, int], Tuple[int, int, int]]:
    """Exact open-rectangle relation for a list of w cell rules."""
    if len(rules) != w:
        raise ValueError("rules must have length w")
    if w < 1 or h < 0:
        raise ValueError("require w >= 1 and h >= 0")
    rel: Dict[Tuple[int, int, int], Tuple[int, int, int]] = {}
    for x0 in range(1 << w):
        for ls in range(1 << h):
            for rs in range(1 << h):
                x = x0
                states = [x]
                for t in range(h):
                    L = (ls >> t) & 1
                    R = (rs >> t) & 1
                    xn = 0
                    for i in range(w):
                        left = L if i == 0 else (x >> (i - 1)) & 1
                        centre = (x >> i) & 1
                        right = R if i == w - 1 else (x >> (i + 1)) & 1
                        y = rule_bit(rules[i], left, centre, right)
                        xn |= y << i
                    x = xn
                    states.append(x)
                lt = 0
                rt = 0
                for t in range(h):
                    lt |= (states[t] & 1) << t
                    rt |= ((states[t] >> (w - 1)) & 1) << t
                rel[(x0, ls, rs)] = (states[h], lt, rt)
    return rel


def entries_for_rules(
    rules: Sequence[int], w: int, h: int
) -> List[Dict[Tuple[str, int], int]]:
    """Port-assignment dicts for every consistent relation entry."""
    rel = relation_for_rules(rules, w, h)
    entries: List[Dict[Tuple[str, int], int]] = []
    for (x0, ls, rs), (final, lt, rt) in rel.items():
        vals: Dict[Tuple[str, int], int] = {}
        for i in range(w):
            vals[("I", i)] = (x0 >> i) & 1
            vals[("F", i)] = (final >> i) & 1
        for t in range(h):
            vals[("L", t)] = (ls >> t) & 1
            vals[("R", t)] = (rs >> t) & 1
            vals[("LT", t)] = (lt >> t) & 1
            vals[("RT", t)] = (rt >> t) & 1
        entries.append(vals)
    return entries


def entries_for_rule(rule: int, w: int, h: int) -> List[Dict[Tuple[str, int], int]]:
    return entries_for_rules([rule] * w, w, h)


# ---------------------------------------------------------------------------
# Flattenings and spectra
# ---------------------------------------------------------------------------

def flatten_port_matrix(
    entries: Sequence[Mapping[Tuple[str, int], int]],
    side_ports: Sequence[Tuple[str, int]],
    rest_ports: Sequence[Tuple[str, int]],
) -> List[List[int]]:
    """Exact 0/1/indicator-multiplicity matrix of entries projected to ports.

    Repeated projected assignments add multiplicities (so the matrix is the
    exact contraction/restriction tensor if multiple hidden assignments map to
    the same retained pair).  For deterministic full-relation entries every
    row/column pair appears at most once.
    """
    nrows = 1 << len(side_ports)
    ncols = 1 << len(rest_ports)
    mat = [[0] * ncols for _ in range(nrows)]
    for vals in entries:
        a = 0
        for j, p in enumerate(side_ports):
            a |= (vals[p] & 1) << j
        b = 0
        for j, p in enumerate(rest_ports):
            b |= (vals[p] & 1) << j
        mat[a][b] += 1
    return mat


def party_cut_ports(
    cut_name: str, w: int, h: int
) -> Tuple[List[Tuple[str, int]], List[Tuple[str, int]], str]:
    """Port lists on each side of one of the seven four-party cuts.

    Returns ``(side_ports, rest_ports, side_name)``.  The side order follows
    the ``PORT_ORDER`` inside each party and ``PARTY_GROUPS`` across parties.
    """
    lengths = port_lengths(w, h)
    side_parties = FOUR_PARTY_CUTS[cut_name]
    side_groups: List[str] = []
    rest_groups: List[str] = []
    for party, groups in PARTY_GROUPS.items():
        target = side_groups if party in side_parties else rest_groups
        target.extend(groups)
    pa = [(g, i) for g in side_groups for i in range(lengths[g])]
    pb = [(g, i) for g in rest_groups for i in range(lengths[g])]
    if len(pa) > len(pb):
        pa, pb = pb, pa
        side_name = "complement"
    else:
        side_name = "+".join(side_parties)
    return pa, pb, side_name


def cut_rank(rule: int, w: int, h: int, cut_name: str) -> int:
    entries = entries_for_rule(rule, w, h)
    pa, pb, _ = party_cut_ports(cut_name, w, h)
    return rank_fraction(flatten_port_matrix(entries, pa, pb))


def rank_profile(rule: int, w: int, h: int) -> Dict[str, int]:
    entries = entries_for_rule(rule, w, h)
    out = {}
    for name in FOUR_PARTY_CUTS:
        pa, pb, _ = party_cut_ports(name, w, h)
        out[name] = rank_fraction(flatten_port_matrix(entries, pa, pb))
    return out


def cut_spectrum(rule: int, w: int, h: int, cut_name: str) -> dict:
    """Exact rational rank and Gram characteristic polynomial for one cut."""
    entries = entries_for_rule(rule, w, h)
    pa, pb, side_name = party_cut_ports(cut_name, w, h)
    mat = flatten_port_matrix(entries, pa, pb)
    cp = charpoly_int_gram(gram_matrix(mat))
    return {
        "rank": rank_fraction(mat),
        "gram_charpoly": list(cp),
        "gram_side_dim": len(mat),
        "gram_side": side_name,
        "matrix_shape": [len(mat), len(mat[0]) if mat else 0],
    }


def all_seven_spectra(rule: int, w: int, h: int) -> Dict[str, dict]:
    return {name: cut_spectrum(rule, w, h, name) for name in FOUR_PARTY_CUTS}


def spectra_equal(spec_a: Mapping[str, dict], spec_b: Mapping[str, dict]) -> bool:
    return all(
        spec_a[name]["rank"] == spec_b[name]["rank"]
        and spec_a[name]["gram_charpoly"] == spec_b[name]["gram_charpoly"]
        for name in FOUR_PARTY_CUTS
    )


def all_port_cut_rank_vector(rule: int, w: int, h: int) -> Tuple[int, ...]:
    """Ranks over all bipartitions of individual boundary ports up to complement.

    Fixes the highest-index port on the complement side to remove the
    complement duplicate; for ``w=1,h=2`` there are 10 ports and 511 cuts.
    """
    ports = port_list(w, h)
    n = len(ports)
    entries = entries_for_rule(rule, w, h)
    out = []
    for mask in range(1, 1 << (n - 1)):
        side = [ports[i] for i in range(n) if (mask >> i) & 1]
        rest = [ports[i] for i in range(n) if not ((mask >> i) & 1)]
        out.append(rank_fraction(flatten_port_matrix(entries, side, rest)))
    return tuple(out)


# ---------------------------------------------------------------------------
# Explicit boundary environments and neighbor gluing
# ---------------------------------------------------------------------------

def closure_entries(
    rule: int, w: int, h: int, fn_name: str
) -> List[Dict[Tuple[str, int], int]]:
    """Contract the right wall (R,RT) with environment R_t = fn(RT_t).

    The environment tensor is ``E(R,RT) = delta_{R_t = fn(RT_t)}`` for all t;
    both right-wall legs are summed/contracted, leaving ``I,L,F,LT``.
    """
    fn = CLOSURE_FNS[fn_name]
    retained = (
        [("I", i) for i in range(w)]
        + [("L", t) for t in range(h)]
        + [("F", i) for i in range(w)]
        + [("LT", t) for t in range(h)]
    )
    out: List[Dict[Tuple[str, int], int]] = []
    for vals in entries_for_rule(rule, w, h):
        if all(fn(vals[("RT", t)]) == vals[("R", t)] for t in range(h)):
            out.append({p: vals[p] for p in retained})
    return out


def closure_profile(rule: int, w: int, h: int, fn_name: str) -> Dict[str, int]:
    entries = closure_entries(rule, w, h, fn_name)
    groups = {
        "left": [("L", t) for t in range(h)] + [("LT", t) for t in range(h)],
        "bottom": [("I", i) for i in range(w)],
        "top": [("F", i) for i in range(w)],
    }
    names = list(groups)
    out = {}
    for i in range(3):
        side = [names[i]]
        rest = [names[k] for k in range(3) if k != i]
        pa = [p for g in side for p in groups[g]]
        pb = [p for g in rest for p in groups[g]]
        out[names[i]] = rank_fraction(flatten_port_matrix(entries, pa, pb))
    return out


def closure_behavior_signature(rule: int, w: int, h: int, fn_name: str) -> tuple:
    entries = closure_entries(rule, w, h, fn_name)
    return tuple(sorted(tuple(sorted(e.items())) for e in entries))


def neighbor_entries(rule: int, neighbor_rule: int, w: int, h: int) -> List[Dict[Tuple[str, int], int]]:
    """Heterogeneous width-(w+1) block: [rule]*w on left, neighbor on right."""
    return entries_for_rules([rule] * w + [neighbor_rule], w + 1, h)


def neighbor_rank_profile(
    rule: int, neighbor_rule: int, w: int, h: int
) -> Dict[str, int]:
    entries = neighbor_entries(rule, neighbor_rule, w, h)
    out = {}
    for name in FOUR_PARTY_CUTS:
        pa, pb, _ = party_cut_ports(name, w + 1, h)
        out[name] = rank_fraction(flatten_port_matrix(entries, pa, pb))
    return out


def relation_signature(
    rules: Sequence[int], w: int, h: int
) -> tuple:
    rel = relation_for_rules(rules, w, h)
    return tuple(sorted(rel.items()))


# ---------------------------------------------------------------------------
# Explicit spatial gluing of two open blocks (generalized compose_horizontal)
# ---------------------------------------------------------------------------

def glue_relations(
    left_rules: Sequence[int],
    right_rules: Sequence[int],
    h: int,
) -> Dict[Tuple[int, int, int], Tuple[int, int, int]]:
    """Glue left width ``wL`` block to right width ``wR`` block.

    Identifies left R input with right LT output and right L input with left
    RT output at every time, sums over the h-bit interface labels, and returns
    the combined deterministic relation.  Raises if the contraction is not
    deterministic with unique output.
    """
    wL = len(left_rules)
    wR = len(right_rules)
    left = relation_for_rules(left_rules, wL, h)
    right = relation_for_rules(right_rules, wR, h)
    combined: Dict[Tuple[int, int, int], Tuple[int, int, int]] = {}
    # Combined inputs: (x0L | x0R<<wL, L_external, R_external).
    for (x0L, lext, _b_unused) in product(
        range(1 << wL), range(1 << h), [0]
    ):
        for x0R in range(1 << wR):
            for rext in range(1 << h):
                matches = []
                for a in range(1 << h):  # a = left RT = right L
                    for b in range(1 << h):  # b = left R = right LT
                        lo = left.get((x0L, lext, b))
                        if lo is None or lo[2] != a:
                            continue
                        ro = right.get((x0R, a, rext))
                        if ro is None or ro[1] != b:
                            continue
                        matches.append((lo, ro))
                if len(matches) != 1:
                    raise ValueError(
                        f"gluing not deterministic: {len(matches)} matches"
                    )
                lo, ro = matches[0]
                key = (x0L | (x0R << wL), lext, rext)
                combined[key] = (lo[0] | (ro[0] << wL), lo[1], ro[2])
    return combined


def verify_gluing_exact(
    left_rules: Sequence[int], right_rules: Sequence[int], h: int
) -> bool:
    """Compare glued relation to direct heterogeneous simulation."""
    direct = relation_for_rules(list(left_rules) + list(right_rules), len(left_rules) + len(right_rules), h)
    return glue_relations(left_rules, right_rules, h) == direct


# ---------------------------------------------------------------------------
# Linear transfer map of an affine/linear CA rectangle over GF(2)
# ---------------------------------------------------------------------------

def transfer_map_gf2(rule: int, w: int, h: int) -> dict:
    """Affine representation of the open rectangle map over GF(2).

    Input bit order: I0..I(w-1), L0..L(h-1), R0..R(h-1).
    Output bit order: F0..F(w-1), LT0..LT(h-1), RT0..RT(h-1).
    Returns rows (bit masks) of the linear part, constant, and whether the map
    is affine; for a GF(2)-linear elementary rule the constant is 0.
    """
    rel = relation_for_rules([rule] * w, w, h)
    n_in = w + 2 * h
    n_out = w + 2 * h

    def enc_in(inp):
        x0, ls, rs = inp
        code = 0
        for i in range(w):
            code |= ((x0 >> i) & 1) << i
        for t in range(h):
            code |= ((ls >> t) & 1) << (w + t)
        for t in range(h):
            code |= ((rs >> t) & 1) << (w + h + t)
        return code

    def enc_out(out):
        final, lt, rt = out
        code = 0
        for i in range(w):
            code |= ((final >> i) & 1) << i
        for t in range(h):
            code |= ((lt >> t) & 1) << (w + t)
        for t in range(h):
            code |= ((rt >> t) & 1) << (w + h + t)
        return code

    table = {enc_in(inp): enc_out(out) for inp, out in rel.items()}
    constant = table[0]
    columns = [table[1 << j] ^ constant for j in range(n_in)]
    rows = []
    for k in range(n_out):
        mask = 0
        for j, col in enumerate(columns):
            if (col >> k) & 1:
                mask |= 1 << j
        rows.append(mask)
    affine = True
    for x in range(1 << n_in):
        val = constant
        for j in range(n_in):
            if (x >> j) & 1:
                val ^= columns[j]
        if val != table[x]:
            affine = False
            break
    return {
        "n_in": n_in,
        "n_out": n_out,
        "constant": constant,
        "columns": columns,
        "rows": rows,
        "affine": affine,
        "linear": affine and constant == 0,
        "input_order": [f"I{i}" for i in range(w)] + [f"L{t}" for t in range(h)] + [f"R{t}" for t in range(h)],
        "output_order": [f"F{i}" for i in range(w)] + [f"LT{t}" for t in range(h)] + [f"RT{t}" for t in range(h)],
    }


def contextual_rank_ca_interior_observe_F(rule: int, w: int, h: int) -> dict:
    """U = interior inputs with L=R=0; W = projection onto F outputs."""
    tm = transfer_map_gf2(rule, w, h)
    n_in = tm["n_in"]
    n_out = tm["n_out"]
    # U basis: unit vectors on I coordinates (first w input bits).
    U_basis = [1 << i for i in range(w)]
    # W rows: unit coordinate observations of F bits (first w output bits).
    W_rows = [1 << k for k in range(w)]
    A_rows = []
    for W in W_rows:
        row = 0
        for c, u in enumerate(U_basis):
            tu = apply_rows_gf2(tm["rows"], u)
            if (W & tu).bit_count() & 1:
                row |= 1 << c
        A_rows.append(row)
    ctx_rank = rank_gf2_rows(A_rows)
    full_rank = rank_gf2_rows(tm["rows"])
    return {
        "rule": rule,
        "w": w,
        "h": h,
        "linear": tm["linear"],
        "affine": tm["affine"],
        "full_transfer_rank": full_rank,
        "A_rows": A_rows,
        "U_basis": U_basis,
        "W_rows": W_rows,
        "contextual_rank": ctx_rank,
    }


# ---------------------------------------------------------------------------
# Conventional invariants and frame/port audit helpers
# ---------------------------------------------------------------------------

def rule_truth_table(rule: int) -> Tuple[int, ...]:
    return tuple(rule_bit(rule, l, c, r) for l in (0, 1) for c in (0, 1) for r in (0, 1))


def rule_weight(rule: int) -> int:
    return sum(rule_truth_table(rule))


def rule_is_affine(rule: int) -> bool:
    d = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ d
    b = rule_bit(rule, 0, 1, 0) ^ d
    c = rule_bit(rule, 0, 0, 1) ^ d
    return all(
        rule_bit(rule, l, cc, r) == (a * l ^ b * cc ^ c * r ^ d)
        for l in (0, 1) for cc in (0, 1) for r in (0, 1)
    )


def rule_image_size(rule: int, w: int, h: int) -> int:
    rel = relation_for_rules([rule] * w, w, h)
    return len(set(rel.values()))


def _agl_maps_3():
    """All invertible affine maps on GF(2)^3 with output complement."""
    xs = list(product((0, 1), repeat=3))
    nz = [v for v in xs if v != (0, 0, 0)]
    maps = []
    for cols in permutations(nz, 3):
        outs = set()
        for x in xs:
            y = tuple(
                x[0] * cols[0][i] ^ x[1] * cols[1][i] ^ x[2] * cols[2][i]
                for i in range(3)
            )
            outs.add(y)
        if len(outs) == 8:
            maps.append(cols)
    return xs, maps


_AGL_XS, _AGL_MATS = _agl_maps_3()


def rule_agl_representative(rule: int) -> int:
    """Canonical representative under AGL(3,2) input transforms + output complement."""
    table = {x: rule_bit(rule, *x) for x in _AGL_XS}
    best = rule
    bits = [_AGL_XS.index(x) for x in _AGL_XS]
    for cols in _AGL_MATS:
        for t in _AGL_XS:
            for e in (0, 1):
                value = 0
                for idx, x in enumerate(_AGL_XS):
                    y = tuple(
                        x[0] * cols[0][i] ^ x[1] * cols[1][i] ^ x[2] * cols[2][i] ^ t[i]
                        for i in range(3)
                    )
                    bit = table[y] ^ e
                    value |= bit << bits[idx]
                if value < best:
                    best = value
    return best


def party_basis_support(rule: int, w: int, h: int) -> frozenset:
    """Support as tuples of the four party basis indices.

    Party basis indices: left = L | (LT << h), right = R | (RT << h),
    bottom = I (w bits), top = F (w bits).
    """
    rel = relation_for_rules([rule] * w, w, h)
    sup = set()
    for (x0, ls, rs), (final, lt, rt) in rel.items():
        sup.add((ls | (lt << h), rs | (rt << h), x0, final))
    return frozenset(sup)


def apply_party_permutations(
    support: frozenset, perms: Sequence[Sequence[int]]
) -> frozenset:
    return frozenset(
        (
            perms[0][t[0]],
            perms[1][t[1]],
            perms[2][t[2]],
            perms[3][t[3]],
        )
        for t in support
    )


def hyperoct_group_permutations(nbits: int) -> List[Tuple[int, ...]]:
    """Coordinate permutations plus bit flips on ``nbits`` party basis bits."""
    d = 1 << nbits
    perms = set()
    for bitperm in permutations(range(nbits)):
        for flip in range(1 << nbits):
            p = [0] * d
            for x in range(d):
                y = 0
                for newpos in range(nbits):
                    oldpos = bitperm[newpos]
                    bit = ((x >> oldpos) & 1) ^ ((flip >> newpos) & 1)
                    y |= bit << newpos
                p[x] = y
            perms.add(tuple(p))
    return sorted(perms)


def coordinate_frame_equiv(
    support_a: frozenset,
    support_b: frozenset,
    nbits_per_party: Sequence[int],
) -> bool:
    """Check equivalence under party-local coordinate permutations + bit flips."""
    groups = [hyperoct_group_permutations(nb) for nb in nbits_per_party]
    m = 4
    proj_b = {
        tuple(range(k)): frozenset(tuple(t[i] for i in range(k)) for t in support_b)
        for k in range(1, m + 1)
    }

    def rec(k: int, chosen: List[Tuple[int, ...]]) -> bool:
        if k == m:
            return all(
                tuple(chosen[i][t[i]] for i in range(m)) in support_b
                for t in support_a
            )
        for p in groups[k]:
            img = {
                tuple(
                    (chosen[i][t[i]] if i < k else p[t[i]])
                    for i in range(k + 1)
                )
                for t in support_a
            }
            if img != set(proj_b[tuple(range(k + 1))]):
                continue
            if rec(k + 1, chosen + [p]):
                return True
        return False

    return rec(0, [])


def small_party_basis_perm_equiv(
    support_a: frozenset, support_b: frozenset, dims: Sequence[int]
) -> bool:
    """Exhaustive party-local basis-permutation equivalence for small dims (<=4)."""
    if any(d > 4 for d in dims):
        raise ValueError("small_party_basis_perm_equiv supports dims <= 4")
    perms = [list(permutations(range(d))) for d in dims]
    tgt0 = {t[0] for t in support_b}
    tgt01 = {(a, b) for a, b, c, d in support_b}
    tgt012 = {(a, b, c) for a, b, c, d in support_b}
    for p0 in perms[0]:
        if {p0[t[0]] for t in support_a} != tgt0:
            continue
        for p1 in perms[1]:
            if {(p0[a], p1[b]) for a, b, c, d in support_a} != tgt01:
                continue
            for p2 in perms[2]:
                if {(p0[a], p1[b], p2[c]) for a, b, c, d in support_a} != tgt012:
                    continue
                for p3 in perms[3]:
                    if {
                        (p0[a], p1[b], p2[c], p3[d])
                        for a, b, c, d in support_a
                    } == support_b:
                        return True
    return False


def slice_rank_multisets(rule: int, w: int, h: int) -> dict:
    """Sorted basis-slice flattening ranks for each party and rest bipartition.

    These are invariant under party-local basis permutations (not under
    arbitrary local GL, which mixes the slice basis).
    """
    rel = relation_for_rules([rule] * w, w, h)
    dims = [1 << (2 * h), 1 << (2 * h), 1 << w, 1 << w]
    # Build party tensor dictionary.
    T: Dict[Tuple[int, int, int, int], int] = {}
    for (x0, ls, rs), (final, lt, rt) in rel.items():
        key = (ls | (lt << h), rs | (rt << h), x0, final)
        T[key] = T.get(key, 0) + 1
    out = {}
    for party in range(4):
        rest = [q for q in range(4) if q != party]
        for cut in [(rest[0],), (rest[1],), (rest[2],)]:
            other = [q for q in rest if q not in cut]
            A = list(product(*[range(dims[q]) for q in cut]))
            B = list(product(*[range(dims[q]) for q in other]))
            aidx = {k: i for i, k in enumerate(A)}
            bidx = {k: i for i, k in enumerate(B)}
            ranks = []
            for v in range(dims[party]):
                mat = [[0] * len(B) for _ in range(len(A))]
                for key, amp in T.items():
                    if key[party] != v:
                        continue
                    a = tuple(key[q] for q in cut)
                    b = tuple(key[q] for q in other)
                    mat[aidx[a]][bidx[b]] += amp
                ranks.append(rank_fraction(mat))
            out[f"party{party}_cut{cut}"] = sorted(ranks)
    return out
