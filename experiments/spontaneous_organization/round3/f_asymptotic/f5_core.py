"""Core definitions for Round 3 F5 — adaptive-network phase diagram.

Two exactly specified active-connectivity-maintenance dynamic networks on a
complete-graph interaction index, plus their common mean-field / branching
linearization.

Linear budding model (M_L, this module's primary new model)
-----------------------------------------------------------
N labelled sites.  Each site is in one of four roles:

* unpaired active (U),
* bud parent (P, active, incident to exactly one bud),
* bud target (T, inactive, target of exactly one bud),
* free inactive (I).

A **bud** is an ordered pair (parent, target) of site-disjoint sites; each site
is in at most one bud.  The lumped count state is

    (a, b) = (# unpaired active sites, # buds),

with active count A = a + b and constraint a + 2b <= N (free inactive count is
N - a - 2b).  Six local mechanisms act at event-time rates:

1. baseline contact infection: each inactive site becomes active at rate
   lam * A / N (total lam * A * (N-A) / N);
   - free-inactive target: becomes unpaired active, (a,b) -> (a+1,b);
   - bud target: target activates, bud is removed, parent and target are both
     unpaired active, (a,b) -> (a+2,b-1);
2. bud formation: each (unpaired active, free inactive) pair forms a bud at
   rate beta / N, (a,b) -> (a-1,b+1);
3. bud activation: each bud target activates at rate gamma, bud removed and
   both endpoints unpaired active, (a,b) -> (a+2,b-1);
4. bud dissociation: each bud breaks at rate omega, parent becomes unpaired
   active and target free inactive, (a,b) -> (a+1,b-1);
5. unpaired-active death: rate delta_A, (a,b) -> (a-1,b);
6. bud-parent death: rate delta_B, bud removed and target stays free inactive,
   (a,b) -> (a,b-1).

The empty state (0,0) is absorbing and is the only closed class when
delta_A, delta_B > 0.

Feedback classes
----------------
Bud formation pairs one active site with an *inactive* site; its total rate is
beta * a * (N-a-2b)/N, which is **linear** in active count near the empty
state.  This is the structural contrast with the Round-2 F2 active-active
pair-formation model, whose pair-formation rate beta * a(a-1)/(2N) is
**quadratic** in active count near empty (see f2 note and results).  The
linear/quadratic distinction is what controls whether the invasion threshold
can move.

Mean-field ODE (candidate N -> infinity density closure) with x=a/N, z=b/N,
A=x+z, F=1-x-2z:

    dx/dt = lam*A*F + 2*lam*A*z - beta*x*F - delta_A*x + (2*gamma+omega)*z
    dz/dt = beta*x*F - lam*A*z - (gamma+omega+delta_B)*z

For this model the exact finite-N lumped drift equals N times this ODE drift
identically on every state (no O(1) correction), which is checked in the study
and tests.  This is a mean-field closure, not a theorem about an infinite local
interacting particle system.

All rates are exact Fractions; no global clock, metric, lattice or spatial
dimension is assumed.  The complete-graph interaction index is a declared
finite-index specialization.
"""
from __future__ import annotations

import math
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, permutations
from typing import Dict, FrozenSet, List, Sequence, Tuple

try:  # optional; exact routines do not need numpy/scipy
    import numpy as np
except Exception:  # pragma: no cover
    np = None


State = Tuple[int, int]
MicroState = Tuple[FrozenSet[Tuple[int, int]], FrozenSet[int]]


@dataclass(frozen=True)
class BudParams:
    """Rates of the linear budding model M_L.

    lam     : baseline infection coefficient (each inactive site at rate
              lam * A / N).
    beta    : bud-formation constant (each unpaired-active, free-inactive pair
              at rate beta / N).
    gamma   : bud-activation rate (target activates via the bud).
    omega   : bud-dissociation rate.
    delta_A : unpaired-active death rate.
    delta_B : bud-parent death rate.
    """

    lam: Fraction
    beta: Fraction
    gamma: Fraction
    omega: Fraction
    delta_A: Fraction
    delta_B: Fraction

    def as_float_dict(self) -> Dict[str, float]:
        return {k: float(getattr(self, k)) for k in (
            "lam", "beta", "gamma", "omega", "delta_A", "delta_B")}


