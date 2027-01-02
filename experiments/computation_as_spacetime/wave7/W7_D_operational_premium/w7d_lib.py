"""Wave-7 W7-D -- Operational factorization premium beyond fixed R.

Self-contained stdlib-only core.  Declared semantics = strict functional-chart
semantics of Wave-5 T11 section 1 / Wave-6 W6-A / Round-34 core.py, generalized
to k components and proper-subset action participation (parts[a] subset of
{0,...,k-1}, nonempty).  k=2 with parts[a]={0,1} for every a recovers W6-A.

Spec S = (R, A, k, parts, masks, step, outputs, q0):
  Q = {0,...,R-1}; masks[q] bitmask of actions in m(q); step[q][a] in Q for
  a in m(q) (disabled actions stutter: step[q][a]=q); outputs[q][i] local
  output label of component i.

Realization: local states S_i with n_i states, distinct nonempty supports
X^{(i)}_s subset of Q (bitmasks) output-constant for component i and covering
Q, initial support index 0 containing q0; local transitions delta_i defined
exactly on the ready set
    R^{(i)}_s = union_{q in X^{(i)}_s} (m(q) cap A_i),
where A_i = {a : i in parts[a]}; images satisfy sigma_a(X) subseteq target
support, where sigma_a(X) = {step(q,a) : q in X, a in m(q)}.
Reachable set of local-state tuples R_rho subseteq S_0 x ... x S_{k-1}
generated from the initial tuple under enabled actions, with a FUNCTIONAL
chart map rho : R_rho -> Q satisfying:
  (support)     rho(tuple) in intersection_i X^{(i)}_{tuple_i};
  (guard)       for every action a: a in m(q) iff for all i in parts[a],
                a in R^{(i)}_{tuple_i};
  (refinement)  for a in m(q): for all i in parts[a], delta_i is defined,
                tuple' = tuple with those coordinates updated; tuple' in R_rho
                and rho(tuple') = step(q,a);
  (init)        initial tuple maps to q0;
  (exact)       X^{(i)}_s is exactly the set of residuals realised by
                reachable tuples using state s.
Lossless: every residual fibre E_q = rho^{-1}(q) equals the Cartesian box
prod_i A^{(i)}_q, where A^{(i)}_q = {s : q in X^{(i)}_s}.

All results in the W7-D note are finite exact statements about this class.
"""
from __future__ import annotations

from collections import deque
from itertools import product

# ---------------------------------------------------------------------------
# Exact Round-34 block data (provenance: experiments/round26_round32/
# counterexample.py and round34/data; re-verified in W6-A and here).
# ---------------------------------------------------------------------------
R34_MASKS = (126, 62, 62, 94, 94, 30, 31)
R34_STEP = (
    (0, 1, 2, 3, 4, 0, 0),
    (1, 1, 1, 5, 6, 0, 1),
    (2, 2, 2, 5, 5, 2, 2),
    (3, 5, 5, 3, 3, 3, 3),
    (4, 6, 5, 4, 4, 4, 0),
    (5, 5, 5, 5, 5, 5, 5),
    (6, 6, 6, 6, 6, 6, 6),
)
R34_OUT = ((1, 1), (0, 1), (0, 1), (1, 0), (1, 0), (0, 0), (0, 0))

U_F0 = (25, 36, 98)
U_F1 = (7, 40, 112)
U_T0 = ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1))
U_T1 = ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))

L63_F0 = (1, 2, 8, 16, 64, 36)
L63_F1 = (7, 40, 112)
L63_T0 = ((-1, -1, -1, -1, 4, -1), (1, 1, 5, 4, 4, 5), (5, 1, 5, 5, 4, 5),
          (2, 5, 2, 3, 4, 5), (3, 4, 2, 3, 4, 5), (0, 0, -1, -1, -1, 5),
          (0, -1, 2, 0, -1, -1))
L63_T1 = ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))

L36_F0 = (25, 36, 98)
L36_F1 = (1, 2, 4, 16, 64, 40)
L36_T0 = ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1))
L36_T1 = ((-1, -1, -1, -1, 4, -1), (1, 1, 2, 4, 4, 5), (2, 1, 2, 5, 4, 5),
          (5, 5, 5, 3, 4, 5), (3, 4, 5, 3, 4, 5), (0, 0, 2, -1, -1, -1),
          (0, -1, -1, 0, -1, 5))


