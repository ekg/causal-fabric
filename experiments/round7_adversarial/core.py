"""Shared exact helpers for the Round-7 adversarial audit.

Contents:
  * elementary cellular automaton (ECA) local rules, ANF coefficients, ring
    evolution and additive Frobenius expansions;
  * an independent straight-line-program (SLP) implementation with exact
    random access / node-visit accounting;
  * finite deterministic Mealy machines, layered residual profiles, situation
    compatibility and exact maximum-clique lower bounds on time-invariant
    state counts.

No floating point, sampling, random numbers or timing is used for any
certificate.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import Any, Iterable, Mapping, Sequence


# ---------------------------------------------------------------------------
# Elementary cellular automata (Wolfram encoding from context.md)
# ---------------------------------------------------------------------------


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    """Single local value f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1."""
    return (rule >> (4 * l + 2 * c + h)) & 1


def rule_truth_table(rule: int) -> tuple[int, ...]:
    """Truth values in index order 4*l + 2*c + h."""
    return tuple(rule_bit(rule, l, c, h) for l in (0, 1) for c in (0, 1) for h in (0, 1))


def anf_coefficients(rule: int) -> tuple[int, ...]:
    """Mobius transform over GF(2): truth table -> ANF monomial bits.

    Index bit 2 is l, bit 1 is c, bit 0 is h.  Entry m is the coefficient of
    l^(l in m) c^(c in m) h^(h in m).
    """
    a = list(rule_truth_table(rule))
    for bit in (4, 2, 1):
        for m in range(8):
            if m & bit:
                a[m] ^= a[m ^ bit]
    return tuple(a)


def algebraic_degree(rule: int) -> int:
    a = anf_coefficients(rule)
    return max((m.bit_count() for m, v in enumerate(a) if v), default=0)


def is_affine_rule(rule: int) -> bool:
    return algebraic_degree(rule) <= 1


def is_linear_rule(rule: int) -> bool:
    """GF(2)-linear over rows: affine with zero constant term."""
    a = anf_coefficients(rule)
    return a[0] == 0 and all(v == 0 for m, v in enumerate(a) if m.bit_count() >= 2)


def affine_constant(rule: int) -> int:
    return anf_coefficients(rule)[0]


def linear_taps(rule: int) -> tuple[int, ...]:
    """Offsets (l=-1, c=0, h=+1) with nonzero linear coefficient.

    Raises ValueError unless the rule is GF(2)-linear (no constant term).
    """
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
    out = []
    for bits in product((0, 1), repeat=3):
        r = 0
        for l, c, h in product((0, 1), repeat=3):
            if (bits[0] & l) ^ (bits[1] & c) ^ (bits[2] & h):
                r |= 1 << (4 * l + 2 * c + h)
        out.append(r)
    return sorted(out)


def affine_rules() -> list[int]:
    return [r for r in range(256) if is_affine_rule(r)]


def evolve_ring(rule: int, x: int, width: int, steps: int = 1) -> int:
    """Direct exact evolution on a periodic ring of ``width`` bits."""
    if width < 1:
        raise ValueError("width must be positive")
    y = x
    for _ in range(steps):
        nxt = 0
        for i in range(width):
            l = (y >> ((i - 1) % width)) & 1
            c = (y >> i) & 1
            h = (y >> ((i + 1) % width)) & 1
            if rule_bit(rule, l, c, h):
                nxt |= 1 << i
        y = nxt
    return y


def evolve_open_zero(rule: int, x: int, width: int, steps: int = 1) -> int:
    """Direct exact evolution on an open interval with fixed 0 outside."""
    y = x
    mask = (1 << width) - 1
    for _ in range(steps):
        nxt = 0
        for i in range(width):
            l = (y >> (i - 1)) & 1 if i > 0 else 0
            c = (y >> i) & 1
            h = (y >> (i + 1)) & 1 if i + 1 < width else 0
            if rule_bit(rule, l, c, h):
                nxt |= 1 << i
        y = nxt & mask
    return y


def frobenius_offsets(rule: int, T: int) -> dict[int, int]:
    """Exact integer-offset coefficients of p(z)^T over GF(2).

    For a linear rule with local shifts ``taps``, Frobenius gives
    ``p(z)^T = prod_{b: bit_b(T)=1} sum_{a in taps} z^(a*2^b)``.
    Returns a dict offset -> 1 containing only odd-multiplicity offsets.
    T=0 returns ``{0: 1}`` (F^0 = identity), including for rule 0.
    """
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


def frobenius_offsets_ring(rule: int, T: int, width: int) -> dict[int, int]:
    """Reduce exact integer Frobenius offsets modulo ring width with parity."""
    coeff: dict[int, int] = {}
    for off in frobenius_offsets(rule, T):
        pos = off % width
        coeff[pos] = coeff.get(pos, 0) ^ 1
    return {p: 1 for p, v in sorted(coeff.items()) if v & 1}


def frobenius_poly_pow_ring(rule: int, T: int, width: int) -> dict[int, int]:
    """Fast exponentiation of p(z)^T mod (z^width - 1) over GF(2)."""
    if T < 0:
        raise ValueError("T must be nonnegative")
    taps = linear_taps(rule)
    base: dict[int, int] = {}
    for tap in taps:
        p = tap % width
        base[p] = base.get(p, 0) ^ 1
    base = {p: 1 for p, v in base.items() if v & 1}

    def mul(a: dict[int, int], b: dict[int, int]) -> dict[int, int]:
        out: dict[int, int] = {}
        for pa in a:
            for pb in b:
                p = (pa + pb) % width
                out[p] = out.get(p, 0) ^ 1
        return {p: 1 for p, v in out.items() if v & 1}

    result: dict[int, int] = {0: 1}
    e = T
    cur = base
    while e:
        if e & 1:
            result = mul(result, cur)
        cur = mul(cur, cur)
        e >>= 1
    return result


def ring_linear_result(rule: int, x: int, width: int, T: int) -> int:
    """Apply additive rule T steps on a ring using the Frobenius coefficient map."""
    coeff = frobenius_offsets_ring(rule, T, width)
    y = 0
    for out_pos in range(width):
        bit = 0
        for off in coeff:
            # y[out_pos] = XOR_off x[(out_pos + off) mod width]
            bit ^= (x >> ((out_pos + off) % width)) & 1
        if bit:
            y |= 1 << out_pos
    return y


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Straight-line programs (SLP) over the binary alphabet
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SLPRule:
    op: str  # "bit" or "cat"
    bit: int = 0
    left: int = -1
    right: int = -1


class SLP:
    """Binary concatenation SLP with rules numbered in creation order.

    Rule i may only reference symbols j < i.  Terminals count as one grammar
    symbol (the canonical convention matching Round 6).  The root defaults to
    the last rule but may be any symbol.
    """

    def __init__(self, rules: Sequence[SLPRule], root: int | None = None):
        self.rules: tuple[SLPRule, ...] = tuple(rules)
        if not self.rules:
            raise ValueError("empty SLP")
        for i, rule in enumerate(self.rules):
            if rule.op == "bit":
                if rule.bit not in (0, 1):
                    raise ValueError("terminal bit must be 0 or 1")
            elif rule.op == "cat":
                if not (0 <= rule.left < i and 0 <= rule.right < i):
                    raise ValueError(f"rule {i} references non-earlier symbol")
            else:
                raise ValueError(f"unknown rule op {rule.op}")
        self.root = len(self.rules) - 1 if root is None else root
        if not 0 <= self.root < len(self.rules):
            raise ValueError("root out of range")

    @classmethod
    def from_bits(cls, bits: Sequence[int]) -> "SLP":
        """Left-fold grammar for an explicit bit word (bounded input)."""
        bits = tuple(int(b) & 1 for b in bits)
        if not bits:
            raise ValueError("empty word")
        rules = [SLPRule("bit", bit=bits[0])]
        cur = 0
        for b in bits[1:]:
            rules.append(SLPRule("bit", bit=b))
            leaf = len(rules) - 1
            rules.append(SLPRule("cat", left=cur, right=leaf))
            cur = len(rules) - 1
        return cls(rules, root=cur)

    @classmethod
    def doubling_chain(cls, g: int, terminal_bit: int = 0) -> "SLP":
        """g-symbol chain X0=bit, Xi=Xi-1 Xi-1; length 2^(g-1), depth g."""
        if g < 1:
            raise ValueError("g must be positive")
        rules = [SLPRule("bit", bit=terminal_bit)]
        for i in range(1, g):
            rules.append(SLPRule("cat", left=i - 1, right=i - 1))
        return cls(rules, root=g - 1)

    @classmethod
    def dyadic_from_bits(cls, bits: Sequence[int]) -> "SLP":
        """Hash-consed dyadic grammar; terminal symbols are shared."""
        bits = tuple(int(b) & 1 for b in bits)
        if not bits:
            raise ValueError("empty word")
        rules: list[SLPRule] = []
        term_id: dict[int, int] = {}

        def bit_node(b: int) -> int:
            if b not in term_id:
                term_id[b] = len(rules)
                rules.append(SLPRule("bit", bit=b))
            return term_id[b]

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                return bit_node(bits[lo])
            mid = (lo + hi) // 2
            left = build(lo, mid)
            right = build(mid, hi)
            rules.append(SLPRule("cat", left=left, right=right))
            return len(rules) - 1

        root = build(0, len(bits))
        return cls(rules, root=root)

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

    def expand(self, max_len: int = 200_000) -> tuple[int, ...]:
        if self.length > max_len:
            raise ValueError("expansion exceeds bounded max_len")
        memo: dict[int, tuple[int, ...]] = {}

        def rec(i: int) -> tuple[int, ...]:
            if i in memo:
                return memo[i]
            rule = self.rules[i]
            if rule.op == "bit":
                out = (rule.bit,)
            else:
                out = rec(rule.left) + rec(rule.right)
            memo[i] = out
            return out

        return rec(self.root)

    def access(self, pos: int) -> tuple[int, int]:
        """Return (bit, inspected_node_count) with no string expansion."""
        if not 0 <= pos < self.length:
            raise IndexError(pos)
        i = self.root
        p = pos
        visits = 0
        while True:
            visits += 1
            rule = self.rules[i]
            if rule.op == "bit":
                return rule.bit, visits
            left_len = self._length_of(rule.left)
            if p < left_len:
                i = rule.left
            else:
                p -= left_len
                i = rule.right

    def _length_of(self, i: int) -> int:
        # Cached lengths tuple computed lazily at first call.
        cache = getattr(self, "_len_cache", None)
        if cache is None:
            cache = self.lengths()
            self._len_cache = cache
        return cache[i]

    def reachable_nodes(self) -> tuple[int, ...]:
        seen: set[int] = set()
        stack = [self.root]
        while stack:
            i = stack.pop()
            if i in seen:
                continue
            seen.add(i)
            rule = self.rules[i]
            if rule.op == "cat":
                stack.append(rule.left)
                stack.append(rule.right)
        return tuple(sorted(seen))

    def program_bits(
        self,
        *,
        opcode_bits: int = 2,
        terminal_value_bits: int = 1,
        include_root: bool = True,
        include_length_header: bool = False,
    ) -> dict[str, int]:
        """Exact declared bit encoding of this grammar.

        Child references use ``ceil_log2(node_count)`` bits (at least 1).
        Terminals need opcode + value; concatenations need opcode + 2 refs.
        """
        g = len(self.rules)
        ref = max(1, ceil_log2(g))
        node_bits = 0
        for rule in self.rules:
            if rule.op == "bit":
                node_bits += opcode_bits + terminal_value_bits
            else:
                node_bits += opcode_bits + 2 * ref
        root_bits = ref if include_root else 0
        length_header = ceil_log2(self.length + 1) if include_length_header else 0
        total = node_bits + root_bits + length_header
        return {
            "node_count": g,
            "ref_bits": ref,
            "node_bits": node_bits,
            "root_bits": root_bits,
            "length_header_bits": length_header,
            "program_bits": total,
            "expanded_length": self.length,
            "bits_per_symbol": total // g,
        }


def max_slp_expansion(g: int) -> int:
    """Maximum root length of a g-symbol binary SLP counting terminals.

    Induction: an entry at index i has length at most 2^i; root index g-1
    gives 2^(g-1), attained by the doubling chain.
    """
    if g < 1:
        raise ValueError("g must be positive")
    return 1 << (g - 1)


# ---------------------------------------------------------------------------
# Finite deterministic Mealy machines and layered residuals
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Machine:
    states: tuple[int, ...]
    inputs: tuple[int, ...]
    outputs: tuple[int, ...]
    delta: tuple[tuple[int, int, int], ...]
    lam: tuple[tuple[int, int, int], ...]
    initial: tuple[int, ...]

    def _tables(self) -> tuple[dict[tuple[int, int], int], dict[tuple[int, int], int]]:
        d = {(s, a): t for s, a, t in self.delta}
        o = {(s, a): b for s, a, b in self.lam}
        for s in self.states:
            for a in self.inputs:
                if (s, a) not in d or (s, a) not in o:
                    raise ValueError(f"machine incomplete at ({s},{a})")
        return d, o

    def next_state(self, s: int, a: int) -> int:
        for ss, aa, t in self.delta:
            if ss == s and aa == a:
                return t
        raise KeyError((s, a))

    def output(self, s: int, a: int) -> int:
        for ss, aa, b in self.lam:
            if ss == s and aa == a:
                return b
        raise KeyError((s, a))


def words_over(alphabet: Sequence[int], length: int) -> list[tuple[int, ...]]:
    if length == 0:
        return [()]
    out: list[tuple[int, ...]] = [()]
    for _ in range(length):
        out = [w + (a,) for w in out for a in alphabet]
    return out


def run_machine(machine: Machine, start: int, word: Sequence[int]) -> tuple[tuple[int, ...], int]:
    """Return (output trace, final state) starting from a state."""
    s = start
    outs: list[int] = []
    for a in word:
        outs.append(machine.output(s, a))
        s = machine.next_state(s, a)
    return tuple(outs), s


def reachable_layers(machine: Machine, horizon: int) -> list[tuple[int, ...]]:
    d, _ = machine._tables()
    layers: list[tuple[int, ...]] = [tuple(sorted(set(machine.initial)))]
    for _ in range(horizon):
        nxt = {d[(s, a)] for s in layers[-1] for a in machine.inputs}
        layers.append(tuple(sorted(nxt)))
    return layers


@lru_cache(maxsize=None)
def _residual_tree_cached(
    delta: tuple[tuple[int, int, int], ...],
    lam: tuple[tuple[int, int, int], ...],
    inputs: tuple[int, ...],
    s: int,
    rem: int,
) -> tuple[Any, ...]:
    if rem == 0:
        return ()
    d = {(ss, aa): t for ss, aa, t in delta}
    o = {(ss, aa): b for ss, aa, b in lam}
    return tuple(
        (o[(s, a)], _residual_tree_cached(delta, lam, inputs, d[(s, a)], rem - 1))
        for a in inputs
    )


def residual(machine: Machine, s: int, rem: int) -> tuple[Any, ...]:
    return _residual_tree_cached(machine.delta, machine.lam, machine.inputs, s, rem)


def layered_profile(machine: Machine, horizon: int) -> dict[str, Any]:
    """Exact free-clock layered residual profile."""
    layers = reachable_layers(machine, horizon)
    q_t: list[int] = []
    for t in range(horizon + 1):
        rem = horizon - t
        trees = {residual(machine, s, rem) for s in layers[t]}
        q_t.append(len(trees))
    q = max(q_t)
    return {
        "horizon": horizon,
        "layers": [list(layer) for layer in layers],
        "q_t": q_t,
        "q": q,
        "bits": ceil_log2(q),
        "q_T": q_t[-1],
    }


def check_valid_with_map(
    source: Machine, repl: Machine, initial_map: Mapping[int, int], horizon: int
) -> dict[str, Any]:
    mismatches = []
    checked = 0
    for s0 in source.initial:
        if s0 not in initial_map:
            mismatches.append({"missing_initial": s0})
            continue
        u0 = initial_map[s0]
        for length in range(horizon + 1):
            for word in words_over(source.inputs, length):
                want, _ = run_machine(source, s0, word)
                got, _ = run_machine(repl, u0, word)
                checked += 1
                if want != got:
                    mismatches.append(
                        {"s0": s0, "u0": u0, "word": list(word), "want": list(want), "got": list(got)}
                    )
    return {"checked": checked, "mismatches": mismatches, "ok": not mismatches}


def situations(machine: Machine, horizon: int) -> list[dict[str, Any]]:
    """Reachable situations (t, state) with an output still to be read, t<T."""
    layers = reachable_layers(machine, horizon)
    out = []
    for t in range(horizon):
        for s in layers[t]:
            out.append({"layer": t, "state": s, "remaining": horizon - t})
    return out


def situation_incompatible(machine: Machine, a: Mapping[str, Any], b: Mapping[str, Any]) -> bool:
    """Whether two situations cannot be the same state of a valid replacement.

    They are compared on all continuation words of length at most the smaller
    remaining horizon, i.e. their common residual words.
    """
    rem = min(int(a["remaining"]), int(b["remaining"]))
    return residual(machine, int(a["state"]), rem) != residual(machine, int(b["state"]), rem)


def max_clique_size(adj: Sequence[int]) -> int:
    """Exact maximum clique size for a graph with at most ~25 vertices."""
    n = len(adj)
    best = 0

    def expand(candidates: int, size: int) -> None:
        nonlocal best
        if size + candidates.bit_count() <= best:
            return
        if candidates == 0:
            best = max(best, size)
            return
        # Pivot: choose vertex with maximum degree in candidates.
        c = candidates
        pivot = -1
        pivot_deg = -1
        while c:
            v = (c & -c).bit_length() - 1
            c &= c - 1
            deg = (adj[v] & candidates).bit_count()
            if deg > pivot_deg:
                pivot_deg = deg
                pivot = v
        branch = candidates & ~adj[pivot] if pivot >= 0 else candidates
        while branch:
            v = (branch & -branch).bit_length() - 1
            branch &= branch - 1
            expand(candidates & adj[v], size + 1)
            candidates &= ~(1 << v)

    expand((1 << n) - 1, 0)
    return best


def situation_incompatibility_audit(machine: Machine, horizon: int) -> dict[str, Any]:
    sits = situations(machine, horizon)
    n = len(sits)
    adj = [0] * n
    incompatible_pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            if situation_incompatible(machine, sits[i], sits[j]):
                adj[i] |= 1 << j
                adj[j] |= 1 << i
                incompatible_pairs += 1
    clique = max_clique_size(adj)
    return {
        "horizon": horizon,
        "situations": sits,
        "n_situations": n,
        "incompatible_pairs": incompatible_pairs,
        "max_incompatible_clique": clique,
        "lower_bound_time_invariant_states": clique,
    }


def reachable_states_after_steps(machine: Machine, initial_map: Mapping[int, int], steps: int) -> set[int]:
    layers = [set(initial_map.values())]
    for _ in range(steps):
        nxt: set[int] = set()
        for s in layers[-1]:
            for a in machine.inputs:
                nxt.add(machine.next_state(s, a))
        layers.append(nxt)
    return set().union(*layers)


def serialize_machine(machine: Machine) -> dict[str, Any]:
    return {
        "states": list(machine.states),
        "inputs": list(machine.inputs),
        "outputs": list(machine.outputs),
        "delta": [list(x) for x in machine.delta],
        "lam": [list(x) for x in machine.lam],
        "initial": list(machine.initial),
    }
