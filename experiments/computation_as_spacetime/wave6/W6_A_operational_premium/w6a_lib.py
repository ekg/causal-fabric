"""Wave-6 W6-A -- Operational factorization premium at large R.

Self-contained stdlib-only core for the declared deterministic two-component,
all-shared-action transition/mask class of Wave-5 T11 / Round-34.

Declared operational semantics (strict functional-chart reading, matching
Wave-5 T11 section 1 and Round-34 core.py):

  spec S = (R, A, masks, step, outputs, q0)
    Q = {0,...,R-1} residuals; masks[q] bitmask of actions enabled at q;
    step[q][a] in Q for enabled a, disabled actions stutter (step[q][a]=q);
    outputs[q] = (o0,o1) local output labels; all A actions are shared by
    components 0 and 1 (parts[a] = {0,1} for every a).

  realization = profile (n0,n1), distinct nonempty output-constant local
  supports X_s,Y_t subset Q covering Q, deterministic local transition tables
  delta_i (defined exactly on ready sets R_s = union_{q in X_s} m(q) resp. R_t),
  a reachable set of state PAIRS R_rho subset S0 x S1 (generated from the
  initial pair under the product transitions) and a FUNCTIONAL chart map
  rho : R_rho -> Q satisfying:
    (support)      rho(s,t) in X_s cap Y_t;
    (guard)        R_s cap R_t = m(rho(s,t));
    (refinement)   for a in m(q), q=rho(s,t): delta_0(s,a), delta_1(t,a) are
                   both defined, (delta_0(s,a),delta_1(t,a)) in R_rho and
                   rho(delta_0(s,a),delta_1(t,a)) = step(q,a);
    (init)         initial pair (0,0) maps to q0;
    (exact)        X_s is exactly the set of residuals realised by reachable
                   pairs using s; similarly Y_t.
  Lossless means every residual fiber E_q = {(s,t) in R_rho : rho(s,t)=q}
  equals the Cartesian box A_q x B_q, A_q={s: q in X_s}, B_q={t: q in Y_t}.

IMPORTANT CORRECTION (documented in the note): the Wave-5 R12 experiment.py
`verify` does not check that a state pair (s,t) receives a single residual
(i.e. it does not enforce functionality of rho on pairs).  This module enforces
it; the Round-34 core.py `complete_lossless_search_for` already enforces it via
its qmap check.  All witnesses here are checked with the functional condition.
"""
from __future__ import annotations

from collections import deque
from itertools import combinations

# ---------------------------------------------------------------------------
# Exact Round-34 data (provenance: experiments/round26_round32/counterexample.py
# and round34/data/synthesis_certificate.json; re-verified here)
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

# Round-34 unrestricted (3,3) witness (supports local bitmasks, transition
# tables [comp][action][local_state], -1 = undefined).
U_F0 = (25, 36, 98)          # {0,3,4}, {2,5}, {1,5,6}
U_F1 = (7, 40, 112)          # {0,1,2}, {3,5}, {4,5,6}
U_T0 = ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1))
U_T1 = ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))

# Round-34 lossless (6,3) witness.
L63_F0 = (1, 2, 8, 16, 64, 36)   # {0},{1},{3},{4},{6},{2,5}
L63_F1 = (7, 40, 112)            # {0,1,2},{3,5},{4,5,6}
L63_T0 = ((-1, -1, -1, -1, 4, -1), (1, 1, 5, 4, 4, 5), (5, 1, 5, 5, 4, 5),
          (2, 5, 2, 3, 4, 5), (3, 4, 2, 3, 4, 5), (0, 0, -1, -1, -1, 5),
          (0, -1, 2, 0, -1, -1))
L63_T1 = ((-1, -1, 2), (0, 1, 2), (0, 1, 2), (1, 1, 2), (2, 1, 2), (0, -1, -1), (0, 1, 0))

