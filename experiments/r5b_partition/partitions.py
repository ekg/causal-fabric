"""Deterministic enumeration of unordered port partitions as bitmasks."""

from __future__ import annotations

from itertools import combinations


def set_partitions_masks(n, k):
    """Yield every unordered partition of ``range(n)`` into ``k`` nonempty blocks.

    Blocks are represented as integer bitmasks in order of first appearance
    (element 0 is always in the first block).  Yields exactly ``S(n, k)``
    tuples, each once.
    """
    if k < 1 or k > n:
        return
    blocks = [1]  # element 0 in the first block

    def rec(i):
        if i == n:
            if len(blocks) == k:
                yield tuple(blocks)
            return
        bit = 1 << i
        for b in range(len(blocks)):
            blocks[b] |= bit
            yield from rec(i + 1)
            blocks[b] ^= bit
        if len(blocks) < k:
            blocks.append(bit)
            yield from rec(i + 1)
            blocks.pop()

    yield from rec(1)


def equal_three_partitions(total, block_size):
    """Yield all unordered equal-size 3-block partitions of ``total`` items.

    Requires ``total == 3 * block_size``.  Each yielded tuple ``(A, B, C)``
    has ``A & B == A & C == B & C == 0`` and union the full set; item 0 is
    placed in ``A`` and the smallest item outside ``A`` is placed in ``B`` so
    every unordered partition appears exactly once.
    """
    if total != 3 * block_size:
        raise ValueError("total must equal 3 * block_size")
    full = (1 << total) - 1
    rest = list(range(1, total))
    for comb_a in combinations(rest, block_size - 1):
        A = 1
        for q in comb_a:
            A |= 1 << q
        rem = [q for q in rest if not ((A >> q) & 1)]
        first_b = rem[0]
        rest_b = rem[1:]
        for comb_b in combinations(rest_b, block_size - 1):
            B = 1 << first_b
            for q in comb_b:
                B |= 1 << q
            C = full ^ A ^ B
            yield (A, B, C)


def partition_sizes(masks):
    return tuple(sorted(m.bit_count() for m in masks))


def cell_mask_to_qubit_mask(cell_mask, n_cells):
    """Map a subset of cells to the union of their input/output qubit coords.

    Qubit coordinates use the convention ``0..n_cells-1`` for inputs ``x_i``
    and ``n_cells..2*n_cells-1`` for outputs ``y_i``.
    """
    out = 0
    m = int(cell_mask)
    while m:
        lsb = m & -m
        i = lsb.bit_length() - 1
        m ^= lsb
        out |= 1 << i
        out |= 1 << (n_cells + i)
    return out
