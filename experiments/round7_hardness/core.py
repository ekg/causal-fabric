"""Round-7 lane 7: exact hardness models and reductions for compressed CA prediction.

Everything in this module is exact integer/boolean arithmetic.  No floating
point, sampling, wall-clock measurement or randomly seeded search is used in
the certificates.

Rule convention (shared with ``experiments/reference/ca.py`` and context.md)::

    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1

for ``l, c, h in {0, 1}`` and ``r in {0, ..., 255}``.  A ring of length ``N``
updates synchronously with periodic boundary conditions::

    x^{t+1}[i] = f_r(x^t[(i-1) mod N], x^t[i], x^t[(i+1) mod N]).

Declared SLP serialization
--------------------------
A binary-concatenation straight-line program (SLP) is a DAG whose nodes are
terminal bit nodes (``op=bit``) or ordered concatenations (``op=cat``).
Unreachable nodes are pruned before accounting.  For ``g`` reachable nodes:

* terminal node: 2-bit opcode + 1 value bit = 3 bits;
* concatenation node: 2-bit opcode + two references, each
  ``ref = max(1, ceil_log2(g))`` bits;
* root reference: ``ref`` bits;
* length header: ``ceil_log2(N + 1)`` bits.

This is the same accounting convention used by Round-6 lane 6; changing
small constants changes only finite-size comparisons, not polynomial versus
exponential scaling.  Both raw node counts and declared bit totals are
reported so alternative encodings can be recomputed.

Open-line and ring conventions
------------------------------
``evolve_ring`` uses a periodic ring.  ``evolve_open`` embeds a finite window
in an all-zero infinite line and returns the cells within distance ``steps`` of
the original window.  A ring prediction at ``(i, T)`` depends only on initial
cells at distances at most ``T`` when the interval ``[i-T, i+T]`` does not
wrap around the ring cut; this is used by the window/padding reduction.
"""

from __future__ import annotations

from itertools import product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

Bit = int
Row = Tuple[int, ...]


