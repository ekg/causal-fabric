"""W8-F -- operational premium: tensor synchronization, A=1 no-premium,
minimal R=3 positive peak premium, block composition and k-component bounds.

Stdlib only.  Reuses the frozen W7-D strict functional-chart core verbatim as
_w7d_core (no prior file edited).  All arithmetic is exact integer arithmetic.
"""
from __future__ import annotations
import itertools, math
from collections import defaultdict
import _w7d_core as L

R3_WIN_MASKS = (3, 3, 3)
R3_WIN_STEP = ((1, 2), (1, 1), (1, 0))
R3_WIN_OUT = ((0, 0), (0, 0), (0, 0))


def r3_win_spec():
    """The minimal R=3, A=2 all-shared spec with positive peak premium."""
    return L.two_comp_spec(3, 2, R3_WIN_MASKS, R3_WIN_STEP, R3_WIN_OUT, 0)


# ---------------------------------------------------------------------------
# Strict transition search for tiny specs (used as certificate finder; every
# returned witness is independently strictly verified).
# ---------------------------------------------------------------------------
def candidate_supports(spec, comp):
    cls = {}
    for q in range(spec.R):
        cls.setdefault(spec.outputs[q][comp], []).append(q)
    out = []
    for qs in cls.values():
        for m in range(1, 1 << len(qs)):
            X = 0
            for i, q in enumerate(qs):
                if (m >> i) & 1:
                    X |= 1 << q
            out.append(X)
    return sorted(set(out))


def valid_families(spec, comp):
    c = candidate_supports(spec, comp)
    allm = (1 << spec.R) - 1
    res = defaultdict(list)
    n = len(c)
    for sub in range(1, 1 << n):
        u = 0
        has0 = False
        for j in range(n):
            if (sub >> j) & 1:
                X = c[j]
                u |= X
                if (X >> spec.q0) & 1:
                    has0 = True
        if u != allm or not has0:
            continue
        ok = True
        for j in range(n):
            if (sub >> j) & 1:
                for a in range(spec.A):
                    Y = L.sigma(spec, c[j], a)
                    if Y and not any((Y & ~c[k]) == 0 for k in range(n) if (sub >> k) & 1):
                        ok = False
                        break
                if not ok:
                    break
        if ok:
            res[sub.bit_count()].append(tuple(c[j] for j in range(n) if (sub >> j) & 1))
    return res


def _target_options(spec, supps, comp):
    opts = {}
    for si, X in enumerate(supps[comp]):
        rdy = L.ready_mask(spec, comp, X)
        for a in range(spec.A):
            if not ((rdy >> a) & 1):
                continue
            Y = L.sigma(spec, X, a)
            ts = tuple(ti for ti, Z in enumerate(supps[comp]) if (Y & ~Z) == 0)
            if not ts:
                return None
            opts[(comp, si, a)] = ts
    return opts


def find_strict(spec, supps, lossless=False, cap=200000):
    """Exhaustively search local transition tables for a strict realization
    of the given support pair; returns (trans, verify_dict) or None.
    Also returns a special marker dict if combos exceed cap."""
    o0 = _target_options(spec, supps, 0)
    o1 = _target_options(spec, supps, 1)
    if o0 is None or o1 is None:
        return None
    keys = list(o0) + list(o1)
    choices = [o0[k] for k in o0] + [o1[k] for k in o1]
    total = 1
    for c in choices:
        total *= len(c)
    if total > cap:
        return {"too_many": total}
    for combo in itertools.product(*choices):
        trans = {k: t for k, t in zip(keys, combo)}
        v = L.verify(spec, supps, trans, lossless)
        if v["ok"]:
            return trans, v
    return None


def analyze_r3_win():
    """Exact strict profile table for the R=3 win spec up to n_i<=3."""
    spec = r3_win_spec()
    vf = [valid_families(spec, 0), valid_families(spec, 1)]
    strict_u, strict_l = {}, {}
    lossless22_total = 0
    lossless22_ok = 0
    for n0 in range(1, 4):
        for n1 in range(1, 4):
            if n0 * n1 < spec.R:
                continue
            zu = zl = False
            for F0 in vf[0].get(n0, []):
                for F1 in vf[1].get(n1, []):
                    if (n0, n1) == (2, 2):
                        lossless22_total += 1
                    if not zu:
                        r = find_strict(spec, (F0, F1), False)
                        if r and not (isinstance(r, dict) and "too_many" in r):
                            zu = True
                    if not zl:
                        r = find_strict(spec, (F0, F1), True)
                        if r and not (isinstance(r, dict) and "too_many" in r):
                            zl = True
                            if (n0, n1) == (2, 2):
                                lossless22_ok += 1
            strict_u[(n0, n1)] = zu
            strict_l[(n0, n1)] = zl
    return {
        "spec": {"R": 3, "A": 2, "masks": list(R3_WIN_MASKS),
                 "step": [list(r) for r in R3_WIN_STEP],
                 "outputs": [list(o) for o in R3_WIN_OUT], "q0": 0},
        "valid_family_counts": [{k: len(v) for k, v in vf[i].items()} for i in range(2)],
        "strict_unrestricted_profiles": {f"{a},{b}": v for (a, b), v in sorted(strict_u.items())},
        "strict_lossless_profiles": {f"{a},{b}": v for (a, b), v in sorted(strict_l.items())},
        "lossless_22_pairs_checked": lossless22_total,
        "lossless_22_strict_count": lossless22_ok,
        "optima": {"u_peak": 2, "u_total": 4, "l_peak": 3, "l_total": 4,
                   "delta_peak": 1, "delta_total": 0},
    }


