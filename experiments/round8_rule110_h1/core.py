"""Exact binary radius-one CA, SLP and TM-to-q-ary helpers for lane B1.

Everything in this module is exact integer/boolean/tuple arithmetic.  There is
no floating point, random sampling, wall-clock measurement or heuristic search.
The rule convention is the shared calibration convention::

    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1

for ``l, c, h in {0, 1}`` and ``r in {0, ..., 255}``.  A ring of width ``N``
updates synchronously with periodic boundaries.

The SLP here is a hash-consed binary-concatenation straight-line program with
the same declared serialization convention as Round-7 lane 7: terminals cost
3 bits, concatenations cost ``2 + 2*ref`` bits with ``ref = max(1,
ceil_log2(g))`` for ``g`` reachable nodes, plus a ``ref``-bit root reference
and a ``ceil_log2(N+1)``-bit length header.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

Bit = int
Word = Tuple[int, ...]


# ---------------------------------------------------------------------------
# Rule arithmetic and exact CA dynamics
# ---------------------------------------------------------------------------


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def rule_output(rule: int, left: int, center: int, right: int) -> int:
    if not 0 <= rule <= 255:
        raise ValueError(rule)
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * left + 2 * center + right)) & 1


def rule_table(rule: int) -> Tuple[int, ...]:
    """Truth table indexed by ``4*left + 2*center + right``."""
    return tuple(
        rule_output(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1)
    )


def reflect_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                out |= rule_output(rule, h, c, l) << (4 * l + 2 * c + h)
    return out


def complement_rule(rule: int) -> int:
    out = 0
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                bit = 1 - rule_output(rule, 1 - l, 1 - c, 1 - h)
                out |= bit << (4 * l + 2 * c + h)
    return out


def rule_orbit(rule: int) -> Tuple[int, ...]:
    seen = {rule}
    stack = [rule]
    while stack:
        r = stack.pop()
        for nxt in (reflect_rule(r), complement_rule(r)):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return tuple(sorted(seen))


def is_linear_rule(rule: int) -> bool:
    # Affine with zero constant term; compare against the interpolant.
    if rule_output(rule, 0, 0, 0) != 0:
        return False
    a = rule_output(rule, 1, 0, 0)
    b = rule_output(rule, 0, 1, 0)
    c0 = rule_output(rule, 0, 0, 1)
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_output(rule, l, c, h) != ((a * l) ^ (b * c) ^ (c0 * h)):
                    return False
    return True


def is_affine_rule(rule: int) -> bool:
    # f is affine iff it equals its 4-parameter affine interpolant.
    d = rule_output(rule, 0, 0, 0)
    a = rule_output(rule, 1, 0, 0) ^ d
    b = rule_output(rule, 0, 1, 0) ^ d
    c0 = rule_output(rule, 0, 0, 1) ^ d
    for l in (0, 1):
        for c in (0, 1):
            for h in (0, 1):
                if rule_output(rule, l, c, h) != (d ^ (a * l) ^ (b * c) ^ (c0 * h)):
                    return False
    return True


def is_left_permutive(rule: int) -> bool:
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


def evolve_ring(row: Sequence[int], rule: int, steps: int) -> Word:
    if steps < 0:
        raise ValueError("steps must be non-negative")
    n = len(row)
    if n == 0:
        raise ValueError("empty ring")
    current = tuple(int(v) for v in row)
    for _ in range(steps):
        current = tuple(
            rule_output(rule, current[(i - 1) % n], current[i], current[(i + 1) % n])
            for i in range(n)
        )
    return current


def ring_prediction(row: Sequence[int], rule: int, index: int, steps: int) -> int:
    n = len(row)
    if not 0 <= index < n:
        raise ValueError("index outside ring")
    return evolve_ring(row, rule, steps)[index]


def open_prediction(row: Sequence[int], rule: int, index: int, steps: int) -> int:
    """Zero-padded infinite-line prediction at ``index`` of an explicit row."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    w = tuple(int(v) for v in row)
    n = len(w)

    @lru_cache(maxsize=None)
    def rec(s: int, pos: int) -> int:
        if s == 0:
            return w[pos] if 0 <= pos < n else 0
        return rule_output(
            rule, rec(s - 1, pos - 1), rec(s - 1, pos), rec(s - 1, pos + 1)
        )

    return rec(steps, index)


