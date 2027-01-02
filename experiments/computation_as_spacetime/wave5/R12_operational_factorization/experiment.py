"""Wave-5 R12 -- Operational transition/mask families and minimal-profile premium.

Exact finite lab for two-component, all-shared-action deterministic operational
specifications (the Round-34 class).  Self-contained, stdlib only.

Semantics (declared class):
  spec = (R residuals Q={0..R-1}, A shared actions, masks[q] bitmask,
          step[q][a] in Q with disabled actions stuttering: mask_a(q)=0 =>
          step[q][a]=q, outputs[q]=(o0,o1), q0=0).
  realization = profile (n0,n1), distinct nonempty local supports X_s,Y_t subset Q
      that are output-constant, cover Q, contain q0 in some support, and satisfy
      local target closure (for every support X and action a, the successor set
      step_X(a)={step[q][a]: q in X, mask_a(q)=1} is contained in some support);
      deterministic local transitions for participating (state,action) pairs;
      reachability from (q0,0,0) satisfying support containment, guard equation
      mask_a(q)=ready(X_s,a)&ready(Y_t,a), functional refinement, exact support
      projection and output correctness.
  lossless = every reachable residual fiber E_q equals A_q x B_q (box).

Run: python3 experiments/computation_as_spacetime/wave5/R12_operational_factorization/experiment.py
Writes results.json next to this file.
"""
from __future__ import annotations

from collections import deque
from itertools import combinations, product
from pathlib import Path
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R34 = ROOT / "experiments" / "round26_round32" / "round33" / "round34" / "data"
SCHEMA = "computation_as_spacetime_wave5_R12_operational_factorization_v1"


class Spec:
    def __init__(self, R, A, masks, step, outputs, q0=0):
        self.R = R
        self.A = A
        self.masks = list(masks)
        self.step = [list(r) for r in step]
        self.outputs = [tuple(o) for o in outputs]
        self.q0 = q0


def en(spec, q, a):
    return (spec.masks[q] >> a) & 1


def en_mask(spec, a):
    b = 0
    for q in range(spec.R):
        if en(spec, q, a):
            b |= 1 << q
    return b


def out_const(spec, comp, X):
    return len({spec.outputs[q][comp] for q in range(spec.R) if (X >> q) & 1}) == 1


def cands(spec, comp):
    return sorted([X for X in range(1, 1 << spec.R) if out_const(spec, comp, X)],
                  key=lambda x: (x.bit_count(), x))


def step_mask(spec, X, a):
    b = 0
    for q in range(spec.R):
        if (X >> q) & 1 and en(spec, q, a):
            b |= 1 << spec.step[q][a]
    return b


def family_valid(spec, supps):
    allm = (1 << spec.R) - 1
    u = 0
    for X in supps:
        u |= X
    if u != allm or not any((X >> spec.q0) & 1 for X in supps):
        return False
    for X in supps:
        for a in range(spec.A):
            Y = step_mask(spec, X, a)
            if Y and not any((Y & ~Z) == 0 for Z in supps):
                return False
    return True


def family_options(spec, comp, n):
    C = cands(spec, comp)
    out = []
    inits = [j for j, X in enumerate(C) if (X >> spec.q0) & 1]
    for ci in inits:
        rests = [()] if n == 1 else combinations([j for j in range(len(C)) if j != ci], n - 1)
        for rest in rests:
            supps = tuple(C[j] for j in (ci,) + tuple(rest))
            if family_valid(spec, supps):
                out.append(supps)
    return out


def allowed_map(spec, supps):
    am = {}
    for i in range(2):
        for st, X in enumerate(supps[i]):
            for a in range(spec.A):
                if X & en_mask(spec, a):
                    Y = step_mask(spec, X, a)
                    al = tuple(t for t, Z in enumerate(supps[i]) if (Y & ~Z) == 0)
                    if not al:
                        return None
                    am[(i, st, a)] = al
    return am


