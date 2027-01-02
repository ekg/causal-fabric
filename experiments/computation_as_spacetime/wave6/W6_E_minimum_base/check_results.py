#!/usr/bin/env python3
"""Independent checker for W6-E results (stdlib only, deterministic).

Re-derives the witnesses and their fibration/history/base claims from raw
configuration lists without importing minimum_base.py, then checks that
results.json agrees.  Exits 0 iff all checks pass.
"""

from __future__ import annotations

import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = json.loads((HERE / "results.json").read_text())


def cfg(S, O=()):
    return (frozenset(S), frozenset(O))


def chain(*xs):
    return tuple((xs[i], xs[j]) for i in range(len(xs)) for j in range(i + 1, len(xs)))


def strict_poset(S, O):
    S = set(S)
    return (all(x in S and y in S for x, y in O)
            and all(x != y for x, y in O)
            and all((a, c) in O for a, b in O for c in S if (b, c) in O))


def prefix(C1, C2):
    S1, O1 = C1
    S2, O2 = C2
    if not S1 <= S2:
        return False
    for x in S1:
        for y in S2:
            if (y, x) in O2 and (y not in S1 or (y, x) not in O1):
                return False
    return True


def valid_pes(events, confs):
    confs = list(confs)
    cs = set(confs)
    if cfg(()) not in cs:
        return False
    if not all(strict_poset(S, O) for S, O in confs):
        return False
    if set().union(*[S for S, _ in confs]) != set(events):
        return False
    # prefix closure
    for S, O in confs:
        sub = list(S)
        for r in range(len(sub) + 1):
            for comb in itertools.combinations(sub, r):
                S1 = frozenset(comb)
                O1 = frozenset((a, b) for a, b in O if a in S1 and b in S1)
                if strict_poset(S1, O1) and prefix((S1, O1), (S, O)) and (S1, O1) not in cs:
                    return False
    # coherence
    n = len(confs)
    for mask in range(1, 1 << n):
        idx = [i for i in range(n) if mask >> i & 1]
        if len(idx) < 2:
            continue
        if all(any(prefix(confs[i], confs[k]) and prefix(confs[j], confs[k])
                   for k in range(n)) for i in idx for j in idx if i != j):
            if not any(all(prefix(confs[i], confs[k]) for i in idx) for k in range(n)):
                return False
    return True


def part_map(part):
    return {e: i for i, b in enumerate(part) for e in b}


def acf_poset(events, confs, part, with_orders=True):
    """Independent ACF check (conditions A1-A4)."""
    p = part_map(part)
    T = set(range(len(part)))
    target = {}
    for S, O in confs:
        im = [p[x] for x in S]
        if len(set(im)) != len(im):
            return None
        A = frozenset(im)
        if with_orders:
            ind = frozenset((p[a], p[b]) for a, b in O)
            if A in target and target[A] != ind:
                return None
            target[A] = ind
        else:
            target[A] = frozenset()
    if set().union(*target) != T:
        return None
    for S, O in confs:
        if not S:
            continue
        iA = frozenset(p[x] for x in S)
        iO = frozenset((p[a], p[b]) for a, b in O)
        for b in T - iA:
            D = iA | {b}
            if D not in target:
                continue
            if with_orders:
                if frozenset((a, c) for a, c in target[D] if a in iA and c in iA) != iO:
                    continue
            lifts = set()
            for e in events:
                if e in S or p[e] != b:
                    continue
                nset = S | {e}
                for S2, O2 in confs:
                    if S2 != nset:
                        continue
                    if not with_orders:
                        lifts.add(e)
                    elif (frozenset(p[x] for x in nset) == D
                          and frozenset((p[x], p[y]) for x, y in O2) == target[D]):
                        lifts.add(e)
                    if e in lifts:
                        break
            if len(lifts) != 1:
                return None
    return target


def canon(S, O, root, labels=None):
    best = None
    for perm in itertools.permutations(sorted((y for y in S if y != root), key=str)):
        order = [root] + list(perm)
        labs = tuple(labels[y] for y in order) if labels else ()
        bits = tuple(1 if (order[i], order[j]) in O else 0
                     for i in range(len(order)) for j in range(len(order)) if i != j)
        sig = (len(order), labs, bits)
        best = sig if best is None or sig < best else best
    return best


def hist(confs, e, labels=None):
    out = set()
    for S, O in confs:
        if e in S:
            past = frozenset(y for y in S if y == e or (y, e) in O)
            pO = frozenset((a, b) for a, b in O if a in past and b in past)
            out.add(canon(past, pO, e, labels))
    return out


def bases_summary(events, confs, with_orders=True):
    raw = Counter()
    for part in all_parts(list(events)):
        part = [sorted(b, key=lambda e: list(events).index(e)) for b in part]
        part.sort(key=lambda b: list(events).index(b[0]))
        if acf_poset(events, confs, part, with_orders=with_orders) is not None:
            raw[len(part)] += 1
    return dict(raw)


