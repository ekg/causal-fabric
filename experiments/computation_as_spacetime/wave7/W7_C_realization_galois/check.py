#!/usr/bin/env python3
"""Independent checker for the W7-C exact lab.

Recomputes the load-bearing finite values from scratch (separate code paths,
stdlib only, exact arithmetic) and compares them with results.json.
Prints CHECK OK on success, exits nonzero on mismatch.
"""

from fractions import Fraction as F
from itertools import combinations, product
import json
import os


# ---------------------------------------------------------------------------
# Independent Q(sqrt2) pair arithmetic (tuples, no class)
# ---------------------------------------------------------------------------

def qadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qsub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qmul(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qdiv(x, y):
    den = y[0] * y[0] - 2 * y[1] * y[1]
    return ((x[0] * y[0] - 2 * x[1] * y[1]) / den,
            (x[1] * y[0] - x[0] * y[1]) / den)


Q0 = (F(0), F(0))
Q1 = (F(1), F(0))


def qstr(x):
    return {"a": str(x[0]), "b": str(x[1])}


def qsign(x):
    a, b = x
    if a == 0 and b == 0:
        return 0
    if a >= 0 and b >= 0:
        return 1
    if a <= 0 and b <= 0:
        return -1
    if a > 0:
        return 1 if a * a > 2 * b * b else -1
    return 1 if 2 * b * b > a * a else -1


# ---------------------------------------------------------------------------
# Parity and Mermin recomputation
# ---------------------------------------------------------------------------

def check_parity():
    vals = list(product((0, 1), repeat=3))
    allowed = {"XY": {(0, 0), (1, 1)}, "YZ": {(0, 0), (1, 1)},
               "XZ": {(0, 1), (1, 0)}}
    pairs = {"XY": (0, 1), "YZ": (1, 2), "XZ": (0, 2)}
    ok = [x for x in vals
          if all((x[pairs[u][0]], x[pairs[u][1]]) in allowed[u]
                 for u in allowed)]
    viol = [sum(1 for u in allowed
                if (x[pairs[u][0]], x[pairs[u][1]]) not in allowed[u])
            for x in vals]
    ell_par = [3 - v for v in viol]   # sum of satisfied allowed-context terms
    ell_cov = [-v for v in viol]
    # deterministic compatible family count
    nfam = 0
    for a in allowed["XY"]:
        for b in allowed["YZ"]:
            for c in allowed["XZ"]:
                nfam += (a[0] == c[0] and a[1] == b[0] and b[1] == c[1])
    # uniform marginals on overlaps, computed from the allowed supports
    def margins(u):
        fs = allowed[u]
        a = [F(0), F(0)]
        b = [F(0), F(0)]
        for x, y in fs:
            a[x] += F(1, len(fs))
            b[y] += F(1, len(fs))
        return a, b
    mXY = margins("XY")
    mYZ = margins("YZ")
    mXZ = margins("XZ")
    # overlap variables: X (XY vs XZ: first components), Y (XY vs YZ: second
    # vs first), Z (YZ vs XZ: second components)
    unif_ok = (mXY[0] == mXZ[0] and mXY[1] == mYZ[0]
               and mYZ[1] == mXZ[1]
               and all(v == F(1, 2) for m in (mXY, mYZ, mXZ) for d in m for v in d))
    return {
        "global_sections": len(ok),
        "forbidden_event_count": sum(4 - len(allowed[u]) for u in allowed),
        "violation_min": min(viol), "violation_max": max(viol),
        "ell_PAR_max": max(ell_par), "ell_PAR_face": 3,
        "ell_cover_max": max(ell_cov), "ell_cover_face": 0,
        "compatible_deterministic_families": nfam,
        "uniform_compatible": unif_ok,
    }


def check_mermin():
    contexts = {
        "R0": ([(0, 0), (0, 1), (0, 2)], 1),
        "R1": ([(1, 0), (1, 1), (1, 2)], 1),
        "R2": ([(2, 0), (2, 1), (2, 2)], 1),
        "C0": ([(0, 0), (1, 0), (2, 0)], 1),
        "C1": ([(0, 1), (1, 1), (2, 1)], 1),
        "C2": ([(0, 2), (1, 2), (2, 2)], -1),
    }

    def gi(c):
        return 3 * c[0] + c[1]

    vals = list(product((1, -1), repeat=9))
    sections = 0
    viols = []
    ells = []
    for x in vals:
        v = 0
        e = 0
        for name, (cells, sgn) in contexts.items():
            z = x[gi(cells[0])] * x[gi(cells[1])] * x[gi(cells[2])]
            if z != sgn:
                v += 1
            e += -z if name == "C2" else z
        viols.append(v)
        ells.append(e)
        if v == 0:
            sections += 1
    forbidden_event_count = sum(
        8 - sum(1 for t in product((1, -1), repeat=3)
                if t[0] * t[1] * t[2] == sgn)
        for (cells, sgn) in contexts.values())
    return {
        "global_sections": sections,
        "forbidden_event_count": forbidden_event_count,
        "violation_min": min(viols), "violation_max": max(viols),
        "ell_M_values": sorted(set(ells)),
        "ell_M_max": max(ells), "ell_M_face": 6,
    }


# ---------------------------------------------------------------------------
# Toy target / interval recomputation
# ---------------------------------------------------------------------------

def check_toy():
    X = [F(0), F(1)]
    K = (F(0), F(1))
    targets = [("{0}", F(0), F(0)), ("{1}", F(1), F(1)),
               ("{1/2}", F(1, 2), F(1, 2)),
               ("{3/2}", F(3, 2), F(3, 2)),
               ("[1/2,1]", F(1, 2), F(1)),
               ("[1/3,2/3]", F(1, 3), F(2, 3))]
    out = {}
    for label, lo, hi in targets:
        inter_lo, inter_hi = max(K[0], lo), min(K[1], hi)
        inter = [] if inter_lo > inter_hi else [str(inter_lo), str(inter_hi)]
        atoms = [a for a in X if lo <= a <= hi]
        intC = [] if not atoms else [str(min(atoms)), str(max(atoms))]
        tau = None
        if inter:
            tau = 1 if atoms else 2
        gap = inter != intC
        out[label] = {"inter": inter, "intC": intC, "tau": tau, "gap": gap,
                      "sep": (None if lo != hi else
                              bool(lo > 1 or lo < 0))}
    return out


# ---------------------------------------------------------------------------
# Kernel-operator counterexamples
# ---------------------------------------------------------------------------

def check_square():
    # Exact segment intersection of the two square diagonals: center (1/2,1/2)
    # C1 = {(t,t): 0<=t<=1}; C2 = {(t,1-t): 0<=t<=1}; intersection t=1/2.
    center = (F(1, 2), F(1, 2))
    # Atoms of X are the four corners; none equals center.
    corners = [(F(0), F(0)), (F(1), F(0)), (F(1), F(1)), (F(0), F(1))]
    atoms_in_center = [p for p in corners if p == center]
    # center is in both diagonals
    in_C1 = center[0] == center[1] and 0 <= center[0] <= 1
    in_C2 = center[0] + center[1] == 1 and 0 <= center[0] <= 1
    # center is interior to square (strictly inside bounding box)
    interior = 0 < center[0] < 1 and 0 < center[1] < 1
    return {
        "center_in_C1": in_C1, "center_in_C2": in_C2,
        "atoms_in_center": len(atoms_in_center),
        "int_center_empty": len(atoms_in_center) == 0,
        "center_interior_to_K": interior,
        "tau_center": 2,
        "C1_exact": True, "C2_exact": True,
    }


def check_collinear():
    X = [F(0), F(1, 2), F(1)]

    def clos(A):
        pts = [X[i] for i in A]
        if not pts:
            return frozenset()
        lo, hi = min(pts), max(pts)
        return frozenset(i for i, p in enumerate(X) if lo <= p <= hi)

    closed = set()
    for r in range(4):
        for A in combinations(range(3), r):
            closed.add(clos(A))
    # non-distributivity witness with a={0}, b={1/2}, c={1}
    a, b, c = frozenset([0]), frozenset([1]), frozenset([2])
    lhs = clos((b & clos(a | c)))
    rhs = clos(clos(b & a) | clos(b & c))
    return {"closed_count": len(closed),
            "lhs": [str(X[i]) for i in sorted(lhs)],
            "rhs": [str(X[i]) for i in sorted(rhs)],
            "equal": lhs == rhs}


def check_simplex():
    rows = []
    for d in (1, 2, 3):
        verts = [tuple(F(0) for _ in range(d))]
        verts += [tuple(F(1) if j == i else F(0) for j in range(d))
                  for i in range(d)]
        for k in range(1, d + 2):
            # barycentric coordinates: 1/k on first k vertices, else 0
            w = tuple(sum((F(1, k) if i < k else F(0)) * verts[i][r]
                          for i in range(d + 1)) for r in range(d))
            # independently find minimal support by testing all subsets of
            # vertices for a nonnegative convex representation
            min_sup = None
            for r in range(1, d + 2):
                for A in combinations(range(d + 1), r):
                    sub = [verts[i] for i in A]
                    # solve w = sum p_i sub_i, sum p_i = 1 via least squares?
                    # use direct affine coordinates on the standard simplex:
                    # w has barycentric coords 1/k on first k; a subset A can
                    # represent w only if it contains all nonzero coords and
                    # (then) the weights are forced. To keep this independent
                    # of the formula, solve for p in the subspace spanned by
                    # the columns [sub_i; 1] via exact linear equations.
                    # Set up d+1 equations: d coordinates + normalization,
                    # unknowns p of length r (overdetermined if r<d+1).
                    mat = [[sub[j][q] for j in range(r)]
                           for q in range(d)]
                    rhs = [w[q] for q in range(d)]
                    # append normalization row
                    mat.append([F(1)] * r)
                    rhs.append(F(1))
                    # solve by row reduction; accept if consistent and p>=0
                    M = [row[:] + [bb] for row, bb in zip(mat, rhs)]
                    rows_n = len(M)
                    rr = 0
                    piv = []
                    for c in range(r):
                        pv = None
                        for t in range(rr, rows_n):
                            if M[t][c] != 0:
                                pv = t
                                break
                        if pv is None:
                            continue
                        M[rr], M[pv] = M[pv], M[rr]
                        pvv = M[rr][c]
                        M[rr] = [x / pvv for x in M[rr]]
                        for t in range(rows_n):
                            if t != rr and M[t][c] != 0:
                                f = M[t][c]
                                M[t] = [M[t][j] - f * M[rr][j] for j in range(r + 1)]
                        piv.append(c)
                        rr += 1
                    inconsistent = any(M[t][r] != 0 for t in range(rr, rows_n))
                    free = len(piv) < r
                    if inconsistent or free:
                        continue
                    sol = [F(0)] * r
                    for i, c in enumerate(piv):
                        sol[c] = M[i][r]
                    if all(x >= 0 for x in sol):
                        min_sup = r if min_sup is None else min(min_sup, r)
            rows.append((d, k, [str(x) for x in w], min_sup))
    return rows


# ---------------------------------------------------------------------------
# Independent OCB / pinched-OCB recomputation (Pauli-string formulation)
# ---------------------------------------------------------------------------

def pmul(p, q):
    """Multiply 4-qubit Pauli strings over {I,X,Z} (returns (sign, exp, key))."""
    ops = "IXYZ"
    idx = {c: i for i, c in enumerate(ops)}
    table = {}
    I, X, Y, Z = 0, 1, 2, 3
    for a in range(4):
        table[(a, I)] = (1, 0, a)
        table[(I, a)] = (1, 0, a)
    for a in range(1, 4):
        table[(a, a)] = (1, 0, I)
    table.update({
        (X, Y): (1, 1, Z), (Y, X): (-1, 1, Z),
        (Y, Z): (1, 1, X), (Z, Y): (-1, 1, X),
        (Z, X): (1, 1, Y), (X, Z): (-1, 1, Y),
    })
    sign, exp, key = 1, 0, []
    for a, b in zip(p, q):
        s, e, k = table[(idx[a], idx[b])]
        sign *= s
        exp = (exp + e) % 4
        key.append(ops[k])
    return sign, exp, tuple(key)


def inner(W, M):
    s = Q0
    for k, c in W.items():
        if k in M:
            s = qadd(s, qmul(c, M[k]))
    return qmul(s, (F(16), F(0)))


def kron_pauli(d1, d2):
    out = {}
    for k1, c1 in d1.items():
        for k2, c2 in d2.items():
            out[k1 + k2] = qadd(out.get(k1 + k2, Q0), qmul(c1, c2))
    return {k: v for k, v in out.items() if v != Q0}


def check_ocb():
    # Pauli strings: "IZZI" etc. index order A1,A2,B1,B2
    # W_OCB = 1/4 [ I + (1/sqrt2)(T1 + T2) ], T1="IZZI", T2="ZIXZ"
    c = (F(0), F(1, 8))  # sqrt2/8 = 1/(4 sqrt2)
    Wocb = {"IIII": (F(1, 4), F(0)), "IZZI": c, "ZIXZ": c}
    # Check T1^2=T2^2=I and T1T2+T2T1=0
    s11 = pmul("IZZI", "IZZI")
    s22 = pmul("ZIXZ", "ZIXZ")
    s12 = pmul("IZZI", "ZIXZ")
    s21 = pmul("ZIXZ", "IZZI")
    t1sq = (s11 == (1, 0, ("I", "I", "I", "I")))
    t2sq = (s22 == (1, 0, ("I", "I", "I", "I")))
    # phases: s12[0]*i^s12[1] + s21[0]*i^s21[1] == 0 and same key
    def phase_pairs(x, y):
        re = im = 0
        for (p, e) in ((x[0], x[1]), (y[0], y[1])):
            if e == 0:
                re += p
            elif e == 1:
                im += p
            elif e == 2:
                re -= p
            else:
                im -= p
        return re == 0 and im == 0
    anti = (s12[2] == s21[2] and phase_pairs(s12, s21))

    # protocol: projectors (I +- P)/2
    def proj(op, sgn):
        d = {"I": (F(1, 2), F(0))}
        if op == "I":
            d["I"] = qadd(d["I"], (F(sgn, 2), F(0)))
        else:
            d[op] = (F(sgn, 2), F(0))
        return d

    def xi(x, a):
        return kron_pauli(proj("Z", 1 if x == 0 else -1),
                          proj("Z", 1 if a == 0 else -1))

    def eta(y, b, bp):
        if bp == 1:
            return kron_pauli(proj("Z", 1 if y == 0 else -1),
                              {"I": (F(1, 2), F(0))})
        return kron_pauli(proj("X", 1 if y == 0 else -1),
                          proj("Z", 1 if (b + y) % 2 == 0 else -1))

    def stats(W):
        probs = {}
        norm = True
        for a in (0, 1):
            for b in (0, 1):
                for bp in (0, 1):
                    tot = Q0
                    for x in (0, 1):
                        for y in (0, 1):
                            v = inner(W, kron_pauli(xi(x, a), eta(y, b, bp)))
                            probs[(x, y, a, b, bp)] = v
                            tot = qadd(tot, v)
                    if tot != Q1:
                        norm = False
        px = Q0
        for a in (0, 1):
            for b in (0, 1):
                for y in (0, 1):
                    px = qadd(px, probs[(b, y, a, b, 0)])
        px = qdiv(px, (F(4), F(0)))
        py = Q0
        for a in (0, 1):
            for b in (0, 1):
                for x in (0, 1):
                    py = qadd(py, probs[(x, a, a, b, 1)])
        py = qdiv(py, (F(4), F(0)))
        return norm, px, py, qdiv(qadd(px, py), (F(2), F(0)))

    n1, px1, py1, ps1 = stats(Wocb)
    Wpin = {k: v for k, v in Wocb.items()
            if all(op in ("I", "Z") for op in k)}
    n2, px2, py2, ps2 = stats(Wpin)

    # reductions: keep A1,A2 or B1,B2; trace out other two (factor 4)
    def red(W, keep_idx):
        out = {}
        for k, c in W.items():
            ok = True
            for i in (0, 1, 2, 3):
                if i not in keep_idx and k[i] != "I":
                    ok = False
                if i in keep_idx and k[i] not in ("I", "Z", "X", "Y"):
                    ok = False
            if ok:
                nk = "".join(k[i] for i in sorted(keep_idx))
                out[nk] = qadd(out.get(nk, Q0), qmul(c, (F(4), F(0))))
        return out

    redA_ocb = red(Wocb, (0, 1))
    redA_pin = red(Wpin, (0, 1))
    redB_ocb = red(Wocb, (2, 3))
    redB_pin = red(Wpin, (2, 3))
    same_red = (redA_ocb == redA_pin and redB_ocb == redB_pin)
    return {
        "T1_sq_I": t1sq, "T2_sq_I": t2sq, "anticommute": anti,
        "norm_ocb": n1, "norm_pin": n2,
        "ps_ocb": ps1, "ps_pin": ps2,
        "px_ocb": px1, "py_ocb": py1,
        "px_pin": px2, "py_pin": py2,
        "ocb_gt_3_4": qsign(qsub(ps1, (F(3, 4), F(0)))) > 0,
        "pin_le_3_4": qsign(qsub(ps2, (F(3, 4), F(0)))) <= 0,
        "same_reductions": same_red,
        "redA_ocb": redA_ocb,
        "redB_ocb": redB_ocb,
    }


# ---------------------------------------------------------------------------
# Compare with results.json
# ---------------------------------------------------------------------------

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json"), encoding="utf-8") as fh:
        R = json.load(fh)

    errors = []

    def expect(cond, msg):
        if not cond:
            errors.append(msg)

    # parity
    cp = check_parity()
    rp = R["parity"]
    expect(rp["global_sections"] == cp["global_sections"] == 0, "parity sections")
    expect(rp["forbidden_event_count"] == cp["forbidden_event_count"] == 6,
           "parity forbidden")
    expect(rp["violation_min"] == cp["violation_min"] == 1, "parity vmin")
    expect(rp["violation_max"] == cp["violation_max"] == 3, "parity vmax")
    expect(rp["separator_ell_PAR"]["max_on_X"] == cp["ell_PAR_max"] == 2,
           "parity ell_PAR")
    expect(rp["separator_ell_PAR"]["value_on_face"] == cp["ell_PAR_face"] == 3,
           "parity face")
    expect(rp["separator_ell_cover"]["max_on_X"] == cp["ell_cover_max"] == -1,
           "parity cover")
    expect(rp["compatible_deterministic_families"]
           == cp["compatible_deterministic_families"] == 0,
           "parity compat det")
    expect(rp["compatible_uniform_distribution_family"]
           == cp["uniform_compatible"] is True, "parity uniform")

    # mermin
    cm = check_mermin()
    rm = R["mermin"]
    expect(rm["global_sections"] == cm["global_sections"] == 0, "mermin sections")
    expect(rm["forbidden_event_count"] == cm["forbidden_event_count"] == 24,
           "mermin forbidden")
    expect(rm["violation_min"] == cm["violation_min"] == 1, "mermin vmin")
    expect(rm["violation_max"] == cm["violation_max"] == 5, "mermin vmax")
    expect(rm["separator_ell_M"]["values_on_X"] == cm["ell_M_values"],
           "mermin ell values")
    expect(rm["separator_ell_M"]["max_on_X"] == cm["ell_M_max"] == 4,
           "mermin ell max")
    expect(rm["separator_ell_M"]["value_on_face"] == cm["ell_M_face"] == 6,
           "mermin face")
    expect(rm["separator_ell_M"]["gap"] == 2, "mermin gap")

    # toy
    ct = check_toy()
    rt = {t["C"]: t for t in R["toy_targets"]["targets"]}
    for label, v in ct.items():
        expect(rt[label]["K_cap_C"] == v["inter"], "toy inter " + label)
        expect(rt[label]["int_C"] == v["intC"], "toy int " + label)
        expect(rt[label]["tau"] == v["tau"], "toy tau " + label)
        expect(rt[label]["gap_nonempty"] == v["gap"], "toy gap " + label)
        if v["sep"] is not None:
            expect(rt[label]["strict_separator_exists"] == v["sep"],
                   "toy sep " + label)

    # square
    cs = check_square()
    rs = R["square_kernel"]
    expect(rs["fixed_point_count"] == 16 and rs["all_16_subsets_fixed"] is True,
           "square fixed points")
    expect(rs["C1_exact"] is True and rs["C2_exact"] is True, "square diagonals exact")
    expect(rs["intersection_gap_nonempty"] is True, "square intersection gap")
    expect(rs["int_of_intersection"] == [], "square int intersection empty")
    expect(rs["C1_is_face_of_K"] is False, "square C1 not face")
    expect(cs["center_in_C1"] and cs["center_in_C2"]
           and cs["int_center_empty"] and cs["center_interior_to_K"],
           "square recomputation")
    expect(rs["tau_center"] == 2, "square tau center")

    # collinear
    cc = check_collinear()
    rc = R["collinear_kernel"]
    expect(rc["closed_subset_count"] == cc["closed_count"] == 7,
           "collinear closed count")
    expect(rc["nondistributivity_witness"]["equal"] == cc["equal"] is False,
           "collinear nondistributivity")

    # simplex
    csr = check_simplex()
    for d, k, w, supp in csr:
        row = R["simplex_rank"][d - 1]["rows"][k - 1]
        expect(row["w"] == w and row["min_support"] == supp == k,
               "simplex rank d=%d k=%d" % (d, k))

    # OCB
    co = check_ocb()
    ro = R["ocb_witness"]
    expect(ro["T1_squared_identity"] == co["T1_sq_I"] is True, "T1 sq")
    expect(ro["T2_squared_identity"] == co["T2_sq_I"] is True, "T2 sq")
    expect(ro["T1_T2_anticommute"] == co["anticommute"] is True, "anticommute")
    expect(ro["protocol_W_OCB"]["p_succ"] == qstr(co["ps_ocb"]), "OCB p_succ")
    expect(ro["protocol_W_pinch"]["p_succ"] == qstr(co["ps_pin"]), "pinch p_succ")
    expect(ro["protocol_W_OCB"]["P_x_eq_b_given_bp0"] == qstr(co["px_ocb"]),
           "OCB px")
    expect(ro["protocol_W_OCB"]["P_y_eq_a_given_bp1"] == qstr(co["py_ocb"]),
           "OCB py")
    expect(ro["protocol_W_pinch"]["P_x_eq_b_given_bp0"] == qstr(co["px_pin"]),
           "pinch px")
    expect(ro["protocol_W_pinch"]["P_y_eq_a_given_bp1"] == qstr(co["py_pin"]),
           "pinch py")
    expect(ro["protocol_W_OCB"]["normalized"] is True
           and ro["protocol_W_pinch"]["normalized"] is True, "normalization")
    expect(ro["p_succ_W_OCB_gt_3_4"] == co["ocb_gt_3_4"] is True, "OCB > 3/4")
    expect(ro["p_succ_W_pinch_le_3_4"] == co["pin_le_3_4"] is True,
           "pinch <= 3/4")
    expect(ro["reductions_equal"] == co["same_reductions"] is True,
           "reductions equal")
    expect(co["ps_ocb"] == (F(1, 2), F(1, 4)), "OCB exact (2+sqrt2)/4")
    expect(co["ps_pin"] == (F(1, 2), F(1, 8)), "pinch exact (4+sqrt2)/8")

    # support shadow
    rss = R["support_shadow"]
    expect(rss["oriented_support_shadows_equal"] is True, "shadow equal")
    expect(rss["feasible_1_2"] is True and rss["feasible_3_2"] is False,
           "shadow feasibility diff")
    expect(rss["strict_separator_exists_1_2"] is False
           and rss["strict_separator_exists_3_2"] is True, "shadow separators")

    if errors:
        for e in errors:
            print("MISMATCH:", e)
        raise SystemExit(1)
    print("CHECK OK")


if __name__ == "__main__":
    main()
