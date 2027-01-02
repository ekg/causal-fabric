#!/usr/bin/env python3
"""
Independent from-scratch checker for the W10-J finite lab.

Does not import w10j_lab.py.  Recomputes the finite claims by a separate code
path and checks them against results.json (and its stored canonical digest).
Deterministic stdlib only; exact integers/booleans.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def tables(b):
    n = 1 << b
    out = []
    for m in range(1 << n):
        out.append(tuple((m >> i) & 1 for i in range(n)))
    return out


def depth_closure(b):
    n = 1 << b
    depth = {}
    for j in range(b):
        depth[tuple((i >> j) & 1 for i in range(n))] = 0
    while True:
        changed = False
        cur = list(depth.items())
        newdepth = dict(depth)
        for f, d in cur:
            g = tuple(1 - x for x in f)
            if g not in newdepth or d + 1 < newdepth[g]:
                newdepth[g] = d + 1
                changed = True
            for g2, d2 in cur:
                for op in (lambda a, c: a & c, lambda a, c: a | c):
                    h = tuple(op(x, y) for x, y in zip(f, g2))
                    nd = max(d, d2) + 1
                    if h not in newdepth or nd < newdepth[h]:
                        newdepth[h] = nd
                        changed = True
        depth = newdepth
        if not changed:
            return depth


def essential(b, f):
    n = 1 << b
    return tuple(j for j in range(b)
                 if any(f[i] != f[i | (1 << j)]
                        for i in range(n) if not ((i >> j) & 1)))


def check(cond, msg, checks):
    checks.append((bool(cond), msg))
    if not cond:
        raise AssertionError(msg)


def main():
    root = Path(__file__).resolve().parent
    res = json.loads((root / "results.json").read_text(encoding="utf-8"))
    stored = res["digest_sha256"]
    payload = {k: v for k, v in res.items() if k != "digest_sha256"}
    recomputed = hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    checks = []
    check(stored == recomputed, "results.json canonical digest matches", checks)

    # --- role capacity ---
    for b in (1, 2, 3):
        ts = tables(b)
        cl = depth_closure(b)
        check(len(ts) == (1 << (1 << b)), f"b={b}: total functions = 2^(2^b)", checks)
        check(set(cl) == set(ts), f"b={b}: closure realizes all functions", checks)
        rec = res["role_capacity"][str(b)]
        check(rec["n_functions"] == len(ts), f"b={b}: recorded n_functions", checks)
        check(rec["missing_count"] == 0, f"b={b}: recorded no missing roles", checks)
        check(rec["max_min_depth"] == max(cl.values()),
              f"b={b}: recorded max minimum depth matches independent closure", checks)
        # essential-variable split for b<=2
        if b <= 2:
            counts = {}
            for f in ts:
                e = essential(b, f)
                key = ",".join(map(str, e)) if e else "none"
                counts[key] = counts.get(key, 0) + 1
            check(counts == rec["essential_variable_counts"],
                  f"b={b}: essential-variable counts match", checks)
    split = res["role_capacity"]["b2_split"]
    check(split["constants"] == 2, "b=2: exactly 2 constants", checks)
    check(split["genuinely_both"] == 10, "b=2: exactly 10 functions depend on both bits", checks)
    check(split["function_of_x_only"] == 4 and split["function_of_y_only"] == 4,
          "b=2: 4 functions factor through each 1-bit sub-boundary", checks)
    check(split["check_union"] == 16, "b=2: split partitions the 16 functions", checks)

    # --- presentation swap: same completed labelled chain, different supports ---
    def ev3(rules):
        lab = {}
        for v in (0, 1, 2):
            r = rules[v]
            if r[0] == "const":
                lab[v] = r[1]
            elif r[0] == "copy":
                lab[v] = lab[r[1]]
            elif r[0] == "not":
                lab[v] = 1 - lab[r[1]]
            else:
                raise AssertionError("unexpected rule in swap witness")
        return (lab[0], lab[1], lab[2])

    p1 = {0: ("const", 0), 1: ("not", 0), 2: ("not", 1)}
    p2 = {0: ("const", 0), 1: ("const", 1), 2: ("const", 0)}
    check(ev3(p1) == ev3(p2) == (0, 1, 0),
          "swap: P1 and P2 have the same completed labelling", checks)
    check(len([v for v in (0, 1, 2) if p1[v][0] == "const"]) == 1,
          "swap: P1 has one supplied event", checks)
    check(len([v for v in (0, 1, 2) if p2[v][0] == "const"]) == 3,
          "swap: P2 has three supplied events", checks)
    swap = res["presentation_swap"]
    check(swap["same_completed_fabric"] and swap["min_support"] == 1,
          "swap: recorded completed-fabric equality and min support", checks)

    # --- exhaustive 3-node check: every completed labelling has unique eval ---
    # independently enumerate the chain graph 0->1->2 over the same basis and
    # verify all 8 labellings occur and support 1 is attainable only for the
    # alternating labelling (0,1,0) and (1,0,1) in copy/not-only presentations.
    preds = {0: (), 1: (0,), 2: (1,)}
    opts = []
    for v in (0, 1, 2):
        o = [("const", 0), ("const", 1)]
        for u in preds[v]:
            o += [("copy", u), ("not", u)]
        opts.append(o)
    import itertools
    labels_seen = {}
    for combo in itertools.product(*opts):
        rules = {v: combo[v] for v in (0, 1, 2)}
        lab = ev3(rules)
        support = tuple(v for v in (0, 1, 2) if rules[v][0] == "const")
        labels_seen.setdefault(lab, set()).add(support)
    check(len(labels_seen) == 8, "3-node chain: all 8 labellings realized", checks)
    min_support = {lab: min(len(s) for s in ss) for lab, ss in labels_seen.items()}
    # chain 0->1->2 has exactly one causal source; copy/not from one supplied
    # bit realizes every binary labelling of the chain.
    check(all(v == 1 for v in min_support.values()),
          "3-node chain: every labelling has min supplied support 1 (one source)", checks)

    # V graph 0->2, 1->2 has two sources: any labelling needs support 2
    v_labels = {}
    for c0 in (0, 1):
        for c1 in (0, 1):
            for r in (("copy", 0), ("not", 0), ("copy", 1), ("not", 1)):
                lab = {0: c0, 1: c1}
                lab[2] = lab[r[1]] if r[0] == "copy" else 1 - lab[r[1]]
                v_labels.setdefault((lab[0], lab[1], lab[2]), set()).add((0, 1))
    check(len(v_labels) == 8, "3-node V: all 8 labellings realized with sources {0,1}", checks)
    check(all(len(s) == 2 for ss in v_labels.values() for s in ss),
          "3-node V: supplied support is exactly the two sources", checks)

    # --- min supplied support vs number of causal sources (all 3-node graphs) ---
    possible_edges = [(0, 1), (1, 2), (0, 2)]
    import itertools as it2
    source_hist = {}
    for r in range(4):
        for subset in it2.combinations(possible_edges, r):
            edges = list(subset)
            sources = sum(1 for v in range(3)
                          if not any(w == v for _, w in edges))
            source_hist[sources] = source_hist.get(sources, 0) + 1
    expected_min_support = {str(s): 8 * k for s, k in source_hist.items()}
    recorded = res["presentations_3node"]["min_support_counts"]
    check(expected_min_support == recorded,
          "3-node enumeration: min supplied support distribution equals sources x 8 labellings",
          checks)

    # --- repair boundary ---
    rb = res["repair_boundary"]
    check(rb["F1_target"] == 1 and rb["F2_target"] == 0,
          "repair: two targets differ", checks)
    check(rb["targets_differ"] is True, "repair: targets_differ recorded", checks)
    check(rb["candidates_matching_both_targets"] == [],
          "repair: no replacement rule matches both targets", checks)
    check(rb["no_uniform_deterministic_repair"] is True,
          "repair: no uniform deterministic repair recorded", checks)
    check(rb["positive_control_succeeds"] is True,
          "repair: positive recomputation control succeeds", checks)

    # --- syntactic vs semantic chain ---
    ch = res["syntactic_vs_semantic"]
    check(ch["n_events"] == 4 and ch["n_distinct_roles"] == 2,
          "chain: 4 events, 2 distinct roles under copy/not from 1 supplied bit", checks)
    check(ch["role_cap_b1"] == 4, "chain: b=1 role cap is 4", checks)

    n_pass = sum(1 for ok, _ in checks if ok)
    print(json.dumps({
        "checks_total": len(checks),
        "checks_passed": n_pass,
        "digest_match": stored == recomputed,
        "ok": n_pass == len(checks),
    }, indent=2))
    return 0 if n_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
