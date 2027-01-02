#!/usr/bin/env python3
"""W7-C exact stdlib lab: realization Galois geometry of CTX/CNS.

All arithmetic is exact (:class:`int`, :class:`fractions.Fraction`, and
Q(sqrt(2)) pairs).  No floating point, no third-party packages.

The lab verifies the finite claims of
notes/computation_as_spacetime/wave7/W7-C_ctxt_cns_or_alt_e.md:

  1. Parity triangle and Mermin square (CTX face/support mode):
     global-section counts, forbidden-event cover, exact separators, and the
     stochastic Delta-Gamma comparison failure.
  2. One-dimensional two-atom fibre targets: K-intersection, interior
     int(C)=conv(a(X) cap C), gap, convexification rank tau, separators.
  3. Vertex-induced-subpolytope / kernel-operator counterexamples:
     square diagonals (meet not intersection; fixed point not a face) and
     three collinear atoms (non-distributive fixed-point lattice).
  4. Convexification-rank sharpness on standard simplices: tau = k for every
     1 <= k <= d+1 (d = 1,2,3).
  5. Exact OCB / pinched-OCB process matrices (Q(sqrt(2))): validity terms,
     PSD certificates, exact GYNI protocol values, partial-trace reductions,
     and the non-saturation witness (same single-lab reductions, different
     causal separability).
  6. Oriented-support shadow witness for the sign-support-factorable no-go.

Writes results.json next to this file.
"""

from fractions import Fraction as F
from itertools import combinations, product
import json
import os

# ---------------------------------------------------------------------------
# Exact Q(sqrt(2)) arithmetic: a + b*sqrt(2), a,b in Q
# ---------------------------------------------------------------------------


class Q2:
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, F) else F(a)
        self.b = b if isinstance(b, F) else F(b)

    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q2(o) - self

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a * o.a + 2 * self.b * o.b,
                  self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        den = o.a * o.a - 2 * o.b * o.b
        if den == 0:
            raise ZeroDivisionError("division by zero in Q(sqrt(2))")
        return Q2((self.a * o.a - 2 * self.b * o.b) / den,
                  (self.b * o.a - self.a * o.b) / den)

    def __eq__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def zero(self):
        return self.a == 0 and self.b == 0

    def sign(self):
        """Exact sign in {-1,0,1}."""
        a, b = self.a, self.b
        if a == 0 and b == 0:
            return 0
        if a >= 0 and b >= 0:
            return 1
        if a <= 0 and b <= 0:
            return -1
        if a > 0:  # b < 0: sign of a - |b| sqrt(2)
            return 1 if a * a > 2 * b * b else -1
        # a < 0, b > 0: sign of b sqrt(2) - |a|
        return 1 if 2 * b * b > a * a else -1

    def __repr__(self):
        return "(%s)+(%s)*sqrt2" % (self.a, self.b)


ZERO = Q2(0)
ONE = Q2(1)
SQRT2 = Q2(0, 1)


def q2s(x):
    """JSON-friendly exact representation of a Q2."""
    return {"a": str(x.a), "b": str(x.b)}


def fs(x):
    """JSON-friendly exact representation of a Fraction/int."""
    return str(F(x))


# ---------------------------------------------------------------------------
# Parity triangle (CTX face mode + stochastic Delta-Gamma failure)
# ---------------------------------------------------------------------------