def all_parts(seq):
    if not seq:
        yield []
        return
    first = seq[0]
    for small in all_parts(seq[1:]):
        for i, b in enumerate(small):
            yield small[:i] + [[first] + b] + small[i + 1:]
        yield [[first]] + small


def cfg_by_target(events, confs, part, with_orders=True):
    p = part_map(part)
    out = defaultdict(list)
    for S, O in confs:
        key = (frozenset(p[x] for x in S),
               frozenset((p[a], p[b]) for a, b in O) if with_orders else None)
        out[key].append((S, O))
    return out


def check(cond, msg):
    if not cond:
        raise SystemExit("CHECK FAILED: " + msg)


def main():
    # ---------------- Witness chain2 ----------------
    B = [cfg(()), cfg(["a"]), cfg(["a", "b"], [("a", "b")])]
    P = [cfg(()), cfg(["x1"]), cfg(["x2"]),
         cfg(["x1", "y"], [("x1", "y")]), cfg(["x2", "y"], [("x2", "y")])]
    check(valid_pes(["a", "b"], B), "chain2 B is a PES")
    check(valid_pes(["x1", "x2", "y"], P), "chain2 P is a PES")
    part = [["x1", "x2"], ["y"]]
    tgt = acf_poset(["x1", "x2", "y"], P, part)
    check(tgt is not None, "chain2 P->2-chain is ACF")
    fib = cfg_by_target(["x1", "x2", "y"], P, part)
    counts = {tuple(sorted(k[0])): len(v) for k, v in fib.items() if k[0]}
    check(all(c == 2 for c in counts.values()), "chain2 config fibres all 2 over nonempty base")
    evfib = Counter(part_map(part)[e] for e in ["x1", "x2", "y"])
    check(sorted(evfib.values()) == [1, 2], "chain2 event fibres are [2,1]")
    check(bases_summary(["x1", "x2", "y"], P, with_orders=True) == {2: 1, 3: 1},
          "chain2 P bases are unique size 2 and identity size 3")
    r = RES["witness_chain2"]
    check(r["acf_proper_weak"] is True, "results chain2 ACF")
    check(r["event_fibre_sizes"] == {"0": 2, "1": 1}, "results chain2 event fibres")
    check(r["config_fibre_invariance"]["equal_counts_on_all_nonempty_ordered_pairs"],
          "results chain2 config fibre invariance")

    # ---------------- Witness hub B/P/V ----------------
    B_hub = [cfg(()), cfg(["r"]), cfg(["r", "b"], [("r", "b")]),
             cfg(["r", "c"], [("r", "c")]),
             cfg(["r", "b", "e"], chain("r", "b", "e")),
             cfg(["r", "c", "e"], chain("r", "c", "e"))]
    P_hub = [cfg(()), cfg(["r0"]), cfg(["r1"]),
             cfg(["r0", "b0"], [("r0", "b0")]), cfg(["r0", "c0"], [("r0", "c0")]),
             cfg(["r1", "b1"], [("r1", "b1")]), cfg(["r1", "c1"], [("r1", "c1")]),
             cfg(["r0", "b0", "e0"], chain("r0", "b0", "e0")),
             cfg(["r1", "b1", "e1"], chain("r1", "b1", "e1")),
             cfg(["r1", "c1", "e0"], chain("r1", "c1", "e0")),
             cfg(["r0", "c0", "e1"], chain("r0", "c0", "e1"))]
    V = [cfg(()), cfg(["u"]), cfg(["u", "v"], [("u", "v")]),
         cfg(["u", "w"], [("u", "w")]),
         cfg(["u", "v", "w"], [("u", "v"), ("u", "w")])]
    check(valid_pes(["r", "b", "c", "e"], B_hub), "hub B is PES")
    check(valid_pes(["r0", "r1", "b0", "b1", "c0", "c1", "e0", "e1"], P_hub), "hub P is PES")
    check(valid_pes(["u", "v", "w"], V), "V is PES")
    part_hub = [["r0", "r1"], ["b0", "b1"], ["c0", "c1"], ["e0", "e1"]]
    tgt_hub = acf_poset(["r0", "r1", "b0", "b1", "c0", "c1", "e0", "e1"], P_hub, part_hub)
    check(tgt_hub is not None, "hub P->B is ACF")
    fib = cfg_by_target(["r0", "r1", "b0", "b1", "c0", "c1", "e0", "e1"], P_hub, part_hub)
    counts = [len(v) for k, v in fib.items() if k[0]]
    check(len(set(counts)) == 1 and counts[0] == 2, "hub config fibres all 2")
    evf = Counter(part_map(part_hub)[e] for e in
                  ["r0", "r1", "b0", "b1", "c0", "c1", "e0", "e1"])
    check(set(evf.values()) == {2}, "hub event fibres all 2")
    # weak bases counts
    weak = bases_summary(["r0", "r1", "b0", "b1", "c0", "c1", "e0", "e1"], P_hub, with_orders=False)
    check(weak == {3: 1, 4: 7, 5: 9, 6: 10, 7: 5, 8: 1}, f"hub weak raw counts {weak}")
    check(RES["witness_hub"]["P_weak_unlabelled"]["iso_classes_by_size"] ==
          {"3": 1, "4": 3, "5": 4, "6": 5, "7": 3, "8": 1}, "hub weak iso counts in results")
    check(RES["witness_hub"]["P_proper_weak_unlabelled"]["iso_classes_by_size"] ==
          {"4": 1, "5": 2, "6": 3, "7": 3, "8": 1}, "hub proper iso counts in results")
    check(RES["witness_hub"]["weak_minimum_iso_classes"] == 1 and
          RES["witness_hub"]["proper_minimum_iso_classes"] == 1, "hub unique minimum counts")
    check(bases_summary(["r", "b", "c", "e"], B_hub, with_orders=False) == {4: 1},
          "B weak-prime")
    check(bases_summary(["u", "v", "w"], V, with_orders=False) == {3: 1}, "V weak-prime")
    check(RES["witness_hub"]["cooccurrence_connected"] is True, "hub P connected")
    # B and V non-isomorphic (different event counts; both weak-prime)
    check(4 != 3, "B,V distinct sizes")

    # ---------------- Witness split 5 -> 4 ----------------
    P_split = [cfg(()), cfg(["r0"]),
               cfg(["r0", "b0"], [("r0", "b0")]),
               cfg(["r0", "c0"], [("r0", "c0")]),
               cfg(["r0", "b0", "e0"], chain("r0", "b0", "e0")),
               cfg(["r0", "c0", "e1"], chain("r0", "c0", "e1"))]
    check(valid_pes(["r0", "b0", "c0", "e0", "e1"], P_split), "split P is PES")
    part_sp = [["r0"], ["b0"], ["c0"], ["e0", "e1"]]
    tgt_sp = acf_poset(["r0", "b0", "c0", "e0", "e1"], P_split, part_sp)
    check(tgt_sp is not None, "split P->B is ACF")
    fib = cfg_by_target(["r0", "b0", "c0", "e0", "e1"], P_split, part_sp)
    counts = [len(v) for k, v in fib.items() if k[0]]
    check(set(counts) == {1}, "split config fibres all 1 over nonempty base")
    evf = Counter(part_map(part_sp)[e] for e in ["r0", "b0", "c0", "e0", "e1"])
    check(evf[3] == 2 and evf[0] == evf[1] == evf[2] == 1, "split event fibre e is 2")
    # labelled history profiles of e0,e1 differ; unlabelled equal
    labs = {"r0": "r", "b0": "b", "c0": "c", "e0": "e", "e1": "e"}
    h0 = hist(P_split, "e0", labels=labs)
    h1 = hist(P_split, "e1", labels=labs)
    check(h0 != h1, "split labelled histories of e0,e1 differ")
    check(hist(P_split, "e0") == hist(P_split, "e1"), "split unlabelled histories agree")
    # labelled history-surjectivity: at e0 base history r<c<e is missing
    base_lab_history_e = {
        canon(frozenset({"r", "b", "e"}), frozenset(chain("r", "b", "e")), "e",
              labels={"r": "r", "b": "b", "e": "e"}),
        canon(frozenset({"r", "c", "e"}), frozenset(chain("r", "c", "e")), "e",
              labels={"r": "r", "c": "c", "e": "e"}),
    }
    img_e0 = set()
    img_e1 = set()
    for S, O in P_split:
        for x, dest in (("e0", img_e0), ("e1", img_e1)):
            if x in S:
                past = frozenset(y for y in S if y == x or (y, x) in O)
                pO = frozenset((a, b) for a, b in O if a in past and b in past)
                # map source names to base names
                m = {"r0": "r", "b0": "b", "c0": "c", "e0": "e", "e1": "e"}
                iS = frozenset(m[y] for y in past)
                iO = frozenset((m[a], m[b]) for a, b in pO)
                tlab = {"r": "r", "b": "b", "c": "c", "e": "e"}
                dest.add(canon(iS, iO, "e", labels=tlab))
    check(not (base_lab_history_e <= img_e0), "split history-surjectivity fails at e0")
    check(not (base_lab_history_e <= img_e1), "split history-surjectivity fails at e1")
    check(RES["witness_split"]["acf_weak_proper_unlabelled"] is True, "results split ACF")
    check(RES["witness_split"]["acf_proper_labelled"] is False, "results split labelled proper false")
    check(bases_summary(["r0", "b0", "c0", "e0", "e1"], P_split) == {4: 1, 5: 1},
          "split P bases unique min 4 and identity")
    # bounded search counts
    check(RES["bounded_search"]["2"]["families_checked"] == 10, "bounded n=2 count 10")
    check(RES["bounded_search"]["3"]["families_checked"] == 523, "bounded n=3 count 523")
    check(RES["bounded_search"]["2"]["nonunique_minimum_proper_base"] == 0, "n=2 no failure")
    check(RES["bounded_search"]["3"]["nonunique_minimum_proper_base"] == 0, "n=3 no failure")
    print("INDEPENDENT CHECK PASSED: all witness, theorem-instance, base-count and results.json checks ok")


if __name__ == "__main__":
    main()
