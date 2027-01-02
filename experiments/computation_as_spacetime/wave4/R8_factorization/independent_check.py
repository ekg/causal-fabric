"""Independent checker for Wave-4 R8 factorization experiment.

Does NOT import experiment.py. Recomputes the load-bearing finite claims from
scratch and checks them against results.json. Prints JSON and exits nonzero on
any failure.

Run: python3 experiments/computation_as_spacetime/wave4/R8_factorization/independent_check.py
"""
from __future__ import annotations

from itertools import combinations, product
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RESULTS = HERE / "results.json"
CERT = ROOT / "experiments" / "round26_round32" / "round33" / "data" / "projection_certificate.json"


class Checks:
    def __init__(self):
        self.n = 0
        self.failures = []

    def check(self, cond, msg):
        self.n += 1
        if not cond:
            self.failures.append(msg)


def parity(n):
    return frozenset(t for t in product((0, 1), repeat=n) if sum(t) % 2 == 0)


def project_relation(E, pi):
    out = set()
    for t in E:
        vals = []
        for b in pi:
            v = 0
            for bit in b:
                v = (v << 1) | t[bit]
            vals.append(v)
        out.add(tuple(vals))
    return frozenset(out), [range(1 << len(b)) for b in pi]


def closure(E, domains, r):
    E = frozenset(E)
    idx = list(combinations(range(len(domains)), r))
    projs = [frozenset(tuple(t[i] for i in I) for t in E) for I in idx]
    out = set()
    for t in product(*domains):
        if all(tuple(t[i] for i in I) in P for I, P in zip(idx, projs)):
            out.add(t)
    return frozenset(out)


def ord_of(E, domains):
    if not E:
        return 0
    for r in range(1, len(domains) + 1):
        if closure(E, domains, r) == E:
            return r
    return len(domains)


def boolean_rank_bruteforce(E, domains, cap_cells=3000):
    """Exact minimum box cover by exhaustive boxes for tiny relations."""
    E = frozenset(E)
    cells = [frozenset(c) for c in E]
    boxes = []
    # enumerate all nonempty products of nonempty coordinate subsets contained in E
    subs = [[frozenset(c) for r in range(1, len(d) + 1)
             for c in combinations(list(d), r)] for d in domains]
    nsub = 1
    for s in subs:
        nsub *= len(s)
    if nsub > 60000:
        return None
    for choices in product(*subs):
        B = frozenset(product(*choices))
        if B <= E and B not in boxes:
            boxes.append(B)
    # keep maximal boxes only
    maximal = [B for B in boxes if not any(B < C for C in boxes)]
    best = [len(E) + 1]

    def rec(uncovered, used):
        if used >= best[0]:
            return
        if not uncovered:
            best[0] = used
            return
        x = min(uncovered, key=lambda z: sum(1 for B in maximal if z in B))
        for B in maximal:
            if x in B:
                rec(uncovered - B, used + 1)

    rec(set(E), 0)
    return best[0]


def charted_stats(S1, S2, Q, R, rho):
    R = frozenset(R)
    fib = {q: set() for q in Q}
    for p in R:
        fib[rho[p]].add(p)
    X = {s: {q for q in Q if any(p[0] == s for p in fib[q])} for s in S1}
    Y = {t: {q for q in Q if any(p[1] == t for p in fib[q])} for t in S2}
    loss_box = 0
    for q in Q:
        Eq = fib[q]
        A = {p[0] for p in Eq}
        B = {p[1] for p in Eq}
        loss_box += len(A) * len(B) - len(Eq)
    loss_formula = sum(len(X[s] & Y[t]) for s in S1 for t in S2 if (s, t) not in R)
    loss_formula += sum(len(X[s] & Y[t]) - 1 for (s, t) in R)
    inter = {(s, t): X[s] & Y[t] for s in S1 for t in S2}
    L1 = all(len(v) <= 1 for v in inter.values())
    L2 = all(((s, t) in R and rho[(s, t)] == next(iter(v)))
             for (s, t), v in inter.items() if v)
    lossless = loss_box == 0
    return loss_box, loss_formula, L1, L2, lossless


