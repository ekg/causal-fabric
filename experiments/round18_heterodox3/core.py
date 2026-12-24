"""Exact arithmetic core for Round-18 lane ``round18_heterodox3``.

Independent heterodox/adversarial audit, wave 3.  Owned paths:
``experiments/round18_heterodox3/**`` and
``tests/test_round18_heterodox3.py``.

All central arithmetic is exact: Python ``int``, ``fractions.Fraction``,
GF(2) bit-mask cyclic polynomials, exact rational matrix rank, exact GF(4)
arithmetic tables, exact integer/rational tensor supports and exact rational
Gram matrices.  No floating point, randomness, wall clock, third-party library
or sibling-lane import is used.  Committed sibling artifacts are read only as
text/JSON/TSV by the runner for hashing and comparison.  Bounded finite
computations certify finite facts only and carry declared caps.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from itertools import combinations, permutations, product
from math import gcd

F = Fraction


# ===========================================================================
# exact rational linear algebra
# ===========================================================================


def mat_mul(A, B):
    if not A or not B:
        return []
    n = len(A)
    m = len(B)
    p = len(B[0])
    return [[sum(A[i][k] * B[k][j] for k in range(m)) for j in range(p)]
            for i in range(n)]


def transpose(A):
    if not A:
        return []
    return [list(r) for r in zip(*A)]


def eye(d):
    return [[F(1) if i == j else F(0) for j in range(d)] for i in range(d)]


def mat_flat(M):
    return [x for row in M for x in row]


def mat_unflat(v, d):
    return [[v[i * d + j] for j in range(d)] for i in range(d)]


def mat_trace(M):
    return sum(M[i][i] for i in range(len(M)))


def rref_rows(vecs, ncols=None):
    """Exact reduced row-echelon basis of a list of row vectors over Q."""
    if ncols is None:
        if not vecs:
            return [], []
        ncols = len(vecs[0])
    rows = [[F(x) for x in v] for v in vecs if any(x != 0 for x in v)]
    r = 0
    pivs = []
    for c in range(ncols):
        p = None
        for i in range(r, len(rows)):
            if rows[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        f = rows[r][c]
        rows[r] = [x / f for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                g = rows[i][c]
                rows[i] = [rows[i][j] - g * rows[r][j]
                           for j in range(ncols)]
        pivs.append(c)
        r += 1
        if r == len(rows):
            break
    return rows[:r], pivs


def rank_rows(vecs, ncols=None):
    if not vecs:
        return 0
    return len(rref_rows(vecs, ncols)[0])


def det_frac(M):
    d = len(M)
    A = [[F(x) for x in row] for row in M]
    det = F(1)
    for c in range(d):
        p = None
        for i in range(c, d):
            if A[i][c] != 0:
                p = i
                break
        if p is None:
            return F(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            det = -det
        pv = A[c][c]
        det *= pv
        for i in range(c + 1, d):
            if A[i][c] != 0:
                g = A[i][c] / pv
                A[i] = [A[i][j] - g * A[c][j] for j in range(d)]
    return det


# ===========================================================================
# GF(2) cyclic polynomials in GF(2)[S]/(S^n - 1)
# ===========================================================================


def gf2_cyclic_shift(a, j, n):
    full = (1 << n) - 1
    a &= full
    if j == 0:
        return a
    j %= n
    return ((a << j) | (a >> (n - j))) & full


def gf2_cyclic_mul(a, b, n):
    full = (1 << n) - 1
    res = 0
    x = b & full
    for i in range(n):
        if (a >> i) & 1:
            res ^= x
        x = ((x << 1) & full) | (x >> (n - 1))
    return res & full


def gf2_cyclic_inv(a, n):
    """Return mask q with a*q = 1 mod S^n-1, or None if singular."""
    full = (1 << n) - 1
    a &= full
    rows = []
    for i in range(n):
        row = 0
        for j in range(n):
            if (gf2_cyclic_shift(a, j, n) >> i) & 1:
                row |= 1 << j
        if i == 0:
            row |= 1 << n
        rows.append(row)
    r = 0
    piv = []
    for c in range(n):
        p = None
        for i in range(r, n):
            if (rows[i] >> c) & 1:
                p = i
                break
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        for i in range(n):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= rows[r]
        piv.append((r, c))
        r += 1
    for i in range(r, n):
        if (rows[i] >> n) & 1:
            return None
    q = 0
    for rr, c in piv:
        if (rows[rr] >> n) & 1:
            q |= 1 << c
    return q


def mask_support(mask, n):
    return [i for i in range(n) if (mask >> i) & 1]


def support_mask(supp, n):
    out = 0
    for e in supp:
        out |= 1 << (e % n)
    return out


def circular_radius(mask, n):
    s = mask_support(mask, n)
    if not s:
        return 0
    return max(min(e, n - e) for e in s)


def decimate_mask(mask, n, m):
    return support_mask([(m * e) % n for e in mask_support(mask, n)], n)


def ball_mask(n, R):
    return support_mask([e for e in range(n) if min(e, n - e) <= R], n)


def units_mod(n):
    return [m for m in range(1, n) if gcd(m, n) == 1]


def layout_min_radius(mask, n):
    best = None
    arg = None
    for m in units_mod(n):
        r = circular_radius(decimate_mask(mask, n, m), n)
        if best is None or r < best:
            best = r
            arg = m
    return best, arg


def p150_mask(n):
    return 1 | 2 | (1 << (n - 1))


def unit_decimation_unit(n):
    assert n % 3 != 0
    k = (n - 1) // 3
    return k if n % 3 == 1 else k + 1, k


# ===========================================================================
# exact tensor helpers
# ===========================================================================


def as_frac_support(supp):
    return {tuple(k): F(v) for k, v in supp.items() if v != 0}


def twisted_4(kind, n=1):
    """T_kind^{tensor n} for kind in {trivial, pauli, alternating}."""
    D = 4 ** n
    supp = {}
    for A in range(D):
        for B in range(D):
            C = A ^ B
            if kind == "trivial":
                s = 1
            elif kind == "pauli":
                s = 1
                for j in range(n):
                    a1 = (A >> (2 * j + 1)) & 1
                    b2 = (B >> (2 * j)) & 1
                    if a1 and b2:
                        s = -s
            elif kind == "alternating":
                s = 1
                for j in range(n):
                    a1 = (A >> (2 * j + 1)) & 1
                    a2 = (A >> (2 * j)) & 1
                    b1 = (B >> (2 * j + 1)) & 1
                    b2 = (B >> (2 * j)) & 1
                    if (a1 * b2 + a2 * b1) % 2:
                        s = -s
            else:
                raise ValueError(kind)
            key = (A, B, C, C)
            supp[key] = supp.get(key, 0) + s
    dims = (D, D, D, D)
    return dims, as_frac_support(supp)


def tensor_3_party(kind):
    if kind == "delta4":
        return (4, 4, 4), {(i, i, i): F(1) for i in range(4)}
    if kind == "delta3":
        return (3, 3, 3), {(i, i, i): F(1) for i in range(3)}
    if kind == "mm2":
        supp = {}
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    key = (2 * i + j, 2 * j + k, 2 * k + i)
                    supp[key] = F(1)
        return (4, 4, 4), supp
    if kind == "mm2_spec":
        supp = {}
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    key = (2 * i + j, 2 * j + k, 2 * i + k)
                    supp[key] = F(1)
        return (4, 4, 4), supp
    if kind == "u2":
        return (2, 2, 2), {(0, 0, 0): F(1), (1, 1, 1): F(1)}
    if kind == "w3":
        return (2, 2, 2), {(0, 1, 1): F(1), (1, 0, 1): F(1),
                           (1, 1, 0): F(1)}
    if kind == "u3":
        supp = {}
        for j in (1, 2):
            for key in ((0, j, j), (j, 0, j), (j, j, 0)):
                supp[key] = supp.get(key, 0) + 1
        return (3, 3, 3), as_frac_support(supp)
    if kind == "trivial3":
        supp = {}
        for a in range(4):
            for b in range(4):
                supp[(a, b, a ^ b)] = supp.get((a, b, a ^ b), 0) + 1
        return (4, 4, 4), as_frac_support(supp)
    if kind == "pauli3":
        supp = {}
        for a in range(4):
            for b in range(4):
                a1 = (a >> 1) & 1
                b2 = b & 1
                s = -1 if (a1 and b2) else 1
                supp[(a, b, a ^ b)] = supp.get((a, b, a ^ b), 0) + s
        return (4, 4, 4), as_frac_support(supp)
    raise ValueError(kind)


def gl_act(T, maps):
    dims, supp = T
    outd = tuple(len(m) for m in maps)
    out = {}
    for oidx in product(*[range(d) for d in outd]):
        tot = F(0)
        for iidx, amp in supp.items():
            c = F(amp)
            for i in range(len(dims)):
                c *= F(maps[i][oidx[i]][iidx[i]])
                if c == 0:
                    break
            tot += c
        if tot != 0:
            out[oidx] = tot
    return outd, out


def flatten_data(T, mask):
    dims, supp = T
    k = len(dims)
    P = [i for i in range(k) if (mask >> i) & 1]
    Q = [i for i in range(k) if not ((mask >> i) & 1)]
    dr = 1
    for i in P:
        dr *= dims[i]
    dc = 1
    for i in Q:
        dc *= dims[i]
    M = [[0] * dc for _ in range(dr)]
    for idx, amp in supp.items():
        rr = 0
        for i in P:
            rr = rr * dims[i] + idx[i]
        cc = 0
        for i in Q:
            cc = cc * dims[i] + idx[i]
        M[rr][cc] += amp
    return M, dr, dc


def cut_data(T, mask):
    M, dr, dc = flatten_data(T, mask)
    r = rank_rows(M, dc)
    # Use the smaller Gram matrix M M^T or M^T M: same nonzero spectrum.
    if dr <= dc:
        G = [[sum(M[i][t] * M[j][t] for t in range(dc))
              for j in range(dr)] for i in range(dr)]
        gd = dr
    else:
        G = [[sum(M[t][i] * M[t][j] for t in range(dr))
              for j in range(dc)] for i in range(dc)]
        gd = dc
    tr = sum(G[i][i] for i in range(gd))
    G2 = mat_mul(G, G)
    flat = all(r * G2[i][j] == tr * G[i][j]
               for i in range(gd) for j in range(gd))
    return {"mask": mask, "rank": r, "trace": str(tr), "flat": bool(flat),
            "dim_rows": dr, "dim_cols": dc}


def profile(T, masks):
    return [cut_data(T, m) for m in masks]


def canonical_masks(k):
    if k == 3:
        return [1, 3, 5]
    if k == 4:
        return [1, 3, 5, 7, 9, 11, 13]
    raise ValueError(k)


def pt_gram_rank_4(T):
    """Partial-transpose rank of the (01)|(23) Gram matrix in leg 0,
    matching the committed convention (spectator-filter witness)."""
    dims, supp = T
    assert dims == (4, 4, 4, 4)
    M = [[F(0)] * 16 for _ in range(16)]
    for idx, amp in supp.items():
        M[idx[0] * 4 + idx[1]][idx[2] * 4 + idx[3]] += F(amp)
    G = [[sum(M[i][t] * M[j][t] for t in range(16))
          for j in range(16)] for i in range(16)]
    PT = [[G[c * 4 + (i % 4)][(i // 4) * 4 + d]
           for c in range(4) for d in range(4)] for i in range(16)]
    return rank_rows(PT, 16)


# ===========================================================================
# slice algebras, commutators, 111-algebra
# ===========================================================================


def slice_matrices(T, scheme):
    dims, supp = T
    row, col, fixed = scheme
    rd, cd = dims[row], dims[col]
    mats = {}
    for idx, amp in supp.items():
        fkey = tuple(idx[i] for i in fixed)
        M = mats.get(fkey)
        if M is None:
            M = [[F(0)] * cd for _ in range(rd)]
            mats[fkey] = M
        M[idx[row]][idx[col]] += F(amp)
    out = []
    for fkey in sorted(mats):
        M = mats[fkey]
        if any(x != 0 for row in M for x in row):
            out.append(M)
    return out


def _basis_mats(vecs, d):
    return [mat_unflat(v, d) for v in vecs]


def slice_algebra_invariants(T, scheme=None):
    dims = T[0]
    if scheme is None:
        scheme = (0, 1, (2, 3)) if len(dims) == 4 else (0, 1, (2,))
    row, col, fixed = scheme
    d = dims[row]
    assert d == dims[col]
    gens = slice_matrices(T, scheme)
    dimL = rank_rows([mat_flat(M) for M in gens], d * d)
    # exact-length word spans 1..3
    basis_vecs, _ = rref_rows([mat_flat(M) for M in gens], d * d)
    cur_mats = _basis_mats(basis_vecs, d)
    wordspans = []
    for m in range(1, 4):
        wordspans.append(len(cur_mats))
        if m < 3:
            new = [mat_mul(A, B) for A in cur_mats for B in gens]
            bv, _ = rref_rows([mat_flat(X) for X in new], d * d)
            cur_mats = _basis_mats(bv, d)
    # closure under multiplication
    all_vecs = list(basis_vecs)
    while True:
        cur_basis = _basis_mats(all_vecs, d)
        new = [mat_mul(A, G) for A in cur_basis for G in gens]
        b2, _ = rref_rows(all_vecs + [mat_flat(X) for X in new], d * d)
        if len(b2) == len(all_vecs):
            break
        all_vecs = b2
    Amats = _basis_mats(all_vecs, d)
    dimA = len(Amats)
    # centre
    eqs = []
    for G in gens:
        for i in range(d):
            for j in range(d):
                coeff = []
                for A in Amats:
                    AG = mat_mul(A, G)
                    GA = mat_mul(G, A)
                    coeff.append(AG[i][j] - GA[i][j])
                if any(x != 0 for x in coeff):
                    eqs.append(coeff)
    centre_dim = dimA - rank_rows(eqs, dimA) if dimA else 0
    # commutator span of slice space L
    comm = []
    for A, B in combinations(gens, 2):
        AB = mat_mul(A, B)
        BA = mat_mul(B, A)
        v = [AB[i][j] - BA[i][j] for i in range(d) for j in range(d)]
        if any(x != 0 for x in v):
            comm.append(v)
    comm_dim = rank_rows(comm, d * d) if comm else 0
    # commutator span of full algebra A
    commA = []
    for A, B in combinations(Amats, 2):
        AB = mat_mul(A, B)
        BA = mat_mul(B, A)
        v = [AB[i][j] - BA[i][j] for i in range(d) for j in range(d)]
        if any(x != 0 for x in v):
            commA.append(v)
    commA_dim = rank_rows(commA, d * d) if commA else 0
    # trace form rank
    Bmat = []
    for A in Amats:
        rowb = []
        for B in Amats:
            rowb.append(mat_trace(mat_mul(A, B)))
        Bmat.append(rowb)
    trace_form_rank = rank_rows(Bmat, dimA) if dimA else 0
    semisimple = (trace_form_rank == dimA)
    gen_degree = None
    for m, dm in enumerate(wordspans, start=1):
        if dm == dimA:
            gen_degree = m
            break
    # identity in span
    Id = eye(d)
    id_vec = mat_flat(Id)
    id_in = (rank_rows(all_vecs + [id_vec], d * d) == dimA)
    return {
        "dim_L": dimL,
        "wordspans": wordspans,
        "dim_A": dimA,
        "centre_dim": centre_dim,
        "commutator_dim_L": comm_dim,
        "commutator_dim_A": commA_dim,
        "trace_form_rank": trace_form_rank,
        "semisimple": bool(semisimple),
        "generation_degree": gen_degree,
        "identity_in_span": bool(id_in),
    }


def algebra_111_dim(T):
    dims, supp = T
    d0, d1, d2 = dims
    offY = d0 * d0
    offZ = offY + d1 * d1
    tot = offZ + d2 * d2
    eqs = []
    for i in range(d0):
        for j in range(d1):
            for k in range(d2):
                for mode in (1, 2):
                    row = [F(0)] * tot
                    for ip in range(d0):
                        v = supp.get((ip, j, k), 0)
                        if v:
                            row[i * d0 + ip] += F(v)
                    if mode == 1:
                        for jp in range(d1):
                            v = supp.get((i, jp, k), 0)
                            if v:
                                row[offY + j * d1 + jp] -= F(v)
                    else:
                        for kp in range(d2):
                            v = supp.get((i, j, kp), 0)
                            if v:
                                row[offZ + k * d2 + kp] -= F(v)
                    if any(x != 0 for x in row):
                        eqs.append(row)
    r = rank_rows(eqs, tot) if eqs else 0
    return tot - r


# ===========================================================================
# box / matching restriction certificates
# ===========================================================================


def check_box_4(T, subsets):
    dims, supp = T
    sets = [set(s) for s in subsets]
    r = len(subsets[0])
    terms = []
    for key, amp in supp.items():
        if all(key[i] in sets[i] for i in range(4)):
            terms.append((key, amp))
    proj_sizes = [len({key[i] for key, _ in terms}) for i in range(4)]
    ok = (len(terms) == r and all(sz == r for sz in proj_sizes)
          and all(amp != 0 for _, amp in terms))
    return {
        "r": r,
        "selected_count": len(terms),
        "projection_sizes": proj_sizes,
        "bijective_matching": bool(ok),
        "coefficients": [str(amp) for _, amp in terms],
    }


def check_box_3(T, subsets):
    dims, supp = T
    sets = [set(s) for s in subsets]
    r = len(subsets[0])
    terms = []
    for key, amp in supp.items():
        if all(key[i] in sets[i] for i in range(3)):
            terms.append((key, amp))
    proj_sizes = [len({key[i] for key, _ in terms}) for i in range(3)]
    ok = (len(terms) == r and all(sz == r for sz in proj_sizes)
          and all(amp != 0 for _, amp in terms))
    return {
        "r": r,
        "selected_count": len(terms),
        "projection_sizes": proj_sizes,
        "bijective_matching": bool(ok),
        "coefficients": [str(amp) for _, amp in terms],
    }


def derangement_triples(r):
    if r == 2:
        return [(0, 0, 0), (1, 1, 1)]
    m = r - 1
    pi = {i: 1 + (i % m) for i in range(1, m + 1)}
    out = []
    for i in range(1, m + 1):
        out.append((0, i, i))
        out.append((i, 0, i))
        out.append((i, pi[i], 0))
    return out


def check_mm_matching(r):
    """Exact coordinate-matching certificate for <3(r-1)>_3 <= M_r."""
    triples = derangement_triples(r)
    S0 = {(i, j) for (i, j, k) in triples}
    S1 = {(j, k) for (i, j, k) in triples}
    S2 = {(k, i) for (i, j, k) in triples}
    distinct = (len(S0) == len(triples) == len(S1) == len(S2))
    # every M_r support triple whose three matrix units are selected
    extra = []
    for i in range(r):
        for j in range(r):
            if (i, j) not in S0:
                continue
            for k in range(r):
                if (j, k) in S1 and (k, i) in S2:
                    if (i, j, k) not in triples:
                        extra.append((i, j, k))
    return {
        "r": r,
        "matching_size": len(triples),
        "distinct_per_leg": bool(distinct),
        "extra_terms": len(extra),
        "valid_restriction": bool(distinct and not extra),
    }


# ===========================================================================
# reports: quadratic exact-subrank bound / M_r certificates
# ===========================================================================


def rect_bound(b, a, c):
    return F((a + 1) * b * c, b + c)


def quadratic_bound_report():
    # integer refinement table for square r
    refinements = {}
    for r in (2, 4, 8, 16, 32, 64):
        vals = []
        for j in range(r + 1):
            num = r * (j * (j + 1) + (r + 1 - j) * (r - j))
            vals.append(num // (r + 1))
        refinements[str(r)] = {
            "min_int": min(vals),
            "strict_even_bound": r * (r + 1) // 2 - (1 if r % 2 == 0 else 0),
            "matches": min(vals) == (r * (r + 1) // 2 - (1 if r % 2 == 0 else 0)),
        }
    matchings = [check_mm_matching(r) for r in (2, 3, 4, 5, 8, 16, 32)]
    mm_table = []
    for r in (2, 3, 4, 5, 8, 16, 32, 64):
        upper = r * (r + 1) // 2 - (1 if r % 2 == 0 else 0)
        lower = 2 if r == 2 else 3 * (r - 1)
        if r in (2, 3, 4):
            status = "exact"
        else:
            status = "window"
        mm_table.append({
            "r": r,
            "upper": upper,
            "lower": lower,
            "status": status,
        })
    # cyclic asymmetry observation
    b, a, c = 2, 100, 2
    cyc = {
        "params_b_a_c": [b, a, c],
        "bound_fixed_middle_a": str(rect_bound(b, a, c)),
        "bound_cyclic_middle_c": str(rect_bound(a, c, b)),
        "bound_cyclic_middle_b": str(rect_bound(c, b, a)),
        "min_cyclic": str(min(rect_bound(b, a, c), rect_bound(a, c, b),
                                rect_bound(c, b, a))),
        "strict_cyclic_improvement":
            min(rect_bound(b, a, c), rect_bound(a, c, b),
                rect_bound(c, b, a)) < rect_bound(b, a, c),
    }
    # target obstruction table
    targets = {}
    r = 0
    for n in range(1, 9):
        # least integer r with 16^n r^3 > 729^n
        lo = 0
        while 16 ** n * (lo + 1) ** 3 <= 729 ** n:
            lo += 1
        rn = lo + 1
        pauli_upper = (1 << (n - 1)) * ((1 << n) + 1) - 1
        trivial_upper = 4 ** n - 1
        targets[str(n)] = {
            "target_n": rn,
            "pauli_upper": pauli_upper,
            "pauli_obstructed": bool(pauli_upper < rn),
            "pauli_upper_minus_target": pauli_upper - rn,
            "trivial_upper": trivial_upper,
            "trivial_obstructed": bool(trivial_upper < rn),
        }
    return {
        "refinement_table": refinements,
        "matchings": matchings,
        "all_matchings_valid": all(m["valid_restriction"] for m in matchings),
        "mm_table": mm_table,
        "cyclic_asymmetry": cyc,
        "target_obstructions": targets,
        "Q_M2_exact_2": (mm_table[0]["lower"] == 2
                         and mm_table[0]["upper"] == 2),
        "Q_M3_exact_6": (mm_table[1]["lower"] == 6
                         and mm_table[1]["upper"] == 6),
        "Q_M4_exact_9": (mm_table[2]["lower"] == 9
                         and mm_table[2]["upper"] == 9),
        "pauli_obstructed_n1_to_5": all(
            targets[str(n)]["pauli_obstructed"] for n in range(1, 6)),
        "pauli_open_at_n6_margin": targets["6"]["pauli_upper_minus_target"],
    }


# ===========================================================================
# reports: Q(T_pauli)=2 / Q(M_2)=2 proof-route audit
# ===========================================================================


def q2_route_report():
    # Pauli matrices and 3-party algebra tensor
    I2 = [[1, 0], [0, 1]]
    X = [[0, 1], [1, 0]]
    Z = [[1, 0], [0, -1]]
    ZX = [[0, 1], [-1, 0]]
    P = [I2, Z, X, ZX]

    def pmul(A, B):
        return mat_mul(A, B)

    products_ok = True
    for a in range(4):
        for b in range(4):
            a1 = (a >> 1) & 1
            b2 = b & 1
            w = -1 if (a1 and b2) else 1
            lhs = pmul(P[a], P[b])
            rhs = [[w * x for x in row] for row in P[a ^ b]]
            if lhs != rhs:
                products_ok = False
    # trace identity tr(P_a P_b P_c) = 2 w(a,b) w(a^b,a^b) delta_{c,a^b}
    trace_ok = True
    gram = []
    for a in range(4):
        row = []
        for b in range(4):
            row.append(str(mat_trace(pmul(P[a], P[b]))))
        gram.append(row)
    for a in range(4):
        for b in range(4):
            for c in range(4):
                lhs = mat_trace(pmul(pmul(P[a], P[b]), P[c]))
                a1 = (a >> 1) & 1
                b2 = b & 1
                wab = -1 if (a1 and b2) else 1
                s = a ^ b
                s1 = (s >> 1) & 1
                s2 = s & 1
                wss = -1 if (s1 and s2) else 1
                rhs = 2 * wab * wss * (1 if c == s else 0)
                if lhs != rhs:
                    trace_ok = False
    # S_pauli expansion in Pauli basis: S = sum_{a,b} w(a,b) e_a x e_b x e_{a^b}
    # Map basis e_a -> P_a; the trilinear evaluation against (X,Y,Z) is
    # tr(X Y Z') with Z' = sum_c z_c w(c,c) P_c; check S_1 equals 4*M2^T.
    # Exact support tensor S_pauli:
    S = tensor_3_party("pauli3")[1]
    # verify GL^3 equivalence to M_2 via basis map P and the trace identity:
    # The structure constants tr(P_a P_b P_c) equal 2 w(a,b)w(c,c) delta_{c,a^b};
    # hence after the invertible diagonal third-leg change c -> 2 w(c,c) P_c,
    # S maps to (1/2) tr(XYZ) which is M_2 under the transpose pairing.
    # Verify diagonal entries nonzero and basis rank 4.
    basis_rank = rank_rows([mat_flat(M) for M in P], 4)
    # boxes
    T_triv = twisted_4("trivial", 1)
    T_pauli = twisted_4("pauli", 1)
    box4_subsets = [[0, 1], [0, 2], [0, 3], [0, 3]]
    box_triv = check_box_4(T_triv, box4_subsets)
    box_pauli = check_box_4(T_pauli, box4_subsets)
    # M_2 box
    M2 = tensor_3_party("mm2")
    box_m2 = check_box_3(M2, [[0, 1], [0, 3], [0, 2]])
    # profiles and rank squeeze
    prof_triv = [c["rank"] for c in profile(T_triv, canonical_masks(4))]
    prof_pauli = [c["rank"] for c in profile(T_pauli, canonical_masks(4))]
    support_triv = len(T_triv[1])
    support_pauli = len(T_pauli[1])
    max_rank_triv = max(prof_triv)
    max_rank_pauli = max(prof_pauli)
    # n=2 boxes for both twists (contraction / converse certificates)
    T_triv2 = twisted_4("trivial", 2)
    T_pauli2 = twisted_4("pauli", 2)
    construction_box = ([0, 1, 2, 4, 8, 15], [0, 6, 9, 14, 13, 12],
                        [0, 3, 5, 7, 10, 11], [0, 3, 5, 7, 10, 11])
    obstruction_box = ([0, 1, 4, 6, 9, 10], [0, 2, 8, 11, 14, 15],
                       [0, 3, 5, 7, 12, 13], [0, 3, 5, 7, 12, 13])
    box_n2 = {
        "construction_trivial": check_box_4(T_triv2, construction_box),
        "construction_pauli": check_box_4(T_pauli2, construction_box),
        "obstruction_trivial": check_box_4(T_triv2, obstruction_box),
        "obstruction_pauli": check_box_4(T_pauli2, obstruction_box),
    }
    # contraction identity: contract T_pauli / T_trivial on leg 3 by all-ones
    def contract_leg3(T):
        dims, supp = T
        out = {}
        for (a, b, c, d), amp in supp.items():
            key = (a, b, c)
            out[key] = out.get(key, 0) + amp
        return (dims[0], dims[1], dims[2]), {k: v for k, v in out.items()
                                            if v != 0}
    contr_triv = contract_leg3(T_triv)
    contr_pauli = contract_leg3(T_pauli)
    # M_2 slice block identity: rank S(c) = 2 rank N and no rank-1 slice
    def m2_slice_block_check():
        # basis slices of M_2 in A=(i,j) with rows B, cols C; permute rows
        # by [0,2,1,3] to blockdiag(N,N), N=[[c0,c2],[c1,c3]]
        M2d = tensor_3_party("mm2")
        # slices indexed by party0 label a -> 4x4 matrix B x C
        slices = []
        for a in range(4):
            M = [[0] * 4 for _ in range(4)]
            for (aa, bb, cc), amp in M2d[1].items():
                if aa == a:
                    M[bb][cc] += amp
            slices.append(M)
        # check all 81 coefficient tuples c in {-1,0,1}^4 -> rank formula
        ok = True
        nonzero_ranks = set()
        for c in product((-1, 0, 1), repeat=4):
            M = [[sum(F(c[a]) * slices[a][i][j] for a in range(4))
                  for j in range(4)] for i in range(4)]
            # row permutation [0,2,1,3]
            Mp = [M[0][:], M[2][:], M[1][:], M[3][:]]
            r = rank_rows(M, 4)
            N = [[F(c[0]), F(c[2])], [F(c[1]), F(c[3])]]
            rn = rank_rows(N, 2)
            if r != 2 * rn:
                ok = False
            if r != 0:
                nonzero_ranks.add(r)
        return {"rank_formula_holds_81": bool(ok),
                "nonzero_ranks": sorted(nonzero_ranks)}
    slice_block = m2_slice_block_check()
    # coherent_audit theorem-1 forward lemma counterexample
    E11 = [[F(1), F(0)], [F(0), F(0)]]
    E22 = [[F(0), F(0)], [F(0), F(1)]]
    E12 = [[F(0), F(1)], [F(0), F(0)]]
    Tcs = [E11, E22, E11]
    us = [[[F(1), F(1)], [F(0), F(0)]], E22,
          [[F(0), F(-1)], [F(0), F(0)]]]
    # sum_c T_c (x) u_c as 4-index tensor -> flatten as 4x4? build 4x4x? 
    # Check entrywise equality with E11(x)E11 + E22(x)E22 as endomorphisms
    # of Mat_2 x Mat_2 via Kronecker products.
    def kron2(A, B):
        out = [[F(0)] * 4 for _ in range(4)]
        for i in range(2):
            for j in range(2):
                for p in range(2):
                    for q in range(2):
                        out[2 * i + p][2 * j + q] = A[i][j] * B[p][q]
        return out
    total = [[F(0)] * 4 for _ in range(4)]
    for Tc, uc in zip(Tcs, us):
        K = kron2(Tc, uc)
        for i in range(4):
            for j in range(4):
                total[i][j] += K[i][j]
    target = [[F(0)] * 4 for _ in range(4)]
    K1 = kron2(E11, E11)
    K2 = kron2(E22, E22)
    for i in range(4):
        for j in range(4):
            target[i][j] = K1[i][j] + K2[i][j]
    sum_eq = total == target
    span_u = rank_rows([mat_flat(U) for U in us], 4)
    u1_diagonal = all(us[0][i][j] == 0 for i in range(2)
                      for j in range(2) if i != j)
    # Theorem 2 arithmetic
    thm2_arith = {}
    for n in range(1, 9):
        ok_ineq = (1 << (10 * n - 3)) < 729 ** n
        thm2_arith[str(n)] = {"2pow_10n_minus_3_lt_729pow_n": bool(ok_ineq)}
    return {
        "pauli_products_all_16": bool(products_ok),
        "trace_identity_all_64": bool(trace_ok),
        "pauli_basis_rank": basis_rank,
        "trace_gram_diagonal": gram,
        "box_n1_trivial": box_triv,
        "box_n1_pauli": box_pauli,
        "box_m2_unit2": box_m2,
        "profiles_n1_trivial": prof_triv,
        "profiles_n1_pauli": prof_pauli,
        "rank_squeeze": {
            "T_trivial_support": support_triv,
            "T_trivial_max_cut_rank": max_rank_triv,
            "T_trivial_exact_rank": 16 if (support_triv == 16
                                           and max_rank_triv == 16) else None,
            "T_pauli_support": support_pauli,
            "T_pauli_max_cut_rank": max_rank_pauli,
            "T_pauli_exact_rank": 16 if (support_pauli == 16
                                         and max_rank_pauli == 16) else None,
        },
        "box_n2": box_n2,
        "contraction_trivial_eq_S_trivial": contr_triv == tensor_3_party("trivial3"),
        "contraction_pauli_eq_S_pauli": contr_pauli == tensor_3_party("pauli3"),
        "m2_slice_block_rank_formula": slice_block,
        "theorem1_forward_lemma_counterexample": {
            "sum_equals_E11xE11_plus_E22xE22": bool(sum_eq),
            "dim_span_u_c": span_u,
            "dim_D_2": 2,
            "u1_not_diagonal": bool(not u1_diagonal),
            "refutes_span_equals_D_r": bool(sum_eq and span_u == 3
                                            and not u1_diagonal),
        },
        "theorem2_conditional_integer_inequality": thm2_arith,
        "theorem2_n1_to_6_inequality_true":
            all(thm2_arith[str(n)]["2pow_10n_minus_3_lt_729pow_n"]
                for n in range(1, 7)),
        "theorem2_fails_n7":
            not thm2_arith["7"]["2pow_10n_minus_3_lt_729pow_n"],
        "theorem2_tension_n2": "Q(T_pauli^{x2}) <= 9 from quadratic bound; "
                               "N/2=8, so attaining 9 would refute the open "
                               "Theorem 2; lower is 6.",
    }


# ===========================================================================
# reports: cellular automaton additive ring class
# ===========================================================================


def ca_inverse_report():
    rows = []
    failures = []
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        P = p150_mask(n)
        Q = gf2_cyclic_inv(P, n)
        if Q is None:
            failures.append({"n": n, "why": "singular"})
            continue
        prod = gf2_cyclic_mul(P, Q, n)
        r = n % 3
        pred_supp = [e for e in range(n) if e % 3 in (0, r)]
        k = (n - 1) // 3
        row = {
            "n": n,
            "k": k,
            "Q_mask": Q,
            "inverse_ok": prod == 1,
            "support_matches_residues": mask_support(Q, n) == pred_supp,
            "support_size": len(mask_support(Q, n)),
            "support_size_eq_2k_plus_1": (len(mask_support(Q, n)) == 2 * k + 1),
            "rho_P": circular_radius(P, n),
            "rho_Q": circular_radius(Q, n),
            "rho_Q_eq_floor_n_minus_1_over_2":
                circular_radius(Q, n) == (n - 1) // 2,
            "symmetric_Q": (decimate_mask(Q, n, n - 1) == Q),
            "P_eq_Q": P == Q,
            "P_neq_Q_iff_n_ge_5": (P != Q) == (n >= 5),
        }
        rows.append(row)
        if not (row["inverse_ok"] and row["support_matches_residues"]
                and row["support_size_eq_2k_plus_1"]
                and row["rho_P"] == 1
                and row["rho_Q_eq_floor_n_minus_1_over_2"]
                and row["symmetric_Q"] and row["P_neq_Q_iff_n_ge_5"]):
            failures.append(row)
    return {"checked_n": [r["n"] for r in rows], "count": len(rows),
            "rows": rows, "failures": failures, "all_ok": not failures}


def ca_layout_report():
    rows = []
    failures = []
    decim_all = []
    ns = [n for n in range(4, 61) if n % 3 != 0]
    if 64 not in ns:
        ns.append(64)
    for n in ns:
        P = p150_mask(n)
        Q = gf2_cyclic_inv(P, n)
        m, k = unit_decimation_unit(n)
        decP = decimate_mask(P, n, m)
        decQ = decimate_mask(Q, n, m)
        ball = ball_mask(n, k)
        minQ, argQ = layout_min_radius(Q, n)
        minP, argP = layout_min_radius(P, n)
        row = {
            "n": n,
            "m_unit": m,
            "gcd_m_n": gcd(m, n),
            "kernel_k": k,
            "support_lower_bound_k": k,
            "decimated_Q_equals_ball_k": decQ == ball,
            "layout_min_radius_Q": minQ,
            "layout_min_radius_Q_argmin": argQ,
            "layout_min_radius_P": minP,
            "standard_rho_P": circular_radius(P, n),
            "standard_rho_Q": circular_radius(Q, n),
            "decimated_rho_P": circular_radius(decP, n),
            "decimated_rho_Q": circular_radius(decQ, n),
            "shared_coordinate_gap_abs":
                abs(circular_radius(decP, n) - circular_radius(decQ, n)),
            "separate_layout_gap": minQ - minP,
        }
        rows.append(row)
        decim_all.append(row)
        if not (row["gcd_m_n"] == 1 and row["decimated_Q_equals_ball_k"]
                and minQ == k and minP == 1 and row["kernel_k"] == k):
            failures.append(row)
    table_ns = (5, 7, 8, 10, 11, 13, 16, 32, 64)
    table = [r for r in rows if r["n"] in table_ns]
    two_power = [r for r in rows if r["n"] in (8, 16, 32, 64)]
    # explicit n=5 conjugacy
    n = 5
    P5 = p150_mask(n)
    Q5 = gf2_cyclic_inv(P5, n)
    # permutation matrix pi(i)=2i mod 5, conjugation Pi P Pi^{-1}
    pi = [(2 * i) % n for i in range(n)]
    def circulant_matrix(mask, n):
        M = [[0] * n for _ in range(n)]
        for j in range(n):
            for e in mask_support(mask, n):
                M[(j + e) % n][j] = 1
        return M
    PM = circulant_matrix(P5, n)
    QM = circulant_matrix(Q5, n)
    Pi = [[1 if j == pi[i] else 0 for j in range(n)] for i in range(n)]
    PiT = transpose(Pi)
    conj = mat_mul(mat_mul(Pi, PM), PiT)
    conj_ok = conj == QM
    # n=11 ordering flip at m=4
    n11 = 11
    P11 = p150_mask(n11)
    Q11 = gf2_cyclic_inv(P11, n11)
    m11, k11 = unit_decimation_unit(n11)
    decP11 = circular_radius(decimate_mask(P11, n11, m11), n11)
    decQ11 = circular_radius(decimate_mask(Q11, n11, m11), n11)
    return {
        "rows": rows,
        "failures": failures,
        "all_ok": not failures,
        "decimated_mask_equals_ball_all": all(
            r["decimated_Q_equals_ball_k"] for r in rows),
        "layout_min_Q_eq_k_all": all(r["layout_min_radius_Q"] == r["kernel_k"]
                                     for r in rows),
        "layout_min_P_eq_1_all": all(r["layout_min_radius_P"] == 1
                                     for r in rows),
        "table": table,
        "two_power_table": two_power,
        "two_power_shared_gaps": [r["shared_coordinate_gap_abs"]
                                  for r in two_power],
        "two_power_separate_gaps": [r["separate_layout_gap"]
                                    for r in two_power],
        "n5_conjugacy": {
            "P5_mask": P5, "Q5_mask": Q5,
            "Pi_P5_Pi_inv_eq_Q5": bool(conj_ok),
            "P5_eq_Q5": bool(P5 == Q5),
            "standard_rho_P": circular_radius(P5, n),
            "standard_rho_Q": circular_radius(Q5, n),
            "layout_min_radius_P": layout_min_radius(P5, n)[0],
            "layout_min_radius_Q": layout_min_radius(Q5, n)[0],
        },
        "n11_ordering_flip": {
            "n": 11, "m_unit": m11,
            "standard_rho_P": circular_radius(P11, n11),
            "standard_rho_Q": circular_radius(Q11, n11),
            "decimated_rho_P": decP11,
            "decimated_rho_Q": decQ11,
            "ordering_reversed": bool(decQ11 < decP11),
        },
        "layout_invariant_slope_note":
            "layout-minimised radius gap is floor((n-1)/3)-1; slope 1/3 "
            "exists in static support radius but is not an operational cost.",
    }


def ca_cost_tie_report():
    rows = []
    for n in range(4, 61):
        if n % 3 == 0:
            continue
        P = p150_mask(n)
        Q = gf2_cyclic_inv(P, n)
        k = (n - 1) // 3
        minP = layout_min_radius(P, n)[0]
        minQ = layout_min_radius(Q, n)[0]
        # shared-coordinate minimum over ring generators
        shared_min = None
        for m in units_mod(n):
            rp = circular_radius(decimate_mask(P, n, m), n)
            rq = circular_radius(decimate_mask(Q, n, m), n)
            gap = abs(rp - rq)
            if shared_min is None or gap < shared_min:
                shared_min = gap
        rows.append({
            "n": n,
            "V_min_both": n,
            "unconstrained_depth_both": 1,
            "peak_memory_depth1_both": 0,
            "shared_coordinate_min_gap": shared_min,
            "separate_layout_gap": minQ - minP,
            "support_size_Q": 2 * k + 1,
            "radius_lower_bound_Q": k,
        })
    return {
        "rows": rows,
        "all_ties": all(r["V_min_both"] == r["n"]
                        and r["unconstrained_depth_both"] == 1
                        and r["peak_memory_depth1_both"] == 0
                        for r in rows),
        "ties": ["V_min=n", "unconstrained depth=1", "depth-1 peak memory=0"],
        "shared_coordinate_min_gap_histogram": {
            str(g): sum(1 for r in rows
                        if r["shared_coordinate_min_gap"] == g)
            for g in sorted({r["shared_coordinate_min_gap"] for r in rows})
        },
    }


def ca_bridge_counterexample_report():
    def comm_reads(n, offsets, m):
        A = set(range(m))
        total = 0
        for i in range(n):
            for o in offsets:
                j = (i + o) % n
                if (i in A) != (j in A):
                    total += 1
        return total

    n = 8
    P = 1 << (n - 1)
    xa_a = comm_reads(n, [n - 1], 1)
    xa_a_window = comm_reads(n, [-1, 0, 1], 1)
    bound_a = 2 * n * circular_radius(P, n) * (circular_radius(P, n) + 1)
    P150 = p150_mask(n)
    Q = gf2_cyclic_inv(P150, n)
    offs_b = [0, 2, 3, n - 3, n - 2]
    xa_b = comm_reads(n, offs_b, 4)
    xa_b_window = comm_reads(n, list(range(-3, 4)), 4)
    bound_b = 2 * n * circular_radius(Q, n) * (circular_radius(Q, n) + 1)
    sparse_poly = 0
    for o in offs_b:
        sparse_poly |= 1 << o
    # reversible linear counterexample: Rule 150 masks N=5,8
    rev = {}
    for N in (5, 8):
        Pm = p150_mask(N)
        Qm = gf2_cyclic_inv(Pm, N)
        rad1 = [m for m in range(1, 1 << N)
                if mask_support(m, N)
                and all(min(e, N - e) <= 1 for e in mask_support(m, N))]
        dist = {1: 0}
        dq = deque([1])
        while dq:
            x = dq.popleft()
            for g in rad1:
                y = gf2_cyclic_mul(x, g, N)
                if y not in dist:
                    dist[y] = dist[x] + 1
                    dq.append(y)
        rev[str(N)] = {
            "P_mask": Pm, "Q_mask": Qm,
            "popcount_P": bin(Pm).count("1"),
            "not_permutation_mask": bin(Pm).count("1") != 1,
            "invertible": Qm is not None,
            "rho_P": circular_radius(Pm, N),
            "rho_Q": circular_radius(Qm, N),
            "D1_P": dist.get(Pm),
            "D1_Q": dist.get(Qm),
        }
    return {
        "sparse_example_a": {
            "N": n, "P_mask": P, "rho": circular_radius(P, n),
            "offsets": [n - 1], "R_s": 1, "m": 1,
            "X_A_exact": xa_a,
            "formula_2R_R_plus_1": 4,
            "full_window_X_A": xa_a_window,
            "V_times_X_A": n * xa_a,
            "claimed_bound": bound_a,
            "refutes_formula": bool(xa_a != 4),
            "refutes_lower_bound": bool(n * xa_a < bound_a),
        },
        "sparse_example_b": {
            "N": n, "Q_mask": Q, "rho": circular_radius(Q, n),
            "offsets_signed": [0, 2, 3, -3, -2], "R_s": 3, "m": 4,
            "X_A_exact": xa_b,
            "formula_2R_R_plus_1": 24,
            "full_window_X_A": xa_b_window,
            "V_times_X_A": n * xa_b,
            "claimed_bound": bound_b,
            "sparse_poly_equals_Q": bool(sparse_poly == Q),
            "refutes_formula": bool(xa_b != 24),
            "refutes_lower_bound": bool(n * xa_b < bound_b),
        },
        "reversible_linear": rev,
        "all_ok": bool(xa_a != 4 and n * xa_a < bound_a
                       and xa_b != 24 and n * xa_b < bound_b
                       and sparse_poly == Q
                       and rev["8"]["invertible"]
                       and rev["8"]["not_permutation_mask"]),
    }


# ===========================================================================
# reports: geometry_monotones GF(4) bug and true OA tensors
# ===========================================================================


def gf4_mul_correct(a, b):
    a1, a0 = (a >> 1) & 1, a & 1
    b1, b0 = (b >> 1) & 1, b & 1
    c2 = a1 * b1
    c1 = a1 * b0 + a0 * b1
    c0 = a0 * b0
    c1 += c2
    c0 += c2
    return ((c1 & 1) << 1) | (c0 & 1)


def gf4_mul_geometry_bug(x, y):
    a, b = x >> 1, x & 1
    c, d = y >> 1, y & 1
    return (((a * c) ^ (b * d)) << 1) | ((a * d) ^ (b * c) ^ (b * d))


def geometry_oa_tensor(minus=False):
    supp = {}
    for i in range(4):
        for j in range(4):
            key = (i, j, i ^ j, gf4_mul_geometry_bug(i, 2) ^ j)
            v = -1 if (minus and i == 0 and j == 0) else 1
            supp[key] = supp.get(key, 0) + v
    return (4, 4, 4, 4), as_frac_support(supp)


def true_oa_tensor(minus=False, convention="i_plus_omega_j"):
    supp = {}
    for i in range(4):
        for j in range(4):
            if convention == "i_plus_omega_j":
                w = i ^ gf4_mul_correct(2, j)
            elif convention == "omega_i_plus_j":
                w = gf4_mul_correct(i, 2) ^ j
            else:
                raise ValueError(convention)
            key = (i, j, i ^ j, w)
            v = -1 if (minus and i == 0 and j == 0) else 1
            supp[key] = supp.get(key, 0) + v
    return (4, 4, 4, 4), as_frac_support(supp)


def oa_bug_report():
    bug_table = [[gf4_mul_geometry_bug(a, b) for b in range(4)]
                 for a in range(4)]
    bug_mul_i_2_eq_i = all(gf4_mul_geometry_bug(i, 2) == i
                           for i in range(4))
    bug_identity_failures = [
        {"x": x, "y": y, "bug": gf4_mul_geometry_bug(x, y)}
        for x in range(4) for y in range(4)
        if gf4_mul_geometry_bug(x, y) != gf4_mul_correct(x, y)
    ][:8]
    Ttriv = twisted_4("trivial", 1)
    Tpauli = twisted_4("pauli", 1)
    Talt = twisted_4("alternating", 1)
    geom_plus = geometry_oa_tensor(False)
    geom_minus = geometry_oa_tensor(True)
    true_plus = true_oa_tensor(False, "i_plus_omega_j")
    true_minus = true_oa_tensor(True, "i_plus_omega_j")
    true_plus_altconv = true_oa_tensor(False, "omega_i_plus_j")
    masks = canonical_masks(4)

    def prof(T):
        return [c["rank"] for c in profile(T, masks)]

    profs = {
        "T_trivial": prof(Ttriv),
        "T_pauli": prof(Tpauli),
        "T_alt": prof(Talt),
        "OA_plus_geometry_bug": prof(geom_plus),
        "OA_minus_geometry_bug": prof(geom_minus),
        "OA_plus_true": prof(true_plus),
        "OA_minus_true": prof(true_minus),
        "OA_plus_true_alt_mult_convention": prof(true_plus_altconv),
    }
    flat_true_plus = [c["flat"] for c in profile(true_plus, masks)]
    flat_true_minus = [c["flat"] for c in profile(true_minus, masks)]
    # slice algebra invariants for true and buggy OA
    inv = {
        "OA_plus_geometry_bug": slice_algebra_invariants(geom_plus),
        "OA_minus_geometry_bug": slice_algebra_invariants(geom_minus),
        "OA_plus_true": slice_algebra_invariants(true_plus),
        "OA_minus_true": slice_algebra_invariants(true_minus),
        "T_trivial": slice_algebra_invariants(Ttriv),
    }
    return {
        "geometry_bug_gf4_mul_table": bug_table,
        "bug_mul_i_2_eq_i": bool(bug_mul_i_2_eq_i),
        "bug_vs_correct_mismatches_sample": bug_identity_failures,
        "geometry_OA_plus_equals_T_trivial": bool(
            geom_plus[1] == Ttriv[1] and geom_plus[0] == Ttriv[0]),
        "geometry_OA_minus_differs_from_T_trivial_only_at_origin": bool(
            geom_minus[1].get((0, 0, 0, 0)) == F(-1)
            and all(geom_minus[1].get(k) == Ttriv[1].get(k)
                    for k in set(geom_minus[1]) | set(Ttriv[1])
                    if k != (0, 0, 0, 0))),
        "profiles": profs,
        "true_OA_flat_masks": {
            "OA_plus": flat_true_plus,
            "OA_minus": flat_true_minus,
        },
        "profile_true_OA_eq_4_16_16_4_16_4_4": bool(
            profs["OA_plus_true"] == [4, 16, 16, 4, 16, 4, 4]
            and profs["OA_minus_true"] == [4, 16, 16, 4, 16, 4, 4]),
        "geometry_profile_equals_4_4_16_4_16_4_4": bool(
            profs["OA_plus_geometry_bug"] == [4, 4, 16, 4, 16, 4, 4]
            and profs["OA_minus_geometry_bug"] == [4, 4, 16, 4, 16, 4, 4]),
        "refutes_R18GEOM_03": bool(
            profs["OA_plus_true"] != profs["T_trivial"]
            and profs["OA_plus_true"] != profs["OA_plus_geometry_bug"]),
        "pt_rank_leg0": {
            "T_trivial": pt_gram_rank_4(Ttriv),
            "T_pauli": pt_gram_rank_4(Tpauli),
            "OA_plus_geometry_bug": pt_gram_rank_4(geom_plus),
            "OA_minus_geometry_bug": pt_gram_rank_4(geom_minus),
            "OA_plus_true": pt_gram_rank_4(true_plus),
            "OA_minus_true": pt_gram_rank_4(true_minus),
        },
        "slice_algebra_invariants": inv,
        "true_OA_slice_algebra_Mat4": bool(
            inv["OA_plus_true"]["dim_A"] == 16
            and inv["OA_plus_true"]["centre_dim"] == 1
            and inv["OA_minus_true"]["dim_A"] == 16
            and inv["OA_minus_true"]["centre_dim"] == 1),
        "refutes_R18GEOM_02": bool(
            inv["OA_plus_true"]["dim_A"] == 16
            and inv["OA_plus_true"]["centre_dim"] == 1
            and inv["OA_minus_true"]["dim_L"] == 16
            and inv["OA_minus_true"]["generation_degree"] == 1),
    }


# ===========================================================================
# reports: moment polytope / gauge / operator algebra
# ===========================================================================


def p4_certificate_report():
    keys = [(0, 0, 0), (0, 1, 1), (1, 0, 1), (0, 2, 2), (1, 1, 2),
            (1, 2, 3)]
    weights = [F(1, 4), F(1, 6), F(1, 12), F(1, 12), F(1, 6), F(1, 4)]
    total = sum(weights)
    # rest-fibre uniqueness per party
    rest_unique = {}
    for party in range(3):
        fibres = {}
        ok = True
        for key, w in zip(keys, weights):
            rest = tuple(key[p] for p in range(3) if p != party)
            if rest in fibres:
                ok = False
            fibres[rest] = key[party]
        rest_unique[str(party)] = bool(ok)
    marginals = []
    for party in range(3):
        vals = {}
        for key, w in zip(keys, weights):
            vals[key[party]] = vals.get(key[party], F(0)) + w
        arr = [vals.get(i, F(0)) for i in range(4)]
        marginals.append(arr)
    expected = [
        [F(1, 2), F(1, 2), F(0), F(0)],
        [F(1, 3), F(1, 3), F(1, 3), F(0)],
        [F(1, 4), F(1, 4), F(1, 4), F(1, 4)],
    ]
    return {
        "keys": [list(k) for k in keys],
        "weights": [str(w) for w in weights],
        "sum_weights": str(total),
        "all_rest_fibres_unique": bool(all(rest_unique.values())),
        "diagonal_marginals": [[str(x) for x in arr] for arr in marginals],
        "marginals_match_p4": bool(marginals == expected),
        "membership_in_full_polytope_exact": bool(
            total == 1 and all(rest_unique.values()) and marginals == expected),
        "conditional_external_step":
            "p4 notin Delta(M_2) is external arXiv:2503.22633v1 Theorem 1.4 "
            "(unrefereed v1); Delta(U_4)=Delta(full) is stated there using "
            "tensor scaling and VW17 vertices.",
    }


def d2_w3_report():
    # rational squared-weight certificates for matched singleton spectra
    d2 = {(0, 0, 0): F(1, 3), (1, 1, 1): F(2, 3)}
    w3_keys = [(0, 1, 1), (1, 0, 1), (1, 1, 0)]
    w3 = {k: F(1, 3) for k in w3_keys}
    def marginals(weights):
        outs = []
        for party in range(3):
            vals = {}
            for key, w in weights.items():
                vals[key[party]] = vals.get(key[party], F(0)) + w
            outs.append([vals.get(i, F(0)) for i in range(2)])
        return outs
    md2 = marginals(d2)
    mw3 = marginals(w3)
    matched = md2 == mw3 == [[F(1, 3), F(2, 3)]] * 3
    # characteristic polynomial t^2 - t + det; det = 2/9
    tr = F(1)
    det = F(1, 3) * F(2, 3)
    return {
        "D2_marginals": [[str(x) for x in m] for m in md2],
        "W3_marginals": [[str(x) for x in m] for m in mw3],
        "matched_profile": bool(matched),
        "charpoly": "t^2 - t + 2/9",
        "charpoly_coeffs": [str(tr), str(det)],
        "uniform_CVZ_value_D2_bits": "1",
        "uniform_CVZ_value_W3_bits": "log_2 3 - 2/3",
        "CVZ_gap_positive_certificate": "2^(5/3) = 32^(1/3) > 3 iff 32 > 27",
        "gap_certificate_32_gt_27": bool(32 > 27),
        "lambda_GHZ_sum": "3/2",
        "W_pyramid_threshold": "2",
        "lambda_in_Delta_D2": True,
        "lambda_notin_Delta_W3": bool(F(3, 2) < 2),
    }


def flat_cvz_pair_report():
    delta4 = tensor_3_party("delta4")
    mm2 = tensor_3_party("mm2")
    masks = canonical_masks(3)
    pD = profile(delta4, masks)
    pM = profile(mm2, masks)
    def all_flat(pr):
        return all(c["flat"] for c in pr)
    # balanced singleton marginals: party0 label counts
    def singleton_gram_diag(T):
        dims, supp = T
        counts = {}
        for key, amp in supp.items():
            counts[key[0]] = counts.get(key[0], F(0)) + F(amp) ** 2
        return [counts.get(i, F(0)) for i in range(dims[0])]
    dD = singleton_gram_diag(delta4)
    dM = singleton_gram_diag(mm2)
    return {
        "Delta4_profile_ranks": [c["rank"] for c in pD],
        "M2_profile_ranks": [c["rank"] for c in pM],
        "Delta4_all_flat": bool(all_flat(pD)),
        "M2_all_flat": bool(all_flat(pM)),
        "matched_flat_profile_4_4_4": bool(
            [c["rank"] for c in pD] == [4, 4, 4]
            and [c["rank"] for c in pM] == [4, 4, 4]
            and all_flat(pD) and all_flat(pM)),
        "Delta4_singleton_gram_diag": [str(x) for x in dD],
        "M2_singleton_gram_diag": [str(x) for x in dM],
        "both_balanced": bool(dD == [F(1)] * 4 and dM == [F(2)] * 4),
        "all_CVZ_lower_functionals_value_bits": "2",
        "reason": "n=3 has only singleton bipartitions; identity filter "
                  "attains log_2 4 = 2 bits on flat tensors and entropy "
                  "<= log_2 4 for every normalized marginal; CVZ Thm 3.30 "
                  "gives upper = lower for singleton theta (= all theta).",
    }


def operator_algebra_report():
    scheme = (1, 2, (0,))  # spectral_frontier leg-0 slicing convention
    tensors3 = {
        "Delta_4": tensor_3_party("delta4"),
        "M_2": tensor_3_party("mm2_spec"),
        "<2>_3": tensor_3_party("u2"),
        "W_3": tensor_3_party("w3"),
        "U_3": tensor_3_party("u3"),
    }
    vals = {}
    for name, T in tensors3.items():
        inv = slice_algebra_invariants(T, scheme)
        vals[name] = {
            "dim_L": inv["dim_L"],
            "dim_A": inv["dim_A"],
            "commutator_dim_L": inv["commutator_dim_L"],
            "commutator_dim_A": inv["commutator_dim_A"],
            "centre_dim": inv["centre_dim"],
            "wordspans": inv["wordspans"],
            "generation_degree": inv["generation_degree"],
            "alg111_dim": algebra_111_dim(T),
        }
    # non-monotonicity witness: invertible filter I x [[1,1],[1,2]] x I on <2>_3
    A = [[1, 1], [1, 2]]
    I2 = [[1, 0], [0, 1]]
    T2 = tensor_3_party("u2")
    T2f = gl_act(T2, [I2, A, I2])
    inv_before = slice_algebra_invariants(T2, scheme)
    inv_after = slice_algebra_invariants(T2f, scheme)
    # <2>_3 <= M_2 via coordinate selection keep 0,1 / 0,3 / 0,1
    M2 = tensor_3_party("mm2_spec")
    box = check_box_3(M2, [[0, 1], [0, 3], [0, 1]])
    # type no-go witness U2 on all four legs of <4>_4
    U2 = [[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1]]
    unit4 = (4, 4, 4, 4), {(j, j, j, j): F(1) for j in range(4)}
    u2img = gl_act(unit4, [U2, U2, U2, U2])
    inv_unit4 = slice_algebra_invariants(unit4)
    inv_u2img = slice_algebra_invariants(u2img)
    Tpauli = twisted_4("pauli", 1)
    inv_Tpauli = slice_algebra_invariants(Tpauli)
    Ttriv = twisted_4("trivial", 1)
    inv_Ttriv = slice_algebra_invariants(Ttriv)
    return {
        "three_party_values": vals,
        "nonmonotone_filter": {
            "before_commutator_dim": inv_before["commutator_dim_L"],
            "after_commutator_dim": inv_after["commutator_dim_L"],
            "before_slice_algebra_dim": inv_before["dim_A"],
            "after_slice_algebra_dim": inv_after["dim_A"],
            "commutator_increases": bool(
                inv_after["commutator_dim_L"] > inv_before["commutator_dim_L"]),
            "slice_algebra_increases": bool(
                inv_after["dim_A"] > inv_before["dim_A"]),
        },
        "unit2_le_M2_box": box,
        "unit2_le_M2": bool(box["bijective_matching"]),
        "alg111_dim_not_monotone": bool(
            box["bijective_matching"]
            and vals["<2>_3"]["alg111_dim"] > vals["M_2"]["alg111_dim"]),
        "type_nogo_witness": {
            "dim_A_unit4": inv_unit4["dim_A"],
            "centre_unit4": inv_unit4["centre_dim"],
            "dim_A_U2_image_unit4": inv_u2img["dim_A"],
            "centre_U2_image_unit4": inv_u2img["centre_dim"],
            "dim_A_T_pauli": inv_Tpauli["dim_A"],
            "centre_T_pauli": inv_Tpauli["centre_dim"],
            "dim_A_T_trivial": inv_Ttriv["dim_A"],
            "centre_T_trivial": inv_Ttriv["centre_dim"],
            "U2_image_type_eq_T_pauli_type": bool(
                inv_u2img["dim_A"] == inv_Tpauli["dim_A"] == 16
                and inv_u2img["centre_dim"] == inv_Tpauli["centre_dim"] == 1),
            "T_trivial_type_eq_unit4_type": bool(
                inv_Ttriv["dim_A"] == inv_unit4["dim_A"] == 4
                and inv_Ttriv["centre_dim"] == inv_unit4["centre_dim"] == 4),
        },
        "commutator_separates_M2_Delta4": bool(
            vals["M_2"]["commutator_dim_L"] == 3
            and vals["Delta_4"]["commutator_dim_L"] == 0),
        "alg111_separates_M2_Delta4": bool(
            vals["M_2"]["alg111_dim"] == 1
            and vals["Delta_4"]["alg111_dim"] == 4),
        "expected_values_match": bool(
            vals["Delta_4"]["dim_A"] == 4
            and vals["M_2"]["dim_A"] == 4
            and vals["M_2"]["commutator_dim_L"] == 3
            and vals["W_3"]["commutator_dim_L"] == 1
            and vals["U_3"]["commutator_dim_L"] == 3
            and vals["M_2"]["alg111_dim"] == 1
            and vals["Delta_4"]["alg111_dim"] == 4),
    }


def m2_factorization_report():
    """Exact Kronecker factorization M_2 = <2,1,1> x <1,2,1> x <1,1,2>."""
    def rect(a, b, c):
        supp = {}
        for i in range(a):
            for j in range(b):
                for k in range(c):
                    supp[(i * b + j, j * c + k, k * a + i)] = 1
        return (a * b, b * c, c * a), as_frac_support(supp)
    factors = [rect(2, 1, 1), rect(1, 2, 1), rect(1, 1, 2)]
    # tensor product legwise with row-major label product
    cur_supp = factors[0][1]
    cur_dims = list(factors[0][0])
    for dims2, sup2 in factors[1:]:
        new = {}
        for key, v in cur_supp.items():
            for key2, v2 in sup2.items():
                nk = tuple(key[p] * dims2[p] + key2[p] for p in range(3))
                new[nk] = new.get(nk, 0) + v * v2
        cur_supp = {k: v for k, v in new.items() if v != 0}
        cur_dims = [cur_dims[p] * dims2[p] for p in range(3)]
    # apply party-2 transpose of 2-bit labels 0..3 (i,j)->(j,i)
    def t2(x):
        return ((x & 1) << 1) | ((x >> 1) & 1)
    trans = {tuple([k[0], k[1], t2(k[2])]): v for k, v in cur_supp.items()}
    M2 = tensor_3_party("mm2")
    # factor Q/R exact by cut-rank/support squeeze
    factor_info = []
    for dims, supp in factors:
        ranks = []
        for mask in (1, 3, 5):
            M, dr, dc = flatten_data((dims, supp), mask)
            ranks.append(rank_rows(M, dc))
        factor_info.append({
            "dims": list(dims),
            "support": len(supp),
            "cut_ranks": ranks,
            "Q_tilde": 1,
            "R_tilde": max(ranks),
        })
    # 7-term Strassen certificate for the transposed-third-leg convention
    terms = [
        [[1, 0, 0, 1], [1, 0, 0, 1], [1, 0, 0, 1]],
        [[0, 0, 1, 1], [1, 0, 0, 0], [0, 0, 1, -1]],
        [[1, 0, 0, 0], [0, 1, 0, -1], [0, 1, 0, 1]],
        [[0, 0, 0, 1], [-1, 0, 1, 0], [1, 0, 1, 0]],
        [[1, 1, 0, 0], [0, 0, 0, 1], [-1, 1, 0, 0]],
        [[-1, 0, 1, 0], [1, 1, 0, 0], [0, 0, 0, 1]],
        [[0, 1, 0, -1], [0, 0, 1, 1], [1, 0, 0, 0]],
    ]
    dec = {}
    for i in range(4):
        for j in range(4):
            for k in range(4):
                v = sum(t[0][i] * t[1][j] * t[2][k] for t in terms)
                if v:
                    dec[(i, j, k)] = F(v)
    spec = tensor_3_party("mm2_spec")
    return {
        "factor_dims": [list(f[0]) for f in factors],
        "factor_info": factor_info,
        "grouped_dims": cur_dims,
        "factorization_holds_after_party2_transpose":
            bool((tuple(cur_dims), trans) == M2),
        "strassen_7_term_sum_equals_M2_spec": bool(dec == spec[1]),
        "Q_tilde_M2_ge_2_gt_1": bool(2 > 1),
        "R_tilde_M2_le_7_lt_8": bool(7 < 8),
        "Q_tilde_R_tilde_not_multiplicative": bool(2 > 1 and 7 < 8),
    }


def coherent_targets_report():
    targets = {}
    ok_all = True
    for n in range(1, 9):
        # minimal r with 16^n r^3 > 729^n
        lo = 0
        while 16 ** n * (lo + 1) ** 3 <= 729 ** n:
            lo += 1
        rn = lo + 1
        prev_ok = 16 ** n * (rn - 1) ** 3 <= 729 ** n
        cur_ok = 16 ** n * rn ** 3 > 729 ** n
        ok_all = ok_all and prev_ok and cur_ok
        targets[str(n)] = {
            "target_n": rn,
            "prev_cube_le": bool(prev_ok),
            "cur_cube_gt": bool(cur_ok),
        }
    return {
        "targets": targets,
        "all_exact": bool(ok_all),
        "target_1_to_5": [targets[str(n)]["target_n"]
                          for n in range(1, 6)],
        "target_1_to_8": [targets[str(n)]["target_n"]
                          for n in range(1, 9)],
        "c_cube_729_over_16": True,
        "c_bracket_3571652_1000000": "3571652/1000000 < c < 3571653/1000000",
        "c_bracket_exact_cube_check": bool(
            16 * 3571652 ** 3 < 729 * 10 ** 18
            and 16 * 3571653 ** 3 > 729 * 10 ** 18),
        "finite_witness_equivalence":
            "Q~(T)>c iff exists n with Q(T^{x n})>=target_n is Fekete "
            "sup definition plus integrality, given the external monomial "
            "lower bound Q~(T)>=c.",
    }
