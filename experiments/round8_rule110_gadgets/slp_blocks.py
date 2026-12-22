"""Binary-concatenation SLPs for periodic-block + seed rows (H1 structure).

Accounting convention (same as Round-7 lane 7 / Round-7B lane 7): a
hash-consed DAG of reachable nodes is counted; a terminal bit node costs 3
bits (2-bit opcode + 1 value bit), a concatenation node costs
``2 + 2*ref`` bits with ``ref = max(1, ceil_log2(g))`` for ``g`` reachable
nodes, the root reference costs ``ref`` bits, and the length header costs
``ceil_log2(N+1)`` bits.  Alternative encodings change only small constants.

The builder supports a single periodic background with an explicit spatial
phase and one inserted explicit seed, truncated at arbitrary length ``N``
(including the H1 window length ``N = 2*T_CA + 1`` which is never a multiple
of the 14-cell ether period).
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

Bit = int
Row = Tuple[int, ...]


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


class SLP:
    """Hash-consed binary-concatenation straight-line program."""

    def __init__(self) -> None:
        self.nodes: List[Tuple] = []
        self._intern: Dict[Tuple, int] = {}
        self._length: Dict[int, int] = {}
        self._depth: Dict[int, int] = {}

    # -- construction ------------------------------------------------------
    def bit(self, value: int) -> int:
        if value not in (0, 1):
            raise ValueError("terminal bits must be 0 or 1")
        key = ("bit", int(value))
        if key in self._intern:
            return self._intern[key]
        idx = len(self.nodes)
        self.nodes.append(key)
        self._intern[key] = idx
        self._length[idx] = 1
        self._depth[idx] = 0
        return idx

    def cat(self, left: int, right: int) -> int:
        if left is None or right is None:
            raise ValueError("cat children must be node ids")
        key = ("cat", left, right)
        if key in self._intern:
            return self._intern[key]
        idx = len(self.nodes)
        self.nodes.append(key)
        self._intern[key] = idx
        self._length[idx] = self.length(left) + self.length(right)
        self._depth[idx] = 1 + max(self.depth(left), self.depth(right))
        return idx

    def from_word(self, word: Sequence[int], balanced: bool = True) -> Optional[int]:
        """Build an SLP for an explicit word (balanced by default)."""
        bits = tuple(int(b) for b in word)
        for b in bits:
            if b not in (0, 1):
                raise ValueError("word bits must be 0 or 1")
        if not bits:
            return None
        if not balanced:
            root = self.bit(bits[0])
            for b in bits[1:]:
                root = self.cat(root, self.bit(b))
            return root

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return self.bit(bits[lo])
            mid = (lo + hi) // 2
            return self.cat(build(lo, mid), build(mid, hi))

        return build(0, len(bits))

    # -- queries / inspection ---------------------------------------------
    def length(self, node: int) -> int:
        return self._length[node]

    def depth(self, node: int) -> int:
        return self._depth[node]

    def query(self, node: int, index: int) -> Tuple[int, int]:
        """Return ``(bit, node_visits)`` for cell ``index``."""
        visits = 0
        cur = node
        idx = index
        while True:
            visits += 1
            kind = self.nodes[cur][0]
            if kind == "bit":
                if idx != 0:
                    raise IndexError(idx)
                return self.nodes[cur][1], visits
            _, left, right = self.nodes[cur]
            left_len = self.length(left)
            if idx < left_len:
                cur = left
            else:
                idx -= left_len
                cur = right

    def reachable_ids(self, node: int) -> List[int]:
        seen = set()
        stack = [node]
        while stack:
            cur = stack.pop()
            if cur in seen:
                continue
            seen.add(cur)
            if self.nodes[cur][0] == "cat":
                stack.append(self.nodes[cur][1])
                stack.append(self.nodes[cur][2])
        return sorted(seen)

    def node_count(self, node: int) -> int:
        return len(self.reachable_ids(node))

    def expand(self, node: int, cap: int = 1_000_000) -> Row:
        """Expand a small SLP exactly; refuses rows longer than ``cap``."""
        total = self.length(node)
        if total > cap:
            raise ValueError(f"expansion length {total} exceeds cap {cap}")

        def build(cur: int) -> Tuple[int, ...]:
            kind = self.nodes[cur][0]
            if kind == "bit":
                return (self.nodes[cur][1],)
            _, left, right = self.nodes[cur]
            return build(left) + build(right)

        return build(node)

    def accounting(self, root: int) -> Dict[str, int]:
        ids = self.reachable_ids(root)
        g = len(ids)
        ref = max(1, ceil_log2(g))
        node_bits = 0
        for node_id in ids:
            kind = self.nodes[node_id][0]
            node_bits += 3 if kind == "bit" else 2 + 2 * ref
        length_bits = ceil_log2(self.length(root) + 1)
        return {
            "nodes": g,
            "ref_bits": ref,
            "node_bits": node_bits,
            "root_ref_bits": ref,
            "length_header_bits": length_bits,
            "total_bits": node_bits + ref + length_bits,
            "depth": self.depth(root),
        }


# ---------------------------------------------------------------------------
# Periodic and periodic-block+seed builders
# ---------------------------------------------------------------------------


def concat_many(slp: SLP, roots: Sequence[Optional[int]]) -> Optional[int]:
    """Concatenate roots in order with a balanced tree (None entries skipped)."""
    present = [r for r in roots if r is not None]
    if not present:
        return None
    if len(present) == 1:
        return present[0]

    def build(lo: int, hi: int) -> int:
        if hi - lo == 1:
            return present[lo]
        mid = (lo + hi) // 2
        return slp.cat(build(lo, mid), build(mid, hi))

    return build(0, len(present))


def repeat_root(slp: SLP, block_root: int, k: int) -> Optional[int]:
    """SLP for ``block_root`` concatenated ``k`` times using binary doubling.

    Creates ``O(log k)`` new nodes regardless of ``k``; never expands the
    block.  Returns ``None`` for ``k == 0``.
    """
    if k < 0:
        raise ValueError("repeat count must be non-negative")
    if k == 0:
        return None
    if k == 1:
        return block_root
    powers = [block_root]
    while (1 << len(powers)) <= k:
        powers.append(slp.cat(powers[-1], powers[-1]))
    selected: List[int] = []
    bit = 0
    temp = k
    while temp:
        if temp & 1:
            selected.append(powers[bit])
        temp >>= 1
        bit += 1
    return concat_many(slp, selected)


def repeat_root_with_ops(slp: SLP, block_root: int, k: int) -> Dict[str, object]:
    """Like :func:`repeat_root`, also returning the number of created nodes."""
    before = len(slp.nodes)
    root = repeat_root(slp, block_root, k)
    created = len(slp.nodes) - before
    return {
        "root": root,
        "k": k,
        "created_nodes": created,
        "k_bit_length": max(1, k.bit_length()),
        "reachable_nodes": 0 if root is None else slp.node_count(root),
    }


def periodic_prefix_slp(
    slp: SLP, block: Sequence[int], length: int
) -> Tuple[Optional[int], Dict[str, int]]:
    """SLP for the first ``length`` symbols of ``block`` repeated infinitely.

    Decomposition: ``length = q*|block| + r``; the SLP is ``block^q``
    (binary-doubled) concatenated with the explicit prefix ``block[:r]``.
    Node count is ``O(|block| + log q)``.
    """
    word = tuple(int(b) for b in block)
    if not word:
        raise ValueError("block must be non-empty")
    if length < 0:
        raise ValueError("length must be non-negative")
    p = len(word)
    if length == 0:
        return None, {
            "length": 0,
            "block_len": p,
            "full_repeats": 0,
            "partial_len": 0,
        }
    block_root = slp.from_word(word, balanced=True)
    q, r = divmod(length, p)
    rep_root = repeat_root(slp, block_root, q)
    partial_root = slp.from_word(word[:r], balanced=True) if r else None
    root = concat_many(slp, [rep_root, partial_root])
    return root, {
        "length": length,
        "block_len": p,
        "full_repeats": q,
        "partial_len": r,
    }


def expected_background_seed_bit(
    block: Sequence[int],
    phase: int,
    seed: Sequence[int],
    seed_pos: int,
    n: int,
    index: int,
) -> int:
    """Direct formula for cell ``index`` of the periodic-block+seed row."""
    if n < 0:
        raise ValueError("length must be non-negative")
    if not 0 <= index < n:
        raise IndexError(index)
    if not 0 <= seed_pos or seed_pos + len(seed) > n:
        raise ValueError("seed placement out of range")
    p = len(block)
    if p == 0:
        raise ValueError("block must be non-empty")
    if seed_pos <= index < seed_pos + len(seed):
        return int(seed[index - seed_pos])
    return int(block[(index + phase) % p])


def periodic_block_seed_row_slp(
    slp: SLP,
    block: Sequence[int],
    phase: int,
    seed: Sequence[int],
    seed_pos: int,
    n: int,
) -> Tuple[Optional[int], Dict[str, object]]:
    """SLP for a phase-shifted periodic background with one inserted seed.

    The infinite background is ``bg[i] = block[(i + phase) mod p]``.  The
    row of length ``n`` equals ``bg[0:seed_pos] + seed + bg[seed_pos+|seed|:n]``.
    Supports arbitrary truncation at both ends (prefix and suffix are
    themselves periodic prefixes).
    """
    word = tuple(int(b) for b in block)
    seed_word = tuple(int(b) for b in seed)
    if not word:
        raise ValueError("block must be non-empty")
    if n < 0:
        raise ValueError("n must be non-negative")
    if seed_pos < 0 or seed_pos + len(seed_word) > n:
        raise ValueError("seed placement out of range")
    for b in word + seed_word:
        if b not in (0, 1):
            raise ValueError("state bits must be 0 or 1")
    p = len(word)
    phase %= p

    prefix_block = tuple(word[(i + phase) % p] for i in range(p))
    prefix_root, prefix_meta = periodic_prefix_slp(slp, prefix_block, seed_pos)

    seed_root = slp.from_word(seed_word, balanced=True) if seed_word else None

    suffix_start = seed_pos + len(seed_word)
    suffix_len = n - suffix_start
    suffix_block = tuple(
        word[(suffix_start + j + phase) % p] for j in range(p)
    )
    suffix_root, suffix_meta = periodic_prefix_slp(slp, suffix_block, suffix_len)

    root = concat_many(slp, [prefix_root, seed_root, suffix_root])
    meta: Dict[str, object] = {
        "n": n,
        "block_len": p,
        "phase": phase,
        "seed_len": len(seed_word),
        "seed_pos": seed_pos,
        "prefix": prefix_meta,
        "suffix": suffix_meta,
        "expected_length": n,
        "actual_length": None if root is None else slp.length(root),
    }
    return root, meta


def direct_periodic_block_seed_row(
    block: Sequence[int],
    phase: int,
    seed: Sequence[int],
    seed_pos: int,
    n: int,
) -> Row:
    """Explicit length-``n`` row for small-instance comparison."""
    return tuple(
        expected_background_seed_bit(block, phase, seed, seed_pos, n, i)
        for i in range(n)
    )
