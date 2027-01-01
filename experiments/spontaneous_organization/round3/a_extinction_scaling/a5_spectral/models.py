#!/usr/bin/env python3
"""Exact small rational substochastic models for Round 3 approach A5.

All models are finite Markov chains on declared transient states, with the
remaining probability mass treated as an absorbing extinction state E.  Models
are motifs for finite self-maintenance worlds; no physical interpretation is
claimed.  The register model is a self-contained reimplementation of the
Round-1/2 Lane-C symmetric boundary-pathway/decay world at a small exact size.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product
from typing import Dict, Iterable, List, Sequence, Tuple

from substochastic import F, SubstochasticChain


# ---------------------------------------------------------------------------
# Motif kernels
# ---------------------------------------------------------------------------

def primitive_2state() -> SubstochasticChain:
    """Primitive irreducible 2-state kernel, exact rho=3/4."""
    Q = [
        [F(1, 2), F(1, 2)],
        [F(1, 4), F(1, 4)],
    ]
    return SubstochasticChain(Q, ["s0", "s1"])


def periodic_2state() -> SubstochasticChain:
    """Irreducible period-2 2-state kernel, eigenvalues +/- 1/2."""
    Q = [
        [F(0), F(1)],
        [F(1, 4), F(0)],
    ]
    return SubstochasticChain(Q, ["s0", "s1"])


def jordan_block(m: int, a: Fraction = F(1, 2), b: Fraction = F(1, 2)) -> SubstochasticChain:
    """m x m upper bidiagonal kernel a I + b N (N^m=0).

    Row sums are a+b for rows 0..m-2 and a for row m-1; substochastic when
    a+b <= 1 and a <= 1.  Unique left Perron eigenvector e_{m-1} for a>0,
    algebraic multiplicity m of eigenvalue a, one Jordan block.
    """
    if m < 1:
        raise ValueError("m must be >= 1")
    Q = [[F(0) for _ in range(m)] for _ in range(m)]
    for i in range(m):
        Q[i][i] = F(a)
        if i < m - 1:
            Q[i][i + 1] = F(b)
    return SubstochasticChain(Q, [f"s{i}" for i in range(m)])


def nilpotent_chain(m: int) -> SubstochasticChain:
    """Deterministic transient chain s0 -> s1 -> ... -> s_{m-1} -> E.

    Q is the nilpotent shift matrix (superdiagonal 1); all eigenvalues 0.
    From s0, tau=m deterministically; from s_{m-1}, tau=1.  Its existence shows
    that spectral radius 0 does not bound lifetime in growing dimension.
    """
    return jordan_block(m, a=F(0), b=F(1))


def unfold_chain(eps: Fraction) -> SubstochasticChain:
    """Q_eps = [[1/2,1/2],[eps,1/2]], 0<=eps<=1/2.

    eps=0 is reducible with repeated eigenvalue 1/2 (Jordan block size 2).
    eps>0 is irreducible primitive with eigenvalues 1/2 +/- sqrt(eps/2).
    """
    eps = F(eps)
    if not (F(0) <= eps <= F(1, 2)):
        raise ValueError("eps must lie in [0,1/2] for substochasticity")
    Q = [
        [F(1, 2), F(1, 2)],
        [eps, F(1, 2)],
    ]
    return SubstochasticChain(Q, ["s0", "s1"])


def bottleneck_chain(q: Fraction, p: Fraction) -> SubstochasticChain:
    """Q=[[0,q],[0,1-p]] with initial state s0; absorption from s0 (1-q) and s1 (p).

    rho(Q)=1-p when p>0, QSD=e1, E_{s0}[tau]=1+q/p, QSD mean=1/p.
    p=0 is a boundary with positive survival probability 1.
    """
    q, p = F(q), F(p)
    if not (F(0) <= q <= F(1) and F(0) <= p <= F(1)):
        raise ValueError("q,p must be probabilities")
    Q = [
        [F(0), q],
        [F(0), F(1) - p],
    ]
    return SubstochasticChain(Q, ["entry", "slow"])


def uniform_chain(k: int, p: Fraction) -> SubstochasticChain:
    """Q=(1-p) I_k: identical states, geometric lifetime mean 1/p."""
    p = F(p)
    if not (F(0) < p <= F(1)):
        raise ValueError("p must lie in (0,1]")
    Q = [[F(1) - p if i == j else F(0) for j in range(k)] for i in range(k)]
    return SubstochasticChain(Q, [f"s{i}" for i in range(k)])


# ---------------------------------------------------------------------------
# Small Lane-C symmetric register world
# ---------------------------------------------------------------------------

def _pairs_for(n: int, kind: str) -> Tuple[Tuple[int, int], ...]:
    if kind == "complete":
        return tuple((i, j) for i in range(n) for j in range(i + 1, n))
    if kind == "ring":
        out = {(min(i, (i + 1) % n), max(i, (i + 1) % n)) for i in range(n)}
        if n == 2:
            out = {(0, 1)}
        if n == 1:
            out = set()
        return tuple(sorted(out))
    if kind == "path":
        return tuple((i, i + 1) for i in range(n - 1))
    raise ValueError(f"unknown pair kind {kind!r}")


def register_transitions(state: Tuple[int, ...], n: int, pairs, L: int
                         ) -> List[Tuple[str, Tuple[int, ...]]]:
    """One-site-write enabled events of the symmetric Lane-C register world."""
    nsites = n + len(pairs)
    es = {p: n + k for k, p in enumerate(pairs)}
    out: List[Tuple[str, Tuple[int, ...]]] = []
    for i, j in pairs:
        eidx = es[(i, j)]
        e = int(state[eidx])
        ai, aj = int(state[i]), int(state[j])
        lab = f"{i}{j}"
        if e == 0 and ai + aj == 1:
            t = list(state); t[eidx] = 1
            out.append((f"grow_{lab}", tuple(t)))
        if e > 0 and ai == 1 and aj == 0:
            t = list(state); t[j] = 1
            out.append((f"conduct_{i}_to_{j}", tuple(t)))
        if e > 0 and aj == 1 and ai == 0:
            t = list(state); t[i] = 1
            out.append((f"conduct_{j}_to_{i}", tuple(t)))
        if ai == 1 and aj == 1 and 1 <= e < L:
            t = list(state); t[eidx] = L
            out.append((f"renew_{lab}", tuple(t)))
        if e > 0:
            t = list(state); t[eidx] = e - 1
            out.append((f"decay_edge_{lab}", tuple(t)))
    for i in range(n):
        if int(state[i]) == 1:
            t = list(state); t[i] = 0
            out.append((f"decay_node_{i}", tuple(t)))
    return out


def register_world(n: int = 2, kind: str = "complete", L: int = 2) -> Dict[str, object]:
    """Build the exact transient block Q and metadata for a small register world."""
    pairs = _pairs_for(n, kind)
    nsites = n + len(pairs)
    zero = (0,) * nsites
    all_states = [s for s in product(*([range(2)] * n + [range(L + 1)] * len(pairs)))
                  if s != zero]
    index = {s: i for i, s in enumerate(all_states)}
    m = len(all_states)
    Q = [[F(0) for _ in range(m)] for _ in range(m)]
    transition_rows: List[Dict[str, object]] = []
    for s in all_states:
        ts = register_transitions(s, n, pairs, L)
        deg = len(ts)
        targets: Dict[int, int] = {}
        for _, t in ts:
            if t != zero:
                targets[index[t]] = targets.get(index[t], 0) + 1
        for j, count in targets.items():
            Q[index[s]][j] += F(count, deg)
        transition_rows.append({
            "state": list(s),
            "enabled": [name for name, _ in ts],
            "n_enabled": deg,
            "transient_targets": {str(j): count for j, count in sorted(targets.items())},
            "absorbing_targets": sum(1 for _, t in ts if t == zero),
        })
    chain = SubstochasticChain(Q, ["".join(str(x) for x in s) for s in all_states])
    initial_state = tuple([1] + [0] * (nsites - 1))
    return {
        "n": n,
        "kind": kind,
        "L": L,
        "pairs": [list(p) for p in pairs],
        "states": [list(s) for s in all_states],
        "labels": chain.labels,
        "initial_state": list(initial_state),
        "initial_index": index[initial_state],
        "zero_state": list(zero),
        "chain": chain,
        "transition_rows": transition_rows,
    }


def register_chain(n: int = 2, kind: str = "complete", L: int = 2) -> SubstochasticChain:
    return register_world(n, kind, L)["chain"]  # type: ignore[return-value]
