"""Exact aligned block CA constructions and finite conjugacy checks.

A ``b``-bit block CA has alphabet ``Q = {0,1}^b`` (alpha = 2^b) and local
block rule ``G(L, C, R) -> Q`` on a periodic ring of ``M`` blocks (bit row
width ``N = b*M``).  ``target`` bit index ``i`` lives in block ``i // b`` at
intra-block offset ``i % b``.

The two exact nonlinear families implemented here are

1. centre-bijection block CA: ``G(L, C, R) = phi(C)`` for a permutation
   ``phi`` of ``Q``.  Prediction at time ``T`` is ``phi^T`` applied to the
   initial block, i.e. exact O(1) block queries plus O(log T) permutation
   compositions (or table cycles).
2. additive-equivalent nonlinear block CA: choose a nonlinear block bijection
   ``phi`` and define ``G(L,C,R) = phi^{-1}(phi(L) XOR phi(R))``.  In
   ``y = phi(x)`` coordinates this is the additive block rule
   ``y'_k = y_{k-1} XOR y_{k+1}`` over GF(2)^b.  Bit-level prediction uses
   the block additive offset formula and transforms each queried block by
   ``phi`` / ``phi^{-1}``.  This is a nonlinear bit-level rule by construction
   (verified via ANF degree in checks.py).

For pair blocks (b=2) every permutation of {0,1}^2 is affine over GF(2)^2
(AGL(2,2) = S4), so a genuinely nonlinear block encoding needs b >= 3.
"""

from __future__ import annotations

from itertools import permutations, product
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from .slp import SLP


class BlockCA:
    """Aligned block CA on ``M`` blocks of ``b`` bits each."""

    def __init__(
        self,
        b: int,
        m_blocks: int,
        local_rule: Callable[[int, int, int], int],
    ) -> None:
        if b < 1 or m_blocks < 1:
            raise ValueError("b and m_blocks must be positive")
        self.b = b
        self.m_blocks = m_blocks
        self.alphabet = 1 << b
        self.local_rule = local_rule

    @property
    def bit_width(self) -> int:
        return self.b * self.m_blocks

    def step_blocks(self, blocks: Sequence[int]) -> Tuple[int, ...]:
        m = self.m_blocks
        if len(blocks) != m:
            raise ValueError("block count mismatch")
        return tuple(
            self.local_rule(
                blocks[(k - 1) % m], blocks[k], blocks[(k + 1) % m]
            )
            for k in range(m)
        )

    def evolve_blocks(
        self, blocks: Sequence[int], time: int, max_time: int = 1000
    ) -> Tuple[int, ...]:
        if time < 0:
            raise ValueError("negative time")
        if time > max_time:
            raise ValueError("explicit block evolution capped")
        cur = tuple(blocks)
        for _ in range(time):
            cur = self.step_blocks(cur)
        return cur


def row_to_blocks(row: Sequence[int], b: int) -> Tuple[int, ...]:
    if len(row) % b != 0:
        raise ValueError("row length must be divisible by block size")
    blocks = []
    for k in range(0, len(row), b):
        val = 0
        for j in range(b):
            val |= (int(row[k + j]) & 1) << j
        blocks.append(val)
    return tuple(blocks)


def blocks_to_row(blocks: Sequence[int], b: int) -> Tuple[int, ...]:
    out: List[int] = []
    for val in blocks:
        for j in range(b):
            out.append((val >> j) & 1)
    return tuple(out)


def perm_affine_status(phi: Sequence[int], b: int) -> Dict[str, object]:
    """Exact check whether permutation phi of {0,1}^b is affine over GF(2)."""
    size = 1 << b
    if sorted(phi) != list(range(size)):
        raise ValueError("phi is not a permutation")
    a0 = phi[0]
    linear = [phi[x] ^ a0 for x in range(size)]
    is_linear = all(
        linear[x ^ y] == (linear[x] ^ linear[y])
        for x in range(size)
        for y in range(size)
    )
    return {
        "b": b,
        "affine": is_linear,
        "a0": a0,
        "linear_map": tuple(linear),
    }


def all_pair_bijections_affine_check() -> Dict[str, object]:
    perms = list(permutations(range(4)))
    affine = [p for p in perms if perm_affine_status(p, 2)["affine"]]
    return {
        "b": 2,
        "num_permutations": len(perms),
        "num_affine": len(affine),
        "all_affine": len(affine) == len(perms),
    }


