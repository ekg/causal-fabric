"""Exact tensors on qubit ports over GF(2), cut ranks, and CP-rank tables.

Representation
--------------
A tensor on ``n_legs`` labeled qubit ports has local dimension 2 per port and
``2**n_legs`` basis entries indexed by an integer whose bit ``i`` is the value
of port ``i``.  Over GF(2) the whole tensor is packed into a single Python
integer bitmask: bit ``state`` is its amplitude at basis state ``state``.

All ranks over GF(2) are exact row ranks of packed bit vectors.  A CP rank over
GF(2) is the minimum number of nonzero product tensors whose XOR equals the
tensor; duplicates cancel, so minimum length equals minimum number of distinct
terms.  Exact GF(2) CP ranks are finite-field facts and are not claimed to equal
ranks over Q or C (see ``examples.py`` for exact rational comparisons).
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product


# ---------------------------------------------------------------------------
# Packed GF(2) linear algebra
# ---------------------------------------------------------------------------

def gf2_rank_int_rows(rows):
    """Rank over GF(2) of integer bit-vector rows."""
    pivots = {}
    rank = 0
    for x in rows:
        while x:
            p = x.bit_length() - 1
            b = pivots.get(p)
            if b is None:
                pivots[p] = x
                rank += 1
                break
            x ^= b
    return rank


def support_indices(mask, n_legs):
    """Sorted basis states in the support of a packed GF(2) tensor."""
    out = []
    m = int(mask)
    while m:
        lsb = m & -m
        out.append(lsb.bit_length() - 1)
        m ^= lsb
    return out


def tensor_from_support(indices):
    """Packed GF(2) tensor with amplitude 1 on each basis-state index."""
    mask = 0
    for state in indices:
        mask |= 1 << state
    return mask


def local_gl2_matrices():
    """The six invertible 2x2 matrices over GF(2) as ((m00,m01),(m10,m11))."""
    out = []
    for a, b, c, d in product((0, 1), repeat=4):
        if (a * d - b * c) % 2 == 1:
            out.append(((a, b), (c, d)))
    return tuple(out)


def apply_local_gl2(mask, leg, matrix, n_legs):
    """Apply one invertible 2x2 local map over GF(2) to ``leg``.

    ``matrix`` has rows indexed by the new local basis and columns by the old
    local basis.  The action is T' = (M otimes I) T over GF(2).
    """
    bit = 1 << leg
    out = 0
    for state in support_indices(mask, n_legs):
        old_bit = 1 if (state & bit) else 0
        base = state & ~bit
        for new_bit in (0, 1):
            if matrix[new_bit][old_bit] & 1:
                out ^= 1 << (base | (new_bit << leg))
    return out


def port_permute_mask(mask, perm, n_legs):
    """Permute tensor legs: new port ``i`` carries old port ``perm[i]``."""
    out = 0
    for state in support_indices(mask, n_legs):
        new_state = 0
        for i in range(n_legs):
            if (state >> perm[i]) & 1:
                new_state |= 1 << i
        out |= 1 << new_state
    return out


# ---------------------------------------------------------------------------
# Flattening ranks and cut functions
# ---------------------------------------------------------------------------

def _compress_bits(state, indices):
    out = 0
    for pos, idx in enumerate(indices):
        if (state >> idx) & 1:
            out |= 1 << pos
    return out


def flattening_rank_gf2(mask, n_legs, left_mask):
    """Exact GF(2) rank of the flattening across ``left_mask | complement``.

    Rows are indexed by assignments to the left ports and columns by
    assignments to the right ports.
    """
    full = (1 << n_legs) - 1
    left = [i for i in range(n_legs) if (left_mask >> i) & 1]
    right = [i for i in range(n_legs) if ((full ^ left_mask) >> i) & 1]
    rows = [0] * (1 << len(left))
    for state in support_indices(mask, n_legs):
        li = _compress_bits(state, left)
        ri = _compress_bits(state, right)
        rows[li] |= 1 << ri
    return gf2_rank_int_rows(rows)


def canonical_bipartitions(n_legs):
    """Nonempty proper subsets containing port 0, as masks (one per cut)."""
    out = []
    full = (1 << n_legs) - 1
    for sub in range(1, full):
        if sub & 1:
            out.append(sub)
    return out


def cut_vector_gf2(mask, n_legs):
    """Flattening ranks for the canonical bipartitions (leg 0 always left)."""
    return tuple(
        flattening_rank_gf2(mask, n_legs, left)
        for left in canonical_bipartitions(n_legs)
    )


def full_cut_function_gf2(mask, n_legs):
    """Dictionary ``{left_mask: flattening rank}`` for all nonempty proper masks."""
    full = (1 << n_legs) - 1
    out = {}
    for left in range(1, full):
        out[left] = flattening_rank_gf2(mask, n_legs, left)
    return out


def sorted_cut_signature(cut_vector):
    return tuple(sorted(cut_vector, reverse=True))


# ---------------------------------------------------------------------------
# Exact CP-rank tables over GF(2)
# ---------------------------------------------------------------------------

_LOCAL_NONZERO_FUNCS_1QUBIT = ((0, 1), (1, 0), (1, 1))


@lru_cache(maxsize=None)
def rank1_terms_qubits(n_legs):
    """All nonzero product tensors on ``n_legs`` qubit ports over GF(2)."""
    local = _LOCAL_NONZERO_FUNCS_1QUBIT
    terms = set()
    for funcs in product(local, repeat=n_legs):
        mask = 0
        for state in range(1 << n_legs):
            val = 1
            for leg in range(n_legs):
                val &= funcs[leg][(state >> leg) & 1]
            if val:
                mask |= 1 << state
        if mask:
            terms.add(mask)
    return tuple(sorted(terms))


@lru_cache(maxsize=None)
def rank1_terms_merged_pair(n_legs, pair):
    """Rank-1 product tensors when parties are one merged pair plus singletons.

    ``pair`` is a sorted tuple ``(i, j)``; the merged party is the tensor
    product of ports ``i`` and ``j`` (local dimension 4) and every other port
    stays a singleton party (local dimension 2).  The tensor is still indexed
    by basis states of the original ``n_legs`` qubits.
    """
    i, j = pair
    others = [q for q in range(n_legs) if q not in pair]
    local_pair = [tuple((v >> b) & 1 for b in range(4)) for v in range(1, 16)]
    local_1q = _LOCAL_NONZERO_FUNCS_1QUBIT
    terms = set()
    for funcs in product(local_pair, *([local_1q] * len(others))):
        pair_func = funcs[0]
        other_funcs = funcs[1:]
        mask = 0
        for state in range(1 << n_legs):
            pair_index = (((state >> i) & 1) << 1) | ((state >> j) & 1)
            val = pair_func[pair_index]
            for pos, leg in enumerate(others):
                val &= other_funcs[pos][(state >> leg) & 1]
            if val:
                mask |= 1 << state
        if mask:
            terms.add(mask)
    return tuple(sorted(terms))


@lru_cache(maxsize=None)
def exact_rank_table(n_legs, pair=None):
    """Table of exact GF(2) CP ranks for every tensor on ``n_legs`` qubits.

    If ``pair`` is given, rank is measured after merging the two ports in
    ``pair`` into one party (3-party rank on a 2x2x2x2 tensor).  Returns a
    ``bytes`` object of length ``2**(2**n_legs)`` indexed by packed tensor
    bitmask with value 255 for tensors not reached (should not occur for the
    listed small formats: all values are reached).
    """
    if n_legs == 3:
        n_states = 1 << n_legs
    elif n_legs == 4:
        n_states = 1 << n_legs
    else:
        raise ValueError("exact_rank_table supports n_legs in {3, 4}")
    terms = (
        rank1_terms_qubits(n_legs)
        if pair is None
        else rank1_terms_merged_pair(n_legs, tuple(pair))
    )
    size = 1 << n_states
    ranks = bytearray([255]) * size
    ranks[0] = 0
    frontier = [0]
    r = 0
    remaining = size - 1
    while remaining:
        r += 1
        nxt = []
        for x in frontier:
            for term in terms:
                y = x ^ term
                if ranks[y] == 255:
                    ranks[y] = r
                    nxt.append(y)
        if not nxt:
            raise AssertionError("rank table did not reach every tensor")
        remaining -= len(nxt)
        frontier = nxt
    return bytes(ranks)


def exact_cp_rank_gf2(mask, n_legs=4, pair=None):
    return exact_rank_table(n_legs, None if pair is None else tuple(pair))[mask]


def pair_cut_rank_gf2(mask, i, j):
    """Cut rank across the pair ``{i,j}`` versus the remaining two qubits."""
    n_legs = 4
    others = [q for q in range(n_legs) if q not in (i, j)]
    rows = [0] * 4
    for state in support_indices(mask, n_legs):
        pair_val = (((state >> i) & 1) << 1) | ((state >> j) & 1)
        rest_val = (((state >> others[0]) & 1) << 1) | ((state >> others[1]) & 1)
        rows[pair_val] |= 1 << rest_val
    return gf2_rank_int_rows(rows)