def verify(spec, supps, trans, lossless):
    seen = {(spec.q0, 0, 0)}
    dq = deque(seen)
    while dq:
        q, s0, s1 = dq.popleft()
        X0, X1 = supps[0][s0], supps[1][s1]
        if not ((X0 >> q) & 1 and (X1 >> q) & 1):
            return None
        for a in range(spec.A):
            r0 = bool(X0 & en_mask(spec, a))
            r1 = bool(X1 & en_mask(spec, a))
            if (r0 and r1) != bool(en(spec, q, a)):
                return None
            if en(spec, q, a):
                k0, k1 = (0, s0, a), (1, s1, a)
                if k0 not in trans or k1 not in trans:
                    return None
                n0, n1 = trans[k0], trans[k1]
                nq = spec.step[q][a]
                if not ((supps[0][n0] >> nq) & 1 and (supps[1][n1] >> nq) & 1):
                    return None
                st = (nq, n0, n1)
                if st not in seen:
                    seen.add(st)
                    dq.append(st)
    for q in range(spec.R):
        Aq = {st for st, X in enumerate(supps[0]) if (X >> q) & 1}
        Bq = {st for st, X in enumerate(supps[1]) if (X >> q) & 1}
        Eq = {(a, b) for (qq, a, b) in seen if qq == q}
        if {a for a, b in Eq} != Aq or {b for a, b in Eq} != Bq:
            return None
        if lossless and Eq != {(a, b) for a in Aq for b in Bq}:
            return None
    return seen


def solve_layout(spec, supps, lossless, cap=100000):
    am = allowed_map(spec, supps)
    if am is None:
        return None

    def rec(trans, seen, queue):
        if len(seen) + len(queue) > cap:
            return None
        if not queue:
            t = verify(spec, supps, trans, lossless)
            return (t, trans) if t is not None else None
        q, st0, st1 = queue[0]
        rest = queue[1:]
        branches = [()]
        for a in range(spec.A):
            r0 = bool(supps[0][st0] & en_mask(spec, a))
            r1 = bool(supps[1][st1] & en_mask(spec, a))
            if not en(spec, q, a):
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
                if en(spec, q, a):
                    n0, n1 = nt[(0, st0, a)], nt[(1, st1, a)]
                    nq = spec.step[q][a]
                    if not ((supps[0][n0] >> nq) & 1 and (supps[1][n1] >> nq) & 1):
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


def solve_profile(spec, n0, n1, lossless):
    for supps0 in family_options(spec, 0, n0):
        for supps1 in family_options(spec, 1, n1):
            res = solve_layout(spec, (supps0, supps1), lossless)
            if res is not None:
                return ((supps0, supps1), res[1], res[0])
    return None


def min_profile(spec, lossless, maxpeak=None):
    maxpeak = maxpeak or spec.R
    for peak in range(1, maxpeak + 1):
        for n0 in range(1, peak + 1):
            for n1 in range(1, peak + 1):
                if max(n0, n1) != peak:
                    continue
                r = solve_profile(spec, n0, n1, lossless)
                if r is not None:
                    return (n0, n1), r
    return None, None


# ---------------------------------------------------------------------------
# Invariants on witnesses
# ---------------------------------------------------------------------------

def fiber_join_loss(spec, supps, seen):
    total = 0
    per_q = []
    boxes = []
    for q in range(spec.R):
        Aq = {st for st, X in enumerate(supps[0]) if (X >> q) & 1}
        Bq = {st for st, X in enumerate(supps[1]) if (X >> q) & 1}
        Eq = {(a, b) for (qq, a, b) in seen if qq == q}
        box = {(a, b) for a in Aq for b in Bq}
        total += len(box - Eq)
        per_q.append(len(box - Eq))
        boxes.append(box)
    return total, per_q, boxes


