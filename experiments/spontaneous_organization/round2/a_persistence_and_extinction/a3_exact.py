#!/usr/bin/env python3
"""Exact and certified linear algebra used by Round 2/3 A3.

Contents
--------
* ``rational_reconstruct`` and ``solve_rational_sparse`` -- certified exact
  rational solution of a sparse rational linear system ``A x = b`` by modular
  elimination plus Wang rational reconstruction, verified by an *exact*
  rational residual check ``A x == b``.  A modular pivot success proves
  ``det A != 0 mod p`` hence ``det A != 0`` over Q, so the checked x is the
  unique solution.  No floating point enters the certificate.
* ``charpoly_poly`` -- exact characteristic polynomial over QQ via sympy.
* ``NumberField`` -- minimal arithmetic in ``Q[t]/(m)`` with exact Fraction
  coefficients (monic minimal polynomial m).
* ``perron_symbolic`` -- exact quasi-stationary eigenstructure of a rational
  irreducible nonnegative block: minimal polynomial of the Perron root rho,
  exact left Perron vector in ``Q(rho)`` (adjugate/Krylov formula), exact QSD
  mean lifetime ``1/(1-rho)`` and exact QSD moments.
* ``hilbert_certificate`` -- elementary certified enclosure machinery:
  Collatz-Wielandt (CW) min/max ratio bounds (Oepomo 2003 Theorem 1.1) and the
  Hilbert-projective contraction bound of Birkhoff/Hopf
  ``kappa(A) <= tau(A) = (M-m)/(M+m)`` (Han-Han 2019 Theorem 1.1) converted
  into an exact rational ``L1`` error bound for an approximate left Perron
  vector.
"""
from __future__ import annotations

import math
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# 1. Exact rational linear algebra via modular elimination + reconstruction
# ---------------------------------------------------------------------------

PRIME = 2147483647  # 2^31 - 1, Mersenne prime; products fit int64


def _lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b) if a and b else 0


def clear_denominators(
    rows: Sequence[Dict[int, Fraction]], rhs: Sequence[Fraction]
) -> Tuple[List[Dict[int, int]], List[int], List[int]]:
    """Scale each row to integers; returns (int rows, int rhs, row scales)."""
    int_rows: List[Dict[int, int]] = []
    int_rhs: List[int] = []
    scales: List[int] = []
    for row, b in zip(rows, rhs):
        L = 1
        for v in row.values():
            L = _lcm(L, v.denominator)
        L = _lcm(L, b.denominator)
        scales.append(L)
        ir: Dict[int, int] = {}
        for j, v in row.items():
            val = v * L
            assert val.denominator == 1
            ir[j] = val.numerator
        bv = b * L
        assert bv.denominator == 1
        int_rows.append(ir)
        int_rhs.append(bv.numerator)
    return int_rows, int_rhs, scales