# Round-34 lossless (3,6) witness (component-swapped copy).
L36_F0 = (25, 36, 98)
L36_F1 = (1, 2, 4, 16, 64, 40)   # {0},{1},{2},{4},{6},{3,5}
L36_T0 = ((-1, -1, 2), (2, 1, 2), (1, 1, 2), (0, 1, 2), (0, 1, 2), (0, 1, 0), (0, -1, -1))
L36_T1 = ((-1, -1, -1, -1, 4, -1), (1, 1, 2, 4, 4, 5), (2, 1, 2, 5, 4, 5),
          (5, 5, 5, 3, 4, 5), (3, 4, 5, 3, 4, 5), (0, 0, 2, -1, -1, -1),
          (0, -1, -1, 0, -1, 5))


class Spec:
    def __init__(self, R, A, masks, step, outputs, q0=0):
        self.R = R
        self.A = A
        self.masks = list(masks)
        self.step = [list(r) for r in step]
        self.outputs = [tuple(o) for o in outputs]
        self.q0 = q0


def r34_spec():
    return Spec(7, 7, R34_MASKS, R34_STEP, R34_OUT, 0)


def enabled(spec, q, a):
    return (spec.masks[q] >> a) & 1


def action_mask(spec, a):
    b = 0
    for q in range(spec.R):
        if enabled(spec, q, a):
            b |= 1 << q
    return b


def output_constant(spec, comp, X):
    vals = {spec.outputs[q][comp] for q in range(spec.R) if (X >> q) & 1}
    return len(vals) == 1


def ready_mask(spec, X):
    b = 0
    for q in range(spec.R):
        if (X >> q) & 1:
            b |= spec.masks[q]
    return b


def sigma(spec, X, a):
    """sigma_a(X) = {step(q,a): q in X, a in m(q)} as a bitmask."""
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