def anf_degree(truth: Sequence[int], n_vars: int) -> Tuple[int, int]:
    """Exact ANF via Mobius transform; returns (max_degree, num_terms)."""
    n = 1 << n_vars
    if len(truth) != n:
        raise ValueError("truth table size mismatch")
    coeff = [int(v) & 1 for v in truth]
    for i in range(n_vars):
        for mask in range(n):
            if mask & (1 << i):
                coeff[mask] ^= coeff[mask ^ (1 << i)]
    max_deg = 0
    terms = 0
    for mask, val in enumerate(coeff):
        if val:
            terms += 1
            deg = mask.bit_count()
            if deg > max_deg:
                max_deg = deg
    return max_deg, terms


def block_local_bit_truth_tables(
    b: int, local_rule: Callable[[int, int, int], int]
) -> List[Tuple[int, ...]]:
    """Truth tables (over 3b input bits) for each of the b output bits."""
    size = 1 << b
    n_vars = 3 * b
    tables: List[List[int]] = [[0] * (1 << n_vars) for _ in range(b)]
    for x in range(1 << n_vars):
        # bits are laid out L (b bits), C (b bits), R (b bits) from LSB.
        L = x & (size - 1)
        C = (x >> b) & (size - 1)
        R = (x >> (2 * b)) & (size - 1)
        out = local_rule(L, C, R)
        for j in range(b):
            tables[j][x] = (out >> j) & 1
    return [tuple(t) for t in tables]


def block_rule_anf_summary(
    b: int, local_rule: Callable[[int, int, int], int]
) -> Dict[str, object]:
    tables = block_local_bit_truth_tables(b, local_rule)
    degrees = []
    terms = []
    n_vars = 3 * b
    for t in tables:
        deg, num = anf_degree(t, n_vars)
        degrees.append(deg)
        terms.append(num)
    return {
        "b": b,
        "n_vars": n_vars,
        "max_anf_degree": max(degrees),
        "degrees_by_output_bit": tuple(degrees),
        "terms_by_output_bit": tuple(terms),
        "nonlinear": max(degrees) >= 2,
    }


# ---------------------------------------------------------------------------
# Permutation power and block query adapters
# ---------------------------------------------------------------------------


def perm_compose(p: Sequence[int], q: Sequence[int]) -> Tuple[int, ...]:
    """Composition p after q: x -> p[q[x]]."""
    return tuple(p[q[x]] for x in range(len(p)))


def perm_power(phi: Sequence[int], exponent: int) -> Tuple[int, ...]:
    if exponent < 0:
        raise ValueError("negative exponent")
    size = len(phi)
    result = tuple(range(size))
    base = tuple(phi)
    n = exponent
    while n > 0:
        if n & 1:
            result = perm_compose(base, result)
        n >>= 1
        if n:
            base = perm_compose(base, base)
    return result


def perm_inverse(phi: Sequence[int]) -> Tuple[int, ...]:
    inv = [0] * len(phi)
    for x, y in enumerate(phi):
        inv[y] = x
    return tuple(inv)


def get_initial_block(slp: SLP, b: int, block_index: int) -> Tuple[int, int]:
    """Return ``(block_value, slp_visits)`` using b point queries."""
    n = slp.length
    if n % b != 0:
        raise ValueError("SLP length must be divisible by block size")
    m = n // b
    k = block_index % m
    val = 0
    visits = 0
    for j in range(b):
        bit, v = slp.point(b * k + j)
        val |= bit << j
        visits += v
    return val, visits


def center_bijection_block_query(
    slp: SLP, b: int, phi: Sequence[int], target: int, time: int
) -> Dict[str, object]:
    """Exact query for G(L,C,R)=phi(C)."""
    n = slp.length
    if n % b != 0:
        raise ValueError("SLP length must be divisible by block size")
    if time < 0:
        raise ValueError("negative time")
    m = n // b
    if not (0 <= target < n):
        raise IndexError(target)
    k = target // b
    offset = target % b
    block_val, visits = get_initial_block(slp, b, k)
    phi_t = perm_power(phi, time)
    out_block = phi_t[block_val]
    return {
        "bit": (out_block >> offset) & 1,
        "initial_block": block_val,
        "output_block": out_block,
        "slp_visits": visits,
        "block_queries": 1,
        "bit_queries": b,
        "target_block": k,
    }


def irreducible_submasks(time: int) -> List[int]:
    """All submasks a of bitmask ``time`` (a & ~time == 0)."""
    subs: List[int] = []
    a = time
    while True:
        subs.append(a)
        if a == 0:
            break
        a = (a - 1) & time
    return subs