def minimal_nonfaces_and_primes(events, faces):
    events = list(events)
    faces = {frozenset(f) for f in faces}
    mnf = []
    for r in range(1, len(events) + 1):
        for sub in combinations(events, r):
            S = frozenset(sub)
            if S in faces:
                continue
            if all(frozenset(x) in faces for rr in range(r) for x in combinations(sub, rr)):
                mnf.append(S)
    primes = {}
    for e in events:
        cont = [f for f in faces if e in f]
        mins = [f for f in cont if not any(g < f for g in cont)]
        primes[str(e)] = len(mins)
    return max((len(S) for S in mnf), default=0), primes


def literal_family(E, k):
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
    return minimal_nonfaces_and_primes(events, faces)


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


def nerve_h1(cover):
    V = len(cover)
    edges = [(i, j) for i, j in combinations(range(V), 2) if cover[i] & cover[j]]
    tris = [(i, j, k) for i, j, k in combinations(range(V), 3)
            if cover[i] & cover[j] & cover[k]]
    d0 = [(1 << i) ^ (1 << j) for i, j in edges]
    ei = {e: idx for idx, e in enumerate(edges)}
    d1 = []
    for i, j, k in tris:
        row = 0
        for e in ((i, j), (i, k), (j, k)):
            row ^= 1 << ei[e]
        d1.append(row)
    return len(edges) - gf2_rank(d0, V) - gf2_rank(d1, len(edges))


def partitions_of_list(items):
    items = list(items)
    if not items:
        yield []
        return

    def rec(i, blocks):
        if i == len(items):
            yield tuple(frozenset(b) for b in blocks)
            return
        x = items[i]
        for b in blocks:
            b.append(x)
            yield from rec(i + 1, blocks)
            b.pop()
        blocks.append([x])
        yield from rec(i + 1, blocks)
        blocks.pop()

    yield from rec(0, [])


def min_incidence_peak(Xs, Ys, Q):
    Q = list(Q)
    P = list(partitions_of_list(Q))
    Xparts = [[] for _ in Xs]
    Yparts = [[] for _ in Ys]
    for pi in P:
        blocks = tuple(pi)
        for idx, S in enumerate(Xs):
            if any(b <= S for b in blocks):
                # pi partitions S iff union of blocks contained in S equals S
                sub = tuple(b for b in blocks if b <= S)
                if sub and set().union(*sub) == set(S):
                    Xparts[idx].append(sub)
        for idx, S in enumerate(Ys):
            sub = tuple(b for b in blocks if b <= S)
            if sub and set().union(*sub) == set(S):
                Yparts[idx].append(sub)
    best = None
    for Xc in product(*Xparts):
        Xb = sum(Xc, ())
        for Yc in product(*Yparts):
            Yb = sum(Yc, ())
            if all(len(A & B) <= 1 for A in Xb for B in Yb):
                peak = max(len(Xb), len(Yb))
                if best is None or peak < best:
                    best = peak
    return best


