#!/usr/bin/env python3
"""Exact rational substochastic-chain identities, bounds and QSD tools.

This module is part of Round 3 fresh approach A5.  It is deliberately
self-contained and uses only ``fractions.Fraction`` (standard library).

Conventions
-----------
* States 0..s-1 are the transient (non-extinct) states of a finite Markov
  chain; E (extinction) is the closed complement.  ``Q`` is the s x s
  substochastic block of transitions among transient states:
      Q[i][j] >= 0,  sum_j Q[i][j] <= 1.
* ``d = 1 - Q 1`` is the immediate absorption vector.
* For a row probability vector mu on transient states,
      tau = inf{n >= 1 : X_n in E}
      S_n(mu) = P_mu(tau > n) = mu Q^n 1          (n >= 0)
      f_n(mu) = P_mu(tau = n) = mu Q^{n-1} d      (n >= 1).
* All matrices and vectors are lists of Fractions.  No floating point value is
  load-bearing.  Decimal renderings are provided only by formatting helpers.

Nothing here is a physical claim; "time" is the declared event-step index.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from math import gcd
from typing import Dict, List, Optional, Sequence, Tuple

F = Fraction


# ---------------------------------------------------------------------------
# Basic exact linear algebra
# ---------------------------------------------------------------------------

def mat_zero(n: int, m: int) -> List[List[F]]:
    return [[F(0) for _ in range(m)] for _ in range(n)]


def mat_identity(n: int) -> List[List[F]]:
    return [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]


def mat_mul(A: Sequence[Sequence[F]], B: Sequence[Sequence[F]]) -> List[List[F]]:
    n = len(A)
    k = len(B)
    m = len(B[0]) if k else 0
    if len(A[0]) != k:
        raise ValueError("incompatible matrix shapes")
    out = mat_zero(n, m)
    for i in range(n):
        for l in range(k):
            a = A[i][l]
            if a:
                for j in range(m):
                    out[i][j] += a * B[l][j]
    return out


def mat_vec(A: Sequence[Sequence[F]], v: Sequence[F]) -> List[F]:
    return [sum(A[i][j] * v[j] for j in range(len(v))) for i in range(len(A))]


def vec_mat(v: Sequence[F], A: Sequence[Sequence[F]]) -> List[F]:
    m = len(A[0])
    return [sum(v[i] * A[i][j] for i in range(len(v))) for j in range(m)]


def vec_dot(u: Sequence[F], v: Sequence[F]) -> F:
    return sum(u[i] * v[i] for i in range(len(u)))


def transpose(A: Sequence[Sequence[F]]) -> List[List[F]]:
    return [list(row) for row in zip(*A)]


def mat_pow(A: Sequence[Sequence[F]], k: int) -> List[List[F]]:
    n = len(A)
    if k < 0:
        raise ValueError("negative matrix power")
    out = mat_identity(n)
    base = [list(row) for row in A]
    while k:
        if k & 1:
            out = mat_mul(out, base)
        base = mat_mul(base, base)
        k >>= 1
    return out


def det(A: Sequence[Sequence[F]]) -> F:
    """Exact determinant by fraction Gaussian elimination."""
    n = len(A)
    if n == 0:
        return F(1)
    M = [[F(x) for x in row] for row in A]
    sign = 1
    out = F(1)
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            return F(0)
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
            sign = -sign
        pv = M[col][col]
        out *= pv
        for r in range(col + 1, n):
            fac = M[r][col] / pv
            if fac:
                for c in range(col, n):
                    M[r][c] -= fac * M[col][c]
    return out * sign


def inverse(A: Sequence[Sequence[F]]) -> List[List[F]]:
    """Exact Gauss-Jordan inverse; raises ValueError if singular."""
    n = len(A)
    M = [
        [F(x) for x in row] + [F(1) if i == j else F(0) for j in range(n)]
        for i, row in enumerate(A)
    ]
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
        M[col] = [x / pv for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                fac = M[r][col]
                M[r] = [M[r][j] - fac * M[col][j] for j in range(2 * n)]
    return [row[n:] for row in M]


def rref(A: Sequence[Sequence[F]]) -> Tuple[List[List[F]], List[int]]:
    """Reduced row echelon form and pivot columns (exact)."""
    if not A:
        return [], []
    M = [[F(x) for x in row] for row in A]
    rows = len(M)
    cols = len(M[0])
    pivots: List[int] = []
    r = 0
    for c in range(cols):
        piv = None
        for rr in range(r, rows):
            if M[rr][c] != 0:
                piv = rr
                break
        if piv is None:
            continue
        if piv != r:
            M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for rr in range(rows):
            if rr != r and M[rr][c] != 0:
                fac = M[rr][c]
                M[rr] = [M[rr][j] - fac * M[r][j] for j in range(cols)]
        pivots.append(c)
        r += 1
        if r == rows:
            break
    return M, pivots


def nullspace(A: Sequence[Sequence[F]]) -> List[List[F]]:
    """Exact basis of {v : A v = 0}, one vector per free column."""
    R, pivots = rref(A)
    cols = len(A[0]) if A else 0
    free = [j for j in range(cols) if j not in pivots]
    basis: List[List[F]] = []
    for f in free:
        v = [F(0) for _ in range(cols)]
        v[f] = F(1)
        for row, p in enumerate(pivots):
            v[p] = -R[row][f]
        basis.append(v)
    return basis


def charpoly(A: Sequence[Sequence[F]]) -> List[F]:
    """Characteristic polynomial det(xI-A), ascending coefficients [c_n,...,c_0].

    Faddeev-LeVerrier: returns [a0, a1, ..., an] with
        det(xI-A) = a0 + a1 x + ... + an x^n,  an = 1.
    """
    n = len(A)
    if n == 0:
        return [F(1)]
    c_desc = [F(1)]  # [1, c1, ..., cn] for x^n + c1 x^{n-1} + ... + cn
    B = mat_zero(n, n)
    for k in range(1, n + 1):
        AB = mat_mul(A, B) if k > 1 else [[F(x) for x in row] for row in A]
        tr = sum(AB[i][i] for i in range(n))
        ck = -tr / k
        c_desc.append(ck)
        B = [
            [AB[i][j] + (ck if i == j else F(0)) for j in range(n)]
            for i in range(n)
        ]
    # c_desc[j] is coefficient of x^{n-j}; ascending list is reversed
    return list(reversed(c_desc))


def trim_poly_asc(p: Sequence[F]) -> List[F]:
    out = [F(x) for x in p]
    while out and out[-1] == 0:
        out.pop()
    return out


def poly_eval_asc(p: Sequence[F], x) -> F:
    x = F(x)
    acc = F(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def rat_str(x) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def dec_str(x: F, digits: int = 12) -> str:
    return f"{float(x):.{digits}f}"


# ---------------------------------------------------------------------------
# Substochastic chain
# ---------------------------------------------------------------------------

@dataclass
class SubstochasticChain:
    Q: List[List[F]]
    labels: List[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.Q = [[F(x) for x in row] for row in self.Q]
        n = len(self.Q)
        if any(len(row) != n for row in self.Q):
            raise ValueError("Q must be square")
        if n == 0:
            raise ValueError("empty chain")
        for i in range(n):
            for j in range(n):
                if self.Q[i][j] < 0:
                    raise ValueError(f"negative entry at ({i},{j})")
            rs = sum(self.Q[i])
            if rs > 1:
                raise ValueError(f"row {i} sum {rs} > 1")
        self.n = n
        if not self.labels:
            self.labels = [f"s{i}" for i in range(n)]
        if len(self.labels) != n:
            raise ValueError("labels length mismatch")

    # -- elementary vectors -------------------------------------------------
    def one(self) -> List[F]:
        return [F(1) for _ in range(self.n)]

    def row_sums(self) -> List[F]:
        return [sum(row) for row in self.Q]

    def defects(self) -> List[F]:
        return [F(1) - rs for rs in self.row_sums()]

    def defect_vector(self) -> List[F]:
        return self.defects()

    # -- graph properties ---------------------------------------------------
    def _adj(self) -> List[List[int]]:
        return [[j for j in range(self.n) if self.Q[i][j] > 0] for i in range(self.n)]

    def reachable_from(self, i: int) -> List[int]:
        adj = self._adj()
        seen = {i}
        stack = [i]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return sorted(seen)

    def is_irreducible(self) -> bool:
        if self.n == 1:
            return self.Q[0][0] > 0
        adj = self._adj()
        for i in range(self.n):
            seen = {i}
            stack = [i]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            if len(seen) != self.n:
                return False
        return True

    def period(self) -> Optional[int]:
        """Period (gcd of closed-walk lengths) for irreducible Q, else None."""
        if not self.is_irreducible():
            return None
        adj = self._adj()
        # shortest-path distances from vertex 0
        dist = [-1] * self.n
        dist[0] = 0
        queue = [0]
        head = 0
        while head < len(queue):
            u = queue[head]
            head += 1
            for v in adj[u]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    queue.append(v)
        g = 0
        for u in range(self.n):
            for v in adj[u]:
                g = gcd(g, dist[u] + 1 - dist[v])
        g = abs(g)
        return 1 if g == 0 else g

    def is_primitive(self) -> bool:
        return self.is_irreducible() and self.period() == 1

    # -- survival / absorption / moments -----------------------------------
    def survival_vector(self, k: int) -> List[F]:
        """Q^k 1: survival probabilities after k events from each state."""
        return mat_vec(mat_pow(self.Q, k), self.one())

    def survival(self, init_dist: Sequence[F], k: int) -> F:
        return vec_dot(list(init_dist), self.survival_vector(k))

    def distribution_after(self, init_dist: Sequence[F], k: int) -> List[F]:
        """mu Q^k (subprobability vector on transient states)."""
        mu = [F(x) for x in init_dist]
        for _ in range(k):
            mu = vec_mat(mu, self.Q)
        return mu

    def absorption_prob_at(self, init_dist: Sequence[F], k: int) -> F:
        if k < 1:
            return F(0)
        d = self.defect_vector()
        mu = self.distribution_after(init_dist, k - 1)
        return vec_dot(mu, d)

    def fundamental_matrix(self) -> List[List[F]]:
        A = [[(F(1) if i == j else F(0)) - self.Q[i][j] for j in range(self.n)]
             for i in range(self.n)]
        return inverse(A)

    def mean_vector(self) -> List[F]:
        M = self.fundamental_matrix()
        return mat_vec(M, self.one())

    def mean(self, init_dist: Sequence[F]) -> F:
        return vec_dot(list(init_dist), self.mean_vector())

    def second_factorial_moment_vector(self) -> List[F]:
        """(E[tau(tau-1)])_i = 2 ((I-Q)^{-2}-(I-Q)^{-1}) 1."""
        M = self.fundamental_matrix()
        M2 = mat_mul(M, M)
        Mm = [[M2[i][j] - M[i][j] for j in range(self.n)] for i in range(self.n)]
        return [2 * x for x in mat_vec(Mm, self.one())]

    def second_factorial_moment(self, init_dist: Sequence[F]) -> F:
        return vec_dot(list(init_dist), self.second_factorial_moment_vector())

    def variance(self, init_dist: Sequence[F]) -> F:
        e = self.mean(init_dist)
        f2 = self.second_factorial_moment(init_dist)
        e2 = f2 + e
        return e2 - e * e

    # -- generating functions ----------------------------------------------
    def generating_function(self, init_dist: Sequence[F]) -> Tuple[List[F], List[F]]:
        """Return (D, N) with F(z)=sum_n S_n z^n = N(z)/D(z).

        D(z) = det(I - z Q) = z^s det(z^{-1} I - Q), ascending coefficients.
        N(z) is computed from the first s survival coefficients; deg N < s.
        """
        n = self.n
        cp = charpoly(self.Q)  # ascending: cp[k] coef of x^k, cp[n]=1
        # det(xI-Q) = sum cp[k] x^k; D(z)=z^n det(z^-1 I-Q)=sum cp[k] z^{n-k}
        D = [F(0) for _ in range(n + 1)]
        for k, c in enumerate(cp):
            D[n - k] = c
        D = trim_poly_asc(D)
        max_deg = max(len(D) - 1, n - 1)
        S = [self.survival(init_dist, k) for k in range(max_deg + 1)]
        N: List[F] = []
        for k in range(max_deg + 1):
            val = F(0)
            for i in range(min(k, len(D) - 1) + 1):
                val += D[i] * S[k - i]
            N.append(val)
        N = trim_poly_asc(N)
        return D, N

    def generating_mean_from_rational(self, init_dist: Sequence[F]) -> F:
        D, N = self.generating_function(init_dist)
        return poly_eval_asc(N, F(1)) / poly_eval_asc(D, F(1))

    # -- Collatz-Wielandt and m-step bounds --------------------------------
    def collatz_bounds(self, x: Sequence[F]) -> Tuple[F, F]:
        if len(x) != self.n:
            raise ValueError("x length mismatch")
        if any(F(v) <= 0 for v in x):
            raise ValueError("Collatz-Wielandt vector must be strictly positive")
        Qx = mat_vec(self.Q, [F(v) for v in x])
        ratios = [Qx[i] / F(x[i]) for i in range(self.n)]
        return min(ratios), max(ratios)

    def m_step_row_bounds(self, m: int) -> Tuple[F, F]:
        """c_m=min_i (Q^m 1)_i, C_m=max_i (Q^m 1)_i."""
        v = self.survival_vector(m)
        return min(v), max(v)

    def survival_bracket_mean(self, init_dist: Sequence[F], m: int) -> Tuple[F, F]:
        """Finite m-step exact bounds on E_tau from init_dist."""
        c, C = self.m_step_row_bounds(m)
        if C >= 1:
            raise ValueError("C_m >= 1; m too small for a finite upper bound")
        part = sum(self.survival(init_dist, j) for j in range(m))
        if c >= 1:
            raise ValueError("c_m >= 1; lower bound diverges (Q has a stochastic component)")
        lo = part / (F(1) - c)
        hi = part / (F(1) - C)
        return lo, hi

    # -- QSD and Doob transform --------------------------------------------
    def qsd_from_rational_rho(self, rho: F) -> List[F]:
        """Solve nu Q = rho nu, sum nu = 1, for rational rho."""
        n = self.n
        A = [[self.Q[j][i] - (rho if i == j else F(0)) for j in range(n)]
             for i in range(n)]
        ns = nullspace(A)
        if len(ns) != 1:
            raise ValueError(f"expected 1-dimensional nullspace, got {len(ns)}")
        v = ns[0]
        s = sum(v)
        if s == 0:
            raise ValueError("nullspace vector has zero sum")
        nu = [x / s for x in v]
        if any(x < 0 for x in nu):
            # try negation (if all <=0)
            if all(x <= 0 for x in nu):
                nu = [-x for x in nu]
            else:
                raise ValueError("QSD candidate has mixed signs")
        res = [sum(nu[i] * self.Q[i][j] for i in range(n)) - rho * nu[j]
               for j in range(n)]
        if any(r != 0 for r in res):
            raise ValueError("QSD residual nonzero")
        return nu

    def qsd_mean_from_rho(self, rho: F) -> F:
        if not (F(0) <= rho < F(1)):
            raise ValueError("rho must be in [0,1) for finite QSD mean")
        return F(1) / (F(1) - rho)

    def doob_transform(self, r: Sequence[F], rho: F) -> List[List[F]]:
        """P^h_{ij}=Q_{ij} r_j/(rho r_i); requires r_i>0, rho>0."""
        if rho <= 0:
            raise ValueError("Doob transform requires rho>0")
        n = self.n
        r = [F(x) for x in r]
        if any(x <= 0 for x in r):
            raise ValueError("right eigenvector must be strictly positive")
        P = [[self.Q[i][j] * r[j] / (rho * r[i]) for j in range(n)] for i in range(n)]
        for i in range(n):
            if sum(P[i]) != 1:
                raise ValueError(f"row {i} of Doob transform does not sum to 1")
            if any(x < 0 for x in P[i]):
                raise ValueError("negative Doob entry")
        return P

    # -- helpers -----------------------------------------------------------
    def e_i(self, i: int) -> List[F]:
        v = [F(0)] * self.n
        v[i] = F(1)
        return v

    def uniform(self) -> List[F]:
        return [F(1, self.n)] * self.n


# ---------------------------------------------------------------------------
# Exact checking utilities used by study/verify
# ---------------------------------------------------------------------------

def check_identity_residuals(chain: SubstochasticChain, init: Sequence[F],
                             horizon: int = 8) -> Dict[str, object]:
    """Return exact residuals of the core identities, for study/verify."""
    n = chain.n
    mu = [F(x) for x in init]
    d = chain.defect_vector()
    one = chain.one()
    M = chain.fundamental_matrix()
    S = [chain.survival(mu, k) for k in range(horizon + 1)]
    # S_n - S_{n+1} = mu Q^n d
    flux_res = []
    for k in range(horizon):
        rhs = vec_dot(chain.distribution_after(mu, k), d)
        flux_res.append(S[k] - S[k + 1] - rhs)
    # fundamental matrix identity
    A = [[(F(1) if i == j else F(0)) - chain.Q[i][j] for j in range(n)]
         for i in range(n)]
    AM = mat_mul(A, M)
    MI = mat_identity(n)
    fund_res = [[AM[i][j] - MI[i][j] for j in range(n)] for i in range(n)]
    # mean = sum survival
    e = chain.mean(mu)
    gen_res = chain.generating_mean_from_rational(mu) - e
    return {
        "survival": [rat_str(x) for x in S],
        "flux_residuals": [rat_str(x) for x in flux_res],
        "fundamental_residuals": [[rat_str(x) for x in row] for row in fund_res],
        "mean": rat_str(e),
        "generating_minus_linear_mean": rat_str(gen_res),
    }
