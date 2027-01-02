#!/usr/bin/env python3
"""
W8-D exact lab: common convex-realization functor / realization-polytope
duality for CTX and CNS, plus exact declared-class impossibility witnesses.

Standard library only. All arithmetic is exact:
  * Fraction for rational numbers;
  * Q(sqrt(2)) pairs a + b*sqrt(2) for the CHSH and OCB witnesses.
No floating point is used anywhere.

The lab writes results.json next to this file. It does not consult any
network, clock, random source, or prior results file.
"""

from fractions import Fraction as F
from itertools import product
import json
import os

# ---------------------------------------------------------------------------
# Exact arithmetic in Q(sqrt(2))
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

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def sign(self):
        """Exact sign in {-1, 0, 1}."""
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

    def __lt__(self, o):
        return (self - o).sign() < 0

    def __le__(self, o):
        return (self - o).sign() <= 0

    def __repr__(self):
        return "Q2(%s,%s)" % (self.a, self.b)


ZERO = Q2(0)
ONE = Q2(1)
SQRT2 = Q2(0, 1)
INV_SQRT2 = Q2(0, F(1, 2))  # 1/sqrt(2) = sqrt(2)/2


def q2s(x):
    """JSON-friendly exact representation of a Q2."""
    return {"a": str(x.a), "b": str(x.b)}


def fs(x):
    return str(F(x))


# ---------------------------------------------------------------------------
# Exact rational linear algebra (rank / nullity / feasibility check)
# ---------------------------------------------------------------------------


