#!/usr/bin/env python3
"""Independent verifier for C6 out-of-sample results.

Recomputes terminal SCCs with an independent iterative Kosaraju implementation,
rebuilds public observations/canonical keys and feature groups independently,
recomputes selected exact counts, and checks internal consistency plus hashes.
Writes ``data/verification.json``; exits nonzero on any mismatch.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from collections import Counter, defaultdict, deque
from fractions import Fraction
from pathlib import Path

import c6_core as C

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = DATA / "c6_results.json"
VERIFY = DATA / "verification.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Independent kernel enumeration (H360 and weight-profile classes)
# ---------------------------------------------------------------------------


def v_h360_options():
    def eq_opts(a):
        b = 1 - a
        h = Fraction(1, 2)
        rows = []
        for which in range(6):
            d = {}
            if which == 0:
                d[(a, a)] = Fraction(1)
            elif which == 1:
                d[(b, b)] = Fraction(1)
            elif which == 2:
                d[(a, b)] = h
                d[(b, a)] = h
            elif which == 3:
                d[(a, a)] = h
                d[(b, b)] = h
            elif which == 4:
                d[(a, a)] = h
                d[(a, b)] = Fraction(1, 4)
                d[(b, a)] = Fraction(1, 4)
            else:
                d[(b, b)] = h
                d[(a, b)] = Fraction(1, 4)
                d[(b, a)] = Fraction(1, 4)
            rows.append(d)
        return rows

    outs = [(0, 0), (1, 1), (0, 1), (1, 0)]
    mix = []
    for o in outs:
        mix.append({o: Fraction(1)})
    for i in range(4):
        for j in range(i + 1, 4):
            mix.append({outs[i]: Fraction(1, 2), outs[j]: Fraction(1, 2)})
    return eq_opts(0), eq_opts(1), mix


def v_h360_kernels():
    e0s, e1s, mixes = v_h360_options()
    out = []
    for e0 in range(6):
        for e1 in range(6):
            for mm in range(10):
                K = {(0, 0): dict(e0s[e0]), (1, 1): dict(e1s[e1]), (0, 1): dict(mixes[mm])}
                K[(1, 0)] = {(d, c): p for (c, d), p in mixes[mm].items()}
                out.append((e0, e1, mm, K))
    return out


def v_profile_size(K):
    def perms_distinct(vals):
        return sorted(set(itertools.permutations(vals)))

    def eq_opts(row, a):
        vals = list(row.values()) + [Fraction(0)] * (4 - len(row))
        slots = [(a, a), (a, 1 - a), (1 - a, a), (1 - a, 1 - a)]
        res = set()
        for t in perms_distinct(vals):
            if sum(t) != 1 or t[1] != t[2]:
                continue
            res.add(tuple((slots[i], t[i]) for i in range(4) if t[i] > 0))
        return len(res)

    def mix_opts(row):
        vals = list(row.values()) + [Fraction(0)] * (4 - len(row))
        slots = [(0, 0), (0, 1), (1, 0), (1, 1)]
        res = set()
        for t in perms_distinct(vals):
            if sum(t) != 1:
                continue
            res.add(tuple((slots[i], t[i]) for i in range(4) if t[i] > 0))
        return len(res)

    return eq_opts(K[(0, 0)], 0) * eq_opts(K[(1, 1)], 1) * mix_opts(K[(0, 1)])


# ---------------------------------------------------------------------------
# Independent world engine (iterative Kosaraju)
# ---------------------------------------------------------------------------


def v_transitions(n, edges, K):
    trans = []
    for (i, j) in edges:
        rows = []
        for mask in range(1 << n):
            a = (mask >> i) & 1
            b = (mask >> j) & 1
            base = mask & ~(1 << i) & ~(1 << j)
            outs = []
            for (c, d), p in K[(a, b)].items():
                outs.append((base | (c << i) | (d << j), p))
            rows.append(tuple(outs))
        trans.append(rows)
    return trans


def v_out_targets(trans, s):
    out = set()
    for row in trans:
        for t, _ in row[s]:
            out.add(t)
    return tuple(sorted(out))


def v_reachable(trans, x0):
    seen = {x0}
    dq = deque([x0])
    while dq:
        s = dq.popleft()
        for t in v_out_targets(trans, s):
            if t not in seen:
                seen.add(t)
                dq.append(t)
    return seen


def v_terminal_sccs(trans, R):
    Rset = set(R)
    adj = {s: v_out_targets(trans, s) for s in Rset}
    # Kosaraju first pass: iterative DFS postorder
    visited = set()
    order = []
    for root in sorted(Rset):
        if root in visited:
            continue
        stack = [(root, 0)]
        visited.add(root)
        while stack:
            v, idx = stack[-1]
            nbrs = adj[v]
            if idx < len(nbrs):
                w = nbrs[idx]
                stack[-1] = (v, idx + 1)
                if w in Rset and w not in visited:
                    visited.add(w)
                    stack.append((w, 0))
            else:
                stack.pop()
                order.append(v)
    # reverse graph
    radj = {s: [] for s in Rset}
    for s in Rset:
        for t in adj[s]:
            if t in Rset:
                radj[t].append(s)
    comps = []
    assigned = set()
    for v in reversed(order):
        if v in assigned:
            continue
        comp = []
        stack = [v]
        assigned.add(v)
        while stack:
            u = stack.pop()
            comp.append(u)
            for w in radj[u]:
                if w not in assigned:
                    assigned.add(w)
                    stack.append(w)
        comps.append(sorted(comp))
    comp_of = {}
    for ci, comp in enumerate(comps):
        for v in comp:
            comp_of[v] = ci
    term = []
    for ci, comp in enumerate(comps):
        closed = True
        for v in comp:
            for w in adj[v]:
                if w in Rset and comp_of[w] != ci:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            term.append(comp)
    term.sort()
    return term


def v_truth(n, x0, terms, reachable_count):
    init_active = x0.bit_count()
    init_uniform = init_active in (0, n)
    recs = []
    for comp in terms:
        cs = [i for i in range(n) if all((s >> i) & 1 for s in comp)]
        ccs = [i for i in range(n) if all(((s >> i) & 1) == 0 for s in comp)]
        us = [i for i in range(n) if any((s >> i) & 1 for s in comp)]
        ac = [s.bit_count() for s in comp]
        recs.append(
            {
                "size": len(comp),
                "core": len(cs),
                "comp": len(ccs),
                "union": len(us),
                "union_sites": us,
                "min": min(ac),
                "max": max(ac),
                "all_mixed": all(0 < a < n for a in ac),
                "any_mixed": any(0 < a < n for a in ac),
            }
        )

    def anyr(f):
        return any(f(r) for r in recs)

    dyn = anyr(lambda r: r["size"] > 1 and r["all_mixed"])
    frozen = anyr(lambda r: r["size"] == 1 and r["all_mixed"])
    pn = anyr(lambda r: r["all_mixed"])
    core = anyr(lambda r: r["core"] > 0 and r["comp"] > 0)
    active = anyr(lambda r: r["max"] >= 1)
    gen_inc = anyr(lambda r: r["max"] > init_active)
    c2p = anyr(lambda r: r["core"] > 0)
    c2g = anyr(lambda r: r["core"] > 0 and r["max"] > init_active)
    t = {
        "DYN": dyn,
        "FROZEN": frozen,
        "PN": pn,
        "CORE": core,
        "ACTIVE": active,
        "GEN_INC": gen_inc,
        "GEN_UNIFORM": bool(init_uniform and pn),
        "C2_PERSISTENT": c2p,
        "C2_GENERATIVE": c2g,
        "C2_RECURRENT_ACTIVE": active,
        "P_UNION_ACTIVE": anyr(lambda r: r["union"] > 0),
        "P_CORE_GE2": anyr(lambda r: r["core"] >= 2),
        "P_DYNAMIC_CORE": anyr(lambda r: r["core"] > 0 and r["size"] > 1),
        "P_CORE_OR_DYN": anyr(lambda r: r["core"] > 0 or (r["size"] > 1 and r["all_mixed"])),
        "P_ALL_TERMINAL_MIXED": bool(recs) and all(r["all_mixed"] for r in recs),
        "P_SOME_MIXED_STATE": anyr(lambda r: r["any_mixed"]),
        "P_MULTI_STATE_ACTIVE": anyr(lambda r: r["size"] > 1 and r["max"] >= 1),
        "STATIC_ALL_TERMINAL": bool(recs) and all(r["size"] == 1 for r in recs),
        "GEN_INC_GE2": anyr(lambda r: r["max"] >= init_active + 2),
        "GEN_UNION_GT_INIT": anyr(lambda r: r["union"] > init_active),
        "GEN_CORE_UNION_GT_INIT": anyr(lambda r: r["core"] > 0 and r["union"] > init_active),
        "GEN_NEW_SITE_CORE": anyr(
            lambda r: r["core"] > 0 and any(((x0 >> site) & 1) == 0 for site in r["union_sites"])
        ),
        "GEN_UNIFORM_UNION": bool(init_uniform and anyr(lambda r: r["union"] > 0)),
        "GEN_UNIFORM_CORE": bool(init_uniform and c2p),
        "GEN_UNIFORM_DYN": bool(init_uniform and dyn),
    }
    # all targets computed above
    stats = {
        "reachable_count": reachable_count,
        "terminal_count": len(recs),
        "terminal_total_states": sum(r["size"] for r in recs),
        "max_terminal_size": max([r["size"] for r in recs] or [0]),
        "max_core_size": max([r["core"] for r in recs] or [0]),
        "max_core_comp_size": max([r["comp"] for r in recs] or [0]),
        "max_union_size": max([r["union"] for r in recs] or [0]),
        "max_terminal_active": max([r["max"] for r in recs] or [0]),
        "min_terminal_active": min([r["min"] for r in recs] or [0]),
        "max_extension": max([r["max"] - init_active for r in recs] or [-init_active]),
    }
    tv = tuple(bool(t[name]) for name in C.TARGET_NAMES)
    if not active:
        cls = "extinct"
    elif not c2p:
        cls = "active_noncore"
    elif not c2g:
        cls = "persistent_static"
    else:
        cls = "persistent_generative"
    return tv, stats, cls


# ---------------------------------------------------------------------------
# Independent public observation / features / canonical key
# ---------------------------------------------------------------------------


def v_partial_obs(trans, n, x0, L):
    dist = {x0: 0}
    dq = deque([x0])
    while dq:
        s = dq.popleft()
        if dist[s] >= L:
            continue
        for t in v_out_targets(trans, s):
            if t not in dist:
                dist[t] = dist[s] + 1
                dq.append(t)
    obs = tuple(sorted(dist))
    front = tuple(sorted(s for s, d in dist.items() if d == L))
    rows = {}
    for s in obs:
        if dist[s] < L:
            rows[s] = tuple(tuple(r[s]) for r in trans)
    return {"n": n, "m": len(trans), "x0": x0, "L": L, "obs": obs, "front": front, "rows": rows}


def v_features(o):
    n = int(o["n"])
    m = int(o["m"])
    x0 = int(o["x0"])
    obs = list(o["obs"])
    front = list(o["front"])
    rows = {int(s): [dict(r) for r in acts] for s, acts in o["rows"].items()}
    init_active = x0.bit_count()
    seen = set(obs)
    mixed = [0 < x.bit_count() < n for x in obs]
    mixed_frac = sum(mixed) / len(obs) if obs else 0.0
    all_mixed = 1.0 if obs and all(mixed) else 0.0
    fu = front if front else obs
    front_mixed = sum(0 < x.bit_count() < n for x in fu) / len(fu) if fu else 0.0
    actives = [x.bit_count() for x in obs]
    maxa = max(actives) if actives else init_active
    mina = min(actives) if actives else init_active
    const_sites = sum(1 for i in range(n) if len({(x >> i) & 1 for x in obs}) == 1)
    stoch = 0.0
    froz = 0.0
    selfloop = 0
    total = 0
    for s, acts in rows.items():
        if 0 < s.bit_count() < n and all(
            len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1 for r in acts
        ):
            froz = 1.0
        for r in acts:
            total += 1
            if len(r) > 1:
                stoch = 1.0
            if len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1:
                selfloop += 1
    p = init_active / n
    ent = 0.0 if init_active in (0, n) else float(-(p * math.log2(p) + (1 - p) * math.log2(1 - p)))
    return (
        float(n),
        float(m),
        p,
        ent,
        float(len(obs)),
        len(obs) / (2 ** n),
        mixed_frac,
        all_mixed,
        front_mixed,
        maxa / n,
        mina / n,
        const_sites / n,
        stoch,
        froz,
        selfloop / total if total else 0.0,
        float(len(set(actives))),
    )


def v_canonical(o):
    n = int(o["n"])
    m = int(o["m"])
    x0 = int(o["x0"])
    rows = o["rows"]
    expanded = tuple(sorted(rows))
    obs = tuple(sorted(o["obs"]))
    front = tuple(sorted(o["front"]))
    best = None
    N = 1 << n
    for perm in itertools.permutations(range(n)):
        mp = [0] * N
        for mask in range(N):
            v = 0
            for old in range(n):
                if (mask >> old) & 1:
                    v |= 1 << perm[old]
            mp[mask] = v
        rel_states = tuple(sorted(mp[s] for s in expanded))
        orig = {mp[s]: s for s in expanded}
        sigs = []
        for a in range(m):
            sig = []
            for rs in rel_states:
                s = orig[rs]
                sig.append(tuple(sorted((mp[t], p.numerator, p.denominator) for t, p in rows[s][a])))
            sigs.append(tuple(sig))
        sigs.sort()
        key = (
            n,
            m,
            mp[x0],
            tuple(sorted(mp[s] for s in obs)),
            tuple(sorted(mp[s] for s in front)),
            tuple(sigs),
        )
        if best is None or key < best:
            best = key
    return best


def check_target_counts_from_group_members(summary, truth_by_id, target_names):
    """Verify summary group metrics/conflict counts against stored gt1 groups + truth."""
    N = summary["n_worlds"]
    gt1 = summary["groups_members_gt1"]
    n_singletons = summary["n_singletons"]
    assert len(gt1) + n_singletons == summary["n_groups"]
    flat = [w for g in gt1 for w in g]
    assert len(flat) == len(set(flat))
    assert sum(len(g) for g in gt1) + n_singletons == N
    assert max([len(g) for g in gt1] or [0]) == summary["max_group_size"]
    sizes = [len(g) for g in gt1] + [1] * n_singletons
    assert abs(sum(s * s for s in sizes) / N - summary["mean_compatible_set_size"]) < 1e-12
    for t in target_names:
        idx = C.TARGET_INDEX[t]
        pos_total = sum(1 for wid in truth_by_id if truth_by_id[wid][idx])
        # gt1 contribution
        cg = 0
        wic = 0
        maj = 0
        tp = fp = fn = tn = 0
        gt1_pos = 0
        for g in gt1:
            ys = [truth_by_id[w][idx] for w in g]
            p = sum(1 for y in ys if y)
            q = len(ys) - p
            gt1_pos += p
            if p and q:
                cg += 1
                wic += len(ys)
            maj += max(p, q)
            pred = p > q
            for y in ys:
                if y and pred:
                    tp += 1
                elif y and not pred:
                    fn += 1
                elif (not y) and pred:
                    fp += 1
                else:
                    tn += 1
        # singletons: each correctly predicted, positive if true
        sing_pos = pos_total - gt1_pos
        sing_neg = n_singletons - sing_pos
        maj += n_singletons
        tp += sing_pos
        tn += sing_neg
        acc = maj / N
        bal = None
        if (tp + fn) > 0 and (tn + fp) > 0:
            bal = 0.5 * (tp / (tp + fn) + tn / (tn + fp))
        st = summary["per_target"][t]
        assert st["n_pos"] == pos_total, (t, st["n_pos"], pos_total)
        assert st["conflict_groups"] == cg, (t, st["conflict_groups"], cg)
        assert st["worlds_in_conflict"] == wic, (t, st["worlds_in_conflict"], wic)
        assert abs(st["lookup_accuracy"] - acc) < 1e-12, (t, st["lookup_accuracy"], acc)
        if bal is not None:
            assert abs(st["lookup_balanced_accuracy"] - bal) < 1e-12, (t, st["lookup_balanced_accuracy"], bal)
        else:
            assert st["lookup_balanced_accuracy"] is None


def main():
    errors = []
    checks = []

    def require(cond, msg):
        if cond:
            checks.append({"ok": True, "msg": msg})
        else:
            checks.append({"ok": False, "msg": msg})
            errors.append(msg)

    res = json.load(open(RESULTS))
    target_names = res["design"]["target_names"]
    assert list(target_names) == list(C.TARGET_NAMES)

    # ---- C1 kernel enumeration / resource invariants -------------------
    own_h360 = v_h360_kernels()
    require(len(own_h360) == 360, "H360 independent enumeration count = 360")
    own_sigs = {C.kernel_signature(K) for _, _, _, K in own_h360}
    core_h360 = {C.kernel_signature(K) for _, K, _ in C.h360_kernels()}
    require(own_sigs == core_h360, "H360 independent signatures equal c6_core H360")
    g36_k = C.g36_kernels()
    require(len(g36_k) == 36, "G36 count = 36")
    require(
        dict(Counter(C.support_skeleton(K) for _, K in g36_k))
        == {(1, 1, 1): 16, (1, 2, 1): 8, (2, 1, 1): 8, (2, 2, 1): 4},
        "G36 support-skeleton counts (16,8,8,4)",
    )
    named, r2source = C.r2_named_rules()
    newr = C.new_q_rules()
    all_named = {**named, **newr}
    require(len(all_named) == 23, "named rules count = 23")
    require(len({C.kernel_signature(K) for K in all_named.values()}) == 23, "named kernels distinct = 23")
    outside = [r for r, K in all_named.items() if C.kernel_signature(K) not in own_sigs]
    require(len(outside) == 11 and set(outside) == set(res["design"]["outside_h360_named_rules"]),
            "outside-H360 named set = 11 and matches results")
    # independent profile-size check for all 23
    mism = []
    for r, K in all_named.items():
        own_sz = v_profile_size(K)
        exp_sz = res["null_comparison"]["named_per_rule"][r]["exact_weight_profile_class_size"]
        if own_sz != exp_sz:
            mism.append((r, own_sz, exp_sz))
    require(not mism, f"weight-profile class sizes independently match for all 23 named rules (mism={mism})")

    # ---- C2 topologies -------------------------------------------------
    for topo, decl in res["design"]["topologies_n7"].items():
        edges = C.topology_edges(7, topo)
        m = C.topology_metrics(7, edges)
        require(
            [list(e) for e in edges] == decl["edges"]
            and m["edge_count"] == decl["edge_count"]
            and m["degree_sequence"] == decl["degree_sequence"]
            and m["diameter"] == decl["diameter"],
            f"topology n7 {topo} metrics match",
        )
    for topo, decl in res["design"]["topologies_n8"].items():
        edges = C.topology_edges(8, topo)
        m = C.topology_metrics(8, edges)
        require(
            [list(e) for e in edges] == decl["edges"]
            and m["edge_count"] == decl["edge_count"]
            and m["diameter"] == decl["diameter"],
            f"topology n8 {topo} metrics match",
        )

    # ---- C3 independent world checks: named primary & n8 ---------------
    print("[verify] named primary world checks ...", flush=True)
    n7_topo_edges = {t: [tuple(e) for e in C.topology_edges(7, t)] for t in C.TOPOS_N7}
    n8_topo_edges = {t: [tuple(e) for e in C.topology_edges(8, t)] for t in C.TOPOS_N8}
    named_mism = []
    check_topos = ["cycle", "circulant2", "K2_5", "wheel", "binary_tree"]
    for topo in check_topos:
        edges = n7_topo_edges[topo]
        for rule, K in all_named.items():
            trans = v_transitions(7, edges, K)
            for ic, x0 in (("all0", 0), ("all1", 127)):
                R = v_reachable(trans, x0)
                terms = v_terminal_sccs(trans, R)
                tv, stats, cls = v_truth(7, x0, terms, len(R))
                rec = res["target_counts_n7"]["named_per_condition_truth"][topo][ic][rule]
                if list(tv) != rec["truth"]:
                    named_mism.append((topo, ic, rule, "truth"))
                if stats != rec["stats"]:
                    named_mism.append((topo, ic, rule, "stats", stats, rec["stats"]))
                if cls != rec["c2_class"]:
                    named_mism.append((topo, ic, rule, "class"))
    require(not named_mism, f"independent n=7 named world checks 5 topologies x 2 ICs x 23 rules = 230 worlds (mismatches={named_mism[:3]})")

    # n8 named cycle check
    n8_mism = []
    edges = n8_topo_edges["cycle"]
    for rule, K in all_named.items():
        trans = v_transitions(8, edges, K)
        for ic, x0 in (("all0", 0), ("all1", 255)):
            R = v_reachable(trans, x0)
            terms = v_terminal_sccs(trans, R)
            tv, stats, cls = v_truth(8, x0, terms, len(R))
            rec = res["n8_scale_check"]["named_truth"]["cycle"][ic][rule]
            if list(tv) != rec["truth"] or stats != rec["stats"] or cls != rec["c2_class"]:
                n8_mism.append((ic, rule))
    require(not n8_mism, f"independent n=8 named cycle8 worlds = 46 (mismatches={n8_mism[:3]})")

    # ---- C4 independent H360 aggregate checks ----------------------------
    print("[verify] H360 aggregate checks ...", flush=True)
    for topo in ("cycle", "complete"):
        edges = n7_topo_edges[topo]
        counts = {"all0": {t: 0 for t in target_names}, "all1": {t: 0 for t in target_names}}
        for e0, e1, mm, K in own_h360:
            trans = v_transitions(7, edges, K)
            for ic, x0 in (("all0", 0), ("all1", 127)):
                R = v_reachable(trans, x0)
                terms = v_terminal_sccs(trans, R)
                tv, _, _ = v_truth(7, x0, terms, len(R))
                for i, t in enumerate(target_names):
                    if tv[i]:
                        counts[ic][t] += 1
        for ic in ("all0", "all1"):
            stored = res["null_comparison"]["H360"]["per_condition_counts"][topo][ic]
            mism = {t: (stored[t], counts[ic][t]) for t in target_names if stored[t] != counts[ic][t]}
            require(not mism, f"independent H360 n7 {topo} {ic} target counts match (mism={list(mism)[:5]})")
    # G36 counts for cycle and complete from stored H360? recompute via independent G36 subset
    for topo in ("cycle", "complete"):
        edges = n7_topo_edges[topo]
        counts = {"all0": {t: 0 for t in target_names}, "all1": {t: 0 for t in target_names}}
        for e0 in (0, 1, 2):
            for e1 in (0, 1, 2):
                for mm in (0, 1, 2, 3):
                    K = [kk for (a, b, c, kk) in own_h360 if (a, b, c) == (e0, e1, mm)][0]
                    trans = v_transitions(7, edges, K)
                    for ic, x0 in (("all0", 0), ("all1", 127)):
                        R = v_reachable(trans, x0)
                        terms = v_terminal_sccs(trans, R)
                        tv, _, _ = v_truth(7, x0, terms, len(R))
                        for i, t in enumerate(target_names):
                            if tv[i]:
                                counts[ic][t] += 1
        for ic in ("all0", "all1"):
            stored = res["null_comparison"]["G36"]["per_condition_counts"][topo][ic]
            mism = {t: (stored[t], counts[ic][t]) for t in target_names if stored[t] != counts[ic][t]}
            require(not mism, f"independent G36 n7 {topo} {ic} counts match (mism={list(mism)[:5]})")
    # n8 H360 cycle8 aggregate
    print("[verify] H360 n8 cycle8 aggregate ...", flush=True)
    edges = n8_topo_edges["cycle"]
    counts8 = {"all0": {t: 0 for t in target_names}, "all1": {t: 0 for t in target_names}}
    for e0, e1, mm, K in own_h360:
        trans = v_transitions(8, edges, K)
        for ic, x0 in (("all0", 0), ("all1", 255)):
            R = v_reachable(trans, x0)
            terms = v_terminal_sccs(trans, R)
            tv, _, _ = v_truth(8, x0, terms, len(R))
            for i, t in enumerate(target_names):
                if tv[i]:
                    counts8[ic][t] += 1
    for ic in ("all0", "all1"):
        stored = res["n8_scale_check"]["h360_per_condition_counts"]["cycle"][ic]
        mism = {t: (stored[t], counts8[ic][t]) for t in target_names if stored[t] != counts8[ic][t]}
        require(not mism, f"independent H360 n8 cycle {ic} counts match (mism={list(mism)[:5]})")

    # ---- C5 profile null independent checks ------------------------------
    print("[verify] profile null checks ...", flush=True)
    for rule in ("voter", "split", "biased_voter", "q_biased_contest", "q_noisy_voter", "stay"):
        K = all_named[rule]
        pc = C.weight_profile_class(K)
        edges = n7_topo_edges["cycle"]
        per_cond = {
            ic: {t: 0 for t in C.C4_TARGETS + ("C2_PERSISTENT", "C2_GENERATIVE")}
            for ic in ("all0", "all1")
        }
        for Kp in pc:
            trans = v_transitions(7, edges, Kp)
            for ic, x0 in (("all0", 0), ("all1", 127)):
                R = v_reachable(trans, x0)
                terms = v_terminal_sccs(trans, R)
                tv, _, _ = v_truth(7, x0, terms, len(R))
                for t in per_cond[ic]:
                    if tv[C.TARGET_INDEX[t]]:
                        per_cond[ic][t] += 1
        stored = res["null_comparison"]["profile_class_null"][rule]["per_condition_primary_counts"]["cycle"]
        pts = C.C4_TARGETS + ("C2_PERSISTENT", "C2_GENERATIVE")
        mism = {}
        for ic in ("all0", "all1"):
            for j, t in enumerate(pts):
                if stored[ic][j] != per_cond[ic][t]:
                    mism[(ic, t)] = (stored[ic][j], per_cond[ic][t])
        require(not mism, f"independent PROFILE null cycle7 counts match for {rule} (mism={list(mism)[:3]})")

    # ---- C6 canonical ambiguity independently recomputed ------------------
    print("[verify] canonical ambiguity recomputation ...", flush=True)
    truth_map = {}
    for topo in C.TOPOS_N7:
        for ic in ("all0", "all1"):
            for rule in all_named:
                truth_map[f"{topo}|{ic}|{rule}"] = tuple(
                    res["target_counts_n7"]["named_per_condition_truth"][topo][ic][rule]["truth"]
                )
    heldout = res["design"]["heldout_rule_names"]
    amb_topos = ["cycle", "complete", "path", "star", "circulant2", "K2_5"]
    amb_cache = {}
    for L in (1, 2):
        wids = []
        keys = []
        for topo in amb_topos:
            edges = n7_topo_edges[topo]
            for ic, x0 in (("all0", 0), ("all1", 127)):
                for rule in heldout:
                    K = all_named[rule]
                    trans = v_transitions(7, edges, K)
                    o = v_partial_obs(trans, 7, x0, L)
                    wid = f"{topo}|{ic}|{rule}"
                    wids.append(wid)
                    keys.append(v_canonical(o))
        groups = defaultdict(list)
        for k, w in zip(keys, wids):
            groups[k].append(w)
        s = res["ambiguity"]["canonical_unlabeled_observation"][str(L)]
        require(len(wids) == s["n_worlds"], f"canonical L{L} n_worlds matches")
        require(len(groups) == s["n_groups"], f"canonical L{L} n_groups matches ({len(groups)} vs {s['n_groups']})")
        gt1 = [g for g in groups.values() if len(g) > 1]
        require(len(gt1) == s["groups_size_gt1"], f"canonical L{L} groups_size_gt1 matches")
        require(max([len(g) for g in gt1] or [0]) == s["max_group_size"], f"canonical L{L} max_group_size matches")
        for t in target_names:
            idx = C.TARGET_INDEX[t]
            cg = 0
            wic = 0
            for g in groups.values():
                ys = [truth_map[w][idx] for w in g]
                if any(ys) and not all(ys):
                    cg += 1
                    wic += len(g)
            st = s["per_target"][t]
            require(cg == st["conflict_groups"] and wic == st["worlds_in_conflict"],
                    f"canonical L{L} {t} conflict groups/worlds match ({cg}/{wic} vs {st['conflict_groups']}/{st['worlds_in_conflict']})")
        # stored group member lists must be groups of equal independent key
        key_of = dict(zip(wids, keys))
        stored_groups = [sorted(g) for g in s["groups_members_gt1"]]
        own_groups = [sorted(g) for g in gt1]
        require(sorted(stored_groups) == sorted(own_groups), f"canonical L{L} group membership matches independent recomputation")
    # L3 subset
    wids3 = []
    keys3 = []
    for topo in amb_topos:
        edges = n7_topo_edges[topo]
        for rule in ("voter", "q_voter_stay", "q_biased_contest"):
            K = all_named[rule]
            trans = v_transitions(7, edges, K)
            o = v_partial_obs(trans, 7, 0, 3)
            wids3.append(f"{topo}|all0|{rule}")
            keys3.append(v_canonical(o))
    groups3 = defaultdict(list)
    for k, w in zip(keys3, wids3):
        groups3[k].append(w)
    s3 = res["ambiguity"]["canonical_unlabeled_observation"]["3_subset"]
    require(len(groups3) == s3["n_groups"], f"canonical L3 subset n_groups matches ({len(groups3)} vs {s3['n_groups']})")
    require(sorted([sorted(g) for g in groups3.values() if len(g) > 1]) == sorted([sorted(g) for g in s3["groups_members_gt1"]]),
            "canonical L3 subset group membership matches")
    for t in target_names:
        idx = C.TARGET_INDEX[t]
        cg = sum(1 for g in groups3.values() if any(truth_map[w][idx] for w in g) and not all(truth_map[w][idx] for w in g))
        require(cg == s3["per_target"][t]["conflict_groups"], f"canonical L3 subset {t} conflict groups match")

    # ---- C7 feature ambiguity independently recomputed -------------------
    print("[verify] feature ambiguity recomputation ...", flush=True)
    for L in (1, 2, 3):
        wids = []
        keys = []
        for topo in C.TOPOS_N7:
            edges = n7_topo_edges[topo]
            for ic, x0 in (("all0", 0), ("all1", 127)):
                for rule in all_named:
                    K = all_named[rule]
                    trans = v_transitions(7, edges, K)
                    o = v_partial_obs(trans, 7, x0, L)
                    wids.append(f"{topo}|{ic}|{rule}")
                    keys.append(v_features(o))
        groups = defaultdict(list)
        for k, w in zip(keys, wids):
            groups[k].append(w)
        s = res["ambiguity"]["feature_descriptors"][str(L)]
        require(len(wids) == s["n_worlds"], f"feature L{L} n_worlds matches")
        require(len(groups) == s["n_groups"], f"feature L{L} n_groups matches ({len(groups)} vs {s['n_groups']})")
        gt1 = [g for g in groups.values() if len(g) > 1]
        require(len(gt1) == s["groups_size_gt1"], f"feature L{L} groups_size_gt1 matches")
        require(max([len(g) for g in gt1] or [0]) == s["max_group_size"], f"feature L{L} max_group_size matches")
        require(sorted([sorted(g) for g in gt1]) == sorted([sorted(g) for g in s["groups_members_gt1"]]),
                f"feature L{L} group membership matches")
        for t in target_names:
            idx = C.TARGET_INDEX[t]
            cg = sum(1 for g in groups.values() if any(truth_map[w][idx] for w in g) and not all(truth_map[w][idx] for w in g))
            require(cg == s["per_target"][t]["conflict_groups"], f"feature L{L} {t} conflict groups match")

    # ---- C8 internal consistency -----------------------------------------
    print("[verify] internal consistency ...", flush=True)
    # disagreement matrix symmetry / diagonal / denominator
    dis = res["measurement_sensitivity"]["pairwise_disagreement"]["counts"]
    N = res["measurement_sensitivity"]["pairwise_disagreement"]["worlds"]
    okmat = True
    for a in target_names:
        if dis[a][a] != 0:
            okmat = False
        for b in target_names:
            if dis[a][b] != dis[b][a]:
                okmat = False
            if not (0 <= dis[a][b] <= N):
                okmat = False
    require(okmat, "disagreement matrix diagonal 0, symmetric, entries in [0,N]")
    # C2 class sums
    c2 = res["measurement_sensitivity"]["c2_class"]
    require(sum(c2["primary_all_worlds"].values()) == c2["primary_all_of"], "C2 class primary counts sum to denominator")
    # threshold sweep consistency
    hist = res["measurement_sensitivity"]["primary_stats_histograms"]["max_core_size"]
    sweep = res["measurement_sensitivity"]["threshold_sweeps"]["core_ge_t"]
    for t in range(1, 8):
        expect = sum(int(v) for k, v in hist.items() if int(k) >= t)
        require(sweep[str(t)] == expect, f"core_ge_t[{t}] matches core histogram")
    # H360/G36 denominator counts
    for cls, denom in (("H360", 360), ("G36", 36)):
        for topo in C.TOPOS_N7:
            for ic in ("all0", "all1"):
                vals = res["null_comparison"][cls]["per_condition_counts"][topo][ic]
                require(all(0 <= vals[t] <= denom for t in target_names), f"{cls} counts in [0,{denom}] {topo}/{ic}")
    # named per condition truth shape
    okn = True
    for topo in C.TOPOS_N7:
        for ic in ("all0", "all1"):
            for rule in all_named:
                rec = res["target_counts_n7"]["named_per_condition_truth"][topo][ic][rule]
                if len(rec["truth"]) != len(target_names):
                    okn = False
    require(okn, "named per-condition truth vectors length 25")
    # stats consistency with horizon/IC summaries bounds
    h = res["measurement_sensitivity"]["horizon_truncation"]
    for L in ("1", "2", "3"):
        require(h[L]["worlds_of"] == 168 and 0 <= h[L]["worlds_with_any_flip"] <= 168, f"horizon L{L} bounds")
    ic = res["measurement_sensitivity"]["initial_condition"]["all0_vs_all1_primary_pairs"]
    require(ic["pairs"] == 371 * 8, "initial-condition primary pair count = 371*8")
    require(all(0 <= v <= ic["pairs"] for v in ic["flip_counts"].values()), "IC flip counts in bounds")
    # hashes
    for fname, key in (("c6_core.py", "c6_core.py"), ("run_c6.py", "run_c6.py"), ("PREREGISTRATION.md", "PREREGISTRATION.md")):
        cur = sha256_file(ROOT / fname)
        require(cur == res["meta"]["source_hashes"][key], f"source hash matches for {fname}")

    # group summary membership consistency (canonical/feature) using stored groups
    canon_L12_ids = [
        f"{topo}|{ic}|{rule}"
        for topo in amb_topos
        for ic in ("all0", "all1")
        for rule in heldout
    ]
    canon_L3_ids = wids3
    feature_ids = wids  # last feature loop L=3 ids equal all 368 named worlds
    for label, amb in (("canonical", res["ambiguity"]["canonical_unlabeled_observation"]),
                       ("feature", res["ambiguity"]["feature_descriptors"])):
        for L, s in amb.items():
            if label == "canonical":
                ids = canon_L12_ids if L in ("1", "2") else canon_L3_ids
            else:
                ids = feature_ids
            try:
                check_target_counts_from_group_members(s, {wid: truth_map[wid] for wid in ids}, target_names)
                checks.append({"ok": True, "msg": f"{label} L{L} stored group summary internally consistent"})
            except AssertionError as e:
                errors.append(f"{label} L{L} group summary inconsistency: {e}")
                checks.append({"ok": False, "msg": f"{label} L{L} group summary consistency"})

    # hand toy checks
    # swap kernel on complete4 from 2 active -> DYN true, C2 class active_noncore
    Kswap = all_named["swap"]
    tr = v_transitions(4, C.topology_edges(4, "complete"), Kswap)
    R = v_reachable(tr, 0b0011)
    tv, stats, cls = v_truth(4, 0b0011, v_terminal_sccs(tr, R), len(R))
    require(tv[C.TARGET_INDEX["DYN"]] and cls == "active_noncore" and stats["max_terminal_size"] == 6,
            "toy swap complete4 mixed: DYN true, class active_noncore, terminal size 6")
    # identity all0 vs one-active
    Kstay = all_named["stay"]
    tr = v_transitions(3, C.topology_edges(3, "path"), Kstay)
    R = v_reachable(tr, 0)
    tv0, _, cls0 = v_truth(3, 0, v_terminal_sccs(tr, R), len(R))
    require(not tv0[C.TARGET_INDEX["DYN"]] and not tv0[C.TARGET_INDEX["ACTIVE"]] and cls0 == "extinct",
            "toy stay path3 all0: extinct, no active")
    R1 = v_reachable(tr, 1)
    tv1, _, cls1 = v_truth(3, 1, v_terminal_sccs(tr, R1), len(R1))
    require(tv1[C.TARGET_INDEX["FROZEN"]] and tv1[C.TARGET_INDEX["C2_PERSISTENT"]] and cls1 == "persistent_static",
            "toy stay path3 one-active: frozen/persistent_static")

    status = "PASS" if not errors else "FAIL"
    out = {
        "status": status,
        "n_checks": len(checks),
        "n_errors": len(errors),
        "errors": errors,
        "checks": checks,
        "hashes": {
            "c6_results.json": sha256_file(RESULTS),
            "c6_core.py": sha256_file(ROOT / "c6_core.py"),
            "run_c6.py": sha256_file(ROOT / "run_c6.py"),
            "verify_c6.py": sha256_file(ROOT / "verify_c6.py"),
            "PREREGISTRATION.md": sha256_file(ROOT / "PREREGISTRATION.md"),
        },
    }
    with open(VERIFY, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"[verify] {status}: {len(checks)} checks, {len(errors)} errors -> {VERIFY}", flush=True)
    if errors:
        for e in errors[:20]:
            print("  ERROR:", e, flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
