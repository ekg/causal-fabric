"""Core definitions for the F2 active-connectivity maintenance model.

Explicit stochastic dynamic-network family
------------------------------------------
There are N labelled sites.  Each site is active or inactive.  Active links
form a matching on the sites (each site is incident to at most one link), and
both endpoints of every active link are active.  The full micro state is

    (M, A),   M a matching on {0,...,N-1},  A the active site set,
              endpoints(M) subset A.

Five local transition mechanisms act on labelled sites:

1. baseline contact infection: each inactive site becomes active at rate
   lam * |A| / N (total rate lam * |A| * (N-|A|) / N);
2. active-pair formation: each unordered pair of unpaired active sites forms
   an active link at rate beta / N;
3. link dissociation: each active link is removed at rate omega;
4. unpaired-active death: each unpaired active site deactivates at rate
   delta_A;
5. paired-active death: each endpoint of an active link deactivates at rate
   delta_D; the link is removed and the surviving endpoint remains active and
   unpaired.

The network is therefore genuinely dynamic: active sites create active links,
active links protect their endpoints (delta_D < delta_A is the maintenance
benefit), infection creates active sites, and death removes links.  The empty
network (no active sites and no links) is absorbing.

Exact lumping
-------------
Because all rates depend only on

    a = number of unpaired active sites,
    d = number of active links (each contributes two paired active sites),

the count process (a,d) with a + 2d <= N is exactly lumpable (checked against
the labelled micro process for small N in this module).  We use (a,d) for
exact rational computations.

Fixed-topology control
----------------------
Setting beta = 0 removes all dynamic links.  The process then reduces exactly
to the contact process on the complete graph K_N with per-neighbour infection
rate lam/N and recovery rate delta_A.  Setting delta_D = delta_A (with
beta > 0) is also an exact neutral control: the total active count
A = a + 2d is then a closed birth-death chain independent of beta, omega.

No global clock, metric, lattice or spatial dimension is assumed.  The
complete-graph interaction structure is a declared finite-index
specialization, not a physical claim.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, FrozenSet, Iterable, List, Mapping, Sequence, Tuple

try:  # optional; exact routines do not need numpy/scipy
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.linalg import spsolve
except Exception:  # pragma: no cover
    np = None
    csr_matrix = None
    spsolve = None


State = Tuple[int, int]


@dataclass(frozen=True)
class Params:
    """Rates of the active-connectivity maintenance model.

    lam     : baseline per-active-site infection coefficient; each
              active-inactive pair is infected at rate lam/N.
    beta    : pair-formation rate constant; each unordered unpaired-active
              pair forms a link at rate beta/N.
    omega   : link dissociation rate per active link.
    delta_A : unpaired-active death rate.
    delta_D : paired-active death rate per endpoint.
    """

    lam: Fraction
    beta: Fraction
    omega: Fraction
    delta_A: Fraction
    delta_D: Fraction

    def as_float_dict(self) -> Dict[str, float]:
        return {
            "lam": float(self.lam),
            "beta": float(self.beta),
            "omega": float(self.omega),
            "delta_A": float(self.delta_A),
            "delta_D": float(self.delta_D),
        }

    def dimensionless(self) -> Dict[str, Fraction]:
        """Return (lambda, delta, kappa) used by the mean-field analysis.

        lambda = lam / delta_A        invasion ratio
        delta  = delta_D / delta_A    maintenance ratio
        kappa  = (omega + 2 delta_D) / beta   connectivity-loss ratio
        """
        return {
            "lambda": self.lam / self.delta_A,
            "delta": self.delta_D / self.delta_A,
            "kappa": (self.omega + 2 * self.delta_D) / self.beta,
        }


# ---------------------------------------------------------------------------
# Lumped (a,d) state space and exact transition rates
# ---------------------------------------------------------------------------

def states(N: int) -> List[State]:
    """All lumped states (a,d) with a + 2d <= N, sorted."""
    return [(a, d) for a in range(N + 1) for d in range((N - a) // 2 + 1)]


def active_count(state: State) -> int:
    a, d = state
    return a + 2 * d


def inactive_count(N: int, state: State) -> int:
    return N - active_count(state)


def lumped_transitions(N: int, state: State, params: Params) -> List[Tuple[State, Fraction]]:
    """Exact transitions of the lumped (a,d) chain.

    All returned rates are Fractions and all target states satisfy the
    constraint a' + 2d' <= N.  Zero-rate transitions are omitted.  The
    absorbing target (0,0) is included when a transition reaches it.
    """
    a, d = state
    A = a + 2 * d
    I = N - A
    out: List[Tuple[State, Fraction]] = []

    # 1. baseline contact infection: inactive -> active unpaired
    if A > 0 and I > 0:
        out.append(((a + 1, d), params.lam * Fraction(A * I, N)))

    # 2. pair formation: two unpaired active sites -> one active link
    if a >= 2:
        out.append(((a - 2, d + 1), params.beta * Fraction(a * (a - 1), 2 * N)))

    # 3. link dissociation: one link -> two unpaired active sites
    if d >= 1:
        out.append(((a + 2, d - 1), params.omega * d))

        # 5. paired-active death: one endpoint dies, survivor unpaired
        if params.delta_D != 0:
            out.append(((a + 1, d - 1), 2 * params.delta_D * d))

    # 4. unpaired-active death
    if a >= 1:
        out.append(((a - 1, d), params.delta_A * a))

    # structural sanity
    for (a2, d2), r in out:
        assert r >= 0
        assert a2 >= 0 and d2 >= 0 and a2 + 2 * d2 <= N
    return out


def drift_lumped(N: int, state: State, params: Params) -> Tuple[Fraction, Fraction]:
    """Exact expected per-unit-time drift (E[da/dt], E[dd/dt]) of the chain."""
    da = Fraction(0)
    dd = Fraction(0)
    a, d = state
    for (a2, d2), r in lumped_transitions(N, state, params):
        da += (a2 - a) * r
        dd += (d2 - d) * r
    return da, dd


def ode_rhs_float(x: float, y: float, params: Params) -> Tuple[float, float]:
    """Mean-field drift at densities x=a/N (unpaired), y=d/N (links)."""
    lam = float(params.lam)
    beta = float(params.beta)
    om = float(params.omega)
    dA = float(params.delta_A)
    dD = float(params.delta_D)
    A = x + 2.0 * y
    dx = lam * A * (1.0 - A) - dA * x - beta * x * x + 2.0 * (om + dD) * y
    dy = 0.5 * beta * x * x - (om + 2.0 * dD) * y
    return dx, dy


def drift_ode_exact_from_finite(N: int, state: State, params: Params) -> Tuple[Fraction, Fraction]:
    """Exact ODE drift multiplied by N, evaluated at x=a/N, y=d/N."""
    a, d = state
    x = Fraction(a, N)
    y = Fraction(d, N)
    A = x + 2 * y
    dx = params.lam * A * (1 - A) - params.delta_A * x - params.beta * x * x + 2 * (params.omega + params.delta_D) * y
    dy = params.beta * x * x / 2 - (params.omega + 2 * params.delta_D) * y
    return N * dx, N * dy


# ---------------------------------------------------------------------------
# Exact and numerical expected absorption times
# ---------------------------------------------------------------------------

def solve_linear_exact(A: Sequence[Sequence[Fraction]], b: Sequence[Fraction]) -> List[Fraction]:
    """Gaussian elimination over Q for A x = b.  Unique solution assumed."""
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
        row = aug[col]
        aug[col] = [v * inv for v in row]
        for r in range(m):
            if r == col:
                continue
            f = aug[r][col]
            if f != 0:
                ar = aug[r]
                ac = aug[col]
                aug[r] = [ar[k] - f * ac[k] for k in range(m + 1)]
    return [aug[i][m] for i in range(m)]


def expected_times_exact(N: int, params: Params) -> Dict[State, Fraction]:
    """Exact expected time to absorption from every state, over Q.

    Solves, for every transient s != (0,0),
        sum_{t != (0,0)} R(s->t) (E(t) - E(s)) = -1,
    i.e. (-Q_tr) E = 1.  E(0,0) = 0.
    """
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


def expected_times_float(N: int, params: Params) -> Tuple[Dict[State, float], Dict[str, float]]:
    """Floating-point sparse solve for expected absorption times.

    Returns (E, meta).  meta records residual and negativity diagnostics.
    This is intended only for moderate N where the near-singular system is
    still resolvable in double precision; exact rational values are used for
    small N and as the authoritative finite-N evidence.
    """
    if np is None or csr_matrix is None or spsolve is None:
        raise ImportError("numpy/scipy required for float solve")
    all_states = states(N)
    transient = [s for s in all_states if s != (0, 0)]
    idx = {s: i for i, s in enumerate(transient)}
    m = len(transient)
    rows: List[int] = []
    cols: List[int] = []
    vals: List[float] = []
    diag = np.zeros(m, dtype=float)

    for s in transient:
        i = idx[s]
        for t, r in lumped_transitions(N, s, params):
            rr = float(r)
            diag[i] += rr
            if t != (0, 0):
                rows.append(i)
                cols.append(idx[t])
                vals.append(-rr)

    rows.extend(range(m))
    cols.extend(range(m))
    vals.extend(diag.tolist())
    A = csr_matrix((vals, (rows, cols)), shape=(m, m))
    b = np.ones(m, dtype=float)
    x = spsolve(A, b)
    residual = float(np.max(np.abs(A.dot(x) - b))) if m else 0.0
    min_x = float(np.min(x)) if m else 0.0
    max_x = float(np.max(x)) if m else 0.0
    row_sum_max = float(2.0 * np.max(diag)) if m else 0.0  # M-matrix row abs sum
    # For a nonsingular M-matrix A with A^{-1} >= 0 and b=1, max entry of
    # x=A^{-1}1 equals the max row sum of A^{-1}; hence cond_inf(A) is
    # approximately ||A||_inf * max(x).  This is an estimate used only to
    # flag rows where double-precision forward error may be material.
    cond_est = row_sum_max * max_x
    eps = 2.220446049250313e-16
    forward_indicator = cond_est * eps
    denom = row_sum_max * max_x if row_sum_max * max_x > 0 else 1.0
    rel_backward = residual / denom
    E: Dict[State, float] = {s: float(x[idx[s]]) for s in transient}
    E[(0, 0)] = 0.0
    meta = {
        "state_count_transient": float(m),
        "residual_inf": residual,
        "min_entry": min_x,
        "max_entry": max_x,
        "row_sum_max": row_sum_max,
        "cond_inf_estimate": cond_est,
        "forward_error_indicator": forward_indicator,
        "relative_backward_error": rel_backward,
        "numerically_positive": bool(min_x > 0),
        # backward stable and estimated forward relative error below 1e-2
        "diagnostic_ok": bool(
            min_x > 0
            and np.isfinite(max_x)
            and rel_backward < 1e-10
            and forward_indicator < 1e-2
        ),
    }
    return E, meta


# ---------------------------------------------------------------------------
# Fixed-topology complete-graph contact process (beta = 0 / delta_D=delta_A)
# ---------------------------------------------------------------------------

def fixed_cp_expected_times_exact(N: int, c: Fraction) -> Dict[int, Fraction]:
    """Exact complete-graph contact process expected absorption times.

    Per-neighbour infection rate c/N, recovery rate 1.  State k = number of
    active sites.  Uses the exact backward differences
        D_N = 1/N,   D_k = 1/k + (c/N)(N-k) D_{k+1},
        E_k = sum_{i=1}^k D_i.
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


