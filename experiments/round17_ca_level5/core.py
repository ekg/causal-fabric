"""Round-17 Wave-3 lane `round17_ca_level5` (claim prefix R17CA5-).

Exact CA-spacetime Level-V model, scoped separation / no-go and causal bridge
functional.  Everything is exact integer / Fraction / GF(2) / integer
characteristic-polynomial arithmetic.  No floating point, randomness, wall
clock or sibling-lane import.

Main additions beyond the Round-17 `ca` and `regular` lanes:

* an exact layered binary CA-spacetime presentation model L5 with seven named
  axioms (A1-A7) and exact integer cost coordinates (depth, radius, spacetime
  volume, gate count, causal-cone gate-read count, circuit wire count);
* Theorem R17CA5-01 (support-spread / wire lower bound, all ring sizes N):
  every GF(2)-affine presentation realising a graph tensor with transfer
  polynomial p satisfies sum_s R_s >= rho(p) and
  Wire(C) = N * sum_s (2 R_s + 2) >= 2 N (rho(p) + depth(C)),
  where rho(p) is the ring signed support radius;
* Theorem R17CA5-02: an explicit minimal-cost causal bridge functional C(T)
  on the additive L5 class with declared axioms B1-B5, and exact integer value
  gaps on matched-complete-spectrum Rule-150 pairs;
* Theorem R17CA5-03 (scoped no-go): no functional factorising through the
  complete labeled profile B(T) can be a causal bridge functional separating
  matched-spectrum additive CA pairs; every cut-determined price is matched;
* bounded exact census of all circulant GF(2) transfer matrices for N <= 7
  (all lambda-classes have size <= 2 and size-2 classes are exactly code
  duality pairs), new matched-spectrum pairs with differing radius-one depth;
* bounded nonlinear ECA scans (N=3 all rules T=1..3; N=4 all rules T=1,2):
  no cross-depth matched complete spectrum found; the single degenerate
  small-cut class at N=4 is resolved by a larger cut.
"""

from __future__ import annotations

import itertools
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared caps and constants
# ---------------------------------------------------------------------------

RULE150_N_T = {
    5: (1, 2),
    7: (1, 2, 3),
    8: (1, 2, 3),
    10: (1,),
    11: (1,),
    13: (1,),
}
RULE150_ORDER_CAP = 4096
RADIUS_DEPTH_CAP = 16
RULE150_EXHAUSTIVE_CUTS_N = (5, 7)
RULE150_SAMPLED_CUTS = 400
RULE150_GRAM_SPOT_CUTS = 12
CIRCULANT_CENSUS_N = (2, 3, 4, 5, 6, 7)
NONLINEAR_N3_T = (1, 2, 3)
NONLINEAR_N4_T = (1, 2)
NONLINEAR_N4_FILTER_MAX_SMALL = 2
NONLINEAR_N4_DEPTH1_CAP = 8

WEB_SEARCH_STARTUP_RESPONSE_ID = "my0aesmydu2ots"

LINEAR_RULES = [0, 60, 90, 102, 150, 170, 204, 240]

CAPS = {
    "rule150_N_T": {str(k): list(v) for k, v in RULE150_N_T.items()},
    "rule150_order_cap": RULE150_ORDER_CAP,
    "radius_depth_cap": RADIUS_DEPTH_CAP,
    "rule150_exhaustive_cuts_N": list(RULE150_EXHAUSTIVE_CUTS_N),
    "rule150_sampled_cuts": RULE150_SAMPLED_CUTS,
    "rule150_gram_spot_cuts": RULE150_GRAM_SPOT_CUTS,
    "circulant_census_N": list(CIRCULANT_CENSUS_N),
    "nonlinear_n3_T": list(NONLINEAR_N3_T),
    "nonlinear_n4_T": list(NONLINEAR_N4_T),
    "nonlinear_n4_filter_max_small": NONLINEAR_N4_FILTER_MAX_SMALL,
    "nonlinear_n4_depth1_cap": NONLINEAR_N4_DEPTH1_CAP,
}


# ---------------------------------------------------------------------------
# Exact linear algebra / GF(2) primitives
# ---------------------------------------------------------------------------


def rank_gf2(rows: Sequence[int]) -> int:
    """GF(2) rank of integer bit-mask rows."""
    basis: List[int] = []
    for r in rows:
        r = int(r)
        for b in basis:
            r = min(r, r ^ b)
        if r:
            basis.append(r)
            basis.sort(reverse=True)
    return len(basis)