# ---------------------------------------------------------------------------
# Elementary arithmetic and CA dynamics
# ---------------------------------------------------------------------------


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    if not 0 <= rule <= 255:
        raise ValueError(f"elementary rule must be in 0..255, got {rule}")
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def evolve_ring(row: Sequence[int], rule: int, steps: int) -> Row:
    """Synchronous radius-one evolution on a periodic binary ring."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    n = len(row)
    if n == 0:
        raise ValueError("ring must have at least one cell")
    current = tuple(int(bit) for bit in row)
    for bit in current:
        if bit not in (0, 1):
            raise ValueError("state bits must be 0 or 1")
    for _ in range(steps):
        current = tuple(
            rule_output(
                rule,
                current[(i - 1) % n],
                current[i],
                current[(i + 1) % n],
            )
            for i in range(n)
        )
    return current


def evolve_open(row: Sequence[int], rule: int, steps: int) -> Tuple[Row, int]:
    """Evolve a finite window on an all-zero infinite line.

    Returns ``(padded_row, offset)`` where original cell ``i`` corresponds to
    ``padded_row[i + offset]``.  The returned window covers original indices
    ``-steps .. len(row)-1+steps``; the light cone of every returned cell lies
    inside the padded array, so the all-zero boundary conditions are exact.
    """
    if steps < 0:
        raise ValueError("steps must be non-negative")
    n = len(row)
    current = [0] * steps + [int(bit) for bit in row] + [0] * steps
    for _ in range(steps):
        nxt = []
        width = len(current)
        for j in range(width):
            left = current[j - 1] if j > 0 else 0
            mid = current[j]
            right = current[j + 1] if j + 1 < width else 0
            nxt.append(rule_output(rule, left, mid, right))
        current = nxt
    return tuple(current), steps


def cone_eval_count_formula(n: int, t: int) -> int:
    """Number of nonzero-time local rule evaluations in the tapering cone.

    For ring width ``n`` and horizon ``t``, memoized backward evaluation of a
    single cell visits ``min(n, 2*j+1)`` distinct cells at distance ``j`` from
    the target, for ``j = 0 .. t-1``.  This equals ``t^2`` when ``n >= 2t-1``.
    """
    if n < 1 or t < 0:
        raise ValueError("require n >= 1 and t >= 0")
    return sum(min(n, 2 * j + 1) for j in range(t))


def cone_init_count_formula(n: int, t: int) -> int:
    """Distinct time-0 cells read by the backward cone of one cell."""
    if n < 1 or t < 0:
        raise ValueError("require n >= 1 and t >= 0")
    return min(n, 2 * t + 1)


def cone_query_ring(
    row: Sequence[int], rule: int, index: int, steps: int
) -> Tuple[int, int, int]:
    """Memoized backward-cone prediction on a ring.

    Returns ``(value, rule_evaluations, distinct_initial_cells)``.  Counts are
    exact and should match the closed formulas above for every ``n, steps``.
    """
    n = len(row)
    if n == 0:
        raise ValueError("ring must have at least one cell")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    memo: Dict[Tuple[int, int], int] = {}
    initial: Set[int] = set()

    def rec(t: int, pos: int) -> int:
        p = pos % n
        if t == 0:
            initial.add(p)
            return int(row[p])
        key = (t, p)
        if key in memo:
            return memo[key]
        value = rule_output(
            rule,
            rec(t - 1, p - 1),
            rec(t - 1, p),
            rec(t - 1, p + 1),
        )
        memo[key] = value
        return value

    value = rec(steps, index % n)
    return value, len(memo), len(initial)


def open_prediction(
    window: Sequence[int], rule: int, index: int, steps: int
) -> int:
    """Prediction with ``window`` embedded in an all-zero infinite line."""
    padded, offset = evolve_open(window, rule, steps)
    pos = index + offset
    if not 0 <= pos < len(padded):
        raise IndexError("target outside evolved padded window")
    return padded[pos]


# ---------------------------------------------------------------------------
# 1D binary-concatenation SLP
# ---------------------------------------------------------------------------


class SLP:
    """Hash-consed binary-concatenation straight-line program."""

    def __init__(self) -> None:
        # node = (op, a, b): op 0 -> bit a; op 1 -> cat(a, b)
        self.nodes: List[Tuple[int, int, int]] = []
        self.lengths: List[int] = []
        self.depths: List[int] = []
        self._bit_ids: Dict[int, int] = {}
        self._cat_ids: Dict[Tuple[int, int], int] = {}

    def bit(self, value: int) -> int:
        value = int(value)
        if value not in (0, 1):
            raise ValueError("bit must be 0 or 1")
        if value not in self._bit_ids:
            self._bit_ids[value] = len(self.nodes)
            self.nodes.append((0, value, 0))
            self.lengths.append(1)
            self.depths.append(1)
        return self._bit_ids[value]

    def cat(self, left: int, right: int) -> int:
        key = (left, right)
        if key not in self._cat_ids:
            self._cat_ids[key] = len(self.nodes)
            self.nodes.append((1, left, right))
            self.lengths.append(self.lengths[left] + self.lengths[right])
            self.depths.append(1 + max(self.depths[left], self.depths[right]))
        return self._cat_ids[key]

    def from_word(self, word: Sequence[int], balanced: bool = True) -> Optional[int]:
        bits = tuple(int(b) for b in word)
        if not bits:
            return None
        for b in bits:
            if b not in (0, 1):
                raise ValueError("word bits must be 0 or 1")
        if len(bits) == 1:
            return self.bit(bits[0])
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

    def repeat_block(self, block_root: int, count: int) -> Optional[int]:
        """SLP for ``block^count`` using binary doubling, O(log count) cats."""
        if count < 0:
            raise ValueError("count must be non-negative")
        if count == 0:
            return None
        result: Optional[int] = None
        power = block_root
        k = count
        while k > 0:
            if k & 1:
                result = power if result is None else self.cat(result, power)
            k >>= 1
            if k:
                power = self.cat(power, power)
        return result

    def concat_roots(self, roots: Sequence[Optional[int]]) -> Optional[int]:
        root: Optional[int] = None
        for part in roots:
            if part is None:
                continue
            root = part if root is None else self.cat(root, part)
        return root

    def concat_repeated(
        self, segments: Sequence[Tuple[int, int]], seed_root: Optional[int] = None
    ) -> Optional[int]:
        parts: List[Optional[int]] = []
        for block_root, count in segments:
            parts.append(self.repeat_block(block_root, count))
        if seed_root is not None:
            parts.append(seed_root)
        return self.concat_roots(parts)

    def query_stats(self, root: Optional[int], index: int) -> Tuple[int, int]:
        """Return ``(bit, nodes_visited)`` for cell ``index``."""
        if root is None:
            raise IndexError("empty SLP has no cells")
        if not 0 <= index < self.lengths[root]:
            raise IndexError("index outside expanded SLP length")
        node = root
        visits = 0
        while True:
            visits += 1
            op, a, b = self.nodes[node]
            if op == 0:
                return a, visits
            left_len = self.lengths[a]
            if index < left_len:
                node = a
            else:
                index -= left_len
                node = b

    def query(self, root: Optional[int], index: int) -> int:
        return self.query_stats(root, index)[0]

    def expand(self, root: Optional[int], max_length: Optional[int] = None) -> Row:
        if root is None:
            return ()
        if max_length is not None and self.lengths[root] > max_length:
            raise ValueError("expansion exceeds declared max_length")

        def build(node: int) -> Tuple[int, ...]:
            op, a, b = self.nodes[node]
            if op == 0:
                return (a,)
            return build(a) + build(b)

        return build(root)

    def reachable_nodes(self, root: Optional[int]) -> Set[int]:
        if root is None:
            return set()
        seen: Set[int] = set()
        stack = [root]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            op, a, b = self.nodes[node]
            if op == 1:
                stack.append(a)
                stack.append(b)
        return seen

    def node_count(self, root: Optional[int]) -> int:
        return len(self.reachable_nodes(root))

    def program_bits(self, root: Optional[int]) -> Dict[str, int]:
        """Declared serialization bits for the reachable sub-DAG (root None -> 0)."""
        if root is None:
            return {
                "length": 0,
                "nodes": 0,
                "terminals": 0,
                "cats": 0,
                "ref_bits": 0,
                "node_bits": 0,
                "header_bits": 0,
                "total_bits": 0,
                "depth_nodes": 0,
            }
        reach = self.reachable_nodes(root)
        g = len(reach)
        ref = max(1, ceil_log2(g))
        terminals = sum(1 for n in reach if self.nodes[n][0] == 0)
        cats = g - terminals
        node_bits = 3 * terminals + (2 + 2 * ref) * cats
        header_bits = ref + ceil_log2(self.lengths[root] + 1)
        return {
            "length": self.lengths[root],
            "nodes": g,
            "terminals": terminals,
            "cats": cats,
            "ref_bits": ref,
            "node_bits": node_bits,
            "header_bits": header_bits,
            "total_bits": header_bits + node_bits,
            "depth_nodes": self.depths[root],
        }

    def query_stats_for_all(self, root: Optional[int]) -> List[int]:
        if root is None:
            return []
        n = self.lengths[root]
        return [self.query_stats(root, i)[1] for i in range(n)]


def transform_slp(
    slp: SLP, root: Optional[int], reverse: bool = False, complement: bool = False
) -> Tuple[SLP, Optional[int]]:
    """Return an SLP for the reversed/complemented word with the same topology.

    Reversal swaps the two children of every concatenation node; bit
    complementation flips terminal labels.  Hash-consing in the new builder
    can only reduce the node count, so the transformed SLP has at most the
    original number of nodes and the same or smaller depth.  This is the
    representation-preserving part of the reflection/complement reductions.
    """
    new = SLP()
    mapping: Dict[int, int] = {}
    for idx, (op, a, b) in enumerate(slp.nodes):
        if op == 0:
            mapping[idx] = new.bit(a ^ (1 if complement else 0))
        else:
            left = mapping[a]
            right = mapping[b]
            mapping[idx] = new.cat(right, left) if reverse else new.cat(left, right)
    return new, (None if root is None else mapping[root])


def cone_query_from_slp(
    slp: SLP,
    root: Optional[int],
    ring_width: int,
    rule: int,
    index: int,
    steps: int,
) -> Tuple[int, int, int, int]:
    """Backward-cone prediction reading initial cells through an SLP.

    Returns ``(value, rule_evaluations, distinct_slp_queries, slp_node_visits)``.
    """
    if ring_width < 1:
        raise ValueError("ring_width must be positive")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    memo: Dict[Tuple[int, int], int] = {}
    initial_cache: Dict[int, int] = {}
    stats = {"queries": 0, "visits": 0}

    def initial(pos: int) -> int:
        p = pos % ring_width
        if p not in initial_cache:
            bit, visits = slp.query_stats(root, p)
            initial_cache[p] = bit
            stats["queries"] += 1
            stats["visits"] += visits
        return initial_cache[p]

    def rec(t: int, pos: int) -> int:
        p = pos % ring_width
        if t == 0:
            return initial(p)
        key = (t, p)
        if key in memo:
            return memo[key]
        value = rule_output(
            rule,
            rec(t - 1, p - 1),
            rec(t - 1, p),
            rec(t - 1, p + 1),
        )
        memo[key] = value
        return value

    value = rec(steps, index % ring_width)
    return value, len(memo), stats["queries"], stats["visits"]


# ---------------------------------------------------------------------------
# Rule symmetries and structural guards
# ---------------------------------------------------------------------------


def reflect_rule(rule: int) -> int:
    """Left-right reflection: f'(l,c,h) = f(h,c,l)."""
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        out |= rule_output(rule, h, c, l) << (4 * l + 2 * c + h)
    return out