def gf2_rank(rows, ncols):
    rows = [r for r in rows if r]
    rank = 0
    for col in range(ncols):
        piv = None
        for i in range(rank, len(rows)):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= rows[rank]
        rank += 1
    return rank


def nerve_h1_gf2(nverts, simplices_by_dim):
    """H^1 over GF(2) of nerve with given 1- and 2-simplices."""
    edges = sorted(simplices_by_dim.get(1, []))
    tris = sorted(simplices_by_dim.get(2, []))
    d0 = [(1 << i) ^ (1 << j) for (i, j) in edges]
    ei = {e: idx for idx, e in enumerate(edges)}
    d1 = []
    for (i, j, k) in tris:
        row = 0
        for e in ((i, j), (i, k), (j, k)):
            if e in ei:
                row ^= 1 << ei[e]
        d1.append(row)
    return len(edges) - gf2_rank(d0, nverts) - gf2_rank(d1, len(edges))


def box_nerve_h1(boxes):
    """Nerve of the family of boxes (sets of local-state pairs) over residual q."""
    R = len(boxes)
    edges = [(i, j) for i, j in combinations(range(R), 2) if boxes[i] & boxes[j]]
    tris = [(i, j, k) for i, j, k in combinations(range(R), 3)
            if boxes[i] & boxes[j] & boxes[k]]
    return nerve_h1_gf2(R, {1: edges, 2: tris}), len(edges), len(tris)


def support_cover_nerve_h1(supps):
    """Nerve H^1 of the cover of Q by one component's supports (sets of residuals)."""
    n = len(supps)
    edges = [(i, j) for i, j in combinations(range(n), 2) if supps[i] & supps[j]]
    tris = [(i, j, k) for i, j, k in combinations(range(n), 3)
            if supps[i] & supps[j] & supps[k]]
    return nerve_h1_gf2(n, {1: edges, 2: tris})


def literal_family_invariants(E, k):
    """Conflict order rho and prime multiplicity of the literal configuration
    family K(E) on k coordinates, E a finite relation of k-tuples."""
    E = [tuple(t) for t in E]
    values = [sorted({t[i] for t in E}) for i in range(k)]
    events = [(i, v) for i in range(k) for v in values[i]]
    faces = set()
    for choices in product(*[[None] + values[i] for i in range(k)]):
        asg = {i: v for i, v in enumerate(choices) if v is not None}
        if any(all(t[i] == v for i, v in asg.items()) for t in E):
            f = frozenset((i, v) for i, v in asg.items())
            for r in range(len(f) + 1):
                for sub in combinations(f, r):
                    faces.add(frozenset(sub))
    minimal_nonfaces = []
    for r in range(1, len(events) + 1):
        for sub in combinations(events, r):
            S = frozenset(sub)
            coords = [i for i, _ in sub]
            if len(coords) != len(set(coords)):
                continue
            if S in faces:
                continue
            if all(frozenset(x) in faces for rr in range(r) for x in combinations(sub, rr)):
                minimal_nonfaces.append(S)
    p = {}
    for e in events:
        cont = [f for f in faces if e in f]
        mins = [f for f in cont if not any(g < f for g in cont)]
        p[f"{e[0]}:{e[1]}"] = len(mins)
    return {
        "n_events": len(events),
        "conflict_order_rho": max((len(S) for S in minimal_nonfaces), default=0),
        "minimal_nonfaces": sorted([sorted(list(x)) for x in minimal_nonfaces],
                                   key=lambda z: (len(z), z)),
        "prime_multiplicity": p,
        "all_prime_multiplicity_1": all(v == 1 for v in p.values()),
    }


# ---------------------------------------------------------------------------
# Exact searches over declared boxes
# ---------------------------------------------------------------------------