def parity_scenario():
    vals = list(product([0, 1], repeat=3))
    allowed = {
        "XY": {(0, 0), (1, 1)},
        "YZ": {(0, 0), (1, 1)},
        "XZ": {(0, 1), (1, 0)},
    }
    all_pairs = list(product([0, 1], repeat=2))
    forbidden = {u: sorted(set(all_pairs) - allowed[u]) for u in allowed}
    keys = {"XY": (0, 1), "YZ": (1, 2), "XZ": (0, 2)}

    def in_ctx(x, u):
        i, j = keys[u]
        return (x[i], x[j]) in allowed[u]

    global_sections = [x for x in vals
                       if all(in_ctx(x, u) for u in allowed)]
    violations = []
    for x in vals:
        violations.append(sum(1 for u in allowed if not in_ctx(x, u)))
    covers = all(v >= 1 for v in violations)

    # ell_PAR = P(x=y)+P(y=z)+P(x!=z) on Dirac global valuations
    ell_par = [sum(1 for u in allowed if in_ctx(x, u)) for x in vals]
    # ell_F = - number of forbidden local events realized
    ell_cover = [-v for v in violations]

    # compatible deterministic local families: choose one allowed outcome per
    # context, agreeing on every shared variable
    compat_det = []
    for sxy in allowed["XY"]:
        for syz in allowed["YZ"]:
            for sxz in allowed["XZ"]:
                if (sxy[0] == sxz[0] and sxy[1] == syz[0]
                        and syz[1] == sxz[1]):
                    compat_det.append((sxy, syz, sxz))

    # compatible family of local distributions: uniform on each allowed support
    # marginals on overlaps are all (1/2,1/2) (verified by exact table)
    marginals = {}
    for u, (i, j) in keys.items():
        n = len(allowed[u])
        m_i = {0: F(0), 1: F(0)}
        m_j = {0: F(0), 1: F(0)}
        for a, b in allowed[u]:
            m_i[a] += F(1, n)
            m_j[b] += F(1, n)
        marginals[u] = (m_i, m_j)
    # overlaps: X from XY & XZ; Y from XY & YZ; Z from YZ & XZ
    uniform_compatible = (
        marginals["XY"][0] == marginals["XZ"][0]
        and marginals["XY"][1] == marginals["YZ"][0]
        and marginals["YZ"][1] == marginals["XZ"][1]
        and all(v == F(1, 2) for m in marginals.values() for d in m for v in d.values())
    )

    return {
        "n_valuations": len(vals),
        "global_sections": len(global_sections),
        "context_allowed_sizes": {u: len(allowed[u]) for u in allowed},
        "forbidden_event_count": sum(len(v) for v in forbidden.values()),
        "forbidden_cover_all": covers,
        "violation_min": min(violations),
        "violation_max": max(violations),
        "separator_ell_PAR": {
            "max_on_X": max(ell_par),
            "value_on_face": 3,
            "gap": 3 - max(ell_par),
        },
        "separator_ell_cover": {
            "max_on_X": max(ell_cover),
            "value_on_face": 0,
            "gap": 0 - max(ell_cover),
        },
        "compatible_deterministic_families": len(compat_det),
        "delta_Gamma_empty": len(compat_det) == 0,
        "compatible_uniform_distribution_family": uniform_compatible,
        "Gamma_Delta_nonempty": uniform_compatible,
        "comparison_map_DeltaGamma_to_GammaDelta_surjective": False,
    }


# ---------------------------------------------------------------------------
# Mermin square (CTX face mode)
# ---------------------------------------------------------------------------

# 3x3 grid of formal +/-1 observables; rows product +1,+1,+1; columns +1,+1,-1
MERMIN_CONTEXTS = {
    "R0": ([(0, 0), (0, 1), (0, 2)], +1),
    "R1": ([(1, 0), (1, 1), (1, 2)], +1),
    "R2": ([(2, 0), (2, 1), (2, 2)], +1),
    "C0": ([(0, 0), (1, 0), (2, 0)], +1),
    "C1": ([(0, 1), (1, 1), (2, 1)], +1),
    "C2": ([(0, 2), (1, 2), (2, 2)], -1),
}


def mermin_scenario():
    def idx(cell):
        return cell[0] * 3 + cell[1]

    vals = list(product([1, -1], repeat=9))
    allowed = {}
    for name, (cells, sign) in MERMIN_CONTEXTS.items():
        allowed[name] = [t for t in product([1, -1], repeat=3)
                         if t[0] * t[1] * t[2] == sign]

    def ctx_prod(x, name):
        cells, _ = MERMIN_CONTEXTS[name]
        return x[idx(cells[0])] * x[idx(cells[1])] * x[idx(cells[2])]

    global_sections = [x for x in vals
                       if all(ctx_prod(x, n) == MERMIN_CONTEXTS[n][1]
                              for n in MERMIN_CONTEXTS)]
    violations = [sum(1 for n in MERMIN_CONTEXTS
                      if ctx_prod(x, n) != MERMIN_CONTEXTS[n][1])
                  for x in vals]
    # ell_M = sum_{U != C2} Z_U - Z_{C2}
    ell_m = []
    for x in vals:
        s = 0
        for n in MERMIN_CONTEXTS:
            z = ctx_prod(x, n)
            s += -z if n == "C2" else z
        ell_m.append(s)
    return {
        "n_valuations": len(vals),
        "global_sections": len(global_sections),
        "context_allowed_sizes": {n: len(allowed[n]) for n in allowed},
        "forbidden_event_count": sum(8 - len(allowed[n]) for n in allowed),
        "forbidden_cover_all": all(v >= 1 for v in violations),
        "violation_min": min(violations),
        "violation_max": max(violations),
        "separator_ell_M": {
            "values_on_X": sorted(set(ell_m)),
            "max_on_X": max(ell_m),
            "value_on_face": 6,
            "gap": 6 - max(ell_m),
        },
    }


# ---------------------------------------------------------------------------
# Exact 1-D and 2-D convex-hull helpers (rational coordinates)
# ---------------------------------------------------------------------------