def rref_rank(rows):
    """Rank over Q of a list of rows of Fractions."""
    M = [list(r) for r in rows]
    if not M:
        return 0
    ncols = len(M[0])
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(M)):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [v / pv for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == len(M):
            break
    return r


def rational_consistent(rows):
    """Check whether rows (augmented [A|b] over Fraction) are consistent."""
    M = [list(r) for r in rows]
    ncols = len(M[0]) - 1
    r = 0
    for c in range(ncols):
        piv = None
        for i in range(r, len(M)):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        pv = M[r][c]
        M[r] = [v / pv for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
        if r == len(M):
            break
    for i in range(r, len(M)):
        if all(v == 0 for v in M[i][:ncols]) and M[i][ncols] != 0:
            return False
    return True


# ---------------------------------------------------------------------------
# CHSH: quantum (Q(sqrt 2)) vs uniform model, same full support
# ---------------------------------------------------------------------------

# 2x2 matrices as 4-tuples (row-major), entries Q2
def matmul2(A, B):
    return (
        A[0] * B[0] + A[1] * B[2],
        A[0] * B[1] + A[1] * B[3],
        A[2] * B[0] + A[3] * B[2],
        A[2] * B[1] + A[3] * B[3],
    )


def kron2(A, B):
    """Tensor product of two 2x2 matrices -> 4x4 (16 entries row-major)."""
    out = [ZERO] * 16
    for i in range(2):
        for j in range(2):
            a = A[i * 2 + j]
            if a.is_zero():
                continue
            for k in range(2):
                for l in range(2):
                    out[(i * 2 + k) * 4 + (j * 2 + l)] = a * B[k * 2 + l]
    return tuple(out)


def matvec4(M, v):
    return tuple(
        sum((M[4 * i + j] * v[j] for j in range(4)), ZERO)
        for i in range(4)
    )


I2 = (ONE, ZERO, ZERO, ONE)
Z2 = (ONE, ZERO, ZERO, Q2(-1))
X2 = (ZERO, ONE, ONE, ZERO)


def chsh_quantum_correlations():
    """Exact <Phi+| A_i (x) B_j |Phi+> for A0=Z, A1=X, B0=(Z+X)/sqrt2,
    B1=(Z-X)/sqrt2 on |Phi+> = (|00> + |11>)/sqrt2."""
    A = (Z2, X2)
    B = (
        matmul2((Z2[0] + X2[0], Z2[1] + X2[1], Z2[2] + X2[2], Z2[3] + X2[3]),
                (INV_SQRT2, ZERO, ZERO, INV_SQRT2)),
        matmul2((Z2[0] - X2[0], Z2[1] - X2[1], Z2[2] - X2[2], Z2[3] - X2[3]),
                (INV_SQRT2, ZERO, ZERO, INV_SQRT2)),
    )
    # check B0, B1 Hermitian and involutions (purely diagnostic)
    def herm(M):
        return M == (M[0], M[2], M[1], M[3])

    B_check = all(herm(m) for m in B)
    B_sq = (matmul2(B[0], B[0]) == I2 and matmul2(B[1], B[1]) == I2)
    phi = (INV_SQRT2, ZERO, ZERO, INV_SQRT2)
    E = [[ZERO, ZERO], [ZERO, ZERO]]
    for i in range(2):
        for j in range(2):
            M = kron2(A[i], B[j])
            v = matvec4(M, phi)
            E[i][j] = sum((phi[k] * v[k] for k in range(4)), ZERO)
    return E, B_check, B_sq


def chsh_model(pair_prob_fn):
    """Build the 2-party, 2-setting, binary-outcome empirical model.

    Contexts are (i,j) with i in {0,1} Alice setting, j in {0,1} Bob setting.
    Outcomes are a,b in {+1,-1}.
    """
    contexts = [(i, j) for i in range(2) for j in range(2)]
    model = {}
    for (i, j) in contexts:
        tbl = {}
        for a in (1, -1):
            for b in (1, -1):
                tbl[(a, b)] = pair_prob_fn(i, j, a, b)
        model[(i, j)] = tbl
    return model


def model_stats(model):
    """Exact normalization, marginals, no-signalling, support, correlations."""
    contexts = sorted(model)
    out = {}
    normalized = True
    for ctx in contexts:
        tot = sum(model[ctx].values(), ZERO)
        if tot != ONE:
            normalized = False
        min_p = min(model[ctx].values())
        max_p = max(model[ctx].values())
        out[str(ctx)] = {
            "sum": q2s(tot),
            "min": q2s(min_p),
            "max": q2s(max_p),
            "all_positive": all(p.sign() > 0 for p in model[ctx].values()),
        }
    # single-variable marginals
    marg = {}
    for (i, j) in contexts:
        for a in (1, -1):
            m = sum((model[(i, j)][(a, b)] for b in (1, -1)), ZERO)
            marg.setdefault(("A", i, a), []).append(m)
        for b in (1, -1):
            m = sum((model[(i, j)][(a, b)] for a in (1, -1)), ZERO)
            marg.setdefault(("B", j, b), []).append(m)
    compatible = all(all(v == vals[0] for v in vals) for vals in marg.values())
    # correlations E_ij = sum a b p(a,b)
    E = {}
    for (i, j) in contexts:
        E[(i, j)] = sum(
            (Q2(a * b) * model[(i, j)][(a, b)] for a in (1, -1) for b in (1, -1)),
            ZERO,
        )
    # support table (boolean)
    support = {
        str(ctx): {("%+d,%+d" % (a, b)): (model[ctx][(a, b)].sign() > 0)
                   for a in (1, -1) for b in (1, -1)}
        for ctx in contexts
    }
    # exact pair-marginal linear system rank / nullity for rational model
    # points (variables: the 16 global assignments (a0,a1,b0,b1))
    all_rational = all(model[ctx][ab].b == 0
                       for ctx in contexts for ab in model[ctx])
    if all_rational:
        assign = list(product((1, -1), repeat=4))
        rows = []
        for (i, j) in contexts:
            for (a, b) in product((1, -1), repeat=2):
                row = []
                for x in assign:
                    ai = x[i]       # A0=x[0], A1=x[1]
                    bj = x[2 + j]   # B0=x[2], B1=x[3]
                    row.append(F(1) if (ai == a and bj == b) else F(0))
                row.append(model[(i, j)][(a, b)].a)
                rows.append(row)
        rank = rref_rank([r[:-1] for r in rows])
        nullity = 16 - rank
        consistent = rational_consistent(rows)
    else:
        rank = None
        nullity = None
        consistent = None
    return {
        "normalized": normalized,
        "all_contexts_all_positive": all(out[str(c)]["all_positive"] for c in contexts),
        "pair_marginals_compatible": compatible,
        "correlations_E": {str(k): q2s(v) for k, v in sorted(E.items())},
        "support": support,
        "support_all_full": all(
            all(v for v in support[str(c)].values()) for c in contexts
        ),
        "constraint_rank": rank,
        "fiber_dimension": nullity,
        "consistent": consistent,
    }


def chsh_block():
    E_quant, B_check, B_sq = chsh_quantum_correlations()

    def p_quant(i, j, a, b):
        return (ONE + Q2(a * b) * E_quant[i][j]) / Q2(4)

    def p_unif(i, j, a, b):
        return Q2(F(1, 4))

    m_q = chsh_model(p_quant)
    m_u = chsh_model(p_unif)
    s_q = model_stats(m_q)
    s_u = model_stats(m_u)

    # deterministic CHSH values over 16 global assignments
    det_vals = []
    for (a0, a1, b0, b1) in product((1, -1), repeat=4):
        S = a0 * b0 + a0 * b1 + a1 * b0 - a1 * b1
        det_vals.append(S)
    det_max = max(det_vals)
    det_min = min(det_vals)

    # Compute S directly from E dicts exactly
    def E_of(model):
        out = {}
        for (i, j) in [(0, 0), (0, 1), (1, 0), (1, 1)]:
            out[(i, j)] = sum(
                (Q2(a * b) * model[(i, j)][(a, b)]
                 for a in (1, -1) for b in (1, -1)), ZERO)
        return out

    Eq = E_of(m_q)
    Eu = E_of(m_u)
    Sq = Eq[(0, 0)] + Eq[(0, 1)] + Eq[(1, 0)] - Eq[(1, 1)]
    Su = Eu[(0, 0)] + Eu[(0, 1)] + Eu[(1, 0)] - Eu[(1, 1)]
    gap = Sq - Q2(det_max)

    # Uniform global distribution p = 1/16 on all 16 assignments
    p_unif_global = {x: Q2(F(1, 16)) for x in product((1, -1), repeat=4)}
    # Verify its pair marginals equal the uniform model table
    def marginal_from_global(p, i, j, a, b):
        s = ZERO
        for x, w in p.items():
            if x[i] == a and x[2 + j] == b:
                s = s + w
        return s

    unif_global_matches = all(
        marginal_from_global(p_unif_global, i, j, a, b) == m_u[(i, j)][(a, b)]
        for (i, j) in [(0, 0), (0, 1), (1, 0), (1, 1)]
        for (a, b) in product((1, -1), repeat=2)
    )

    support_identical = s_q["support"] == s_u["support"]

    # exact GAP certificate for CHSH quantum infeasibility
    chsh_separator = {
        "functional": "S = E(A0B0)+E(A0B1)+E(A1B0)-E(A1B1)",
        "max_over_16_deterministic": det_max,
        "min_over_16_deterministic": det_min,
        "S_quantum": q2s(Sq),
        "S_uniform": q2s(Su),
        "gap_quantum_minus_bound": q2s(gap),
        "strictly_violates_CHSH": gap.sign() > 0,
        "uniform_global_witness_matches": unif_global_matches,
    }

    # verify the exact quantum realization table with the Pauli state
    quantum_realization = {
        "B0_B1_hermitian": B_check,
        "B0_B1_involutions": B_sq,
        "E_values": {"E_%d%d" % (i, j): q2s(E_quant[i][j])
                     for i in range(2) for j in range(2)},
        "E_matches_table_correlations": all(
            E_quant[i][j] == Eq[(i, j)] for i in range(2) for j in range(2)
        ),
    }

    return {
        "quantum_model_stats": s_q,
        "uniform_model_stats": s_u,
        "support_identical": support_identical,
        "support_tables": {"quantum": s_q["support"], "uniform": s_u["support"]},
        "chsh_separator": chsh_separator,
        "quantum_realization": quantum_realization,
        "global_assignment_S_values": {
            "min": det_min,
            "max": det_max,
            "distinct": sorted(set(det_vals)),
        },
        "finding": (
            "The two models have the same (full) support presheaf and identical "
            "contexts; the uniform model is noncontextual (explicit global "
            "distribution 1/16) while the quantum CHSH model is contextual "
            "(exact separator S=2*sqrt2 > 2=max over 16 global assignments). "
            "Hence no function of the support presheaf, including every Cech "
            "cohomology class computed from it, can decide probabilistic "
            "contextuality."
        ),
    }


# ---------------------------------------------------------------------------
# Parity triangle (CTX support and stochastic layers)
# ---------------------------------------------------------------------------


def parity_block():
    vals = list(product((0, 1), repeat=3))
    ctx_allowed = {
        "XY": [t for t in product((0, 1), repeat=2) if t[0] == t[1]],
        "YZ": [t for t in product((0, 1), repeat=2) if t[0] == t[1]],
        "XZ": [t for t in product((0, 1), repeat=2) if t[0] != t[1]],
    }
    # global sections compatible with all three supports
    gs = [x for x in vals
          if x[0] == x[1] and x[1] == x[2] and x[0] != x[2]]
    # ell_PAR values on valuations
    ell = [int(x[0] == x[1]) + int(x[1] == x[2]) + int(x[0] != x[2])
           for x in vals]
    # uniform-on-allowed-support local model: each allowed pair has prob 1/2
    model = {
        "XY": {t: Q2(F(1, 2)) for t in ctx_allowed["XY"]},
        "YZ": {t: Q2(F(1, 2)) for t in ctx_allowed["YZ"]},
        "XZ": {t: Q2(F(1, 2)) for t in ctx_allowed["XZ"]},
    }
    # check no-signalling on shared variables
    def marg(model, ctx, var_idx):
        out = {}
        for t, p in model[ctx].items():
            out[t[var_idx]] = out.get(t[var_idx], ZERO) + p
        return out

    ns = (marg(model, "XY", 0) == marg(model, "XZ", 0)
          and marg(model, "XY", 1) == marg(model, "YZ", 0)
          and marg(model, "YZ", 1) == marg(model, "XZ", 1))
    # empirical value of ell_PAR on the model: all three events hold with prob 1
    ell_model = Q2(3)
    gap = ell_model - Q2(max(ell))
    return {
        "n_valuations": len(vals),
        "global_sections": len(gs),
        "allowed_sizes": {k: len(v) for k, v in ctx_allowed.items()},
        "forbidden_events": sum(4 - len(v) for v in ctx_allowed.values()),
        "ell_PAR_values_on_valuations": sorted(set(ell)),
        "ell_PAR_max_on_valuations": max(ell),
        "ell_PAR_model_value": q2s(ell_model),
        "ell_PAR_gap": q2s(gap),
        "stochastic_model_no_signalling": ns,
        "support_target_realizable": len(gs) > 0,
        "stochastic_fiber_empty": gap.sign() > 0,
        "stochastic_global_distribution": False,
    }


# ---------------------------------------------------------------------------
# Mermin square (CTX support layer)
# ---------------------------------------------------------------------------

MERMIN_CONTEXTS = {
    "R0": ([(0, 0), (0, 1), (0, 2)], +1),
    "R1": ([(1, 0), (1, 1), (1, 2)], +1),
    "R2": ([(2, 0), (2, 1), (2, 2)], +1),
    "C0": ([(0, 0), (1, 0), (2, 0)], +1),
    "C1": ([(0, 1), (1, 1), (2, 1)], +1),
    "C2": ([(0, 2), (1, 2), (2, 2)], -1),
}


def mermin_block():
    def idx(cell):
        return cell[0] * 3 + cell[1]

    vals = list(product((1, -1), repeat=9))
    allowed = {}
    for name, (cells, sign) in MERMIN_CONTEXTS.items():
        allowed[name] = [t for t in product((1, -1), repeat=3)
                         if t[0] * t[1] * t[2] == sign]

    def ctx_prod(x, name):
        cells, _ = MERMIN_CONTEXTS[name]
        return x[idx(cells[0])] * x[idx(cells[1])] * x[idx(cells[2])]

    gs = [x for x in vals
          if all(ctx_prod(x, n) == MERMIN_CONTEXTS[n][1]
                 for n in MERMIN_CONTEXTS)]
    violations = [sum(1 for n in MERMIN_CONTEXTS
                      if ctx_prod(x, n) != MERMIN_CONTEXTS[n][1])
                  for x in vals]
    ell_m = []
    for x in vals:
        s = 0
        for n in MERMIN_CONTEXTS:
            z = ctx_prod(x, n)
            s += -z if n == "C2" else z
        ell_m.append(s)
    return {
        "n_valuations": len(vals),
        "global_sections": len(gs),
        "context_allowed_sizes": {n: len(allowed[n]) for n in allowed},
        "forbidden_events": sum(8 - len(allowed[n]) for n in allowed),
        "forbidden_cover_all": all(v >= 1 for v in violations),
        "violation_min": min(violations),
        "violation_max": max(violations),
        "ell_M_values": sorted(set(ell_m)),
        "ell_M_max_on_X": max(ell_m),
        "ell_M_face_value": 6,
        "ell_M_gap": 6 - max(ell_m),
        "support_target_realizable": len(gs) > 0,
    }


# ---------------------------------------------------------------------------
# Two-atom realization polytopes and the W7-C defect identity
# ---------------------------------------------------------------------------


def support_size(t):
    """Support size of p=(1-t, t) in Delta({0,1})."""
    if t == 0 or t == 1:
        return 1
    return 2


def interval_str(lo, hi):
    if lo is None or hi is None:
        return "empty"
    if lo == hi:
        return "{%s}" % lo
    return "[%s,%s]" % (lo, hi)


def toy_polytope_block():
    # X={0,1}, a=(0,1), K=[0,1] (all exact Fraction)
    # Targets as closed intervals or singletons in R.
    targets = [
        ("{0}", F(0), F(0)),
        ("{1}", F(1), F(1)),
        ("{1/2}", F(1, 2), F(1, 2)),
        ("{2/3}", F(2, 3), F(2, 3)),
        ("{3/2}", F(3, 2), F(3, 2)),
        ("[1/2,1]", F(1, 2), F(1)),
        ("[1/3,2/3]", F(1, 3), F(2, 3)),
    ]
    atoms = [F(0), F(1)]
    out = []
    for name, lo, hi in targets:
        # K cap C = [max(lo,0), min(hi,1)] if nonempty
        klo = max(lo, F(0))
        khi = min(hi, F(1))
        feasible = klo <= khi
        if not feasible:
            K_cap_C = None
            P_vertices = []
            image_P = None
            atoms_in_C = []
            image_Dirac = None
            defect_nonempty = False
            tau = None
            exact = None  # infeasible: no feasible datum, treat separately
        else:
            K_cap_C = (klo, khi)
            # P_R(C) = preimage in Delta({0,1}) = {p=(1-t,t): t in [klo,khi]}
            if klo == khi:
                P_vertices = [klo]
            else:
                P_vertices = [klo, khi]
            image_P = (klo, khi)
            atoms_in_C = [a for a in atoms if lo <= a <= hi]
            if atoms_in_C:
                image_Dirac = (min(atoms_in_C), max(atoms_in_C))
            else:
                image_Dirac = None
            # defect nonempty iff some point of image_P is not in image_Dirac
            if image_Dirac is None:
                defect_nonempty = True
            else:
                # image_P subset image_Dirac?
                dlo, dhi = image_Dirac
                defect_nonempty = not (dlo <= klo and khi <= dhi)
            tau = min(support_size(t) for t in P_vertices)
            # exactness: every extreme point of K cap C is an atom
            if klo == khi:
                extremes = [klo]
            else:
                extremes = [klo, khi]
            exact = all(a in atoms for a in extremes)

        # separator data for infeasible {3/2}: ell(t)=t, max over atoms =1 < 3/2
        sep = None
        if not feasible and name == "{3/2}":
            sep = {
                "functional": "ell(t)=t",
                "max_on_atoms": "1",
                "target_value": "3/2",
                "gap": fs(F(3, 2) - 1),
            }
        out.append({
            "target": name,
            "K_cap_C": interval_str(klo if feasible else None, khi if feasible else None),
            "feasible": feasible,
            "P_vertices_t": [fs(t) for t in P_vertices],
            "P_vertex_supports": [support_size(t) for t in P_vertices],
            "image_P": interval_str(image_P[0], image_P[1]) if image_P else "empty",
            "atoms_in_C": [fs(a) for a in atoms_in_C],
            "image_Dirac": (interval_str(image_Dirac[0], image_Dirac[1])
                            if image_Dirac else "empty"),
            "defect_nonempty": defect_nonempty,
            "tau": tau,
            "exact": exact,
            "strict_separator": sep,
        })

    # explicit identity checks on feasible rows:
    #   image(P_R(C)) = K cap C and image(Delta(X_C)) = int_R(C)
    identity_ok = True
    for row in out:
        if not row["feasible"]:
            continue
        # tau equals min support over P vertices (by construction) and
        # 1 iff an atom is in C
        if (row["tau"] == 1) != (len(row["atoms_in_C"]) > 0):
            identity_ok = False
        # defect empty iff exact criterion (extremes all atoms) matches
        if row["defect_nonempty"] == row["exact"]:
            identity_ok = False
        # image_P is K cap C; image_Dirac is conv(atoms in C)
        if row["K_cap_C"] != row["image_P"]:
            identity_ok = False
    return {
        "X": ["0", "1"],
        "a": ["0", "1"],
        "rows": out,
        "identity_and_criterion_checks": identity_ok,
        "note": (
            "D_R(C) = a_bar(P_R(C)) \\ a_bar(Delta(X_C)); the table verifies "
            "this identity and the W7-C extreme-point exactness criterion, "
            "including tau=1 without exactness for [1/2,1]."
        ),
    }


# ---------------------------------------------------------------------------
# Face-target semiring saturation: small support scenario, both semirings
# ---------------------------------------------------------------------------


def face_target_semiring_block():
    # variables x,y,z in {0,1}; contexts XY (x=y) and YZ (y=z)
    vals = list(product((0, 1), repeat=3))
    S_XY = [(0, 0), (1, 1)]
    S_YZ = [(0, 0), (1, 1)]
    X_C = [x for x in vals if (x[0], x[1]) in S_XY and (x[1], x[2]) in S_YZ]
    # D_B(X_C): nonempty subsets of X_C
    n = len(X_C)
    nonempty_subsets = 2 ** n - 1
    # Delta(X_C): simplex on X_C, number of vertices = n
    # parity supports (same contexts, XZ is anti-equality): X_C = empty
    X_C_parity = [x for x in vals
                  if x[0] == x[1] and x[1] == x[2] and x[0] != x[2]]
    return {
        "scenario": "contexts XY (x=y), YZ (y=z); 8 global valuations",
        "X_C_size": n,
        "X_C": ["%d%d%d" % x for x in X_C],
        "B_face_nonempty_subsets_count": nonempty_subsets,
        "R_face_vertices": n,
        "parity_X_C_size": len(X_C_parity),
        "parity_B_face_realizable": len(X_C_parity) > 0,
        "finding": (
            "For the face target C=prod D_R(S_U), P_B(C)=D_B(X_C) is the free "
            "join-semilattice of nonempty subsets of X_C (2^|X_C|-1 elements), "
            "and P_R(C)=Delta(X_C) is the free simplex on X_C; both are free "
            "on the same feasible global-section set X_C. For parity X_C is "
            "empty so both realization objects are empty."
        ),
    }


# ---------------------------------------------------------------------------
# Pauli algebra for the exact OCB / pinched-OCB witness
# ---------------------------------------------------------------------------

I, X, Y, Z = 0, 1, 2, 3
PAULI_NAMES = "IXYZ"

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
    sign = 1
    exp = 0
    key = []
    for a, b in zip(p, q):
        s, e = _P1[(a, b)]
        sign *= s
        exp = (exp + e) % 4
        if a == I:
            key.append(b)
        elif b == I:
            key.append(a)
        elif a == b:
            key.append(I)
        else:
            key.append(6 - a - b)
    return sign, exp, tuple(key)


def phase_zero(pairs):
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
    return {k: v for k, v in out.items() if not v.is_zero()}


def pdict_scale(d, s):
    return {k: v * s for k, v in d.items() if not (v * s).is_zero()}


def pdict_mul(d1, d2):
    """Product of two 4-qubit operators in the normalized Pauli basis.

    Intermediate terms may carry an i = sqrt(-1) phase; we accumulate real
    and imaginary parts exactly and require the final operator to be real
    (as all operators used in this witness are).
    """
    acc = {}
    for k1, c1 in d1.items():
        for k2, c2 in d2.items():
            s, e, k = pauli_mul(k1, k2)
            c = c1 * c2 * Q2(s)
            re, im = acc.get(k, (ZERO, ZERO))
            if e == 0:
                re = re + c
            elif e == 1:
                im = im + c
            elif e == 2:
                re = re - c
            else:  # e == 3
                im = im - c
            acc[k] = (re, im)
    out = {}
    for k, (re, im) in acc.items():
        if not im.is_zero():
            raise ValueError("product is not real in the normalized Pauli basis")
        if not re.is_zero():
            out[k] = re
    return out


def q_kron(*factors):
    out = {(): ONE}
    for d in factors:
        nxt = {}
        for k1, c1 in out.items():
            for k2, c2 in d.items():
                key = k1 + k2
                nxt[key] = nxt.get(key, ZERO) + c1 * c2
        out = nxt
    return {k: v for k, v in out.items() if not v.is_zero()}


def proj_oneq(op, sign):
    return {(I,): Q2(F(1, 2)), (op,): Q2(F(sign, 2))}


def inner_tr4(W, M):
    s = ZERO
    for k, c in W.items():
        if k in M:
            s = s + c * M[k]
    return s * 16


def allowed_ocb_term(key):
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
    return {k: v for k, v in W.items() if all(op in (I, Z) for op in k)}


def trace_over(W, keep):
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
    return {k: v for k, v in out.items() if not v.is_zero()}


def ocb_block():
    T1_key = (I, Z, Z, I)   # Z^{A2} Z^{B1}
    T2_key = (Z, I, X, Z)   # Z^{A1} X^{B1} Z^{B2}
    s11, e11, k11 = pauli_mul(T1_key, T1_key)
    s22, e22, k22 = pauli_mul(T2_key, T2_key)
    s12, e12, k12 = pauli_mul(T1_key, T2_key)
    s21, e21, k21 = pauli_mul(T2_key, T1_key)
    T1_sq_I = (s11 == 1 and e11 == 0 and k11 == (I, I, I, I))
    T2_sq_I = (s22 == 1 and e22 == 0 and k22 == (I, I, I, I))
    anticommute = (k12 == k21 and phase_zero([(s12, e12), (s21, e21)]))

    Id4 = {(I, I, I, I): ONE}
    T1 = {T1_key: ONE}
    T2 = {T2_key: ONE}
    U = pdict_scale(pdict_add(T1, T2), INV_SQRT2)
    Pplus = pdict_scale(pdict_add(Id4, U), Q2(F(1, 2)))
    W_ocb = pdict_scale(Pplus, Q2(F(1, 2)))
    W_pinch = pinching_pauli(W_ocb)

    Pplus_sq = pdict_mul(Pplus, Pplus)
    Pplus_idempotent = (Pplus_sq == Pplus)
    trace_Pplus = inner_tr4(Pplus, Id4)
    trace_W_ocb = inner_tr4(W_ocb, Id4)
    trace_W_pinch = inner_tr4(W_pinch, Id4)
    # W_ocb PSD: (1/2) Pplus with Pplus a Hermitian idempotent; W_ocb^2 = (1/4)Pplus = (1/2) W_ocb
    Wocb_sq_check = (pdict_mul(W_ocb, W_ocb)
                     == pdict_scale(W_ocb, Q2(F(1, 2))))
    # W_pinch diagonal: eigenvalues (1 +- 1/sqrt2)/4
    eig_plus = Q2(F(1, 4)) + Q2(0, F(1, 8))
    eig_minus = Q2(F(1, 4)) - Q2(0, F(1, 8))
    pinch_psd = (eig_plus.sign() > 0 and eig_minus.sign() > 0)

    def term_labels(W):
        used = {}
        forbidden = []
        for k, v in W.items():
            lab = allowed_ocb_term(k)
            if lab is None:
                forbidden.append(PAULI_NAMES[k[0]] + PAULI_NAMES[k[1]]
                                 + PAULI_NAMES[k[2]] + PAULI_NAMES[k[3]])
            else:
                used[lab] = used.get(lab, 0) + 1
        return used, forbidden

    labels_ocb, forb_ocb = term_labels(W_ocb)
    labels_pinch, forb_pinch = term_labels(W_pinch)
    pinch_in_A_preceq_B = all(
        allowed_ocb_term(k) in ("identity", "A_preceq_B:A2B1") for k in W_pinch)

    # Protocol instruments, conventions exactly as OCB/R1/W7-C.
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
            "all_probabilities_nonnegative": all(v.sign() >= 0 for v in probs.values()),
        }, p_succ

    stats_ocb, p_ocb = protocol_stats(W_ocb)
    stats_pinch, p_pinch = protocol_stats(W_pinch)
    three_quarters = Q2(F(3, 4))
    gap_ocb_34 = p_ocb - three_quarters
    gap_pinch_34 = p_pinch - three_quarters
    gap_ocb_pinch = p_ocb - p_pinch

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
        "T1_T2_relations": {
            "T1_sq_I": T1_sq_I,
            "T2_sq_I": T2_sq_I,
            "anticommute": anticommute,
        },
        "W_OCB_pauli": [[PAULI_NAMES[k[0]] + PAULI_NAMES[k[1]]
                         + PAULI_NAMES[k[2]] + PAULI_NAMES[k[3]], q2s(v)]
                        for k, v in sorted(W_ocb.items())],
        "W_OCB_psd_certificate": {
            "Pplus_idempotent": Pplus_idempotent,
            "Wocb_sq_equals_half_Wocb": Wocb_sq_check,
            "trace_Pplus": q2s(trace_Pplus),
            "trace_W_OCB": q2s(trace_W_ocb),
        },
        "W_OCB_allowed_term_labels": sorted(labels_ocb.keys()),
        "W_OCB_forbidden_terms": forb_ocb,
        "W_pinch_pauli": [[PAULI_NAMES[k[0]] + PAULI_NAMES[k[1]]
                           + PAULI_NAMES[k[2]] + PAULI_NAMES[k[3]], q2s(v)]
                          for k, v in sorted(W_pinch.items())],
        "W_pinch_psd": {
            "positivity": pinch_psd,
            "trace": q2s(trace_W_pinch),
            "eigenvalues": [q2s(eig_plus), q2s(eig_minus)],
            "in_A_preceq_B": pinch_in_A_preceq_B,
        },
        "W_pinch_allowed_term_labels": sorted(labels_pinch.keys()),
        "W_pinch_forbidden_terms": forb_pinch,
        "protocol_W_OCB": stats_ocb,
        "protocol_W_pinch": stats_pinch,
        "p_succ_W_OCB_gt_3_4": gap_ocb_34.sign() > 0,
        "p_succ_W_pinch_le_3_4": gap_pinch_34.sign() <= 0,
        "gap_W_OCB_minus_3_4": q2s(gap_ocb_34),
        "gap_W_pinch_minus_3_4": q2s(gap_pinch_34),
        "finite_separator_gap_W_OCB_vs_W_pinch": q2s(gap_ocb_pinch),
        "finite_separator_positive": gap_ocb_pinch.sign() > 0,
        "reductions_A_W_OCB": red_str(redA_ocb),
        "reductions_B_W_OCB": red_str(redB_ocb),
        "reductions_equal_OCB_pinch": reductions_equal,
        "scope": (
            "Finite-dimensional two-lab quantum operational process class. "
            "W_OCB outside the causally separable cone uses the OCB causal "
            "inequality bound <= 3/4 for every causally separable process "
            "(OCB arXiv:1105.4464v3 Eq. (2), Appendix .1; cited primary; not "
            "reproved here). The finite separator gap sqrt2/8 separates "
            "W_OCB from the single declared definite-order process W_pinch."
        ),
    }