class Spec:
    def __init__(self, R, A, k, parts, masks, step, outputs, q0=0):
        self.R = int(R)
        self.A = int(A)
        self.k = int(k)
        self.parts = tuple(frozenset(p) for p in parts)
        self.masks = [int(x) for x in masks]
        self.step = [list(r) for r in step]
        self.outputs = [tuple(o) for o in outputs]
        self.q0 = int(q0)

    def actmask(self, comp):
        b = 0
        for a in range(self.A):
            if comp in self.parts[a]:
                b |= 1 << a
        return b


def two_comp_spec(R, A, masks, step, outputs, q0=0):
    return Spec(R, A, 2, tuple(frozenset({0, 1}) for _ in range(A)),
                masks, step, outputs, q0)


def r34_spec():
    return two_comp_spec(7, 7, R34_MASKS, R34_STEP, R34_OUT, 0)


def enabled(spec, q, a):
    return (spec.masks[q] >> a) & 1


def output_constant(spec, comp, X):
    vals = {spec.outputs[q][comp] for q in range(spec.R) if (X >> q) & 1}
    return len(vals) <= 1


def sigma(spec, X, a):
    """sigma_a(X) = {step(q,a) : q in X, a in m(q)} as a bitmask."""
    b = 0
    for q in range(spec.R):
        if ((X >> q) & 1) and ((spec.masks[q] >> a) & 1):
            b |= 1 << spec.step[q][a]
    return b


def residual_reachable(spec):
    seen = {spec.q0}
    dq = deque([spec.q0])
    while dq:
        q = dq.popleft()
        for a in range(spec.A):
            if enabled(spec, q, a):
                nq = spec.step[q][a]
                if nq not in seen:
                    seen.add(nq)
                    dq.append(nq)
    return seen


def ready_mask(spec, comp, X):
    am = spec.actmask(comp)
    b = 0
    for q in range(spec.R):
        if (X >> q) & 1:
            b |= spec.masks[q] & am
    return b