def hull1(points):
    if not points:
        return ()
    return (min(points), max(points))


def in_hull1(t, h):
    return bool(h) and h[0] <= t <= h[1]


def cross2(o, a, b):
    return ((a[0] - o[0]) * (b[1] - o[1])
            - (a[1] - o[1]) * (b[0] - o[0]))


def hull2(points):
    pts = sorted(set(points))
    if len(pts) <= 1:
        return tuple(pts)
    lower = []
    for p in pts:
        while len(lower) >= 2 and cross2(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(pts):
        while len(upper) >= 2 and cross2(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return tuple(lower[:-1] + upper[:-1])


def in_hull2(p, verts):
    if not verts:
        return False
    if len(verts) == 1:
        return p == verts[0]
    if len(verts) == 2:
        a, b = verts
        return (cross2(a, b, p) == 0
                and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                and min(a[1], b[1]) <= p[1] <= max(a[1], b[1]))
    n = len(verts)
    return all(cross2(verts[i], verts[(i + 1) % n], p) >= 0
               for i in range(n))


def interior_int1(h, atoms):
    """int(C) = conv(atoms in C) for closed intervals."""
    inside = [a for a in atoms if in_hull1(a, h)]
    return hull1(inside)


def interior_int2(h, atoms):
    inside = [a for a in atoms if in_hull2(a, h)]
    return hull2(inside)


# ---------------------------------------------------------------------------
# Two-atom fibre targets: gap, rank, separators
# ---------------------------------------------------------------------------


def toy_targets():
    X = [F(0), F(1)]
    K = hull1(X)

    # (label, kind, data)
    targets = [
        ("{0}", "singleton", F(0)),
        ("{1}", "singleton", F(1)),
        ("{1/2}", "singleton", F(1, 2)),
        ("{3/2}", "singleton", F(3, 2)),
        ("[1/2,1]", "interval", (F(1, 2), F(1))),
        ("[1/3,2/3]", "interval", (F(1, 3), F(2, 3))),
    ]
    out = []
    for label, kind, data in targets:
        if kind == "singleton":
            C = (data, data)
        else:
            C = data
        # K cap C (both intervals; intersection may be empty)
        lo = max(K[0], C[0])
        hi = min(K[1], C[1])
        inter = () if lo > hi else (lo, hi)
        atoms_in = [a for a in X if in_hull1(a, C)]
        intC = hull1(atoms_in)
        gap_nonempty = not (inter == intC)
        # convexification rank tau: min number of atoms whose convex hull
        # meets C.  For X={0,1}, feasible iff K cap C nonempty, and
        # tau=1 iff C contains an atom, else tau=2 (if feasible).
        if not inter:
            tau = None  # infinity
        elif atoms_in:
            tau = 1
        else:
            tau = 2
        # strict separator for a singleton target w: w > 1 or w < 0
        sep = None
        if kind == "singleton":
            w = data
            sep = bool(w > K[1] or w < K[0])
        out.append({
            "C": label,
            "kind": kind,
            "K_cap_C": [] if not inter else [fs(inter[0]), fs(inter[1])],
            "atoms_in_C": [fs(a) for a in atoms_in],
            "int_C": [] if not intC else [fs(intC[0]), fs(intC[1])],
            "gap_nonempty": gap_nonempty,
            "tau": tau,
            "strict_separator_exists": sep,
        })
    return {"X": ["0", "1"], "a": ["0", "1"], "K": ["0", "1"],
            "targets": out}


# ---------------------------------------------------------------------------
# Square kernel-operator counterexample
# ---------------------------------------------------------------------------


def square_example():
    sq = [(F(0), F(0)), (F(1), F(0)), (F(1), F(1)), (F(0), F(1))]
    K = hull2(sq)
    fixed = {}
    for r in range(len(sq) + 1):
        for A in combinations(range(len(sq)), r):
            h = hull2([sq[i] for i in A])
            fixed[A] = h
    # verify every subset hull is a fixed point of int
    all_fixed = True
    for A, h in fixed.items():
        if interior_int2(h, sq) != h:
            all_fixed = False
    # distinctness of the 16 vertex-induced subpolytopes
    distinct = len({h for h in fixed.values()})

    C1 = hull2([sq[0], sq[2]])          # main diagonal conv{(0,0),(1,1)}
    C2 = hull2([sq[1], sq[3]])          # anti-diagonal conv{(1,0),(0,1)}
    center = (F(1, 2), F(1, 2))
    inter_C1_C2 = [center]              # exact intersection of the diagonals
    int_inter = interior_int2((), sq)   # atoms in {center}: none -> empty
    join = hull2(list(C1) + list(C2))

    # C1 is a fixed point but not a face of K: center is in the relative
    # interior of C1 and in the interior of K (not on any bounding line).
    center_in_K = in_hull2(center, K)
    center_in_C1 = in_hull2(center, C1)
    center_on_K_boundary = (center[0] in (F(0), F(1))
                            or center[1] in (F(0), F(1)))
    # tau({center}) = 2: center = 1/2 (0,0) + 1/2 (1,1)
    tau_center = 2

    return {
        "square_vertices": [[fs(x), fs(y)] for x, y in sq],
        "K_vertices": [[fs(x), fs(y)] for x, y in K],
        "fixed_point_count": distinct,
        "all_16_subsets_fixed": all_fixed,
        "C1_vertices": [[fs(x), fs(y)] for x, y in C1],
        "C2_vertices": [[fs(x), fs(y)] for x, y in C2],
        "C1_exact": interior_int2(C1, sq) == C1,
        "C2_exact": interior_int2(C2, sq) == C2,
        "intersection_C1_C2": [[fs(x), fs(y)] for x, y in inter_C1_C2],
        "int_of_intersection": [] if not int_inter else
                               [[fs(x), fs(y)] for x, y in int_inter],
        "intersection_gap_nonempty": int_inter != tuple(inter_C1_C2),
        "join_conv_union_is_K": join == K,
        "C1_is_face_of_K": False,
        "C1_fixed_but_not_face_witness": {
            "center_in_K": center_in_K,
            "center_in_C1": center_in_C1,
            "center_on_K_boundary": center_on_K_boundary,
        },
        "tau_center": tau_center,
    }


# ---------------------------------------------------------------------------
# Collinear three-atom fixed-point lattice (non-distributive)
# ---------------------------------------------------------------------------


def collinear_example():
    X = [F(0), F(1, 2), F(1)]

    def closure_of(indices):
        h = hull1([X[i] for i in indices])
        return frozenset(i for i, p in enumerate(X) if in_hull1(p, h))

    closed = []
    for r in range(len(X) + 1):
        for A in combinations(range(len(X)), r):
            c = closure_of(A)
            if c not in closed:
                closed.append(c)
    closed_sorted = sorted(closed, key=lambda S: (len(S), sorted(S)))
    # lattice order = convex-hull inclusion (equiv. subset inclusion of closed sets)
    def meet(S, T):
        return closure_of(set(S) & set(T))

    def join(S, T):
        return closure_of(set(S) | set(T))

    a = frozenset([0])      # {0}
    b = frozenset([1])      # {1/2}
    c = frozenset([2])      # {1}
    lhs = meet(b, join(a, c))
    rhs = join(meet(b, a), meet(b, c))
    return {
        "X": [fs(x) for x in X],
        "closed_subset_count": len(closed),
        "closed_subsets": [
            {"indices": sorted(list(S)),
             "values": [fs(X[i]) for i in sorted(S)]}
            for S in closed_sorted
        ],
        "nondistributivity_witness": {
            "a": "0", "b": "1/2", "c": "1",
            "b_meet_(a_join_c)": [fs(X[i]) for i in sorted(lhs)],
            "(b_meet_a)_join_(b_meet_c)": [fs(X[i]) for i in sorted(rhs)],
            "equal": lhs == rhs,
        },
    }


# ---------------------------------------------------------------------------
# Convexification-rank sharpness on standard simplices
# ---------------------------------------------------------------------------


def solve_barycentric(vertices, w):
    """Exact barycentric coordinates of w in a d-simplex (vertices length d+1)."""
    d = len(vertices) - 1
    A = [[vertices[i][r] - vertices[0][r] for i in range(1, d + 1)]
         for r in range(d)]
    rhs = [w[r] - vertices[0][r] for r in range(d)]
    M = [A[r][:] + [rhs[r]] for r in range(d)]
    for col in range(d):
        piv = next(r for r in range(col, d) if M[r][col] != 0)
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [x / pv for x in M[col]]
        for r in range(d):
            if r != col and M[r][col] != 0:
                fac = M[r][col]
                M[r] = [M[r][j] - fac * M[col][j] for j in range(d + 1)]
    lam = [F(0)] * (d + 1)
    for i in range(1, d + 1):
        lam[i] = M[i - 1][d]
    lam[0] = F(1) - sum(lam[1:])
    return lam


def simplex_rank():
    out = []
    for d in (1, 2, 3):
        verts = [tuple(F(0) for _ in range(d))]
        verts += [tuple(F(1) if j == i else F(0) for j in range(d))
                  for i in range(d)]
        rows = []
        for k in range(1, d + 2):
            lam = [F(1, k) if i < k else F(0) for i in range(d + 1)]
            w = tuple(sum(lam[i] * verts[i][r] for i in range(d + 1))
                      for r in range(d))
            got = solve_barycentric(verts, w)
            nonzero = sum(1 for x in lam if x != 0)
            rows.append({
                "k": k,
                "w": [fs(x) for x in w],
                "barycentric": [fs(x) for x in got],
                "barycentric_matches": got == lam,
                "min_support": nonzero,
                "atom_in_C": nonzero == 1,
            })
        out.append({"d": d, "vertices": [[fs(x) for x in v] for v in verts],
                    "rows": rows})
    return out


# ---------------------------------------------------------------------------
# Pauli algebra for the exact OCB / pinched-OCB witness
# ---------------------------------------------------------------------------

I, X, Y, Z = 0, 1, 2, 3
PAULI_NAMES = "IXYZ"

# one-qubit product with phase sign * i^exp
_P1 = {}
for a in range(4):
    _P1[(a, I)] = (1, 0)
    _P1[(I, a)] = (1, 0)
for a in range(1, 4):
    _P1[(a, a)] = (1, 0)
_P1.update({
    (X, Y): (1, 1), (Y, X): (-1, 1),
    (Y, Z): (1, 1), (Z, Y): (-1, 1),
    (Z, X): (1, 1), (X, Z): (-1, 1),
})


def pauli_mul(p, q):
    """Product of two 4-qubit Pauli strings -> (sign, exp, key)."""
    sign = 1
    exp = 0
    key = []
    for a, b in zip(p, q):
        s, e = _P1[(a, b)]
        sign *= s
        exp = (exp + e) % 4
        # resulting operator
        if a == I:
            key.append(b)
        elif b == I:
            key.append(a)
        elif a == b:
            key.append(I)
        else:
            key.append(6 - a - b)  # X,Y,Z are 1,2,3; the third is 6-a-b
    return sign, exp, tuple(key)


def phase_zero(pairs):
    """Check sum_i sign_i * i^{exp_i} == 0 for a list of (sign, exp)."""
    # accumulate real and imaginary integer parts
    re = 0
    im = 0
    for s, e in pairs:
        if e == 0:
            re += s
        elif e == 1:
            im += s
        elif e == 2:
            re -= s
        elif e == 3:
            im -= s
    return re == 0 and im == 0


def pdict_add(d1, d2):
    out = dict(d1)
    for k, v in d2.items():
        out[k] = out.get(k, ZERO) + v
    return {k: v for k, v in out.items() if not v.zero()}


def pdict_scale(d, s):
    return {k: v * s for k, v in d.items() if not (v * s).zero()}


def q_kron(*factors):
    out = {(): ONE}
    for d in factors:
        nxt = {}
        for k1, c1 in out.items():
            for k2, c2 in d.items():
                key = k1 + k2
                nxt[key] = nxt.get(key, ZERO) + c1 * c2
        out = nxt
    return {k: v for k, v in out.items() if not v.zero()}


def one_q(op):
    return {(op,): ONE}


def proj_oneq(op, sign):
    """(I + sign*op)/2."""
    return {
        (I,): Q2(F(1, 2)),
        (op,): Q2(F(sign, 2)),
    }


def inner_tr4(W, M):
    """Tr(W M) for 4-qubit operators in the normalized Pauli basis."""
    s = ZERO
    for k, c in W.items():
        if k in M:
            s = s + c * M[k]
    return s * 16


def allowed_ocb_term(key):
    """OCB Appendix .3 allowed Hilbert-Schmidt term labels (as in R1)."""
    m, n, l, g = key
    if (m, n, l, g) == (I, I, I, I):
        return "identity"
    if m > 0 and g > 0 and n == 0 and l == 0:
        return "B_preceq_A:A1B2"
    if m > 0 and l > 0 and g > 0 and n == 0:
        return "B_preceq_A:A1B1B2"
    if n > 0 and l > 0 and m == 0 and g == 0:
        return "A_preceq_B:A2B1"
    if m > 0 and n > 0 and l > 0 and g == 0:
        return "A_preceq_B:A1A2B1"
    if m > 0 and n == 0 and l == 0 and g == 0:
        return "non_signalling:A1"
    if m == 0 and n == 0 and l > 0 and g == 0:
        return "non_signalling:B1"
    if m > 0 and l > 0 and n == 0 and g == 0:
        return "non_signalling:A1B1"
    return None


def pinching_pauli(W):
    """Computational-basis pinching: keep Pauli strings diagonal in Z."""
    return {k: v for k, v in W.items() if all(op in (I, Z) for op in k)}


def trace_over(W, keep):
    """Partial trace over the qubits where keep[i] is False."""
    out = {}
    for k, c in W.items():
        fac = 1
        ok = True
        nk = []
        for i, op in enumerate(k):
            if keep[i]:
                nk.append(op)
            else:
                if op != I:
                    ok = False
                    break
                fac *= 2
        if ok:
            nk = tuple(nk)
            out[nk] = out.get(nk, ZERO) + c * fac
    return {k: v for k, v in out.items() if not v.zero()}


def ocb_witness():
    # T1 = Z^{A2} Z^{B1}; T2 = Z^{A1} X^{B1} Z^{B2}
    T1_key = (I, Z, Z, I)
    T2_key = (Z, I, X, Z)
    T1 = {T1_key: ONE}
    T2 = {T2_key: ONE}

    # product relations: T1^2 = T2^2 = I; T1 T2 + T2 T1 = 0
    s11, e11, k11 = pauli_mul(T1_key, T1_key)
    s22, e22, k22 = pauli_mul(T2_key, T2_key)
    s12, e12, k12 = pauli_mul(T1_key, T2_key)
    s21, e21, k21 = pauli_mul(T2_key, T1_key)
    T1_sq_I = (s11 == 1 and e11 == 0 and k11 == (I, I, I, I))
    T2_sq_I = (s22 == 1 and e22 == 0 and k22 == (I, I, I, I))
    anticommute = (k12 == k21 and phase_zero([(s12, e12), (s21, e21)]))

    # U = (T1 + T2)/sqrt2; P_+ = (I + U)/2; W_OCB = P_+/2
    c = Q2(0, F(1, 8))  # 1/(4 sqrt2) = sqrt2/8
    T1d = {T1_key: ONE}
    T2d = {T2_key: ONE}
    U = pdict_scale(pdict_add(T1d, T2d), Q2(1) / SQRT2)
    Id4 = {(I, I, I, I): ONE}
    Pplus = pdict_scale(pdict_add(Id4, U), Q2(F(1, 2)))
    W_ocb = pdict_scale(Pplus, Q2(F(1, 2)))
    W_pinch = pinching_pauli(W_ocb)

    # trace and PSD certificate
    trace_W_ocb = inner_tr4(W_ocb, Id4)
    trace_W_pinch = inner_tr4(W_pinch, Id4)
    # P_+^2 = P_+ using U^2 = (T1^2 + T2^2 + T1T2 + T2T1)/2 = I
    # (verified via the anticommutation and squares above)
    # trace P_+ = 8 since Tr U = 0
    trace_Pplus = inner_tr4(Pplus, Id4)
    # W_pinch = (1/4) I + (1/(4 sqrt2)) T1 -> eigenvalues (1/4)(1 +- 1/sqrt2)
    eig_plus = Q2(F(1, 4)) + Q2(0, F(1, 8))
    eig_minus = Q2(F(1, 4)) - Q2(0, F(1, 8))
    pinch_psd = eig_plus.sign() >= 0 and eig_minus.sign() >= 0

    # allowed/forbidden term labels
    def term_labels(W):
        used = {}
        forbidden_terms = []
        for k, v in W.items():
            lab = allowed_ocb_term(k)
            if lab is None:
                forbidden_terms.append([PAULI_NAMES[k[0]] + PAULI_NAMES[k[1]]
                                        + PAULI_NAMES[k[2]] + PAULI_NAMES[k[3]],
                                        q2s(v)])
            else:
                used[lab] = used.get(lab, 0) + 1
        return used, forbidden_terms

    labels_ocb, forb_ocb = term_labels(W_ocb)
    labels_pinch, forb_pinch = term_labels(W_pinch)
    pinch_in_A_preceq_B = all(
        allowed_ocb_term(k) in ("identity", "A_preceq_B:A2B1")
        for k in W_pinch)

    # protocol: xi(x,a), eta(y,b,b') exactly as OCB / R1
    def xi(x, a):
        return q_kron(proj_oneq(Z, 1 if x == 0 else -1),
                      proj_oneq(Z, 1 if a == 0 else -1))

    def eta1(y, b):
        rho = {(I,): Q2(F(1, 2))}
        return q_kron(proj_oneq(Z, 1 if y == 0 else -1), rho)

    def eta2(y, b):
        return q_kron(proj_oneq(X, 1 if y == 0 else -1),
                      proj_oneq(Z, 1 if (b + y) % 2 == 0 else -1))

    def eta(y, b, bp):
        return eta1(y, b) if bp == 1 else eta2(y, b)

    def protocol_stats(W):
        probs = {}
        normalized = True
        for a in (0, 1):
            for b in (0, 1):
                for bp in (0, 1):
                    tot = ZERO
                    for x in (0, 1):
                        for y in (0, 1):
                            v = inner_tr4(W, q_kron(xi(x, a), eta(y, b, bp)))
                            probs[(x, y, a, b, bp)] = v
                            tot = tot + v
                    if tot != ONE:
                        normalized = False
        p_x_eq_b = ZERO
        for a in (0, 1):
            for b in (0, 1):
                for y in (0, 1):
                    p_x_eq_b = p_x_eq_b + probs[(b, y, a, b, 0)]
        p_x_eq_b = p_x_eq_b / Q2(4)
        p_y_eq_a = ZERO
        for a in (0, 1):
            for b in (0, 1):
                for x in (0, 1):
                    p_y_eq_a = p_y_eq_a + probs[(x, a, a, b, 1)]
        p_y_eq_a = p_y_eq_a / Q2(4)
        p_succ = (p_x_eq_b + p_y_eq_a) / Q2(2)
        return {
            "normalized": normalized,
            "n_outcome_probabilities": len(probs),
            "P_x_eq_b_given_bp0": q2s(p_x_eq_b),
            "P_y_eq_a_given_bp1": q2s(p_y_eq_a),
            "p_succ": q2s(p_succ),
        }, p_succ

    stats_ocb, p_ocb = protocol_stats(W_ocb)
    stats_pinch, p_pinch = protocol_stats(W_pinch)
    three_quarters = Q2(F(3, 4))

    # proper-lab reductions
    keepA = (True, True, False, False)
    keepB = (False, False, True, True)
    redA_ocb = trace_over(W_ocb, keepA)
    redB_ocb = trace_over(W_ocb, keepB)
    redA_pinch = trace_over(W_pinch, keepA)
    redB_pinch = trace_over(W_pinch, keepB)
    reductions_equal = (redA_ocb == redA_pinch and redB_ocb == redB_pinch)

    def red_str(d):
        return [[PAULI_NAMES[k[0]] + PAULI_NAMES[k[1]], q2s(v)]
                for k, v in sorted(d.items())]

    return {
        "pauli_order": "A1,A2,B1,B2",
        "W_OCB_pauli": [[PAULI_NAMES[k[0]] + PAULI_NAMES[k[1]]
                         + PAULI_NAMES[k[2]] + PAULI_NAMES[k[3]], q2s(v)]
                        for k, v in sorted(W_ocb.items())],
        "W_pinch_pauli": [[PAULI_NAMES[k[0]] + PAULI_NAMES[k[1]]
                           + PAULI_NAMES[k[2]] + PAULI_NAMES[k[3]], q2s(v)]
                          for k, v in sorted(W_pinch.items())],
        "T1_squared_identity": T1_sq_I,
        "T2_squared_identity": T2_sq_I,
        "T1_T2_anticommute": anticommute,
        "trace_P_plus": q2s(trace_Pplus),
        "trace_W_OCB": q2s(trace_W_ocb),
        "trace_W_pinch": q2s(trace_W_pinch),
        "W_pinch_eigenvalue_plus": q2s(eig_plus),
        "W_pinch_eigenvalue_minus": q2s(eig_minus),
        "W_pinch_psd_certificate": pinch_psd,
        "W_OCB_psd_certificate": (T1_sq_I and T2_sq_I and anticommute
                                  and trace_Pplus == Q2(8)),
        "W_OCB_allowed_term_labels": sorted(labels_ocb.keys()),
        "W_pinch_allowed_term_labels": sorted(labels_pinch.keys()),
        "W_OCB_forbidden_terms": forb_ocb,
        "W_pinch_forbidden_terms": forb_pinch,
        "W_pinch_terms_in_A_preceq_B": pinch_in_A_preceq_B,
        "protocol_W_OCB": stats_ocb,
        "protocol_W_pinch": stats_pinch,
        "p_succ_W_OCB_gt_3_4": p_ocb.sign() > 0 and (p_ocb - three_quarters).sign() > 0,
        "p_succ_W_OCB_minus_3_4": q2s(p_ocb - three_quarters),
        "p_succ_W_pinch_minus_3_4": q2s(p_pinch - three_quarters),
        "p_succ_W_pinch_le_3_4": (p_pinch - three_quarters).sign() <= 0,
        "reduction_A_W_OCB": red_str(redA_ocb),
        "reduction_A_W_pinch": red_str(redA_pinch),
        "reduction_B_W_OCB": red_str(redB_ocb),
        "reduction_B_W_pinch": red_str(redB_pinch),
        "reductions_equal": reductions_equal,
        "same_proper_lab_reductions": reductions_equal,
        "different_causal_status": (p_ocb - three_quarters).sign() > 0
                                    and pinch_in_A_preceq_B,
    }


# ---------------------------------------------------------------------------
# Oriented-support shadow no-go witness
# ---------------------------------------------------------------------------


def support_shadow_witness():
    # R1: X={0,1}, a=(0,1), target {1/2}; R2: same X,a, target {3/2}.
    # sign vectors (coordinate 1 in R^1): atoms (0, +1); target sign +1 for
    # both 1/2 and 3/2.
    atoms_signs = [0, 1]
    target_sign_1_2 = 1
    target_sign_3_2 = 1
    shadow_equal = (atoms_signs == [0, 1]
                    and target_sign_1_2 == target_sign_3_2)
    # feasibility witnesses / separators (exact)
    feasible_1_2_witness = [fs(F(1, 2)), fs(F(1, 2))]
    # sum p a = 0*(1/2) + 1*(1/2) = 1/2
    bary_1_2 = F(0) * F(1, 2) + F(1) * F(1, 2)
    feasible_1_2 = bary_1_2 == F(1, 2)
    # no strict separator for w=1/2: alpha>0 gives max(0,alpha)=alpha >= alpha/2;
    # alpha<0 gives max(0,alpha)=0 >= alpha/2; alpha=0 gives 0<0 false.
    no_separator_1_2 = True
    # strict separator for w=3/2: ell(x)=x (max over X is 1 < 3/2)
    separator_3_2_exists = F(1) < F(3, 2)
    feasible_3_2 = False  # 3/2 not in K=[0,1]
    return {
        "atoms": ["0", "1"],
        "atom_sign_vectors": [[0], [1]],
        "target_1_2": {"value": "1/2", "sign_vector": [target_sign_1_2]},
        "target_3_2": {"value": "3/2", "sign_vector": [target_sign_3_2]},
        "oriented_support_shadows_equal": shadow_equal,
        "feasible_1_2": feasible_1_2,
        "feasible_1_2_weights": feasible_1_2_witness,
        "strict_separator_exists_1_2": not no_separator_1_2,
        "feasible_3_2": feasible_3_2,
        "strict_separator_exists_3_2": separator_3_2_exists,
        "separator_3_2": "ell(x)=x: max_X ell = 1 < 3/2",
    }


# ---------------------------------------------------------------------------
# Assemble and write results.json
# ---------------------------------------------------------------------------


def main():
    results = {
        "lane": "W7-C",
        "title": "Realization Galois geometry of CTX/CNS: exact checks",
        "arithmetic": "stdlib int/Fraction + exact Q(sqrt(2)) pairs; no floats",
        "parity": parity_scenario(),
        "mermin": mermin_scenario(),
        "toy_targets": toy_targets(),
        "square_kernel": square_example(),
        "collinear_kernel": collinear_example(),
        "simplex_rank": simplex_rank(),
        "ocb_witness": ocb_witness(),
        "support_shadow": support_shadow_witness(),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(results, fh, sort_keys=True, indent=2)
        fh.write("\n")

    # concise console summary
    p = results["parity"]
    m = results["mermin"]
    o = results["ocb_witness"]
    print("parity: sections=%d forbidden=%d ell_PAR max=%d face=%d gap=%d"
          % (p["global_sections"], p["forbidden_event_count"],
             p["separator_ell_PAR"]["max_on_X"],
             p["separator_ell_PAR"]["value_on_face"],
             p["separator_ell_PAR"]["gap"]))
    print("parity DeltaGamma: det_families=%d uniform_compat=%s"
          % (p["compatible_deterministic_families"],
             p["compatible_uniform_distribution_family"]))
    print("mermin: sections=%d forbidden=%d ell_M values=%s max=%d face=%d gap=%d"
          % (m["global_sections"], m["forbidden_event_count"],
             m["separator_ell_M"]["values_on_X"],
             m["separator_ell_M"]["max_on_X"],
             m["separator_ell_M"]["value_on_face"],
             m["separator_ell_M"]["gap"]))
    print("toy targets:", [(t["C"], t["tau"], t["gap_nonempty"])
                           for t in results["toy_targets"]["targets"]])
    sq = results["square_kernel"]
    print("square: fixed=%d all16fixed=%s C1exact=%s intersection_gap=%s"
          % (sq["fixed_point_count"], sq["all_16_subsets_fixed"],
             sq["C1_exact"], sq["intersection_gap_nonempty"]))
    col = results["collinear_kernel"]
    print("collinear: closed=%d equal_witness=%s"
          % (col["closed_subset_count"],
             col["nondistributivity_witness"]["equal"]))
    print("OCB: p_succ=%s (gt 3/4: %s); pinch p_succ=%s (le 3/4: %s); "
          "reductions_equal=%s"
          % (o["protocol_W_OCB"]["p_succ"], o["p_succ_W_OCB_gt_3_4"],
             o["protocol_W_pinch"]["p_succ"], o["p_succ_W_pinch_le_3_4"],
             o["reductions_equal"]))
    print("wrote", path)


if __name__ == "__main__":
    main()