def analyze_spec(spec, label):
    uprof, uw = min_profile(spec, False)
    lprof, lw = min_profile(spec, True)
    if uprof is None or lprof is None:
        return {"label": label, "feasible": False}
    usupps, utrans, useen = uw
    ls, lt, lseen = lw
    raw_loss, per_q, boxes = fiber_join_loss(spec, usupps, useen)
    h1_box, ne, nt = box_nerve_h1(boxes)
    h1_cov = [support_cover_nerve_h1(usupps[i]) for i in range(2)]
    Etrans = [(q, a, spec.step[q][a]) for q in range(spec.R) for a in range(spec.A)
              if en(spec, q, a)]
    lit = literal_family_invariants(Etrans, 3)
    return {
        "label": label,
        "feasible": True,
        "masks": spec.masks,
        "step": spec.step,
        "outputs": spec.outputs,
        "unrestricted_min_profile": list(uprof),
        "lossless_min_profile": list(lprof),
        "premium_peak": max(lprof) - max(uprof),
        "premium_total": sum(lprof) - sum(uprof),
        "unrestricted_witness": {
            "supports": [list(s) for s in usupps],
            "raw_join_loss": raw_loss,
            "per_q_join_loss": per_q,
            "reachable_pairs": len(useen),
            "box_nerve_H1_gf2": h1_box,
            "box_nerve_edges_tris": [ne, nt],
            "support_cover_H1_gf2": h1_cov,
        },
        "lossless_witness": {
            "supports": [list(s) for s in ls],
            "raw_join_loss": fiber_join_loss(spec, ls, lseen)[0],
            "reachable_pairs": len(lseen),
        },
        "conflict_order_rho": lit["conflict_order_rho"],
        "all_prime_multiplicity_1": lit["all_prime_multiplicity_1"],
        "comment": spec.comment if hasattr(spec, "comment") else "",
    }


def box_R3_A1_all_outputs():
    """R=3, A=1.  All 8 masks; all deterministic steps respecting disabled
    stutter; all 9 pairs of two-class output partitions of Q with distinct
    labels omitted (the three 2+1 partitions per component)."""
    parts = [frozenset({0, 1}), frozenset({0, 2}), frozenset({1, 2})]

    def outs(part):
        return tuple(0 if q in part else 1 for q in range(3))

    per_output = []
    all_rows = []
    for p0 in parts:
        for p1 in parts:
            o0, o1 = outs(p0), outs(p1)
            outputs = [(o0[q], o1[q]) for q in range(3)]
            rows = []
            for mask in range(8):
                masks = [(mask >> q) & 1 for q in range(3)]
                enqs = [q for q in range(3) if masks[q]]
                for steps in product(range(3), repeat=len(enqs)):
                    step = [[q] for q in range(3)]
                    for q, s in zip(enqs, steps):
                        step[q] = [s]
                    spec = Spec(3, 1, masks, step, outputs)
                    label = f"mask{masks}_step{[r[0] for r in step]}"
                    row = analyze_spec(spec, label)
                    rows.append(row)
                    all_rows.append(row)
            feas = [r for r in rows if r["feasible"]]
            per_output.append({
                "comp0_outs": list(o0), "comp1_outs": list(o1),
                "n_specs": len(rows),
                "n_feasible": len(feas),
                "n_infeasible": len(rows) - len(feas),
                "premium_peak_distribution": _dist(r["premium_peak"] for r in feas),
                "premium_total_distribution": _dist(r["premium_total"] for r in feas),
                "max_raw_join_loss": max([r["unrestricted_witness"]["raw_join_loss"] for r in feas], default=None),
                "raw_join_loss_distribution": _dist(r["unrestricted_witness"]["raw_join_loss"] for r in feas),
                "conflict_order_distribution": _dist(r["conflict_order_rho"] for r in feas),
                "all_prime_multiplicity_1": all(r["all_prime_multiplicity_1"] for r in feas),
                "box_nerve_H1_distribution": _dist(r["unrestricted_witness"]["box_nerve_H1_gf2"] for r in feas),
                "positive_premium_examples": [r for r in feas if r["premium_peak"] > 0][:5],
                "positive_raw_loss_examples": [r for r in feas
                                                if r["unrestricted_witness"]["raw_join_loss"] > 0][:5],
            })
    feas = [r for r in all_rows if r["feasible"]]
    return {
        "declared_box": ("R=3, A=1, all 8 masks, all stutter-respecting steps "
                         "(3^#enabled), all 9 two-class output-partition pairs"),
        "n_specs": len(all_rows),
        "n_feasible": len(feas),
        "n_infeasible_residual_unreachable": len(all_rows) - len(feas),
        "premium_peak_distribution": _dist(r["premium_peak"] for r in feas),
        "premium_total_distribution": _dist(r["premium_total"] for r in feas),
        "max_raw_join_loss": max([r["unrestricted_witness"]["raw_join_loss"] for r in feas], default=None),
        "raw_join_loss_distribution": _dist(r["unrestricted_witness"]["raw_join_loss"] for r in feas),
        "conflict_order_distribution": _dist(r["conflict_order_rho"] for r in feas),
        "all_prime_multiplicity_1": all(r["all_prime_multiplicity_1"] for r in feas),
        "box_nerve_H1_distribution": _dist(r["unrestricted_witness"]["box_nerve_H1_gf2"] for r in feas),
        "support_cover_H1_distribution": _dist(tuple(r["unrestricted_witness"]["support_cover_H1_gf2"]) for r in feas),
        "per_output": per_output,
    }


