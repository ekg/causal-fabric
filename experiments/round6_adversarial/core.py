"""Exact shared helpers for the Round-6 lane-10 adversarial audit.

All computations are exact integers, GF(2) bits, or ``fractions.Fraction``
rationals.  This module is self-contained; it does not import any Round-6
sibling lane.  Round-4 fixtures are imported only as explicit tables and are
re-verified independently by the audit modules.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from typing import Any, Callable, Hashable, Iterable, Mapping, Sequence

Word = tuple[int, ...]


def ceil_log2(n: int) -> int:
    if n < 1:
        raise ValueError("ceil_log2 expects a positive count")
    return 0 if n == 1 else (n - 1).bit_length()


def words_over(alphabet: Sequence[Any], max_len: int) -> list[tuple[Any, ...]]:
    out: list[tuple[Any, ...]] = [()]
    for length in range(1, max_len + 1):
        out.extend(product(alphabet, repeat=length))
    return out


# ---------------------------------------------------------------------------
# Deterministic Mealy response trees (open loop, full inputs/outputs)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Mealy:
    """Total deterministic Mealy machine with labelled states and singleton init."""

    name: str
    states: tuple[Hashable, ...]
    inputs: tuple[Hashable, ...]
    outputs: tuple[Hashable, ...]
    delta: Mapping[tuple[Hashable, Hashable], Hashable]
    lam: Mapping[tuple[Hashable, Hashable], Hashable]
    initial: Hashable

    def step(self, s: Hashable, a: Hashable) -> tuple[Hashable, Hashable]:
        return self.delta[(s, a)], self.lam[(s, a)]


def validate_mealy(m: Mealy) -> None:
    S, A, O = set(m.states), set(m.inputs), set(m.outputs)
    if m.initial not in S:
        raise ValueError(f"{m.name}: initial not in states")
    for s in S:
        for a in A:
            if (s, a) not in m.delta or (s, a) not in m.lam:
                raise ValueError(f"{m.name}: missing ({s},{a})")
            if m.delta[(s, a)] not in S or m.lam[(s, a)] not in O:
                raise ValueError(f"{m.name}: bad table entry")


def response_from_mealy(
    m: Mealy, horizon: int, alphabet: Sequence[Any] | None = None
) -> dict[tuple[Any, ...], tuple[Any, ...]]:
    """Map every input word of length 1..horizon to its output trace."""
    validate_mealy(m)
    if alphabet is None:
        alphabet = m.inputs
    resp: dict[tuple[Any, ...], tuple[Any, ...]] = {(): ()}
    for length in range(1, horizon + 1):
        for w in product(alphabet, repeat=length):
            s = m.initial
            out = []
            for a in w:
                s, b = m.step(s, a)
                out.append(b)
            resp[w] = tuple(out)
    return resp


def response_from_tree_map(
    outputs_by_word: Mapping[tuple[Any, ...], Any],
    alphabet: Sequence[Any],
    horizon: int,
) -> dict[tuple[Any, ...], tuple[Any, ...]]:
    """Build a full response map from per-word *last output* assignments.

    ``outputs_by_word[w]`` is the output emitted on the final step of word ``w``
    (length 1..horizon); traces are accumulated from prefixes.
    """
    resp: dict[tuple[Any, ...], tuple[Any, ...]] = {(): ()}
    for length in range(1, horizon + 1):
        for w in product(alphabet, repeat=length):
            if w not in outputs_by_word:
                raise KeyError(f"missing output for word {w}")
            resp[w] = resp[w[:-1]] + (outputs_by_word[w],)
    return resp


def _suffix_trace(
    resp: Mapping[tuple[Any, ...], tuple[Any, ...]],
    prefix: tuple[Any, ...],
    continuation: tuple[Any, ...],
) -> tuple[Any, ...]:
    full = prefix + continuation
    return resp[full][len(prefix) :]


def residual_tree_key(
    resp: Mapping[tuple[Any, ...], tuple[Any, ...]],
    prefix: tuple[Any, ...],
    alphabet: Sequence[Any],
    horizon: int,
) -> Any:
    """Canonical nested tuple for the residual output tree after ``prefix``."""
    remaining = horizon - len(prefix)
    if remaining == 0:
        return ()
    children = []
    for a in alphabet:
        out = resp[prefix + (a,)][-1]
        nxt = residual_tree_key(resp, prefix + (a,), alphabet, horizon)
        children.append((a, out, nxt))
    return tuple(children)


def layered_profile(
    resp: Mapping[tuple[Any, ...], tuple[Any, ...]],
    alphabet: Sequence[Any],
    horizon: int,
) -> dict[str, Any]:
    """Distinct residual counts q_t at each layer t=0..horizon."""
    q: list[int] = []
    for t in range(horizon + 1):
        keys = {
            residual_tree_key(resp, w, alphabet, horizon)
            for w in product(alphabet, repeat=t)
        }
        q.append(len(keys))
    return {
        "horizon": horizon,
        "q_by_layer": q,
        "max_q": max(q),
        "layered_states": max(q),
        "layered_bits": ceil_log2(max(q)),
        "sum_q": sum(q),
    }


def _compatible_nodes(
    resp: Mapping[tuple[Any, ...], tuple[Any, ...]],
    u: tuple[Any, ...],
    v: tuple[Any, ...],
    alphabet: Sequence[Any],
    horizon: int,
) -> bool:
    ru, rv = horizon - len(u), horizon - len(v)
    r = min(ru, rv)
    for length in range(1, r + 1):
        for w in product(alphabet, repeat=length):
            if _suffix_trace(resp, u, w) != _suffix_trace(resp, v, w):
                return False
    return True


def time_invariant_min_states(
    resp: Mapping[tuple[Any, ...], tuple[Any, ...]],
    alphabet: Sequence[Any],
    horizon: int,
    max_nodes_partition: int = 9,
) -> dict[str, Any]:
    """Exact minimum states of a stationary Mealy machine matching depth T.

    Occurrence semantics: every prefix word of length <= T is a distinct tree
    node; nodes may be merged into a replacement state when they are
    compatible and closed under every input.  Identical residual trees at
    different occurrences may still map to different states (occurrence
    splitting), so one must not collapse prefixes by residual key.
    """
    nodes: list[tuple[Any, ...]] = [()]
    for length in range(1, horizon + 1):
        nodes.extend(product(alphabet, repeat=length))
    if len(nodes) > max_nodes_partition:
        raise ValueError("node count exceeds bounded exact partition solver")
    depth = {w: len(w) for w in nodes}
    children: dict[tuple[Any, ...], dict[Any, tuple[Any, ...]]] = {}
    out_edge: dict[tuple[Any, ...], dict[Any, Any]] = {}
    for w in nodes:
        if len(w) < horizon:
            children[w] = {a: w + (a,) for a in alphabet}
            out_edge[w] = {a: resp[w + (a,)][-1] for a in alphabet}
    compat: dict[tuple[tuple[Any, ...], tuple[Any, ...]], bool] = {}
    for i, u in enumerate(nodes):
        for v in nodes[i:]:
            r = min(horizon - len(u), horizon - len(v))
            ok = True
            for length in range(1, r + 1):
                for w in product(alphabet, repeat=length):
                    if _suffix_trace(resp, u, w) != _suffix_trace(resp, v, w):
                        ok = False
                        break
                if not ok:
                    break
            compat[(u, v)] = ok
            compat[(v, u)] = ok

    best_k: int | None = None
    best_blocks: list[list[tuple[Any, ...]]] | None = None
    assign: dict[tuple[Any, ...], int] = {}

    def valid_partition(nblocks: int) -> bool:
        blocks: list[list[tuple[Any, ...]]] = [[] for _ in range(nblocks)]
        for w, b in assign.items():
            blocks[b].append(w)
        for block in blocks:
            for i in range(len(block)):
                for j in range(i + 1, len(block)):
                    if not compat[(block[i], block[j])]:
                        return False
        node_block = dict(assign)
        for block in blocks:
            for a in alphabet:
                targets = {
                    node_block[children[w][a]]
                    for w in block
                    if len(w) < horizon
                }
                if len(targets) > 1:
                    return False
        return True

    def dfs(idx: int, nblocks: int) -> None:
        nonlocal best_k, best_blocks
        if best_k is not None and nblocks >= best_k:
            return
        if idx == len(nodes):
            if valid_partition(nblocks):
                best_k = nblocks
                blocks: list[list[tuple[Any, ...]]] = [[] for _ in range(nblocks)]
                for w, b in assign.items():
                    blocks[b].append(w)
                best_blocks = [list(b) for b in blocks]
            return
        u = nodes[idx]
        for b in range(nblocks):
            if any(not compat[(u, m)] for m, bb in assign.items() if bb == b):
                continue
            assign[u] = b
            dfs(idx + 1, nblocks)
            del assign[u]
        if best_k is None or nblocks + 1 < best_k:
            assign[u] = nblocks
            dfs(idx + 1, nblocks + 1)
            del assign[u]

    dfs(0, 0)
    if best_k is None or best_blocks is None:
        raise AssertionError("no partition found; canonical residual machine exists")
    # Construct and verify a replacement machine on the partition blocks.
    node_block = {w: b for b, block in enumerate(best_blocks) for w in block}
    delta: dict[tuple[int, Any], int] = {}
    lam: dict[tuple[int, Any], Any] = {}
    for b, block in enumerate(best_blocks):
        for a in alphabet:
            targets = {
                node_block[children[w][a]] for w in block if len(w) < horizon
            }
            assert len(targets) <= 1
            if targets:
                delta[(b, a)] = next(iter(targets))
                outs = {out_edge[w][a] for w in block if len(w) < horizon}
                assert len(outs) == 1
                lam[(b, a)] = next(iter(outs))
            else:
                delta[(b, a)] = 0
                lam[(b, a)] = next(iter(resp[(alphabet[0],)])) if horizon >= 1 else 0
    init_state = node_block[()]
    for length in range(1, horizon + 1):
        for w in product(alphabet, repeat=length):
            s = init_state
            out = []
            for a in w:
                out.append(lam[(s, a)])
                s = delta[(s, a)]
            assert tuple(out) == resp[w], (w, tuple(out), resp[w])
    return {
        "horizon": horizon,
        "ti_min_states": best_k,
        "ti_min_bits": ceil_log2(best_k),
        "ti_blocks": [["".join(map(str, w)) for w in block] for block in best_blocks],
        "node_count": len(nodes),
        "replacement_delta": {f"{s}|{a}": t for (s, a), t in delta.items()},
        "replacement_lam": {f"{s}|{a}": b for (s, a), b in lam.items()},
        "init_state": init_state,
    }


def enumerate_depth2_trees(alphabet: Sequence[int] = (0, 1), outputs=(0, 1)):
    """All response maps for horizon 2 over the given alphabets."""
    a_len = len(alphabet)
    # step-0 outputs: a_len entries; step-1 outputs: a_len^2 entries.
    n_first = a_len
    n_second = a_len * a_len
    for first in product(outputs, repeat=n_first):
        for second in product(outputs, repeat=n_second):
            by_word: dict[tuple[int, ...], int] = {}
            for i, a in enumerate(alphabet):
                by_word[(a,)] = first[i]
            idx = 0
            for a in alphabet:
                for a2 in alphabet:
                    by_word[(a, a2)] = second[idx]
                    idx += 1
            yield response_from_tree_map(by_word, alphabet, 2)