def cone_eval_count(n: int, steps: int) -> int:
    return sum(min(n, 2 * j + 1) for j in range(steps))


def cone_init_count(n: int, steps: int) -> int:
    return min(n, 2 * steps + 1)


def ring_window(row: Sequence[int], index: int, steps: int) -> Word:
    """Length ``2*steps+1`` window around ``index``; requires that width."""
    n = len(row)
    if 2 * steps + 1 > n:
        raise ValueError("ring narrower than the window")
    return tuple(row[(index - steps + d) % n] for d in range(2 * steps + 1))


def safe_open_index(n: int, index: int, steps: int) -> bool:
    """True when the radius-``steps`` cone stays inside ``[0, n-1]``."""
    return steps <= index <= n - 1 - steps


# ---------------------------------------------------------------------------
# Hash-consed binary-concatenation SLP
# ---------------------------------------------------------------------------


class SLP:
    """Hash-consed binary-concatenation straight-line program.

    Nodes are ``("bit", value)`` terminals or ``("cat", left, right)``
    concatenations.  Lengths are stored per node so that huge periodic-block
    rows can be queried without expansion.
    """

    def __init__(self) -> None:
        self.nodes: List[Tuple] = []
        self.lengths: List[int] = []
        self._intern: Dict[Tuple, int] = {}

    def bit(self, value: int) -> int:
        if value not in (0, 1):
            raise ValueError("terminal bits must be 0 or 1")
        key = ("bit", int(value))
        if key not in self._intern:
            self._intern[key] = len(self.nodes)
            self.nodes.append(key)
            self.lengths.append(1)
        return self._intern[key]

    def cat(self, left: int, right: int) -> int:
        key = ("cat", left, right)
        if key not in self._intern:
            self._intern[key] = len(self.nodes)
            self.nodes.append(key)
            self.lengths.append(self.lengths[left] + self.lengths[right])
        return self._intern[key]

    def from_word(self, word: Sequence[int], balanced: bool = True) -> int:
        w = tuple(int(v) for v in word)
        if not w:
            raise ValueError("cannot build an empty word")
        if balanced:
            def build(lo: int, hi: int) -> int:
                if hi - lo == 1:
                    return self.bit(w[lo])
                mid = (lo + hi) // 2
                return self.cat(build(lo, mid), build(mid, hi))

            return build(0, len(w))
        root = self.bit(w[0])
        for value in w[1:]:
            root = self.cat(root, self.bit(value))
        return root

    def repeat_block(self, root: int, count: int) -> Optional[int]:
        """Binary-doubling repetition of a root ``count`` times."""
        if count < 0:
            raise ValueError("count must be non-negative")
        if count == 0:
            return None
        result: Optional[int] = None
        power = root
        k = count
        while k:
            if k & 1:
                result = power if result is None else self.cat(result, power)
            k >>= 1
            if k:
                power = self.cat(power, power)
        return result

    def concat_roots(self, roots: Sequence[Optional[int]]) -> Optional[int]:
        result: Optional[int] = None
        for root in roots:
            if root is None:
                continue
            result = root if result is None else self.cat(result, root)
        return result

    def expand(self, root: Optional[int], max_length: Optional[int] = None) -> Word:
        if root is None:
            return ()
        if max_length is not None and self.lengths[root] > max_length:
            raise ValueError("expansion exceeds max_length")

        def build(node: int) -> Word:
            kind = self.nodes[node][0]
            if kind == "bit":
                return (self.nodes[node][1],)
            _, left, right = self.nodes[node]
            return build(left) + build(right)

        return build(root)

    def query(self, root: Optional[int], index: int) -> Bit:
        if root is None:
            raise ValueError("empty SLP")
        n = self.lengths[root]
        if not 0 <= index < n:
            raise IndexError(index)
        node = root
        idx = index
        while True:
            kind = self.nodes[node][0]
            if kind == "bit":
                return self.nodes[node][1]
            _, left, right = self.nodes[node]
            if idx < self.lengths[left]:
                node = left
            else:
                idx -= self.lengths[left]
                node = right

    def query_stats(self, root: int, index: int) -> Tuple[int, int]:
        """Return ``(bit, visited_nodes)`` for a point query."""
        if root is None:
            raise ValueError("empty SLP")
        n = self.lengths[root]
        if not 0 <= index < n:
            raise IndexError(index)
        node = root
        idx = index
        visits = 0
        while True:
            visits += 1
            kind = self.nodes[node][0]
            if kind == "bit":
                return self.nodes[node][1], visits
            _, left, right = self.nodes[node]
            if idx < self.lengths[left]:
                node = left
            else:
                idx -= self.lengths[left]
                node = right

    def reachable(self, root: Optional[int]) -> List[int]:
        if root is None:
            return []
        seen = set()
        order: List[int] = []
        stack = [root]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            order.append(node)
            kind = self.nodes[node][0]
            if kind == "cat":
                stack.append(self.nodes[node][2])
                stack.append(self.nodes[node][1])
        return order

    def depth_nodes(self, root: Optional[int]) -> int:
        if root is None:
            return 0
        memo: Dict[int, int] = {}

        def rec(node: int) -> int:
            if node in memo:
                return memo[node]
            kind = self.nodes[node][0]
            if kind == "bit":
                value = 1
            else:
                value = 1 + max(rec(self.nodes[node][1]), rec(self.nodes[node][2]))
            memo[node] = value
            return value

        return rec(root)

    def stats(self, root: Optional[int]) -> Dict[str, int]:
        if root is None:
            return {
                "nodes": 0,
                "depth_nodes": 0,
                "length": 0,
                "terminals": 0,
                "cats": 0,
                "total_bits": 0,
            }
        reach = self.reachable(root)
        g = len(reach)
        terminals = sum(1 for n in reach if self.nodes[n][0] == "bit")
        cats = g - terminals
        ref = max(1, ceil_log2(g))
        node_bits = terminals * 3 + cats * (2 + 2 * ref)
        length_header = ceil_log2(self.lengths[root] + 1)
        total_bits = node_bits + ref + length_header
        return {
            "nodes": g,
            "depth_nodes": self.depth_nodes(root),
            "length": self.lengths[root],
            "terminals": terminals,
            "cats": cats,
            "total_bits": total_bits,
            "ref_bits": ref,
            "length_header_bits": length_header,
        }