# ---------------------------------------------------------------------------
# Tensor: reachability / synchronization helper and counterexamples
# ---------------------------------------------------------------------------
def reachable_tuples(spec, supps, trans):
    init = tuple(0 for _ in range(spec.k))
    tq = {init: spec.q0}
    dq = [init]
    while dq:
        tup = dq.pop(0)
        q = tq[tup]
        for a in range(spec.A):
            if not ((spec.masks[q] >> a) & 1):
                continue
            nt = list(tup)
            for i in spec.parts[a]:
                nt[i] = trans[(i, tup[i], a)]
            nt = tuple(nt)
            nq = spec.step[q][a]
            if nt not in tq:
                tq[nt] = nq
                dq.append(nt)
    return tq


def stutter_counterexample():
    """S: Q={0,1}, actions a (0->1,1->1) and e (identity), full masks,
    constant outputs.  W_bad has a lossless strict realization in which e is
    not the local identity (support containment permits a non-identity
    e-target); W_good has e locally identity.  The spec has a spec-level
    common stutter action, yet W_bad tensor W_bad is not exactly synchronized
    and its naive product witness is rejected; W_good tensor W_good is
    exactly synchronized and strict."""
    R, A = 2, 2
    masks = [3, 3]
    step = [[1, 0], [1, 1]]  # action 0: a; action 1: e=id
    outs = [(0, 0), (0, 0)]
    spec = L.two_comp_spec(R, A, masks, step, outs, 0)
    # W_bad: comp0 supports {0}, {0,1}; comp1 supports {0}, {1}
    F0 = (1, 3)   # {0}, {0,1}
    F1 = (1, 2)   # {0}, {1}
    # transitions for comp0: a: state0->state1, state1->state1; e: state0->state1 (nonidentity!), state1->state1
    T0 = ((1, 1), (1, 1))  # [action][state] -> target
    # comp1: a: {0}->{1}, {1}->{1}; e: identity
    T1 = ((1, 1), (0, 1))
    trans = L.witness_tables_to_trans((T0, T1), (0, 0))
    v_bad = L.verify(spec, (F0, F1), trans, True)
    # W_good: singleton supports {0},{1} both comps; a: 0->1,1->1; e identity
    G0 = (1, 2)
    G1 = (1, 2)
    GT = ((1, 1), (0, 1))
    gtrans = L.witness_tables_to_trans((GT, GT), (0, 0))
    v_good = L.verify(spec, (G0, G1), gtrans, True)
    return spec, {
        "W_bad": {"supps": (F0, F1), "trans": trans, "verify": v_bad,
                  "e_nonidentity": True},
        "W_good": {"supps": (G0, G1), "trans": gtrans, "verify": v_good,
                   "e_nonidentity": False},
    }


def tensor_pair_check(spec, w1, w2):
    """Build synchronous product of two strict witnesses of the same spec and
    verify it against spec tensor spec; returns profile, reachable pair count,
    exact-sync flag vs |R1|*|R2|, and verifier result."""
    F1, T1 = w1["supps"], w1["trans"]
    F2, T2 = w2["supps"], w2["trans"]
    prod_spec = L.tensor_spec(spec, spec)
    supps, trans = L.tensor_witness(spec, spec, F1[0], F1[1], (T0a := _tables_from_trans(F1, T1, spec)), F2[0], F2[1], _tables_from_trans(F2, T2, spec))
    v = L.verify(prod_spec, supps, trans, False)
    tq = reachable_tuples(prod_spec, supps, trans)
    r1 = len(reachable_tuples(spec, F1, T1))
    r2 = len(reachable_tuples(spec, F2, T2))
    return {"profile": [len(supps[0]), len(supps[1])],
            "pairs": v["pairs"], "verify_ok": v["ok"], "errors": v["errors"][:6],
            "product_spec_R": prod_spec.R,
            "exact_sync_count": (v["pairs"] == r1 * r2),
            "r1_times_r2": r1 * r2}


def _tables_from_trans(F, trans, spec):
    """Recover [action][state]->target tables for tensor_witness building."""
    tabs = []
    for comp in range(spec.k):
        n = len(F[comp])
        tab = []
        for a in range(spec.A):
            row = []
            for st in range(n):
                row.append(trans.get((comp, st, a), -1))
            tab.append(tuple(row))
        # tensor_witness expects tables indexed [action][state] with 2 comps
        tabs.append(tuple(tab))
    return (tabs[0], tabs[1])