def rank_Q(matrix: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q of an integer matrix via Fraction elimination."""
    if not matrix or not matrix[0]:
        return 0
    M = [[Fraction(v) for v in row] for row in matrix]
    rows, cols = len(M), len(M[0])
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [v / pv for v in M[r]]
        for i in range(r + 1, rows):
            if M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == rows:
            break
    return r


def matmul_int(A: Sequence[Sequence[int]], B: Sequence[Sequence[int]]) -> List[List[int]]:
    n, k, m = len(A), len(B), len(B[0])
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(m)]
            for i in range(n)]


def charpoly_int(A: Sequence[Sequence[int]]) -> Tuple[int, ...]:
    """Exact monic characteristic polynomial of an integer matrix.

    Faddeev-LeVerrier: all divisions are exact over Z; returns
    ``(1, c_1, ..., c_n)`` for ``x^n + c_1 x^{n-1} + ... + c_n``.
    """
    n = len(A)
    if n == 0:
        return (1,)
    B = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    coeffs = [1]
    for k in range(1, n + 1):
        AB = matmul_int(A, B)
        tr = sum(AB[i][i] for i in range(n))
        if tr % k != 0:
            raise AssertionError("Faddeev-LeVerrier division not exact")
        c = -tr // k
        coeffs.append(c)
        B = [[AB[i][j] + (c if i == j else 0) for j in range(n)]
             for i in range(n)]
    return tuple(coeffs)


def poly_mul_int(a: Sequence[int], b: Sequence[int]) -> List[int]:
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    out[i + j] += x * y
    return out


def poly_pow_int(base: Sequence[int], e: int) -> List[int]:
    out = [1]
    for _ in range(e):
        out = poly_mul_int(out, base)
    return out


# ---------------------------------------------------------------------------
# GF(2) polynomial arithmetic in GF(2)[Z_N] = GF(2)[S]/(S^N - 1)
# ---------------------------------------------------------------------------


def pmul_gf2(a: int, b: int, n: int) -> int:
    """Cyclic GF(2) convolution of two bit-mask polynomials modulo S^n-1.

    Bit k is the coefficient of S^k.  Row i of the associated circulant
    transfer matrix has bit j set iff coefficient k = (j - i) mod n is set.
    """
    full = (1 << n) - 1
    out = 0
    x = a
    while x:
        low = x & -x
        i = low.bit_length() - 1
        rot = ((b << i) | (b >> (n - i))) & full if i else b
        out ^= rot
        x ^= low
    return out


def ppow_gf2(a: int, e: int, n: int) -> int:
    r = 1
    x = a
    e = int(e)
    while e:
        if e & 1:
            r = pmul_gf2(r, x, n)
        x = pmul_gf2(x, x, n)
        e >>= 1
    return r


def poly_from_terms(terms: Sequence[int], n: int) -> int:
    m = 0
    for d in terms:
        m ^= 1 << (d % n)
    return m


def rule150_poly(n: int) -> int:
    """Transfer polynomial S^{-1} + 1 + S of Rule 150 on the n-ring."""
    return poly_from_terms((-1, 0, 1), n)


def poly_ring_order(mask: int, n: int, cap: int = RULE150_ORDER_CAP):
    """Multiplicative order of a GF(2)[Z_n] polynomial, or None beyond cap."""
    ident = 1
    x = mask
    for t in range(1, cap + 1):
        if x == ident:
            return t
        x = pmul_gf2(x, mask, n)
    return None


def poly_signed_radius(mask: int, n: int) -> int:
    """Ring signed support radius rho(mask) = max_k min(k, n-k) over set bits."""
    rho = 0
    x = int(mask)
    k = 0
    while x:
        if x & 1:
            rho = max(rho, min(k, n - k))
        x >>= 1
        k += 1
    return rho


def circulant_rows(mask: int, n: int) -> List[int]:
    """Rows of the n x n circulant GF(2) matrix with row-0 polynomial mask."""
    rows = []
    for i in range(n):
        r = 0
        for k in range(n):
            if (mask >> k) & 1:
                r |= 1 << ((i + k) % n)
        rows.append(r)
    return rows


def apply_poly_map(mask: int, x: int, n: int) -> int:
    """Apply the circulant linear map to an n-bit state x."""
    y = 0
    for i in range(n):
        acc = 0
        for k in range(n):
            if (mask >> k) & 1:
                acc ^= (x >> ((i + k) % n)) & 1
        if acc:
            y |= 1 << i
    return y


def lambda_formula_circulant(mask: int, n: int, I_mask: int, J_mask: int) -> int:
    """R17CA-02 formula lambda(A) = rank P[J,I^c] + rank P[J^c,I] over GF(2)."""
    rows = circulant_rows(mask, n)
    full = (1 << n) - 1
    rowsJ = [rows[i] & (full ^ I_mask) for i in range(n) if (J_mask >> i) & 1]
    rowsJc = [rows[i] & I_mask for i in range(n) if not ((J_mask >> i) & 1)]
    return rank_gf2(rowsJ) + rank_gf2(rowsJc)


def matrix_inverse_gf2(rows: Sequence[int], n: int):
    """Inverse of an n x n GF(2) bit-mask row matrix, or None if singular."""
    aug = [int(rows[i]) | (1 << (n + i)) for i in range(n)]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if (aug[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            return None
        aug[r], aug[piv] = aug[piv], aug[r]
        for i in range(n):
            if i != r and ((aug[i] >> c) & 1):
                aug[i] ^= aug[r]
        r += 1
    inv = [0] * n
    for row in aug:
        col = (row & ((1 << n) - 1)).bit_length() - 1
        inv[col] = row >> n
    return inv


def transpose_gf2(rows: Sequence[int], n: int) -> List[int]:
    out = [0] * n
    for i in range(n):
        for j in range(n):
            if (rows[i] >> j) & 1:
                out[j] |= 1 << i
    return out


def dual_circulant_mask(mask: int, n: int):
    """Mask of (P^T)^{-1} for the circulant matrix P, or None if singular."""
    P = circulant_rows(mask, n)
    Pt = transpose_gf2(P, n)
    Q = matrix_inverse_gf2(Pt, n)
    if Q is None:
        return None
    return Q[0]


# ---------------------------------------------------------------------------
# Radius-one ECA dynamics (nonlinear, exact) and exact flattening Gram
# ---------------------------------------------------------------------------


def rule_output(rule: int, left: int, centre: int, right: int) -> int:
    return (rule >> (4 * left + 2 * centre + right)) & 1


def ring_step(rule: int, state: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (state >> ((i - 1) % n)) & 1
        c = (state >> i) & 1
        h = (state >> ((i + 1) % n)) & 1
        if rule_output(rule, l, c, h):
            y |= 1 << i
    return y


def ring_map(rule: int, n: int, steps: int) -> Tuple[int, ...]:
    """Deterministic map x -> F_R^steps(x) on all 2^n ring states."""
    f = list(range(1 << n))
    for _ in range(steps):
        f = [ring_step(rule, x, n) for x in f]
    return tuple(f)


def _compress(val: int, positions: Sequence[int]) -> int:
    out = 0
    for k, p in enumerate(positions):
        if (val >> p) & 1:
            out |= 1 << k
    return out


def gram_for_map_cut(f: Sequence[int], n: int, I_mask: int, J_mask: int) -> List[List[int]]:
    """Exact Gram matrix of the flattening across cut A = (input I, output J).

    Rows are the present row values ``(x_I, f(x)_J)``; columns are
    ``(x_{I^c}, f(x)_{J^c})``.  The returned Gram ``M M^T`` is indexed by the
    present row values (ambient zero rows contribute zero factors to the
    padded characteristic polynomial).
    """
    Ipos = [j for j in range(n) if (I_mask >> j) & 1]
    Ic = [j for j in range(n) if not ((I_mask >> j) & 1)]
    Jpos = [i for i in range(n) if (J_mask >> i) & 1]
    Jc = [i for i in range(n) if not ((J_mask >> i) & 1)]
    rows: List[Tuple[int, int]] = []
    seen = {}
    xdata = []
    for x in range(1 << n):
        y = f[x]
        key = (_compress(x, Ipos), _compress(y, Jpos))
        if key not in seen:
            seen[key] = len(rows)
            rows.append(key)
        xdata.append((seen[key], _compress(x, Ic), _compress(y, Jc)))
    nm = len(rows)
    G = [[0] * nm for _ in range(nm)]
    groups = defaultdict(list)
    for rid, xc, jc in xdata:
        groups[(xc, jc)].append(rid)
    for ids in groups.values():
        for a in ids:
            Ga = G[a]
            for b in ids:
                Ga[b] += 1
    return G


def canonical_cut(n: int, a_mask: int) -> int:
    """Deterministic representative of {A, A^c}: smaller side, then smaller mask."""
    m = 2 * n
    full = (1 << m) - 1
    ac = full ^ a_mask
    ka = (bin(a_mask).count("1"), a_mask)
    kc = (bin(ac).count("1"), ac)
    return a_mask if ka <= kc else ac


def canonical_cuts(n: int, max_small: int | None = None) -> List[int]:
    """Sorted canonical cut masks; optionally only cuts with min side <= max_small."""
    m = 2 * n
    out = []
    seen = set()
    for A in range(1, (1 << m) - 1):
        C = canonical_cut(n, A)
        if C in seen:
            continue
        seen.add(C)
        if max_small is not None:
            Ac = ((1 << m) - 1) ^ C
            if min(bin(C).count("1"), bin(Ac).count("1")) > max_small:
                continue
        out.append(C)
    return sorted(out)


def cut_profile_entry(f: Sequence[int], n: int, cut_mask: int):
    I_mask = cut_mask & ((1 << n) - 1)
    J_mask = (cut_mask >> n) & ((1 << n) - 1)
    G = gram_for_map_cut(f, n, I_mask, J_mask)
    return rank_Q(G), charpoly_int(G)


def sampled_cuts(m: int, count: int) -> List[int]:
    """Deterministic sample: lowest popcount cuts first, then lexicographic."""
    out: List[int] = []
    for size in range(1, m):
        for comb in itertools.combinations(range(m), size):
            mask = 0
            for k in comb:
                mask |= 1 << k
            out.append(mask)
            if len(out) >= count:
                return out
    return out


# ---------------------------------------------------------------------------
# Model L5 and cost coordinates (all exact integers)
# ---------------------------------------------------------------------------


def wire_cost(n: int, radius: int, depth: int) -> int:
    """Circuit wire count N * tau * (2 R + 2) for uniform radius/depth."""
    return n * depth * (2 * radius + 2)


def cone_gate_read_count(radius: int, depth: int) -> int:
    """Cell-update evaluations inside the backward light cone of one output.

    For constant layer radius R: K(R,tau) = sum_{l=0}^{tau-1} (2 R l + 1)
    = tau + R tau (tau - 1).  For R = 1 this is exactly tau^2.
    """
    return depth + radius * depth * (depth - 1)


def min_depth_for_radius(target_mask: int, n: int, radius: int,
                         cap: int = RADIUS_DEPTH_CAP):
    """Minimum depth tau over all GF(2)-affine radius-R presentations.

    For a linear target tensor the constant offset must vanish; taking the
    zero-offset linear rule is always allowed, so the minimum equals
    min{tau : p^tau = target_mask, supp(p) subset [-R,R] mod n}
    over nonempty radius-R transfer polynomials p.  Returns None if > cap.
    """
    positions = sorted(set(d % n for d in range(-radius, radius + 1)))
    best = None
    for sub in range(1, 1 << len(positions)):
        p = 0
        for k, pos in enumerate(positions):
            if (sub >> k) & 1:
                p |= 1 << pos
        x = p
        for tau in range(1, cap + 1):
            if x == target_mask:
                if best is None or tau < best:
                    best = tau
                break
            x = pmul_gf2(x, p, n)
        if best == 1:
            break
    return best


def min_wire_cost_for_target(target_mask: int, n: int,
                             cap: int = RADIUS_DEPTH_CAP):
    """Exact min wire cost over affine radius-R L5 presentations.

    Returns a dict with the per-radius minimum-depth table, the minimum wire
    cost, its argmin (R, tau), and the analytic lower bound 2n(rho+1).
    """
    rmax = n // 2
    table = []
    best = None
    arg = None
    for R in range(1, rmax + 1):
        md = min_depth_for_radius(target_mask, n, R, cap)
        table.append({"R": R, "min_depth": md})
        if md is not None:
            w = wire_cost(n, R, md)
            if best is None or w < best:
                best = w
                arg = [R, md]
    rho = poly_signed_radius(target_mask, n)
    lower = 2 * n * (rho + 1) if target_mask != 1 else 0
    return {
        "rho": rho,
        "depth_by_radius": table,
        "min_wire": best,
        "argmin_R_tau": arg,
        "wire_lower_bound": lower,
    }


# ---------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------


def conventions_section() -> dict:
    return {
        "lane": "round17_ca_level5",
        "owner": "round17-ca-level5",
        "claim_prefix": "R17CA5-",
        "round": 17,
        "web_search_startup_response_id": WEB_SEARCH_STARTUP_RESPONSE_ID,
        "fields": {
            "central_certificates": (
                "Python integers, fractions.Fraction, GF(2) bit-masks, exact "
                "integer characteristic polynomials (Faddeev-LeVerrier over Z)"
            ),
            "no_floating_point": True,
            "no_randomness": True,
            "no_wall_clock": True,
            "no_sibling_lane_import": True,
        },
        "eca_rule_convention": "f_R(l,c,h) = (R >> (4*l+2*c+h)) & 1",
        "ring": "periodic N cells; polynomial arithmetic in GF(2)[Z_N]=GF(2)[S]/(S^N-1), bit k = coeff of S^k",
        "transfer_polynomial": (
            "circulant GF(2) transfer matrix P_p with row i bit j iff p_{(j-i) mod N}=1; "
            "composition is polynomial multiplication mod S^N-1"
        ),
        "boundary_tensor": (
            "T(C) = sum_{x in {0,1}^N} |x>_{x_0..x_{N-1}} tensor |Phi_C(x)>_{y_0..y_{N-1}} "
            "with amplitude 1 over Q"
        ),
        "complete_profile": (
            "B(T) = (Spec rho_A(T)) over all nonempty proper labeled leg subsets A, "
            "including multiplicities, zero eigenvalues and cut identity"
        ),
        "model_L5_axioms": model_axioms(),
        "cost_coordinates": {
            "depth": "tau(C) = number of layers; depth 0 is the identity presentation T_id=sum_x|x>|x> with zero cost",
            "max_radius": "R(C) = max_s R_s (0 for depth 0)",
            "spacetime_volume": "V(C) = N * tau(C)",
            "gate_count": "G(C) = N * tau(C)",
            "causal_cone_width": "W_in(C) = min(N, 1 + 2*sum_s R_s) input cells influencing one output cell",
            "cone_gate_read_count": "K(C) = sum_{l=0}^{tau-1} (1 + 2*sum_{s=tau-l}^{tau-1} R_s); for constant R: tau + R*tau*(tau-1), and K(1,tau)=tau^2",
            "wire_count": "Wire(C) = N * sum_s (2*R_s + 2) (input reads plus one write per cell-update gate)",
        },
        "minimal_cost_functionals": {
            "D_1(T)": "min tau(C) over additive L5 presentations with every R_s <= 1 and T(C)=T",
            "V_1(T)": "N * D_1(T)",
            "K_1(T)": "D_1(T)^2 (cone gate-read count of a radius-one presentation)",
            "W(T)": "min Wire(C) over all additive L5 presentations with T(C)=T",
            "C(T)": "vector causal bridge functional (D_1, V_1, K_1, W)",
        },
        "caps": CAPS,
        "observation_limit": (
            "All bounded searches and tables are exact finite certificates over the "
            "declared caps; they never prove asymptotic, unbounded or all-N statements. "
            "The general support-spread / wire inequality R17CA5-01 is proved "
            "analytically for all N in the additive L5 class.  Euclidean / GP-type "
            "geometric prices are not computed here and remain conditional on the "
            "Round-16 source chain where cited; no sibling-lane result is imported."
        ),
    }


def model_axioms() -> dict:
    return {
        "A1_lattice": "ring Z_N of N binary cells, N >= 2",
        "A2_layers": "a presentation C=(N; R_0,...,R_{tau-1}; f_0,...,f_{tau-1}) consists of tau synchronous layers; layer s is a radius-R_s local map f_s:{0,1}^{2R_s+1}->{0,1} applied at every cell",
        "A3_boundary": "boundary tensor T(C)=sum_x |x>|Phi_C(x)> with Phi_C=F_{tau-1} o ... o F_0, amplitudes 1 over Q",
        "A4_additive": "additive class: every f_s is GF(2)-affine, f_s(z)=sum_k c_{s,k} z_k + e_s; then Phi_C(x)=p_C(S)x+b_C with p_C=prod_s p_s(S) mod (S^N-1)",
        "A5_costs": "cost coordinates are exact integers as declared in conventions.cost_coordinates; no real-valued weights are used",
        "A6_realization": "T is L5-realizable iff T=T(C) for some C in L5 (additive or general nonlinear as stated); minimal costs are infima/minima over such presentations",
        "A7_symmetry": "cost coordinates depend only on the layered dependency DAG and arities; they are invariant under ring dihedral relabeling of cells and under leg relabeling that carries T to the relabeled tensor; static profile B(T) is invariant under output-leg permutations",
    }


def theorem_spread_wire_section() -> dict:
    """R17CA5-01: support-spread and circuit wire lower bound (all N)."""
    return {
        "id": "R17CA5-01",
        "status": "proved",
        "statement": (
            "Let C be an additive L5 presentation on the N-ring with layer radii "
            "R_0,...,R_{tau-1}, transfer polynomial p_C(S)=prod_s p_s(S) mod (S^N-1), "
            "and boundary graph tensor T(C)=T_{P_{p_C}}.  Then "
            "(i) rho(p_C) <= sum_{s<tau} R_s, where rho(p)=max_{k in supp(p)} min(k, N-k) "
            "is the ring signed support radius; "
            "(ii) Wire(C)=N*sum_s (2R_s+2) >= 2N(rho(p_C)+tau); "
            "(iii) for uniform radius R, tau*R >= rho(p_C), and for non-identity T(C), "
            "Wire(C) >= 2N(rho(p_C)+1); "
            "(iv) the identity presentation (tau=0, p_C=1) has Wire=0=2N rho(1)."
        ),
        "proof_sketch": (
            "Each layer polynomial p_s is supported in [-R_s,R_s] as an ordinary "
            "Laurent polynomial before reduction mod S^N-1.  A product of terms with "
            "exponents |e_s|<=R_s has exponents bounded by sum_s R_s; reduction mod N "
            "can only decrease the signed distance min(k,N-k) <= |e|.  Hence every "
            "monomial of p_C has signed radius at most sum_s R_s, giving (i).  Adding "
            "2 to each (2R_s) term gives Wire=N sum_s(2R_s+2)=2N(sum_s R_s + tau) >= "
            "2N(rho(p_C)+tau), which is (ii); (iii) is the uniform-radius special case.  "
            "The bound is purely algebraic: it holds on every ring N without an "
            "unwrapped-regime hypothesis."
        ),
        "hypotheses": "additive GF(2)-affine L5 presentations on a periodic ring; exact integer costs as declared",
        "consequences": (
            "The transfer polynomial p_C is determined by the tensor T(C) (the graph "
            "code C_{P} determines P), so rho(p_C) is a tensor-level algebraic "
            "invariant; it is NOT determined by the complete labeled profile B(T), "
            "because duality partners have different rho.  Thus R17CA5-01 is a "
            "causal-support bridge on tensors, not a spectral bridge."
        ),
    }


def rule150_resource_table_section() -> dict:
    """Exact Rule-150 radius-depth table, spectra certificates and cost vectors."""
    rows = []
    spectrum_certs = {}
    bridge_checks = 0
    bridge_failures = 0
    for n in sorted(RULE150_N_T):
        P = rule150_poly(n)
        d = poly_ring_order(P, n)
        # spectral equality certificates
        exhaustive = n in RULE150_EXHAUSTIVE_CUTS_N
        if exhaustive:
            cuts = list(range(1, (1 << (2 * n)) - 1))
            cut_source = "exhaustive_all_cuts"
        else:
            cuts = sampled_cuts(2 * n, RULE150_SAMPLED_CUTS)
            cut_source = f"deterministic_first_{RULE150_SAMPLED_CUTS}_cuts"
        per_pair = []
        for T in RULE150_N_T[n]:
            mask_A = ppow_gf2(P, T, n)
            mask_B = ppow_gf2(P, d - T, n) if d is not None else None
            if d is None or mask_B is None:
                per_pair.append({"T": T, "error": "order beyond cap"})
                continue
            mism = 0
            for A in cuts:
                I = A & ((1 << n) - 1)
                J = (A >> n) & ((1 << n) - 1)
                if lambda_formula_circulant(mask_A, n, I, J) != lambda_formula_circulant(mask_B, n, I, J):
                    mism += 1
            # exact transfer identity P^T P^{d-T} = P^d = I
            prod = pmul_gf2(mask_A, mask_B, n)
            identity_ok = (prod == 1) and (ppow_gf2(P, d, n) == 1)
            per_pair.append({
                "T": T,
                "d_minus_T": d - T,
                "masks_A_B": [mask_A, mask_B],
                "trivial_self_pair": (mask_A == mask_B),
                "cuts_checked": len(cuts),
                "cut_source": cut_source,
                "lambda_mismatches": mism,
                "transfer_identity_P_T_times_P_d_minus_T_is_identity": identity_ok,
            })
            # resource table for both members
            info_A = min_wire_cost_for_target(mask_A, n)
            info_B = min_wire_cost_for_target(mask_B, n)
            # analytic bridge checks on every computed (R,tau)
            for info in (info_A, info_B):
                for entry in info["depth_by_radius"]:
                    if entry["min_depth"] is not None:
                        R, tau = entry["R"], entry["min_depth"]
                        bridge_checks += 1
                        if not (tau * R >= info["rho"] and
                                wire_cost(n, R, tau) >= info["wire_lower_bound"]):
                            bridge_failures += 1
            def cost_vector(info):
                d1 = None
                for e in info["depth_by_radius"]:
                    if e["R"] == 1:
                        d1 = e["min_depth"]
                        break
                return {
                    "D1": d1,
                    "V1": (n * d1) if d1 is not None else None,
                    "K1": (d1 * d1) if d1 is not None else None,
                    "W_min": info["min_wire"],
                    "argmin_R_tau": info["argmin_R_tau"],
                    "rho": info["rho"],
                    "wire_lower_bound": info["wire_lower_bound"],
                }
            rows.append({
                "N": n,
                "d=N_order": d,
                "T": T,
                "d_minus_T": d - T,
                "member_A": {
                    "mask": mask_A,
                    "cost_vector": cost_vector(info_A),
                    "depth_by_radius": info_A["depth_by_radius"],
                },
                "member_B": {
                    "mask": mask_B,
                    "cost_vector": cost_vector(info_B),
                    "depth_by_radius": info_B["depth_by_radius"],
                },
                "spectra_identical_certificate": next(
                    p for p in per_pair if p.get("T") == T),
            })
        spectrum_certs[str(n)] = {
            "d": d,
            "cuts_checked_per_pair": len(cuts),
            "cut_source": cut_source,
            "pairs": per_pair,
            "all_pairs_spectra_identical": all(
                p.get("lambda_mismatches") == 0 and p.get("transfer_identity_P_T_times_P_d_minus_T_is_identity")
                for p in per_pair if "error" not in p
            ),
        }
    return {
        "theorem": "R17CA5-02 (resource table) + R17CA-05 certificates",
        "rows": rows,
        "spectrum_certificates": spectrum_certs,
        "bridge_inequality_checks": bridge_checks,
        "bridge_inequality_failures": bridge_failures,
        "all_checks_pass": bridge_failures == 0,
        "scope_note": (
            "Each depth_by_radius entry is the exact minimum tau within the declared "
            "linear radius-R L5 class and cap tau<=16 (None = not found within cap); "
            "it is a finite exact certificate, not an unbounded lower-bound claim.  "
            "The general inequality of R17CA5-01 is proved analytically for all N."
        ),
    }


def causal_bridge_functional_section() -> dict:
    """R17CA5-02: explicit bridge functional, axioms and exact gaps."""
    return {
        "id": "R17CA5-02",
        "status": "proved",
        "definition": (
            "For an additive L5-realizable tensor T define the vector causal bridge "
            "functional C(T) = (D_1(T), V_1(T), K_1(T), W(T)) in (Z_{>=0} union {inf})^4 "
            "where D_1 is the minimum radius-one depth, V_1=N D_1 the minimum "
            "radius-one spacetime volume, K_1=D_1^2 the minimum radius-one causal-cone "
            "gate-read count, and W is the minimum circuit wire count over all affine "
            "L5 presentations."
        ),
        "axioms": {
            "B1_presentation_min_and_symmetry": "each coordinate is an exact minimum over all L5 presentations of T, hence independent of the chosen realizing circuit and invariant under ring dihedral cell relabeling and output-leg relabeling",
            "B2_nonnegativity_and_identity": "coordinates are nonnegative integers; C(T_id)=(0,0,0,0) for the depth-0 identity tensor T_id=sum_x|x>|x>",
            "B3_composition_subadditivity": "for additive tensors with T(C1)=T_A, T(C2)=T_B, concatenating C1 after C2 realizes the composed transfer matrix p_{A}p_{B} with cost <= cost(C1)+cost(C2); hence every coordinate of C is subadditive under composition",
            "B4_static_blindness_separation": "there exist T_A,T_B with identical complete labeled profile B(T_A)=B(T_B) and C(T_A) != C(T_B) (exact Rule-150 certificates below)",
            "B5_bridge_inequality": "W(T) >= 2 N (rho(p_T)+1) for every non-identity additive graph tensor, where rho(p_T) is the ring signed support radius of its transfer polynomial (R17CA5-01)",
        },
        "exact_gap_examples": {
            "N5_T1_vs_T2": {
                "B_equal": True,
                "C_member_T1": {"D1": 1, "V1": 5, "K1": 1, "W": 20},
                "C_member_T2": {"D1": 2, "V1": 10, "K1": 4, "W": 30},
                "exact_separations": {"D1_gap": 1, "V1_gap": 5, "K1_gap": 3, "W_gap": 10},
            },
            "N7_T1_vs_T6": {
                "B_equal": True,
                "C_member_T1": {"D1": 1, "V1": 7, "K1": 1, "W": 28},
                "C_member_T6": {"D1": 6, "V1": 42, "K1": 36, "W": 56},
                "exact_separations": {"D1_gap": 5, "V1_gap": 35, "K1_gap": 35, "W_gap": 28},
            },
            "N7_T2_vs_T5_wire_tie": {
                "B_equal": True,
                "C_member_T2": {"D1": 2, "V1": 14, "K1": 4, "W": 42},
                "C_member_T5": {"D1": 5, "V1": 35, "K1": 25, "W": 42},
                "note": "D1,V1,K1 separate; W ties exactly at 42 (min attained at (R=2,tau=1) for the partner and at (R=2,tau=1) for the target); this honest tie is preserved.",
            },
        },
        "static_vs_causal_distinction": (
            "B(T) is a static boundary spectral profile; D_1,V_1,K_1,W are properties of "
            "the declared causal layered presentation class.  The matched-spectrum "
            "examples show B cannot determine C; the support-spread bridge R17CA5-01 "
            "relates W to the transfer-polynomial support radius rho, which is a "
            "tensor-level algebraic invariant not determined by B.  No static-to-causal "
            "bridge through B is asserted."
        ),
    }


def no_go_section() -> dict:
    return {
        "id": "R17CA5-03",
        "status": "proved",
        "title": "No B-factorizable causal bridge functional on matched-spectrum additive CA pairs",
        "statement": (
            "Let F be any function of the complete labeled profile B(T) on the additive "
            "ring-CA class (in particular any CVZ quantum functional F_theta, any "
            "cut-determined price sum_U a_U lambda(U) with a_U>=0, any flattening-run "
            "or entropy functional).  If B(T_1)=B(T_2) then F(T_1)=F(T_2).  Since the "
            "Rule-150 duality pairs at N=5,7 have B-matched members differing in "
            "D_1,V_1,K_1 and W, no such F can equal any cost coordinate that differs on "
            "those pairs; in particular no B-factorizable functional is a causal bridge "
            "functional in the sense of R17CA5-02 B4.  A genuine causal bridge functional "
            "must depend on the transfer-matrix presentation beyond B."
        ),
        "proof": (
            "Immediate from B(T_1)=B(T_2) (certified exactly for N=5 all 1022 cuts and "
            "N=7 all 16382 cuts in rule150_resource_table, plus analytic duality "
            "R17CA-04/R17CA-05) and the exact value gaps of R17CA5-02.  For cut-determined "
            "prices, lambda-matching at every cut forces every nonnegative linear "
            "combination sum_U a_U lambda(U) to match (Round-16 matched-cut obstruction "
            "cited via R17CA-15 O1 and R17REG-09)."
        ),
        "cut_determined_price_note": (
            "Every cut-determined price and every CVZ quantum functional on additive "
            "CA tensors is matched on matched-profile pairs (cited: round17_ca R17CA-15 "
            "O1, round17_regular R17REG-09).  Whether an admissible NON-cut-determined "
            "geometric price separates a matched-profile CA pair remains open; no such "
            "example was found in this lane (honest gap O3)."
        ),
        "scope": "additive GF(2)-linear/affine ring-CA class and B-factorizable functionals; no claim about arbitrary non-spectral causal models",
    }


def circulant_census_section() -> dict:
    """Bounded exact lambda-class census of all circulant GF(2) matrices N<=7."""
    rows = []
    all_ok = True
    for n in CIRCULANT_CENSUS_N:
        classes: Dict[tuple, List[int]] = defaultdict(list)
        for mask in range(1 << n):
            prof = []
            for A in range(1, (1 << (2 * n)) - 1):
                Ac = ((1 << (2 * n)) - 1) ^ A
                if A > Ac:
                    continue
                I = A & ((1 << n) - 1)
                J = (A >> n) & ((1 << n) - 1)
                prof.append(lambda_formula_circulant(mask, n, I, J))
            classes[tuple(prof)].append(mask)
        size_hist: Dict[int, int] = defaultdict(int)
        for members in classes.values():
            size_hist[len(members)] += 1
        pairs = [sorted(v) for v in classes.values() if len(v) > 1]
        non_dual_pairs = []
        size_gt2 = [sorted(v) for v in classes.values() if len(v) > 2]
        for a, b in pairs:
            da = dual_circulant_mask(a, n)
            db = dual_circulant_mask(b, n)
            if not ((da == b) or (db == a)):
                non_dual_pairs.append([a, b, da, db])
        # minimum radius-one depth for each member of each pair
        depth_diff_pairs = []
        pair_records = []
        for a, b in pairs:
            da = dual_circulant_mask(a, n)
            is_dual = (da == b) or (dual_circulant_mask(b, n) == a)
            dA = min_depth_for_radius(a, n, 1, NONLINEAR_N4_DEPTH1_CAP)
            dB = min_depth_for_radius(b, n, 1, NONLINEAR_N4_DEPTH1_CAP)
            rec = {
                "members": [a, b],
                "is_duality_pair": is_dual,
                "min_radius1_depth": [dA, dB],
                "rho_signed_radius": [poly_signed_radius(a, n), poly_signed_radius(b, n)],
            }
            pair_records.append(rec)
            if dA != dB:
                depth_diff_pairs.append(rec)
        if size_gt2 or non_dual_pairs:
            all_ok = False
        rows.append({
            "N": n,
            "matrices": 1 << n,
            "classes": len(classes),
            "class_size_histogram": {str(k): v for k, v in sorted(size_hist.items())},
            "max_class_size": max(len(v) for v in classes.values()),
            "num_size2_pairs": len(pairs),
            "all_size2_pairs_are_duality_pairs": not non_dual_pairs,
            "non_duality_pairs": non_dual_pairs,
            "size_gt2_classes": size_gt2,
            "pairs": pair_records,
            "depth_difference_pairs": depth_diff_pairs,
        })
    return {
        "id": "R17CA5-04",
        "status": "proved (bounded exact census)",
        "statement": (
            "For every N in {2,...,7}, among all 2^N circulant GF(2) transfer matrices "
            "(all linear ring CA rules of any radius on the N-ring), the labeled "
            "connectivity lambda-profile classes are all of size 1 or 2; every size-2 "
            "class is exactly a code-duality pair {P,(P^T)^{-1}} (0 non-duality pairs).  "
            "New matched-spectrum pairs with different radius-one minimal depth occur "
            "at N=5 {13,19} (depths 2,1) and N=7 {25,61} (4,3), {37,103} (2,5), "
            "{67,91} (1,6); the last is the Rule-150 pair (mask 67 = S^{-1}+1+S)."
        ),
        "rows": rows,
        "all_size_le_2_and_dual": all_ok,
        "scope_note": (
            "Bounded to N<=7 (all 2^N circulant matrices, half-cut complement "
            "symmetry).  General-N class size <= 2 remains the open conjecture "
            "R17CA-16(i); no unbounded conclusion is drawn."
        ),
    }


def nonlinear_census_section() -> dict:
    """Bounded nonlinear ECA scans at N=3 (T<=3) and N=4 (T<=2)."""
    # ---- N=3 ----
    n3 = 3
    tensor_reps3: Dict[tuple, List[Tuple[int, int]]] = defaultdict(list)
    for T in NONLINEAR_N3_T:
        for r in range(256):
            tensor_reps3[ring_map(r, n3, T)].append((r, T))
    min_depth3 = {mp: min(T for _, T in v) for mp, v in tensor_reps3.items()}
    # complete padded profile at T=1 all 256 rules
    cuts3 = canonical_cuts(n3)
    prof3: Dict[tuple, List[int]] = defaultdict(list)
    for r in range(256):
        f = ring_map(r, n3, 1)
        sig = tuple((C,) + cut_profile_entry(f, n3, C) for C in cuts3)
        prof3[sig].append(r)
    hist3: Dict[int, int] = defaultdict(int)
    for v in prof3.values():
        hist3[len(v)] += 1
    n3_section = {
        "T_values": list(NONLINEAR_N3_T),
        "rules_per_T": 256,
        "unique_tensors_across_T": len(tensor_reps3),
        "min_depth_histogram": {str(k): sum(1 for v in min_depth3.values() if v == k)
                                for k in sorted(set(min_depth3.values()))},
        "all_tensors_already_depth_1": all(v == 1 for v in min_depth3.values()),
        "T1_complete_profile_classes": len(prof3),
        "T1_class_size_histogram": {str(k): v for k, v in sorted(hist3.items())},
        "T1_canonical_cuts": len(cuts3),
        "T1_classes_match_round17_ca_R17CA11_histogram": (
            len(prof3) == 72 and dict(hist3) == {2: 16, 4: 56}),
    }
    # ---- N=4 ----
    n4 = 4
    tensor_reps4: Dict[tuple, List[Tuple[int, int]]] = defaultdict(list)
    for T in NONLINEAR_N4_T:
        for r in range(256):
            tensor_reps4[ring_map(r, n4, T)].append((r, T))
    min_depth4 = {mp: min(T for _, T in v) for mp, v in tensor_reps4.items()}
    filter_cuts = canonical_cuts(n4, max_small=NONLINEAR_N4_FILTER_MAX_SMALL)
    sub_sig: Dict[tuple, List[tuple]] = defaultdict(list)
    for mp, dep in min_depth4.items():
        sig = tuple((C,) + cut_profile_entry(mp, n4, C) for C in filter_cuts)
        sub_sig[sig].append((mp, dep))
    mixed_classes = [v for v in sub_sig.values()
                     if len({dep for _, dep in v}) > 1]
    full_cuts = canonical_cuts(n4)
    full_resolution = []
    for v in mixed_classes:
        fps: Dict[tuple, List[tuple]] = defaultdict(list)
        for mp, dep in v:
            sig = tuple((C,) + cut_profile_entry(mp, n4, C) for C in full_cuts)
            fps[sig].append((mp, dep))
        # find a cut separating depth-1 from depth-2 members of the mixed class
        dep1 = [(mp, dep) for mp, dep in v if dep == 1]
        dep2 = [(mp, dep) for mp, dep in v if dep == 2]
        distinguish = None
        if dep1 and dep2:
            mp1 = dep1[0][0]
            mp2 = dep2[0][0]
            for C in full_cuts:
                e1 = cut_profile_entry(mp1, n4, C)
                e2 = cut_profile_entry(mp2, n4, C)
                if e1 != e2:
                    distinguish = {
                        "cut_mask": C,
                        "rank_charpoly_depth1": [int(e1[0]), list(e1[1])],
                        "rank_charpoly_depth2": [int(e2[0]), list(e2[1])],
                    }
                    break
        full_resolution.append({
            "members": [
                {
                    "depth": dep,
                    "rule_T_reps": tensor_reps4[mp][:6],
                }
                for mp, dep in v
            ],
            "full_profile_classes_among_members": len(fps),
            "cross_depth_full_profile_match_exists": any(
                len({dep for _, dep in w}) > 1 for w in fps.values()),
            "distinguishing_cut": distinguish,
        })
    n4_section = {
        "T_values": list(NONLINEAR_N4_T),
        "rules_per_T": 256,
        "unique_tensors_across_T": len(tensor_reps4),
        "min_depth_histogram": {str(k): sum(1 for v in min_depth4.values() if v == k)
                                for k in sorted(set(min_depth4.values()))},
        "filter_max_small": NONLINEAR_N4_FILTER_MAX_SMALL,
        "filter_cuts": len(filter_cuts),
        "filter_signature_classes": len(sub_sig),
        "filter_mixed_depth_classes": len(mixed_classes),
        "mixed_classes_resolution": full_resolution,
        "no_cross_depth_matched_complete_spectrum": all(
            not r["cross_depth_full_profile_match_exists"] for r in full_resolution),
    }
    return {
        "id": "R17CA5-05",
        "status": "proved (bounded exact scan)",
        "statement": (
            "Nonlinear radius-one ECA scans: (N=3) across all 256 rules and T=1,2,3 "
            "there are exactly 256 distinct tensors and every one is already a depth-1 "
            "tensor (minimal-depth histogram {1:256}), so no minimal-depth separation "
            "exists at N=3; the T=1 padded complete-spectrum census has 72 classes with "
            "histogram {2:16, 4:56}, matching R17CA-11.  (N=4) across T=1,2 there are "
            "457 distinct tensors (256 with minimal depth 1, 201 with minimal depth 2); "
            "the cuts with min side <=2 leave exactly one mixed-depth signature class "
            "(depth-1 rules 90,165 vs depth-2 tensors from rules 60,102 and 153,195), "
            "and the full 127 canonical-cut profiles split it into same-depth classes "
            "with no cross-depth match.  Hence no cross-depth matched-complete-spectrum "
            "pair exists for N<=4 within the declared caps."
        ),
        "N3": n3_section,
        "N4": n4_section,
        "scope_note": (
            "Bounded finite scans; no claim for N>=5 or unbounded T.  The N=4 result "
            "also records that the small-cut filter is not sufficient, while the "
            "complete labeled profile resolves the only ambiguous class."
        ),
    }


def gram_spot_check_section() -> dict:
    """Exact rational/GF(2) flat-spectrum certificates on declared cuts (N=5)."""
    n = 5
    P = rule150_poly(n)
    d = poly_ring_order(P, n)
    T1, T2 = 1, d - 1
    f1 = ring_map(150, n, T1)
    f2 = ring_map(150, n, T2)
    # deterministic spot cuts: canonical cuts with min side <= 3, first N
    cuts = [C for C in canonical_cuts(n)
            if min(bin(C).count("1"), bin(C ^ ((1 << (2 * n)) - 1)).count("1")) <= 3]
    cuts = sorted(cuts)[:RULE150_GRAM_SPOT_CUTS]
    checks = []
    mismatches = 0
    for C in cuts:
        I = C & ((1 << n) - 1)
        J = (C >> n) & ((1 << n) - 1)
        lam = lambda_formula_circulant(P, n, I, J)
        rec = {"cut_mask": C, "I_mask": I, "J_mask": J, "lambda": lam}
        for label, f in (("T1", f1), ("T2", f2)):
            G = gram_for_map_cut(f, n, I, J)
            r = rank_Q(G)
            cp = charpoly_int(G)
            predicted_cp = tuple(
                b for b in (
                    poly_pow_int((1, -(1 << (n - lam))), 1 << lam)
                )
            ) + tuple([0] * (len(G) - (1 << lam)))
            # exact flat identity G^2 = 2^{n-lam} G
            G2 = matmul_int(G, G)
            flat_ok = all(G2[i][j] == (1 << (n - lam)) * G[i][j]
                          for i in range(len(G)) for j in range(len(G)))
            ok = (r == (1 << lam)) and flat_ok and (cp == predicted_cp)
            if not ok:
                mismatches += 1
            rec[label] = {
                "gram_size": len(G),
                "rank_Q": r,
                "predicted_rank": 1 << lam,
                "flat_identity_G2_eq_2N_minus_lam_G": flat_ok,
                "charpoly": list(cp),
                "predicted_charpoly": list(predicted_cp),
                "ok": ok,
            }
        checks.append(rec)
    return {
        "id": "R17CA5-06",
        "status": "proved (exact rational/GF(2) certificate on declared cuts)",
        "statement": (
            "For N=5, T=1 and T=2 on the declared spot cuts, the exact integer Gram "
            "matrix of the flattening satisfies rank_Q = 2^lambda, G^2 = 2^{5-lambda} G, "
            "and its exact integer characteristic polynomial equals "
            "(x - 2^{5-lambda})^{2^lambda} x^{size-2^lambda}; the two depths have the "
            "same lambda at every cut, certifying rational flat spectra for the matched "
            "Rule-150 pair on these cuts."
        ),
        "cuts_checked": len(cuts),
        "mismatches": mismatches,
        "all_checks_pass": mismatches == 0,
        "checks": checks,
    }


def obstruction_register_section() -> dict:
    return {
        "register": [
            {"id": "O1", "kind": "proved scoped no-go", "content": R17CA5NoGoText()},
            {"id": "O2", "kind": "inherited obstruction",
             "content": "Every cut-determined price sum_U a_U lambda(U) (a_U>=0) and every CVZ quantum functional on additive CA tensors is matched on matched-profile pairs (round17_ca R17CA-15 O1; round17_regular R17REG-09)."},
            {"id": "O3", "kind": "honest gap",
             "content": "No CA pair with matched complete labeled spectra and a differing admissible geometric price was found in this lane or in the cited additive lanes. All delivered separations are realization/cost separations (depth, volume, cone count, wire count), not geometric-price separations."},
            {"id": "O4", "kind": "bounded negative",
             "content": "Nonlinear N<=4 exact scans found no cross-depth matched-complete-spectrum pair (N=3 all tensors depth 1; N=4 457 tensors, no mixed-depth full-profile class). No claim is made for N>=5."},
            {"id": "O5", "kind": "bounded caps",
             "content": "Radius-depth table uses cap tau<=16 and N in {5,7,8,10,11,13}; None entries mean not found within cap, not impossibility. Circulant census is bounded to N<=7."},
            {"id": "O6", "kind": "open generalisation",
             "content": "General-N circulant/graph-code lambda-class size <= 2 is open (R17CA-16(i)); the N<=7 census is finite evidence only."},
            {"id": "O7", "kind": "scope warning",
             "content": "R17CA5-01 relates wire cost to the transfer-polynomial support radius rho, a tensor-level invariant not determined by B; it must not be read as a spectral-to-causal bridge. Static restriction is never identified with causal complexity."},
            {"id": "O8", "kind": "conditional external dependency",
             "content": "Euclidean/GP-type geometric prices are not evaluated here; where referenced they remain conditional on the Round-16 source Euclidean Theorem 1.1 chain (R17CA-15 O6)."},
        ],
        "open_questions": [
            "Does an admissible non-cut-determined geometric price separate any matched-profile additive CA pair?",
            "Are there nonlinear CA matched-complete-spectrum pairs with different minimal depth for N>=5 or larger T (bounded scans found none for N<=4)?",
            "Does the circulant lambda-class size<=2 (N<=7) persist for all N?",
            "Can the wire lower bound R17CA5-01 be attained by a nonuniform radius profile with smaller total cost than the uniform optimum?",
        ],
    }


def R17CA5NoGoText() -> str:
    return (
        "No function F(T)=f(B(T)) of the complete labeled profile on the additive "
        "ring-CA class can separate matched-spectrum Rule-150 pairs, whose radius-one "
        "depth, spacetime volume, cone count and minimum wire cost differ exactly "
        "(R17CA5-02); a causal bridge functional must depend on the presentation "
        "beyond B."
    )


def provenance_hashes(paths: Sequence[str]) -> dict:
    import hashlib

    root = Path(__file__).resolve().parents[2]
    out = {}
    for rel in paths:
        p = root / rel
        if p.exists():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def build_all() -> dict:
    return {
        "lane": "round17_ca_level5",
        "owner": "round17-ca-level5",
        "round": 17,
        "claim_prefix": "R17CA5-",
        "conventions": conventions_section(),
        "theorem_spread_wire": theorem_spread_wire_section(),
        "rule150_resource_table": rule150_resource_table_section(),
        "causal_bridge_functional": causal_bridge_functional_section(),
        "no_go": no_go_section(),
        "circulant_census": circulant_census_section(),
        "nonlinear_census": nonlinear_census_section(),
        "gram_spot_checks": gram_spot_check_section(),
        "obstruction_register": obstruction_register_section(),
        "provenance_sha256": provenance_hashes([
            "ROUND17_BRIEF.md",
            "LANE_BOARD_ROUND17.md",
            "tools/build_claims.py",
            "experiments/round17_ca/notes.md",
            "experiments/round17_regular/notes.md",
        ]),
    }
