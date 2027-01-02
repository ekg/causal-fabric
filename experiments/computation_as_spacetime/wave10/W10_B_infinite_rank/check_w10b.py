#!/usr/bin/env python3
"""Independent checker for W10-B lab output (does not import w10b_lab)."""

import json
import sys
from itertools import combinations, product

TOTAL = 0
FAILS = []


def ck(name, cond, detail=None):
    global TOTAL
    TOTAL += 1
    if not cond:
        FAILS.append((name, detail))
        print(f"FAIL {name}: {detail}")


def eval_cut(bits, a):
    n = len(bits)
    m = n + 2
    P = {0} | {i + 2 for i, b in enumerate(bits) if b}
    comp = set(range(m)) - P
    return int(any((a >> i) & 1 for i in P) and any((a >> j) & 1 for j in comp))


def table(bits):
    m = len(bits) + 2
    return tuple(eval_cut(bits, a) for a in range(1 << m))


def mono(tt, m):
    for a in range(1 << m):
        if not tt[a]:
            continue
        for i in range(m):
            if not (a >> i) & 1 and not tt[a | (1 << i)]:
                return False
    return True


def is_conj(tt, m):
    for mask in range(1, 1 << m):
        if all(tt[a] == int((a & mask) == mask) for a in range(1 << m)):
            return True
    return False


def is_disj(tt, m):
    for mask in range(1, 1 << m):
        if all(tt[a] == int((a & mask) != 0) for a in range(1 << m)):
            return True
    return False


def main(path):
    with open(path, encoding="utf-8") as fh:
        res = json.load(fh)
    ck("json_all_pass", res["all_checks_pass"] is True)
    ck("json_total", res["checks_total"] == res["checks_passed"])
    parts = res["parts"]

    # Part A recomputation
    for n in (1, 2, 3):
        tabs = [table(bits) for bits in product((0, 1), repeat=n)]
        ck(f"A_count_{n}", len(set(tabs)) == 2 ** n)
        for bits in product((0, 1), repeat=n):
            tt = table(bits)
            m = n + 2
            ck(f"A_mono_{n}_{bits}", mono(tt, m))
            ck(f"A_notconj_{n}_{bits}", not is_conj(tt, m))
            ck(f"A_notdisj_{n}_{bits}", not is_disj(tt, m))
    ck("A_part_counts", parts["A"]["cut_counts_by_n"] == {"1": 2, "2": 4, "3": 8})

    # Part B recomputation on same finite domain
    N = 6
    TOP = 7
    dom = list(range(TOP + 1))

    def imp(P, b):
        return (max(P) if P else 0) >= b

    subs = [set(c) for r in range(len(dom) + 1) for c in combinations(dom, r)]
    i1 = all(imp(P, b) <= imp(Q, b) for P in subs for Q in subs if P <= Q for b in dom)
    i2 = all(imp({b}, b) for b in dom)
    i4 = all(imp({a, b}, max(a, b)) and imp({max(a, b)}, a) and imp({max(a, b)}, b)
             for a in dom for b in dom)
    ck("B_i1", i1)
    ck("B_i2", i2)
    ck("B_i4", i4)
    ck("B_top_all", all(imp({TOP}, b) for b in dom))
    ck("B_part", parts["B"]["axioms_hold_on_finite_segment"] is True
       and parts["B"]["incomparable_pairs"] == 0
       and parts["B"]["M_of_top_size"] == len(dom))

    # Part C recomputation of Dedekind numbers m=0..3 (m=4 cheaper via independent check of 168?)
    def ded(m):
        c = 0
        for code in range(1 << (1 << m)):
            tt = tuple((code >> a) & 1 for a in range(1 << m))
            if mono(tt, m):
                c += 1
        return c

    ck("C_dedekind_2", ded(2) == 6)
    ck("C_dedekind_3", ded(3) == 20)
    ck("C_part", parts["C"]["dedekind_counts_m0_to_m4"] == [2, 3, 6, 20, 168]
       and parts["C"]["monotone_functions_arity_le_3"] == 31)

    # Part D recomputation
    nodes = [bits for n in (1, 2, 3) for bits in product((0, 1), repeat=n)]
    keys = []
    for bits in nodes:
        tt = table(bits)
        m = len(bits) + 2
        ck(f"D_cut_{bits}", mono(tt, m) and not is_conj(tt, m) and not is_disj(tt, m))
        keys.append((m, tt))
        if len(bits) > 1:
            parent = table(bits[:-1])
            ck(f"D_res_{bits}", tt[:len(parent)] == parent)
    ck("D_distinct", len(set(keys)) == 14)
    # 8 branches distinct at depth 1/2/3
    traces = {tuple(table(b[:k]) for k in (1, 2, 3))
              for b in product((0, 1), repeat=3)}
    ck("D_branch_distinct", len(traces) == 8)
    ck("D_part", parts["D"]["tree_nodes"] == 14
       and parts["D"]["edges_checked"] == 12
       and parts["D"]["restriction_coherent"] is True
       and parts["D"]["all_jsep_witnesses"] is True)

    # Part E: independent count of downward-closed trees depth<=3 = 676
    nonroot = nodes
    count = 0
    for mask in range(1 << len(nonroot)):
        s = {()}
        for i, p in enumerate(nonroot):
            if (mask >> i) & 1:
                s.add(p)
        if all(tuple(q[:i]) in s for q in s for i in range(len(q))):
            count += 1
    ck("E_tree_count", count == 676)
    ck("E_part", parts["E"]["binary_trees_depth_le_3"] == 676
       and parts["E"]["single_path_trees"] == 15
       and parts["E"]["total_up_to_depth_2"] == parts["E"]["greedy_paths_ok"])

    if FAILS:
        print(f"FAILED {len(FAILS)}/{TOTAL}")
        return 1
    print(f"ALL CHECKS PASSED ({TOTAL} independent checks)")
    return 0


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "results.json"
    raise SystemExit(main(path))