def verify_realization(spec, supps, trans, lossless=False):
    """Strict T11/R34 realization verifier.

    supps is a pair of tuples of bitmasks (local supports, initial support at
    index 0 of each tuple); trans maps (comp, state, action) -> target state.
    Returns dict with ok, errors, pairs, triples, pair_to_q, join_loss.
    """
    errs = []
    n0, n1 = len(supps[0]), len(supps[1])
    R = spec.R
    allm = (1 << R) - 1
    for i in range(2):
        if len(set(supps[i])) != len(supps[i]):
            errs.append(f"duplicate_support_{i}")
        u = 0
        for s, X in enumerate(supps[i]):
            if X == 0:
                errs.append(f"empty_support_{i}")
            if X & ~allm:
                errs.append(f"support_out_of_range_{i}")
            u |= X
            if not output_constant(spec, i, X):
                errs.append(f"output_not_constant_{i}_{s}")
        if u != allm:
            errs.append(f"cover_fail_{i}")
        if not ((supps[i][0] >> spec.q0) & 1):
            errs.append(f"init_support_fail_{i}")
        for X in supps[i]:
            for a in range(spec.A):
                Y = sigma(spec, X, a)
                if Y and not any((Y & ~Z) == 0 for Z in supps[i]):
                    errs.append(f"target_closure_fail_{i}_{a}")
    ready = [[ready_mask(spec, X) for X in supps[i]] for i in range(2)]
    # readiness-definedness and image containment for all local states/actions
    for i in range(2):
        for s, X in enumerate(supps[i]):
            for a in range(spec.A):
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
    # reachable pairs with functional chart map on pairs
    pair_to_q = {(0, 0): spec.q0}
    seen = {(spec.q0, 0, 0)}
    dq = deque([(spec.q0, 0, 0)])
    while dq:
        q, s0, s1 = dq.popleft()
        X0, X1 = supps[0][s0], supps[1][s1]
        if not ((X0 >> q) & 1 and (X1 >> q) & 1):
            errs.append(f"support_containment_fail_{q}_{s0}_{s1}")
        for a in range(spec.A):
            r0 = bool((ready[0][s0] >> a) & 1)
            r1 = bool((ready[1][s1] >> a) & 1)
            if (r0 and r1) != bool((spec.masks[q] >> a) & 1):
                errs.append(f"guard_fail_{q}_{s0}_{s1}_{a}")
            if (spec.masks[q] >> a) & 1:
                k0, k1 = (0, s0, a), (1, s1, a)
                if k0 not in trans or k1 not in trans:
                    continue
                ns0, ns1 = trans[k0], trans[k1]
                nq = spec.step[q][a]
                if (ns0, ns1) in pair_to_q and pair_to_q[(ns0, ns1)] != nq:
                    errs.append(f"nonfunctional_chart_pair_{ns0}_{ns1}"
                                f"_{pair_to_q[(ns0, ns1)]}_vs_{nq}")
                else:
                    pair_to_q[(ns0, ns1)] = nq
                if not (((supps[0][ns0] >> nq) & 1) and ((supps[1][ns1] >> nq) & 1)):
                    errs.append(f"target_containment_fail_{q}_{s0}_{s1}_{a}")
                st = (nq, ns0, ns1)
                if st not in seen:
                    seen.add(st)
                    dq.append(st)
    # exact support projection
    for i in range(2):
        for s, X in enumerate(supps[i]):
            realized = 0
            for (q, a, b) in seen:
                if (a if i == 0 else b) == s:
                    realized |= 1 << q
            if realized != X:
                errs.append(f"exact_projection_fail_{i}_{s}")
    # lossless boxes and join loss
    join_loss = 0
    per_q_loss = []
    for q in range(R):
        Aq = {s for s, X in enumerate(supps[0]) if (X >> q) & 1}
        Bq = {t for t, Y in enumerate(supps[1]) if (Y >> q) & 1}
        Eq = {(a, b) for (qq, a, b) in seen if qq == q}
        box = {(a, b) for a in Aq for b in Bq}
        loss = len(box - Eq)
        join_loss += loss
        per_q_loss.append(loss)
        if lossless and Eq != box:
            errs.append(f"lossy_fiber_{q}")
        if {a for a, b in Eq} != Aq:
            errs.append(f"projection0_fail_{q}")
        if {b for a, b in Eq} != Bq:
            errs.append(f"projection1_fail_{q}")
    return {
        "ok": len(errs) == 0,
        "errors": errs,
        "pairs": len(pair_to_q),
        "triples": len(seen),
        "pair_to_q": pair_to_q,
        "join_loss": join_loss,
        "per_q_loss": per_q_loss,
    }


def witness_tables_to_trans(tables, n0, n1, block_offset0=0, block_offset1=0, action_offset=0):
    trans = {}
    for i, Ti in enumerate(tables):
        n = len(Ti[0]) if Ti else 0
        off = block_offset0 if i == 0 else block_offset1
        for a in range(7):
            for st in range(len(Ti[a])):
                tgt = Ti[a][st]
                if tgt >= 0:
                    trans[(i, off + st, action_offset + a)] = off + tgt
    return trans


def r34_witnesses():
    """Return strict-verification-ready (supports, trans) for the three
    Round-34 witnesses."""
    out = {}
    for name, F0, F1, T0, T1, lossless in (
        ("unrestricted_3_3", U_F0, U_F1, U_T0, U_T1, False),
        ("lossless_6_3", L63_F0, L63_F1, L63_T0, L63_T1, True),
        ("lossless_3_6", L36_F0, L36_F1, L36_T0, L36_T1, True),
    ):
        trans = witness_tables_to_trans((T0, T1), len(F0), len(F1))
        out[name] = ((tuple(F0), tuple(F1)), trans, lossless)
    return out


# ---------------------------------------------------------------------------
# Composite family: m connector-linked Round-34 blocks
# ---------------------------------------------------------------------------
def build_composite(m):
    """S_m: disjoint union of m Round-34 blocks with output block labels and
    one-way connector action c_b enabled only at local residual 0 of block b,
    stepping to local residual 0 of block b+1 (b = 0..m-2)."""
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
    return Spec(R, A, masks, step, outputs, 0)