def complement_rule(rule: int) -> int:
    """Bit-complement conjugation: f'(l,c,h) = 1 - f(1-l,1-c,1-h)."""
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        value = 1 ^ rule_output(rule, 1 ^ l, 1 ^ c, 1 ^ h)
        out |= value << (4 * l + 2 * c + h)
    return out


def rule_orbit(rule: int) -> Tuple[int, ...]:
    return tuple(
        sorted(
            {
                rule,
                reflect_rule(rule),
                complement_rule(rule),
                complement_rule(reflect_rule(rule)),
            }
        )
    )


def reflect_row(row: Sequence[int]) -> Row:
    return tuple(reversed(tuple(int(b) for b in row)))


def complement_row(row: Sequence[int]) -> Row:
    return tuple(1 ^ int(b) for b in row)


def is_linear_rule(rule: int) -> bool:
    """True iff f(l,c,h) = a*l XOR b*c XOR d*h with no constant."""
    e = rule_output(rule, 0, 0, 0)
    if e != 0:
        return False
    a = rule_output(rule, 1, 0, 0)
    b = rule_output(rule, 0, 1, 0)
    d = rule_output(rule, 0, 0, 1)
    for l, c, h in product((0, 1), repeat=3):
        if rule_output(rule, l, c, h) != ((a & l) ^ (b & c) ^ (d & h)):
            return False
    return True