# ---------------------------------------------------------------------------
# Lumped chain
# ---------------------------------------------------------------------------

def states(N: int) -> List[State]:
    """All lumped states (a,b) with a + 2b <= N, sorted."""
    return [(a, b) for a in range(N + 1) for b in range((N - a) // 2 + 1)]


def active_count(state: State) -> int:
    a, b = state
    return a + b


def free_inactive_count(N: int, state: State) -> int:
    a, b = state
    return N - a - 2 * b


def lumped_transitions(N: int, state: State, params: BudParams) -> List[Tuple[State, Fraction]]:
    """Exact nonnegative transition rates of the (a,b) chain (zero omitted)."""
    a, b = state
    A = a + b
    F = N - a - 2 * b
    out: List[Tuple[State, Fraction]] = []

    # 1a. baseline infection of a free inactive site -> unpaired active
    if A > 0 and F > 0:
        out.append(((a + 1, b), params.lam * Fraction(A * F, N)))
    # 1b. baseline infection of a bud target -> bud removed, two unpaired active
    if A > 0 and b > 0:
        out.append(((a + 2, b - 1), params.lam * Fraction(A * b, N)))
    # 2. bud formation
    if a > 0 and F > 0:
        out.append(((a - 1, b + 1), params.beta * Fraction(a * F, N)))
    if b > 0:
        # 3. bud activation -> two unpaired active
        out.append(((a + 2, b - 1), params.gamma * b))
        # 4. bud dissociation -> parent unpaired active
        out.append(((a + 1, b - 1), params.omega * b))
        # 6. bud-parent death
        out.append(((a, b - 1), params.delta_B * b))
    # 5. unpaired-active death
    if a > 0:
        out.append(((a - 1, b), params.delta_A * a))

    agg: Dict[State, Fraction] = defaultdict(Fraction)
    for t, r in out:
        if r != 0:
            agg[t] += r
        assert r >= 0
        a2, b2 = t
        assert a2 >= 0 and b2 >= 0 and a2 + 2 * b2 <= N
    return [(t, r) for t, r in agg.items() if r != 0]


def drift_lumped(N: int, state: State, params: BudParams) -> Tuple[Fraction, Fraction]:
    """Exact expected per-unit-time drift (E[da/dt], E[db/dt])."""
    da = Fraction(0)
    db = Fraction(0)
    a, b = state
    for (a2, b2), r in lumped_transitions(N, state, params):
        da += (a2 - a) * r
        db += (b2 - b) * r
    return da, db


def ode_rhs_exact(x: Fraction, z: Fraction, params: BudParams) -> Tuple[Fraction, Fraction]:
    """Mean-field ODE drift at densities x=a/N, z=b/N (exact arithmetic)."""
    A = x + z
    F = 1 - x - 2 * z
    dx = (
        params.lam * A * F
        + 2 * params.lam * A * z
        - params.beta * x * F
        - params.delta_A * x
        + (2 * params.gamma + params.omega) * z
    )
    dz = (
        params.beta * x * F
        - params.lam * A * z
        - (params.gamma + params.omega + params.delta_B) * z
    )
    return dx, dz


def ode_rhs_float(x: float, z: float, params: BudParams) -> Tuple[float, float]:
    lam = float(params.lam)
    beta = float(params.beta)
    gamma = float(params.gamma)
    omega = float(params.omega)
    dA = float(params.delta_A)
    dB = float(params.delta_B)
    A = x + z
    F = 1.0 - x - 2.0 * z
    dx = lam * A * F + 2.0 * lam * A * z - beta * x * F - dA * x + (2.0 * gamma + omega) * z
    dz = beta * x * F - lam * A * z - (gamma + omega + dB) * z
    return dx, dz


def drift_ode_times_N_exact(N: int, state: State, params: BudParams) -> Tuple[Fraction, Fraction]:
    """Exact N * ODE drift evaluated at x=a/N, z=b/N."""
    a, b = state
    dx, dz = ode_rhs_exact(Fraction(a, N), Fraction(b, N), params)
    return N * dx, N * dz


# ---------------------------------------------------------------------------
# Exact thresholds and branching linearization
# ---------------------------------------------------------------------------

def invasion_threshold(params: BudParams) -> Fraction:
    """Exact mean-field/branching invasion threshold lam* of M_L.

    Derived from det of the empty-state Jacobian:
        lam* = (delta_A*q + beta*(delta_B - gamma)) / (beta + q),
        q = gamma + omega + delta_B.
    If beta = q = 0 (no bud dynamics), the threshold is delta_A.
    """
    q = params.gamma + params.omega + params.delta_B
    denom = params.beta + q
    if denom == 0:
        return params.delta_A
    return (params.delta_A * q + params.beta * (params.delta_B - params.gamma)) / denom


def branching_matrix(params: BudParams) -> List[List[Fraction]]:
    """Linearized mean drift matrix M for (x,z): u' = M u near empty.

    Rows correspond to (dx/dt, dz/dt), columns to (x,z).
    """
    q = params.gamma + params.omega + params.delta_B
    return [
        [params.lam - params.delta_A - params.beta, params.lam + 2 * params.gamma + params.omega],
        [params.beta, -q],
    ]


def jacobian_at(x: Fraction, z: Fraction, params: BudParams) -> List[List[Fraction]]:
    """Exact Jacobian of the mean-field ODE at (x,z) (Fractions)."""
    lam = params.lam
    beta = params.beta
    gamma = params.gamma
    omega = params.omega
    dA = params.delta_A
    dB = params.delta_B
    # derivatives of xp, zp computed symbolically in the study and stored here
    xp_x = 2 * beta * x + 2 * beta * z - beta - dA - 2 * lam * x - lam * z + lam
    xp_z = 2 * beta * x + 2 * gamma - lam * x + lam + omega
    zp_x = -2 * beta * x - 2 * beta * z + beta - lam * z
    zp_z = -2 * beta * x - dB - gamma - lam * x - 2 * lam * z - omega
    return [[xp_x, xp_z], [zp_x, zp_z]]


def empty_state_jacobian(params: BudParams) -> List[List[Fraction]]:
    """Exact mean-field Jacobian at the empty state (x,z)=(0,0).

    Equal to ``branching_matrix(params)``; exposed separately so the
    executable Jacobian used for linear-stability claims is explicit.
    """
    return jacobian_at(Fraction(0), Fraction(0), params)


def exact_2x2_eigenvalues(M: Sequence[Sequence[Fraction]]) -> Tuple[Fraction, Fraction]:
    """Exact eigenvalues of a 2x2 rational matrix when both are rational.

    Returns ``((tr - root)/2, (tr + root)/2)`` with ``root = sqrt(tr^2-4*det)``.
    Raises ``ValueError`` if the discriminant is negative or not a rational
    square.  Used for the exact zero-threshold neutral-boundary witness.
    """
    tr = M[0][0] + M[1][1]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    disc = tr * tr - 4 * det
    if disc < 0:
        raise ValueError("complex eigenvalues")
    rn = math.isqrt(disc.numerator)
    rd = math.isqrt(disc.denominator)
    if rn * rn != disc.numerator or rd * rd != disc.denominator:
        raise ValueError("irrational eigenvalues")
    root = Fraction(rn, rd)
    return (tr - root) / 2, (tr + root) / 2


def stability_signs(x: Fraction, z: Fraction, params: BudParams) -> Tuple[Fraction, Fraction]:
    """Return (trace, determinant) of Jacobian at (x,z); stable iff both <0, >0."""
    J = jacobian_at(x, z, params)
    return J[0][0] + J[1][1], J[0][0] * J[1][1] - J[0][1] * J[1][0]


# ---------------------------------------------------------------------------
# Exact rational expected absorption times
# ---------------------------------------------------------------------------

def solve_linear_exact(A: Sequence[Sequence[Fraction]], b: Sequence[Fraction]) -> List[Fraction]:
    """Gaussian elimination over Q for A x = b. Unique solution assumed."""
    m = len(b)
    aug = [list(A[i]) + [b[i]] for i in range(m)]
    for col in range(m):
        piv = None
        for r in range(col, m):
            if aug[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular linear system")
        if piv != col:
            aug[col], aug[piv] = aug[piv], aug[col]
        pv = aug[col][col]
        inv = Fraction(1, 1) / pv
        aug[col] = [v * inv for v in aug[col]]
        for r in range(m):
            if r == col:
                continue
            f = aug[r][col]
            if f != 0:
                ar = aug[r]
                ac = aug[col]
                aug[r] = [ar[k] - f * ac[k] for k in range(m + 1)]
    return [aug[i][m] for i in range(m)]


def expected_times_exact(N: int, params: BudParams) -> Dict[State, Fraction]:
    """Exact expected time to absorption from every state, over Q."""
    all_states = states(N)
    transient = [s for s in all_states if s != (0, 0)]
    idx = {s: i for i, s in enumerate(transient)}
    m = len(transient)
    A = [[Fraction(0)] * m for _ in range(m)]
    b = [Fraction(1)] * m
    for s in transient:
        i = idx[s]
        diag = Fraction(0)
        for t, r in lumped_transitions(N, s, params):
            diag += r
            if t != (0, 0):
                A[i][idx[t]] -= r
        A[i][i] += diag
    sol = solve_linear_exact(A, b)
    out: Dict[State, Fraction] = {s: sol[idx[s]] for s in transient}
    out[(0, 0)] = Fraction(0)
    return out


# ---------------------------------------------------------------------------
# Fixed-topology complete-graph contact process control
# ---------------------------------------------------------------------------

def fixed_cp_expected_times_exact(N: int, c: Fraction) -> Dict[int, Fraction]:
    """Exact complete-graph contact-process times: per-neighbour c/N, recovery 1.

    D_N = 1/N, D_k = 1/k + (c/N)(N-k) D_{k+1}, E_k = sum_{i=1}^k D_i.
    """
    D = [Fraction(0)] * (N + 1)
    D[N] = Fraction(1, N)
    for k in range(N - 1, 0, -1):
        D[k] = Fraction(1, k) + (c / N) * (N - k) * D[k + 1]
    E = [Fraction(0)] * (N + 1)
    for k in range(1, N + 1):
        E[k] = E[k - 1] + D[k]
    return {k: E[k] for k in range(N + 1)}


def fixed_cp_E1_exact(N: int, c: Fraction) -> Fraction:
    return fixed_cp_expected_times_exact(N, c)[1]


# ---------------------------------------------------------------------------
# Explicit labelled micro-network and exact lumpability
# ---------------------------------------------------------------------------

def bud_pairings(N: int, b: int) -> List[Tuple[Tuple[int, int], ...]]:
    """All sets of b disjoint ordered pairs (parent,target) on N sites."""
    res = set()
    for verts in combinations(range(N), 2 * b):
        for perm in permutations(verts):
            pairs = tuple((perm[2 * i], perm[2 * i + 1]) for i in range(b))
            res.add(tuple(sorted(pairs)))
    return sorted(res)


def micro_states(N: int) -> List[MicroState]:
    """All labelled micro states (bud set, active set) of M_L."""
    out: List[MicroState] = []
    for b in range(N // 2 + 1):
        for pairs in bud_pairings(N, b):
            used = set()
            for p, t in pairs:
                used.add(p)
                used.add(t)
            remaining = [v for v in range(N) if v not in used]
            parents = frozenset(p for p, t in pairs)
            for mask in range(1 << len(remaining)):
                U = frozenset(remaining[i] for i in range(len(remaining)) if (mask >> i) & 1)
                out.append((frozenset(pairs), frozenset(parents | U)))
    return out


def micro_to_lump(state: MicroState) -> State:
    pairs, A = state
    parents = {p for p, t in pairs}
    a = sum(1 for v in A if v not in parents)
    return (a, len(pairs))


def micro_transitions(N: int, state: MicroState, params: BudParams) -> List[Tuple[MicroState, Fraction]]:
    """Exact labelled micro transitions of M_L."""
    pairs_f, A_f = state
    pairs = set(pairs_f)
    A = set(A_f)
    parents = {p for p, t in pairs}
    targets = {t for p, t in pairs}
    active = len(A)
    out: List[Tuple[MicroState, Fraction]] = []

    # 1. baseline contact infection of each inactive site
    for v in range(N):
        if v not in A:
            A2 = frozenset(A | {v})
            pairs2 = frozenset(e for e in pairs if e[1] != v)
            out.append(((pairs2, A2), params.lam * Fraction(active, N)))

    # 2. bud formation: unpaired active u to free inactive v
    free = [v for v in range(N) if v not in A and v not in targets]
    for u in A:
        if u in parents:
            continue
        for v in free:
            pairs2 = frozenset(pairs | {(u, v)})
            out.append(((pairs2, frozenset(A)), params.beta * Fraction(1, N)))

    # 3-4, 6. bud activation / dissociation / parent death
    for (u, v) in pairs:
        pairs2 = frozenset(pairs - {(u, v)})
        out.append(((pairs2, frozenset(A | {v})), params.gamma))
        out.append(((pairs2, frozenset(A)), params.omega))
        out.append(((pairs2, frozenset(A - {u})), params.delta_B))

    # 5. unpaired-active death
    for u in A:
        if u not in parents:
            out.append(((frozenset(pairs), frozenset(A - {u})), params.delta_A))

    agg: Dict[MicroState, Fraction] = defaultdict(Fraction)
    for t, r in out:
        if r != 0:
            agg[t] += r
    return list(agg.items())


def micro_lumpability_check(N: int, params: BudParams) -> Dict[str, object]:
    """Verify exact lumpability of the labelled micro-network by (a,b)."""
    mst = micro_states(N)
    groups: Dict[State, List[MicroState]] = defaultdict(list)
    for s in mst:
        groups[micro_to_lump(s)].append(s)

    mismatches = []
    max_diff = Fraction(0)
    for lump_state, group in groups.items():
        ref = None
        for s in group:
            agg: Dict[State, Fraction] = defaultdict(Fraction)
            for t, r in micro_transitions(N, s, params):
                agg[micro_to_lump(t)] += r
            agg = {k: v for k, v in agg.items() if v != 0}
            if ref is None:
                ref = agg
            else:
                for k in set(ref) | set(agg):
                    diff = abs(ref.get(k, Fraction(0)) - agg.get(k, Fraction(0)))
                    if diff != 0:
                        max_diff = max(max_diff, diff)
                        if len(mismatches) < 5:
                            mismatches.append({
                                "lump_state": list(lump_state),
                                "micro_state": repr(s),
                                "target_lump": list(k),
                                "difference": str(diff),
                            })
    return {
        "N": N,
        "micro_state_count": len(mst),
        "lump_state_count": len(groups),
        "covers_all_lumped_states": bool(set(groups) == set(states(N))),
        "lumpable": bool(len(mismatches) == 0 and set(groups) == set(states(N))),
        "max_rate_mismatch": str(max_diff),
        "mismatch_examples": mismatches,
    }


def micro_expected_time_exact(
    N: int,
    params: BudParams,
    initial_state: MicroState,
) -> Fraction:
    """Exact expected absorption time of the full labelled micro process."""
    mst = micro_states(N)
    empty = (frozenset(), frozenset())
    transient = [s for s in mst if s != empty]
    idx = {s: i for i, s in enumerate(transient)}
    m = len(transient)
    A = [[Fraction(0)] * m for _ in range(m)]
    b = [Fraction(1)] * m
    for s in transient:
        i = idx[s]
        diag = Fraction(0)
        for t, r in micro_transitions(N, s, params):
            diag += r
            if t != empty:
                A[i][idx[t]] -= r
        A[i][i] += diag
    sol = solve_linear_exact(A, b)
    return sol[idx[initial_state]]