def fixed_cp_E1_float(N: int, c: float) -> float:
    D = [0.0] * (N + 1)
    D[N] = 1.0 / N
    for k in range(N - 1, 0, -1):
        D[k] = 1.0 / k + (c / N) * (N - k) * D[k + 1]
    return D[1]


# ---------------------------------------------------------------------------
# Explicit labelled micro-network and exact lumpability verification
# ---------------------------------------------------------------------------

def all_matchings(N: int) -> List[FrozenSet[Tuple[int, int]]]:
    """All matchings (sets of disjoint undirected edges) on N labelled sites."""
    vertices = tuple(range(N))

    def rec(vs: Tuple[int, ...]) -> List[FrozenSet[Tuple[int, int]]]:
        if not vs:
            return [frozenset()]
        first = vs[0]
        rest = vs[1:]
        out = list(rec(rest))
        for i, v in enumerate(rest):
            rest2 = rest[:i] + rest[i + 1 :]
            for m in rec(rest2):
                edge = (first, v) if first < v else (v, first)
                out.append(frozenset(set(m) | {edge}))
        # dedupe (recursion can generate the same matching through different orderings)
        return list(set(out))

    return rec(vertices)


def micro_states(N: int) -> List[Tuple[FrozenSet[Tuple[int, int]], FrozenSet[int]]]:
    """All labelled (matching, active-set) states of the micro network."""
    out = []
    for M in all_matchings(N):
        endpoints = set()
        for e in M:
            endpoints.update(e)
        others = [v for v in range(N) if v not in endpoints]
        for mask in range(1 << len(others)):
            A = set(endpoints)
            for i, v in enumerate(others):
                if (mask >> i) & 1:
                    A.add(v)
            out.append((M, frozenset(A)))
    return out