# ---------------------------------------------------------------------------
# Periodic-block rows and their SLP
# ---------------------------------------------------------------------------


def expand_periodic_blocks(
    segments_before: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    segments_after: Sequence[Tuple[Sequence[int], int]],
) -> Word:
    parts: List[int] = []
    for block, count in segments_before:
        if count < 0:
            raise ValueError("negative count")
        parts.extend(tuple(block) * count)
    parts.extend(tuple(seed))
    for block, count in segments_after:
        if count < 0:
            raise ValueError("negative count")
        parts.extend(tuple(block) * count)
    return tuple(parts)


def periodic_length(
    segments_before: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    segments_after: Sequence[Tuple[Sequence[int], int]],
) -> int:
    total = len(seed)
    for block, count in list(segments_before) + list(segments_after):
        total += len(block) * count
    return total


def expected_periodic_bit(
    segments_before: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    segments_after: Sequence[Tuple[Sequence[int], int]],
    index: int,
) -> int:
    """Random-access symbol of a periodic-block row without expansion."""
    if index < 0:
        raise IndexError(index)
    pos = index
    for block, count in segments_before:
        span = len(block) * count
        if pos < span:
            return int(block[pos % len(block)])
        pos -= span
    if pos < len(seed):
        return int(seed[pos])
    pos -= len(seed)
    for block, count in segments_after:
        span = len(block) * count
        if pos < span:
            return int(block[pos % len(block)])
        pos -= span
    raise IndexError(index)


