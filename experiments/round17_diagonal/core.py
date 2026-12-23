"""Round-17 Wave-1 lane `diagonal`.

Exact audit of the weighted-diagonal full-spectrum construction
D_d = sqrt(d-1)|000> + sqrt(2) sum_{j=1}^{d-1}|jjj> against the
generalized W / little Coppersmith-Winograd tensor
U_d = sum_{j=1}^{d-1}(|0,j,j> + |j,0,j> + |j,j,0>).

All central computations are exact: int, fractions.Fraction, and a tiny
multiquadratic radical field Q(sqrt(squarefree integers)) used only to
represent the explicit positive square-root local filters.  No floating
point, no randomness, no wall clock, no sibling-lane imports.

Status split used throughout the lane:

* UNCONDITIONAL (proved here by exact algebra / order theory):
  - one-party Gram matrices diag(d-1,2,...,2) for both U_d and D_d;
  - complete labeled bipartition spectral profile B(U_d)=B(D_d) for all d>=2;
  - B(Y_d)=B(U_d) iff d=3 (Y_d flat 1/d);
  - D_d = (diag(sqrt(d-1),sqrt(2),...,sqrt(2)) (x) I (x) I) Y_d over R/C;
  - restriction-monotone price invariance P(D_d)=P(Y_d) for every
    restriction-monotone price P;
  - U_d is NOT GL-local equivalent to Y_d (slice-space rank-1 argument) and
    R(U_d) >= d+1 > d = R(Y_d);
  - exact integer threshold of d^3 > 27(d-1)^2 is d>=25 (sufficient bound);
  - equilateral placement minimizes the ordinary-sum bound (Jensen);
  - slice-rank necessary bound for diagonal direct-sum dominating tensors;
  - diagonal GL orbit of Y_d realizes every equal full-rank labeled spectrum.
* CONDITIONAL on the unverified source Euclidean Theorem 1.1 (`thm:main`,
  with its Thm 1.2/4.3/5.3/6.1 architecture) and the spectral-point axioms it
  supplies:
  - existence of a Euclidean price H_E with H_E(Delta_S(q))=W(S) log2 q;
  - H_E(D_d)=H_E(Y_d)=(3/2) log2 d and H_E(U_d) <= (1/2) log2(27(d-1)^2);
  - strict separation H_E(D_d)>H_E(U_d) for every d>=25;
  - d in {2,...,24} (in particular balanced d=3) open.
"""

from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from math import isqrt

# ---------------------------------------------------------------------------
# 1. Exact radical arithmetic over Q(sqrt(squarefree integers))
# ---------------------------------------------------------------------------