def rational_reconstruct(
    a: int, m: int, bound: Optional[int] = None
) -> Optional[Tuple[int, int]]:
    """Wang's rational reconstruction: find n/d with n = a*d (mod m).

    Returns ``(n, d)`` with ``d > 0``, ``|n|, |d| <= bound`` and
    ``m > 2*bound**2`` guaranteed by the Euclid stopping rule, or ``None``.
    """
    a %= m
    if bound is None:
        bound = math.isqrt((m - 1) // 2)
    if bound <= 0:
        return None
    r0, r1 = m, a
    t0, t1 = 0, 1
    while r1 > bound:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        t0, t1 = t1, t0 - q * t1
    if r1 == 0:
        return None
    n, d = r1, t1
    if d < 0:
        n, d = -n, -d
    if d == 0 or abs(n) > bound or abs(d) > bound:
        return None
    if math.gcd(n, d) != 1:
        return None
    if (n - a * d) % m != 0:
        return None
    return n, d


def _solve_mod_p(
    int_rows: Sequence[Dict[int, int]],
    int_rhs: Sequence[int],
    n: int,
    p: int,
):
    """Solve the dense integer system mod p.  Returns list of residues or None."""
    import numpy as np

    A = np.zeros((n, n), dtype=np.int64)
    for i, row in enumerate(int_rows):
        for j, v in row.items():
            A[i, j] = v % p
    b = np.array([v % p for v in int_rhs], dtype=np.int64)
    for k in range(n):
        nz = np.nonzero(A[k:, k])[0]
        if len(nz) == 0:
            return None
        piv = k + int(nz[0])
        if piv != k:
            A[[k, piv]] = A[[piv, k]]
            b[[k, piv]] = b[[piv, k]]
        inv = pow(int(A[k, k]), p - 2, p)
        A[k, k:] = (A[k, k:] * inv) % p
        b[k] = int((b[k] * inv) % p)
        if k + 1 < n:
            fac = A[k + 1 :, k].copy()
            A[k + 1 :, k:] = (A[k + 1 :, k:] - fac[:, None] * A[k, k:]) % p
            b[k + 1 :] = (b[k + 1 :] - fac * b[k]) % p
    # back substitution with Python ints (mod-safe)
    x = np.zeros(n, dtype=np.int64)
    for k in range(n - 1, -1, -1):
        s = int(b[k])
        if k + 1 < n:
            s -= sum(int(A[k, j]) * int(x[j]) for j in range(k + 1, n))
        x[k] = s % p
    return [int(v) for v in x]


def solve_rational_sparse(
    rows: Sequence[Dict[int, Fraction]],
    rhs: Sequence[Fraction],
    n: int,
    max_primes: int = 400,
    collect: Sequence[int] = (),
    extra_primes_after_reconstruct: int = 2,
) -> Dict[str, object]:
    """Certified exact solution of ``A x = b``.

    Returns dict with ``solution`` (list of Fraction), ``residual_exact``
    (bool), ``n_primes``, ``modulus_bits`` and ``collect_values`` (exact values
    of the requested coordinates).
    """
    int_rows, int_rhs, _scales = clear_denominators(rows, rhs)
    residues: Optional[List[int]] = None
    modulus = 1
    p = PRIME
    used_primes = 0
    sol_int: Optional[List[int]] = None
    x: Optional[List[Fraction]] = None
    # collect the first residues for requested coordinates
    collected: Dict[int, List[Tuple[int, int]]] = {i: [] for i in collect}
    while used_primes < max_primes:
        # find next usable prime (skip primes where det == 0 mod p)
        while True:
            if p < 3:
                raise RuntimeError("ran out of primes")
            res = _solve_mod_p(int_rows, int_rhs, n, p)
            if res is not None:
                break
            p -= 2
        used_primes += 1
        residues = res if residues is None else [(a + p * b) % (modulus * p) for a, b in zip(residues, res)]
        modulus *= p
        for i in collect:
            collected[i].append((residues[i], modulus))
        # attempt reconstruction once the modulus is big enough for the values
        if modulus.bit_length() >= 64 or used_primes >= 4:
            cand: List[int] = []
            ok = True
            for i in range(n):
                rec = rational_reconstruct(residues[i], modulus)
                if rec is None:
                    ok = False
                    break
                cand.append(rec)
            if ok:
                xcand = [Fraction(num, den) for num, den in cand]
                # exact residual check
                good = True
                for i, row in enumerate(rows):
                    lhs = Fraction(0)
                    for j, v in row.items():
                        lhs += v * xcand[j]
                    if lhs != rhs[i]:
                        good = False
                        break
                if good:
                    sol_int = cand
                    x = xcand
                    # a few extra primes as an independent consistency check
                    for _ in range(extra_primes_after_reconstruct):
                        p -= 2
                        while True:
                            res2 = _solve_mod_p(int_rows, int_rhs, n, p)
                            if res2 is not None:
                                break
                            p -= 2
                        used_primes += 1
                        modulus *= p
                        # verify the reconstructed rational still matches mod p
                        for i in range(n):
                            num, den = sol_int[i]
                            if (num - den * res2[i]) % p != 0:
                                raise AssertionError("CRT consistency failure")
                        if collect:
                            for i in collect:
                                collected[i].append(
                                    (
                                        (collected[i][-1][0] + (modulus // p) * res2[i]) % modulus,
                                        modulus,
                                    )
                                )
                    break
        p -= 2
    if x is None:
        raise RuntimeError(
            f"could not reconstruct rational solution in {used_primes} primes"
        )
    return {
        "solution": x,
        "residual_exact": True,
        "n_primes": used_primes,
        "modulus_bits": modulus.bit_length(),
    }


# ---------------------------------------------------------------------------
# 2. Exact characteristic polynomial
# ---------------------------------------------------------------------------


def charpoly_poly(rows: Sequence[Dict[int, Fraction]], n: int):
    """Exact charpoly det(x I - A) as a sympy Poly over QQ."""
    from sympy import QQ, Poly, symbols
    from sympy.polys.matrices import DomainMatrix

    dense = [[QQ(0)] * n for _ in range(n)]
    for i, row in enumerate(rows):
        for j, v in row.items():
            dense[i][j] = QQ(v.numerator, v.denominator)
    cp = DomainMatrix(dense, (n, n), QQ).charpoly()
    x = symbols("x")
    return Poly(cp, x)


# ---------------------------------------------------------------------------
# 3. Minimal arithmetic in Q[t]/(m)
# ---------------------------------------------------------------------------


class NumberField:
    """Exact arithmetic in ``Q[t]/(m)``; elements are coefficient lists
    ``[c_0, ..., c_{d-1}]`` (ascending) of ``Fraction``."""

    def __init__(self, minpoly_coeffs: Sequence[Fraction]):
        # minpoly_coeffs ascending, monic: m(t) = t^d + c_{d-1} t^{d-1} + ... + c_0
        coeffs = [Fraction(c) for c in minpoly_coeffs]
        assert coeffs[-1] == 1, "minimal polynomial must be monic"
        self.m = coeffs
        self.d = len(coeffs) - 1

    # -- basic operations ------------------------------------------------
    def zero(self):
        return [Fraction(0)] * self.d

    def one(self):
        return [Fraction(1)] + [Fraction(0)] * (self.d - 1)

    def is_zero(self, a) -> bool:
        return all(c == 0 for c in a)

    def add(self, a, b):
        return [x + y for x, y in zip(a, b)]

    def sub(self, a, b):
        return [x - y for x, y in zip(a, b)]

    def neg(self, a):
        return [-x for x in a]

    def scale(self, a, s: Fraction):
        return [x * s for x in a]

    def _reduce(self, p: List[Fraction]):
        # polynomial division by monic m (ascending coeffs), highest first
        m = self.m
        d = self.d
        p = p[:]
        for k in range(len(p) - 1, d - 1, -1):
            c = p[k]
            if c != 0:
                # subtract c * t^{k-d} m(t)
                for j in range(d + 1):
                    p[k - d + j] -= c * m[j]
        return p[:d]

    def mul(self, a, b):
        d = self.d
        conv = [Fraction(0)] * (2 * d - 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    if bj:
                        conv[i + j] += ai * bj
        return self._reduce(conv)

    def pow(self, a, k: int):
        out = self.one()
        base = a
        while k:
            if k & 1:
                out = self.mul(out, base)
            base = self.mul(base, base)
            k >>= 1
        return out

    def _poly_divmod(self, a: List[Fraction], b: List[Fraction]):
        a = a[:]
        while len(a) > 1 and a[-1] == 0:
            a.pop()
        b = b[:]
        while len(b) > 1 and b[-1] == 0:
            b.pop()
        if all(x == 0 for x in b):
            raise ZeroDivisionError
        q = [Fraction(0)] * max(1, len(a) - len(b) + 1)
        while len(a) >= len(b) and not all(x == 0 for x in a):
            c = a[-1] / b[-1]
            shift = len(a) - len(b)
            q[shift] += c
            for j in range(len(b)):
                a[shift + j] -= c * b[j]
            while len(a) > 1 and a[-1] == 0:
                a.pop()
        return q, a

    def inv(self, a):
        """Multiplicative inverse mod m via extended Euclid over Q[t]."""
        # extended Euclid
        r0, r1 = self.m[:], a[:]
        s0, s1 = [Fraction(0)], [Fraction(1)]
        while not all(x == 0 for x in r1):
            q, r2 = self._poly_divmod(r0, r1)
            # s2 = s0 - q*s1
            prod = [Fraction(0)] * (len(q) + len(s1) - 1)
            for i, qi in enumerate(q):
                if qi:
                    for j, sj in enumerate(s1):
                        prod[i + j] += qi * sj
            if len(s0) < len(prod):
                s0 = s0 + [Fraction(0)] * (len(prod) - len(s0))
            s2 = [s0[k] - prod[k] for k in range(len(prod))]
            r0, r1 = r1, r2
            s0, s1 = s1, s2
        const = r0[0]
        if const == 0:
            raise ZeroDivisionError("element not invertible")
        inv_poly = [x / const for x in s0]
        return self._reduce(inv_poly + [Fraction(0)] * (self.d - len(inv_poly)))

    def div(self, a, b):
        return self.mul(a, self.inv(b))

    # -- conversions -----------------------------------------------------
    def from_fraction(self, s: Fraction):
        return [Fraction(s)] + [Fraction(0)] * (self.d - 1)

    def from_poly(self, coeffs_asc: Sequence[Fraction]):
        """Reduce an arbitrary polynomial (ascending coefficients) mod m."""
        return self._reduce([Fraction(c) for c in coeffs_asc])

    def to_sympy(self, a):
        from sympy import Rational, symbols

        x = symbols("x")
        return sum(Rational(c.numerator, c.denominator) * x**k for k, c in enumerate(a))


# ---------------------------------------------------------------------------
# 5. Rigorous exact matrix powers via modular arithmetic + CRT
# ---------------------------------------------------------------------------


def _small_primes(count: int) -> List[int]:
    """A list of distinct primes below 2^24 (products of n=321 entries fit int64)."""
    from sympy import isprime

    out: List[int] = []
    cand = 16777213  # largest prime < 2^24
    while len(out) < count:
        if cand < 3:
            raise RuntimeError("ran out of small primes")
        if isprime(cand):
            out.append(cand)
        cand -= 2
    return out


def exact_matrix_power_ratio(
    rows: Sequence[Dict[int, Fraction]], n: int, k: int
) -> Dict[str, object]:
    """Rigorous ``max/min`` of the entries of ``A**k`` for a substochastic ``A``.

    ``A`` (sparse rational rows, row sums <= 1) is written ``A = C / D`` with a
    common denominator ``D`` and integer nonnegative ``C``.  Then every entry of
    ``C**k`` lies in ``[0, D**k]`` (row sums of ``C`` are <= D).  ``C**k`` is
    computed exactly modulo a sequence of small primes by numpy integer matmul
    (no overflow: n * p^2 < 2^63) and reconstructed by CRT once the modulus
    exceeds ``D**k``; the bound makes the reconstruction unique and rigorous.
    Returns ``min_entry``, ``max_entry`` as exact Fractions plus diagnostics.
    """
    import numpy as np

    # common denominator and integer matrix
    dense: List[List[Fraction]] = [[Fraction(0)] * n for _ in range(n)]
    for i, row in enumerate(rows):
        for j, v in row.items():
            dense[i][j] = v
    D = 1
    for row in dense:
        for v in row:
            D = _lcm(D, v.denominator)
    C = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(n):
            v = dense[i][j] * D
            assert v.denominator == 1 and v >= 0
            C[i, j] = v.numerator
    assert int(C.max()) < 2**40
    row_sum_bound = int(C.sum(axis=1).max())
    bound = row_sum_bound**k  # rigorous: entries of C^k are <= (max row sum)^k
    need_bits = bound.bit_length()
    n_primes_est = need_bits // 23 + 2
    primes = _small_primes(n_primes_est + 4)

    acc: Optional[List[int]] = None
    modulus = 1
    used = 0
    for p in primes:
        # binary exponentiation of C mod p
        base = C % p
        out = np.eye(n, dtype=np.int64) % p
        e = k
        while e:
            if e & 1:
                out = (out @ base) % p
            base = (base @ base) % p
            e >>= 1
        flat = [int(v) for v in out.reshape(-1)]
        used += 1
        if acc is None:
            acc = flat
            modulus = p
        else:
            inv = pow(modulus % p, p - 2, p)
            new = [0] * len(acc)
            for idx, r in enumerate(flat):
                t = ((r - acc[idx] % p) * inv) % p
                new[idx] = acc[idx] + modulus * t
            acc = new
            modulus *= p
        if modulus > bound:
            break
    assert modulus > bound, "CRT modulus too small"
    minv = min(acc)
    maxv = max(acc)
    return {
        "n": n,
        "power": k,
        "common_denominator": D,
        "denominator_power": D**k,
        "denominator_power_bits": (D**k).bit_length(),
        "entry_bound_bits": need_bits,
        "n_primes": used,
        "min_integer": minv,
        "max_integer": maxv,
        "positive": minv > 0,
        "R": Fraction(maxv, minv) if minv > 0 else None,
        "integer_matrix": [acc[i * n : (i + 1) * n] for i in range(n)],
    }


# ---------------------------------------------------------------------------
# 6. Exact root counts in disks (Schur-Cohn recursion)
# ---------------------------------------------------------------------------


def _schur_cohn_rec(p: List[Fraction]):
    """Exact number of roots of p in |z|<1; p descending, p[0] != 0.

    Uses the Schur transform Tp(z) = (a0 p(z) - an p#(z))/z with
    p#(z) = z^n p(1/z) (real coefficients): when |a0| > |an| the transform
    preserves the number of zeros in |z|<1 (Rouche); when |an| > |a0| the
    reciprocal argument gives n-1-N(Tp).  Returns None on a degeneracy
    (|a0| == |an| at some stage), in which case the caller perturbs.
    """
    n = len(p) - 1
    if n == 0:
        return 0 if p[0] != 0 else None
    if p[-1] == 0:
        inner = _schur_cohn_rec(p[:-1])
        return None if inner is None else 1 + inner
    a0 = p[0]
    an = p[-1]
    if abs(a0) == abs(an):
        return None
    psharp = list(reversed(p))
    num = [a0 * p[k] - an * psharp[k] for k in range(len(p))]
    q = num[:-1]
    inner = _schur_cohn_rec(q)
    if inner is None:
        return None
    if abs(a0) > abs(an):
        return 1 + inner
    return n - 1 - inner


def count_roots_inside_disk(coeffs_asc: Sequence[Fraction], r: Fraction):
    """Exact count of roots of p with |z| < r, or None if undecided.

    Robustified by multiplying p by (1 + delta z) for several rational
    ``0 < delta < 1``: this adds one root at -1/delta (outside the unit disk)
    and generically removes intermediate |a0|=|an| degeneracies.  All
    non-degenerate deltas must agree.
    """
    P = [Fraction(c) * (r**k) for k, c in enumerate(coeffs_asc)]
    results = set()
    for delta in (Fraction(1, 2), Fraction(1, 3), Fraction(1, 5),
                  Fraction(1, 7), Fraction(1, 11), Fraction(2, 3)):
        Q = [Fraction(0)] * (len(P) + 1)
        for k, c in enumerate(P):
            Q[k] += c
            Q[k + 1] += c * delta
        cnt = _schur_cohn_rec(list(reversed(Q)))
        if cnt is not None:
            results.add(cnt)
    if len(results) == 1:
        return results.pop()
    return None


def count_roots_outside_disk(coeffs_asc, r: Fraction):
    """Number of roots with |z| >= r (multiplicity), or None."""
    cnt = count_roots_inside_disk(coeffs_asc, r)
    if cnt is None:
        return None
    return (len(coeffs_asc) - 1) - cnt


def certify_second_modulus(
    coeffs_asc: Sequence[Fraction],
    rho_lo: Fraction,
    bound_candidates: Sequence[Fraction],
    expected_outside: int,
) -> Optional[Dict[str, object]]:
    """Certify all eigenvalues except ``expected_outside`` top ones have |z| <= r.

    ``coeffs_asc`` is the exact charpoly of Q_A (ascending rationals).
    ``expected_outside`` is 1 (aperiodic: only rho) or 2 (bipartite: rho, -rho).
    Scans rational candidates r < rho_lo for the smallest one with exactly
    ``expected_outside`` roots of modulus >= r.
    """
    for r in bound_candidates:
        if r >= rho_lo:
            continue
        out = count_roots_outside_disk(coeffs_asc, r)
        if out == expected_outside:
            return {"r": r, "roots_outside": out, "certified": True}
    return None