def verify(spec, supps, trans, lossless=False):
    """Strict functional-chart verifier for k components / proper-subset parts.

    supps: list/tuple of k tuples of support bitmasks (index 0 = initial).
    trans: dict (comp, state, action) -> target state.
    Returns dict(ok, errors, pairs (reachable tuples), join_loss, per_q_loss).
    """
    errs = []
    k, R, A = spec.k, spec.R, spec.A
    allm = (1 << R) - 1
    supps = [tuple(s) for s in supps]
    if len(supps) != k:
        return {"ok": False, "errors": ["wrong_component_count"], "pairs": 0,
                "join_loss": None, "per_q_loss": None}
    for i in range(k):
        if len(set(supps[i])) != len(supps[i]):
            errs.append(f"duplicate_support_{i}")
        u = 0
        for s, X in enumerate(supps[i]):
            if X == 0:
                errs.append(f"empty_support_{i}_{s}")
            if X & ~allm:
                errs.append(f"support_out_of_range_{i}_{s}")
            u |= X
            if not output_constant(spec, i, X):
                errs.append(f"output_not_constant_{i}_{s}")
        if u != allm:
            errs.append(f"cover_fail_{i}")
        if not supps[i]:
            errs.append(f"no_state_{i}")
        elif not ((supps[i][0] >> spec.q0) & 1):
            errs.append(f"init_support_fail_{i}")
    ready = [[ready_mask(spec, i, X) for X in supps[i]] for i in range(k)]
    for i in range(k):
        am = spec.actmask(i)
        for s, X in enumerate(supps[i]):
            for a in range(A):
                if not ((am >> a) & 1):
                    continue
                key = (i, s, a)
                is_ready = bool((ready[i][s] >> a) & 1)
                if is_ready:
                    if key not in trans:
                        errs.append(f"missing_transition_{i}_{s}_{a}")
                        continue
                    t = trans[key]
                    if not (0 <= t < len(supps[i])):
                        errs.append(f"bad_target_{i}_{s}_{a}")
                        continue
                    Y = sigma(spec, X, a)
                    if Y & ~supps[i][t]:
                        errs.append(f"target_not_containing_image_{i}_{s}_{a}")
                else:
                    if key in trans:
                        errs.append(f"transition_defined_when_not_ready_{i}_{s}_{a}")
    init = tuple(0 for _ in range(k))
    tuple_to_q = {init: spec.q0}
    seen_tuples = {init}
    dq = deque([init])
    missing_guard = 0
    while dq:
        tup = dq.popleft()
        q = tuple_to_q[tup]
        for i in range(k):
            if not ((supps[i][tup[i]] >> q) & 1):
                errs.append(f"support_containment_fail_{q}_{tup}")
        for a in range(A):
            parts_a = spec.parts[a]
            enabled_here = all(bool((ready[i][tup[i]] >> a) & 1) for i in parts_a)
            if enabled_here != bool((spec.masks[q] >> a) & 1):
                errs.append(f"guard_fail_{q}_{tup}_{a}")
            if not ((spec.masks[q] >> a) & 1):
                continue
            nt = list(tup)
            ok_step = True
            for i in parts_a:
                key = (i, tup[i], a)
                if key not in trans:
                    missing_guard += 1
                    ok_step = False
                    break
                nt[i] = trans[key]
            if not ok_step:
                continue
            nt = tuple(nt)
            nq = spec.step[q][a]
            if nt in tuple_to_q and tuple_to_q[nt] != nq:
                errs.append(f"nonfunctional_chart_{nt}_{tuple_to_q[nt]}_vs_{nq}")
            else:
                tuple_to_q.setdefault(nt, nq)
            for i in range(k):
                if not ((supps[i][nt[i]] >> nq) & 1):
                    errs.append(f"target_containment_fail_{q}_{tup}_{a}")
            if nt not in seen_tuples:
                seen_tuples.add(nt)
                dq.append(nt)
    # exact support projection: X^{(i)}_s = residuals realised by tuples using s
    for i in range(k):
        for s, X in enumerate(supps[i]):
            realized = 0
            for tup, q in tuple_to_q.items():
                if tup[i] == s:
                    realized |= 1 << q
            if realized != X:
                errs.append(f"exact_projection_fail_{i}_{s}")
    join_loss = 0
    per_q_loss = []
    for q in range(R):
        E = {tup for tup, qq in tuple_to_q.items() if qq == q}
        Aq = [{s for s, X in enumerate(supps[i]) if (X >> q) & 1} for i in range(k)]
        box = set(product(*Aq))
        loss = len(box - E)
        join_loss += loss
        per_q_loss.append(loss)
        if lossless and E != box:
            errs.append(f"lossy_fiber_{q}")
        for i in range(k):
            if {t[i] for t in E} != Aq[i]:
                errs.append(f"projection{i}_fail_{q}")
    return {"ok": len(errs) == 0, "errors": errs[:20], "pairs": len(tuple_to_q),
            "join_loss": join_loss, "per_q_loss": per_q_loss}


def witness_tables_to_trans(tables, offs):
    """Convert per-component [action][state]->target tables (-1 undefined)."""
    trans = {}
    for i, Ti in enumerate(tables):
        off = offs[i]
        for a, row in enumerate(Ti):
            for st, tgt in enumerate(row):
                if tgt >= 0:
                    trans[(i, off + st, a)] = off + tgt
    return trans


def r34_witnesses():
    out = {}
    for name, F0, F1, T0, T1, lossless in (
        ("unrestricted_3_3", U_F0, U_F1, U_T0, U_T1, False),
        ("lossless_6_3", L63_F0, L63_F1, L63_T0, L63_T1, True),
        ("lossless_3_6", L36_F0, L36_F1, L36_T0, L36_T1, True),
    ):
        trans = witness_tables_to_trans((T0, T1), (0, 0))
        out[name] = (((tuple(F0), tuple(F1))), trans, lossless)
    return out


def incidence(supps):
    """Total support incidences sum_i sum_s |X^{(i)}_s|."""
    return sum(bin(X).count("1") for comp in supps for X in comp)


# ---------------------------------------------------------------------------
# Composite family S_m (m connector-linked R34 blocks), k=2 all-shared.
# ---------------------------------------------------------------------------
def build_composite(m):
    R = 7 * m
    A_internal = 7 * m
    nconn = max(0, m - 1)
    A = A_internal + nconn
    masks = [0] * R
    step = [[q for _ in range(A)] for q in range(R)]
    outputs = [None] * R
    for b in range(m):
        for l in range(7):
            q = 7 * b + l
            masks[q] = R34_MASKS[l] << (7 * b)
            if l == 0 and b < m - 1:
                masks[q] |= 1 << (A_internal + b)
            outputs[q] = (b * 2 + R34_OUT[l][0], b * 2 + R34_OUT[l][1])
            for j in range(7):
                if (R34_MASKS[l] >> j) & 1:
                    step[q][7 * b + j] = 7 * b + R34_STEP[l][j]
                else:
                    step[q][7 * b + j] = q
            for cc in range(nconn):
                step[q][A_internal + cc] = q
            if l == 0 and b < m - 1:
                step[q][A_internal + b] = 7 * (b + 1)
    return two_comp_spec(R, A, masks, step, outputs, 0)