def shift_support(local_mask, block, R):
    off = 7 * block
    out = 0
    for l in range(7):
        if (local_mask >> l) & 1:
            out |= 1 << (off + l)
    return out


def composite_witness(m, orientations):
    """Build the explicit composite witness.  orientations is a list of m
    strings in {'u','63','36'} selecting the per-block witness type."""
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
        supps0.extend(shift_support(X, b, spec.R) for X in F0)
        supps1.extend(shift_support(Y, b, spec.R) for Y in F1)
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
            trans[(0, off0, c)] = off0 + n0s[b]      # next block local state 0
            trans[(1, off1, c)] = off1 + n1s[b]
        off0 += n0s[b]
        off1 += n1s[b]
    return spec, (tuple(supps0), tuple(supps1)), trans


def composite_unrestricted_witness(m):
    return composite_witness(m, ["u"] * m)


def composite_lossless_witness(m):
    """k = floor(m/2) blocks in (6,3) orientation and the rest in (3,6)."""
    k = m // 2
    return composite_witness(m, ["63"] * k + ["36"] * (m - k))


def composite_profiles(m):
    """Closed-form exact optima for S_m (proved in the note from the block
    restriction lemma plus the exact Round-34 block data)."""
    pu_peak = 3 * m
    pu_total = 6 * m
    k = m // 2
    pl_peak = max(3 * m + 3 * k, 6 * m - 3 * k)
    pl_total = 9 * m
    return {
        "R": 7 * m,
        "A": 8 * m - 1,
        "unrestricted_min_peak": pu_peak,
        "unrestricted_min_total": pu_total,
        "lossless_min_peak": pl_peak,
        "lossless_min_total": pl_total,
        "peak_premium": pl_peak - pu_peak,
        "total_premium": pl_total - pu_total,
    }


def integer_lower_bound_optimum(m):
    """min over integer k in [0,m] of max(3m+3k, 6m-3k)."""
    return min(max(3 * m + 3 * k, 6 * m - 3 * k) for k in range(m + 1))


# ---------------------------------------------------------------------------
# Tensor product route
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
            outputs.append(
                ((s1.outputs[q1][0], s2.outputs[q2][0]),
                 (s1.outputs[q1][1], s2.outputs[q2][1]))
            )
    return Spec(R, A, masks, step, outputs, 0)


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
                for a1 in range(7):
                    for a2 in range(7):
                        tA = TA[a1][sA] if a1 < len(TA) else -1
                        tB = TB[a2][sB] if a2 < len(TB) else -1
                        if tA >= 0 and tB >= 0:
                            trans[(i, st, a1 * 7 + a2)] = tA * nB + tB
    return (supps0, supps1), trans


# ---------------------------------------------------------------------------
# Star-of-corners lift route / constant-map class
# ---------------------------------------------------------------------------
def star_lift_spec(m):
    """Literal operational lift of the T8 star-of-corners relation:
    full masks, constant outputs, actions a_j all constant maps q -> j.
    Q = {0,...,m-1}, A = {0,...,m-1}."""
    return Spec(m, m, [(1 << m) - 1] * m,
                [[j for j in range(m)] for _ in range(m)],
                [(0, 0)] * m, 0)


def constant_map_class_spec(R):
    """General constant-map full-mask constant-output spec on Q={0..R-1}."""
    return Spec(R, R, [(1 << R) - 1] * R,
                [[j for j in range(R)] for _ in range(R)],
                [(0, 0)] * R, 0)


def grid_supports_from_cells(R, p, q):
    """Lossless grid supports for a constant-map spec: place residuals
    0..R-1 injectively into p x q cells (cell index c = row*q + col);
    row supports for component 0 and column supports for component 1."""
    assert p * q >= R and R >= 1
    cells = [None] * (p * q)
    for r in range(R):
        cells[r] = r
    rows = [0] * p
    cols = [0] * q
    for r in range(R):
        i, j = divmod(r, q)
        rows[i] |= 1 << r
        cols[j] |= 1 << r
    # ensure every row/col support nonempty and covers Q; if some empty
    # (pq > R), drop empties by compacting indices (keep all nonempty)
    rows = [X for X in rows if X]
    cols = [Y for Y in cols if Y]
    return tuple(rows), tuple(cols)


