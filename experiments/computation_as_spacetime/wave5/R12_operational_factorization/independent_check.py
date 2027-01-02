"""Independent checker for Wave-5 R12 operational factorization lab.

Does NOT import experiment.py.  Recomputes combinatorial box counts, residual
reachability, and replays the preserved Round-34 (7,7) unrestricted witness
through a from-scratch operational verifier.  Prints JSON; exits nonzero on
failure.

Run: python3 experiments/computation_as_spacetime/wave5/R12_operational_factorization/independent_check.py
"""
from __future__ import annotations

from collections import deque
from itertools import combinations, product
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESULTS = HERE / "results.json"
CERT = ROOT / "experiments" / "round26_round32" / "round33" / "round34" / "data" / "synthesis_certificate.json"
WR = ROOT / "experiments" / "round26_round32" / "round33" / "round34" / "data" / "worker_results.json"


class Checks:
    def __init__(self):
        self.n = 0
        self.failures = []

    def check(self, cond, msg):
        self.n += 1
        if not cond:
            self.failures.append(msg)


def literal_invariants(E, k):
    E = [tuple(t) for t in E]
    values = [sorted({t[i] for t in E}) for i in range(k)]
    events = [(i, v) for i in range(k) for v in values[i]]
    faces = set()
    for ch in product(*[[None] + values[i] for i in range(k)]):
        asg = {i: v for i, v in enumerate(ch) if v is not None}
        if any(all(t[i] == v for i, v in asg.items()) for t in E):
            f = frozenset((i, v) for i, v in asg.items())
            for r in range(len(f) + 1):
                for sub in combinations(f, r):
                    faces.add(frozenset(sub))
    mnf = []
    for r in range(1, len(events) + 1):
        for sub in combinations(events, r):
            S = frozenset(sub)
            if len({i for i, _ in sub}) != r or S in faces:
                continue
            if all(frozenset(x) in faces for rr in range(r) for x in combinations(sub, rr)):
                mnf.append(S)
    p = {}
    for e in events:
        cont = [f for f in faces if e in f]
        p[str(e)] = len([f for f in cont if not any(g < f for g in cont)])
    return max((len(S) for S in mnf), default=0), p


def gf2_rank(rows, ncols):
    rows = [r for r in rows if r]
    rank = 0
    for col in range(ncols):
        piv = next((i for i in range(rank, len(rows)) if (rows[i] >> col) & 1), None)
        if piv is None:
            continue
        rows[rank], rows[piv] = rows[piv], rows[rank]
        for i in range(len(rows)):
            if i != rank and ((rows[i] >> col) & 1):
                rows[i] ^= rows[rank]
        rank += 1
    return rank


def nerve_h1(nverts, edges, tris):
    d0 = [(1 << i) ^ (1 << j) for (i, j) in edges]
    ei = {e: idx for idx, e in enumerate(edges)}
    d1 = []
    for (i, j, k) in tris:
        row = 0
        for e in ((i, j), (i, k), (j, k)):
            row ^= 1 << ei[e]
        d1.append(row)
    return len(edges) - gf2_rank(d0, nverts) - gf2_rank(d1, len(edges))


def box_h1(boxes):
    R = len(boxes)
    edges = [(i, j) for i, j in combinations(range(R), 2) if boxes[i] & boxes[j]]
    tris = [(i, j, k) for i, j, k in combinations(range(R), 3)
            if boxes[i] & boxes[j] & boxes[k]]
    return nerve_h1(R, edges, tris)


def verify_r34_witness(spec, supps_lists, local_tables):
    """From-scratch operational verifier, table orientation [comp][action][state]."""
    R, A = spec["R"], spec["A"]
    masks, step, outputs = spec["masks"], spec["step"], spec["outputs"]
    en = lambda q, a: (masks[q] >> a) & 1
    en_mask = [sum((1 << q) for q in range(R) if en(q, a)) for a in range(A)]
    supps = [tuple(sum(1 << q for q in X) for X in comp) for comp in supps_lists]
    trans = {}
    for i in range(2):
        for a in range(A):
            for s in range(len(supps[i])):
                v = local_tables[i][a][s]
                if v >= 0:
                    trans[(i, s, a)] = v
    seen = {(0, 0, 0)}
    dq = deque(seen)
    while dq:
        q, s0, s1 = dq.popleft()
        X0, X1 = supps[0][s0], supps[1][s1]
        if not ((X0 >> q) & 1 and (X1 >> q) & 1):
            return None
        for a in range(A):
            r0, r1 = bool(X0 & en_mask[a]), bool(X1 & en_mask[a])
            if (r0 and r1) != bool(en(q, a)):
                return None
            if en(q, a):
                n0, n1 = trans[(0, s0, a)], trans[(1, s1, a)]
                nq = step[q][a]
                if not ((supps[0][n0] >> nq) & 1 and (supps[1][n1] >> nq) & 1):
                    return None
                if (nq, n0, n1) not in seen:
                    seen.add((nq, n0, n1))
                    dq.append((nq, n0, n1))
    boxes = []
    loss = 0
    for q in range(R):
        Aq = {s for s, X in enumerate(supps[0]) if (X >> q) & 1}
        Bq = {t for t, Y in enumerate(supps[1]) if (Y >> q) & 1}
        Eq = {(a, b) for (qq, a, b) in seen if qq == q}
        if {a for a, b in Eq} != Aq or {b for a, b in Eq} != Bq:
            return None
        box = {(a, b) for a in Aq for b in Bq}
        loss += len(box - Eq)
        boxes.append(box)
    return seen, loss, boxes


