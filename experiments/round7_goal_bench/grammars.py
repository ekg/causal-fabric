"""Deterministic grammar-compressed initial rows for the Round-7 query benchmark."""

from __future__ import annotations

from dataclasses import dataclass

from .slp import SLP


@dataclass(frozen=True)
class GrammarRow:
    name: str
    slp: SLP
    root: int
    n: int
    family: str
    params: dict

    @property
    def g(self) -> int:
        return self.slp.node_count(self.root)

    @property
    def bits(self) -> dict:
        return self.slp.grammar_bits(self.root)


def balanced_concat(slp: SLP, nodes: list[int]) -> int:
    """Balanced binary concatenation of a non-empty list of roots."""
    if not nodes:
        raise ValueError("balanced_concat requires at least one node")
    level = list(nodes)
    while len(level) > 1:
        nxt = []
        for i in range(0, len(level), 2):
            if i + 1 < len(level):
                nxt.append(slp.cat(level[i], level[i + 1]))
            else:
                nxt.append(level[i])
        level = nxt
    return level[0]


def _finalize(name: str, slp: SLP, root: int, family: str, params: dict) -> GrammarRow:
    return GrammarRow(
        name=name,
        slp=slp,
        root=root,
        n=slp.length[root],
        family=family,
        params=params,
    )


def all_zero(n: int) -> GrammarRow:
    if n < 1:
        raise ValueError("n >= 1 required")
    slp = SLP()
    root = slp.repeat(slp.bit(0), n)
    return _finalize(f"all_zero_N{n}", slp, root, "all_zero", {"N": n})


def all_one(n: int) -> GrammarRow:
    if n < 1:
        raise ValueError("n >= 1 required")
    slp = SLP()
    root = slp.repeat(slp.bit(1), n)
    return _finalize(f"all_one_N{n}", slp, root, "all_one", {"N": n})


def periodic_01(n: int) -> GrammarRow:
    if n < 2 or n % 2 != 0:
        raise ValueError("periodic_01 requires even n >= 2")
    slp = SLP()
    block = slp.cat(slp.bit(0), slp.bit(1))
    root = slp.repeat(block, n // 2)
    return _finalize(
        f"periodic_01_N{n}", slp, root, "periodic_01", {"N": n, "period": 2}
    )


def single_seed(n: int, pos: int) -> GrammarRow:
    if n < 1:
        raise ValueError("n >= 1 required")
    if not (0 <= pos < n):
        raise IndexError("seed position outside [0,N)")
    slp = SLP()
    parts: list[int] = []
    if pos > 0:
        parts.append(slp.repeat(slp.bit(0), pos))
    parts.append(slp.bit(1))
    suffix = n - pos - 1
    if suffix > 0:
        parts.append(slp.repeat(slp.bit(0), suffix))
    root = slp.concat_all(parts)
    return _finalize(
        f"single_seed_N{n}_p{pos}",
        slp,
        root,
        "single_seed",
        {"N": n, "pos": pos},
    )


def thue_morse(depth: int) -> GrammarRow:
    if depth < 0:
        raise ValueError("depth >= 0 required")
    slp = SLP()
    if depth == 0:
        root = slp.bit(0)
        return _finalize(
            "thue_morse_k0", slp, root, "thue_morse", {"k": 0, "N": 1}
        )
    word = slp.bit(0)
    complement = slp.bit(1)
    for _ in range(depth):
        next_word = slp.cat(word, complement)
        next_complement = slp.cat(complement, word)
        word, complement = next_word, next_complement
    n = 1 << depth
    return _finalize(
        f"thue_morse_k{depth}", slp, word, "thue_morse", {"k": depth, "N": n}
    )


def fibonacci_lengths(k_max: int) -> list[int]:
    if k_max < 0:
        raise ValueError("k_max >= 0 required")
    lengths = [1]
    if k_max >= 1:
        lengths.append(2)
    while len(lengths) <= k_max:
        lengths.append(lengths[-1] + lengths[-2])
    return lengths


def fibonacci(k: int) -> GrammarRow:
    if k < 0:
        raise ValueError("k >= 0 required")
    lengths = fibonacci_lengths(k)
    slp = SLP()
    f0 = slp.bit(0)
    if k == 0:
        return _finalize("fibonacci_k0", slp, f0, "fibonacci", {"k": 0, "N": 1})
    f1 = slp.cat(slp.bit(0), slp.bit(1))
    if k == 1:
        return _finalize("fibonacci_k1", slp, f1, "fibonacci", {"k": 1, "N": 2})
    prev2, prev1 = f0, f1
    for _ in range(2, k + 1):
        cur = slp.cat(prev1, prev2)
        prev2, prev1 = prev1, cur
    return _finalize(
        f"fibonacci_k{k}",
        slp,
        prev1,
        "fibonacci",
        {"k": k, "N": lengths[k]},
    )


LCG_DEFAULT_SEED = 314159265


def lcg_bits(n: int, seed: int = LCG_DEFAULT_SEED) -> list[int]:
    state = seed & 0x7FFFFFFF
    bits: list[int] = []
    for _ in range(n):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        bits.append((state >> 16) & 1)
    return bits


def lcg_row(n: int, seed: int = LCG_DEFAULT_SEED) -> GrammarRow:
    if n < 1:
        raise ValueError("n >= 1 required")
    slp = SLP()
    leaves = [slp.bit(b) for b in lcg_bits(n, seed)]
    root = balanced_concat(slp, leaves)
    return _finalize(
        f"lcg_N{n}",
        slp,
        root,
        "lcg_uncompressed",
        {"N": n, "seed": seed},
    )
