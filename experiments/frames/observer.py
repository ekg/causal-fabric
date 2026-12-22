"""Observer-access comparisons: static party grouping versus separate access
to past (input) and future (output) boundary registers.

Party order for the six-party temporal-boundary profile:
    0 = A_in, 1 = A_out, 2 = B_in, 3 = B_out, 4 = C_in, 5 = C_out
where each register holds t bits.  Entropy exponents are log2 flattening
ranks over the boundary cut; for a graph tensor they equal the GF(2)
dimension formula dim proj_S C + dim proj_{S^c} C - dim C.
"""

from itertools import permutations

from experiments.frames.gf2 import rank_bits
from experiments.frames.stabilizer import graph_code


def past_future_entropy(F):
    """log2 Schmidt rank across all-past | all-future = rank(F) over GF(2)."""
    n = len(F)
    return rank_bits([row for row in F], n)


def _dim_proj(C, coords):
    rows = []
    for v in C:
        w = 0
        for idx, bit in enumerate(coords):
            if (v >> bit) & 1:
                w |= 1 << idx
        rows.append(w)
    return rank_bits(rows, len(coords))


def temporal_boundary_profile(F, t):
    """Cut entropy exponents for all 62 nontrivial subsets of the 6 registers."""
    n = 3 * t
    if len(F) != n:
        raise ValueError("requires len(F) == 3*t")
    C, _Cperp, total = graph_code(F, n)
    parties = []
    for p in range(3):
        a = p * t
        b = a + t
        parties.append(list(range(a, b)))          # input block p
        parties.append(list(range(n + a, n + b)))  # output block p
    out = {}
    for mask in range(1, 1 << 6):
        if mask == (1 << 6) - 1:
            continue
        S = []
        for i in range(6):
            if (mask >> i) & 1:
                S.extend(parties[i])
        T = [q for q in range(total) if q not in set(S)]
        out[mask] = _dim_proj(C, S) + _dim_proj(C, T) - n
    return out


def profile_entropy_multiset(profile):
    counts = {}
    for val in profile.values():
        counts[val] = counts.get(val, 0) + 1
    return tuple(sorted(counts.items()))


def profiles_permutation_equivalent(p1, p2):
    """True if a permutation of the 6 labeled boundary registers maps p1 to p2."""
    for perm in permutations(range(6)):
        ok = True
        for mask in range(1, 63):
            nm = 0
            for i in range(6):
                if (mask >> i) & 1:
                    nm |= 1 << perm[i]
            if p1[mask] != p2.get(nm):
                ok = False
                break
        if ok:
            return True, perm
    return False, None
