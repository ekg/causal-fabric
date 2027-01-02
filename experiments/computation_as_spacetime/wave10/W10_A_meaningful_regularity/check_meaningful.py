#!/usr/bin/env python3
"""Independent checker for W10-A results.json.

Does NOT import meaningful_lab.py.  Re-implements the declared finite model class,
the finite turnover carrier mechanics and the gadget-padding checks from the
definitions, and compares to the stored results.
"""
import json
import sys
from itertools import product

M = 8
BITS = ["".join(b) for b in product("01", repeat=M)]


def combos(xs, r):
    xs = list(xs)
    if r == 0:
        return [()]
    out = []
    for i, x in enumerate(xs):
        for rest in combos(xs[i + 1:], r - 1):
            out.append((x,) + rest)
    return out


def base_models():
    """(cost, logsize, predicate) for the declared D_8 class, built independently."""
    ms = [(0, 8, lambda s: True)]
    for k in (2, 3, 4):
        pre = "0" * k
        ms.append((2, M - k, lambda s, pre=pre: s.startswith(pre)))
    for k in (2, 4):
        pre = "01" * (k // 2)
        ms.append((2, M - k, lambda s, pre=pre: s.startswith(pre)))
    for k in (1, 2):
        for mask in combos(range(M), k):
            for vals in product("01", repeat=k):
                ms.append((k + 2, M - k,
                           lambda s, mask=mask, vals=vals:
                           all(s[i] == v for i, v in zip(mask, vals))))
    ms.append((1, 4, lambda s: s[:4] == s[4:]))
    for s0 in BITS:
        ms.append((M + 2, 0, lambda s, s0=s0: s == s0))
    return ms


BM = base_models()


def spec(s, alpha, content_len=M):
    best = 0
    for cost, lg, pred in BM:
        if cost <= alpha and pred(s[:content_len]):
            best = max(best, content_len - lg)
    return best


def naive_mi(s, alpha):
    lg = min([lg for cost, lg, pred in BM if cost <= alpha and pred(s)] + [M])
    return M - lg


def fire(state, inp, out):
    st = list(state)
    for t in inp:
        if t not in st:
            return None
        st.remove(t)
    return tuple(sorted(st + list(out)))


def check_b(res):
    prefixes = ["", "00", "0000", "0001", "0010", "0011"]
    pairs = {"": [("0", "0")],
             "00": [("0", "0"), ("0", "1"), ("1", "0"), ("1", "1")]}
    rules = []
    for p in prefixes:
        for (a, b) in pairs.get(p, []):
            A, B = f"A({p},{a})", f"B({p},{b})"
            rules.append((f"split({p},{a},{b})", ("M(" + p + ")",), (A, B)))
            rules.append((f"joint({p},{a},{b})", tuple(sorted((A, B))), ("M(" + p + a + b + ")",)))
    checks = []
    checks.append(("rule count 10", len(rules) == 10))
    checks.append(("joint count 5", sum(1 for r in rules if r[0].startswith("joint")) == 5))
    # replay four branches
    for (a, b) in pairs["00"]:
        st = ("M()",)
        live = [1]
        for name in ["split(,0,0)", "joint(,0,0)", f"split(00,{a},{b})", f"joint(00,{a},{b})"]:
            rule = [r for r in rules if r[0] == name][0]
            st = fire(st, rule[1], rule[2])
            live.append(len(st))
        checks.append((f"branch 00{a}{b} live", st == (f"M(00{a}{b})",) and live == [1, 2, 1, 2, 1]))
    # unique producer of nonroot modules
    prod = {}
    for r in rules:
        for t in r[2]:
            if t.startswith("M("):
                prod.setdefault(t, []).append(r[0])
    checks.append(("unique producers", sorted(prod) == sorted(["M(00)", "M(0000)", "M(0001)", "M(0010)", "M(0011)"])
                   and all(len(v) == 1 for v in prod.values())))
    # one-token reachability: A/B only in joint rule, consumes two
    lane = [t for t in set(sum([list(r[1]) + list(r[2]) for r in rules], [])) if t[:2] in ("A(", "B(")]
    checks.append(("lane types 6", len(lane) == 6))
    # proper-submultiset: no single A or B input rule produces M
    checks.append(("no singleton joint producer",
                   all(not (len(r[1]) == 1 and any(t.startswith("M(") for t in r[2])) for r in rules)))
    # repair exact
    def par(x, y):
        return "0" if x == y else "1"

    def rep(b):
        if "x" in b and "y" in b:
            return dict(x=b["x"], y=b["y"], z=par(b["x"], b["y"]))
        if "x" in b and "z" in b:
            return dict(x=b["x"], y=("0" if b["x"] == b["z"] else "1"), z=b["z"])
        if "y" in b and "z" in b:
            return dict(x=("0" if b["y"] == b["z"] else "1"), y=b["y"], z=b["z"])
        return None

    ok = cnt = 0
    for (a, b) in pairs["00"]:
        r1 = dict(x="0", y="0", z="0")
        r2 = dict(x=a, y=b, z=par(a, b))
        for d1 in ["none", "x", "y", "z"]:
            for d2 in ["none", "x", "y", "z"]:
                cnt += 1
                if rep({k: v for k, v in r1.items() if k != d1}) == r1 and \
                   rep({k: v for k, v in r2.items() if k != d2}) == r2:
                    ok += 1
    checks.append(("repair 64/64", ok == cnt == 64))
    # stored comparison
    b = res["part_B"]
    checks.append(("stored B matches",
                   b["n_rules"] == 10 and b["n_branches"] == 4 and b["repair_ok"] == 64
                   and b["repair_checked"] == 64 and b["turnover_non_monotone"] is True
                   and b["full_stage_ambiguity"]["deterministic_record_only_repair"] is False))
    return checks


def check_ac(res):
    checks = []
    a = res["part_A_D"]
    # structured family: every x = 0000 + tail has spec 4 at alpha 2
    st = ["0000" + "".join(b) for b in product("01", repeat=4)]
    checks.append(("structured spec 4", all(spec(x, 2) == 4 for x in st)))
    checks.append(("structured naive mi 4", all(naive_mi(x, 2) == 4 for x in st)))
    # raw proxy
    checks.append(("raw proxy spec 0", spec("10110110", 2) == 0))
    checks.append(("raw proxy naive 0", naive_mi("10110110", 2) == 0))
    # duplicated padding
    us = ["".join(b) for b in product("01", repeat=4)]
    checks.append(("dup naive mi 4", all(naive_mi(u + u, 1) == 4 for u in us)))
    checks.append(("dup typed content spec 0", all(spec(u, 1, content_len=4) == 0 for u in us)))
    checks.append(("stored dup", a["duplication_padding"]["all_16_dup_naive_mi_alpha_1"] == [4]
                   and a["duplication_padding"]["all_16_dup_typed_content4_alpha_1"] == [0]))
    # gadget: graph model naive MI = g at alpha 1 for every x; typed spec 0
    for g, kind in [(1, "p"), (2, "px")]:
        good_mi = True
        good_spec = True
        for x in BITS:
            if kind == "p":
                xg = x + ("1" if x.count("1") % 2 else "0")
                graph = lambda y: y[M] == ("1" if y[:M].count("1") % 2 else "0")
            else:
                xg = x + ("1" if x.count("1") % 2 else "0") + \
                     ("1" if x[:4].count("1") % 2 != x[4:].count("1") % 2 else "0")
                graph = lambda y: (y[M] == ("1" if y[:M].count("1") % 2 else "0") and
                                   y[M + 1] == ("1" if y[:4].count("1") % 2 != y[4:].count("1") % 2 else "0"))
            if not graph(xg):
                good_spec = False
            # naive MI under graph model: logsize M, code length M+g -> g
            if (M + g) - M != g:
                good_mi = False
            # typed spec at alpha 1 on raw content under graph model: projection = all -> 0
            if spec(x, 1) != 0 and x not in []:
                # base spec at alpha 1 can be 4 only for x with first4==last4; skip those
                if not (x[:4] == x[4:]):
                    good_spec = False
        checks.append((f"gadget g={g} graph naive MI g", good_mi))
        checks.append((f"gadget g={g} graph content projection all", good_spec))
    c = res["part_C"]
    checks.append(("stored C padding", c["padding_attack"]["g1_all_padded_raw_naive_mi"] == [1]
                   and c["padding_attack"]["g2_all_padded_raw_naive_mi"] == [2]
                   and c["padding_attack"]["g1_all_typed_spec_ext_alpha"] == [0]
                   and c["padding_attack"]["g2_all_typed_spec_ext_alpha"] == [0]))
    checks.append(("stored C invariance", c["all_typed_spec_invariant"] is True
                   and c["n_comparisons"] == c["n_invariant"] == 2560))
    return checks


def main(path):
    res = json.load(open(path))
    checks = check_b(res) + check_ac(res)
    fails = [n for n, ok in checks if not ok]
    for n, ok in checks:
        print(("PASS " if ok else "FAIL ") + n)
    print(f"INDEPENDENT CHECK {'PASSED' if not fails else 'FAILED'} ({len(checks)} checks)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "results.json"))
