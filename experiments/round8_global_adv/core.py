"""Independent exact helpers for the Round-8 global adversarial audit (lane X1).

Everything here is an exact integer, Boolean, GF(2), or finite-table
computation on bounded objects.  No floating point, sampling, randomness,
wall-clock timing, or asymptotic fit is used as certificate evidence.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Iterable, Sequence


# ---------------------------------------------------------------------------
# Elementary cellular automata (convention from context.md)
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, high: int) -> int:
    """f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1."""
    return (rule >> (4 * left + 2 * center + high)) & 1


def truth_table(rule: int) -> tuple[int, ...]:
    return tuple(rule_bit(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1))


def anf_coefficients(rule: int) -> tuple[int, ...]:
    """Mobius transform truth table -> ANF coefficients, index bit2=l, bit1=c, bit0=h."""
    a = list(truth_table(rule))
    for bit in (4, 2, 1):
        for m in range(8):
            if m & bit:
                a[m] ^= a[m ^ bit]
    return tuple(a)


def algebraic_degree(rule: int) -> int:
    return max((m.bit_count() for m, v in enumerate(anf_coefficients(rule)) if v), default=0)


def is_linear_rule(rule: int) -> bool:
    a = anf_coefficients(rule)
    return a[0] == 0 and all(v == 0 for m, v in enumerate(a) if m.bit_count() >= 2)


def is_affine_rule(rule: int) -> bool:
    return algebraic_degree(rule) <= 1


def linear_taps(rule: int) -> tuple[int, ...]:
    """Offsets among (-1, 0, +1) with nonzero linear ANF coefficient."""
    if not is_linear_rule(rule):
        raise ValueError(f"rule {rule} is not GF(2)-linear")
    a = anf_coefficients(rule)
    taps: list[int] = []
    if a[4]:
        taps.append(-1)
    if a[2]:
        taps.append(0)
    if a[1]:
        taps.append(1)
    return tuple(taps)


def additive_rules() -> list[int]:
    out: list[int] = []
    for lc, cc, hc in product((0, 1), repeat=3):
        r = 0
        for l, c, h in product((0, 1), repeat=3):
            if (lc & l) ^ (cc & c) ^ (hc & h):
                r |= 1 << (4 * l + 2 * c + h)
        out.append(r)
    return sorted(out)


def affine_rules() -> list[int]:
    return [r for r in range(256) if is_affine_rule(r)]


def reflect_rule(rule: int) -> int:
    """Mirror rule f^R(l,c,h) = f(h,c,l)."""
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        if rule_bit(rule, h, c, l):
            out |= 1 << (4 * l + 2 * c + h)
    return out


def complement_rule(rule: int) -> int:
    """Color-complement rule f^C(l,c,h) = 1 - f(1-l,1-c,1-h)."""
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        if 1 - rule_bit(rule, 1 - l, 1 - c, 1 - h):
            out |= 1 << (4 * l + 2 * c + h)
    return out


def rule_orbit(rule: int) -> list[int]:
    seen = {rule}
    stack = [rule]
    while stack:
        r = stack.pop()
        for nxt in (reflect_rule(r), complement_rule(r)):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return sorted(seen)


def evolve_ring(row: Sequence[int], rule: int, steps: int) -> tuple[int, ...]:
    """Direct exact synchronous evolution on a periodic ring."""
    cur = tuple(int(b) & 1 for b in row)
    if not cur:
        raise ValueError("empty row")
    n = len(cur)
    for _ in range(steps):
        cur = tuple(
            rule_bit(rule, cur[(i - 1) % n], cur[i], cur[(i + 1) % n]) for i in range(n)
        )
    return cur


def evolve_open(row: Sequence[int], rule: int, steps: int) -> tuple[int, ...]:
    """Exact evolution on a fixed finite interval with zero outside at every step."""
    cur = tuple(int(b) & 1 for b in row)
    if not cur:
        raise ValueError("empty row")
    n = len(cur)
    for _ in range(steps):
        cur = tuple(
            rule_bit(
                rule,
                cur[i - 1] if i > 0 else 0,
                cur[i],
                cur[i + 1] if i + 1 < n else 0,
            )
            for i in range(n)
        )
    return cur


def evolve_line_zero(row: Sequence[int], rule: int, steps: int) -> tuple[int, ...]:
    """Exact zero-background infinite-line values on the original cell window.

    The initial row occupies sites [0, n-1]; all other infinite-line sites start
    at 0.  After T steps only sites within distance T of the window can be
    nonzero, so a finite window [-T, n-1+T] is exact for the requested cells.
    """
    cur = tuple(int(b) & 1 for b in row)
    if not cur:
        raise ValueError("empty row")
    n = len(cur)
    lo, hi = 0, n - 1
    table = {i: cur[i] for i in range(n)}
    for _ in range(steps):
        lo -= 1
        hi += 1
        nxt = {}
        for i in range(lo, hi + 1):
            nxt[i] = rule_bit(
                rule, table.get(i - 1, 0), table.get(i, 0), table.get(i + 1, 0)
            )
        table = nxt
    return tuple(table[i] for i in range(n))


def ring_poly(rule: int, width: int, T: int) -> tuple[int, ...]:
    """Sorted support of p(z)^T mod (z^width - 1) over GF(2), by binary exponentiation."""
    if T < 0:
        raise ValueError("T must be nonnegative")
    taps = linear_taps(rule)
    base: dict[int, int] = {}
    for tap in taps:
        pos = tap % width
        base[pos] = base.get(pos, 0) ^ 1
    base = {p: 1 for p, v in base.items() if v & 1}

    def mul(a: dict[int, int], b: dict[int, int]) -> dict[int, int]:
        out: dict[int, int] = {}
        for pa in a:
            for pb in b:
                p = (pa + pb) % width
                out[p] = out.get(p, 0) ^ 1
        return {p: 1 for p, v in out.items() if v & 1}

    result: dict[int, int] = {0: 1}
    cur = base
    e = T
    while e:
        if e & 1:
            result = mul(result, cur)
        cur = mul(cur, cur)
        e >>= 1
    return tuple(sorted(result))


def apply_ring_coeffs(
    coeffs: Sequence[int], row: Sequence[int], index: int | None = None
) -> tuple[int, ...] | int:
    """y_i = XOR_{off in coeffs} row[(i+off) mod N]."""
    n = len(row)
    if index is not None:
        bit = 0
        for off in coeffs:
            bit ^= int(row[(index + off) % n]) & 1
        return bit
    out = []
    for i in range(n):
        bit = 0
        for off in coeffs:
            bit ^= int(row[(i + off) % n]) & 1
        out.append(bit)
    return tuple(out)


def frobenius_offsets(rule: int, T: int) -> dict[int, int]:
    """Integer-offset coefficients of p(z)^T over GF(2) (no ring reduction)."""
    if T < 0:
        raise ValueError("T must be nonnegative")
    taps = linear_taps(rule)
    if T == 0:
        return {0: 1}
    coeff: dict[int, int] = {0: 1}
    for b in range(T.bit_length()):
        if (T >> b) & 1:
            nxt: dict[int, int] = {}
            for off in coeff:
                for tap in taps:
                    o = off + (tap << b)
                    nxt[o] = nxt.get(o, 0) ^ 1
            coeff = {o: 1 for o, v in nxt.items() if v & 1}
            if not coeff:
                break
    return coeff


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Straight-line programs (terminals counted as grammar symbols)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLPRule:
    op: str  # "bit" or "cat"
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP:
    """Binary concatenation SLP; rule i references only j < i; terminals counted."""

    def __init__(self, rules: Sequence[SLPRule], root: int | None = None):
        self.rules = tuple(rules)
        if not self.rules:
            raise ValueError("empty SLP")
        for i, rule in enumerate(self.rules):
            if rule.op == "bit":
                if rule.bit not in (0, 1):
                    raise ValueError("terminal bit must be 0 or 1")
            elif rule.op == "cat":
                if not (0 <= rule.left < i and 0 <= rule.right < i):
                    raise ValueError(f"rule {i} has invalid child reference")
            else:
                raise ValueError(f"unknown op {rule.op!r}")
        self.root = len(self.rules) - 1 if root is None else root
        if not 0 <= self.root < len(self.rules):
            raise ValueError("root out of range")

    def lengths(self) -> tuple[int, ...]:
        out: list[int] = []
        for rule in self.rules:
            if rule.op == "bit":
                out.append(1)
            else:
                out.append(out[rule.left] + out[rule.right])
        return tuple(out)

    @property
    def length(self) -> int:
        return self.lengths()[self.root]

    @property
    def nodes(self) -> int:
        return len(self.rules)

    def reachable(self) -> tuple[int, ...]:
        seen: set[int] = set()
        stack = [self.root]
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            r = self.rules[i]
            if r.op == "cat":
                stack.extend((r.left, r.right))
        return tuple(sorted(seen))

    def expand(self, max_len: int = 200_000) -> tuple[int, ...]:
        if self.length > max_len:
            raise ValueError("expansion exceeds bound")
        memo: dict[int, tuple[int, ...]] = {}

        def rec(i: int) -> tuple[int, ...]:
            if i in memo:
                return memo[i]
            r = self.rules[i]
            out = (r.bit,) if r.op == "bit" else rec(r.left) + rec(r.right)
            memo[i] = out
            return out

        return rec(self.root)

    def access(self, pos: int) -> tuple[int, int]:
        """Return (bit, node visits) without expanding."""
        if not 0 <= pos < self.length:
            raise IndexError(pos)
        lens = self.lengths()
        i = self.root
        visits = 0
        while True:
            visits += 1
            r = self.rules[i]
            if r.op == "bit":
                return r.bit, visits
            if pos < lens[r.left]:
                i = r.left
            else:
                pos -= lens[r.left]
                i = r.right

    def dyadic_scope(self) -> dict[str, object]:
        """Inspect the recursive equal-halves precondition used by dyadic fast paths."""
        lens = self.lengths()
        ok_cache: dict[int, bool] = {}

        def rec(i: int) -> bool:
            if i in ok_cache:
                return ok_cache[i]
            r = self.rules[i]
            if r.op == "bit":
                ok_cache[i] = True
                return True
            good = (lens[r.left] == lens[r.right]) and rec(r.left) and rec(r.right)
            ok_cache[i] = good
            return good

        def first_failure(i: int) -> dict[str, int] | None:
            r = self.rules[i]
            if r.op == "bit":
                return None
            if lens[r.left] != lens[r.right]:
                return {
                    "node": i,
                    "left_length": lens[r.left],
                    "right_length": lens[r.right],
                }
            return first_failure(r.left) or first_failure(r.right)

        n = self.length
        is_pow2 = n > 0 and (n & (n - 1)) == 0
        failure = first_failure(self.root)
        return {
            "dyadic": failure is None and is_pow2,
            "root_length": n,
            "root_length_power_of_two": is_pow2,
            "first_unequal_split": failure,
        }

    def program_bits(self) -> dict[str, int]:
        """Declared bit serialization: 2-bit opcode, 1-bit terminal, ceil-log refs."""
        g = self.nodes
        ref = max(1, ceil_log2(g))
        node_bits = 0
        for r in self.rules:
            if r.op == "bit":
                node_bits += 2 + 1
            else:
                node_bits += 2 + 2 * ref
        root_bits = ref
        length_header = ceil_log2(self.length + 1)
        total = node_bits + root_bits + length_header
        return {
            "node_count": g,
            "ref_bits": ref,
            "node_bits": node_bits,
            "root_bits": root_bits,
            "length_header_bits": length_header,
            "program_bits": total,
            "expanded_length": self.length,
        }

    @classmethod
    def doubling_chain(cls, g: int, bit: int = 0) -> "SLP":
        if g < 1:
            raise ValueError("g must be positive")
        rules = [SLPRule("bit", bit=bit)]
        for i in range(1, g):
            rules.append(SLPRule("cat", left=i - 1, right=i - 1))
        return cls(rules, root=g - 1)

    @classmethod
    def balanced_from_bits(cls, bits: Sequence[int]) -> "SLP":
        bits = tuple(int(b) & 1 for b in bits)
        if not bits:
            raise ValueError("empty word")
        rules: list[SLPRule] = []
        term: dict[int, int] = {}

        def bit_node(b: int) -> int:
            if b not in term:
                term[b] = len(rules)
                rules.append(SLPRule("bit", bit=b))
            return term[b]

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return bit_node(bits[lo])
            mid = (lo + hi) // 2
            left = build(lo, mid)
            right = build(mid, hi)
            rules.append(SLPRule("cat", left=left, right=right))
            return len(rules) - 1

        return cls(rules, root=build(0, len(bits)))

    @classmethod
    def periodic_block_repeat(cls, block: Sequence[int], doublings: int) -> "SLP":
        """Hash-consed balanced SLP for the block, then doublings copies."""
        base = cls.balanced_from_bits(block)
        rules = list(base.rules)
        root = base.root
        for _ in range(doublings):
            rules.append(SLPRule("cat", left=root, right=root))
            root = len(rules) - 1
        return cls(rules, root=root)


@lru_cache(maxsize=None)
def ring_cycle_stats(block: tuple[int, ...], rule: int) -> tuple[int, int]:
    """(preperiod, period) of a p-periodic row evolved on the p-ring."""
    seen: dict[tuple[int, ...], int] = {}
    state = tuple(block)
    step = 0
    while state not in seen:
        seen[state] = step
        state = evolve_ring(state, rule, 1)
        step += 1
    pre = seen[state]
    return pre, step - pre


def cycle_reduce(block: Sequence[int], rule: int, T: int, index: int) -> int:
    """Exact p-ring prediction at binary T via functional-graph cycle reduction."""
    pre, per = ring_cycle_stats(tuple(block), rule)
    if T < pre:
        steps = T
    else:
        steps = pre + (T - pre) % per
    row = evolve_ring(tuple(block), rule, steps)
    return row[index % len(block)]


def repeat_row(block: Sequence[int], copies: int) -> tuple[int, ...]:
    return tuple(block) * copies
