#!/usr/bin/env python3
"""Independent checker for W11-E results.json (stdlib only; does not import the producer)."""
import json, os, sys
from itertools import product

STATES = set(product((0, 1), repeat=4))
ADJ = [(0, 1), (1, 2), (2, 3)]

def rules_copy():
    return [("copy", a, b) for a, b in ADJ] + [("copy", b, a) for a, b in ADJ]

def rules_cnot():
    return [("cnot", a, b) for a, b in ADJ] + [("cnot", b, a) for a, b in ADJ]

def rules_flip():
    return [("flip", i, -1) for i in range(4)]

def sup(r):
    return {r[1]} if r[0] == "flip" else {r[1], r[2]}

def step(r, x):
    y = list(x)
    if r[0] == "copy":
        y[r[2]] = y[r[1]]
    elif r[0] == "cnot":
        y[r[2]] = 1 - y[r[1]]
    elif r[0] == "flip":
        y[r[1]] = 1 - y[r[1]]
    return tuple(y)

def fixpoint(seeds, rules):
    cur = set(seeds)
    changed = True
    while changed:
        changed = False
        for x in list(cur):
            for r in rules:
                y = step(r, x)
                if y not in cur:
                    cur.add(y); changed = True
    return cur

def S(s):
    return tuple(int(c) for c in s)

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "results.json")) as f:
        res = json.load(f)
    checks = []
    def ck(name, cond):
        checks.append((name, bool(cond)))

    ck("results_all_checks_pass", res["all_checks_pass"] is True)
    ck("results_check_count_match", res["checks_count"] == res["checks_passed"])

    RC, RCN = rules_copy(), rules_copy() + rules_cnot()
    # code families
    A = {0: S("0000"), 1: S("1111")}
    B = {0: S("0101"), 1: S("1010")}
    ck("A_B_disjoint", set(A.values()).isdisjoint(set(B.values())))

    # behavior signatures x0 baseline + single-site zero/flip immediate readouts
    def sig(x):
        zeros = tuple((list(x[:i]) + [0] + list(x[i+1:]))[0] for i in range(4))
        flips = tuple((list(x[:i]) + [1-x[i]] + list(x[i+1:]))[0] for i in range(4))
        return (x[0], zeros, flips)
    ck("beh_1111_1010_1000", sig(S("1111")) == sig(S("1010")) == sig(S("1000")))
    ck("beh_0000_0101", sig(S("0000")) == sig(S("0101")))

    # repair closure: from every damaged realization some same-type state is reachable
    def rep_closed(reals, tau, rules, dmgf):
        for x in reals:
            for d in dmgf(x):
                if not any(tau(z) for z in fixpoint([d], rules)):
                    return False
        return True
    def dmg_all(x):
        out = []
        for i in range(4):
            y = list(x); y[i] = 0; out.append(tuple(y))
            y = list(x); y[i] = 1 - y[i]; out.append(tuple(y))
        return out
    def dmg0(x):
        y = list(x); y[0] = 0
        z = list(x); z[0] = 1 - z[0]
        return [tuple(y), tuple(z)]
    ck("rep_1111_copy", rep_closed([S("1111")], lambda z: z == S("1111"), RC, dmg_all))
    ck("alt_1010_copy_fails", not rep_closed([S("1010")], lambda z: z == S("1010"), RC, dmg_all))
    ck("alt_1010_cn_ok", rep_closed([S("1010")], lambda z: z == S("1010"), RCN, dmg_all))
    ck("single_1_copy_fails", not rep_closed([S("1000")], lambda z: z[0] == 1, RC, dmg0))
    ck("single_1_cn_ok", rep_closed([S("1000")], lambda z: z[0] == 1, RCN, dmg0))
    H = [S("0000"), S("1111")]
    ck("hom_copy_ok", rep_closed(H, lambda z: len(set(z)) == 1, RC, dmg_all))

    # Logical-bit target variant (audit-fix E7): tau_bit1(x) <=> x in {1111,1010}.
    # This is distinct from encoding-specific targets {1111} / {1010}.
    bit1 = lambda z: z in (S("1111"), S("1010"))
    bit0 = lambda z: z in (S("0000"), S("0101"))
    ck("logical_bit1_from_1111_copy_ok", rep_closed([S("1111")], bit1, RC, dmg_all))
    ck("logical_bit1_from_1010_copy_ok", rep_closed([S("1010")], bit1, RC, dmg_all))
    ck("logical_bit1_rcn_ok", rep_closed([S("1111")], bit1, RCN, dmg_all)
       and rep_closed([S("1010")], bit1, RCN, dmg_all))
    ck("logical_bit0_copy_ok", rep_closed([S("0000")], bit0, RC, dmg_all)
       and rep_closed([S("0101")], bit0, RC, dmg_all))
    ck("results_target_predicates_recorded",
       "encoding_specific" in res.get("repair_target_predicates", {})
       and "logical_bit" in res.get("repair_target_predicates", {}))
    ck("results_logical_bit_flags", all(
        res["repair_closure"][k] for k in (
            "bit1_from_1111_Rcopy", "bit1_from_1010_Rcopy",
            "bit1_from_1111_Rcn", "bit1_from_1010_Rcn")))

    # encoding conversion A<->B under copy+cnot
    ck("A_to_B_reachable", B[1] in fixpoint([A[1]], RCN) and B[0] in fixpoint([A[0]], RCN))
    ck("B_to_A_reachable", A[1] in fixpoint([B[1]], RCN) and A[0] in fixpoint([B[0]], RCN))

    # replacement growth and disjoint support
    x = S("1100")
    x = step(("copy", 1, 2), x); ck("growth_1110", x == S("1110"))
    x = step(("copy", 2, 3), x); ck("growth_1111", x == S("1111"))
    y = tuple(0 if i < 2 else x[i] for i in range(4))
    ck("post_zero_0011", y == S("0011"))
    ck("pair_realizations_both", x[0] == x[1] and x[2] == x[3])

    # post-cut local rule sets
    def local(rules):
        return [r for r in rules if sup(r) <= {0, 1} or sup(r) <= {2, 3}]
    UC, UF = local(RC), local(RC + rules_cnot() + rules_flip())
    def rel(seeds, rules, dec):
        R = fixpoint(seeds, rules)
        rr = sorted(set((dec(x[:2]), dec(x[2:])) for x in R))
        PL = sorted(set(a for a, b in rr)); PR = sorted(set(b for a, b in rr))
        prod = sorted((a, b) for a in PL for b in PR)
        return rr, rr == prod
    d0 = lambda p: p[0]
    rA, pA = rel([A[0], A[1]], UC, d0)
    rB, pB = rel([B[0], B[1]], UC, d0)
    rAf, pAf = rel([A[0], A[1]], [], d0)
    rBf, pBf = rel([B[0], B[1]], [], d0)
    rAu, pAu = rel([A[0], A[1]], UF, d0)
    rBu, pBu = rel([B[0], B[1]], UF, d0)
    ck("frozen_both_diagonal", rAf == [(0, 0), (1, 1)] and rBf == [(0, 0), (1, 1)])
    ck("copy_retains_A", rA == [(0, 0), (1, 1)] and not pA)
    ck("copy_erases_B", pB)
    ck("full_erases_both", pAu and pBu)
    # one-sided noise on A under copy + local flips in L only
    LF = [r for r in RC if sup(r) <= {0, 1}] + [("flip", i, -1) for i in (0, 1)]
    r, isp = rel([A[0], A[1]], LF, d0)
    ck("one_sided_noise_erases_A", isp)
    # frozen raw representation differs A/B, both non-product
    prawA = sorted(set((x[:2], x[2:]) for x in [A[0], A[1]]))
    prawB = sorted(set((x[:2], x[2:]) for x in [B[0], B[1]]))
    ck("frozen_raw_repr_differs_nonproduct_A", prawA != prawB and len(prawA) == 2)
    # memory without repair-closed local objects (single sites at 0 and 2, frozen)
    r, isp = rel([S("0000"), S("1010")], [], d0)
    ck("memory_without_object", r == [(0, 0), (1, 1)] and not isp)

    # causal dependency DAG of witness history
    hist = [("copy", 0, 1), ("copy", 1, 2), ("copy", 2, 3), ("copy", 1, 0), ("copy", 3, 2)]
    n = len(hist)
    def path(i, j):
        seen = set(); stack = [i]
        while stack:
            k = stack.pop()
            if k == j and k != i: return True
            if k in seen: continue
            seen.add(k)
            for l in range(k + 1, n):
                if sup(hist[k]) & sup(hist[l]):
                    stack.append(l)
        return False
    ck("pre_chain_paths", path(0, 1) and path(1, 2) and path(0, 2))
    ck("post_LR_separated", (not path(3, 4)) and (not path(4, 3)))
    ck("post_support_disjoint", sup(hist[3]).isdisjoint(sup(hist[4])))

    # scale maps
    clean_states = fixpoint([A[0], A[1]], UC)
    first_rel = sorted(set((x[0], x[2]) for x in clean_states))
    prod_first = (first_rel == sorted(set((a, b) for a in {p[0] for p in first_rel} for b in {p[1] for p in first_rel})))
    eq_rel = sorted(set((int(x[0] == x[1]), int(x[2] == x[3])) for x in clean_states))
    ck("scale_first_preserves", not prod_first)
    ck("scale_eq_destroys", len(eq_rel) == 1)
    prod_micro = [(a, b) for a in (0, 1) for b in (0, 1)]
    nc = sorted(set((a, a & b) for a, b in prod_micro))
    ck("noncomponentwise_spurious", len(nc) == 3)

    # componentwise no-spurious theorem finite check (all nonempty relations on {0,1}^2, all maps)
    allp = [(0, 0), (0, 1), (1, 0), (1, 1)]
    funcs = [(0, 0), (0, 1), (1, 0), (1, 1)]
    def isprod(r):
        L = {a for a, b in r}; R = {b for a, b in r}
        return r == {(a, b) for a in L for b in R}
    ok = True
    from itertools import combinations
    for k in range(1, 5):
        for comb in combinations(allp, k):
            r = set(comb)
            if not isprod(r):
                continue
            for f in funcs:
                for g in funcs:
                    if not isprod({(f[a], g[b]) for a, b in r}):
                        ok = False
    ck("componentwise_theorem_finite", ok)

    failed = [name for name, v in checks if not v]
    print("INDEPENDENT CHECK:", len(checks) - len(failed), "/", len(checks), "passed; ok=", not failed)
    if failed:
        print("FAILED:", failed)
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())