def build_periodic_block_slp(
    segments_before: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    segments_after: Sequence[Tuple[Sequence[int], int]],
    slp: Optional[SLP] = None,
) -> Tuple[SLP, int, int]:
    """Return ``(slp, root, total_length)`` for an O(1)-block+seed row."""
    if slp is None:
        slp = SLP()
    roots: List[Optional[int]] = []
    for block, count in segments_before:
        if count > 0:
            block_root = slp.from_word(block, balanced=True)
            roots.append(slp.repeat_block(block_root, count))
    if seed:
        roots.append(slp.from_word(seed, balanced=True))
    for block, count in segments_after:
        if count > 0:
            block_root = slp.from_word(block, balanced=True)
            roots.append(slp.repeat_block(block_root, count))
    root = slp.concat_roots(roots)
    if root is None:
        raise ValueError("empty row")
    total = periodic_length(segments_before, seed, segments_after)
    if slp.lengths[root] != total:
        raise AssertionError("SLP length mismatch")
    return slp, root, total


def verify_window_certificate(
    rule: int,
    segments_before: Sequence[Tuple[Sequence[int], int]],
    seed: Sequence[int],
    segments_after: Sequence[Tuple[Sequence[int], int]],
    T: int,
    expected_bit: int,
    max_expansion: int = 200000,
) -> Dict[str, Any]:
    """Bounded checker for a candidate H1_block window certificate.

    A certificate supplies the O(1) segments/seed describing a length-``2T+1``
    window, the horizon ``T`` and the expected answer bit.  This checker
    expands the row when its length is at most ``max_expansion``, verifies the
    window width, and evaluates the Rule-``rule`` ring prediction at the
    center ``(T,T)``.  It is a finitary gadget checker, not a proof of an
    infinite family.
    """
    n = periodic_length(segments_before, seed, segments_after)
    if n != 2 * T + 1:
        return {
            "ok": False,
            "reason": "window width != 2T+1",
            "length": n,
            "expected_length": 2 * T + 1,
            "T": T,
        }
    if n > max_expansion:
        return {
            "ok": False,
            "reason": "expansion exceeds max_expansion",
            "length": n,
            "T": T,
        }
    row = expand_periodic_blocks(segments_before, seed, segments_after)
    prediction = ring_prediction(row, rule, T, T)
    return {
        "ok": prediction == int(expected_bit),
        "reason": "ok" if prediction == int(expected_bit) else "prediction mismatch",
        "length": n,
        "T": T,
        "target": T,
        "prediction": prediction,
        "expected_bit": int(expected_bit),
    }


# ---------------------------------------------------------------------------
# Periodic collapse and form checks
# ---------------------------------------------------------------------------


def minimal_period(word: Sequence[int]) -> Optional[int]:
    n = len(word)
    if n == 0:
        return None
    for p in range(1, n + 1):
        if n % p:
            continue
        if all(int(word[i]) == int(word[i % p]) for i in range(n)):
            return p
    return None


def is_pure_periodic(word: Sequence[int]) -> bool:
    p = minimal_period(word)
    return p is not None and p < len(word)


def periodic_orbit(block: Sequence[int], rule: int) -> Tuple[int, int]:
    """Return ``(preperiod, period)`` of the orbit of the p-cell ring."""
    w = tuple(int(v) for v in block)
    seen: Dict[Word, int] = {}
    t = 0
    while w not in seen:
        seen[w] = t
        w = evolve_ring(w, rule, 1)
        t += 1
    pre = seen[w]
    return pre, t - pre


def periodic_prediction(
    block: Sequence[int], rule: int, index: int, steps: int
) -> Tuple[int, int, int]:
    """Predict on a p-periodic ring for huge binary ``steps`` via the orbit."""
    w = tuple(int(v) for v in block)
    p = len(w)
    seen: Dict[Word, int] = {}
    states: List[Word] = []
    t = 0
    while w not in seen:
        seen[w] = t
        states.append(w)
        w = evolve_ring(w, rule, 1)
        t += 1
    pre = seen[w]
    period = t - pre
    if steps < pre:
        state = states[steps]
    else:
        state = states[pre + (steps - pre) % period]
    return state[index % p], pre, period