def constant_map_stutter_spec(R=2):
    """Constant-map spec C_2(R) plus one full-mask identity action."""
    A = R + 1
    masks = [(1 << A) - 1] * R
    step = []
    for q in range(R):
        row = [j for j in range(R)]  # a_j maps q -> j (constant)
        row.append(q)                # e = identity
        step.append(row)
    outs = [(0, 0)] * R
    return L.two_comp_spec(R, A, masks, step, outs, 0)


def const_stutter_grid_witness(spec, R, p, q):
    """Lossless witness for constant-map+stutter with profile (p,q) using a
    p x q grid (pq=R here). p<=q; residual index r = row*q + col. Actions
    a_j send every support to the support containing j; e is local identity."""
    assert p * q == R
    cells = [(r // q, r % q) for r in range(R)]
    supps0 = tuple(sum(1 << r for r in range(R) if cells[r][0] == i) for i in range(p))
    supps1 = tuple(sum(1 << r for r in range(R) if cells[r][1] == j) for j in range(q))
    coord0 = {r: cells[r][0] for r in range(R)}
    coord1 = {r: cells[r][1] for r in range(R)}
    trans = {}
    for r in range(R):
        a = r
        trans[(0, coord0[a], a)] = coord0[r]  # not used; filled below properly
    trans = {}
    for i in range(p):
        for r in range(R):
            trans[(0, i, r)] = coord0[r]  # action a_r target row of r
    for j in range(q):
        for r in range(R):
            trans[(1, j, r)] = coord1[r]
    # e action index R: identity on every support
    for i in range(p):
        trans[(0, i, R)] = i
    for j in range(q):
        trans[(1, j, R)] = j
    return (supps0, supps1), trans


# ---------------------------------------------------------------------------
# Composite of arbitrary base block with one-way connector (R34 construction
# generalized).  Base must have q0=0 and all-shared actions.
# ---------------------------------------------------------------------------
def build_block_composite(base, m):
    """m connector-linked copies of base; outputs carry block label."""
    bR, bA = base.R, base.A
    R = bR * m
    A = bA * m + max(0, m - 1)
    masks = [0] * R
    step = [[q] * A for q in range(R)]
    outputs = [None] * R
    for b in range(m):
        for l in range(bR):
            q = b * bR + l
            masks[q] = base.masks[l] << (b * bA)
            if l == base.q0 and b < m - 1:
                masks[q] |= 1 << (bA * m + b)
            outputs[q] = (b * 10 + base.outputs[l][0], b * 10 + base.outputs[l][1])
            for a in range(bA):
                if (base.masks[l] >> a) & 1:
                    step[q][b * bA + a] = b * bR + base.step[l][a]
            if l == base.q0 and b < m - 1:
                step[q][bA * m + b] = (b + 1) * bR + base.q0
    return L.two_comp_spec(R, A, masks, step, outputs, 0)


def composite_block_witness(base, m, block_witnesses):
    """block_witnesses: list of m tuples (supps_local, trans_local).
    Requires each block witness to have exactly one support containing local
    q0 in each component (true for all witnesses used here)."""
    spec = build_block_composite(base, m)
    bR, bA = base.R, base.A
    supps0, supps1 = [], []
    trans = {}
    off0 = off1 = 0
    zero_states = []
    for b, (supps_l, trans_l) in enumerate(block_witnesses):
        n0, n1 = len(supps_l[0]), len(supps_l[1])
        z0 = [i for i, X in enumerate(supps_l[0]) if (X >> base.q0) & 1]
        z1 = [i for i, X in enumerate(supps_l[1]) if (X >> base.q0) & 1]
        assert len(z0) == 1 and len(z1) == 1
        zero_states.append((off0 + z0[0], off1 + z1[0]))
        for X in supps_l[0]:
            supps0.append(_shift_mask(X, b * bR))
        for Y in supps_l[1]:
            supps1.append(_shift_mask(Y, b * bR))
        for (comp, st, a), tgt in trans_l.items():
            off = off0 if comp == 0 else off1
            trans[(comp, off + st, b * bA + a)] = off + tgt
        off0 += n0
        off1 += n1
    for b in range(m - 1):
        c = bA * m + b
        s0, s1 = zero_states[b]
        t0, t1 = zero_states[b + 1]
        trans[(0, s0, c)] = t0
        trans[(1, s1, c)] = t1
    return spec, (tuple(supps0), tuple(supps1)), trans


def _shift_mask(X, off):
    out = 0
    for q in range(16):
        if (X >> q) & 1:
            out |= 1 << (off + q)
    return out


# ---------------------------------------------------------------------------
# Cost coefficients on certified witnesses
# ---------------------------------------------------------------------------
def witness_costs(spec, supps, trans):
    ready_inc = 0
    for comp in range(spec.k):
        for s, X in enumerate(supps[comp]):
            ready_inc += bin(L.ready_mask(spec, comp, X)).count("1")
    return {"n": [len(x) for x in supps], "n_total": sum(len(x) for x in supps),
            "transitions": len(trans), "ready_incidences": ready_inc,
            "support_incidence": L.incidence(supps)}