def shift_support(local_mask, block):
    off = 7 * block
    out = 0
    for l in range(7):
        if (local_mask >> l) & 1:
            out |= 1 << (off + l)
    return out


def composite_witness(m, orientations):
    assert len(orientations) == m
    spec = build_composite(m)
    n0s = [{"u": 3, "63": 6, "36": 3}[o] for o in orientations]
    n1s = [{"u": 3, "63": 3, "36": 6}[o] for o in orientations]
    supps0, supps1 = [], []
    trans = {}
    off0 = off1 = 0
    for b, o in enumerate(orientations):
        if o == "u":
            F0, F1, T = U_F0, U_F1, (U_T0, U_T1)
        elif o == "63":
            F0, F1, T = L63_F0, L63_F1, (L63_T0, L63_T1)
        else:
            F0, F1, T = L36_F0, L36_F1, (L36_T0, L36_T1)
        supps0.extend(shift_support(X, b) for X in F0)
        supps1.extend(shift_support(Y, b) for Y in F1)
        for i in range(2):
            Ti = T[i]
            off = off0 if i == 0 else off1
            for a in range(7):
                for st in range(len(Ti[a])):
                    tgt = Ti[a][st]
                    if tgt >= 0:
                        trans[(i, off + st, 7 * b + a)] = off + tgt
        if b < m - 1:
            c = 7 * m + b
            trans[(0, off0, c)] = off0 + n0s[b]
            trans[(1, off1, c)] = off1 + n1s[b]
        off0 += n0s[b]
        off1 += n1s[b]
    return two_comp_spec_with_connectors(spec, m), (tuple(supps0), tuple(supps1)), trans


def two_comp_spec_with_connectors(spec, m):
    """Rebuild parts for the composite spec (all actions shared by {0,1})."""
    return Spec(spec.R, spec.A, 2, tuple(frozenset({0, 1}) for _ in range(spec.A)),
                spec.masks, spec.step, spec.outputs, spec.q0)


def composite_unrestricted_witness(m):
    return composite_witness(m, ["u"] * m)


def composite_lossless_witness(m):
    k = m // 2
    return composite_witness(m, ["63"] * k + ["36"] * (m - k))


def composite_profiles(m):
    k = m // 2
    pl_peak = max(3 * m + 3 * k, 6 * m - 3 * k)
    return {
        "R": 7 * m, "A": 8 * m - 1,
        "unrestricted_min_peak": 3 * m, "unrestricted_min_total": 6 * m,
        "lossless_min_peak": pl_peak, "lossless_min_total": 9 * m,
        "peak_premium": pl_peak - 3 * m, "total_premium": 9 * m - 6 * m,
        "spec_size": 7 * m + (8 * m - 1) + 2 * m + 2 * m,
    }


# ---------------------------------------------------------------------------
# Tensor product (k=2 all-shared), as in W6-A.
# ---------------------------------------------------------------------------
def tensor_spec(s1, s2):
    R1, A1, R2, A2 = s1.R, s1.A, s2.R, s2.A
    R, A = R1 * R2, A1 * A2

    def idx(q1, q2):
        return q1 * R2 + q2

    masks, step, outputs = [], [], []
    for q1 in range(R1):
        for q2 in range(R2):
            q = idx(q1, q2)
            m = 0
            for a1 in range(A1):
                if not enabled(s1, q1, a1):
                    continue
                for a2 in range(A2):
                    if enabled(s2, q2, a2):
                        m |= 1 << (a1 * A2 + a2)
            masks.append(m)
            row = []
            for a in range(A):
                a1, a2 = divmod(a, A2)
                if enabled(s1, q1, a1) and enabled(s2, q2, a2):
                    row.append(idx(s1.step[q1][a1], s2.step[q2][a2]))
                else:
                    row.append(q)
            step.append(row)
            outputs.append(((s1.outputs[q1][0], s2.outputs[q2][0]),
                            (s1.outputs[q1][1], s2.outputs[q2][1])))
    return two_comp_spec(R, A, masks, step, outputs, 0)