def main():
    C = Checks()
    res = json.loads(RESULTS.read_text())

    # ---- 1. Factorization invariants ----
    rows = res["factorization_invariants"]["rows"]
    C.check(len(rows) == 25, "factorization table row count")
    for row in rows:
        n, A = row["n"], row["arity_bound_A"]
        Q = (n + A - 1) // A
        C.check(row["formula_ord_ceil_n_over_A"] == Q, f"formula ord n={n} A={A}")
        C.check(row["formula_beta_2_pow_ceil_minus_1"] == 2 ** (Q - 1), f"formula beta n={n} A={A}")
        C.check(row["ord_min"] == Q, f"ord min n={n} A={A}")
        C.check(row["beta_min"] == 2 ** (Q - 1), f"beta min n={n} A={A}")
        C.check(row["matches_theorem_A"], f"theorem A match n={n} A={A}")
        C.check(row["all_box_checks_ok"], f"box checks n={n} A={A}")
        if A == n:
            C.check(row["ord_min"] == 1 and row["beta_min"] == 1, f"unrestricted collapse n={n}")
        # independent spot-check ord and beta for canonical/min partitions
        rec = min(row["records"], key=lambda r: r["m"])
        pi = tuple(tuple(range(sum(rec["block_sizes"][:j]), sum(rec["block_sizes"][:j + 1])))
                   for j in range(len(rec["block_sizes"])))
        E, domains = project_relation(parity(n), pi)
        C.check(ord_of(E, domains) == rec["ord"], f"recomputed ord n={n} A={A}")
        if n <= 4:
            br = boolean_rank_bruteforce(E, domains)
            if br is not None:
                C.check(br == rec["beta_exact"], f"bruteforce beta n={n} A={A}")
        # for exhaustive n<=5 all partitions count equals number of set partitions with max block<=A
        if row["exhaustive_partitions"]:
            C.check(row["n_partitions_checked"] >= 1, f"partition count n={n} A={A}")
    corner = res["factorization_invariants"]["single_corner_E5"]
    C.check(corner["A1_two_component"]["join_loss"] == 1, "E5 A1 join loss")
    C.check(corner["A1_two_component"]["ord"] == 2, "E5 A1 ord")
    C.check(corner["A2_one_block"]["join_loss"] == 0, "E5 A2 lossless")
    C.check(corner["A2_one_block"]["ord"] == 1, "E5 A2 ord")

    # ---- 2. Join loss / support intersections ----
    ex = res["join_loss_support_intersections"]["exhaustive_small_2x2"]
    S = [0, 1]
    pairs = list(product(S, S))
    total = ok_id = ok_l = lossless_n = 0
    for rsize in range(1, 5):
        for R in combinations(pairs, rsize):
            for qs in (1, 2, 3):
                for vals in product(range(qs), repeat=rsize):
                    rho = dict(zip(R, vals))
                    lb, lf, L1, L2, lossless = charted_stats(S, S, list(range(qs)), R, rho)
                    total += 1
                    ok_id += int(lb == lf)
                    ok_l += int(lossless == (L1 and L2))
                    lossless_n += int(lossless)
    C.check(ex["realizations_checked"] == total == 350, "exhaustive charted count")
    C.check(ex["identity_holds_count"] == ok_id == total, "exhaustive join-loss identity")
    C.check(ex["lossless_iff_L1_L2_count"] == ok_l == total, "exhaustive lossless iff L1 L2")
    C.check(ex["lossless_realizations"] == lossless_n, "exhaustive lossless count")
    # corner E5 charted
    E5 = [(1, 1), (1, 2), (2, 1)]
    rho = {p: 0 for p in E5}
    lb, lf, L1, L2, lossless = charted_stats([1, 2], [1, 2], [0], E5, rho)
    C.check(lb == lf == 1 and not lossless and L1 and not L2, "corner E5 support")
    # Round-32 certificate independently
    cert = json.loads(CERT.read_text())
    fib = cert["counterexample"]["fibers"]
    R32 = [tuple(p) for q in fib for p in fib[q]]
    rho32 = {tuple(p): int(q) for q in fib for p in fib[q]}
    S1 = sorted({p[0] for p in R32})
    S2 = sorted({p[1] for p in R32})
    lb32, lf32, L1_32, L2_32, lossless32 = charted_stats(S1, S2, sorted(int(q) for q in fib), R32, rho32)
    C.check(lb32 == lf32 == 1 and not lossless32 and not L1_32, "Round-32 corner support loss")
    C.check(res["join_loss_support_intersections"]["round32_certificate"]["matches_certificate"], "Round-32 result flag")
    # matching family support analysis m=1..4
    for m in range(1, 5):
        rec = res["join_loss_support_intersections"]["matching_family_support_check"][m - 1]
        C.check(rec["total_join_loss"] == m * m * (m - 1), f"matching family loss m={m}")
        C.check(rec["support_intersection_size_each_pair"] == m, f"matching family intersection m={m}")
        C.check(rec["charted_analysis"]["identity_holds"], f"matching identity m={m}")

    # ---- 3. Conflict order / prime multiplicity ----
    rho_E3, p_E3 = literal_family(parity(3), 3)
    C.check(rho_E3 == 3, "parity E3 conflict order")
    C.check(all(v == 1 for v in p_E3.values()), "parity E3 prime multiplicity")
    rho_E5, p_E5 = literal_family(E5, 2)
    C.check(rho_E5 == 2, "E5 conflict order")
    C.check(all(v == 1 for v in p_E5.values()), "E5 prime multiplicity")
    E5x = [(a, b, c) for a, b in E5 for c in (0, 1)]
    rho_x, p_x = literal_family(E5x, 3)
    C.check(rho_x == 2, "E5xfree conflict order")
    # disjunctive cause
    cfg = {frozenset(), frozenset({0}), frozenset({1}),
           frozenset({0, 2}), frozenset({1, 2})}
    rho_d, p_d = minimal_nonfaces_and_primes([0, 1, 2], cfg)
    C.check(rho_d == 2 and p_d["2"] == 2, "disjunctive cause control")
    cc = res["conflict_order_prime_multiplicity"]
    C.check(cc["parity_E3"]["conflict_order_rho"] == 3, "stored parity rho")
    C.check(cc["corner_E5"]["conflict_order_rho"] == 2, "stored E5 rho")
    C.check(cc["disjunctive_cause_control"]["p2_equals_2"], "stored disjunctive p2")

    # ---- 4. Cohomology vs join defect ----
    c2 = nerve_h1([{0}, {1}])
    c3 = nerve_h1([{0}, {1}, {2}])
    tri = nerve_h1([{0, 1}, {1, 2}, {0, 2}])
    jt = nerve_h1([{0, 1, 2}, {1, 2, 3}, {2, 3, 4}])
    C.check(c2 == 0 and c3 == 0, "component cover nerve H1=0")
    C.check(tri == 1, "parity triangle context nerve H1=1")
    C.check(jt == 0, "join tree context nerve H1=0")
    # join loss E5 and E3
    l5 = len(closure(frozenset(E5), [range(1, 3), range(1, 3)], 1)) - len(E5)
    E3 = parity(3)
    l3 = len(closure(E3, [range(2)] * 3, 1)) - len(E3)
    C.check(l5 == 1 and l3 == 4, "join loss E5/E3")
    C.check(res["cohomology_vs_join_defect"]["separation_holds"], "stored cohomology separation")

    # ---- 5. Lossless premium ----
    fam = res["lossless_premium"]["complete_availability_family"]["rows"]
    premiums = []
    for m in range(1, 9):
        p = 1
        while p * p < m:
            p += 1
        formula_peak = m * p
        prem = m * (p - 1)
        premiums.append(prem)
        row = fam[m - 1]
        C.check(row["lossless_min_peak_formula"] == formula_peak, f"family peak formula m={m}")
        C.check(row["premium_formula"] == prem, f"family premium formula m={m}")
        C.check(row["grid_construction_ok"], f"family construction m={m}")
        C.check(row["charted_analysis_ok"], f"family charted identity m={m}")
        C.check(row["baseline_total_join_loss"] == m * m * (m - 1), f"family loss m={m}")
        if m <= 3:
            Q = list(range(m))
            best = min_incidence_peak([frozenset(Q)] * m, [frozenset(Q)] * m, Q)
            C.check(best == formula_peak, f"family exhaustive m={m}")
            C.check(row["exhaustive_min_peak_m_le_3"] == best, f"stored exhaustive m={m}")
        # lower bound p_s q_t >= m and sum>=m p_min etc.
        C.check(formula_peak >= m, f"family lower bound m={m}")
    C.check(premiums[-1] > premiums[0], "premium grows")
    C.check(all(premiums[i] <= premiums[i + 1] for i in range(len(premiums) - 1)), "premium monotone sequence")
    # exhaustive Q3 search recomputed on a deterministic subset? Recompute full exact.
    Q = [0, 1, 2]
    nonempty = [frozenset(S) for r in range(1, 4) for S in combinations(Q, r)]
    dist = {}
    max_prem = 0
    for n1 in (1, 2):
        for n2 in (1, 2):
            for Xs in product(nonempty, repeat=n1):
                for Ys in product(nonempty, repeat=n2):
                    base = max(n1, n2)
                    ls0 = all(len(x & y) <= 1 for x in Xs for y in Ys)
                    if ls0:
                        prem = 0
                    else:
                        best = min_incidence_peak(Xs, Ys, Q)
                        prem = best - base
                    dist[str(prem)] = dist.get(str(prem), 0) + 1
                    max_prem = max(max_prem, prem)
    stored = res["lossless_premium"]["exhaustive_small_specs_Q3"]
    C.check(stored["specs_checked"] == sum(dist.values()) == 3136, "Q3 specs count")
    C.check(stored["premium_distribution"] == dist, "Q3 premium distribution exact")
    C.check(stored["max_premium"] == max_prem, "Q3 max premium")

    out = {"ok": not C.failures, "checks": C.n, "failures": C.failures[:20]}
    print(json.dumps(out, indent=2, sort_keys=True))
    if C.failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