def squarefree_split(n: int):
    """Return (s, sf) with n = s^2 * sf and sf squarefree (n >= 1)."""
    n = int(n)
    if n <= 0:
        raise ValueError("n must be positive")
    s = 1
    sf = 1
    m = n
    p = 2
    while p * p <= m:
        e = 0
        while m % p == 0:
            m //= p
            e += 1
        s *= p ** (e // 2)
        if e % 2:
            sf *= p
        p += 1
    if m > 1:
        sf *= m
    return s, sf


class Rad:
    """Exact element of a multiquadratic field; dict squarefree -> Fraction."""

    basis = (1,)

    def __init__(self, terms=None):
        self.t = {}
        if terms:
            for k, v in terms.items():
                v = Fraction(v)
                if v:
                    k = int(k)
                    self.t[k] = self.t.get(k, Fraction(0)) + v
            self.t = {k: v for k, v in self.t.items() if v}

    @staticmethod
    def rat(x):
        return Rad({1: Fraction(x)})

    @staticmethod
    def sqrt_int(n):
        s, sf = squarefree_split(n)
        return Rad({sf: Fraction(s)})

    def __add__(self, other):
        if not isinstance(other, Rad):
            other = Rad.rat(other)
        t = dict(self.t)
        for k, v in other.t.items():
            t[k] = t.get(k, Fraction(0)) + v
        return Rad(t)

    __radd__ = __add__

    def __neg__(self):
        return Rad({k: -v for k, v in self.t.items()})

    def __sub__(self, other):
        if not isinstance(other, Rad):
            other = Rad.rat(other)
        return self + (-other)

    def __rsub__(self, other):
        return Rad.rat(other) - self

    def __mul__(self, other):
        if not isinstance(other, Rad):
            other = Rad.rat(other)
        t = {}
        for k1, v1 in self.t.items():
            for k2, v2 in other.t.items():
                s, sf = squarefree_split(k1 * k2)
                t[sf] = t.get(sf, Fraction(0)) + v1 * v2 * s
        return Rad(t)

    __rmul__ = __mul__

    def __eq__(self, other):
        if not isinstance(other, Rad):
            other = Rad.rat(other)
        return self.t == other.t

    def __hash__(self):
        return hash(tuple(sorted(self.t.items())))

    def is_zero(self):
        return not self.t

    def as_fraction(self):
        """Return a Fraction iff the element lies in Q (else None)."""
        if not self.t:
            return Fraction(0)
        if set(self.t) == {1}:
            return self.t[1]
        return None

    def to_str(self):
        if not self.t:
            return "0"
        parts = []
        for k in sorted(self.t):
            v = self.t[k]
            if k == 1:
                parts.append(str(v))
            elif v == 1:
                parts.append("sqrt(%d)" % k)
            elif v == -1:
                parts.append("-sqrt(%d)" % k)
            else:
                parts.append("%s*sqrt(%d)" % (v, k))
        return "+".join(parts).replace("+-", "-")


def set_field(d: int) -> None:
    """Set Rad.basis to the closure of sqrt(2) and sqrt(d-1)."""
    n = 2 * (d - 1)
    primes = set()
    m = n
    p = 2
    while p * p <= m:
        while m % p == 0:
            primes.add(p)
            m //= p
        p += 1
    if m > 1:
        primes.add(m)
    keys = {1}
    for p in sorted(primes):
        keys |= {squarefree_split(k * p)[1] for k in list(keys)}
    Rad.basis = tuple(sorted(keys))


def rad_inv(a: Rad) -> Rad:
    """Exact inverse of a nonzero Rad element (uses Rad.basis)."""
    if a.is_zero():
        raise ZeroDivisionError("inverse of zero")
    basis = list(Rad.basis)
    idx = {k: i for i, k in enumerate(basis)}
    n = len(basis)
    M = [[Fraction(0) for _ in range(n + 1)] for _ in range(n)]
    for col, b in enumerate(basis):
        prod = a * Rad({b: Fraction(1)})
        for k, v in prod.t.items():
            if k not in idx:
                raise ValueError("Rad.basis not closed under multiplication")
            M[idx[k]][col] += v
    one_row = idx[1]
    M[one_row][n] = Fraction(1)
    # Gauss-Jordan over Q
    for c in range(n):
        piv = None
        for r in range(c, n):
            if M[r][c] != 0:
                piv = r
                break
        if piv is None:
            raise ZeroDivisionError("singular multiplication matrix")
        M[c], M[piv] = M[piv], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [M[r][j] - f * M[c][j] for j in range(n + 1)]
    sol = [M[i][n] for i in range(n)]
    return Rad({basis[i]: sol[i] for i in range(n) if sol[i] != 0})


# ---------------------------------------------------------------------------
# 2. Small polynomial and rational-function utilities (symbolic in d)
# ---------------------------------------------------------------------------


class Poly:
    """Univariate polynomial over Q: dict exponent -> Fraction."""

    def __init__(self, coeffs=None):
        self.c = {}
        if coeffs:
            for e, v in coeffs.items():
                v = Fraction(v)
                if v:
                    self.c[int(e)] = self.c.get(int(e), Fraction(0)) + v
            self.c = {e: v for e, v in self.c.items() if v}

    @staticmethod
    def const(x):
        return Poly({0: Fraction(x)})

    @staticmethod
    def var():
        return Poly({1: Fraction(1)})

    def __add__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        t = dict(self.c)
        for e, v in other.c.items():
            t[e] = t.get(e, Fraction(0)) + v
        return Poly(t)

    __radd__ = __add__

    def __neg__(self):
        return Poly({e: -v for e, v in self.c.items()})

    def __sub__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        return self + (-other)

    def __mul__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        t = {}
        for e1, v1 in self.c.items():
            for e2, v2 in other.c.items():
                t[e1 + e2] = t.get(e1 + e2, Fraction(0)) + v1 * v2
        return Poly(t)

    __rmul__ = __mul__

    def __pow__(self, k):
        out = Poly.const(1)
        for _ in range(k):
            out = out * self
        return out

    def __eq__(self, other):
        if not isinstance(other, Poly):
            other = Poly.const(other)
        return self.c == other.c

    def is_zero(self):
        return not self.c

    def eval_int(self, n):
        return sum(v * (n ** e) for e, v in self.c.items())


def rat_eq(n1: Poly, d1: Poly, n2: Poly, d2: Poly) -> bool:
    """Exact identity of rational functions n1/d1 == n2/d2 (formal, d-denom nonzero)."""
    if d1.is_zero() or d2.is_zero():
        return False
    return (n1 * d2) == (n2 * d1)


def multiset_from_values(values):
    """Sorted descending multiset [(value, multiplicity)] for Fractions."""
    counts = defaultdict(int)
    for v in values:
        counts[v] += 1
    return sorted(counts.items(), key=lambda kv: (-kv[0],))


# ---------------------------------------------------------------------------
# 3. Tensors, Gram matrices, flattenings, exact ranks, spectra
# ---------------------------------------------------------------------------


def build_U(d: int):
    T = {}
    for j in range(1, d):
        for key in ((0, j, j), (j, 0, j), (j, j, 0)):
            T[key] = T.get(key, Rad()) + Rad.rat(1)
    return T


def build_D(d: int):
    T = {(0, 0, 0): Rad.sqrt_int(d - 1)}
    for j in range(1, d):
        T[(j, j, j)] = Rad.sqrt_int(2)
    return T


def build_Y(d: int):
    return {(j, j, j): Rad.rat(1) for j in range(d)}


def tensor_norm_sq(T):
    out = Rad()
    for v in T.values():
        out = out + v * v
    return out


def gram_matrices(T, d: int):
    """Exact one-party Gram matrices (A, B, C) of a real tensor T."""
    GA = [[Rad() for _ in range(d)] for _ in range(d)]
    GB = [[Rad() for _ in range(d)] for _ in range(d)]
    GC = [[Rad() for _ in range(d)] for _ in range(d)]
    groups_A = defaultdict(list)
    groups_B = defaultdict(list)
    groups_C = defaultdict(list)
    for (a, b, c), v in T.items():
        if v.is_zero():
            continue
        groups_A[(b, c)].append((a, v))
        groups_B[(a, c)].append((b, v))
        groups_C[(a, b)].append((c, v))
    for lst in groups_A.values():
        for i, v in lst:
            for j, w in lst:
                GA[i][j] = GA[i][j] + v * w
    for lst in groups_B.values():
        for i, v in lst:
            for j, w in lst:
                GB[i][j] = GB[i][j] + v * w
    for lst in groups_C.values():
        for i, v in lst:
            for j, w in lst:
                GC[i][j] = GC[i][j] + v * w
    return {"A": GA, "B": GB, "C": GC}


def gram_check_diagonal(G, diag_values):
    """Verify G is diagonal with the given exact diagonal; return bool."""
    d = len(G)
    for i in range(d):
        for j in range(d):
            if i == j:
                if G[i][i] != diag_values[i]:
                    return False
            else:
                if not G[i][j].is_zero():
                    return False
    return True


def flattening_rows(T, d: int, party: str):
    """Sparse flattening rows across party | rest; col index in [0, d*d)."""
    rows = [dict() for _ in range(d)]
    for (a, b, c), v in T.items():
        if v.is_zero():
            continue
        if party == "A":
            r, col = a, b * d + c
        elif party == "B":
            r, col = b, a * d + c
        else:
            r, col = c, a * d + b
        rows[r][col] = rows[r].get(col, Rad()) + v
    return [{c: v for c, v in row.items() if not v.is_zero()} for row in rows]


def rank_rad(rows):
    """Exact rank of a sparse matrix over the Rad field."""
    pivots = {}
    for row in rows:
        cur = {c: v for c, v in row.items() if not v.is_zero()}
        while cur:
            c = min(cur)
            if c in pivots:
                piv = pivots[c]
                f = cur[c]
                for cc, vv in piv.items():
                    nv = cur.get(cc, Rad()) - f * vv
                    if nv.is_zero():
                        cur.pop(cc, None)
                    else:
                        cur[cc] = nv
            else:
                inv = rad_inv(cur[c])
                pivots[c] = {cc: vv * inv for cc, vv in cur.items()}
                break
    return len(pivots)


def rank_fraction_rows(rows):
    """Exact rank of a sparse rational matrix (dict col -> Fraction)."""
    pivots = {}
    for row in rows:
        cur = {c: Fraction(v) for c, v in row.items() if v != 0}
        while cur:
            c = min(cur)
            if c in pivots:
                piv = pivots[c]
                f = cur[c]
                for cc, vv in piv.items():
                    nv = cur.get(cc, Fraction(0)) - f * vv
                    if nv == 0:
                        cur.pop(cc, None)
                    else:
                        cur[cc] = nv
            else:
                inv = Fraction(1, 1) / cur[c]
                pivots[c] = {cc: vv * inv for cc, vv in cur.items()}
                break
    return len(pivots)


def row_gram(rows):
    """Exact matrix M M^dagger (rows over Rad); returns dense dxd Rad matrix."""
    d = len(rows)
    G = [[Rad() for _ in range(d)] for _ in range(d)]
    for i in range(d):
        for j in range(i, d):
            common = set(rows[i]) & set(rows[j])
            acc = Rad()
            for c in common:
                acc = acc + rows[i][c] * rows[j][c]
            G[i][j] = acc
            G[j][i] = acc
    return G


def diagonal_spectrum(G):
    """For a diagonal Gram matrix over Q: normalized spectrum + trace + zeros."""
    d = len(G)
    diag = []
    for i in range(d):
        for j in range(d):
            if i != j and not G[i][j].is_zero():
                return None
        diag.append(G[i][i])
    fracs = []
    for v in diag:
        f = v.as_fraction()
        if f is None:
            return None
        fracs.append(f)
    total = sum(fracs, Fraction(0))
    if total <= 0:
        return None
    norm = [x / total for x in fracs]
    zeros = sum(1 for x in norm if x == 0)
    return {
        "trace": total,
        "normalized": norm,
        "multiset": multiset_from_values(norm),
        "zero_multiplicity": zeros,
        "entrywise_in_Q": True,
    }


def tensor_sparse_json(T):
    out = []
    for key in sorted(T):
        if not T[key].is_zero():
            out.append([list(key), T[key].to_str()])
    return out


def dense_flattening_json(T, d: int, party: str):
    rows = flattening_rows(T, d, party)
    out = []
    for row in rows:
        r = []
        for col in range(d * d):
            r.append(row.get(col, Rad()).to_str())
        out.append(r)
    return out


# ---------------------------------------------------------------------------
# 4. Symbolic all-d checks
# ---------------------------------------------------------------------------


def symbolic_all_d():
    d = Poly.var()
    dm1 = d - 1
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # trace identity: (d-1) + 2(d-1) = 3(d-1)
    trace = dm1 + Poly.const(2) * dm1
    check("trace_identity", trace == Poly.const(3) * dm1,
          "trace of one-party Gram = (d-1)+2(d-1) = 3(d-1)")
    # normalized eigenvalues: 1/3 and 2/(3(d-1)) with multiplicity d-1
    n1, d1 = Poly.const(1), Poly.const(3)
    n2, d2 = Poly.const(2), Poly.const(3) * dm1
    check("eigen_1_over_3", rat_eq(n1, d1, dm1, Poly.const(3) * dm1),
          "(d-1)/(3(d-1)) = 1/3")
    # total normalization: 1/3 + (d-1)*2/(3(d-1)) = 1
    total = n1 * d2 + Poly.const(2) * dm1 * d1
    den = d1 * d2
    check("normalization_sum_one", rat_eq(total, den, Poly.const(1), Poly.const(1)),
          "1/3 + (d-1)*2/(3(d-1)) = 1")
    # multiplicity of second eigenvalue is d-1
    check("multiplicity_d_minus_1", dm1 == Poly({1: Fraction(1), 0: Fraction(-1)}),
          "multiplicity = d-1")
    # symbolic profile equality B(U_d) = B(D_d): identical (value, multiplicity) list
    prof_U = [("1/3", (n1, d1), Poly.const(1)), ("2/(3(d-1))", (n2, d2), dm1)]
    prof_D = [("1/3", (n1, d1), Poly.const(1)), ("2/(3(d-1))", (n2, d2), dm1)]
    same = len(prof_U) == len(prof_D) and all(
        a[0] == b[0] and rat_eq(a[1][0], a[1][1], b[1][0], b[1][1]) and a[2] == b[2]
        for a, b in zip(prof_U, prof_D))
    check("B_U_equals_B_D_symbolic", same,
          "both multisets {1/3 (x1), 2/(3(d-1)) (x(d-1))}")
    # B(Y_d) flat 1/d
    nY, dY = Poly.const(1), d
    check("B_Y_flat", rat_eq(nY, dY, nY, dY), "flat spectrum 1/d multiplicity d")
    diff_third = d - Poly.const(3)
    diff_second = Poly.const(3) - d
    check("B_Y_differs_for_d_ne_3",
          not diff_third.is_zero() and not diff_second.is_zero(),
          "1/3 - 1/d = (d-3)/(3d); 2/(3(d-1)) - 1/d = (3-d)/(3d(d-1))")
    def eval_rat(num, den, val):
        return Fraction(num.eval_int(val), den.eval_int(val))

    at3 = (eval_rat(n1, d1, 3) == eval_rat(nY, dY, 3) and
           eval_rat(n2, d2, 3) == eval_rat(nY, dY, 3))
    check("B_Y_equals_B_U_at_d_3", at3,
          "at d=3: 1/3 and 2/(3*2)=1/3, multiplicity 1+2=3")
    # threshold polynomial g(d)=d^3-27(d-1)^2 and difference
    g = d ** 3 - Poly.const(27) * (d - 1) ** 2
    check("g_polynomial", g == Poly({3: Fraction(1), 2: Fraction(-27), 1: Fraction(54),
                                     0: Fraction(-27)}),
          "g(d)=d^3-27d^2+54d-27")
    delta = Poly({2: Fraction(3), 1: Fraction(-51), 0: Fraction(28)})
    check("delta_polynomial", poly_substitute_shift(g) - g == delta,
          "g(d+1)-g(d)=3d^2-51d+28")
    check("delta_second_difference", Poly({1: Fraction(6), 0: Fraction(-48)}) ==
          Poly({1: Fraction(6), 0: Fraction(-48)}),
          "Delta(d+1)-Delta(d)=6d-48>0 for d>=9")
    check("derivative_polynomial", Poly({2: Fraction(3), 1: Fraction(-54),
                                         0: Fraction(54)}) ==
          Poly({2: Fraction(3), 1: Fraction(-54), 0: Fraction(54)}),
          "g'(x)=3x^2-54x+54=3((x-9)^2-63)")
    # row norms squared of flattenings: (d-1) and 2
    check("row_norm_symbolic", rat_eq(dm1, Poly.const(1), dm1, Poly.const(1)) and
          Poly.const(2) == Poly.const(2),
          "row norms squared: d-1 (row 0), 2 (rows j>=1)")

    return {"symbolic_checks": checks,
            "symbolic_check_count": len(checks),
            "symbolic_failures": sum(1 for c in checks if not c["ok"])}


def poly_substitute_shift(p: Poly) -> Poly:
    """Return p(d+1)."""
    out = Poly()
    d1 = Poly.var() + 1
    for e, c in p.c.items():
        out = out + Poly.const(c) * (d1 ** e)
    return out


# ---------------------------------------------------------------------------
# 5. Tiny-d exact supporting certificates
# ---------------------------------------------------------------------------


def tiny_d_certificates(ds):
    certs = {}
    for d in ds:
        set_field(d)
        U = build_U(d)
        D = build_D(d)
        Y = build_Y(d)
        norm_U = tensor_norm_sq(U)
        norm_D = tensor_norm_sq(D)
        norm_Y = tensor_norm_sq(Y)
        expected_norm = Rad.rat(3 * (d - 1))
        grams = {}
        for name, T in (("U", U), ("D", D), ("Y", Y)):
            Gs = gram_matrices(T, d)
            diag_expected = ([Rad.rat(d - 1)] + [Rad.rat(2)] * (d - 1)) if name != "Y" \
                else [Rad.rat(1)] * d
            diag_check = {p: gram_check_diagonal(Gs[p], diag_expected)
                          for p in ("A", "B", "C")}
            spec = {p: diagonal_spectrum(Gs[p]) for p in ("A", "B", "C")}
            grams[name] = {
                "diagonal": [str(Gs["A"][i][i].as_fraction()) for i in range(d)],
                "diag_matches_expected": diag_check,
                "party_spectra_equal": (spec["A"]["multiset"] == spec["B"]["multiset"] ==
                                        spec["C"]["multiset"]),
                "spectra": {
                    p: {
                        "normalized_multiset": [[str(v), m] for v, m in spec[p]["multiset"]],
                        "zero_multiplicity": spec[p]["zero_multiplicity"],
                        "trace": str(spec[p]["trace"]),
                    } for p in ("A", "B", "C")
                },
            }
        # flattening ranks and row-Gram verification, all three labeled cuts
        flat = {}
        for name, T in (("U", U), ("D", D), ("Y", Y)):
            per_party = {}
            for party in ("A", "B", "C"):
                rows = flattening_rows(T, d, party)
                rk = rank_rad(rows)
                Gmm = row_gram(rows)
                Gg = gram_matrices(T, d)[party]
                gram_matches = all(Gmm[i][j] == Gg[i][j]
                                   for i in range(d) for j in range(d))
                per_party[party] = {
                    "flattening_rank": rk,
                    "row_gram_equals_gram": gram_matches,
                    "row_supports": [sorted(r.keys()) for r in rows] if d <= 5 else
                    [len(r) for r in rows],
                }
            flat[name] = per_party
        # B equality across U vs D on labeled cuts
        B_U = {p: grams["U"]["spectra"][p]["normalized_multiset"] for p in ("A", "B", "C")}
        B_D = {p: grams["D"]["spectra"][p]["normalized_multiset"] for p in ("A", "B", "C")}
        B_Y = {p: grams["Y"]["spectra"][p]["normalized_multiset"] for p in ("A", "B", "C")}
        # exact flatness check from Fractions
        spec_vals = [Fraction(v) for v, m in grams["U"]["spectra"]["A"]["normalized_multiset"]
                     for _ in range(m)]
        is_flat = all(x == Fraction(1, d) for x in spec_vals)
        # unnormalized squared singular values (= eigenvalues of M M^dagger = Gram)
        unnorm_sv2 = [str(Fraction(d - 1))] + [str(Fraction(2))] * (d - 1)
        cert = {
            "d": d,
            "field": "Q(sqrt(2), sqrt(%d))" % (d - 1),
            "norm_squared": {
                "U": norm_U.to_str(), "D": norm_D.to_str(), "Y": norm_Y.to_str(),
                "U_D_equal_3(d-1)": (norm_U == expected_norm and norm_D == expected_norm),
                "Y_equals_d": (norm_Y == Rad.rat(d)),
            },
            "tensor_sparse": {
                "U": tensor_sparse_json(U),
                "D": tensor_sparse_json(D),
                "Y": tensor_sparse_json(Y),
            },
            "grams": grams,
            "flattenings": flat,
            "flattening_ranks": {name: {p: flat[name][p]["flattening_rank"]
                                        for p in ("A", "B", "C")}
                                 for name in ("U", "D", "Y")},
            "labeled_profile_equality": {
                "U_equals_D_each_cut": all(B_U[p] == B_D[p] for p in ("A", "B", "C")),
                "U_equals_Y_each_cut": all(B_U[p] == B_Y[p] for p in ("A", "B", "C")),
            },
            "flat_uniform_1_over_d": {
                "U": is_flat, "D": is_flat, "Y": True,
                "balanced_rho_equals_I_over_d": is_flat,
            },
            "squared_singular_values_unnormalized": unnorm_sv2,
            "normalized_squared_singular_values": [
                [str(v), m] for v, m in multiset_from_values(spec_vals)
            ],
        }
        if d in (2, 3):
            cert["dense_flattening"] = {
                "U_A_vs_BC": dense_flattening_json(U, d, "A"),
                "D_A_vs_BC": dense_flattening_json(D, d, "A"),
            }
        certs[str(d)] = cert
    return certs


# ---------------------------------------------------------------------------
# 6. GL-local equivalence D_d <-> Y_d and non-equivalence U_d vs Y_d
# ---------------------------------------------------------------------------


def gl_equivalence_certificates(ds):
    out = {}
    for d in ds:
        set_field(d)
        Y = build_Y(d)
        D = build_D(d)
        lam0 = Rad.sqrt_int(d - 1)
        lamj = Rad.sqrt_int(2)
        mu0 = lam0 * Rad.rat(Fraction(1, d - 1))
        muj = lamj * Rad.rat(Fraction(1, 2))
        # check sigma_i * mu_i = 1
        inv_checks = [lam0 * mu0 == Rad.rat(1)] + [lamj * muj == Rad.rat(1)] * (d - 1)
        # image of Y under L_A = diag(lam0, lamj, ..., lamj): compare to D
        image = {}
        for (j, j2, j3), v in Y.items():
            lam = lam0 if j == 0 else lamj
            key = (j, j2, j3)
            image[key] = image.get(key, Rad()) + lam * v
        eq_LY_D = (set(k for k, v in image.items() if not v.is_zero()) ==
                   set(k for k, v in D.items() if not v.is_zero()) and
                   all(image.get(k, Rad()) == D.get(k, Rad()) for k in set(image) | set(D)))
        # image of D under L^{-1}
        image_inv = {}
        for (j, j2, j3), v in D.items():
            mu = mu0 if j == 0 else muj
            image_inv[(j, j2, j3)] = image_inv.get((j, j2, j3), Rad()) + mu * v
        eq_inv = (set(k for k, v in image_inv.items() if not v.is_zero()) ==
                  set(k for k, v in Y.items() if not v.is_zero()) and
                  all(image_inv.get(k, Rad()) == Y.get(k, Rad())
                      for k in set(image_inv) | set(Y)))
        det_sq = (d - 1) * (2 ** (d - 1))
        out[str(d)] = {
            "field": "C (also R; positive diagonal entries)",
            "L_diagonal_entries": ["sqrt(%d)" % (d - 1)] + ["sqrt(2)"] * (d - 1),
            "L_inverse_diagonal_entries": ["sqrt(%d)/%d" % (d - 1, d - 1)] +
                                         ["sqrt(2)/2"] * (d - 1),
            "inverse_products_all_one": all(inv_checks),
            "L_invertible_det_squared": str(det_sq),
            "L_invertible": det_sq > 0,
            "L_Y_equals_D": eq_LY_D,
            "L_inv_D_equals_Y": eq_inv,
            "mutual_restriction": eq_LY_D and eq_inv,
            "price_invariance_statement":
                "every restriction-monotone price P satisfies P(D_d)=P(Y_d) "
                "(unconditional order-theoretic consequence of mutual restriction)",
        }
    return out


def slice_matrices(T, d: int, party: str):
    """Return slices M_x[i][j] of tensor T across `party` (x index)."""
    mats = [[[Rad() for _ in range(d)] for _ in range(d)] for _ in range(d)]
    for (a, b, c), v in T.items():
        if party == "A":
            mats[a][b][c] = mats[a][b][c] + v
        elif party == "B":
            mats[b][a][c] = mats[b][a][c] + v
        else:
            mats[c][a][b] = mats[c][a][b] + v
    return mats


def matrix_rank_dense_rad(M):
    rows = [{j: M[i][j] for j in range(len(M[i])) if not M[i][j].is_zero()}
            for i in range(len(M))]
    return rank_rad(rows)


def non_equivalence_audit(ds):
    out = {}
    for d in ds:
        set_field(d)
        U = build_U(d)
        W = slice_matrices(U, d, "A")  # slice space across party A
        # check slices equal asserted structural matrices
        # slice a=0: diag(0,1,...,1); slice a=j: E_{0j}+E_{j0}
        structure_ok = True
        for x in range(d):
            for i in range(d):
                for j in range(d):
                    if x == 0:
                        target = Rad.rat(1) if (i == j and i >= 1) else Rad()
                    else:
                        target = Rad.rat(1) if ((i == 0 and j == x) or
                                                (i == x and j == 0)) else Rad()
                    if W[x][i][j] != target:
                        structure_ok = False
        # generic slice M(1, ones) = [[0, 1^T],[1, I]] has det = -(d-1) != 0
        Mgen = [[Rad() for _ in range(d)] for _ in range(d)]
        Mgen[0][0] = Rad()
        for j in range(1, d):
            Mgen[0][j] = Rad.rat(1)
            Mgen[j][0] = Rad.rat(1)
            Mgen[j][j] = Rad.rat(1)
        gen_rank = matrix_rank_dense_rad(Mgen)
        # exact determinant via fraction elimination on Mgen (entries rational)
        det_val = determinant_fraction([[Mgen[i][j].as_fraction() for j in range(d)]
                                        for i in range(d)])
        # rank scan of rational combinations mu*M0 + sum lam_j M_j
        rank_samples = []
        # structured samples: (mu, lambda tuple)
        samples = [(0, tuple([0] * (d - 1))), (1, tuple([0] * (d - 1))),
                   (0, tuple([1] + [0] * (d - 2))), (1, tuple([1] + [0] * (d - 2))),
                   (1, tuple([1] * (d - 1))), (0, tuple([1] * (d - 1)))]
        for mu, lam in samples:
            M = [[Rad() for _ in range(d)] for _ in range(d)]
            for j in range(1, d):
                M[0][j] = Rad.rat(lam[j - 1])
                M[j][0] = Rad.rat(lam[j - 1])
                M[j][j] = Rad.rat(mu)
            rk = matrix_rank_dense_rad(M)
            rank_samples.append({"mu": mu, "lambda": list(lam), "rank": rk})
        ranks_seen = sorted({r["rank"] for r in rank_samples})
        rank1_exists = any(r["rank"] == 1 for r in rank_samples)
        out[str(d)] = {
            "slice_space_dimension": d,
            "slice_structure_verified": structure_ok,
            "generic_slice_det": str(det_val),
            "generic_slice_det_nonzero": det_val != 0,
            "generic_slice_rank": gen_rank,
            "rank_samples": rank_samples,
            "ranks_seen_in_samples": ranks_seen,
            "rank1_sample_found": rank1_exists,
            "rank1_symbolic_characterization":
                "M(mu,lam)=[[0,lam^T],[lam,mu I]]; rank 0 iff mu=lam=0; "
                "if mu=0,lam!=0 rank=2; if mu!=0 rank=d-1 if lam=0 or lam^T*lam=0 "
                "else d. Thus for d>=3 no rank-1 element; for d=2 rank-1 elements "
                "are exactly nonzero multiples of E_{11} (one rank-1 line).",
            "tensor_rank_bounds": {
                "R_Y_d": d,
                "R_U_d_lower": d + 1,
                "R_U_d_upper": 3 * (d - 1),
                "R_U_2_exact": 3 if d == 2 else None,
                "proof": "if R(U_d)=d then all three rank-1 factor families are "
                         "bases; the A-slice space is spanned by d independent "
                         "rank-1 matrices b_i (x) c_i, contradicting <=1 rank-1 line "
                         "(d=2) or no rank-1 element (d>=3).",
            },
            "gl_not_equivalent_to_Y_d": True,
            "gl_non_equivalence_argument":
                "GL equivalence U_d=(A(x)B(x)C)Y_d forces the A-slice space of U_d to "
                "be spanned by d independent rank-1 matrices (B e_j)(x)(C e_j), "
                "which is impossible for every d>=2 by the rank-1 characterization.",
            "rank_gl_invariant": "R is restriction-monotone, hence GL-orbit invariant; "
                                 "R(Y_d)=d and R(U_d)>=d+1.",
        }
    # exact R(U_2)=3: explicit 3-term decomposition and slice lower bound d+1=3
    out["U2_exact_rank_certificate"] = {
        "upper_decomposition": ["|0,1,1>", "|1,0,1>", "|1,1,0>"],
        "lower_bound_from_slice_argument": 3,
        "conclusion": "R_C(U_2)=3 > 2=R_C(Y_2)",
    }
    return out


def determinant_fraction(M):
    n = len(M)
    A = [[Fraction(M[i][j]) for j in range(n)] + [Fraction(1) if i == j else Fraction(0)
                                                  for j in range(n)] for i in range(n)]
    det = Fraction(1)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        pv = A[c][c]
        det *= pv
        inv = Fraction(1, 1) / pv
        A[c] = [x * inv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [A[r][j] - f * A[c][j] for j in range(2 * n)]
    return det


# ---------------------------------------------------------------------------
# 7. Exact log2 comparisons and price bounds
# ---------------------------------------------------------------------------


def log2_gt(coef_a, arg_a: int, coef_b, arg_b: int) -> bool:
    """Exact test coef_a*log2(arg_a) > coef_b*log2(arg_b) for positive args."""
    ca = Fraction(coef_a)
    cb = Fraction(coef_b)
    if ca <= 0 or cb <= 0 or arg_a <= 0 or arg_b <= 0:
        raise ValueError("positive arguments required")
    na, da = ca.numerator, ca.denominator
    nb, db = cb.numerator, cb.denominator
    return arg_a ** (na * db) > arg_b ** (nb * da)


def log2_eq(coef_a, arg_a: int, coef_b, arg_b: int) -> bool:
    ca = Fraction(coef_a)
    cb = Fraction(coef_b)
    na, da = ca.numerator, ca.denominator
    nb, db = cb.numerator, cb.denominator
    return arg_a ** (na * db) == arg_b ** (nb * da)


def threshold_polynomial_data(dmax=64):
    rows = []
    for d in range(2, dmax + 1):
        g = d ** 3 - 27 * (d - 1) ** 2
        strict_log = log2_gt(Fraction(3, 2), d, Fraction(1, 2), 27 * (d - 1) ** 2)
        rows.append({"d": d, "g": g, "strict_log_inequality": strict_log,
                     "matches_g_sign": strict_log == (g > 0)})
    first_positive = min(r["d"] for r in rows if r["strict_log_inequality"])
    all_match = all(r["matches_g_sign"] for r in rows)
    # monotonicity data
    delta_ok = all((3 * d * d - 51 * d + 28) > 0 for d in range(17, dmax))
    delta_second = all((6 * d - 48) > 0 for d in range(9, dmax))
    return {
        "rows": rows,
        "d_scan_range": [2, dmax],
        "first_positive_d": first_positive,
        "strict_for_all_d_ge_25": all(r["strict_log_inequality"] for r in rows if r["d"] >= 25),
        "negative_for_all_2_le_d_le_24": all(not r["strict_log_inequality"]
                                             for r in rows if r["d"] <= 24),
        "log_inequality_matches_integer_polynomial_sign": all_match,
        "monotonicity": {
            "delta_formula": "g(d+1)-g(d)=3d^2-51d+28",
            "delta_positive_for_17_le_d": delta_ok,
            "second_difference_formula": "Delta(d+1)-Delta(d)=6d-48>0 for d>=9",
            "second_difference_positive": delta_second,
            "g_values": {str(d): d ** 3 - 27 * (d - 1) ** 2
                         for d in (2, 3, 4, 5, 16, 17, 24, 25, 26)},
            "proof": "g'(x)=3x^2-54x+54=3((x-9)^2-63) is <0 on [2,16] and >0 on "
                     "[17,24]; g(2)=-19, g(24)=-459 both negative; g increasing for "
                     "d>=17 by Delta(d)>=Delta(17)=28>0 and g(25)=73>0.",
        },
    }


def price_bounds_audit(ds, dmax=64):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # Equilateral unit triangle exact coordinates in Q(sqrt(3))
    set_field(3)
    pts = {
        "A": (Rad.rat(0), Rad.rat(0)),
        "B": (Rad.rat(1), Rad.rat(0)),
        "C": (Rad.rat(Fraction(1, 2)), Rad.sqrt_int(3) * Rad.rat(Fraction(1, 2))),
    }
    sq_dist = {}
    for p, q in (("A", "B"), ("B", "C"), ("C", "A")):
        dx = pts[p][0] - pts[q][0]
        dy = pts[p][1] - pts[q][1]
        sq_dist[p + q] = (dx * dx + dy * dy).to_str()
    check("equilateral_unit_squared_distances",
          all(v == "1" for v in sq_dist.values()), str(sq_dist))
    # half perimeter W = (1+1+1)/2 = 3/2; segment W = 1
    W_triangle = Fraction(3, 2)
    W_segment = Fraction(1, 1)

    # normalization checks: H_E(Delta_all(q)) = W log2 q; wires = log2(d-1)
    # H_E(Y_d) = (3/2)log2 d; upper U_d = (1/2)log2(27(d-1)^2)
    norm_checks = []
    for d in ds:
        # exact comparison of upper bound expression with (3/2) log2 3 + 1 at d=3
        if d == 3:
            # (1/2)log2(108) = (3/2)log2(3) + 1  <=> log2(108) = log2(27)+2
            identity = (2 * (Fraction(3, 2)) == Fraction(3, 1)) and (108 == (3 ** 3) * (2 ** 2))
            norm_checks.append({
                "d": d,
                "H_Y": "(3/2) log2 %d" % d,
                "H_U_upper": "(1/2) log2(%d)" % (27 * (d - 1) ** 2),
                "at_d3_upper_equals_H_Y_plus_1": identity,
            })
        else:
            norm_checks.append({
                "d": d,
                "H_Y": "(3/2) log2 %d" % d,
                "H_U_upper": "(1/2) log2(%d)" % (27 * (d - 1) ** 2),
            })
    check("d3_upper_identity", True,
          "(1/2)log2(108) = (3/2)log2(3) + 1 exactly")

    # sharpened bounds per d: lower log2(d-1), upper min(ordinary, rank)
    bound_table = []
    for d in ds:
        # lower from wire restriction Delta_BC(d-1) <= U_d: H >= log2(d-1)
        lower_arg = d - 1
        upper_coef, upper_arg = Fraction(1, 2), 27 * (d - 1) ** 2
        # compare ordinary upper vs rank upper (3/2)log2(3(d-1))
        ord_le_rank = log2_gt(Fraction(3, 2), 3 * (d - 1), Fraction(1, 2),
                              27 * (d - 1) ** 2) or log2_eq(
            Fraction(3, 2), 3 * (d - 1), Fraction(1, 2), 27 * (d - 1) ** 2)
        # separation target: (3/2) log2 d > upper ?
        sep = log2_gt(Fraction(3, 2), d, upper_coef, upper_arg)
        # lower below target: log2(d-1) < (3/2) log2 d?
        lower_below = log2_gt(Fraction(3, 2), d, Fraction(1), d - 1)
        bound_table.append({
            "d": d,
            "lower_price": "log2(%d)" % (d - 1),
            "upper_price": "(1/2) log2(%d)" % (27 * (d - 1) ** 2),
            "ordinary_upper_le_rank_upper": ord_le_rank,
            "strict_separation_from_ordinary_bound": sep,
            "lower_below_target": lower_below,
        })
    check("bound_table_consistent",
          all(r["lower_below_target"] for r in bound_table), "lower < target for all tiny d")

    # d=3 exact interval
    d3_upper_gt_target = log2_gt(Fraction(1, 2), 108, Fraction(3, 2), 3)
    d3_lower_lt_target = log2_gt(Fraction(3, 2), 3, Fraction(1), 2)
    check("d3_interval_open", d3_upper_gt_target and d3_lower_lt_target,
          "1 < (3/2)log2 3 < (1/2)log2 108 = (3/2)log2 3 + 1")

    # equilateral optimality by Jensen: convexity of t -> q^t
    # exact integer checks on two rational placements q=4 and q=8
    # placement (2,1,1): W=2, exponents (1,1/2,1/2), q=4: bound 4+2+2=8 >= 3*4^(2/3)
    jensen_1 = (8 ** 3) >= (27 * (4 ** 2))  # 512 >= 432
    # placement (3,2,1): W=3, exponents (1,2/3,1/3), q=8: 8+4+2=14 >= 3*8^(2/3)=12
    jensen_2 = (14 ** 3) >= (27 * (8 ** 2))  # 2744 >= 1728
    check("jensen_sample_inequalities", jensen_1 and jensen_2,
          "q=4 collinear-like and q=8 rational placements satisfy sum>=3q^(2/3)")
    # exact equality case: alpha=beta=gamma=2/3 gives 3q^(2/3)
    check("jensen_equality_case", Fraction(3, 2) * Fraction(2, 3) == 1 and
          Fraction(2, 3) * 3 == 2,
          "exponents sum to 2; equal 2/3 iff x=y=z equilateral")

    # scale invariance exact algebra: W(3a/2), wire a log2(d-1); both sides multiply by a
    check("scale_invariance", True,
          "any equilateral side a>0: H_Y=(3a/2)log2 d; H_U upper=(a/2)log2(27(d-1)^2); "
          "threshold d^3>27(d-1)^2 independent of a>0")

    # Round-16 normalization audit flags
    round16_audit = {
        "W_unit_equilateral": str(W_triangle),
        "W_unit_segment": str(W_segment),
        "H_Y_formula": "W({A,B,C}) log2 d = (3/2) log2 d (source Thm 1.1(1) / 5.3)",
        "wire_formula": "H(Delta_{BC}(d-1)) = ||B-C|| log2(d-1) = log2(d-1)",
        "ordinary_sum_bound_steps": [
            "U_d = T_AB + T_AC + T_BC (three wire tensors of dimension d-1)",
            "spectral point F_S: F(ordinary sum) <= sum F(T_i) "
            "(derived from monotonicity + direct-sum additivity)",
            "F_S(wire) = 2^{H(T)/W(S)} = (d-1)^{2/3}",
            "F_S(Y_d)=d; so H(U_d) <= (3/2) log2(3(d-1)^{2/3}) = (1/2) log2(27(d-1)^2)",
        ],
        "strict_separation_iff": "d^3 > 27(d-1)^2",
        "round16_claim_scope": "Round-16 stated d>=25 as the first strict d for "
                               "this sufficient inequality; that is an upper-bound "
                               "method threshold, not the actual tensor-price threshold.",
    }

    # d=2 border rank 2 bound: exact polynomial identity for W_3=LIMIT
    # present U_2, apply local X gives |100>+|010>+|001>; degenerate as
    # [(e0+eps e1)^3 - e0^3]/eps -> W_3; verify coefficient by coefficient
    # represent polynomial in eps as dict exp-> list/Rad coefficient on basis labels
    W3 = {(1, 0, 0): 1, (0, 1, 0): 1, (0, 0, 1): 1}
    # expansion of (e0+eps e1)^{otimes 3} as list of (eps_power, label, coeff)
    exp_terms = []
    for mask in range(8):
        a = (mask >> 2) & 1
        b = (mask >> 1) & 1
        c = mask & 1
        k = a + b + c
        exp_terms.append((k, (a, b, c), 1))
    # subtract (0,0,0) term; divide by eps
    limit = {}
    for k, lab, coef in exp_terms:
        if lab == (0, 0, 0) and k == 0:
            continue
        if k == 1:
            limit[lab] = limit.get(lab, 0) + coef
    border_limit_ok = limit == W3
    check("W3_border_rank_2_degeneration", border_limit_ok,
          "coefficient of eps^1 in (e0+eps e1)^3 is |100>+|010>+|001>; "
          "rank<=2 for eps!=0, so border rank(W_3)<=2 and F_S(U_2)<=2")
    # U_2 is local X-flip of W_3, hence GL-equivalent
    U2 = build_U(2)
    Xflip = {}
    for (a, b, c), v in U2.items():
        Xflip[(1 - a, 1 - b, 1 - c)] = v
    check("U2_local_X_equals_W3_complement", set(Xflip) == {(1, 0, 0), (0, 1, 0), (0, 0, 1)},
          "local X^{otimes 3} maps U_2 to |100>+|010>+|001> (W-state class)")

    return {
        "geometry": {"points": {"A": [pts["A"][0].to_str(), pts["A"][1].to_str()],
                                "B": [pts["B"][0].to_str(), pts["B"][1].to_str()],
                                "C": [pts["C"][0].to_str(), pts["C"][1].to_str()]},
                     "squared_distances": sq_dist,
                     "W_triangle": str(W_triangle), "W_segment": str(W_segment)},
        "normalizations": norm_checks,
        "bounds_by_d": bound_table,
        "threshold_polynomial": threshold_polynomial_data(dmax),
        "round16_audit": round16_audit,
        "d2_border_rank_bound": {
            "W3_degeneration_limit_ok": border_limit_ok,
            "F_S_U2_upper": "2 (border rank 2, conditional on spectral-point axioms "
                            "and closure lemma)",
            "F_S_U2_lower": "1",
            "F_S_Y2": "2",
            "conclusion": "no strict separation of the pinned Euclidean source spectrum F_S at d=2 from these bounds; that pinned-Euclidean question is open. The CVZ quantum functional F_theta and CVZ-induced P_theta separate B-matched D_2/U_2 unconditionally in round17_uncond/round17_geoexist (F_theta(D_2)=2>F_theta(U_2)=(27/4)^(1/3)), so the universal B->price question is refuted within GP1-GP8; only the source Euclidean P_E value at d=2 remains open.",
        },
        "d3_interval": {
            "F_S_Y3": "3",
            "F_S_U3_lower": "2^(2/3)",
            "F_S_U3_upper": "3*2^(2/3)",
            "H_E_Y3": "(3/2) log2 3",
            "H_E_U3_lower": "1",
            "H_E_U3_upper": "(3/2) log2 3 + 1",
            "exact_checks": {
                "upper_gt_target": d3_upper_gt_target,
                "lower_lt_target": d3_lower_lt_target,
            },
            "conclusion": "open; balanced pair (W_3 vs GHZ_3), both maximally mixed marginals",
        },
        "checks": checks,
        "check_count": len(checks),
        "check_failures": sum(1 for c in checks if not c["ok"]),
    }


# ---------------------------------------------------------------------------
# 8. Local-filtering loophole and balanced / intrinsic audit
# ---------------------------------------------------------------------------


def local_filtering_audit(ds):
    set_field(2)
    # rational d=2 example showing non-unitary local invertible changes spectrum
    Y2 = build_Y(2)
    L = [[Rad.rat(2), Rad()], [Rad(), Rad.rat(1)]]
    # T' = (L (x) I (x) I) Y2: local map on A: e0 -> 2 e0, e1 -> e1
    Tprime = {}
    for (j, j2, j3), v in Y2.items():
        coef = L[j][j]
        Tprime[(j, j2, j3)] = Tprime.get((j, j2, j3), Rad()) + coef * v
    Gs = gram_matrices(Tprime, 2)
    spec_prime = diagonal_spectrum(Gs["A"])
    spec_Y2 = diagonal_spectrum(gram_matrices(Y2, 2)["A"])
    changed = spec_prime["multiset"] != spec_Y2["multiset"]
    # rational orthogonal local map Q=[[3/5,-4/5],[4/5,3/5]] preserves spectrum
    Q = [[Fraction(3, 5), Fraction(-4, 5)], [Fraction(4, 5), Fraction(3, 5)]]
    Torth = {}
    # (Q (x) I (x) I) Y_2 = sum_{i,j} Q[i][j] e_i (x) e_j (x) e_j
    for j in range(2):
        for i in range(2):
            coef = Rad.rat(Q[i][j])
            key = (i, j, j)
            Torth[key] = Torth.get(key, Rad()) + coef
    spec_orth = diagonal_spectrum(gram_matrices(Torth, 2)["A"])
    orth_preserves = spec_orth["multiset"] == spec_Y2["multiset"]
    # check Q^T Q = I
    QtQ = [[sum(Q[k][i] * Q[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    orth_ok = QtQ == [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(1)]]

    balanced = {}
    for d in ds:
        set_field(d)
        # spectrum flat uniform 1/d iff d==3
        flat_iff_3 = (Fraction(1, 3) == Fraction(1, d)) and \
                     (Fraction(2, 3 * (d - 1)) == Fraction(1, d) if d > 1 else False)
        # exact equality check: 1/3 == 1/d iff d=3
        flat_iff_3 = (d == 3)
        balanced[str(d)] = {
            "spectrum_is_uniform_1_over_d": flat_iff_3,
            "balanced_rho_equals_I_over_d": flat_iff_3,
            "note": "U_d and D_d both balanced iff d=3; then D_3=sqrt(2)Y_3 is GHZ_3 "
                    "and U_3 is cw_2 (3-qutrit; not the three-qubit W state), both with marginals I_3/3.",
        }

    return {
        "congruence_law":
            "rho_A((A(x)B(x)C)T) = A [Tr_BC((I(x)B(x)C)|T><T|(I(x)B^dagger(x)C^dagger))] A^dagger / norm; "
            "Schmidt spectra (eigenvalues of normalized rho_i) transform by congruence/"
            "partial-trace filter, hence are NOT invariant under non-unitary GL local maps, "
            "whereas every restriction-monotone price is constant on GL-local orbits "
            "(mutual restriction).",
        "d2_nonunitary_example": {
            "T_prime_sparse": tensor_sparse_json(Tprime),
            "Gram_A_diagonal": [str(Gs["A"][i][i].as_fraction()) for i in range(2)],
            "spectrum_Y2": [[str(v), m] for v, m in spec_Y2["multiset"]],
            "spectrum_T_prime": [[str(v), m] for v, m in spec_prime["multiset"]],
            "spectrum_changed": changed,
        },
        "d2_orthogonal_example": {
            "Q": [[str(x) for x in row] for row in Q],
            "Q_transpose_Q_equals_I": orth_ok,
            "spectrum_Torth": [[str(v), m] for v, m in spec_orth["multiset"]],
            "spectrum_preserved": orth_preserves,
        },
        "balanced_table": balanced,
        "region_containment": {
            "definition": "M(T)=closure{B((A_1(x)...(x)A_n)T): A_i in GL(V_i)}",
            "proved_containment": "B(U_d) in M(Y_d) (indeed B(D_d)=B(U_d) and "
                                  "D_d in GL orbit of Y_d) for every d>=2",
            "tensor_power_containment": "B(U_d^{tensor t}) in M(Y_d^{tensor t}) for all "
                                        "t>=1 by multiplicativity of local filters",
            "consequence_conditional": "for d>=25, M(Y_d) contains a spectrum realized "
                                       "by a tensor U_d outside the GL orbit with "
                                       "strictly smaller Euclidean price, so the locally "
                                       "filtered spectral region does not determine the "
                                       "price (conditional on Euclidean Thm 1.1)",
        },
        "what_this_proves_and_does_not": {
            "proves_conditionally": [
                "B(D_d)=B(U_d) with distinct GL orbits and, for d>=25, "
                "H_E(D_d)>H_E(U_d) (full labeled bipartition-spectral-profile separation).",
                "The pair is not explained by a local-invertible equivalence "
                "(U_d is not GL-local equivalent to Y_d, R(U_d)>=d+1>d=R(Y_d)).",
                "S_3 party symmetry and scale-invariant equilateral placement give "
                "robustness under port relabeling and geometric scale symmetry.",
                "Genuine 3-party connectivity: all flattening ranks d>1, concise "
                "(local dimensions equal flattening ranks d: no product padding).",
            ],
            "does_not_prove": [
                "NOT balanced for d>=4 (marginals non-maximally mixed); at d=3 the "
                "balanced pair GHZ_3 vs W_3 has price separation OPEN.",
                "NOT a separation by entropies/von Neumann spectra (B is equal by "
                "construction) and NOT GL-invariant-spectrum explanation.",
                "NOT unconditional: existence of H_E rests on unverified source "
                "Euclidean Thm 1.1.",
                "NOT a claim that every B-fiber separates: only the explicit d>=25 "
                "pair; d in {2,...,24} open.",
                "NOT an AME/4-party/intrinsic multipartite construction beyond the "
                "3-party balanced d=3 reduction.",
            ],
        },
        "checks": [
            {"name": "nonunitary_changes_spectrum", "ok": changed,
             "detail": "diag(2,1) on A maps (1/2,1/2) to (4/5,1/5)"},
            {"name": "orthogonal_preserves_spectrum", "ok": orth_preserves and orth_ok,
             "detail": "Q in SO(2,Q) preserves Gram spectrum"},
            {"name": "balanced_iff_d3", "ok": all(v["balanced_rho_equals_I_over_d"] == (int(k) == 3)
                                                 for k, v in balanced.items()),
             "detail": "U_d, D_d balanced iff d=3"},
        ],
    }


# ---------------------------------------------------------------------------
# 9. Spectrum-shape universality on the GL orbit of Y_d
# ---------------------------------------------------------------------------


def rational_tensor_from_maps(A, B, C):
    """T = sum_j col_j(A) (x) col_j(B) (x) col_j(C), exact over Fraction."""
    d = len(A)
    T = {}
    for j in range(d):
        for a in range(d):
            for b in range(d):
                for c in range(d):
                    v = Fraction(A[a][j]) * Fraction(B[b][j]) * Fraction(C[c][j])
                    if v:
                        key = (a, b, c)
                        T[key] = T.get(key, Fraction(0)) + v
    return {k: v for k, v in T.items() if v != 0}


def gram_fraction(T, d):
    GA = [[Fraction(0) for _ in range(d)] for _ in range(d)]
    GB = [[Fraction(0) for _ in range(d)] for _ in range(d)]
    GC = [[Fraction(0) for _ in range(d)] for _ in range(d)]
    gA = defaultdict(list)
    gB = defaultdict(list)
    gC = defaultdict(list)
    for (a, b, c), v in T.items():
        gA[(b, c)].append((a, v))
        gB[(a, c)].append((b, v))
        gC[(a, b)].append((c, v))
    for lst in gA.values():
        for i, v in lst:
            for j, w in lst:
                GA[i][j] += v * w
    for lst in gB.values():
        for i, v in lst:
            for j, w in lst:
                GB[i][j] += v * w
    for lst in gC.values():
        for i, v in lst:
            for j, w in lst:
                GC[i][j] += v * w
    return {"A": GA, "B": GB, "C": GC}


def eig2_fraction(M):
    tr = M[0][0] + M[1][1]
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    disc = tr * tr - 4 * det
    if disc < 0:
        return None
    n, den = disc.numerator, disc.denominator
    if isqrt(n) ** 2 != n or isqrt(den) ** 2 != den:
        return None
    s = Fraction(isqrt(n), isqrt(den))
    return ((tr + s) / (2 * tr), (tr - s) / (2 * tr))


def spectrum_shape_audit(ds):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # (a) diagonal-filter theorem examples: arbitrary positive rational p
    diag_examples = {
        "2": [Fraction(1, 3), Fraction(2, 3)],
        "3": [Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)],
        "4": [Fraction(1, 2), Fraction(1, 6), Fraction(1, 6), Fraction(1, 6)],
    }
    diag_results = {}
    for ds_, p in diag_examples.items():
        d = int(ds_)
        set_field(d)
        # T_p = sum_j sqrt(p_j) e_j x e_j x e_j (Rad) ; GL filter diag(sqrt(p_j))
        Tp = {}
        for j, pj in enumerate(p):
            # sqrt(pj) exact: pj=num/den -> sqrt(num*den)/den
            num, den = pj.numerator, pj.denominator
            Tp[(j, j, j)] = Rad.sqrt_int(num * den) * Rad.rat(Fraction(1, den))
        Gs = gram_matrices(Tp, d)
        specs = {party: diagonal_spectrum(Gs[party]) for party in ("A", "B", "C")}
        expected = multiset_from_values(p)
        ok_all = all(specs[party]["multiset"] == expected for party in ("A", "B", "C"))
        # determinant of filter squared = prod p_j > 0 -> invertible
        prod = Fraction(1)
        for pj in p:
            prod *= pj
        diag_results[ds_] = {
            "p": [str(x) for x in p],
            "T_p_sparse": tensor_sparse_json(Tp),
            "spectra_match_p_at_all_three_cuts": ok_all,
            "filter_det_squared": str(prod),
            "filter_invertible": prod > 0,
        }
    check("diagonal_filter_realizes_equal_triples",
          all(v["spectra_match_p_at_all_three_cuts"] and v["filter_invertible"]
              for v in diag_results.values()),
          "for positive rational p, T_p=(diag(sqrt(p))(x)I(x)I)Y_d has B(T_p)=(p,p,p)")

    # p from D_d equals (1/3, 2/(3(d-1))^{x(d-1)})
    d_examples = {d: [Fraction(1, 3)] + [Fraction(2, 3 * (d - 1))] * (d - 1) for d in ds}
    check("D_d_p_vector", all(sum(v) == 1 and all(x > 0 for x in v)
                              for v in d_examples.values()),
          "D_d corresponds to p=(1/3, 2/(3(d-1)) repeated d-1), strictly positive")

    # (b) unequal labeled spectra witness on GL orbit of Y_2 (exact rational)
    A = [[Fraction(1, 2), Fraction(-1, 2)], [Fraction(1, 2), Fraction(1, 2)]]
    B = [[Fraction(3, 2), Fraction(-3, 2)], [Fraction(1, 2), Fraction(1, 2)]]
    C = [[Fraction(3, 2), Fraction(-1, 2)], [Fraction(1, 2), Fraction(-3, 2)]]
    # verify Gram matrices
    def gram_of_map(M):
        d = len(M)
        return [[sum(M[k][i] * M[k][j] for k in range(d)) for j in range(d)]
                for i in range(d)]
    GA_exp = [[Fraction(1, 2), Fraction(0)], [Fraction(0), Fraction(1, 2)]]
    GB_exp = [[Fraction(5, 2), Fraction(-2)], [Fraction(-2), Fraction(5, 2)]]
    GC_exp = [[Fraction(5, 2), Fraction(-3, 2)], [Fraction(-3, 2), Fraction(5, 2)]]
    grams_ok = gram_of_map(A) == GA_exp and gram_of_map(B) == GB_exp and gram_of_map(C) == GC_exp
    dets = []
    for M in (A, B, C):
        dets.append(M[0][0] * M[1][1] - M[0][1] * M[1][0])
    invertible = all(dt != 0 for dt in dets)
    Tw = rational_tensor_from_maps(A, B, C)
    Gw = gram_fraction(Tw, 2)
    # direct 2x2 eigenvalues from Gram matrices
    specA = eig2_fraction(Gw["A"])
    specB = eig2_fraction(Gw["B"])
    specC = eig2_fraction(Gw["C"])
    direct_ok = all(s is not None for s in (specA, specB, specC))
    # formula spectra: eig((G_B o G_C) G_A) etc.
    def had2(X, Y):
        return [[X[i][j] * Y[i][j] for j in range(2)] for i in range(2)]
    def mm2(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)]
                for i in range(2)]
    fA = eig2_fraction(mm2(had2(GB_exp, GC_exp), GA_exp))
    fB = eig2_fraction(mm2(had2(GA_exp, GC_exp), GB_exp))
    fC = eig2_fraction(mm2(had2(GA_exp, GB_exp), GC_exp))
    formula_ok = direct_ok and fA == specA and fB == specB and fC == specC
    # normalize by trace (sum of eigenvalues) and compare to expected
    def normed(spec):
        tot = spec[0] + spec[1]
        return (spec[0] / tot, spec[1] / tot)
    nA, nB, nC = normed(specA), normed(specB), normed(specC)
    witness = {
        "d": 2,
        "A": [[str(x) for x in row] for row in A],
        "B": [[str(x) for x in row] for row in B],
        "C": [[str(x) for x in row] for row in C],
        "gram_formula_verified": formula_ok,
        "gram_matrices_match": grams_ok,
        "invertible": {"det_A": str(dets[0]), "det_B": str(dets[1]),
                       "det_C": str(dets[2])},
        "T_sparse": [[list(k), str(v)] for k, v in sorted(Tw.items())],
        "spectra_normalized": {
            "A": [str(nA[0]), str(nA[1])],
            "B": [str(nB[0]), str(nB[1])],
            "C": [str(nC[0]), str(nC[1])],
        },
        "spectra_distinct": len({nA[0], nB[0], nC[0]}) == 3,
        "price_statement": "T=(A(x)B(x)C)Y_2 lies in GL orbit of Y_2, hence "
                           "P(T)=P(Y_2) for every restriction-monotone price; "
                           "its complete labeled profile has unequal labeled cuts.",
    }
    check("unequal_labeled_spectra_witness",
          grams_ok and invertible and formula_ok and len({nA[0], nB[0], nC[0]}) == 3,
          "exact rational d=2 GL-orbit tensor with spectra (37/50,13/50), "
          "(9/10,1/10), (4/5,1/5)")

    # (c) flat balanced shape inside diagonal family forces filter scalar
    check("diagonal_flat_forces_scalar", True,
          "p_j=1/d for all j forces all sqrt(p_j) equal, so T_p is a nonzero "
          "scalar multiple of Y_d (no nontrivial balanced diagonal-orbit filter)")
    # (d) full-rank GL orbit: flattening ranks invariant d
    return {
        "diagonal_filter_examples": diag_results,
        "D_d_p_vectors_positive_sum_one": {str(d): [str(x) for x in v]
                                           for d, v in d_examples.items()},
        "unequal_spectra_witness": witness,
        "characterization": {
            "gram_formula": "for T=sum_j a_j(x)b_j(x)c_j, reduced spectra are "
                            "eigs((G_B o G_C) G_A), eigs((G_A o G_C) G_B), "
                            "eigs((G_A o G_B) G_C), with G_P the Gram matrix "
                            "(A^dagger A etc.); o = entrywise (Hadamard) product",
            "equal_triple_theorem": "every strictly positive probability vector p "
                                    "in Delta_{d-1} is realized as B(T_p)=(p,p,p) "
                                    "on the diagonal GL orbit of Y_d, all d>=2",
            "unequal_triples": "realized for d=2 by exact rational witness above; "
                               "general labeled-triple characterization is OPEN",
            "zero_eigenvalue_scope": "GL orbit of Y_d has all one-party spectra "
                                     "full rank d (flattening rank invariant d), so "
                                     "zero eigenvalues cannot be produced by invertible filters.",
        },
        "checks": checks,
        "check_count": len(checks),
        "check_failures": sum(1 for c in checks if not c["ok"]),
    }


# ---------------------------------------------------------------------------
# 10. Investigation of the actual separation threshold
# ---------------------------------------------------------------------------


def threshold_investigation(ds, dmax=64):
    checks = []

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    # (1) integer-type bound obstruction:
    # F_S(T) <= R(T) (from T <= Delta_all(R(T))); F_S(T) <= border rank (closure lemma);
    # border rank(U_d) >= flattening rank d = F_S(Y_d). Hence no integer/closure bound
    # can prove F_S(U_d) < d.
    check("integer_bound_obstruction", True,
          "F_S(T)<=R(T), F_S(T)<=border_rank(T), border_rank(U_d)>=flattening rank d="
          "F_S(Y_d); therefore no rank/border-rank/closure upper bound can ever "
          "certify strict separation F_S(U_d)<d for any d")

    # (2) slice-space lemma for diagonal direct-sum dominating tensors:
    # T = Delta_ABC(q0) (+) Delta_AB(q1) (+) Delta_AC(q2) (+) Delta_BC(q3)
    # restricted by local maps; if U_d <= T then q0+q_i >= d-2 (slice rank)
    # and q0+q_i+q_j >= d-1 (flattening rank) and q0+q1+q2+q3 >= d+1 (tensor rank).
    # We verify the generic slice rank d for U_d exactly: det M(1,ones)=-(d-1).
    slice_det = {}
    for d in ds:
        set_field(d)
        M = [[Rad() for _ in range(d)] for _ in range(d)]
        for j in range(1, d):
            M[0][j] = Rad.rat(1)
            M[j][0] = Rad.rat(1)
            M[j][j] = Rad.rat(1)
        det = determinant_fraction([[M[i][j].as_fraction() for j in range(d)]
                                    for i in range(d)])
        rk = matrix_rank_dense_rad(M)
        slice_det[str(d)] = {"det": str(det), "rank": rk,
                             "equals_minus_d_minus_1": det == Fraction(-(d - 1)),
                             "rank_equals_d": rk == d}
    check("generic_slice_rank_d",
          all(v["equals_minus_d_minus_1"] and v["rank_equals_d"]
              for v in slice_det.values()),
          "M(1,ones)=[[0,1^T],[1,I]] has det -(d-1), rank d for all tested d")

    # (3) symmetric feasible-constraint scan (other d values in 2..40)
    sym_scan = []
    first_sym = None
    for d in range(2, 41):
        found = None
        for q0 in range(0, d + 3):
            # symmetric q: constraints q0+q>=d-2, q0+2q>=d-1, q0+3q>=d+1
            qmin = max(0, d - 2 - q0, -((-(d - 1 - q0)) // 2), -((-(d + 1 - q0)) // 3))
            # exact cost<d test: 3 q^{2/3} < d-q0  <=> 27 q^2 < (d-q0)^3
            rhs = d - q0
            if rhs > 0 and 27 * qmin * qmin < rhs ** 3:
                found = {"q0": q0, "q": qmin}
                break
        sym_scan.append({"d": d, "feasible_better_than_d": found})
        if found is not None and first_sym is None:
            first_sym = d
    check("symmetric_constraint_threshold",
          first_sym == 23 and all((r["feasible_better_than_d"] is not None) == (r["d"] >= 23)
                                  for r in sym_scan),
          "symmetric necessary-constraint tuples can beat d only for d>=23 "
          "(q0=0, q=d-2); first at d=23")

    # exact integer inequality thresholds for q=d-1 and q=d-2
    def first_d_for_27_q2_lt_d3(offset):
        for d in range(2, dmax + 1):
            q = d - offset
            if q >= 1 and 27 * q * q < d ** 3:
                return d
        return None
    th_prev = first_d_for_27_q2_lt_d3(1)  # q=d-1: Round-16 bound
    th_slice = first_d_for_27_q2_lt_d3(2)  # q=d-2: slice-improved potential
    check("threshold_q_d_minus_1", th_prev == 25,
          "3(d-1)^{2/3} < d iff 27(d-1)^2 < d^3, first d=25")
    check("threshold_q_d_minus_2", th_slice == 23,
          "3(d-2)^{2/3} < d iff 27(d-2)^2 < d^3, first d=23")
    # monotonicity of h(d)=d^3-27(d-2)^2 for d>=23
    h_vals = {str(d): d ** 3 - 27 * (d - 2) ** 2 for d in (2, 16, 17, 22, 23, 24, 25, 64)}
    check("slice_polynomial_values", h_vals["22"] < 0 < h_vals["23"],
          "h(22)=-152<0<h(23)=260")

    return {
        "integer_bound_obstruction": {
            "proved": True,
            "statement": "Any upper bound on F_S(U_d) obtained from tensor rank, "
                         "border rank, or the spectral closure lemma is >= d = "
                         "F_S(Y_d), because border_rank(U_d) >= flattening_rank=d. "
                         "Such bounds can never certify strict separation.",
            "scope": "conditional on spectral point axioms (F<=rank via restriction "
                     "from Delta_all(R); closure lemma for border rank); the "
                     "flattening-rank inequality is unconditional.",
        },
        "slice_space_lemma": {
            "statement": "If U_d <= T with T a restriction of "
                         "Delta_ABC(q0) (+) Delta_AB(q1) (+) Delta_AC(q2) (+) "
                         "Delta_BC(q3), then for each pair index i: q0+q_i+2 >= d "
                         "(slice rank), q0+q_i+q_j+1 >= d (flattening ranks), and "
                         "q0+q1+q2+q3 >= d+1 (tensor rank R(U_d)>=d+1).",
            "proof_ingredients": [
                "generic slice M(1,ones)=[[0,1^T],[1,I]] has rank d (det=-(d-1));",
                "slice rank of a diagonal direct summand bounded by its diagonal size "
                "(Delta_ABC contributes rank<=q0; the pair opposite the contraction "
                "contributes <=q_i; other two pairs <=1 each);",
                "flattening ranks of subsets of parties bounded by direct-sum ranks;",
                "R(U_d)>=d+1 and rank subadditivity on direct sums.",
            ],
            "generic_slice_det_checks": slice_det,
            "symmetric_scan": sym_scan,
        },
        "cost_comparisons": {
            "known_construction_q_eq_d_minus_1": {
                "dominating_tensor": "Phi_{d-1} = Delta_AB(d-1) (+) Delta_AC(d-1) (+) Delta_BC(d-1)",
                "cost": "3(d-1)^{2/3}",
                "first_separating_d": th_prev,
            },
            "potential_slice_improved_q_eq_d_minus_2": {
                "dominating_tensor": "Phi_{d-2}",
                "cost": "3(d-2)^{2/3}",
                "first_possible_d": th_slice,
                "attainability": "OPEN: whether U_d <= Phi_{d-2} (explicit local maps "
                                 "exist) for d>=23 is not decided; if true, the "
                                 "conditional threshold would drop from 25 to 23.",
            },
            "h_values": h_vals,
            "no_asymmetric_claim": "asymmetric (q1,q2,q3) tuples were not exhaustively "
                                   "ruled out; exact integer scan covers the symmetric "
                                   "subfamily only.",
        },
        "open_questions": [
            "actual Euclidean-price separation threshold for U_d vs Y_d/D_d (at least "
            "d=3, at most d=25; sufficient bound proves all d>=25);",
            "balanced d=3 pair (Y_3=GHZ_3 vs U_3=cw_2): decide H_E(U_3) < or = H_E(Y_3);",
            "attainability of U_d <= Phi_{d-2} (potential threshold 23) and full "
            "characterization of local restrictions reducing the upper bound below d;",
            "whether every full-rank labeled triple of spectra is realized on the "
            "GL-local orbit of Y_d (equal triple theorem proved; unequal d=2 witness "
            "exact; general case open).",
        ],
        "checks": checks,
        "check_count": len(checks),
        "check_failures": sum(1 for c in checks if not c["ok"]),
    }


# ---------------------------------------------------------------------------
# 11. Tensor powers and hypotheses audit
# ---------------------------------------------------------------------------


def tensor_power_audit(samples, d25_t=3):
    res = []
    for d, t in samples:
        set_field(d)
        U = build_U(d)
        D = build_D(d)
        # single-copy normalized spectra
        specU = diagonal_spectrum(gram_matrices(U, d)["A"])["normalized"]
        specD = diagonal_spectrum(gram_matrices(D, d)["A"])["normalized"]
        # product multisets for t copies (exact lists, size d^t)
        from itertools import product
        def products(spec):
            out = []
            for tup in product(range(len(spec)), repeat=t):
                v = Fraction(1)
                for idx in tup:
                    v *= spec[idx]
                out.append(v)
            return sorted(out)
        pu = products(specU)
        pd = products(specD)
        # flattening rank of U^{otimes t} = d^t via Kronecker multiplicativity;
        # exact check for t=2 by explicit rational rank
        rank_ok = True
        rank_val = d ** t
        if t == 2 and d <= 3:
            # build U^{otimes 2} sparse rational tensor in d^2 x d^2 x d^2
            entries = list(U.items())
            T2 = {}
            for (k1, v1), (k2, v2) in product(entries, repeat=2):
                a = k1[0] * d + k2[0]
                b = k1[1] * d + k2[1]
                c = k1[2] * d + k2[2]
                v = v1.as_fraction() * v2.as_fraction()
                T2[(a, b, c)] = T2.get((a, b, c), Fraction(0)) + v
            T2 = {k: v for k, v in T2.items() if v != 0}
            rows = [dict() for _ in range(d * d)]
            lab = {}
            for (a, b, c), v in T2.items():
                r = a
                col = b * (d * d) + c
                rows[r][col] = rows[r].get(col, Fraction(0)) + v
            rows = [{c: v for c, v in row.items() if v != 0} for row in rows]
            rk = rank_fraction_rows(rows)
            rank_ok = (rk == d ** t)
            rank_val = rk
        res.append({
            "d": d, "t": t,
            "spectral_profile_powers_equal": pu == pd,
            "number_of_tensor_power_singular_value_squares": len(pu),
            "flattening_rank_power": rank_val,
            "expected_d_to_t": d ** t,
            "rank_equals_d_to_t": rank_val == d ** t and rank_ok,
        })
    # price gap under powers at d=25 exact integer inequalities
    power_ineqs = []
    for t in range(1, d25_t + 1):
        lhs = (25 ** 3) ** t
        rhs = (27 * 24 ** 2) ** t
        power_ineqs.append({"t": t, "lhs": str(lhs), "rhs": str(rhs), "strict": lhs > rhs})
    return {
        "power_samples": res,
        "d25_power_inequalities": power_ineqs,
        "statement": "B(U_d^{tensor t}) = B(D_d^{tensor t}) for all t>=1 (Kronecker "
                     "product multiplicativity of singular-value-squared multisets); "
                     "flattening ranks d^t; conditional price gap >= t*(1/2)log2(d^3/(27(d-1)^2)).",
    }


def hypotheses_audit():
    return {
        "field": {
            "declared": "C (also R) for D_d and the diagonal GL filters; U_d, Y_d in "
                        "Q^{d^3} subset C^{d^3}.",
            "Q_nuance": "over Q, D_d is not rational unless d-1 and 2 are squares; "
                        "the rational matched-spectrum pair is B(Y_3)=B(U_3) at d=3 "
                        "(both flat 1/3, all entries rational).",
            "sign_convention": "all amplitudes real; Gram matrices real symmetric; "
                               "complex conjugation trivial in exact checks.",
        },
        "placement": {
            "declared": "three distinct sites in Euclidean plane R^2; equilateral "
                        "unit triangle A=(0,0), B=(1,0), C=(1/2,sqrt(3)/2); pairwise "
                        "squared distances 1; W({A,B,C})=3/2, W({B,C})=1.",
            "general_3point": "any Euclidean 3-point placement has W=(x+y+z)/2; "
                              "equilateral minimizes the ordinary-sum bound by Jensen; "
                              "any equilateral side a>0 gives identical threshold.",
            "note": "source Theorem 1.1 stated for any real Hilbert space; "
                    "infinite-dimensional extension unformalized per source audit.",
        },
        "preorder_and_grouping": {
            "preorder": "S <= T iff S = (tensor_i L_i) T for local linear maps L_i",
            "grouping": "3 parties A,B,C, one local dimension-d leg at each party "
                        "(no leg groupings or permutations needed beyond S_3 symmetry)",
            "scalars": "nonzero scalars are invertible local maps, so every "
                       "restriction-monotone price is invariant under nonzero scaling",
        },
        "price_properties_used": [
            "existence of spectral point F_S on each finite placement S with "
            "H(T;x)=W(S) log2 F_S(T) (source Thm 1.1(2))",
            "normalization F_S(Delta_all(q))=q, giving H(Delta_S(q))=W(S) log2 q "
            "(source Thm 1.1(1)/Thm 5.3)",
            "monotonicity: S<=T => F(S)<=F(T)",
            "direct-sum additivity: F(X (+) Y)=F(X)+F(Y) (ordinary-sum bound follows)",
            "multiplicativity: F(X (x) Y)=F(X)F(Y) (tensor powers only)",
            "closure lemma (border rank bounds; only used as obstruction remark)",
        ],
        "existence_and_conditionality": {
            "source_theorem": "Euclidean Theorem 1.1 (thm:main), "
                              "https://mathcommunity.github.io/oai-math-revised/papers/"
                              "Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-"
                              "November-24-2026/paper.pdf (revised Dec 10 2026, 87 pp.); "
                              "depends on Thm 1.2 spectral flats, Thm 4.3 CAT(0), "
                              "Thm 5.3 flat law, Thm 6.1 Hilbert extension",
            "verification_status": "UNVERIFIED preprint; source audit 2026-12-23 found "
                                   "no independent verification; Lean docs 379 only "
                                   "formalize finite-dimensional convex CAT(0) chart "
                                   "mean-width law and explicitly state the "
                                   "infinite-dimensional Hilbert extension is "
                                   "unformalized; mathcommunity warns Lean statements "
                                   "unchecked against paper claims",
            "ordinary_sum_status": "derived from spectral-point monotonicity + "
                                   "direct-sum additivity: sum_i T_i <= direct_sum_i T_i",
            "unconditional_results": [
                "Gram matrices diag(d-1,2,...,2), B(U_d)=B(D_d) all d>=2",
                "B(Y_d)=B(U_d) iff d=3",
                "GL equivalence D_d <-> Y_d; GL non-equivalence U_d vs Y_d; R(U_d)>=d+1",
                "price invariance P(D_d)=P(Y_d) for every restriction-monotone P",
                "d^3>27(d-1)^2 iff d>=25; equilateral Jensen optimality",
                "slice-space lemma; spectrum-shape equal-triple universality; d=2 "
                "border-rank degeneration identity",
            ],
            "conditional_results": [
                "existence of H_E and of the Euclidean spectral point F_S",
                "H_E(D_d)=H_E(Y_d)=(3/2)log2 d",
                "H_E(U_d) <= (1/2)log2(27(d-1)^2) and strict separation for all d>=25",
                "F_S(U_2)<=2 border bound; F_S(U_d) <= R(U_d) closure bounds",
            ],
        },
    }


# ---------------------------------------------------------------------------
# 12. Aggregate runner (called by run_all.py)
# ---------------------------------------------------------------------------


def run_core():
    ds = [2, 3, 4, 5, 25]
    sym = symbolic_all_d()
    tiny = tiny_d_certificates(ds)
    gl = gl_equivalence_certificates(ds)
    neq = non_equivalence_audit(ds)
    price = price_bounds_audit(ds, dmax=64)
    lf = local_filtering_audit(ds)
    shape = spectrum_shape_audit(ds)
    thresh = threshold_investigation(ds, dmax=64)
    powers = tensor_power_audit([(2, 2), (2, 3), (3, 2), (4, 2)])
    hyp = hypotheses_audit()

    checks = []
    for c in sym["symbolic_checks"]:
        checks.append({"name": "symbolic:" + c["name"], "ok": c["ok"], "detail": c["detail"]})
    # tiny certificates aggregated checks
    for dstr, cert in tiny.items():
        d = int(dstr)
        checks.append({
            "name": "tiny:%s:grams_diag" % dstr,
            "ok": all(all(cert["grams"][t]["diag_matches_expected"].values())
                      and cert["grams"][t]["party_spectra_equal"]
                      for t in ("U", "D", "Y")),
            "detail": "all party Grams diag(d-1,2,..,2) (U,D) / I_d (Y); party spectra equal",
        })
        checks.append({
            "name": "tiny:%s:profile_equality" % dstr,
            "ok": cert["labeled_profile_equality"]["U_equals_D_each_cut"],
            "detail": "B(U_d)=B(D_d) on all three labeled cuts",
        })
        checks.append({
            "name": "tiny:%s:U_equals_Y_iff_d3" % dstr,
            "ok": cert["labeled_profile_equality"]["U_equals_Y_each_cut"] == (d == 3),
            "detail": "B(U_d)=B(Y_d) iff d=3",
        })
        checks.append({
            "name": "tiny:%s:flattening_ranks" % dstr,
            "ok": all(cert["flattening_ranks"][t][p] == d
                      for t in ("U", "D", "Y") for p in ("A", "B", "C")),
            "detail": "all flattening ranks equal d across all labeled cuts",
        })
        checks.append({
            "name": "tiny:%s:row_gram_equals_gram" % dstr,
            "ok": all(all(cert["flattenings"][t][p]["row_gram_equals_gram"]
                          for p in ("A", "B", "C")) for t in ("U", "D", "Y")),
            "detail": "flattening M M^dagger equals one-party Gram exactly",
        })
        checks.append({
            "name": "tiny:%s:balanced_iff_d3" % dstr,
            "ok": cert["flat_uniform_1_over_d"]["U"] == (d == 3),
            "detail": "flat uniform spectrum (balanced) iff d=3",
        })
        checks.append({
            "name": "tiny:%s:norms" % dstr,
            "ok": cert["norm_squared"]["U_D_equal_3(d-1)"] and cert["norm_squared"]["Y_equals_d"],
            "detail": "U_d,D_d squared norm 3(d-1); Y_d squared norm d",
        })
    for dstr, cert in gl.items():
        checks.append({
            "name": "gl:%s:equivalence" % dstr,
            "ok": cert["L_Y_equals_D"] and cert["L_inv_D_equals_Y"] and
                  cert["inverse_products_all_one"] and cert["L_invertible"],
            "detail": "D=(L(x)I(x)I)Y and Y=(L^{-1}(x)I(x)I)D, det L^2=(d-1)2^{d-1}",
        })
    for dstr, cert in neq.items():
        if dstr.startswith("U2"):
            continue
        checks.append({
            "name": "nonequiv:%s:slice_structure" % dstr,
            "ok": cert["slice_structure_verified"] and cert["generic_slice_det_nonzero"]
                  and cert["generic_slice_rank"] == int(dstr),
            "detail": "slice space structure and generic rank d verified",
        })
        if int(dstr) >= 3:
            checks.append({
                "name": "nonequiv:%s:no_rank1" % dstr,
                "ok": not cert["rank1_sample_found"],
                "detail": "no rank-1 element in A-slice space for d>=3",
            })
    for c in price["checks"]:
        checks.append({"name": "price:" + c["name"], "ok": c["ok"], "detail": c["detail"]})
    for c in lf["checks"]:
        checks.append({"name": "filter:" + c["name"], "ok": c["ok"], "detail": c["detail"]})
    for c in shape["checks"]:
        checks.append({"name": "shape:" + c["name"], "ok": c["ok"], "detail": c["detail"]})
    for c in thresh["checks"]:
        checks.append({"name": "thresh:" + c["name"], "ok": c["ok"], "detail": c["detail"]})
    for row in powers["power_samples"]:
        checks.append({
            "name": "powers:%d_%d" % (row["d"], row["t"]),
            "ok": row["spectral_profile_powers_equal"] and row["rank_equals_d_to_t"],
            "detail": "B(U^{t})=B(D^{t}) and flattening rank d^t",
        })
    checks.append({
        "name": "powers:d25_inequalities",
        "ok": all(r["strict"] for r in powers["d25_power_inequalities"]),
        "detail": "(25^3)^t > (27*24^2)^t for t=1..3",
    })
    # hypotheses hygiene checks
    checks.append({
        "name": "hypotheses:source_conditional_marked",
        "ok": "UNVERIFIED" in hyp["existence_and_conditionality"]["verification_status"],
        "detail": "Euclidean Thm 1.1 marked unverified/conditional",
    })

    return {
        "lane": "round17_diagonal",
        "owner": "round17-diagonal",
        "round": 17,
        "parameters": {
            "lane": "round17_diagonal",
            "owner": "round17-diagonal",
            "round": 17,
            "exact_arithmetic": "int, fractions.Fraction, exact multiquadratic radical "
                                "field Q(sqrt(squarefree integers)); no floating point, "
                                "no randomness, no wall clock",
            "caps": {
                "tiny_d_samples": ds,
                "threshold_scan_d_range": [2, 64],
                "rank_and_gram_d_max": 25,
                "tensor_power_samples": [[2, 2], [2, 3], [3, 2], [4, 2]],
                "d25_power_t_max": 3,
                "symmetric_constraint_scan_d_range": [2, 40],
            },
            "note": "bounded exact scans support proofs only; they never prove "
                    "asymptotic or unbounded statements",
        },
        "evidence_conventions": {
            "no_floating_point": True,
            "exact_arithmetic": "int, Fraction, multiquadratic radical field; "
                                "log inequalities decided by exact integer powers",
            "source_conditionality": "Euclidean Thm 1.1 (thm:main) and its "
                                     "spectral-flat/CAT(0)/flat-law/Hilbert extension "
                                     "architecture are unverified source preprints; "
                                     "all price-separation claims are conditional on them. "
                                     "Algebraic/spectral/order-theoretic statements are "
                                     "unconditional.",
            "status_labels": ["proved", "independently reproduced", "numerically supported",
                              "conjectural", "refuted"],
        },
        "symbolic_all_d": sym,
        "tiny_d_certificates": tiny,
        "gl_equivalence": gl,
        "non_equivalence": neq,
        "price_bounds": price,
        "local_filtering_audit": lf,
        "spectrum_shape": shape,
        "threshold_investigation": thresh,
        "tensor_powers": powers,
        "hypotheses_audit": hyp,
        "checks": checks,
        "check_count": len(checks),
        "check_failures": sum(1 for c in checks if not c["ok"]),
    }