def grid_witness(spec, p, q):
    """Build the lossless grid realization for a constant-map full-mask spec.

    Supports: rows (component 0) and columns (component 1) of an injective
    placement of residuals into a p x q grid.  Transitions under action a_j:
    every support maps to the row / column support containing residual j.
    """
    R = spec.R
    rows, cols = grid_supports_from_cells(R, p, q)
    row_of = {}
    col_of = {}
    for i, X in enumerate(rows):
        for r in range(R):
            if (X >> r) & 1:
                row_of[r] = i
    for j, Y in enumerate(cols):
        for r in range(R):
            if (Y >> r) & 1:
                col_of[r] = j
    trans = {}
    for a in range(spec.A):
        # in constant-map specs action a is the constant map to a (for R actions)
        target = a if a < R else spec.step[0][a]
        for i in range(len(rows)):
            trans[(0, i, a)] = row_of[target]
        for j in range(len(cols)):
            trans[(1, j, a)] = col_of[target]
    return (rows, cols), trans


# ---------------------------------------------------------------------------
# Exact fixed-layout transition search (used for bounded witness discovery)
# ---------------------------------------------------------------------------
def _allowed_targets(spec, supps):
    am = {}
    for i in range(2):
        for st, X in enumerate(supps[i]):
            for a in range(spec.A):
                if (ready_mask(spec, X) >> a) & 1:
                    Y = sigma(spec, X, a)
                    al = tuple(t for t, Z in enumerate(supps[i]) if (Y & ~Z) == 0)
                    if not al:
                        return None
                    am[(i, st, a)] = al
    return am


def search_layout(spec, supps, lossless=False, cap=200000):
    """Complete lazy DFS over deterministic local transition tables for a
    fixed support pair; strict verifier at terminals.  Returns (trans, ver)
    or None.  Bounded search (cap), deterministic."""
    am = _allowed_targets(spec, supps)
    if am is None:
        return None

    def rec(trans, seen, queue):
        if len(seen) + len(queue) > cap:
            return None
        if not queue:
            ver = verify_realization(spec, supps, trans, lossless)
            if ver["ok"]:
                return trans, ver
            return None
        q, st0, st1 = queue[0]
        rest = queue[1:]
        branches = [()]
        for a in range(spec.A):
            r0 = bool((ready_mask(spec, supps[0][st0]) >> a) & 1)
            r1 = bool((ready_mask(spec, supps[1][st1]) >> a) & 1)
            if not ((spec.masks[q] >> a) & 1):
                if r0 or r1:
                    return None
                continue
            if not (r0 and r1):
                return None
            for key in ((0, st0, a), (1, st1, a)):
                if key not in trans:
                    branches = [(b + ((key, val),)) for b in branches for val in am[key]]
        if not branches:
            return None
        for assign in branches:
            nt = dict(trans)
            nt.update(dict(assign))
            ns = []
            ok = True
            for a in range(spec.A):
                if (spec.masks[q] >> a) & 1:
                    n0, n1 = nt[(0, st0, a)], nt[(1, st1, a)]
                    nq = spec.step[q][a]
                    if not (((supps[0][n0] >> nq) & 1) and ((supps[1][n1] >> nq) & 1)):
                        ok = False
                        break
                    st = (nq, n0, n1)
                    if st not in seen and st not in rest and st not in ns:
                        ns.append(st)
            if not ok:
                continue
            nseen = set(seen)
            nseen.add((q, st0, st1))
            res = rec(nt, nseen, rest + tuple(ns))
            if res is not None:
                return res
        return None

    return rec({}, set(), ((spec.q0, 0, 0),))