def product_support(X, Y, s1, s2):
    b = 0
    for q1 in range(s1.R):
        if (X >> q1) & 1:
            for q2 in range(s2.R):
                if (Y >> q2) & 1:
                    b |= 1 << (q1 * s2.R + q2)
    return b


def tensor_witness(s1, s2, F01, F11, T1, F02, F12, T2):
    supps0 = tuple(product_support(X, Y, s1, s2) for X in F01 for Y in F02)
    supps1 = tuple(product_support(X, Y, s1, s2) for X in F11 for Y in F12)
    n01, n11 = len(F01), len(F11)
    n02, n12 = len(F02), len(F12)
    trans = {}
    for i in range(2):
        TA, TB = T1[i], T2[i]
        nA = n01 if i == 0 else n11
        nB = n02 if i == 0 else n12
        for sA in range(nA):
            for sB in range(nB):
                st = sA * nB + sB
                for a1 in range(s1.A):
                    for a2 in range(s2.A):
                        tA = TA[a1][sA] if a1 < len(TA) else -1
                        tB = TB[a2][sB] if a2 < len(TB) else -1
                        if tA >= 0 and tB >= 0:
                            trans[(i, st, a1 * s2.A + a2)] = tA * nB + tB
    return (supps0, supps1), trans


# ---------------------------------------------------------------------------
# Constant-map class on k components (full masks, constant outputs).
# ---------------------------------------------------------------------------
def constant_map_spec_k(R, k):
    A = R
    parts = tuple(frozenset(range(k)) for _ in range(A))  # all-shared
    masks = [(1 << R) - 1] * R
    step = [[j for j in range(R)] for _ in range(R)]
    outputs = [tuple(0 for _ in range(k)) for _ in range(R)]
    return Spec(R, A, k, parts, masks, step, outputs, 0)


def ceil_sqrt(n):
    import math
    r = math.isqrt(n)
    return r if r * r == n else r + 1


def ceil_kth_root(n, k):
    if k == 1:
        return n
    lo, hi = 1, n
    while lo < hi:
        mid = (lo + hi) // 2
        if mid ** k >= n:
            hi = mid
        else:
            lo = mid + 1
    return lo


def min_sum_dims(R, k, cap=None):
    """exact min of sum(n_i) over positive integers with prod n_i >= R, and
    a minimizing tuple (nondecreasing).  DP with product capped at R."""
    # dp over components: dict capped_product -> (sum, tuple)
    dp = {1: (0, ())}
    for _ in range(k):
        ndp = {}
        for p, (s, tup) in dp.items():
            for n in range(1, R + 1):
                cp = min(R, p * n)
                ns = s + n
                if cp not in ndp or ns < ndp[cp][0]:
                    ndp[cp] = (ns, tup + (n,))
        dp = ndp
    best = dp[R]
    return best[0], tuple(sorted(best[1]))


def placement(R, dims):
    """Construct an injective placement of R residuals into prod(dims) cells
    covering every hyperplane, or return None if impossible with R cells.

    Uses the star cover: origin plus axis cells (one per extra hyperplane);
    needs s - k + 1 <= R cells, then fills remaining cells in lex order."""
    import math
    k = len(dims)
    if any(n < 1 for n in dims) or math.prod(dims) < R:
        return None
    if sum(dims) - k + 1 > R:
        return None
    used = set()
    cells = []
    zero = tuple(0 for _ in range(k))
    used.add(zero)
    cells.append(zero)
    for i, n in enumerate(dims):
        for c in range(1, n):
            cell = tuple(c if j == i else 0 for j in range(k))
            if cell not in used:
                used.add(cell)
                cells.append(cell)
    if len(cells) > R:
        return None
    for cell in product(*[range(n) for n in dims]):
        if len(cells) == R:
            break
        if cell not in used:
            used.add(cell)
            cells.append(cell)
    if len(cells) != R:
        return None
    for i, n in enumerate(dims):
        if len({c[i] for c in cells}) != n:
            return None
    return cells


def grid_dims_ok(R, dims):
    return placement(R, tuple(dims)) is not None