def additive_equiv_block_query(
    slp: SLP,
    b: int,
    phi: Sequence[int],
    phi_inv: Sequence[int],
    target: int,
    time: int,
    max_submasks: int = 4096,
) -> Dict[str, object]:
    """Exact query for G(L,C,R)=phi^{-1}(phi(L) XOR phi(R)).

    The y=phi(x) block dynamics is y'_k = y_{k-1} XOR y_{k+1}.  Its time-T
    coefficient support is the block offsets ``-T + 2a`` over all submasks a
    of T (Frobenius/Lucas over GF(2)^b).  Enumeration is capped explicitly by
    ``max_submasks``; no unbounded loop is used.
    """
    n = slp.length
    if n % b != 0:
        raise ValueError("SLP length must be divisible by block size")
    if time < 0:
        raise ValueError("negative time")
    if not (0 <= target < n):
        raise IndexError(target)
    m = n // b
    pop = time.bit_count()
    count = 1 << pop
    if count > max_submasks:
        raise ValueError(
            f"block additive submask count {count} exceeds cap {max_submasks}"
        )
    k = target // b
    offset = target % b
    xor_acc = 0
    visits = 0
    block_queries = 0
    for a in irreducible_submasks(time):
        block_offset = -time + 2 * a
        block_val, v = get_initial_block(slp, b, k + block_offset)
        visits += v
        block_queries += 1
        xor_acc ^= phi[block_val]
    out_block = phi_inv[xor_acc]
    return {
        "bit": (out_block >> offset) & 1,
        "output_block": out_block,
        "slp_visits": visits,
        "block_queries": block_queries,
        "bit_queries": block_queries * b,
        "submask_count": count,
        "target_block": k,
    }


# ---------------------------------------------------------------------------
# Exhaustive finite Margolus pair-block negative check
# ---------------------------------------------------------------------------


def _phase_even(phi: Sequence[int], cells: Sequence[int]) -> List[int]:
    n = len(cells)
    out = [0] * n
    for k in range(0, n, 2):
        v = phi[cells[k] | (cells[(k + 1) % n] << 1)]
        out[k] = v & 1
        out[(k + 1) % n] = (v >> 1) & 1
    return out


def _phase_odd(phi: Sequence[int], cells: Sequence[int]) -> List[int]:
    n = len(cells)
    out = [0] * n
    for k in range(1, n, 2):
        v = phi[cells[k] | (cells[(k + 1) % n] << 1)]
        out[k] = v & 1
        out[(k + 1) % n] = (v >> 1) & 1
    return out


def margolus_pair_search(ring_width: int = 8) -> Dict[str, object]:
    """Exhaustively classify Margolus pair-block maps that are radius-1 ECA.

    A Margolus two-phase step applies pair bijection ``phi`` to even pairs
    (0,1),(2,3),... and then to odd pairs (1,2),(3,4),... on a ring of even
    width ``ring_width``.  For each of the 24 pair bijections we test on all
    2^ring_width states whether the composed step is determined by the local
    triple (x_{i-1}, x_i, x_{i+1}) and hence equals some ECA rule.
    """
    if ring_width % 2 != 0 or ring_width > 10:
        raise ValueError("ring_width must be even and <= 10")
    perms = list(permutations(range(4)))
    hits: List[Tuple[Tuple[int, ...], int]] = []
    for phi in perms:
        table: Dict[Tuple[int, int, int], int] = {}
        consistent = True
        for state in range(1 << ring_width):
            cells = [(state >> j) & 1 for j in range(ring_width)]
            y = _phase_odd(phi, _phase_even(phi, cells))
            for i in range(ring_width):
                key = (
                    cells[(i - 1) % ring_width],
                    cells[i],
                    cells[(i + 1) % ring_width],
                )
                val = y[i]
                if key in table and table[key] != val:
                    consistent = False
                    break
                table[key] = val
            if not consistent:
                break
        if consistent and len(table) == 8:
            rule = 0
            for (l, c, h), v in table.items():
                rule |= v << (4 * l + 2 * c + h)
            hits.append((phi, rule))
    return {
        "ring_width": ring_width,
        "num_pair_bijections": len(perms),
        "eca_hits": tuple(hits),
        "num_eca_hits": len(hits),
        "eca_rules": tuple(sorted({rule for _, rule in hits})),
    }
