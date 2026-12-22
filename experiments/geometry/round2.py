"""Round-2 geometry/bounds audit of the lane-10 N=9,t=3 frame witness.

Independent from lane 10: implements GF(2) linear algebra, graph-code
normal-form counts (Bravyi-Fattal-Gottesman formulas from the brief), frame
tables, exact party-cut flattenings, and rank bounds.  No files from other
lanes are imported.

Key findings (details in round2_notes.md):
- Rule 90 frame (0,4): counts g=2, e=(1,1,1), s=(4,4,4).  The normal form is
  diag_4 tensor M_2 = direct sum of 4 copies of M_2 = multiplication tensor of
  the algebra M_2(C)^{direct sum 4}.  Explicit rank 28 construction exists,
  and Alder-Strassen gives rank >= 2*16 - 4 = 28, so exact rank is 28
  (log2(28)=4.8074).  The lane-10 upper bound is optimal; its lower bound 4
  is improved to log2 28.
- Rule 102 over its 18 dihedral frames has minimum exact rank 64 (g=6,e=0),
  log2=6.  Dihedral exact gap = log2(64/28)=log2(16/7)=1.192645... bits.
- Under arbitrary permutations of the 9 output bits across the three party
  blocks (1680 assignments), Rule 90's minimum is still exact rank 28, while
  Rule 102 reaches g=3,e=(1,1,1) with exact rank 56 (8 copies of M_2).  The
  exact gap becomes log2(56/28)=1 bit.  Thus the claim is robust to output
  bit relabeling, with a convention-dependent exact value.
- Fixed laboratory frame (no cross-party port relabeling): Rule 90 has exact
  rank 64 (diag_64); Rule 102 is M_8 with Alder-Strassen lower 127 and
  Strassen upper 343; certified rank gap >= log2(127/64)=0.9887 bits.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import log2
from typing import Dict, List, Sequence, Tuple

from .exact_linear import rank_q
from .ranks import (
    alder_strassen_direct_sum_rank_lower_bound,
    alder_strassen_rank_lower_bound,
    matmul2_tensor,
    reconstruct_rank_terms,
    strassen_rank7_terms,
)
from .tensors import flattening_rows

# ---------------------------------------------------------------------------
# Independent GF(2) linear algebra and ring rule matrices
# ---------------------------------------------------------------------------

def rank_bits(rows: Sequence[int], ncols: int) -> int:
    rows = list(rows)
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(rows)):
            if (rows[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pr = rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= pr
        r += 1
        if r == len(rows):
            break
    return r


def nullspace_basis(rows: Sequence[int], ncols: int) -> List[int]:
    rows = list(rows)
    pivots = []
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(rows)):
            if (rows[i] >> c) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pr = rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= pr
        pivots.append(c)
        r += 1
        if r == len(rows):
            break
    free = [c for c in range(ncols) if c not in pivots]
    out = []
    for f in free:
        v = 1 << f
        for i, p in enumerate(pivots):
            if (rows[i] >> f) & 1:
                v |= 1 << p
        out.append(v)
    return out


def mat_mul_rows(A: Sequence[int], B: Sequence[int], n: int) -> List[int]:
    out = [0] * n
    for i in range(n):
        row = A[i]
        acc = 0
        while row:
            lsb = row & -row
            k = lsb.bit_length() - 1
            acc ^= B[k]
            row ^= lsb
        out[i] = acc
    return out


def mat_pow_rows(A: Sequence[int], exponent: int, n: int) -> List[int]:
    result = [1 << i for i in range(n)]
    base = list(A)
    e = exponent
    while e:
        if e & 1:
            result = mat_mul_rows(result, base, n)
        base = mat_mul_rows(base, base, n)
        e >>= 1
    return result


def circulant_rows(taps: int, n: int) -> List[int]:
    rows = []
    for i in range(n):
        row = 0
        for j in range(n):
            if (taps >> j) & 1:
                row |= 1 << ((i + j) % n)
        rows.append(row)
    return rows


def linear_rule_matrix(rule: int, n: int, steps: int) -> List[int]:
    """Matrix of linear radius-one rule; rejects affine constants/nonlinearity."""
    def bit(l, c, h):
        return (rule >> (4 * l + 2 * c + h)) & 1

    if bit(0, 0, 0) != 0:
        raise ValueError("rule has affine constant")
    a, b, h = bit(1, 0, 0), bit(0, 1, 0), bit(0, 0, 1)
    for l, c, r in product((0, 1), repeat=3):
        if bit(l, c, r) != ((a * l) ^ (b * c) ^ (h * r)):
            raise ValueError("rule is not GF(2)-linear")
    taps = 0
    if a:
        taps |= 1 << ((n - 1) % n)
    if b:
        taps |= 1 << 0
    if h:
        taps |= 1 << 1
    return mat_pow_rows(circulant_rows(taps, n), steps, n)


def apply_matrix_to_vector(F: Sequence[int], x: Sequence[int]) -> Tuple[int, ...]:
    out = []
    for row in F:
        acc = 0
        while row:
            lsb = row & -row
            j = lsb.bit_length() - 1
            acc ^= x[j]
            row ^= lsb
        out.append(acc)
    return tuple(out)


def evolve_rule_bits(x: Sequence[int], rule: int, steps: int) -> Tuple[int, ...]:
    state = tuple(x)
    n = len(state)
    for _ in range(steps):
        state = tuple(
            (rule >> (4 * state[(i - 1) % n] + 2 * state[i] + state[(i + 1) % n])) & 1
            for i in range(n)
        )
    return state


# ---------------------------------------------------------------------------
# Output frames and wiring charges
# ---------------------------------------------------------------------------

def shift_rows(M: Sequence[int], s: int) -> List[int]:
    n = len(M)
    return [M[(i + s) % n] for i in range(n)]


def reflect_rows(M: Sequence[int]) -> List[int]:
    n = len(M)
    return [M[(-i) % n] for i in range(n)]


def frame_matrix(F: Sequence[int], r: int, s: int) -> List[int]:
    """F_{r,s} = S^s R^r F with (S y)_i = y_{i+1}; matches lane-10 frame def."""
    M = reflect_rows(F) if r else list(F)
    return shift_rows(M, s)


def frame_permutation(r: int, s: int, n: int) -> List[int]:
    return [((j if r == 0 else -j) - s) % n for j in range(n)]


def cyclic_distance(a: int, b: int, n: int) -> int:
    d = (a - b) % n
    return min(d, n - d)


def frame_costs(r: int, s: int, n: int, t: int) -> Dict[str, int]:
    if n != 3 * t:
        raise ValueError("n must equal 3*t")
    sigma = frame_permutation(r, s, n)
    dists = [cyclic_distance(j, sigma[j], n) for j in range(n)]
    c_swap = None
    if r == 0:
        d = min(s % n, n - (s % n))
        c_swap = d * (n - d)
    return {
        "C_hop": sum(dists),
        "C_cut": sum(1 for j in range(n) if (j // t) != (sigma[j] // t)),
        "D_lb": max(dists) if dists else 0,
        "C_swap": c_swap,
    }


def dependency_components(F: Sequence[int], n: int) -> Dict[str, object]:
    """Connected components of the bipartite input-output dependency graph."""
    adj: List[List[int]] = [[] for _ in range(2 * n)]
    for i in range(n):
        row = F[i]
        while row:
            lsb = row & -row
            j = lsb.bit_length() - 1
            adj[i].append(n + j)
            adj[n + j].append(i)
            row ^= lsb
    seen = [False] * (2 * n)
    comps = []
    for start in range(2 * n):
        if seen[start]:
            continue
        stack = [start]
        seen[start] = True
        size = 0
        while stack:
            v = stack.pop()
            size += 1
            for w in adj[v]:
                if not seen[w]:
                    seen[w] = True
                    stack.append(w)
        comps.append(size)
    return {
        "component_count": len(comps),
        "component_sizes": sorted(comps),
        "connected": len(comps) == 1,
    }


# ---------------------------------------------------------------------------
# Stabilizer normal-form counts from graph support code
# ---------------------------------------------------------------------------

def party_coordinates(n: int, t: int) -> List[set]:
    parties = []
    for p in range(3):
        a = p * t
        b = a + t
        parties.append(set(list(range(a, b)) + list(range(n + a, n + b))))
    return parties


def graph_code(F: Sequence[int], n: int):
    C = []
    for j in range(n):
        v = 1 << j
        for i in range(n):
            if (F[i] >> j) & 1:
                v |= 1 << (n + i)
        C.append(v)
    total = 2 * n
    Cperp = nullspace_basis(C, total)
    return C, Cperp, total


def projection_dim(C: Sequence[int], coords: set) -> int:
    cs = sorted(coords)
    rows = []
    for v in C:
        w = 0
        for idx, bit in enumerate(cs):
            if (v >> bit) & 1:
                w |= 1 << idx
        rows.append(w)
    return rank_bits(rows, len(cs))


def trivial_subspace(L: Sequence[int], coords: set, total_qubits: int) -> List[int]:
    positions = []
    for q in coords:
        positions.append(q)
        positions.append(total_qubits + q)
    constraints = []
    for pos in positions:
        row = 0
        for i, v in enumerate(L):
            if (v >> pos) & 1:
                row |= 1 << i
        if row:
            constraints.append(row)
    coeffs = nullspace_basis(constraints, len(L))
    out = []
    for coeff in coeffs:
        v = 0
        for i in range(len(L)):
            if (coeff >> i) & 1:
                v ^= L[i]
        out.append(v)
    return out


def normal_form_counts(F: Sequence[int], n: int, t: int) -> Dict[str, object]:
    """Return {'g','e','s'} from the Bravyi-Fattal-Gottesman formulas."""
    if len(F) != 3 * t:
        raise ValueError("requires n == 3*t")
    C, Cperp, total = graph_code(F, n)
    L = list(C) + [v << total for v in Cperp]
    parties = party_coordinates(n, t)
    Lh = [trivial_subspace(L, parties[p], total) for p in range(3)]
    dim_sum = rank_bits(Lh[0] + Lh[1] + Lh[2], 2 * total)
    g = len(L) - dim_sum
    all_coords = set(range(total))
    svec = []
    for p in range(3):
        S = parties[p]
        T = all_coords - S
        svec.append(projection_dim(C, S) + projection_dim(C, T) - n)
    svec = tuple(svec)
    e = []
    for i, j, k in [(0, 1, 2), (1, 2, 0), (0, 2, 1)]:
        num = svec[i] + svec[j] - svec[k] - g
        if num % 2:
            raise ValueError("non-integral e")
        e.append(num // 2)
    return {"g": g, "e": tuple(e), "s": svec}


# ---------------------------------------------------------------------------
# Rank bounds and explicit constructions for normal-form tensors
# ---------------------------------------------------------------------------

def normal_form_rank_bounds(g: int, e: Sequence[int], s: Sequence[int]) -> Dict[str, object]:
    """Rank bounds for a tripartite stabilizer normal form.

    For e=(k,k,k), the normal form is locally diag_{2^g} tensor M_2^{tensor k},
    the multiplication tensor of M_{2^k}(C)^{direct sum 2^g}.  Alder-Strassen
    gives lower 2^g(2*4^k - 1); explicit per-block Strassen gives upper
    2^g * 7^k.  For k=0,1 these coincide (exact rank).  For unequal e, use
    lane-10 interval bounds (flattening lower, product upper) and mark exact
    rank unknown.
    """
    e = tuple(e)
    s = tuple(s)
    max_s = max(s)
    kmin = min(e)
    lane_upper_bits = g + sum(e) - 3 * kmin + kmin * log2(7.0)
    if e[0] == e[1] == e[2]:
        k = e[0]
        lower_int = alder_strassen_direct_sum_rank_lower_bound(g, k)
        upper_int = (2 ** g) * (7 ** k)
        lower_bits = max(float(max_s), log2(lower_int))
        upper_bits = min(lane_upper_bits, log2(upper_int))
        exact = lower_int == upper_int
        return {
            "uniform_e": True,
            "k": k,
            "exact_rank": lower_int if exact else None,
            "rank_lower_bound": lower_int,
            "rank_upper_bound": upper_int,
            "lower_bits": lower_bits,
            "upper_bits": upper_bits,
            "lower_bound_source": "max(flattening, Alder-Strassen)",
            "upper_bound_source": "explicit 2^g copies x 7^k Strassen",
        }
    return {
        "uniform_e": False,
        "k": None,
        "exact_rank": None,
        "rank_lower_bound": None,
        "rank_upper_bound": None,
        "lower_bits": float(max_s),
        "upper_bits": lane_upper_bits,
        "lower_bound_source": "flattening max(s) only (no exact normal-form algebra)",
        "upper_bound_source": "lane-10 product bound",
    }


def normal_form_tensor_g1(g: int) -> Dict[Tuple, Fraction]:
    """Tensor diag_{2^g} tensor M_2 on local basis (q, party indices)."""
    T: Dict[Tuple, Fraction] = {}
    for q in range(2 ** g):
        for i in range(2):
            for j in range(2):
                for k in range(2):
                    key = ((q, i, j), (q, j, k), (q, k, i))
                    T[key] = Fraction(1)
    return T


def normal_form_g1_rank_terms(g: int):
    """Explicit (7*2^g)-term decomposition of diag_{2^g} tensor M_2."""
    terms = []
    for q in range(2 ** g):
        for alpha, beta, gamma in strassen_rank7_terms():
            av = {(q, i, j): Fraction(c) for (i, j), c in alpha.items()}
            bv = {(q, j, k): Fraction(c) for (j, k), c in beta.items()}
            cv = {(q, k, i): Fraction(c) for (k, i), c in gamma.items()}
            terms.append((av, bv, cv))
    return terms


# ---------------------------------------------------------------------------
# Graph tensor and exact party-cut spectra
# ---------------------------------------------------------------------------

def graph_tensor_from_matrix(F: Sequence[int], n: int, t: int) -> Dict[Tuple, Fraction]:
    T: Dict[Tuple, Fraction] = {}
    for x in product((0, 1), repeat=n):
        y = apply_matrix_to_vector(F, x)
        key = tuple(
            tuple((x[i], y[i]) for i in range(p * t, (p + 1) * t))
            for p in range(3)
        )
        T[key] = T.get(key, Fraction(0)) + 1
    return T


def exact_party_cut_spectrum(T: Dict[Tuple, Fraction], party: int, n_input_bits: int) -> Dict[str, object]:
    """Exact flattening rank and flat-spectrum check for a graph tensor.

    Normalizes by 2^{-n_input_bits/2}; unnormalized T has total norm^2 =
    2^{n_input_bits}.  If rank=r and the unnormalized Gram matrix satisfies
    G^2 = lambda G with lambda = trace(G)/r, the nonzero squared singular
    values are all lambda / 2^{n_input_bits} (flat spectrum).
    """
    rows = flattening_rows(T, party)
    keys = sorted(rows.keys(), key=repr)
    cols = sorted({c for r in rows.values() for c in r.keys()}, key=repr)
    cidx = {c: i for i, c in enumerate(cols)}
    G = [[Fraction(0)] * len(keys) for _ in keys]
    for i, a in enumerate(keys):
        ra = rows[a]
        for j, b in enumerate(keys):
            rb = rows[b]
            small, big = (ra, rb) if len(ra) <= len(rb) else (rb, ra)
            G[i][j] = sum(v * big.get(c, Fraction(0)) for c, v in small.items())
    M = [[rows[k].get(c, Fraction(0)) for c in cols] for k in keys]
    r = rank_q(M)
    trace = sum(G[i][i] for i in range(len(keys)))
    if r == 0:
        return {"rank": 0, "flat": True, "normalized_squared_value": None}
    lam = trace / r
    # check G^2 == lambda G exactly
    n = len(keys)
    flat = True
    for i in range(n):
        for j in range(n):
            s = sum(G[i][k] * G[k][j] for k in range(n))
            if s != lam * G[i][j]:
                flat = False
                break
        if not flat:
            break
    return {
        "rank": r,
        "log2_rank": r.bit_length() - 1 if (r & (r - 1)) == 0 else None,
        "flat": flat,
        "unnormalized_gram_eigenvalue": lam,
        "normalized_squared_value": lam / (2 ** n_input_bits) if flat else None,
    }


# ---------------------------------------------------------------------------
# Dihedral frame and arbitrary output-partition optimization
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def dihedral_frame_table(rule: int, n: int = 9, t: int = 3) -> Tuple[Dict, ...]:
    F = linear_rule_matrix(rule, n, t)
    rows = []
    for r in (0, 1):
        for s in range(n):
            Fs = frame_matrix(F, r, s)
            prof = normal_form_counts(Fs, n, t)
            bounds = normal_form_rank_bounds(prof["g"], prof["e"], prof["s"])
            rows.append({
                "r": r,
                "s": s,
                "g": prof["g"],
                "e": prof["e"],
                "s": prof["s"],
                "bounds": bounds,
                "costs": frame_costs(r, s, n, t),
            })
    return tuple(rows)


def _assign_rows(F: Sequence[int], assign) -> List[int]:
    rows = []
    for p in range(3):
        for old_index in assign[p]:
            rows.append(F[old_index])
    return rows


@lru_cache(maxsize=None)
def output_partition_profile_table(rule: int, n: int = 9, t: int = 3) -> Dict[Tuple, Dict]:
    """All assignments of the n output bits to three labeled blocks of size t.

    Within-party order is irrelevant for normal-form counts, so there are
    n!/(t!)^3 = 1680 assignments for n=9,t=3 (includes dihedral frames).
    """
    if n != 3 * t:
        raise ValueError("requires n == 3*t")
    F = linear_rule_matrix(rule, n, t)
    indices = list(range(n))
    uniq: Dict[Tuple, Dict] = {}
    for A in combinations(indices, t):
        rem = [i for i in indices if i not in A]
        for B in combinations(rem, t):
            C = tuple(i for i in rem if i not in B)
            assign = (A, B, C)
            Fp = _assign_rows(F, assign)
            prof = normal_form_counts(Fp, n, t)
            bounds = normal_form_rank_bounds(prof["g"], prof["e"], prof["s"])
            key = (prof["g"], prof["e"], prof["s"])
            rec = uniq.get(key)
            if rec is None:
                rec = {
                    "g": prof["g"],
                    "e": prof["e"],
                    "s": prof["s"],
                    "bounds": bounds,
                    "count": 0,
                    "examples": [],
                }
                uniq[key] = rec
            rec["count"] += 1
            if len(rec["examples"]) < 2:
                rec["examples"].append(assign)
    return uniq


def min_profile_by_upper(table: Dict[Tuple, Dict]):
    return min(table.values(), key=lambda r: (r["bounds"]["upper_bits"], -r["bounds"]["lower_bits"]))


# ---------------------------------------------------------------------------
# Explicit restrictions of the Rule-90 frame(0,4) normal form
# ---------------------------------------------------------------------------

def normal_form_g1_restrictions():
    """Verify diag_4 tensor M_2 restricts to M_2 and to diag_8 (3 GHZ bits)."""
    T = normal_form_tensor_g1(2)
    # Restrict to M_2 by fixing q=0 at every party.
    maps = []
    for party in range(3):
        m = {}
        for (q, a, b) in {k[party] for k in T}:
            if q == 0:
                m[(q, a, b)] = {(a, b): Fraction(1)}
        maps.append(m)
    out = apply_local_maps_to_tensor(T, maps)
    mm2 = {((i, j), (j, k), (k, i)): Fraction(1)
           for i in range(2) for j in range(2) for k in range(2)}
    restriction_to_M2 = out == mm2
    # Restrict to diag_8 using a coordinate projection M_2 -> GHZ (one GHZ bit)
    # found by the round-1 coordinate-projection search:
    # keep A in {(0,0),(0,1)}, B in {(0,0),(1,1)}, C in {(0,0),(1,0)}.
    # Support entries are ((0,0),(0,0),(0,0)) and ((0,1),(1,1),(1,0)).
    ghz_subsets = [{(0, 0), (0, 1)}, {(0, 0), (1, 1)}, {(0, 0), (1, 0)}]
    re_at_A = {(0, 0): 0, (0, 1): 1}
    re_at_B = {(0, 0): 0, (1, 1): 1}
    re_at_C = {(0, 0): 0, (1, 0): 1}
    ghz_out = {}
    for i in range(2):
        for j in range(2):
            for k in range(2):
                if ((i, j) in ghz_subsets[0] and (j, k) in ghz_subsets[1]
                        and (k, i) in ghz_subsets[2]):
                    ghz_out[((i, j), (j, k), (k, i))] = Fraction(1)
    ghz_canonical = {
        (re_at_A[a], re_at_B[b], re_at_C[c]): v for (a, b, c), v in ghz_out.items()
    }
    ghz_ok = ghz_canonical == {(0, 0, 0): Fraction(1), (1, 1, 1): Fraction(1)}
    # Lift this projection to diag_4 tensor M_2 -> diag_8 (basis (q,h)).
    maps8 = []
    for party, (re_map, subsets) in enumerate(
        [(re_at_A, ghz_subsets[0]), (re_at_B, ghz_subsets[1]), (re_at_C, ghz_subsets[2])]
    ):
        m = {}
        for (q, a, b) in {k[party] for k in T}:
            local = (a, b)
            if local in subsets:
                m[(q, a, b)] = {(q, re_map[local]): Fraction(1)}
        maps8.append(m)
    out8 = apply_local_maps_to_tensor(T, maps8)
    expected8 = {((q, h), (q, h), (q, h)): Fraction(1)
                 for q in range(4) for h in range(2)}
    restriction_to_diag8 = out8 == expected8
    return {
        "restriction_to_M2_verified": restriction_to_M2,
        "M2_to_GHZ_projection_verified": ghz_ok,
        "restriction_to_diag8_verified": restriction_to_diag8,
        "note": (
            "Both restrictions are weaker lower bounds (log2 7~2.807 and 3 bits) "
            "than the exact rank log2 28~4.807 of diag_4 tensor M_2."
        ),
    }


def apply_local_maps_to_tensor(T, maps):
    from .tensors import apply_local_maps
    return apply_local_maps(T, maps)


# ---------------------------------------------------------------------------
# Witness summary
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def nine_witness_summary() -> Dict[str, object]:
    n, t = 9, 3
    F90 = linear_rule_matrix(90, n, t)
    F102 = linear_rule_matrix(102, n, t)
    # Matrix construction verification against direct evolution on every basis vector.
    for rule, F in ((90, F90), (102, F102)):
        for j in range(n):
            x = [0] * n
            x[j] = 1
            assert apply_matrix_to_vector(F, x) == evolve_rule_bits(x, rule, t)

    lab90 = normal_form_counts(F90, n, t)
    lab102 = normal_form_counts(F102, n, t)
    frame90 = normal_form_counts(frame_matrix(F90, 0, 4), n, t)
    frame102 = normal_form_counts(frame_matrix(F102, 1, 1), n, t)

    # Exact cuts from graph-tensor flattenings.
    cut_frame90 = {
        str(p): exact_party_cut_spectrum(graph_tensor_from_matrix(frame_matrix(F90, 0, 4), n, t), p, n)
        for p in range(3)
    }
    cut_lab90 = {
        str(p): exact_party_cut_spectrum(graph_tensor_from_matrix(F90, n, t), p, n)
        for p in range(3)
    }
    cut_lab102 = {
        str(p): exact_party_cut_spectrum(graph_tensor_from_matrix(F102, n, t), p, n)
        for p in range(3)
    }

    # Dihedral optimization.
    d90 = dihedral_frame_table(90, n, t)
    d102 = dihedral_frame_table(102, n, t)
    min90 = min(d90, key=lambda r: (r["bounds"]["upper_bits"], -r["bounds"]["lower_bits"]))
    min102 = min(d102, key=lambda r: (r["bounds"]["upper_bits"], -r["bounds"]["lower_bits"]))
    all_d90_upper_ok = all(
        r["bounds"]["upper_bits"] >= min90["bounds"]["upper_bits"] - 1e-12 for r in d90
    )
    all_d102_lower_ok = all(
        r["bounds"]["lower_bits"] >= min102["bounds"]["lower_bits"] - 1e-12 for r in d102
    )

    # Arbitrary output bit partitions.
    p90 = output_partition_profile_table(90, n, t)
    p102 = output_partition_profile_table(102, n, t)
    minp90 = min_profile_by_upper(p90)
    minp102 = min_profile_by_upper(p102)
    others90_lower = min(
        rec["bounds"]["lower_bits"] for key, rec in p90.items()
        if (rec["g"], rec["e"], rec["s"]) != (minp90["g"], minp90["e"], minp90["s"])
    )
    others102_lower = min(
        rec["bounds"]["lower_bits"] for key, rec in p102.items()
        if (rec["g"], rec["e"], rec["s"]) != (minp102["g"], minp102["e"], minp102["s"])
    )

    # Price calculations from counts (exact rationals).
    def prices(g, e):
        e_total = sum(e)
        s_sum = 2 * e_total + 3 * g
        euclid_unit_arm = 2 * e_total + 3 * g
        tripod = Fraction(2 * e_total) + Fraction(8, 3) * g
        return {
            "s_sum": s_sum,
            "euclidean_unit_arm": Fraction(euclid_unit_arm),
            "euclidean_normalized": Fraction(euclid_unit_arm, 3),
            "tripod_price": tripod,
            "tripod_normalized": tripod * Fraction(3, 8),
        }

    # Explicit rank decomposition verification.
    r28_terms = normal_form_g1_rank_terms(2)
    r56_terms = normal_form_g1_rank_terms(3)
    decomp28_ok = reconstruct_rank_terms(r28_terms) == normal_form_tensor_g1(2)
    decomp56_ok = reconstruct_rank_terms(r56_terms) == normal_form_tensor_g1(3)
    restrictions = normal_form_g1_restrictions()

    # Exact rank lower bounds via Alder-Strassen.
    rank_lab90 = 2 ** lab90["g"] * 7 ** 0  # g=6,e=0 -> diag_64
    rank_lab102_lb = alder_strassen_rank_lower_bound(2 ** t)
    rank_lab102_ub = 7 ** t
    rank_frame90 = min90["bounds"]["rank_lower_bound"]
    rank_102_dihedral = min102["bounds"]["rank_lower_bound"]
    rank_102_perm = minp102["bounds"]["rank_lower_bound"]

    return {
        "lab_profiles": {"rule90": lab90, "rule102": lab102},
        "frame_profiles": {"rule90_0_4": frame90, "rule102_1_1": frame102},
        "direct_cut_spectra": {
            "frame90_0_4": cut_frame90,
            "lab90": cut_lab90,
            "lab102": cut_lab102,
            "note": "party cut rank 16 for frame90(0,4) means log2 rank = 4, not rank 4",
        },
        "dependency_components": {
            "lab90": dependency_components(F90, n),
            "lab102": dependency_components(F102, n),
            "frame90_0_4": dependency_components(frame_matrix(F90, 0, 4), n),
        },
        "frame_costs": {
            "rule90_0_4": frame_costs(0, 4, n, t),
            "rule102_1_1": frame_costs(1, 1, n, t),
        },
        "dihedral": {
            "rule90_min": min90,
            "rule102_min": min102,
            "rule90_all_other_upper_at_least": all_d90_upper_ok,
            "rule102_all_other_lower_at_least": all_d102_lower_ok,
            "exact_gap_bits": log2(rank_102_dihedral / rank_frame90),
            "exact_gap_formula": "log2(64/28)=log2(16/7)",
        },
        "arbitrary_output_permutations": {
            "num_assignments": 1680,
            "rule90_min": minp90,
            "rule102_min": minp102,
            "rule90_other_min_lower_bits": others90_lower,
            "rule102_other_min_lower_bits": others102_lower,
            "exact_gap_bits": log2(rank_102_perm / rank_frame90),
            "exact_gap_formula": "log2(56/28)=1",
        },
        "fixed_lab": {
            "rule90_exact_rank": rank_lab90,
            "rule90_log2_rank": log2(rank_lab90),
            "rule102_rank_lower_bound": rank_lab102_lb,
            "rule102_rank_upper_bound": rank_lab102_ub,
            "rule102_log2_rank_interval": [log2(rank_lab102_lb), log2(rank_lab102_ub)],
            "certified_gap_lower_bits": log2(rank_lab102_lb) - log2(rank_lab90),
        },
        "explicit_constructions": {
            "diag4_M2_rank28_terms_verified": decomp28_ok,
            "diag4_M2_term_count": len(r28_terms),
            "diag8_M2_rank56_terms_verified": decomp56_ok,
            "diag8_M2_term_count": len(r56_terms),
            "restrictions": restrictions,
        },
        "prices": {
            "rule90_frame0_4": prices(frame90["g"], frame90["e"]),
            "rule102_frame1_1": prices(frame102["g"], frame102["e"]),
            "lab90": prices(lab90["g"], lab90["e"]),
            "lab102": prices(lab102["g"], lab102["e"]),
            "rule102_perm_min": prices(minp102["g"], minp102["e"]),
        },
        "rank_correction_lemmas": {
            "alder_strassen_M2": alder_strassen_rank_lower_bound(2),
            "alder_strassen_M4": alder_strassen_rank_lower_bound(4),
            "alder_strassen_M8": alder_strassen_rank_lower_bound(8),
            "alder_strassen_direct_sum_g2_k1": alder_strassen_direct_sum_rank_lower_bound(2, 1),
            "alder_strassen_direct_sum_g3_k1": alder_strassen_direct_sum_rank_lower_bound(3, 1),
        },
    }