def micro_to_lump(state: Tuple[FrozenSet[Tuple[int, int]], FrozenSet[int]]) -> State:
    M, A = state
    paired = set()
    for e in M:
        paired.update(e)
    a = sum(1 for v in A if v not in paired)
    return (a, len(M))


def micro_transitions(
    N: int,
    state: Tuple[FrozenSet[Tuple[int, int]], FrozenSet[int]],
    params: Params,
) -> List[Tuple[Tuple[FrozenSet[Tuple[int, int]], FrozenSet[int]], Fraction]]:
    """Exact labelled micro-network transitions."""
    M, A = state
    Mset = set(M)
    Aset = set(A)
    active = len(Aset)
    out = []

    # 1. baseline contact infection
    if active > 0:
        for v in range(N):
            if v not in Aset:
                A2 = frozenset(Aset | {v})
                out.append(((frozenset(M), A2), params.lam * Fraction(active, N)))

    paired = set()
    for e in M:
        paired.update(e)
    unpaired = sorted(v for v in Aset if v not in paired)

    # 2. pair formation between unpaired active sites
    for i in range(len(unpaired)):
        for j in range(i + 1, len(unpaired)):
            u, v = unpaired[i], unpaired[j]
            edge = (u, v) if u < v else (v, u)
            M2 = frozenset(set(Mset) | {edge})
            out.append(((M2, frozenset(Aset)), params.beta * Fraction(1, N)))

    # 3. link dissociation
    for e in M:
        M2 = frozenset(set(Mset) - {e})
        out.append(((M2, frozenset(Aset)), params.omega))

    # 4. unpaired-active death
    for v in unpaired:
        A2 = frozenset(set(Aset) - {v})
        out.append(((frozenset(M), A2), params.delta_A))

    # 5. paired-active death (one endpoint dies; link removed; survivor unpaired)
    for e in M:
        u, v = e
        for dead in (u, v):
            A2 = frozenset(set(Aset) - {dead})
            M2 = frozenset(set(Mset) - {e})
            out.append(((M2, A2), params.delta_D))

    return [(s, r) for s, r in out if r != 0]