def is_affine_rule(rule: int) -> bool:
    """True iff f(l,c,h) = a*l XOR b*c XOR d*h XOR e (constant allowed)."""
    e = rule_output(rule, 0, 0, 0)
    a = rule_output(rule, 1, 0, 0) ^ e
    b = rule_output(rule, 0, 1, 0) ^ e
    d = rule_output(rule, 0, 0, 1) ^ e
    for l, c, h in product((0, 1), repeat=3):
        if rule_output(rule, l, c, h) != ((a & l) ^ (b & c) ^ (d & h) ^ e):
            return False
    return True


def is_left_permutive(rule: int) -> bool:
    """True iff l -> f(l,c,h) is bijective for every fixed (c,h)."""
    for c in (0, 1):
        for h in (0, 1):
            if rule_output(rule, 0, c, h) == rule_output(rule, 1, c, h):
                return False
    return True


def is_right_permutive(rule: int) -> bool:
    for l in (0, 1):
        for c in (0, 1):
            if rule_output(rule, l, c, 0) == rule_output(rule, l, c, 1):
                return False
    return True


# ---------------------------------------------------------------------------
# Periodic row and window helpers
# ---------------------------------------------------------------------------


def expand_repeats(segments: Sequence[Tuple[Sequence[int], int]]) -> Row:
    out: List[int] = []
    for block, count in segments:
        if count < 0:
            raise ValueError("count must be non-negative")
        out.extend(int(b) for b in tuple(block) * count)
    return tuple(out)


def build_periodic_seed_slp(
    slp: SLP,
    segments_before_seed: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    segments_after_seed: Sequence[Tuple[Sequence[int], int]],
) -> Optional[int]:
    """Build an SLP for ``block1^k1 ... seed ... block2^k2 ...``."""
    roots: List[Optional[int]] = []
    for block, count in segments_before_seed:
        if count > 0:
            block_root = slp.from_word(block, balanced=True)
            roots.append(slp.repeat_block(block_root, count))
    if len(seed) > 0:
        roots.append(slp.from_word(seed, balanced=True))
    for block, count in segments_after_seed:
        if count > 0:
            block_root = slp.from_word(block, balanced=True)
            roots.append(slp.repeat_block(block_root, count))
    return slp.concat_roots(roots)