def box_R4_grid_A1():
    """R=4 2x2 grid residuals, outputs=(row,col), A=1 full mask, all 256
    deterministic step functions (not necessarily permutations)."""
    outputs = [(q // 2, q % 2) for q in range(4)]
    rows = []
    for vals in product(range(4), repeat=4):
        step = [[v] for v in vals]
        spec = Spec(4, 1, [1, 1, 1, 1], step, outputs)
        row = analyze_spec(spec, f"step{list(vals)}")
        rows.append(row)
    feas = [r for r in rows if r["feasible"]]
    return {
        "declared_box": ("R=4 grid Q=2x2, outputs=(row,col), A=1, full mask, "
                         "all 4^4=256 deterministic step functions"),
        "n_specs": len(rows),
        "n_feasible": len(feas),
        "n_infeasible_residual_unreachable": len(rows) - len(feas),
        "premium_peak_distribution": _dist(r["premium_peak"] for r in feas),
        "premium_total_distribution": _dist(r["premium_total"] for r in feas),
        "max_raw_join_loss": max([r["unrestricted_witness"]["raw_join_loss"] for r in feas], default=None),
        "raw_join_loss_distribution": _dist(r["unrestricted_witness"]["raw_join_loss"] for r in feas),
        "conflict_order_distribution": _dist(r["conflict_order_rho"] for r in feas),
        "all_prime_multiplicity_1": all(r["all_prime_multiplicity_1"] for r in feas),
        "box_nerve_H1_distribution": _dist(r["unrestricted_witness"]["box_nerve_H1_gf2"] for r in feas),
        "positive_premium_examples": [r for r in feas if r["premium_peak"] > 0][:5],
    }


def _dist(gen):
    out = {}
    for v in gen:
        k = str(v)
        out[k] = out.get(k, 0) + 1
    return dict(sorted(out.items()))


def round34_positive_premium():
    """Preserved Round-34 certified operational spec: external positive premium."""
    wr = R34 / "worker_results.json"
    cert = R34 / "synthesis_certificate.json"
    out = {"available": wr.exists() and cert.exists()}
    if not out["available"]:
        return out
    w = json.loads(wr.read_text())
    c = json.loads(cert.read_text())
    out.update({
        "source_files": [str(wr.relative_to(ROOT)), str(cert.relative_to(ROOT))],
        "min_peak_unrestricted": w["min_peak_unrestricted"],
        "min_peak_lossless": w["min_peak_lossless"],
        "min_total_unrestricted": w["min_total_unrestricted"],
        "min_total_lossless": w["min_total_lossless"],
        "peak_premium": w["min_peak_lossless"] - w["min_peak_unrestricted"],
        "total_premium": w["min_total_lossless"] - w["min_total_unrestricted"],
        "certificate_premium": c["correlation_elimination_premium"],
        "matches": (w["min_peak_unrestricted"] == 3 and w["min_peak_lossless"] == 6
                    and w["min_total_unrestricted"] == 6 and w["min_total_lossless"] == 9
                    and c["correlation_elimination_premium"]["peak_states"] == 3
                    and c["correlation_elimination_premium"]["total_states"] == 3),
    })
    return out


def singleton_upper_bound_checks():
    """Theorem 1: singleton supports {q} at profile (R,R) give a lossless
    realization for every spec (R>=1).  The local transitions are q -> step[q][a]."""
    rows = []
    for R, A, masks, step, outputs in [
        (1, 1, [1], [[0]], [(0, 0)]),
        (2, 1, [1, 0], [[1], [1]], [(0, 0), (0, 1)]),
        (3, 2, [3, 1, 2], [[1, 2], [0, 2], [0, 0]], [(0, 0), (0, 1), (1, 0)]),
        (4, 1, [1, 1, 1, 1], [[1], [2], [3], [0]], [(0, 0), (0, 0), (1, 0), (1, 1)]),
    ]:
        spec = Spec(R, A, masks, step, outputs)
        supps = (tuple(1 << q for q in range(R)), tuple(1 << q for q in range(R)))
        trans = {}
        for a in range(A):
            for q in range(R):
                trans[(0, q, a)] = spec.step[q][a]
                trans[(1, q, a)] = spec.step[q][a]
        seen = verify(spec, supps, trans, lossless=True)
        rows.append({"R": R, "A": A, "singleton_profile": [R, R],
                     "lossless_witness_ok": seen is not None,
                     "reachable_pairs": len(seen) if seen else None,
                     "raw_join_loss": 0 if seen else None})
    return rows



R34_MASKS = (126, 62, 62, 94, 94, 30, 31)
R34_OUTPUTS = ((1, 1), (0, 1), (0, 1), (1, 0), (1, 0), (0, 0), (0, 0))
R34_STEP = ((0, 1, 2, 3, 4, 0, 0), (1, 1, 1, 5, 6, 0, 1), (2, 2, 2, 5, 5, 2, 2),
            (3, 5, 5, 3, 3, 3, 3), (4, 6, 5, 4, 4, 4, 0), (5, 5, 5, 5, 5, 5, 5),
            (6, 6, 6, 6, 6, 6, 6))


def round34_witness_replay():
    """Independently replay the preserved Round-34 (7,7) spec and its committed
    unrestricted (3,3) witness through this lab's operational verifier, then
    compute join loss, box-nerve H^1, conflict order and prime multiplicity."""
    cert = R34 / "synthesis_certificate.json"
    if not cert.exists():
        return {"available": False}
    c = json.loads(cert.read_text())
    spec = Spec(7, 7, R34_MASKS, R34_STEP, R34_OUTPUTS)
    w = c["unrestricted"]["witness"]
    lt = w["network"]["local_tables"]  # [comp][action][state]
    supps = tuple(tuple(sum(1 << q for q in X) for X in comp) for comp in w["supports"])
    trans = {}
    for i in range(2):
        for a in range(7):
            for st in range(3):
                v = lt[i][a][st]
                if v >= 0:
                    trans[(i, st, a)] = v
    seen = verify(spec, supps, trans, lossless=False)
    loss, per_q, boxes = fiber_join_loss(spec, supps, seen) if seen else (None, None, None)
    h1, ne, nt = box_nerve_h1(boxes) if boxes else (None, None, None)
    cov_h1 = [support_cover_nerve_h1(supps[i]) for i in range(2)] if supps else None
    Etrans = [(q, a, spec.step[q][a]) for q in range(7) for a in range(7)
              if en(spec, q, a)]
    lit = literal_family_invariants(Etrans, 3)
    return {
        "available": True,
        "source": "experiments/round26_round32/round33/round34/data/synthesis_certificate.json "
                  "unrestricted.witness (raw spec fields in experiments/round26_round32/counterexample.py)",
        "witness_profile": w["profile"],
        "certificate_loss_count": w["loss_count"],
        "own_verifier_accepts": seen is not None,
        "reachable_pairs": len(seen) if seen else None,
        "raw_join_loss": loss,
        "per_q_join_loss": per_q,
        "join_loss_matches_certificate": loss == w["loss_count"],
        "box_nerve_H1_gf2": h1,
        "box_nerve_edges_tris": [ne, nt] if seen else None,
        "support_cover_H1_gf2": cov_h1,
        "conflict_order_rho": lit["conflict_order_rho"],
        "all_prime_multiplicity_1": lit["all_prime_multiplicity_1"],
        "n_events": lit["n_events"],
        "matches_expected": (seen is not None and len(seen) == 9 and loss == 1
                             and h1 == 0 and lit["conflict_order_rho"] == 3
                             and lit["all_prime_multiplicity_1"]),
    }


def main():
    results = {
        "schema": SCHEMA,
        "scope": ("Two-component all-shared-action deterministic operational specs; "
                  "minimal peak/total profile premium; exact finite boxes plus "
                  "analytic zero/bound results. No dynamics, geometry or physics."),
        "theorems": {
            "T1_singleton_upper_bound": ("Every finite residually reachable spec has a lossless realization "
                                         "at profile (R,R) via singleton supports; lossless "
                                         "min peak <= R and premium_peak <= R - unrestricted_min_peak."),
            "T2_injective_output_zero_premium": ("If either component's residual output "
                                                 "map is injective on Q, every realization has "
                                                 "singleton supports on that component and every "
                                                 "fiber is a box; premium = 0."),
            "T3_constant_output_constant_mask_zero": ("If both outputs are constant and "
                                                      "each action has constant mask over Q, "
                                                      "profile (1,1) is lossless; premium = 0."),
            "T4_fixed_R_bound": ("For fixed R the premium is bounded above by R - 1; "
                                 "unbounded premium requires unbounded R (or a class "
                                 "outside this operational semantics)."),
        },
        "singleton_upper_bound_checks": singleton_upper_bound_checks(),
        "exhaustive_R3_A1": box_R3_A1_all_outputs(),
        "exhaustive_R4_grid_A1": box_R4_grid_A1(),
        "round34_positive_premium": round34_positive_premium(),
        "round34_witness_replay": round34_witness_replay(),
    }
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    (HERE / "results.json").write_text(text)
    print(json.dumps({
        "schema": SCHEMA,
        "wrote": str(HERE / "results.json"),
        "sha256": hashlib.sha256(text.encode()).hexdigest()[:16],
        "R3_specs": results["exhaustive_R3_A1"]["n_specs"],
        "R3_premium_peak": results["exhaustive_R3_A1"]["premium_peak_distribution"],
        "R3_max_raw_join_loss": results["exhaustive_R3_A1"]["max_raw_join_loss"],
        "R4_specs": results["exhaustive_R4_grid_A1"]["n_specs"],
        "R4_premium_peak": results["exhaustive_R4_grid_A1"]["premium_peak_distribution"],
        "R4_max_raw_join_loss": results["exhaustive_R4_grid_A1"]["max_raw_join_loss"],
        "round34_matches": results["round34_positive_premium"].get("matches"),
        "round34_replay_matches": results["round34_witness_replay"].get("matches_expected"),
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