def grid_witness_k(spec, dims):
    """Lossless grid realization for constant-map spec on k components.

    dims must admit placement(R, dims).  Supports of component i are the
    hyperplanes coord_i = c; action a_j (constant map to j) sends every
    support of component i to the support containing residual j."""
    k, R, A = spec.k, spec.R, spec.A
    dims = tuple(dims)
    cells = placement(R, dims)
    if cells is None:
        raise ValueError("no valid grid placement for dims")
    also = None
    coords = cells
    supps = []
    look = []
    for i in range(k):
        by = {}
        for q in range(R):
            by[coords[q][i]] = by.get(coords[q][i], 0) | (1 << q)
        supps.append(tuple(by[c] for c in range(dims[i])))
        look.append({q: coords[q][i] for q in range(R)})
    trans = {}
    for i in range(k):
        for st in range(len(supps[i])):
            for a in range(A):
                target = a if a < R else spec.step[0][a]
                trans[(i, st, a)] = look[i][target]
    assert all((supps[i][0] >> spec.q0) & 1 for i in range(k))
    return tuple(supps), trans


def peak_grid_dims(R, k):
    """Dims with max = ceil(R^(1/k)) and product >= R admitting a grid."""
    root = ceil_kth_root(R, k)
    best = None
    for tup in product(range(1, root + 1), repeat=k):
        if 1 in tup and False:
            pass
        if __import__("math").prod(tup) < R:
            continue
        if placement(R, tup) is not None:
            key = (sum(tup), tup)
            if best is None or key < best:
                best = key
    if best is None:
        raise RuntimeError("no peak-optimal grid dims")
    return best[1]


def _compositions_sum(total, k, prefix=()):
    if k == 1:
        yield prefix + (total,)
        return
    for x in range(1, total - k + 2):
        yield from _compositions_sum(total - x, k - 1, prefix + (x,))


def find_grid_dims(R, k):
    """A minimizing-sum dims tuple that admits a grid placement."""
    import math
    from itertools import permutations
    best_sum, d = min_sum_dims(R, k)
    for p in sorted(set(permutations(d))):
        if placement(R, p) is not None:
            return best_sum, p
    total = best_sum + 1
    while total <= k * R:
        for p in _compositions_sum(total, k):
            if math.prod(p) < R:
                continue
            for q in sorted(set(permutations(p))):
                if placement(R, q) is not None:
                    return total, q
        total += 1
    raise RuntimeError("no grid dims found")


def embed_add_inert_allshared(spec2, k):
    """k-component all-shared spec: components 0,1 as spec2, components 2..k-1
    constant output; every action shared by all k components."""
    assert spec2.k == 2
    outputs = [tuple(list(spec2.outputs[q]) + [0] * (k - 2)) for q in range(spec2.R)]
    parts = tuple(frozenset(range(k)) for _ in range(spec2.A))
    return Spec(spec2.R, spec2.A, k, parts, spec2.masks, spec2.step, outputs, spec2.q0)


def embed_add_inert_parts(spec2, k):
    """k-component proper-subset spec: components 0,1 as spec2 (all spec2
    actions have parts[a]={0,1}), components 2..k-1 constant output and in no
    action's part."""
    assert spec2.k == 2
    outputs = [tuple(list(spec2.outputs[q]) + [0] * (k - 2)) for q in range(spec2.R)]
    parts = tuple(frozenset({0, 1}) for _ in range(spec2.A))
    return Spec(spec2.R, spec2.A, k, parts, spec2.masks, spec2.step, outputs, spec2.q0)


def extend_witness_with_inert(spec_k, supps2, trans2):
    """Add one local state per inert component i>=2 with support Q; transitions
    Q -> Q for every participating action (all actions here)."""
    k = spec_k.k
    Qm = (1 << spec_k.R) - 1
    supps = [tuple(supps2[0]), tuple(supps2[1])]
    for i in range(2, k):
        supps.append((Qm,))
    trans = dict(trans2)
    for i in range(2, k):
        for a in range(spec_k.A):
            if i in spec_k.parts[a]:
                trans[(i, 0, a)] = 0
    return tuple(supps), trans


# ---------------------------------------------------------------------------
# Bounded R=4, A=1 filter-level scan helpers (diagnostic only; not a theorem)
# ---------------------------------------------------------------------------
def set_partitions(n):
    def rec(i, blocks):
        if i == n:
            yield tuple(blocks)
            return
        bit = 1 << i
        for j in range(len(blocks)):
            nb = list(blocks)
            nb[j] = nb[j] | bit
            yield from rec(i + 1, nb)
        yield from rec(i + 1, blocks + [bit])
    yield from rec(0, [])
