"""Fresh exact primitives for Round-4 adversarial replication (lane 8).

Everything here is implemented from the published definitions: finite Mealy
machines/environments, elementary CA block/ring steps, open-rectangle graph
tensors, exact rational/GF(2) linear algebra, and party-local basis-permutation
isomorphism.  No other Round-4 lane module is imported.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Tuple

try:  # optional exact graph-isomorphism accelerator; fallback is pure Python
    import networkx as _nx
except Exception:  # pragma: no cover
    _nx = None

try:
    import sympy as _sp
except Exception:  # pragma: no cover
    _sp = None


# ---------------------------------------------------------------------------
# Small exact rational/GF(2) linear algebra
# ---------------------------------------------------------------------------


def ceil_log2(n: int) -> int:
    if n <= 0:
        raise ValueError("ceil_log2 expects a positive integer")
    return (n - 1).bit_length()


def rank_gf2_rows(rows: Iterable[int]) -> int:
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


def apply_rows_gf2(rows: Sequence[int], vec: int) -> int:
    out = 0
    for i, row in enumerate(rows):
        if (int(row) & int(vec)).bit_count() & 1:
            out |= 1 << i
    return out


def rank_q(matrix: Sequence[Sequence[Any]]) -> int:
    if not matrix or not matrix[0]:
        return 0
    a = [[Fraction(v) for v in row] for row in matrix]
    n, m = len(a), len(a[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if a[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        inv = a[r][c]
        a[r] = [x / inv for x in a[r]]
        for i in range(n):
            if i != r and a[i][c] != 0:
                f = a[i][c]
                a[i] = [a[i][j] - f * a[r][j] for j in range(m)]
        r += 1
        if r == n:
            break
    return r


def solve_affine_gf2(equations: Sequence[int], nvars: int):
    """Solve equations ``mask | rhs<<nvars`` over GF(2).

    Returns ``(particular, nullspace_basis, pivot_columns)`` or ``None``.
    """
    rows = [int(r) for r in equations]
    r = 0
    pivots: List[int] = []
    for col in range(nvars):
        piv = None
        for i in range(r, len(rows)):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> col) & 1):
                rows[i] ^= rows[r]
        pivots.append(col)
        r += 1
    for i in range(r, len(rows)):
        if (rows[i] >> nvars) & 1:
            return None
    part = 0
    for i, col in enumerate(pivots):
        if (rows[i] >> nvars) & 1:
            part |= 1 << col
    pset = set(pivots)
    null: List[int] = []
    for f in range(nvars):
        if f in pset:
            continue
        v = 1 << f
        for i, col in enumerate(pivots):
            if (rows[i] >> f) & 1:
                v |= 1 << col
        null.append(v)
    return part, null, pivots


def sha256_json(obj: Any) -> str:
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


# ---------------------------------------------------------------------------
# Elementary CA primitives (definitions from context.md / ROUND4_BRIEF.md)
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    return (rule >> (4 * left + 2 * centre + right)) & 1


def block_step(rule: int, w: int, x: int, b: int) -> int:
    L = (b >> 1) & 1
    R = b & 1
    y = 0
    for i in range(w):
        l = L if i == 0 else (x >> (i - 1)) & 1
        c = (x >> i) & 1
        r = R if i == w - 1 else (x >> (i + 1)) & 1
        y |= rule_bit(rule, l, c, r) << i
    return y


def ring_step(rule: int, N: int, g: int) -> int:
    y = 0
    for i in range(N):
        l = (g >> ((i - 1) % N)) & 1
        c = (g >> i) & 1
        r = (g >> ((i + 1) % N)) & 1
        y |= rule_bit(rule, l, c, r) << i
    return y


def trace_label(x: int, w: int, mode: str) -> int:
    if mode == "pair":
        return (((x >> 0) & 1) << 1) | ((x >> (w - 1)) & 1)
    if mode == "left":
        return (x >> 0) & 1
    if mode == "right":
        return (x >> (w - 1)) & 1
    if mode == "parity":
        return ((x >> 0) & 1) ^ ((x >> (w - 1)) & 1)
    if mode == "none":
        return 0
    raise KeyError(mode)


def final_label(x: int, w: int, mode: str) -> int:
    if mode == "full":
        return x
    if mode == "parity":
        return x.bit_count() & 1
    if mode == "site0":
        return (x >> 0) & 1
    if mode == "siteR":
        return (x >> (w - 1)) & 1
    if mode == "none":
        return 0
    raise KeyError(mode)


def reflect_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for r in (0, 1):
                out |= rule_bit(rule, r, c, l) << (4 * l + 2 * c + r)
    return out


def dual_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for r in (0, 1):
                out |= (1 ^ rule_bit(rule, 1 - l, 1 - c, 1 - r)) << (
                    4 * l + 2 * c + r
                )
    return out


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
        for l in (0, 1)
        for cc in (0, 1)
        for r in (0, 1)
    )


# ---------------------------------------------------------------------------
# Open-rectangle CA graph tensors
# ---------------------------------------------------------------------------

PORT_ORDER = ("I", "L", "R", "F", "LT", "RT")
PARTY_GROUPS = {
    "left_wall": ("L", "LT"),
    "right_wall": ("R", "RT"),
    "bottom": ("I",),
    "top": ("F",),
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


def port_lengths(w: int, h: int) -> Dict[str, int]:
    return {"I": w, "L": h, "R": h, "F": w, "LT": h, "RT": h}


def port_list(w: int, h: int) -> List[Tuple[str, int]]:
    lengths = port_lengths(w, h)
    return [(g, i) for g in PORT_ORDER for i in range(lengths[g])]


def relation_for_rules(rules: Sequence[int], w: int, h: int):
    if len(rules) != w:
        raise ValueError("rules length must equal w")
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
                        l = L if i == 0 else (x >> (i - 1)) & 1
                        c = (x >> i) & 1
                        r = R if i == w - 1 else (x >> (i + 1)) & 1
                        xn |= rule_bit(rules[i], l, c, r) << i
                    x = xn
                    states.append(x)
                lt = 0
                rt = 0
                for t in range(h):
                    lt |= (states[t] & 1) << t
                    rt |= ((states[t] >> (w - 1)) & 1) << t
                rel[(x0, ls, rs)] = (states[h], lt, rt)
    return rel


def entries_for_rule(rule: int, w: int, h: int) -> List[Dict[Tuple[str, int], int]]:
    rel = relation_for_rules([rule] * w, w, h)
    out = []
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
        out.append(vals)
    return out


def party_cut_ports(cut_name: str, w: int, h: int):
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


def _sparse_flatten(entries, side_ports, rest_ports):
    rows: Dict[int, List[int]] = defaultdict(list)
    for vals in entries:
        a = 0
        for j, p in enumerate(side_ports):
            a |= (vals[p] & 1) << j
        b = 0
        for j, p in enumerate(rest_ports):
            b |= (vals[p] & 1) << j
        rows[a].append(b)
    return rows


def _gram_block(rows: Dict[int, List[int]], side_dim: int):
    supports = [set(rows.get(i, ())) for i in range(side_dim)]
    nz = [i for i in range(side_dim) if supports[i]]
    G = [[0] * len(nz) for _ in range(len(nz))]
    for ii, i in enumerate(nz):
        si = supports[i]
        for jj in range(ii, len(nz)):
            j = nz[jj]
            ov = len(si & supports[j])
            G[ii][jj] = ov
            G[jj][ii] = ov
    return G, nz


def _charpoly_with_zeros(G: Sequence[Sequence[int]], side_dim: int) -> Tuple[int, ...]:
    nz = len(G)
    if nz == 0:
        return (1,) + (0,) * side_dim
    if _sp is None:  # pragma: no cover
        raise RuntimeError("sympy is required for exact Gram characteristic polynomials")
    M = _sp.Matrix(G)
    cp = [int(x) for x in M.charpoly().all_coeffs()]
    return tuple(cp + [0] * (side_dim - nz))


def cut_spectrum(rule: int, w: int, h: int, cut_name: str) -> dict:
    entries = entries_for_rule(rule, w, h)
    pa, pb, side_name = party_cut_ports(cut_name, w, h)
    side_dim = 1 << len(pa)
    rows = _sparse_flatten(entries, pa, pb)
    G, nz = _gram_block(rows, side_dim)
    if _sp is None:  # pragma: no cover
        raise RuntimeError("sympy required")
    M = _sp.Matrix(G) if G else _sp.zeros(0, 0)
    rank = int(M.rank()) if G else 0
    cp = _charpoly_with_zeros(G, side_dim)
    return {
        "rank": rank,
        "charpoly": cp,
        "side_dim": side_dim,
        "matrix_shape": [side_dim, 1 << len(pb)],
        "gram_side": side_name,
    }


def seven_spectra(rule: int, w: int, h: int) -> Dict[str, dict]:
    return {name: cut_spectrum(rule, w, h, name) for name in FOUR_PARTY_CUTS}


def spectrum_key(spec: Mapping[str, dict]) -> Tuple:
    return tuple(
        (name, spec[name]["rank"], spec[name]["charpoly"]) for name in FOUR_PARTY_CUTS
    )


def rank_key(spec: Mapping[str, dict]) -> Tuple:
    return tuple(spec[name]["rank"] for name in FOUR_PARTY_CUTS)


def party_basis_support(rule: int, w: int, h: int) -> FrozenSet[Tuple[int, int, int, int]]:
    rel = relation_for_rules([rule] * w, w, h)
    sup = set()
    for (x0, ls, rs), (final, lt, rt) in rel.items():
        sup.add((ls | (lt << h), rs | (rt << h), x0, final))
    return frozenset(sup)


def apply_party_permutations(support: Iterable[Tuple[int, int, int, int]], perms):
    return frozenset(
        (perms[0][a], perms[1][b], perms[2][c], perms[3][d])
        for a, b, c, d in support
    )


def _joint_wl_colors(sup_a, sup_b, dims):
    """Joint 1-WL colours for two 4-uniform party-labelled hypergraphs."""
    verts = [(side, p, i) for side in (0, 1) for p, d in enumerate(dims) for i in range(d)]
    inc = {0: defaultdict(list), 1: defaultdict(list)}
    for side, sup in ((0, sup_a), (1, sup_b)):
        for t in sup:
            for p in range(4):
                inc[side][(side, p, t[p])].append(t)
    # include degree and per-other-party pair-count signature at initial colours
    keyof = {}
    for v in verts:
        side, p, i = v
        degs = []
        for q in range(4):
            if q == p:
                continue
            degs.append(len({t[q] for t in inc[side].get(v, ())}))
        keyof[v] = (p, len(inc[side].get(v, ())), tuple(sorted(degs)))
    cmap = {k: j for j, k in enumerate(sorted(set(keyof.values())))}
    colors = {v: cmap[keyof[v]] for v in verts}
    for _ in range(20):
        newkey = {}
        for v in verts:
            side, p, i = v
            sig = []
            for t in inc[side].get(v, ()):
                sig.append(tuple(colors[(side, q, t[q])] for q in range(4) if q != p))
            sig.sort()
            newkey[v] = (colors[v], tuple(sig))
        cmap = {k: j for j, k in enumerate(sorted(set(newkey.values())))}
        newcol = {v: cmap[newkey[v]] for v in verts}
        if len(cmap) == len(set(colors.values())):
            colors = newcol
            break
        colors = newcol
    return colors


def party_local_basis_perm_witness(
    sup_a: FrozenSet[Tuple[int, int, int, int]],
    sup_b: FrozenSet[Tuple[int, int, int, int]],
    dims: Sequence[int],
):
    """Return party-local basis permutations mapping sup_a to sup_b, or None.

    Uses exact joint colour refinement to rule out non-isomorphism, then VF2
    graph isomorphism (or a pure-Python backtracking fallback) on the coloured
    hypergraph incidence graph.  The returned permutations are verified by
    direct support mapping before return.
    """
    if len(sup_a) != len(sup_b):
        return None
    colors = _joint_wl_colors(sup_a, sup_b, dims)
    # align party vertex colours per party as a necessary condition (colours are
    # globally aligned because both sides were refined jointly)
    for p, d in enumerate(dims):
        if Counter(colors[(0, p, i)] for i in range(d)) != Counter(
            colors[(1, p, i)] for i in range(d)
        ):
            return None
    if _nx is not None:
        Ga = _nx.Graph()
        Gb = _nx.Graph()
        for p, d in enumerate(dims):
            for i in range(d):
                Ga.add_node(("v", p, i), col=colors[(0, p, i)])
                Gb.add_node(("v", p, i), col=colors[(1, p, i)])
        for k, t in enumerate(sorted(sup_a)):
            Ga.add_node(("e", k), col=("e",))
            for p in range(4):
                Ga.add_edge(("e", k), ("v", p, t[p]))
        for k, t in enumerate(sorted(sup_b)):
            Gb.add_node(("e", k), col=("e",))
            for p in range(4):
                Gb.add_edge(("e", k), ("v", p, t[p]))
        gm = _nx.algorithms.isomorphism.GraphMatcher(
            Ga, Gb, node_match=lambda x, y: x["col"] == y["col"]
        )
        if not gm.is_isomorphic():
            return None
        mp = gm.mapping
        perms = []
        for p, d in enumerate(dims):
            perm = [None] * d
            for i in range(d):
                perm[i] = mp[("v", p, i)][2]
            perms.append(perm)
        if apply_party_permutations(sup_a, perms) != sup_b:
            return None
        return perms
    # fallback coloured backtracking (no networkx)
    class_a = defaultdict(list)
    class_b = defaultdict(list)
    for p, d in enumerate(dims):
        for i in range(d):
            class_a[(p, colors[(0, p, i)])].append(i)
            class_b[(p, colors[(1, p, i)])].append(i)
    cand = {}
    for p, d in enumerate(dims):
        for i in range(d):
            cand[(p, i)] = list(class_b[(p, colors[(0, p, i)])])
    maps = {}
    used = [set() for _ in range(4)]
    remaining = [(p, i) for p, d in enumerate(dims) for i in range(d)]

    def rec(rem):
        if not rem:
            return apply_party_permutations(
                sup_a,
                [[maps[(p, i)] for i in range(dims[p])] for p in range(4)],
            ) == sup_b
        best = None
        for v in rem:
            p, _ = v
            av = [u for u in cand[v] if u not in used[p]]
            if best is None or len(av) < best[0]:
                best = (len(av), v, av)
                if len(av) <= 1:
                    break
        if best[0] == 0:
            return False
        _, v, av = best
        p, _ = v
        rem2 = [x for x in rem if x != v]
        for u in av:
            maps[v] = u
            used[p].add(u)
            if rec(rem2):
                return True
            del maps[v]
            used[p].remove(u)
        return False

    if rec(remaining):
        return [[maps[(p, i)] for i in range(dims[p])] for p in range(4)]
    return None


def port_cut_rank_for_side_ports(
    rule: int, w: int, h: int, side_ports: Sequence[Tuple[str, int]]
) -> int:
    entries = entries_for_rule(rule, w, h)
    all_ports = port_list(w, h)
    side_set = set(side_ports)
    rest_ports = [p for p in all_ports if p not in side_set]
    rows = _sparse_flatten(entries, list(side_ports), rest_ports)
    G, nz = _gram_block(rows, 1 << len(side_ports))
    if not G:
        return 0
    if _sp is None:  # pragma: no cover
        raise RuntimeError("sympy required")
    return int(_sp.Matrix(G).rank())