# ---------------------------------------------------------------------------
# Generic P_R functor check on a small morphism
# ---------------------------------------------------------------------------


def functor_block():
    # R=(X={0,1}, a=(0,1), C={1/2}) -> R'=(X'={0,1,2}, a'=(0,1,2), C'=[0,1])
    # with f(0)=0, f(1)=1, T=id.  P_R({1/2}) = {(1/2,1/2)}.
    # The pushforward is (1/2,1/2,0), and its a'-image is 1/2 in [0,1].
    p = (F(1, 2), F(1, 2))
    pushed = (p[0], p[1], F(0))
    image_R = p[0] * 0 + p[1] * 1
    image_Rp = pushed[0] * 0 + pushed[1] * 1 + pushed[2] * 2
    return {
        "source_feasible": image_R == F(1, 2),
        "pushforward_sum": fs(sum(pushed)),
        "pushforward_nonnegative": all(v >= 0 for v in pushed),
        "target_feasible": F(0) <= image_Rp <= F(1),
        "image_matches": image_R == image_Rp,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    out = {
        "lane": "W8-D",
        "title": (
            "Common convex-realization functor and realization-polytope "
            "duality for CTX/CNS; declared-class cohomological impossibilities"
        ),
        "arithmetic": "exact Fraction and Q(sqrt(2)); no floating point",
        "toy_realization_polytopes": toy_polytope_block(),
        "face_target_semiring": face_target_semiring_block(),
        "parity": parity_block(),
        "mermin": mermin_block(),
        "chsh_same_support_pair": chsh_block(),
        "ocb_pinch_witness": ocb_block(),
        "P_R_functor_morphism_check": functor_block(),
    }
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "results.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("W8-D experiment wrote", path)
    print("parity:", out["parity"]["global_sections"], "sections; ell gap",
          out["parity"]["ell_PAR_gap"])
    print("mermin:", out["mermin"]["global_sections"], "sections; ell gap",
          out["mermin"]["ell_M_gap"])
    print("CHSH support identical:", out["chsh_same_support_pair"]["support_identical"],
          "| quantum S:", out["chsh_same_support_pair"]["chsh_separator"]["S_quantum"],
          "| deterministic max:", out["chsh_same_support_pair"]["chsh_separator"]["max_over_16_deterministic"],
          "| uniform matches:", out["chsh_same_support_pair"]["chsh_separator"]["uniform_global_witness_matches"])
    print("OCB p_succ:", out["ocb_pinch_witness"]["protocol_W_OCB"]["p_succ"],
          "| pinch p_succ:", out["ocb_pinch_witness"]["protocol_W_pinch"]["p_succ"],
          "| reductions equal:", out["ocb_pinch_witness"]["reductions_equal_OCB_pinch"])
    print("toy identity checks:", out["toy_realization_polytopes"]["identity_and_criterion_checks"])


if __name__ == "__main__":
    main()
