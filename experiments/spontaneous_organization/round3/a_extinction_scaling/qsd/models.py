#!/usr/bin/env python3
"""Small symmetric self-maintenance model definitions (declared specializations).

The count-lumped symmetric families are the Round-2 A4 families, restricted to
small n for exact symbolic QSD work:

* ``D_n``      : b_k = 0,                  d_k = k          (pure decay)
* ``R_n(rho)`` : b_k = rho*k (k<n),        d_k = k          (per-capita renewal)
* ``C_n(c)``   : b_k = c*k*(n-k)/n (k<n),  d_k = k          (complete-graph conduct / SIS)
* ``B_n(m)``   : b_k = k+m (k<n),          d_k = k          (critical renewal + m basal channels)

By convention ``b_n = 0`` at the top state (no upward event from k=n).
Two process measures are kept distinct:

* rate-weighted CTMC: generator Q on states 1..n with rates b_k, d_k;
* UES event count: embedded discrete-time chain with p_up = b_k/(b_k+d_k)
  and p_down = d_k/(b_k+d_k) (literal uniform enabled-event selection when
  the channel counts b_k, d_k are integers).

No primitive global clock is assumed: "rate-weighted duration" is the sum of
independent exponential holding times of the declared rates; "event count" is
the uniform-enabled-event selection count.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

from poly_interval import F, ptrim

Pair = Tuple[List[F], List[F]]


# ---------------------------------------------------------------------------
# Parameter sets used by the exact study
# ---------------------------------------------------------------------------

CTMC_MODEL_SPECS: List[Tuple[str, str]] = [
    ("D", "0"),
    ("R", "1/2"),
    ("R", "1"),
    ("R", "3/2"),
    ("R", "2"),
    ("C", "1/2"),
    ("C", "1"),
    ("C", "3/2"),
    ("C", "2"),
    ("B", "1"),
    ("B", "2"),
    ("B", "3"),
]

# UES literal-event models (integer channel counts only; D_n has no QSD).
UES_MODEL_SPECS: List[Tuple[str, str]] = [
    ("R", "1"),
    ("R", "2"),
    ("C", "1"),
    ("C", "2"),
    ("B", "1"),
    ("B", "2"),
]

EXACT_N_VALUES = tuple(range(1, 7))  # exact work stops at n=6 by design


def make_rates(name: str, param: str, n: int) -> Pair:
    """Return exact rational (b_k, d_k) callables for k=1..n."""
    if name == "D":
        return (lambda k: F(0), lambda k: F(k))
    p = F(param)
    if name == "R":
        def b(k: int) -> F:
            return p * k if k < n else F(0)

        return (b, lambda k: F(k))
    if name == "C":
        def b(k: int) -> F:
            return p * F(k * (n - k), n) if k < n else F(0)

        return (b, lambda k: F(k))
    if name == "B":
        def b(k: int) -> F:
            return F(k) + p if k < n else F(0)

        return (b, lambda k: F(k))
    raise ValueError(f"unknown model family {name!r}")


def model_label(name: str, param: str) -> str:
    if name == "D":
        return "D"
    return f"{name}({param})"


# ---------------------------------------------------------------------------
# Exact CTMC birth-death determinant and QSD polynomials
# ---------------------------------------------------------------------------

def bd_determinant_polys(n: int, b, d) -> List[List[F]]:
    """Return [D_0, D_1, ..., D_n] with D_k(x)=det(Q_k + x I_k).

    Q_k is the k-state leading principal block.  Recurrence:
      D_0 = 1;  D_1 = x - (b_1 + d_1);
      D_k = (x - (b_k + d_k)) D_{k-1} - b_{k-1} d_k D_{k-2}.
    At k=n, b_n=0 is used as usual.
    """
    lead: List[List[F]] = [[F(1)]]
    diag1 = ptrim([-(b(1) + d(1)), F(1)])
    lead.append(diag1)
    for k in range(2, n + 1):
        x_minus = ptrim([-(b(k) + d(k)), F(1)])
        term1 = _pmul_simple(x_minus, lead[k - 1])
        term2 = ptrim([-b(k - 1) * d(k) * c for c in lead[k - 2]])
        lead.append(ptrim([a + c for a, c in zip(*_zip_pad(term1, term2))]))
    return lead


def _pmul_simple(a: List[F], b: List[F]) -> List[F]:
    if not a or not b:
        return []
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return ptrim(out)


def _zip_pad(a: Sequence[F], b: Sequence[F]) -> Tuple[List[F], List[F]]:
    m = max(len(a), len(b))
    pa = list(a) + [F(0)] * (m - len(a))
    pb = list(b) + [F(0)] * (m - len(b))
    return pa, pb


def ctmc_charpoly(n: int, b, d) -> List[F]:
    """D_n(x)=det(Q+x I) ascending coefficients."""
    return bd_determinant_polys(n, b, d)[n]


def ctmc_qsd_polys(n: int, b, d) -> List[List[F]]:
    """Exact unnormalised left-eigenvector polynomials P_1..P_n.

    P_1 = 1, and for k >= 2
      P_k(x) = (-1)^{k-1} D_{k-1}(x) / prod_{j=2}^k d_j.
    These satisfy (Q^T + x I) P = 0 modulo D_n(x) and P_k(lambda_1) > 0.
    """
    lead = bd_determinant_polys(n, b, d)
    denom = F(1)
    out: List[List[F]] = [[F(1)]]
    for k in range(2, n + 1):
        denom *= d(k)
        sign = F(1) if (k - 1) % 2 == 0 else F(-1)
        out.append(pscale_simple(lead[k - 1], sign / denom))
    return out


def ctmc_generator_matrix(n: int, b, d) -> List[List[F]]:
    """Exact transient generator Q on states 1..n (row convention)."""
    Q = [[F(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        i = k - 1
        Q[i][i] = -(b(k) + d(k))
        if k < n:
            Q[i][i + 1] = b(k)
        if k > 1:
            Q[i][i - 1] = d(k)
    return Q


def pscale_simple(a: Sequence[F], c: F) -> List[F]:
    return ptrim([c * x for x in a])


# ---------------------------------------------------------------------------
# Exact first-step mean extinction times
# ---------------------------------------------------------------------------

def ctmc_expected_times(n: int, b, d) -> List[F]:
    """Exact rate-weighted E_i[T] for i=1..n (T_0=0)."""
    u = [F(0)] * (n + 1)
    u[n] = F(1) / d(n)
    for k in range(n - 1, 0, -1):
        u[k] = F(1) / d(k) + (b(k) / d(k)) * u[k + 1]
    out: List[F] = []
    acc = F(0)
    for k in range(1, n + 1):
        acc += u[k]
        out.append(acc)
    return out


# ---------------------------------------------------------------------------
# UES embedded chain
# ---------------------------------------------------------------------------

def ues_transition_matrix(n: int, b, d) -> List[List[F]]:
    """Substochastic transition matrix on transient states 1..n (UES)."""
    P = [[F(0)] * n for _ in range(n)]
    for k in range(1, n + 1):
        i = k - 1
        if k == n:
            if n > 1:
                P[i][i - 1] = F(1)
            continue
        tot = b(k) + d(k)
        if tot <= 0:
            raise ValueError("zero exit rate in transient state")
        up = b(k) / tot
        down = d(k) / tot
        if up:
            P[i][i + 1] = up
        if k > 1 and down:
            P[i][i - 1] = down
    return P


def ues_charpoly_sympy(n: int, Pmat: Sequence[Sequence[F]]):
    """Exact charpoly det(r I - P) as sympy Poly in r."""
    import sympy as sp

    r = sp.symbols("r")
    P = sp.Matrix([[sp.Rational(v.numerator, v.denominator) for v in row] for row in Pmat])
    return sp.Poly(sp.expand((r * sp.eye(n) - P).det()), r, domain=sp.QQ)


def ues_charpoly_frac(n: int, Pmat: Sequence[Sequence[F]]) -> List[F]:
    """Exact charpoly det(r I - P) as ascending Fractions."""
    import sympy as sp

    from poly_interval import poly_from_sympy

    r = sp.symbols("r")
    return poly_from_sympy(ues_charpoly_sympy(n, Pmat).as_expr(), r)


def ues_qsd_polys(n: int, Pmat: Sequence[Sequence[F]]) -> List[List[F]]:
    """Left-eigenvector polynomials V_1..V_n for a zero-diagonal tridiagonal P."""
    if n == 1:
        return [[F(1)]]
    for i in range(n):
        if Pmat[i][i] != 0:
            raise ValueError("UES QSD recurrence assumes zero diagonal")
    # V_1 = 1; V_2 = r / P_{2,1}
    p21 = Pmat[1][0]
    if p21 == 0:
        raise ValueError("zero P_{2,1}: transient chain not irreducible")
    V: List[List[F]] = [[F(1)], ptrim([F(0), F(1) / p21])]
    for j in range(2, n):  # state j -> build V_{j+1}
        pjj1 = Pmat[j][j - 1]
        if pjj1 == 0:
            raise ValueError("zero downward probability: reducible QSD")
        up_prev = Pmat[j - 2][j - 1]
        # r*V_j - P_{j-1,j} V_{j-1}
        term = ptrim([F(0)] + list(V[j - 1]))
        sub = pscale_simple(V[j - 2], up_prev)
        num = ptrim([a - c for a, c in zip(*_zip_pad(term, sub))])
        V.append(pscale_simple(num, F(1) / pjj1))
    return V


def solve_linear_fraction(A: Sequence[Sequence[F]], rhs: Sequence[F]) -> List[F]:
    """Exact Gauss-Jordan solve for small rational systems (verification helper)."""
    n = len(rhs)
    if n == 0:
        return []
    M = [[F(A[i][j]) for j in range(n)] + [F(rhs[i])] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise ValueError("singular matrix")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for r in range(n):
            if r == col:
                continue
            fac = M[r][col]
            if fac:
                M[r] = [M[r][j] - fac * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]


def ues_expected_times(Pmat: Sequence[Sequence[F]]) -> List[F]:
    """Exact expected UES event count E_i from every transient state i."""
    n = len(Pmat)
    A = [[(F(1) if i == j else F(0)) - Pmat[i][j] for j in range(n)] for i in range(n)]
    return solve_linear_fraction(A, [F(1)] * n)


def ues_r1_expected_times_formula(n: int) -> List[F]:
    """Exact E_i = i(2n - i) for UES critical renewal R_n(1)."""
    return [F(i * (2 * n - i)) for i in range(1, n + 1)]


# ---------------------------------------------------------------------------
# Read-only bridge to the small Lane-C register worlds (Round-2 A4 module)
# ---------------------------------------------------------------------------

def register_world_quotient(n: int, kind: str, L: int):
    """Return (quotient dict, exact P rows, exact E_i) for a small register world.

    Imports the Round-2 A4 ``register_model.py`` read-only; no Round-2 file is
    modified.  The transient orbit quotient is built for the UES event-count
    measure.
    """
    import sys
    from pathlib import Path

    sys.dont_write_bytecode = True
    here = Path(__file__).resolve()
    root = here.parents  # qsd -> a_extinction_scaling -> round3 -> spontaneous_organization -> experiments? compute robustly
    # locate repository root by walking up to a directory containing DIRECTION.md
    repo = here
    for _ in range(12):
        repo = repo.parent
        if (repo / "DIRECTION.md").exists():
            break
    a4 = (
        repo
        / "experiments"
        / "spontaneous_organization"
        / "round2"
        / "a_persistence_and_extinction"
        / "a4_survival_scaling"
    )
    if str(a4) not in sys.path:
        sys.path.insert(0, str(a4))
    import register_model as RM  # type: ignore

    w = RM.RegisterWorld(n=n, kind=kind, L=L, seed=0)
    q = w.quotient_system()
    M = len(q["transient"])
    P = [[F(0)] * M for _ in range(M)]
    for i, row in enumerate(q["equations"]):
        for j, v in row.items():
            if not isinstance(v, Fraction):
                v = Fraction(v)
            P[i][j] = (F(1) - v) if j == i else (-v)
    E = ues_expected_times(P)
    return q, P, E