def periodic_state_at(
    block: Sequence[int], rule: int, steps: int
) -> Tuple[Row, int, int]:
    """State and (preperiod, period) of the p-cell ring from ``block``."""
    p = len(block)
    if p == 0:
        raise ValueError("block must be non-empty")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    start = tuple(int(b) for b in block)
    seen: Dict[Row, int] = {}
    seq: List[Row] = []
    current = start
    t = 0
    while current not in seen:
        seen[current] = t
        seq.append(current)
        current = evolve_ring(current, rule, 1)
        t += 1
    preperiod = seen[current]
    period = t - preperiod
    if steps < len(seq):
        state = seq[steps]
    else:
        state = seq[preperiod + (steps - preperiod) % period]
    return state, preperiod, period


def periodic_predict(
    block: Sequence[int], rule: int, index: int, steps: int
) -> Tuple[int, int, int]:
    """Exact prediction on a ring from a periodic row of period ``len(block)``.

    Returns ``(value, preperiod, period)`` by following the functional graph
    of the ``p``-cell ring and reducing ``steps`` modulo its cycle.  This
    works for arbitrarily large binary ``steps`` because only ``steps mod
    period`` is needed after the preperiod; the state space has size ``<= 2^p``.
    """
    state, preperiod, period = periodic_state_at(block, rule, steps)
    return state[index % len(block)], preperiod, period


# ---------------------------------------------------------------------------
# Input-size and succinct-lift arithmetic
# ---------------------------------------------------------------------------


def unary_time_bits(t: int) -> int:
    if t < 1:
        return 1
    return t


def binary_time_bits(t: int) -> int:
    return max(1, t.bit_length())


def binary_int_bits(value: int) -> int:
    return max(1, value.bit_length())


def lift_arithmetic(
    n: int,
    machine_time_exponent_bits: int,
    overhead_degree: int,
    q_bits: int,
) -> Dict[str, int]:
    """Arithmetic for the EXPTIME succinct-lift theorem (finite samples only).

    Models a machine running ``T_M = 2^(machine_time_exponent_bits)`` steps
    and a simulated Rule instance whose time is bounded by
    ``q * T_M^overhead_degree * (log2 T_M)^2`` (a hypothetical polynomial
    overhead; the theorem only needs a fixed polynomial).  Returns exact
    integer bounds and bit lengths used in notes.md's lifting lemma.
    """
    if n < 1 or machine_time_exponent_bits < 1 or overhead_degree < 1 or q_bits < 1:
        raise ValueError("all lift parameters must be positive")
    t_m = 1 << machine_time_exponent_bits
    log_t_m = machine_time_exponent_bits
    t_ca = q_bits * (t_m ** overhead_degree) * (log_t_m ** 2)
    t_ca_bits = t_ca.bit_length()
    # A conservative bound for a Neary-Woods-style explicit initial row:
    # constant * |Q|^2 * T_CA cells (periodic blocks repeated O(T_CA) times).
    explicit_row_len = 8 * q_bits * q_bits * t_ca
    explicit_row_len_bits = explicit_row_len.bit_length()
    # Periodic-block SLP: block descriptions are O(q^2), seed is O(n), and
    # binary-doubling repeat trees use O(log T_CA) concatenations.
    seed_len = 4 * q_bits * q_bits + 8 * n + 16
    block_len = 4 * q_bits * q_bits
    slp_nodes = seed_len + block_len + 8 * t_ca_bits + 16
    target_index_bits = t_ca_bits + 4
    return {
        "n": n,
        "machine_time_exponent_bits": machine_time_exponent_bits,
        "overhead_degree": overhead_degree,
        "q_bits": q_bits,
        "t_m_bits": machine_time_exponent_bits + 1,
        "t_ca_bits": t_ca_bits,
        "explicit_row_len_bits": explicit_row_len_bits,
        "seed_len": seed_len,
        "block_len": block_len,
        "slp_nodes_bound": slp_nodes,
        "slp_nodes_bits": slp_nodes.bit_length(),
        "target_index_bits": target_index_bits,
        # Keep exact huge values out of the committed JSON; these small fields
        # are enough for the polynomial-bound certificate.  Callers that need
        # exact t_ca can recompute from the inputs.
        "log2_t_ca_upper_bound": overhead_degree * machine_time_exponent_bits + 2 * log_t_m.bit_length() + q_bits.bit_length(),
    }