def single_symbol_pad_representations(
    word: Sequence[int], max_seed: int, min_repeats: int = 2
) -> List[Tuple[int, int, int]]:
    """Representations ``word == seed || b^m`` with ``|seed| <= max_seed``.

    Returns ``(seed_length, pad_bit, repeats)`` triples with ``m >= min_repeats``.
    """
    w = tuple(int(v) for v in word)
    n = len(w)
    out: List[Tuple[int, int, int]] = []
    for s in range(0, min(max_seed, n) + 1):
        suffix_len = n - s
        if suffix_len < min_repeats:
            continue
        if len(set(w[s:])) != 1:
            continue
        # maximal m for which w[s:] is a constant run
        m = suffix_len
        if m >= min_repeats:
            out.append((s, w[s], m))
    return out


def single_block_pad_representations(
    word: Sequence[int], max_seed: int, min_repeats: int = 2
) -> List[Tuple[int, int, int]]:
    """Representations ``word == seed || pad^m`` with ``|seed| <= max_seed``.

    Returns ``(seed_length, pad_length, repeats)`` for divisors ``pad_length``
    of the suffix length with ``m >= min_repeats``.
    """
    w = tuple(int(v) for v in word)
    n = len(w)
    out: List[Tuple[int, int, int]] = []
    for s in range(0, min(max_seed, n) + 1):
        suffix_len = n - s
        if suffix_len < min_repeats:
            continue
        for p in range(1, suffix_len // min_repeats + 1):
            if suffix_len % p:
                continue
            if all(w[s + j] == w[s + (j % p)] for j in range(suffix_len)):
                out.append((s, p, suffix_len // p))
    return out


# ---------------------------------------------------------------------------
# Block-dilation geometry (q-ary symbol into a binary block)
# ---------------------------------------------------------------------------


def block_dilation_table(max_b: int) -> List[Dict[str, int]]:
    """Exact causal distances for a block-encoded q-ary radius-one step.

    Output block occupies positions ``0..b-1``; the three input symbols occupy
    positions ``-b..-1``, ``0..b-1`` and ``b..2b-1``.  For an output cell at
    ``p`` to depend on all ``3b`` input bits, its radius must be at least
    ``max(p - (-b), (2b-1) - p)``.  ``max_cell_radius`` (the worst output cell)
    is the dilation required for every output bit to be an arbitrary function
    of all three input symbols.
    """
    rows: List[Dict[str, int]] = []
    for b in range(1, max_b + 1):
        radii = [
            max(p - (-b), (2 * b - 1) - p) for p in range(b)
        ]
        rows.append(
            {
                "block_bits": b,
                "min_cell_radius": min(radii),
                "max_cell_radius": max(radii),
                "union_radius_for_all_3b_bits": b,
                "worst_dilation": 2 * b - 1,
                "equals_2b_minus_1": max(radii) == 2 * b - 1,
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Minimal deterministic single-tape TM and q-ary radius-one compiler
# ---------------------------------------------------------------------------


class SingleTapeTM:
    """Deterministic TM on a cyclic tape; halting state is absorbing.

    Tape alphabet is ``{0, 1}``.  ``transition[(state, symbol)]`` is
    ``(new_state, new_symbol, move)`` with ``move in {-1, 0, 1}``.  The halt
    state has no transition and leaves the head/tape unchanged.
    """

    def __init__(
        self,
        states: int,
        halt_state: int,
        transition: Dict[Tuple[int, int], Tuple[int, int, int]],
    ) -> None:
        if states < 2:
            raise ValueError("need at least a start and a halt state")
        if not 0 <= halt_state < states:
            raise ValueError("bad halt state")
        self.states = states
        self.halt_state = halt_state
        self.transition = dict(transition)

    def step_config(
        self, tape: Sequence[int], head: int, state: int
    ) -> Tuple[Tuple[int, ...], int, int]:
        t = list(int(v) for v in tape)
        n = len(t)
        if state == self.halt_state:
            return tuple(t), head % n, state
        sym = t[head % n]
        if (state, sym) not in self.transition:
            raise ValueError(f"missing transition {(state, sym)}")
        new_state, write, move = self.transition[(state, sym)]
        t[head % n] = write
        new_head = (head + move) % n
        return tuple(t), new_head, new_state

    def run(
        self,
        tape: Sequence[int],
        head: int,
        state: int,
        steps: int,
    ) -> Tuple[Tuple[int, ...], int, int]:
        t = tuple(int(v) for v in tape)
        h = head % len(t)
        s = state
        for _ in range(steps):
            t, h, s = self.step_config(t, h, s)
        return t, h, s


def tm_ca_alphabet_size(tm: SingleTapeTM) -> int:
    return 2 + 2 * tm.states


def encode_head(symbol: int, state: int, q_states: int) -> int:
    return 2 + symbol * q_states + state


def decode_ca_symbol(code: int, q_states: int) -> Tuple[int, int, bool]:
    """Return ``(tape_symbol, state_or_-1, has_head)``."""
    if code < 2:
        return code, -1, False
    x = code - 2
    symbol = x // q_states
    state = x % q_states
    return symbol, state, True


def tm_ca_local_rule(tm: SingleTapeTM, left: int, center: int, right: int) -> int:
    Q = tm.states
    sym_c, state_c, head_c = decode_ca_symbol(center, Q)
    if head_c:
        if state_c == tm.halt_state:
            return center
        nxt = tm.transition.get((state_c, sym_c))
        if nxt is None:
            return center
        new_state, write, move = nxt
        if move == 0:
            return encode_head(write, new_state, Q)
        # Head leaves the centre cell and arrives at a neighbour next step.
        return write
    # Centre is a plain tape symbol.  Check left neighbour moving right first.
    sym_l, state_l, head_l = decode_ca_symbol(left, Q)
    if head_l and state_l != tm.halt_state:
        nxt = tm.transition.get((state_l, sym_l))
        if nxt is not None and nxt[2] == 1:
            return encode_head(sym_c, nxt[0], Q)
    sym_r, state_r, head_r = decode_ca_symbol(right, Q)
    if head_r and state_r != tm.halt_state:
        nxt = tm.transition.get((state_r, sym_r))
        if nxt is not None and nxt[2] == -1:
            return encode_head(sym_c, nxt[0], Q)
    return center


def tm_ca_evolve_ring(
    row: Sequence[int], tm: SingleTapeTM, steps: int
) -> Tuple[int, ...]:
    q = tm_ca_alphabet_size(tm)
    current = tuple(int(v) for v in row)
    for code in current:
        if not 0 <= code < q:
            raise ValueError("symbol outside TM CA alphabet")
    for _ in range(steps):
        n = len(current)
        current = tuple(
            tm_ca_local_rule(tm, current[(i - 1) % n], current[i], current[(i + 1) % n])
            for i in range(n)
        )
    return current


def tm_ca_decode_row(row: Sequence[int], tm: SingleTapeTM) -> Tuple[Word, int, int]:
    """Decode a valid CA row to ``(tape_symbols, head_position, state)``."""
    Q = tm.states
    tape: List[int] = []
    head = -1
    state = -1
    for i, code in enumerate(row):
        sym, st, has_head = decode_ca_symbol(code, Q)
        tape.append(sym)
        if has_head:
            if head != -1:
                raise ValueError("more than one head in CA row")
            head = i
            state = st
    if head == -1:
        raise ValueError("no head in CA row")
    return tuple(tape), head, state


def tm_config_to_ca_row(
    tape: Sequence[int], head: int, state: int, tm: SingleTapeTM
) -> Word:
    Q = tm.states
    row = list(int(v) for v in tape)
    for i, value in enumerate(row):
        if value not in (0, 1):
            raise ValueError("tape symbols must be 0/1")
    if not 0 <= head < len(row):
        raise ValueError("head outside tape")
    row[head] = encode_head(row[head], state, Q)
    return tuple(row)
