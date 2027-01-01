"""Independent brute-force verifier for the Round 3 H4 TSF exact results.

Deliberately does not import tsf_core.py or tsf_worlds.py.  It rebuilds every
world from its own specification, saturates monoids by pairwise composition
(instead of generator-BFS), computes Green's relations from explicit principal
ideals, and rechecks every reported count, partition, collapse, repair grade,
trap, role chain, trace equivalence and minimal DFA.

Run:
    PYTHONDONTWRITEBYTECODE=1 python3 verify_tsf.py
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(msg)
        print("FAIL:", msg)


def comp(f, g):
    """Postfix composition, first f then g."""
    return tuple(g[v] if v != -1 else -1 for v in f)


def identity(n):
    return tuple(range(n))


def closure_pairwise(n, gens):
    # Start with the identity and all generators, then close under pairwise
    # composition until saturation (independent of generator-BFS).
    S = {identity(n)} | set(gens)
    changed = True
    while changed:
        changed = False
        cur = list(S)
        for a in cur:
            for b in cur:
                c = comp(a, b)
                if c not in S:
                    S.add(c)
                    changed = True
    return sorted(S)


def dom(f):
    return tuple(i for i, v in enumerate(f) if v != -1)


def image(f):
    return tuple(sorted({v for v in f if v != -1}))


def rank(f):
    return len(image(f))


def kernel(f):
    d = {}
    for i, v in enumerate(f):
        if v != -1:
            d.setdefault(v, []).append(i)
    return tuple(sorted(tuple(sorted(vs)) for vs in d.values()))


def is_inj(f):
    return rank(f) == len(dom(f))


def partition(keys):
    d = {}
    for i, k in enumerate(keys):
        d.setdefault(k, []).append(i)
    return tuple(sorted(tuple(sorted(v)) for v in d.values()))


def ideals(els):
    n = len(els)
    idx = {f: i for i, f in enumerate(els)}
    R = []
    L = []
    J = []
    for i in range(n):
        ri = {i}
        li = {i}
        for j in range(n):
            ri.add(idx[comp(els[i], els[j])])
            li.add(idx[comp(els[j], els[i])])
        R.append(frozenset(ri))
        L.append(frozenset(li))
        ji = {i}
        for a in els:
            af = comp(a, els[i])
            for b in els:
                ji.add(idx[comp(af, b)])
        J.append(frozenset(ji))
    return R, L, J


def green_partitions(els):
    R, L, J = ideals(els)
    Rp = partition(R)
    Lp = partition(L)
    Jp = partition(J)
    Hp = partition([(R[i], L[i]) for i in range(len(els))])
    return Rp, Lp, Jp, Hp, R, L


def max_subgroups(els, Hp):
    idx = {f: i for i, f in enumerate(els)}
    tab = [[idx[comp(a, b)] for b in els] for a in els]
    idem = {i for i in range(len(els)) if tab[i][i] == i}
    orders = []
    for block in Hp:
        has = [i for i in block if i in idem]
        if has:
            e = has[0]
            ok = (len(has) == 1 and all(
                tab[i][j] in block for i in block for j in block) and all(
                tab[e][i] == i and tab[i][e] == i for i in block) and all(
                any(tab[i][j] == e for j in block) for i in block))
            check(ok, f"H-class {block} with idempotent is not a group")
            orders.append(len(block))
    return sorted(orders), idem


def periods(els):
    cnt = Counter()
    for f in els:
        seen = {}
        cur = f
        while cur not in seen:
            seen[cur] = len(seen)
            cur = comp(cur, f)
        cnt[len(seen) - seen[cur]] += 1
    return dict(cnt)


def is_aperiodic_els(els):
    return set(periods(els).keys()) == {1}


def is_regular(els):
    for f in els:
        if not any(comp(comp(f, g), f) == f for g in els):
            return False
    return True


def is_group_monoid(els):
    ident = identity(len(els[0]))
    for f in els:
        if not any(comp(f, g) == ident and comp(g, f) == ident for g in els):
            return False
    return True


# --- independent world specifications --------------------------------------

def org_world(nsites, erase0):
    n = 1 << nsites

    def bits(s):
        return tuple((s >> (nsites - 1 - i)) & 1 for i in range(nsites))

    def pack(b):
        return sum(b[i] << (nsites - 1 - i) for i in range(nsites))

    def mk(fn):
        out = []
        for s in range(n):
            r = fn(s)
            out.append(-1 if r is None else r)
        return tuple(out)

    fmap = {}
    for i in range(1, nsites):
        def grow(s, i=i):
            b = list(bits(s))
            if all(b[j] == 1 for j in range(i)) and b[i] == 0:
                b[i] = 1
                return pack(b)
            return None
        fmap[f"grow{i}"] = mk(grow)
    for i in range(1, nsites):
        def decay(s, i=i):
            b = list(bits(s))
            if b[i] == 1:
                b[i] = 0
                return pack(b)
            return None
        fmap[f"decay{i}"] = mk(decay)
    if erase0:
        def er(s):
            b = list(bits(s))
            if b[0] == 1:
                b[0] = 0
                return pack(b)
            return None
        fmap["erase0"] = mk(er)
    role = [frozenset(i for i in range(nsites) if bits(s)[i]) for s in range(n)]
    return n, fmap, role, bits


def build_worlds():
    W = {}
    W["sing"] = (1, {"stay": (0,)}, (0,), 0)
    W["crystal"] = (2, {"settle": (0, 0)}, (0, 1), 0)
    W["osc"] = (2, {"tog": (1, 0)}, (0, 1), 0)
    W["noise"] = (3, {"reset0": (0, 0, 0), "reset1": (1, 1, 1),
                      "reset2": (2, 2, 2)}, (0, 1, 2), 0)
    W["c3"] = (3, {"r": (1, 2, 0)}, (0, 1, 2), 0)
    W["c3_red"] = (3, {"r": (1, 2, 0), "s": (2, 0, 1)}, (0, 1, 2), 0)
    W["inc"] = (3, {"inc": (1, 1, 2)}, (0, 1, 2), 0)
    full = {}
    for a, b, c in product(range(3), repeat=3):
        full[f"map{a}{b}{c}"] = (a, b, c)
    W["full_T3"] = (3, full, (0, 1, 2), 0)
    for key, ns, er in [("org3", 3, True), ("org3_safe", 3, False), ("org4", 4, True)]:
        n, fmap, role, bits = org_world(ns, er)
        W[key] = (n, fmap, tuple(range(n)), 1 << (ns - 1))
    W["obs_direct"] = (2, {"a": (1, 1)}, (0, 1), 0)
    W["obs_hidden"] = (3, {"a": (1, 2, 2)}, (0, 1, 1), 0)
    W["hide_c2"] = (4, {"on": (2, 3, 2, 3), "flip": (1, 0, 3, 2)},
                    (0, 0, 1, 1), 0)
    return W


def apply_word(fmap, x, word):
    for a in word:
        if x == -1:
            return -1
        x = fmap[a][x]
    return x


def reach(fmap, n, starts):
    d = {}
    q = list(starts)
    for s in q:
        d[s] = 0
    while q:
        x = q.pop(0)
        for f in fmap.values():
            y = f[x]
            if y != -1 and y not in d:
                d[y] = d[x] + 1
                q.append(y)
    return d


def closed(fmap, Z):
    Z = set(Z)
    return all(f[z] == -1 or f[z] in Z for f in fmap.values() for z in Z)


def closure(fmap, Z):
    out = set(Z)
    q = list(Z)
    while q:
        x = q.pop()
        for f in fmap.values():
            y = f[x]
            if y != -1 and y not in out:
                out.add(y)
                q.append(y)
    return out


def beh_classes(n, fmap, obs):
    letters = sorted(fmap)
    part = {x: 0 for x in range(n)}
    groups = {}
    for x in range(n):
        groups.setdefault(obs[x], []).append(x)
    for i, (k, v) in enumerate(sorted(groups.items(), key=lambda kv: str(kv[0]))):
        for x in v:
            part[x] = i
    while True:
        sig = {x: (part[x],) + tuple(
            None if fmap[a][x] == -1 else part[fmap[a][x]] for a in letters)
            for x in range(n)}
        g = {}
        for x in range(n):
            g.setdefault(sig[x], []).append(x)
        newp = {}
        for i, (k, v) in enumerate(sorted(g.items(), key=lambda kv: str(kv[0]))):
            for x in v:
                newp[x] = i
        if all(newp[x] == part[x] for x in range(n)):
            break
        part = newp
    cl = {}
    for x in range(n):
        cl.setdefault(part[x], []).append(x)
    return tuple(sorted(tuple(sorted(v)) for v in cl.values()))


def min_dfa(n, fmap, start, accept):
    letters = sorted(fmap)
    dead = n
    accept = set(accept)
    reachable = {start}
    q = [start]
    while q:
        x = q.pop(0)
        for a in letters:
            y = dead if x == dead else fmap[a][x]
            if y == -1:
                y = dead
            if y not in reachable:
                reachable.add(y)
                q.append(y)
    states = sorted(reachable)

    def tr(x, a):
        if x == dead:
            return dead
        y = fmap[a][x]
        return dead if y == -1 else y

    acc = {x for x in states if x != dead and x in accept}
    part = {}
    g0 = {}
    for x in states:
        g0.setdefault(x in acc, []).append(x)
    for i, (k, v) in enumerate(sorted(g0.items(), key=lambda kv: str(kv[0]))):
        for x in v:
            part[x] = i
    while True:
        sig = {x: (part[x],) + tuple(part[tr(x, a)] for a in letters) for x in states}
        g = {}
        for x in states:
            g.setdefault(sig[x], []).append(x)
        newp = {}
        for i, (k, v) in enumerate(sorted(g.items(), key=lambda kv: str(kv[0]))):
            for x in v:
                newp[x] = i
        if all(newp[x] == part[x] for x in states):
            break
        part = newp
    # canonical BFS block numbering
    reps = {}
    for x in states:
        reps.setdefault(part[x], x)
    old_to_new = {part[start]: 0}
    order = [part[start]]
    qb = [part[start]]
    while qb:
        b = qb.pop(0)
        rep = reps[b]
        for a in letters:
            nb = part[tr(rep, a)]
            if nb not in old_to_new:
                old_to_new[nb] = len(order)
                order.append(nb)
                qb.append(nb)
    trans = {}
    for b in order:
        nb = old_to_new[b]
        rep = reps[b]
        for a in letters:
            trans[f"{nb}:{a}"] = old_to_new[part[tr(rep, a)]]
    acc_new = sorted({old_to_new[part[x]] for x in acc})
    # transition monoid size
    k = len(order)
    ident = tuple(range(k))
    gen = [tuple(trans[f"{s}:{a}"] for s in range(k)) for a in letters]
    seen = {ident}
    qq = [ident]
    while qq:
        f = qq.pop()
        for g in gen:
            h = tuple(g[f[s]] for s in range(k))
            if h not in seen:
                seen.add(h)
                qq.append(h)
    return k, trans, acc_new, len(seen)


def traces_equal(fmap_a, obs_a, n_a, s_a, fmap_b, obs_b, n_b, s_b, maxlen=6):
    letters = sorted(fmap_a)
    if letters != sorted(fmap_b):
        return False, ["alphabet mismatch"]
    for L in range(maxlen + 1):
        for w in product(letters, repeat=L):
            def trace(n, fmap, obs, x):
                out = [obs[x]]
                for a in w:
                    y = fmap[a][x]
                    if y == -1:
                        out.append(None)
                        return tuple(out)
                    x = y
                    out.append(obs[x])
                return tuple(out)
            if trace(n_a, fmap_a, obs_a, s_a) != trace(n_b, fmap_b, obs_b, s_b):
                return False, list(w)
    return True, None


def main():
    data = json.loads((HERE / "data" / "tsf_exact_results.json").read_text())
    W = build_worlds()
    check(set(data["worlds"].keys()) == set(W.keys()),
          "world key mismatch JSON vs verifier specs")

    # Recompute every monoid independently and check structural summaries.
    COMPUTED = {}
    for key, (n, fmap, obs, init) in W.items():
        els = closure_pairwise(n, fmap.values())
        COMPUTED[key] = els
        js = data["worlds"][key]["monoid"]
        check(len(els) == js["num_elements"], f"{key}: monoid size")
        check(dict(sorted(Counter(rank(f) for f in els).items())) ==
              {int(k): v for k, v in js["rank_spectrum"].items()},
              f"{key}: rank spectrum")
        Rp, Lp, Jp, Hp, Ri, Li = green_partitions(els)
        # D = join of R and L by union-find; must equal J on a finite monoid
        parent = list(range(len(els)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
        for part0 in (Rp, Lp):
            for block in part0:
                for j in block[1:]:
                    union(block[0], j)
        dg = {}
        for i in range(len(els)):
            dg.setdefault(find(i), []).append(i)
        Dp = tuple(sorted(tuple(sorted(v)) for v in dg.values()))
        check(Dp == Jp, f"{key}: D=J join equality")
        check(len(Rp) == js["num_R_classes"], f"{key}: R classes")
        check(len(Lp) == js["num_L_classes"], f"{key}: L classes")
        check(len(Jp) == js["num_J_classes"], f"{key}: J classes")
        check(len(Hp) == js["num_H_classes"], f"{key}: H classes")
        check(sorted(len(b) for b in Rp) == js["R_class_sizes"], f"{key}: R sizes")
        check(sorted(len(b) for b in Lp) == js["L_class_sizes"], f"{key}: L sizes")
        check(sorted(len(b) for b in Jp) == js["J_class_sizes"], f"{key}: J sizes")
        check(sorted(len(b) for b in Hp) == js["H_class_sizes"], f"{key}: H sizes")
        orders, idem = max_subgroups(els, Hp)
        check(orders == js["maximal_subgroup_orders"], f"{key}: subgroup orders")
        check(len(idem) == js["num_idempotents"], f"{key}: idempotent count")
        check(is_regular(els) == js["is_regular"], f"{key}: regularity")
        check(is_group_monoid(els) == js["is_group"], f"{key}: group flag")
        per = periods(els)
        check({str(k): v for k, v in sorted(per.items())} ==
              {str(k): v for k, v in js["element_periods"].items()},
              f"{key}: element periods")
        ap = all(p == 1 for p in per)
        check(ap == js["is_aperiodic_by_subgroups"], f"{key}: aperiodic")
        check(all(is_inj(f) for f in els) == js["all_partial_injective"],
              f"{key}: partial injectivity")
        rmin = min(rank(f) for f in els)
        check(rmin == js["min_rank"], f"{key}: min rank")
        # stored exact partitions for small worlds
        if "green_partitions" in data["worlds"][key]:
            check([list(f) for f in els] == data["worlds"][key]["elements_ordered"],
                  f"{key}: canonical element list")
            jp = data["worlds"][key]["green_partitions"]
            check([list(b) for b in Rp] == jp["R"], f"{key}: exact R partition")
            check([list(b) for b in Lp] == jp["L"], f"{key}: exact L partition")
            check([list(b) for b in Jp] == jp["J"], f"{key}: exact J partition")
            check([list(b) for b in Hp] == jp["H"], f"{key}: exact H partition")
        # total synchronisation
        sync = any(len(dom(f)) == n and rank(f) == 1 for f in els)
        check(sync == data["worlds"][key]["synchronizing_total"],
              f"{key}: synchronizing_total")
        # rank-1 domain distribution
        dist = dict(sorted(Counter(len(dom(f)) for f in els if rank(f) == 1).items()))
        check({str(k): v for k, v in dist.items()} ==
              data["worlds"][key]["rank1_domain_size_distribution"],
              f"{key}: rank-1 domain distribution")
        # state distances from initial
        d = reach(fmap, n, [init])
        check({str(s): v for s, v in sorted(d.items())} ==
              data["worlds"][key]["state_distances_from_initial"],
              f"{key}: state distances")

    # ---- T3 ambient characterisations ------------------------------------
    els = COMPUTED["full_T3"]
    check(len(els) == 27, "T3 size 27")
    check(Counter(rank(f) for f in els) == {1: 3, 2: 18, 3: 6}, "T3 ranks")
    Rp, Lp, Jp, Hp, Ri, Li = green_partitions(els)
    check(Rp == partition([kernel(f) for f in els]), "T3 R iff kernel")
    check(Lp == partition([image(f) for f in els]), "T3 L iff image")
    check(Jp == partition([rank(f) for f in els]), "T3 J iff rank")
    check(sorted(len(b) for b in Jp) == [3, 6, 18], "T3 J sizes")
    orders, idem = max_subgroups(els, Hp)
    check(len(idem) == 10, "T3 10 idempotents")
    check(Counter(orders) == {1: 3, 2: 6, 6: 1}, "T3 subgroup orders")
    check(any(rank(f) == 1 and len(dom(f)) == 3 for f in els), "T3 constants")
    t3 = data["T3_calibration"]
    check(t3["synchronizing_with_nontrivial_maximal_subgroups"] is True,
          "T3 sync with nontrivial subgroups")

    # ---- sync/aperiodic 2x2 coverage ------------------------------------
    groups = data["sync_aperiodic_table"]["grouped"]
    check(len(groups) == 4, "four sync x aperiodic classes present")
    for name, vals in data["sync_aperiodic_table"]["worlds"].items():
        els = COMPUTED[name]
        s = any(len(dom(f)) == len(els[0]) and rank(f) == 1 for f in els)
        a = set(periods(els).keys()) == {1}
        check(s == vals["synchronizing_total"] and a == vals["aperiodic"],
              f"2x2 table flags {name}")

    # ---- organizational worlds ------------------------------------------
    org3 = W["org3"][1]
    org3s = W["org3_safe"][1]
    org4 = W["org4"][1]
    M3, M3s, M4 = COMPUTED["org3"], COMPUTED["org3_safe"], COMPUTED["org4"]
    check(len(M3) == 47 and len(M3s) == 25 and len(M4) == 189,
          "org monoid sizes 47/25/189")
    for lab, els in [("org3", M3), ("org3_safe", M3s), ("org4", M4)]:
        check(all(is_inj(f) for f in els), f"{lab}: all partial injective")
        check(set(periods(els).keys()) == {1}, f"{lab}: aperiodic")
    # growth word
    g = comp(org3["grow1"], org3["grow2"])
    check(rank(g) == 1 and dom(g) == (4,) and g[4] == 7,
          "org3 grow1grow2 rank1 domain {4} -> 7")
    check(data["org_study"]["rank1_ambiguity"]["org3_growth_witness"]["maps_initial_4_to_7"],
          "growth witness maps 4 to 7")
    # rank1 domain distribution org3 vs noise
    check(all(len(dom(f)) == 1 for f in M3 if rank(f) == 1),
          "org3 every rank-1 element has singleton domain")
    check(all(len(dom(f)) == 3 for f in COMPUTED["noise"] if rank(f) == 1),
          "noise every rank-1 element has full domain")
    # no collapse on V or seed states
    for els, S in [(M3, (6, 7)), (M3s, (6, 7)), (M3, (4, 5, 6, 7))]:
        cols = [f for f in els if all(f[x] != -1 for x in S) and
                len({f[x] for x in S}) == 1]
        check(len(cols) == 0, f"no collapse on {S}")
    # traps
    Z = [0, 1, 2, 3]
    check(closed(org3, Z), "org3 Z closed")
    check(closed(org3s, Z), "org3_safe Z closed")
    check(4 not in closure(org3s, Z), "cannot recover seed from Z even without erase0")
    seed1 = [4, 5, 6, 7]
    check(not closed(org3, seed1), "org3 seed1 not closed under erase0")
    check(closed(org3s, seed1), "org3_safe seed1 closed")
    check(set(reach(org3s, 8, [4])) == set(seed1),
          "org3_safe initial reaches exactly seed1 states")
    check(set(reach(org3, 8, [4])) == set(range(8)),
          "org3 initial reaches all states")
    # role chains independently
    def longest_chain(fmap, n, start, role):
        letters = sorted(fmap)
        dist = {}
        words = {}
        for s in range(n):
            d = {s: 0}
            w = {s: ()}
            q = [s]
            while q:
                x = q.pop(0)
                for a in letters:
                    y = fmap[a][x]
                    if y != -1 and y not in d:
                        d[y] = d[x] + 1
                        w[y] = w[x] + (a,)
                        q.append(y)
            dist[s] = d
            words[s] = w
        reachable = sorted(dist[start])
        # brute force DFS over increasing role chains from start
        best = [start]

        def dfs(x, chain):
            nonlocal best
            if len(chain) > len(best):
                best = list(chain)
            for y in reachable:
                if y not in chain and set(role[x]) < set(role[y]) and y in dist[x]:
                    dfs(y, chain + [y])
        dfs(start, [start])
        return best

    n3, _, role3, bits3 = org_world(3, True)
    n4, _, role4, bits4 = org_world(4, True)
    c3 = longest_chain(org3, n3, 4, role3)
    c4 = longest_chain(org4, n4, 8, role4)
    check(len(c3) == 3 and c3[0] == 4 and [len(set(role3[s])) for s in c3] == [1, 2, 3],
          f"org3 longest role chain length 2 from 4 (found {c3})")
    check(len(c4) == 4 and c4[0] == 8 and [len(set(role4[s])) for s in c4] == [1, 2, 3, 4],
          f"org4 longest role chain length 3 from 8 (found {c4})")
    jc3 = data["worlds"]["org3"]["role_chain"]["chain"]
    jc4 = data["worlds"]["org4"]["role_chain"]["chain"]
    check(jc3 == [4, 6, 7], "JSON org3 witness chain [4,6,7]")
    check(jc4 == [8, 12, 14, 15], "JSON org4 witness chain [8,12,14,15]")
    check(data["worlds"]["org3"]["role_chain"]["length_edges"] == 2, "org3 chain length 2")
    check(data["worlds"]["org4"]["role_chain"]["length_edges"] == 3, "org4 chain length 3")
    # event cycle + aperiodic
    cyc = data["org_study"]["event_cycle_vs_aperiodicity"]["org3_event_cycle"]
    check(cyc is not None and org3[cyc["a"]][cyc["x"]] == cyc["y"] and
          org3[cyc["b"]][cyc["y"]] == cyc["x"], "org3 event 2-cycle valid")
    check(set(periods(M3).keys()) == {1}, "org3 aperiodic with event cycle")
    # extension embedding
    ok = True
    for a, f3 in [("grow1", org3["grow1"]), ("grow2", org3["grow2"]),
                  ("decay1", org3["decay1"]), ("decay2", org3["decay2"]),
                  ("erase0", org3["erase0"])]:
        for s in range(8):
            y3 = f3[s]
            y4 = org4[a][2 * s]
            if (y3 == -1 and y4 != -1) or (y3 != -1 and y4 != 2 * y3):
                ok = False
    check(ok, "org3 -> org4 embedding respects old events")
    check(org4["grow3"][14] == 15, "grow3 enabled at 1110 -> 1111")

    # repair ladder independently
    V = (6, 7)
    outcomes = sorted({apply_word(org3, x, (d,)) for d in ("decay1", "decay2")
                       for x in V if apply_word(org3, x, (d,)) != -1})
    check(outcomes == [4, 5, 6], "repair outcomes {4,5,6}")
    uniform = [f for f in M3 if all(
        (lambda z: z != -1 and z in V)(f[y]) for y in outcomes)]
    check(uniform == [], "no uniform repair word for two-mode damage")
    check(all(any((lambda z: z != -1 and z in V)(f[y]) for f in M3)
              for y in outcomes), "per-state repair exists")
    def obs_feedback(obs):
        cls = {}
        for y in outcomes:
            cls.setdefault(obs[y], []).append(y)
        for ys in cls.values():
            if not any(all((lambda z: z != -1 and z in V)(f[y]) for y in ys)
                       for f in M3):
                return False
        return True
    bit = lambda s, i: bits3(s)[i]
    check(obs_feedback(tuple(0 for _ in range(8))) is False, "obs none fails")
    check(obs_feedback(tuple(bit(s, 0) for s in range(8))) is False, "obs b0 fails")
    check(obs_feedback(tuple((bit(s, 0), bit(s, 1)) for s in range(8))) is True,
          "obs b0,b1 succeeds")
    check(obs_feedback(tuple((bit(s, 0), bit(s, 2)) for s in range(8))) is False,
          "obs b0,b2 fails")
    # single decay damage has a uniform repair
    out1 = sorted({apply_word(org3, x, ("decay1",)) for x in V
                   if apply_word(org3, x, ("decay1",)) != -1})
    uni1 = [f for f in M3 if all((lambda z: z != -1 and z in V)(f[y]) for y in out1)]
    check(len(uni1) > 0, "single damage decay1 has uniform repair")
    # one uniform repair is grow1
    check(comp(identity(8), org3["grow1"]) in uni1, "grow1 is uniform repair for decay1")

    # ---- geometry / observer layer --------------------------------------
    els_c3, els_c3r = COMPUTED["c3"], COMPUTED["c3_red"]
    check(set(els_c3) == set(els_c3r), "c3/c3_red same transformation set")
    check(reach(W["c3"][1], 3, [0])[2] == 2, "c3 distance 0->2 is 2")
    check(reach(W["c3_red"][1], 3, [0])[2] == 1, "c3_red distance 0->2 is 1")
    # direct vs hidden
    ok_trace, w = traces_equal(W["obs_direct"][1], W["obs_direct"][2], 2, 0,
                               W["obs_hidden"][1], W["obs_hidden"][2], 3, 0, 6)
    check(ok_trace, f"direct/hidden traces equal up to 6 (witness {w})")
    k1, tr1, acc1, m1 = min_dfa(2, W["obs_direct"][1], 0, {1})
    k2, tr2, acc2, m2 = min_dfa(3, W["obs_hidden"][1], 0, {1, 2})
    check((k1, tr1, acc1, m1) == (k2, tr2, acc2, m2), "direct/hidden same minimal DFA")
    check(len(COMPUTED["obs_direct"]) == 2 and len(COMPUTED["obs_hidden"]) == 3,
          "direct/hidden realized monoid sizes 2 vs 3")
    check(beh_classes(3, W["obs_hidden"][1], W["obs_hidden"][2]) == ((0,), (1, 2)),
          "hidden behavior classes")
    # hide C2
    kh, trh, acch, mh = min_dfa(4, W["hide_c2"][1], 0, {2, 3})
    check(kh == 2 and mh == 2 and acch == [1], "hide_c2 observer minimal DFA 2 states / 2-element syntactic monoid")
    check(data["geometry_layer"]["hide_c2"]["observer_syntactic_is_aperiodic"] is True,
          "hide_c2 observer syntactic monoid aperiodic")
    els_h = COMPUTED["hide_c2"]
    check(len(els_h) == 4, "hide_c2 realized monoid size 4")
    Rp, Lp, Jp, Hp, _, _ = green_partitions(els_h)
    orders_h, _ = max_subgroups(els_h, Hp)
    check(orders_h == [2, 2], "hide_c2 realized has two C2 maximal subgroups")
    check(not all(p == 1 for p in periods(els_h)),
          "hide_c2 realized monoid not aperiodic")
    check(beh_classes(4, W["hide_c2"][1], W["hide_c2"][2]) == ((0, 1), (2, 3)),
          "hide_c2 visible behavior classes")

    # ---- internal JSON invariants ----------------------------------------
    for key, js in data["worlds"].items():
        m = js["monoid"]
        check(sum(m["rank_spectrum"].values()) == m["num_elements"],
              f"{key}: rank spectrum sums to |M|")
        for name in ("R", "L", "J", "H"):
            check(sum(m[f"{name}_class_sizes"]) == m["num_elements"],
                  f"{key}: {name} sizes sum to |M|")
        check(m["D_equals_J"] is True, f"{key}: D=J finite")
        check(m["maximal_subgroups_valid"] is True, f"{key}: maximal subgroups valid")
        check(m["min_rank_layer_is_ideal"] is True, f"{key}: min-rank layer ideal")
        check(m["min_rank_layer_is_single_J_class"] is True,
              f"{key}: min-rank layer is a single J-class")
    check(len(data["counterexample_index"]) >= 12, "counterexample index populated")
    check(data["summary_counts"]["org3_J_classes"] == 15, "org3 15 J classes")
    check(data["summary_counts"]["org3_R_classes"] == 33, "org3 33 R classes")
    check(data["summary_counts"]["org3_L_classes"] == 19, "org3 19 L classes")

    print(f"Independent checks run: {CHECKS}")
    if FAILS:
        print(f"FAILED: {len(FAILS)}")
        for f in FAILS:
            print(" -", f)
        sys.exit(1)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