def main():
    C = Checks()
    res = json.loads(RESULTS.read_text())
    C.check(res["schema"] == "computation_as_spacetime_wave5_R12_operational_factorization_v1", "schema")

    # ---- Box counts recomputed combinatorially ----
    # R=3, A=1: all 8 masks; steps per mask: 3^#enabled. Total |masks| sum = 64.
    total_steps = sum(3 ** bin(m).count("1") for m in range(8))
    C.check(total_steps == 64, "R3 total steps per output pair = 64")
    C.check(9 * total_steps == 576, "R3 spec count = 9*64 = 576")
    r3 = res["exhaustive_R3_A1"]
    C.check(r3["n_specs"] == 576, "stored R3 n_specs")
    # Feasible iff q0's residual orbit covers Q.  With A=1 and mask bits:
    # orbit length 3 requires f(0)!=0 and f(f(0)) not in {0,f(0)}; count per
    # mask: mask with q0 disabled 0; mask with 2 enabled: 1; mask=7: 6.
    def orbit_covers(vals, masks):
        seen = {0}
        q = 0
        for _ in range(10):
            if not ((masks[q] >> 0) & 1):
                break
            q = vals[q]
            if q in seen:
                break
            seen.add(q)
        return len(seen) == 3

    feas3 = 0
    for mask in range(8):
        masks = [(mask >> q) & 1 for q in range(3)]
        enqs = [q for q in range(3) if masks[q]]
        for steps in product(range(3), repeat=len(enqs)):
            vals = [q for q in range(3)]
            for q, s in zip(enqs, steps):
                vals[q] = s
            if orbit_covers(vals, masks):
                feas3 += 1
    C.check(feas3 == 8, f"R3 feasible per output pair = 8, got {feas3}")
    C.check(9 * feas3 == 72, "R3 feasible total = 72")
    C.check(r3["n_feasible"] == 72 and r3["n_infeasible_residual_unreachable"] == 504,
            "stored R3 feasible/infeasible counts")
    C.check(r3["premium_peak_distribution"] == {"0": 72}, "R3 premium peak all zero")
    C.check(r3["premium_total_distribution"] == {"0": 72}, "R3 premium total all zero")
    C.check(r3["max_raw_join_loss"] == 0, "R3 max raw join loss 0")
    C.check(r3["all_prime_multiplicity_1"], "R3 prime multiplicity all 1")
    C.check(r3["conflict_order_distribution"] in ({"2": 72}, {"3": 72}, {"2": 48, "3": 24}),
            "R3 conflict order values")
    C.check(r3["box_nerve_H1_distribution"] == {"0": 72}, "R3 box nerve H1 all zero")
    C.check(len(r3["per_output"]) == 9, "R3 9 output pairs")
    C.check(all(po["n_specs"] == 64 and po["n_feasible"] == 8
                and po["premium_peak_distribution"] == {"0": 8} for po in r3["per_output"]),
            "R3 per-output aggregates")

    # R=4 grid, A=1 full mask: 4^4 = 256 step functions; feasible iff orbit of
    # 0 covers all 4 (functional graph).  Recomputed here.
    feas4 = 0
    for vals in product(range(4), repeat=4):
        seen = {0}
        q = 0
        while True:
            q = vals[q]
            if q in seen:
                break
            seen.add(q)
        feas4 += int(len(seen) == 4)
    C.check(feas4 == 24, f"R4 feasible orbit-cover count = 24, got {feas4}")
    r4 = res["exhaustive_R4_grid_A1"]
    C.check(r4["n_specs"] == 256, "R4 n_specs 256")
    C.check(r4["n_feasible"] == 24 and r4["n_infeasible_residual_unreachable"] == 232,
            "stored R4 feasible/infeasible")
    C.check(r4["premium_peak_distribution"] == {"0": 24}, "R4 premium all zero")
    C.check(r4["premium_total_distribution"] == {"0": 24}, "R4 total premium zero")
    C.check(r4["max_raw_join_loss"] == 0, "R4 raw join loss 0")
    C.check(r4["all_prime_multiplicity_1"], "R4 prime multiplicity all 1")
    C.check(r4["box_nerve_H1_distribution"] == {"0": 24}, "R4 H1 all zero")

    # ---- Theorems (sanity on stored fields and small instances) ----
    th = res["theorems"]
    C.check("singleton" in th["T1_singleton_upper_bound"].lower(), "T1 stated")
    C.check("injective" in th["T2_injective_output_zero_premium"].lower(), "T2 stated")
    C.check("constant" in th["T3_constant_output_constant_mask_zero"].lower(), "T3 stated")
    for row in res["singleton_upper_bound_checks"]:
        C.check(row["lossless_witness_ok"], f"singleton witness R={row['R']}")
        C.check(row["raw_join_loss"] == 0, f"singleton loss R={row['R']}")
        C.check(row["singleton_profile"] == [row["R"], row["R"]], f"singleton profile R={row['R']}")

    # ---- Round-34 positive premium (external preserved result) ----
    r34 = res["round34_positive_premium"]
    w = json.loads(WR.read_text())
    C.check(r34["available"] and r34["matches"], "Round-34 positive premium matches")
    C.check(r34["peak_premium"] == 3 and r34["total_premium"] == 3, "Round-34 premium values")
    C.check(r34["min_peak_unrestricted"] == w["min_peak_unrestricted"] == 3, "R34 min peak unrestricted")
    C.check(r34["min_peak_lossless"] == w["min_peak_lossless"] == 6, "R34 min peak lossless")
    C.check(r34["min_total_unrestricted"] == w["min_total_unrestricted"] == 6, "R34 min total unrestricted")
    C.check(r34["min_total_lossless"] == w["min_total_lossless"] == 9, "R34 min total lossless")

    # ---- Independent replay of the committed Round-34 (3,3) witness ----
    c = json.loads(CERT.read_text())
    spec = {
        "R": 7, "A": 7,
        "masks": (126, 62, 62, 94, 94, 30, 31),
        "step": ((0, 1, 2, 3, 4, 0, 0), (1, 1, 1, 5, 6, 0, 1), (2, 2, 2, 5, 5, 2, 2),
                 (3, 5, 5, 3, 3, 3, 3), (4, 6, 5, 4, 4, 4, 0), (5, 5, 5, 5, 5, 5, 5),
                 (6, 6, 6, 6, 6, 6, 6)),
        "outputs": ((1, 1), (0, 1), (0, 1), (1, 0), (1, 0), (0, 0), (0, 0)),
    }
    wt = c["unrestricted"]["witness"]
    out = verify_r34_witness(spec, wt["supports"], wt["network"]["local_tables"])
    C.check(out is not None, "R34 witness owner verifier accepts")
    if out:
        seen, loss, boxes = out
        C.check(len(seen) == 9, "R34 witness 9 reachable pairs")
        C.check(loss == wt["loss_count"] == 1, "R34 witness loss 1")
        C.check(box_h1(boxes) == 0, "R34 witness box-nerve H1=0")
        C.check(sum(1 for q in range(7) for a in range(7)
                    if (spec["masks"][q] >> a) & 1) == 35, "R34 enabled transitions 35")
        rho, p = literal_invariants(
            [(q, a, spec["step"][q][a]) for q in range(7) for a in range(7)
             if (spec["masks"][q] >> a) & 1], 3)
        C.check(rho == 3, "R34 transition-relation conflict order 3")
        C.check(all(v == 1 for v in p.values()), "R34 prime multiplicity all 1")
        rr = res["round34_witness_replay"]
        C.check(rr["own_verifier_accepts"] and rr["matches_expected"], "stored R34 replay flags")
        C.check(rr["raw_join_loss"] == 1 and rr["box_nerve_H1_gf2"] == 0, "stored R34 replay loss/H1")
        C.check(rr["conflict_order_rho"] == 3 and rr["all_prime_multiplicity_1"], "stored R34 replay conflict")
        C.check(rr["support_cover_H1_gf2"] == [0, 0], "stored R34 support cover H1")

    # ---- Separation summary: join loss/premium vary, conflict/prime/H1 blind ----
    C.check(r3["max_raw_join_loss"] == 0 and r4["max_raw_join_loss"] == 0
            and r34["peak_premium"] == 3 and res["round34_witness_replay"]["raw_join_loss"] == 1,
            "separation: zero-premium boxes vs positive-premium R34 replay")
    C.check(res["round34_witness_replay"]["box_nerve_H1_gf2"] == 0
            and res["round34_witness_replay"]["support_cover_H1_gf2"] == [0, 0],
            "H1 blind to operational loss/premium")
    C.check(res["round34_witness_replay"]["all_prime_multiplicity_1"], "prime multiplicity blind")

    out = {"ok": not C.failures, "checks": C.n, "failures": C.failures[:20]}
    print(json.dumps(out, indent=2, sort_keys=True))
    if C.failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
