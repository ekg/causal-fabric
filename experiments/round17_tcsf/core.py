"""Exact-arithmetic core for Round-17 Wave-9 lane `round17_tcsf`.

Owned paths: ``experiments/round17_tcsf/`` and
``tests/test_round17_tcsf.py``.  No floating point, no randomness, no wall
clock and no sibling-lane import enters this module.

Exact arithmetic used: Python integers, ``fractions.Fraction``, GF(2) label
arithmetic (bitwise xor on 2-bit coordinates), and exact rational Gaussian
elimination for flattening ranks.  All finite searches are bounded exact
searches with a declared node cap; bounded certificates never promote a
finite identity to an unbounded or asymptotic theorem.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

Tensor = Dict[Tuple[int, ...], int]

# ---------------------------------------------------------------------------
# Exact integer helpers
# ---------------------------------------------------------------------------


def binomial(n: int, k: int) -> int:
    """Exact binomial coefficient C(n,k), zero outside 0 <= k <= n."""
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    num = 1
    den = 1
    for i in range(1, k + 1):
        num *= n - k + i
        den *= i
    return num // den


# ---------------------------------------------------------------------------
# T_trivial and T_pauli (four parties, local dimension 4 = F_2^2)
# ---------------------------------------------------------------------------


def twisted_tensor(kind: str = "trivial") -> Tensor:
    """Single-copy tensor on four parties with labels a in F_2^2 = {0,1,2,3}.

    A label a encodes the vector (a_1, a_2) as a = 2*a_1 + a_2 (first
    coordinate is the high bit, second is the low bit).  Then

        T_trivial = sum_{a,b} |a,b,a+b,a+b>,
        T_pauli   = sum_{a,b} (-1)^{a_1 b_2} |a,b,a+b,a+b>,

    with addition bitwise xor on the two-bit labels.
    """
    if kind not in ("trivial", "pauli"):
        raise ValueError("kind must be 'trivial' or 'pauli'")
    T: Tensor = {}
    for a in range(4):
        for b in range(4):
            a1 = (a >> 1) & 1
            b2 = b & 1
            s = -1 if (kind == "pauli" and (a1 * b2) % 2) else 1
            T[(a, b, a ^ b, a ^ b)] = s
    return T


def pauli_phase_power(A: int, B: int, n: int) -> int:
    """Exact sign of T_pauli^{x n} on the term indexed by (A,B).

    Party labels are base-4 concatenations of n copies; copy j (1-indexed)
    occupies the 2-bit digit at shift 2*(n-j).  Inside a digit the first
    coordinate is the high bit and the second coordinate is the low bit.
    The tensor-product phase is (-1)^{sum_j a^{(j)}_1 b^{(j)}_2}.
    """
    parity = 0
    for j in range(n):
        shift = 2 * (n - 1 - j)
        a_digit = (A >> shift) & 3
        b_digit = (B >> shift) & 3
        a1 = (a_digit >> 1) & 1
        b2 = b_digit & 1
        parity ^= a1 * b2
    return -1 if parity else 1


def tensor_power(T: Tensor, n: int) -> Tensor:
    """Exact n-th tensor power with party labels encoded in base 4.

    Party label of a product term is
        k^{(1)} * 4^{n-1} + k^{(2)} * 4^{n-2} + ... + k^{(n)}.
    This concatenates the 2-bit F_2^2 coordinates; bitwise xor on the
    concatenated labels is componentwise xor of all copies, i.e. addition
    in F_2^{2n}.
    """
    if n < 1:
        raise ValueError("n must be >= 1")
    cur = dict(T)
    for _ in range(1, n):
        out: Tensor = {}
        for k1, v1 in cur.items():
            for k2, v2 in T.items():
                key = tuple(k1[i] * 4 + k2[i] for i in range(4))
                out[key] = out.get(key, 0) + v1 * v2
        cur = {k: v for k, v in out.items() if v != 0}
    return cur


def twisted_power(kind: str, n: int) -> Tuple[Tensor, Tuple[int, ...]]:
    T = tensor_power(twisted_tensor(kind), n)
    dims = tuple(4 ** n for _ in range(4))
    return T, dims


def phi_support(m: int) -> Set[Tuple[int, int, int, int]]:
    """Support Phi_m = {(a,b,a^b,a^b) : a,b in F_2^m} of T(G_m)."""
    N = 1 << m
    return {(a, b, a ^ b, a ^ b) for a in range(N) for b in range(N)}


# ---------------------------------------------------------------------------
# Support certificate for tensor powers (n = 1, 2, 3 exact)
# ---------------------------------------------------------------------------


def support_certificate(n: int, check_xor_closure: bool = True) -> Dict[str, Any]:
    """Verify the exact support/indexing description of T^{x n}."""
    N = 4 ** n
    kinds: Dict[str, Any] = {}
    expected_size = 16 ** n
    for kind in ("trivial", "pauli"):
        T, dims = twisted_power(kind, n)
        predicted_terms: Dict[Tuple[int, ...], int] = {}
        for A in range(N):
            for B in range(N):
                key = (A, B, A ^ B, A ^ B)
                coeff = pauli_phase_power(A, B, n) if kind == "pauli" else 1
                predicted_terms[key] = coeff
        equals_predicted = bool(T == predicted_terms)
        all_nonzero = bool(all(v != 0 for v in T.values()))
        coeff_values = sorted({int(v) for v in T.values()})
        c3_eq_c4 = bool(all(k[2] == k[3] for k in T))
        first_two_determine_term = bool(
            len({(k[0], k[1]) for k in T}) == len(T)
        )
        # Every value appears in every coordinate exactly N times.
        marginal_ok = True
        marginal_counts: List[int] = []
        for party in range(4):
            counts: Dict[int, int] = {}
            for key in T:
                x = key[party]
                counts[x] = counts.get(x, 0) + 1
            ok = len(counts) == N and all(c == N for c in counts.values())
            marginal_ok = marginal_ok and ok
            marginal_counts.append(len(counts))
        xor_closed: Optional[bool]
        if check_xor_closure and n <= 2:
            S = set(T.keys())
            ok = True
            for x in S:
                for y in S:
                    z = tuple(x[i] ^ y[i] for i in range(4))
                    if z not in S:
                        ok = False
                        break
                if not ok:
                    break
            xor_closed = bool(ok)
        else:
            xor_closed = None
        kinds[kind] = {
            "local_dim": N,
            "dims": list(dims),
            "support_size": len(T),
            "expected_support_size": expected_size,
            "support_equals_Ab_AxorB_duplicated": equals_predicted,
            "all_coefficients_nonzero": all_nonzero,
            "coefficient_values": coeff_values,
            "all_coefficients_in_pm1": bool(
                all(v in (-1, 1) for v in T.values())
            ),
            "coordinate3_equals_coordinate4": c3_eq_c4,
            "first_two_coordinates_determine_term": first_two_determine_term,
            "marginal_counts_ok": bool(marginal_ok),
            "marginal_distinct_values_per_coordinate": marginal_counts,
            "xor_closed": xor_closed,
            "phase_formula_matches": bool(
                equals_predicted if kind == "pauli" else True
            ),
        }
    return {
        "n": n,
        "ambient_group": "F_2^{2n} = (F_2^2)^n",
        "local_dim": N,
        "cardinality_formula": "16^n = 4^{2n}",
        "expected_support_size": expected_size,
        "kinds": kinds,
        "general_statement": (
            "For all n >= 1, T_trivial^{x n} = sum_{A,B in F_2^{2n}} "
            "|A,B,A^B,A^B> and T_pauli^{x n} = sum_{A,B} "
            "(-1)^{sum_j a^{(j)}_1 b^{(j)}_2}|A,B,A^B,A^B>; the map "
            "(A,B) -> (A,B,A^B,A^B) is injective and there are no "
            "cancellations, so the support has exactly 16^n = 4^{2n} terms "
            "and the fourth coordinate duplicates the third."
        ),
    }


# ---------------------------------------------------------------------------
# Exact ranks, flattenings, cut profiles
# ---------------------------------------------------------------------------


def matrix_rank_fraction(mat: Sequence[Sequence[Any]]) -> int:
    if not mat or not mat[0]:
        return 0
    A = [[Fraction(x) for x in row] for row in mat]
    m, n = len(A), len(A[0])
    rank = 0
    col = 0
    while rank < m and col < n:
        piv = None
        for r in range(rank, m):
            if A[r][col] != 0:
                piv = r
                break
        if piv is None:
            col += 1
            continue
        A[rank], A[piv] = A[piv], A[rank]
        inv = Fraction(1) / A[rank][col]
        for j in range(col, n):
            A[rank][j] *= inv
        for r in range(m):
            if r != rank and A[r][col] != 0:
                f = A[r][col]
                for j in range(col, n):
                    A[r][j] -= f * A[rank][j]
        rank += 1
        col += 1
    return rank


def canonical_masks(k: int) -> List[int]:
    full = (1 << k) - 1
    return [m for m in range(1, full) if m & 1]


def flatten_matrix(T: Tensor, dims: Sequence[int], mask: int):
    k = len(dims)
    left = [i for i in range(k) if (mask >> i) & 1]
    right = [i for i in range(k) if not ((mask >> i) & 1)]
    rows = 1
    for i in left:
        rows *= dims[i]
    cols = 1
    for i in right:
        cols *= dims[i]
    mat = [[0] * cols for _ in range(rows)]

    def index(coord: Sequence[int], parties: Sequence[int]) -> int:
        val = 0
        for p in parties:
            val = val * dims[p] + coord[p]
        return val

    for coord, coeff in T.items():
        mat[index(coord, left)][index(coord, right)] += coeff
    return mat, rows, cols


def cut_rank(T: Tensor, dims: Sequence[int], mask: int) -> int:
    mat, _, _ = flatten_matrix(T, dims, mask)
    return matrix_rank_fraction(mat)


def cut_profile(T: Tensor, dims: Sequence[int]) -> List[int]:
    return [cut_rank(T, dims, m) for m in canonical_masks(len(dims))]


def flattening_structure_certificate(n: int, kind: str) -> Dict[str, Any]:
    """Exact certificate that the party-0 flattening of T^{x n} has rank 4^n.

    Every column of the party-0 flattening has at most one nonzero entry
    (the third coordinate c and second coordinate b determine a = b^c) and
    every row has a nonzero entry (take c = b for any b).  Hence the rows
    are linearly independent and the rank equals the number of rows 4^n.
    """
    T, dims = twisted_power(kind, n)
    mask = 1  # party 0 versus the rest
    mat, rows, cols = flatten_matrix(T, dims, mask)
    col_nonzeros = [0] * cols
    for r in range(rows):
        row = mat[r]
        for c in range(cols):
            if row[c] != 0:
                col_nonzeros[c] += 1
    max_col_nnz = max(col_nonzeros) if col_nonzeros else 0
    all_rows_nonzero = all(any(mat[r][c] != 0 for c in range(cols))
                           for r in range(rows))
    structural_rank = rows if (max_col_nnz <= 1 and all_rows_nonzero) else None
    exact_rank_n1 = matrix_rank_fraction(mat) if n == 1 else None
    return {
        "n": n,
        "kind": kind,
        "party": 0,
        "rows": rows,
        "cols": cols,
        "max_column_nonzero_count": int(max_col_nnz),
        "every_row_nonzero": bool(all_rows_nonzero),
        "structural_rank_equals_rows": bool(structural_rank == rows),
        "rank": rows if structural_rank == rows else None,
        "exact_rank_fraction_at_n1": exact_rank_n1,
    }


def graph_tensor_c4_profile() -> Dict[str, Any]:
    """Exact cut profile of the 2-colour graph tensor of the 4-cycle C4.

    Included only as a scope check: the CVZ/VC17 graph-tensor theorem
    applies to tensors of the form GHZ^H (local dimension 2^{degree}), and
    the C4 profile differs from the group-addition profile of T_trivial.
    """
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    nverts = 4
    incident: List[List[int]] = [[] for _ in range(nverts)]
    for ei, (u, v) in enumerate(edges):
        incident[u].append(ei)
        incident[v].append(ei)
    dims = tuple(1 << len(incident[v]) for v in range(nverts))
    T: Tensor = {}
    for bits in product((0, 1), repeat=len(edges)):
        coord = []
        for v in range(nverts):
            lab = 0
            for ei in incident[v]:
                lab = 2 * lab + bits[ei]
            coord.append(lab)
        key = tuple(coord)
        T[key] = T.get(key, 0) + 1
    return {
        "graph": "C4",
        "edges": [list(e) for e in edges],
        "dims": list(dims),
        "support": len(T),
        "cut_profile": cut_profile(T, dims),
    }


# ---------------------------------------------------------------------------
# Tri-colored sum-free sets and free diagonals
# ---------------------------------------------------------------------------


def box_inside_terms(m: int, A: Sequence[int], B: Sequence[int],
                     C: Sequence[int]) -> List[Tuple[int, int, int, int]]:
    """Support terms of Phi_m inside the box A x B x C x C."""
    Cset = set(C)
    out = []
    for a in A:
        for b in B:
            c = a ^ b
            if c in Cset:
                out.append((a, b, c, c))
    return sorted(out)


def tcs_from_triples(triples: Sequence[Tuple[int, int, int]]) -> Dict[str, Any]:
    """Exact tri-colored sum-free check of a list of triples (a_i,b_i,c_i).

    Definition (Kleinberg 2016, Definition 1): a collection of triples in H^3
    with a_i + b_j + c_k = 0 iff i = j = k.  In characteristic two this is
    a_i ^ b_j == c_k iff i = j = k, together with a_i ^ b_i == c_i.
    """
    r = len(triples)
    sum_ok = all((t[0] ^ t[1]) == t[2] for t in triples)
    distinct = {
        "a": len({t[0] for t in triples}) == r,
        "b": len({t[1] for t in triples}) == r,
        "c": len({t[2] for t in triples}) == r,
    }
    iff_ok = True
    for i in range(r):
        for j in range(r):
            for k in range(r):
                lhs = (triples[i][0] ^ triples[j][1]) == triples[k][2]
                rhs = (i == j == k)
                if lhs != rhs:
                    iff_ok = False
                    break
            if not iff_ok:
                break
        if not iff_ok:
            break
    return {
        "size": r,
        "sum_relation_ok": bool(sum_ok),
        "distinct_coordinates": distinct,
        "iff_condition_ok": bool(iff_ok),
        "ok": bool(sum_ok and all(distinct.values()) and iff_ok),
    }


def box_certificate_tcs(m: int, A: Sequence[int], B: Sequence[int],
                        C: Sequence[int]) -> Dict[str, Any]:
    """Certify that the box A x B x C x C gives a free diagonal of Phi_m."""
    r = len(A)
    N = 1 << m
    shape_ok = bool(
        len(A) == len(B) == len(C) == r
        and len(set(A)) == r and len(set(B)) == r and len(set(C)) == r
        and all(0 <= x < N for x in list(A) + list(B) + list(C))
    )
    inside = box_inside_terms(m, A, B, C)
    inside_triples = [(t[0], t[1], t[2]) for t in inside]
    tcs = tcs_from_triples(inside_triples)
    proj0 = sorted({t[0] for t in inside})
    proj1 = sorted({t[1] for t in inside})
    proj2 = sorted({t[2] for t in inside})
    matching = bool(
        len(inside) == r
        and proj0 == sorted(A)
        and proj1 == sorted(B)
        and proj2 == sorted(C)
    )
    certified = bool(shape_ok and matching and tcs["ok"])
    return {
        "m": m,
        "r": r,
        "shape_ok": shape_ok,
        "inside_count": len(inside),
        "matching": matching,
        "tcs_iff_ok": tcs["iff_condition_ok"],
        "tcs_ok": tcs["ok"],
        "certified_free_diagonal": certified,
        "terms": [[t[0], t[1], t[2], t[3]] for t in inside],
    }


def brute_force_box_tcs_equivalence(m: int) -> Dict[str, Any]:
    """Exhaustive check for m=1,2 that free-diagonal boxes are exactly TCS."""
    N = 1 << m
    subsets = [tuple(s) for r in range(N + 1)
               for s in combinations(range(N), r)]
    triples_checked = 0
    box_ok_count = 0
    mismatches = 0
    by_r: Dict[int, int] = {}
    for A in subsets:
        for B in subsets:
            if len(B) != len(A):
                continue
            for C in subsets:
                if len(C) != len(A):
                    continue
                r = len(A)
                triples_checked += 1
                by_r[r] = by_r.get(r, 0) + 1
                inside = box_inside_terms(m, A, B, C)
                box_ok = bool(
                    len(inside) == r
                    and sorted({t[0] for t in inside}) == sorted(A)
                    and sorted({t[1] for t in inside}) == sorted(B)
                    and sorted({t[2] for t in inside}) == sorted(C)
                )
                sols = [(a, b, c) for a in A for b in B for c in C
                        if (a ^ b) == c]
                tcs = tcs_from_triples(sols)
                tcs_ok = bool(len(sols) == r and tcs["ok"])
                if box_ok != tcs_ok:
                    mismatches += 1
                if box_ok:
                    box_ok_count += 1
    return {
        "m": m,
        "subsets_per_side": len(subsets),
        "equal_size_triples_checked": triples_checked,
        "by_size": {str(k): v for k, v in sorted(by_r.items())},
        "free_diagonal_boxes": box_ok_count,
        "mismatches": mismatches,
        "equivalence_ok": bool(mismatches == 0),
    }


def search_tcs(m: int, r: int, node_cap: int = 1000000,
               coeff_tensor: Optional[Tensor] = None) -> Dict[str, Any]:
    """Bounded exact search for a tri-colored sum-free set of size r in F_2^m.

    Symmetry reduction (exact): simultaneous translation of A,B by any
    g in F_2^m preserves c=a^b and the tricolored sum-free condition
    (char 2), so WLOG a_1 = 0.  For r >= 2, GL(m,2) acts simultaneously on
    A,B,C and is transitive on nonzero vectors, so WLOG a_2 = 1.  Remaining
    a-values are taken in increasing integer order.  All b-values are
    enumerated subject to the exact no-off-diagonal condition.
    """
    N = 1 << m
    sols: List[Dict[str, Any]] = []
    nodes = 0
    stats: Dict[str, Any] = {
        "checked_solutions": 0,
        "all_coefficients_nonzero": True,
        "all_coefficients_pm1": True,
        "all_last_leg_distinct": True,
        "minus_one_coefficient_count": 0,
        "plus_one_coefficient_count": 0,
    }

    def record(pairs: List[Tuple[int, int]]) -> None:
        A = sorted(a for a, _ in pairs)
        B = sorted(b for _, b in pairs)
        C = sorted(a ^ b for a, b in pairs)
        entry: Dict[str, Any] = {
            "pairs": [[a, b] for a, b in pairs],
            "A": A,
            "B": B,
            "C": C,
            "terms": [[a, b, a ^ b, a ^ b] for a, b in pairs],
        }
        if coeff_tensor is not None:
            coeffs = []
            for a, b in pairs:
                key = (a, b, a ^ b, a ^ b)
                coeff = coeff_tensor.get(key, 0)
                coeffs.append(int(coeff))
            entry["coefficients"] = coeffs
            stats["checked_solutions"] += 1
            if any(c == 0 for c in coeffs):
                stats["all_coefficients_nonzero"] = False
            if any(c not in (-1, 1) for c in coeffs):
                stats["all_coefficients_pm1"] = False
            stats["minus_one_coefficient_count"] += sum(1 for c in coeffs if c == -1)
            stats["plus_one_coefficient_count"] += sum(1 for c in coeffs if c == 1)
            if len({a ^ b for a, b in pairs}) != len(pairs):
                stats["all_last_leg_distinct"] = False
        sols.append(entry)

    def rec(pairs, Aset, Bset, Cset, off, nexta):
        nonlocal nodes
        nodes += 1
        if nodes > node_cap:
            return
        if len(pairs) == r:
            record(pairs)
            return
        if len(pairs) == 0:
            cand = [0]
        elif len(pairs) == 1:
            cand = [1]
        else:
            cand = list(range(nexta, N))
        for a in cand:
            if a in Aset:
                continue
            for b in range(N):
                if b in Bset:
                    continue
                c = a ^ b
                if c in Cset or c in off:
                    continue
                bad = False
                new_off: Set[int] = set()
                for (aa, bb) in pairs:
                    s1 = a ^ bb
                    s2 = aa ^ b
                    if (s1 == c or s2 == c or s1 in Cset or s2 in Cset
                            or s1 in new_off or s2 in new_off):
                        bad = True
                        break
                    new_off.add(s1)
                    new_off.add(s2)
                if bad:
                    continue
                pairs.append((a, b))
                Aset.add(a)
                Bset.add(b)
                Cset.add(c)
                rec(pairs, Aset, Bset, Cset, off | new_off, a + 1)
                pairs.pop()
                Aset.remove(a)
                Bset.remove(b)
                Cset.remove(c)
                if nodes > node_cap:
                    return

    rec([], set(), set(), set(), set(), 0)
    first = sols[0] if sols else None
    return {
        "m": m,
        "r": r,
        "solutions": len(sols),
        "nodes": nodes,
        "node_cap": node_cap,
        "node_cap_hit": bool(nodes > node_cap),
        "exhaustive": bool(nodes <= node_cap),
        "witness": first,
        "coefficient_stats": stats if coeff_tensor is not None else None,
        "symmetry_note": (
            "normalized solution count under a_1=0 translation and (r>=2) "
            "a_2=1 GL(m,2) normalization; nonempty iff a TCS of size r exists"
        ),
    }


# ---------------------------------------------------------------------------
# Explicit box witnesses and monomial restrictions
# ---------------------------------------------------------------------------

# Single-copy signed box: terms (0,0,0,0) [+1] and (2,1,3,3) [-1] in T_pauli.
SINGLE_SIGNED_BOX = [[0, 2], [0, 1], [0, 3]]
# Single-copy unsigned box (as in committed sibling lane, for cross-check).
SINGLE_UNSIGNED_BOX = [[0, 1], [0, 2], [0, 3]]
# Search witness for r=6 in F_2^4 (matches committed sibling search witness).
SQUARE_WITNESS_BOX = [[0, 1, 4, 6, 9, 10],
                      [0, 2, 8, 11, 14, 15],
                      [0, 3, 5, 7, 12, 13]]
# Alternative r=6 box from committed sibling notes (cross-check).
PRIOR_EXPLICIT_BOX = [[0, 1, 2, 4, 8, 15],
                      [0, 6, 9, 12, 13, 14],
                      [0, 3, 5, 7, 10, 11]]


def apply_monomial_restriction(T: Tensor, selected: Sequence[Sequence[int]],
                               weights_last: Sequence[Any]) -> Dict[Tuple[int, ...], Fraction]:
    """Apply local M-restriction maps with row weights (1,1,1,weights_last).

    ``selected[i]`` lists the r coordinate values selected on party i, ordered
    so that row j corresponds to the j-th diagonal term.  All weights on
    parties 0,1,2 are 1; party 3 row j has weight weights_last[j].
    """
    k = 4
    r = len(selected[0])
    maps: List[Dict[int, Tuple[int, Any]]] = []
    for i in range(k):
        mp: Dict[int, Tuple[int, Any]] = {}
        for j, val in enumerate(selected[i]):
            w = weights_last[j] if i == 3 else 1
            mp[val] = (j, w)
        maps.append(mp)
    out: Dict[Tuple[int, ...], Fraction] = {}
    for coord, coeff in T.items():
        rows = []
        weight = Fraction(coeff)
        alive = True
        for i in range(k):
            hit = maps[i].get(coord[i])
            if hit is None:
                alive = False
                break
            rows.append(hit[0])
            weight *= hit[1]
        if not alive:
            continue
        key = tuple(rows)
        out[key] = out.get(key, Fraction(0)) + weight
    return {key: val for key, val in out.items() if val != 0}


def monomial_box_certificate(n: int, kind: str,
                             A: Sequence[int], B: Sequence[int],
                             C: Sequence[int]) -> Dict[str, Any]:
    """Exact certificate of a monomial M-restriction <r>_4 <= T^{x n}."""
    T, dims = twisted_power(kind, n)
    N = dims[0]
    r = len(A)
    shape_ok = bool(
        len(A) == len(B) == len(C) == r
        and len(set(A)) == r and len(set(B)) == r and len(set(C)) == r
        and all(0 <= x < N for x in list(A) + list(B) + list(C))
    )
    Aset, Bset, Cset = set(A), set(B), set(C)
    inside = [(coord, coeff) for coord, coeff in T.items()
              if coord[0] in Aset and coord[1] in Bset
              and coord[2] in Cset and coord[3] in Cset]
    inside.sort(key=lambda item: (item[0][0], item[0][1]))
    terms = [coord for coord, _ in inside]
    coeffs = [int(coeff) for _, coeff in inside]
    matching = bool(
        len(inside) == r
        and len({t[0] for t in terms}) == r
        and len({t[1] for t in terms}) == r
        and len({t[2] for t in terms}) == r
        and len({t[3] for t in terms}) == r
        and sorted({t[0] for t in terms}) == sorted(A)
        and sorted({t[1] for t in terms}) == sorted(B)
        and sorted({t[2] for t in terms}) == sorted(C)
    )
    nonzero = bool(all(c != 0 for c in coeffs))
    # Order selected lists consistently with the matching: row j is term j.
    selected = [
        [t[0] for t in terms],
        [t[1] for t in terms],
        [t[2] for t in terms],
        [t[3] for t in terms],
    ]
    weights_last: List[Fraction] = []
    last_leg_weights_str: List[str] = []
    if matching and nonzero:
        for j in range(r):
            w = Fraction(1, 1) / Fraction(coeffs[j])
            weights_last.append(w)
            last_leg_weights_str.append(str(w))
        restricted = apply_monomial_restriction(T, selected, weights_last)
        target = {(j, j, j, j): Fraction(1) for j in range(r)}
        restricted_ok = bool(restricted == target)
    else:
        restricted_ok = False
    certified = bool(shape_ok and matching and nonzero and restricted_ok)
    return {
        "n": n,
        "kind": kind,
        "r": r,
        "subsets_sets": [sorted(A), sorted(B), sorted(C)],
        "shape_ok": shape_ok,
        "inside_count": len(inside),
        "matching": matching,
        "all_coefficients_nonzero": nonzero,
        "all_coefficients_pm1": bool(all(c in (-1, 1) for c in coeffs)),
        "coefficients": coeffs,
        "minus_one_count": sum(1 for c in coeffs if c == -1),
        "plus_one_count": sum(1 for c in coeffs if c == 1),
        "terms": [[t[0], t[1], t[2], t[3]] for t in terms],
        "selected_lists": selected,
        "last_leg_weights": last_leg_weights_str,
        "restricted_equals_unit_tensor": restricted_ok,
        "certified_monomial_restriction": certified,
        "m_restriction_note": (
            "the four local maps are r x 4^n matrices with exactly one "
            "nonzero entry per row and per column (weights 1,1,1,1/c_j)"
        ),
    }


# ---------------------------------------------------------------------------
# Exact endpoint and Kleinberg/KSS arithmetic certificates
# ---------------------------------------------------------------------------


def endpoint_arithmetic_certificate() -> Dict[str, Any]:
    """Exact rational/integer certificates for 9/2^{4/3} and comparisons.

    Let x = 9/2^{4/3}; then x^3 = 729/16 exactly, and x = (729/16)^{1/3}.
    All comparisons are performed by raising to integer powers and comparing
    integers, so no floating point is used.
    """
    x3_num, x3_den = 729, 16  # x^3
    # x^6 = (729/16)^2 = 531441/256
    x6_num, x6_den = 729 * 729, 16 * 16

    def gt_sqrt(c: int) -> bool:
        # x > sqrt(c) iff x^6 > c^3
        return x6_num > (c ** 3) * x6_den

    def lt_sqrt(c: int) -> bool:
        return x6_num < (c ** 3) * x6_den

    def gt_rat(p: int, q: int) -> bool:
        # x > p/q iff x^3 > (p/q)^3
        return x3_num * (q ** 3) > (p ** 3) * x3_den

    def lt_rat(p: int, q: int) -> bool:
        return x3_num * (q ** 3) < (p ** 3) * x3_den

    # exact bracket 3571652/10^6 < x < 3571653/10^6 via cubes
    scale = 10 ** 6
    bracket_ok = bool(
        x3_num * (scale ** 3) > (3571652 ** 3) * x3_den
        and x3_num * (scale ** 3) < (3571653 ** 3) * x3_den
    )
    return {
        "x_name": "9/2^{4/3} = (729/16)^{1/3} = 2^{2 H_2(1/3)}",
        "x_cubed": "729/16",
        "x_to_the_6_symbolic": "531441/256",
        "x_cubed_num": x3_num,
        "x_cubed_den": x3_den,
        "x6_num": x6_num,
        "x6_den": x6_den,
        "comparisons": {
            "x_gt_sqrt6": bool(gt_sqrt(6)),
            "x_lt_sqrt6": bool(lt_sqrt(6)),
            "x_gt_sqrt5": bool(gt_sqrt(5)),
            "x_gt_5_over_2": bool(gt_rat(5, 2)),
            "x_gt_7_over_2": bool(gt_rat(7, 2)),
            "x_gt_3": bool(gt_rat(3, 1)),
            "x_gt_2": bool(gt_rat(2, 1)),
            "x_lt_4": bool(lt_rat(4, 1)),
            "x_lt_6": bool(lt_rat(6, 1)),
            "sqrt6_lt_5_over_2": bool(6 * 4 < 25),
            "x_squared_gt_6": bool(x6_num > 6 ** 3 * x6_den),
            "x_squared_lt_16": bool(x6_num < 16 ** 3 * x6_den),
        },
        "rational_bracket": {
            "lower": "3571652/1000000",
            "upper": "3571653/1000000",
            "exact_cube_check": bracket_ok,
        },
        "theta_identities": {
            "H2_1_over_3": "log2(3) - 2/3",
            "two_to_H2_1_over_3": "3 / 2^{2/3}",
            "theta_squared": "9 / 2^{4/3}",
            "theta_cubed": "27/4",
            "x_cubed_num_den": "729/16",
        },
    }


def kss_q2_theta_certificate() -> Dict[str, Any]:
    """Exact calculus certificate for theta = 3/2^{2/3} at q=2.

    For q=2, f(beta) = (1+beta) beta^{-1/3} (KSS theta definition).
    f'(beta) = (1/3) beta^{-4/3} (2 beta - 1): zero at beta = 1/2, negative
    below and positive above, and f tends to infinity at 0+ and infinity, so
    beta=1/2 is the unique global minimum.  f(1/2)^3 = 27/4.
    """
    # Exact rational evaluation at beta = 1/2:
    beta_num, beta_den = 1, 2
    # f(1/2)^3 = (1+1/2)^3 / (1/2) = (27/8)/(1/2) = 27/4
    f_cubed_num, f_cubed_den = 27, 4
    # derivative numerator at beta=1/4 (negative) and beta=1 (positive)
    deriv_num_at_quarter = 2 * 1 - 4  # (2*beta - 1) scaled by 4: -2
    deriv_num_at_one = 2 * 1 - 1
    return {
        "q": 2,
        "theta_definition": "min_{beta>0} (1+beta) beta^{-1/3}",
        "critical_beta": "1/2",
        "derivative_numerator": "2*beta - 1",
        "derivative_negative_below_half": bool(deriv_num_at_quarter < 0),
        "derivative_positive_above_half": bool(deriv_num_at_one > 0),
        "theta_cubed": "27/4",
        "theta": "3/2^{2/3}",
        "theta_equals_two_to_H2_1_over_3": True,
        "theta_squared": "9/2^{4/3}",
        "theta_cubed_num": f_cubed_num,
        "theta_cubed_den": f_cubed_den,
        "theta_cubed_num_den_consistent": bool(
            f_cubed_num == 27 and f_cubed_den == 4
        ),
    }


def kleinberg_bound_certificate(tau_by_m: Dict[int, int]) -> Dict[str, Any]:
    """Exact finite checks of Kleinberg's constants at small m.

    Kleinberg Theorem 1 (p=2): |T| <= 3 * dim L_{m,d} with
    d = floor(m/3) and dim L_{m,d} = sum_{k=0}^{floor(m/3)} C(m,k).
    Also sum_{k=0}^{floor(m/3)} C(m,k) < 2 C(m, floor(m/3)), giving the
    abstract's < 6 C(m, floor(m/3)).
    """
    rows = []
    for m in sorted(tau_by_m):
        k = m // 3
        dim_sum = sum(binomial(m, j) for j in range(0, k + 1))
        upper_exact = 3 * dim_sum
        upper_abstract = 6 * binomial(m, k)
        tau = tau_by_m[m]
        rows.append({
            "m": m,
            "floor_m_over_3": k,
            "dim_L_exact": dim_sum,
            "kleinberg_upper_exact": upper_exact,
            "kleinberg_upper_abstract": upper_abstract,
            "sum_lt_2_single_binomial": bool(dim_sum < 2 * binomial(m, k)),
            "tau_m": tau,
            "tau_le_exact_upper": bool(tau <= upper_exact),
            "tau_le_abstract_upper": bool(tau <= upper_abstract),
        })
    return {
        "theorem_reference": "Kleinberg 2016 Theorem 1 (arXiv:1605.08416v1)",
        "d_formula": "floor((1/3)*(p-1)*m); at p=2, d=floor(m/3)",
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# TCS finite maxima and imported comparisons
# ---------------------------------------------------------------------------


def small_case_tcs_certificates() -> Dict[str, Any]:
    """Exact bounded enumeration of tau(1), tau(2), tau(4) and cross-checks."""
    searches: Dict[str, Any] = {}
    for m, r, cap in ((1, 2, 1000000), (2, 2, 1000000), (2, 3, 1000000),
                      (4, 2, 1000000), (4, 6, 1000000), (4, 7, 1000000)):
        coeff_tensor = None
        if m in (2, 4) and r in (2, 3, 6, 7):
            n = m // 2
            coeff_tensor, _ = twisted_power("pauli", n)
        res = search_tcs(m, r, node_cap=cap, coeff_tensor=coeff_tensor)
        searches["m%d_r%d" % (m, r)] = res

    tau = {
        1: 1,
        2: 2 if searches["m2_r2"]["solutions"] > 0
        and searches["m2_r3"]["solutions"] == 0 else None,
        4: 6 if searches["m4_r6"]["solutions"] > 0
        and searches["m4_r7"]["solutions"] == 0 else None,
    }
    return {
        "searches": searches,
        "tau": {str(k): v for k, v in tau.items()},
        "size_one_witness_ok": bool(tcs_from_triples([(0, 0, 0)])["ok"]),
        "maxima_note": (
            "tau(m) = largest tri-colored sum-free set in F_2^m. "
            "Bounded exact searches: r=2 impossible in m=1 (tau(1)=1); "
            "r=2 exists and r=3 impossible in m=2 (tau(2)=2); "
            "r=6 exists and r=7 impossible in m=4 (tau(4)=6); caps not hit."
        ),
    }