def micro_lumpability_check(N: int, params: Params, max_examples: int = 5) -> Dict[str, object]:
    """Verify exact lumpability of the labelled micro-network by (a,d).

    For every (a,d), all micro states in the class must have identical total
    transition rate to every target class (a',d').  Also checks that the class
    sizes add up to the full micro state count.
    """
    mst = micro_states(N)
    groups: Dict[State, List[Tuple[FrozenSet[Tuple[int, int]], FrozenSet[int]]]] = defaultdict(list)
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
                keys = set(ref) | set(agg)
                for k in keys:
                    diff = abs(ref.get(k, Fraction(0)) - agg.get(k, Fraction(0)))
                    if diff != 0:
                        max_diff = max(max_diff, diff)
                        if len(mismatches) < max_examples:
                            mismatches.append(
                                {
                                    "lump_state": list(lump_state),
                                    "micro_state": repr(s),
                                    "target_lump": list(k),
                                    "difference": str(diff),
                                }
                            )
    lump_states = set(states(N))
    covers = set(groups) == lump_states
    return {
        "N": N,
        "micro_state_count": len(mst),
        "lump_state_count": len(lump_states),
        "lump_classes_present": len(groups),
        "covers_all_lumped_states": bool(covers),
        "lumpable": bool(len(mismatches) == 0 and covers),
        "max_rate_mismatch": str(max_diff),
        "mismatch_examples": mismatches,
        "class_sizes": {f"{a},{d}": len(g) for (a, d), g in sorted(groups.items())},
    }


def micro_expected_time_exact(
    N: int,
    params: Params,
    initial_state: Tuple[FrozenSet[Tuple[int, int]], FrozenSet[int]],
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


def control_check_deltaD_equals_deltaA(N: int, params: Params) -> bool:
    """If delta_D = delta_A, total active A should have fixed-CP law."""
    assert params.delta_D == params.delta_A
    E = expected_times_exact(N, params)
    cp = fixed_cp_expected_times_exact(N, params.lam / params.delta_A)
    # Compare by total active count A=a+2d.  (If this hangs on large N, use small N.)
    for (a, d), val in E.items():
        A = a + 2 * d
        # Time scale: fixed_cp_expected_times_exact uses recovery rate 1; scale by delta_A.
        if val != cp[A] / params.delta_A:
            return False
    return True
