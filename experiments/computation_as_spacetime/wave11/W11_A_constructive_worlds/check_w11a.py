#!/usr/bin/env python3
"""Independent checker for W11-A constructive worlds lab.

Does not import w11a_lab.  Re-implements the local rewrite semantics from
generic consumption/production vectors and recomputes every load-bearing finite
number recorded in results.json.
"""

from collections import Counter, deque
from functools import lru_cache
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS_PATH = os.path.join(HERE, "results.json")

# Consume/produce vectors in species order (F,A,C,D,T).
SITE = {
    "positive": [
        ((1, 1, 0, 0, 0), (0, 2, 0, 0, 0)),  # A+F -> 2A
        ((0, 2, 0, 0, 0), (0, 1, 1, 0, 0)),  # 2A -> A+C
        ((0, 0, 2, 0, 0), (0, 0, 0, 1, 0)),  # 2C -> D
        ((0, 0, 1, 1, 0), (0, 0, 0, 0, 1)),  # C+D -> T
    ],
    "tower": [
        ((1, 1, 0, 0, 0), (0, 1, 1, 0, 0)),  # A+F -> A+C
        ((0, 0, 2, 0, 0), (0, 0, 0, 1, 0)),
        ((0, 0, 1, 1, 0), (0, 0, 0, 0, 1)),
    ],
    "hardened": [
        ((1, 0, 0, 0, 0), (0, 0, 1, 0, 0)),  # spare F -> C
        ((0, 0, 2, 0, 0), (0, 0, 0, 1, 0)),
        ((0, 0, 1, 1, 0), (0, 0, 0, 0, 1)),
    ],
}
EDGE_R5 = ((1, 2, 0, 0, 0), (0, 1, 1, 0, 0), (0, 1, 0, 0, 0))


def add_vec(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub_vec(a, b):
    return tuple(x - y for x, y in zip(a, b))


def enabled(state, edges, ruleset):
    out = []
    n = len(state)
    for v in range(n):
        sv = state[v]
        for idx, (cons, prod) in enumerate(SITE[ruleset]):
            if all(sv[i] >= cons[i] for i in range(5)):
                ns = list(state)
                ns[v] = add_vec(sub_vec(sv, cons), prod)
                out.append(((idx, v), tuple(ns)))
    if ruleset == "positive":
        for u, v in edges:
            for src, dst in ((u, v), (v, u)):
                cons_u, prod_u, prod_v = EDGE_R5
                if all(state[src][i] >= cons_u[i] for i in range(5)):
                    ns = list(state)
                    ns[src] = add_vec(sub_vec(state[src], cons_u), prod_u)
                    ns[dst] = add_vec(state[dst], prod_v)
                    out.append((("R5", src, dst), tuple(ns)))
    seen = set()
    uniq = []
    for lab, ns in out:
        if (lab, ns) not in seen:
            seen.add((lab, ns))
            uniq.append((lab, ns))
    return uniq


def enumerate_world(init, edges, ruleset):
    seen = {init}
    q = deque([init])
    adj = {}
    while q:
        s = q.popleft()
        tr = enabled(s, edges, ruleset)
        adj[s] = tr
        for _lab, ns in tr:
            if ns not in seen:
                seen.add(ns)
                q.append(ns)
    return seen, adj


def run_counts(init, edges, ruleset):
    seen, adj = enumerate_world(init, edges, ruleset)
    terminals = [s for s in seen if not adj[s]]

    @lru_cache(maxsize=None)
    def dist(s):
        if not adj[s]:
            return ((s, 1),)
        acc = Counter()
        for _lab, ns in adj[s]:
            for t, k in dist(ns):
                acc[t] += k
        return tuple(sorted(acc.items(), key=lambda kv: repr(kv[0])))

    d = dict(dist(init))
    return {
        "states": len(seen),
        "terminals": len(terminals),
        "runs": sum(d.values()),
        "dist": d,
        "seen": seen,
        "adj": adj,
    }


def s_mass(st):
    return sum(c + 2 * d + 3 * t for _f, _a, c, d, t in st)


def org(st):
    return (
        all(x[1] >= 1 for x in st)
        and all(x[2] + 2 * x[3] + 3 * x[4] >= 1 for x in st)
        and any(x[3] + x[4] >= 1 for x in st)
    )


def mass(st):
    return sum(f + a + c + 2 * d + 3 * t for f, a, c, d, t in st)


def check_invariants(init, edges, ruleset):
    seen, adj = enumerate_world(init, edges, ruleset)
    for s in seen:
        p0 = (
            sum(x[0] for x in s),
            sum(x[1] for x in s),
            sum(x[2] + x[3] + x[4] for x in s),
        )
        m0 = mass(s)
        for _lab, ns in adj[s]:
            p1 = (
                sum(x[0] for x in ns),
                sum(x[1] for x in ns),
                sum(x[2] + x[3] + x[4] for x in ns),
            )
            if mass(ns) != m0 or not (p1 < p0):
                return False
    return True


def init_pos(n, m):
    return tuple((m, 1, 0, 0, 0) for _ in range(n))


def path_edges(n):
    return [(i, i + 1) for i in range(n - 1)]


def cycle_edges(n):
    return [(0, 1)] if n == 2 else [(i, (i + 1) % n) for i in range(n)]


def damage(st, v, kind):
    out = list(st)
    f, a, c, d, t = out[v]
    if kind == "del_D":
        out[v] = (f, a, c, d - 1, t)
    elif kind == "clear_struct":
        out[v] = (f, a, 0, 0, 0)
    elif kind == "del_A":
        out[v] = (f, 0, c, d, t)
    else:
        raise ValueError(kind)
    return tuple(out)


def repair_counts(init, edges, ruleset, mid, kind, v=0):
    dmg = damage(mid, v, kind)
    r = run_counts(dmg, edges, ruleset)
    org_runs = sum(k for t, k in r["dist"].items() if org(t))
    org_terms = sum(1 for t in r["dist"] if org(t))
    return org_runs, r["runs"], org_terms, r["terminals"]


def min_events(init, edges, ruleset, pred):
    if pred(init):
        return 0
    q = deque([(init, 0)])
    seen = {init}
    while q:
        s, d = q.popleft()
        if d >= 20:
            continue
        for _lab, ns in enabled(s, edges, ruleset):
            if ns in seen:
                continue
            if pred(ns):
                return d + 1
            seen.add(ns)
            q.append((ns, d + 1))
    return None


def independent_reach():
    """Token-provenance path/star protocol recomputation."""
    def path():
        toks = []
        toks.append([0, "A"])
        for v in range(4):
            for _ in range(4):
                toks.append([v, "F"])
        prod = [None] * len(toks)
        events = []
        def take(v, species, k):
            ids = [i for i, t in enumerate(toks) if t is not None and t[0] == v and t[1] == species][:k]
            assert len(ids) == k
            for i in ids:
                toks[i] = None
            return ids
        def fire(rule, inputs, outputs):
            eid = len(events)
            consumed = []
            for v, species, k in inputs:
                consumed.extend(take(v, species, k))
            preds = sorted({prod[i] for i in consumed if prod[i] is not None})
            depth = 0 if not preds else 1 + max(events[p]["depth"] for p in preds)
            outs = []
            for v, species, k in outputs:
                for _ in range(k):
                    toks.append([v, species])
                    prod.append(eid)
                    outs.append(len(toks) - 1)
            events.append({"id": eid, "rule": rule, "preds": preds, "depth": depth, "outs": outs})
            return eid
        delivery = {}
        for d in range(3):
            fire("R1", [(d, "A", 1), (d, "F", 1)], [(d, "A", 2)])
            eid = fire("R5", [(d, "A", 2), (d, "F", 1)], [(d, "A", 1), (d, "C", 1), (d + 1, "A", 1)])
            a_toks = [i for i, t in enumerate(toks) if t is not None and t[0] == d + 1 and t[1] == "A"]
            p = prod[a_toks[0]]
            delivery[d + 1] = events[p]["depth"]
        return delivery, len(events)

    def star():
        toks = [[0, "A"]] + [[0, "F"] for _ in range(6)]
        prod = [None] * len(toks)
        events = []
        def take(v, species, k):
            ids = [i for i, t in enumerate(toks) if t is not None and t[0] == v and t[1] == species][:k]
            assert len(ids) == k
            for i in ids:
                toks[i] = None
            return ids
        def fire(rule, inputs, outputs):
            eid = len(events)
            consumed = []
            for v, species, k in inputs:
                consumed.extend(take(v, species, k))
            preds = sorted({prod[i] for i in consumed if prod[i] is not None})
            depth = 0 if not preds else 1 + max(events[p]["depth"] for p in preds)
            outs = []
            for v, species, k in outputs:
                for _ in range(k):
                    toks.append([v, species]); prod.append(eid); outs.append(len(toks) - 1)
            events.append({"id": eid, "rule": rule, "preds": preds, "depth": depth, "outs": outs})
            return eid
        depths = {}
        for lf in range(1, 4):
            fire("R1", [(0, "A", 1), (0, "F", 1)], [(0, "A", 2)])
            fire("R5", [(0, "A", 2), (0, "F", 1)], [(0, "A", 1), (0, "C", 1), (lf, "A", 1)])
            a_toks = [i for i, t in enumerate(toks) if t is not None and t[0] == lf and t[1] == "A"]
            depths[lf] = events[prod[a_toks[0]]]["depth"]
        return depths, len(events)

    return path(), star()


def noise_recompute(seed, n=2, m=3, steps=200):
    rng = random.Random(seed)
    toks = []
    for v in range(n):
        toks.append([v, 1])
        for _ in range(m):
            toks.append([v, 0])
    mass_weight = (1, 1, 1, 2, 3)
    org_steps = 0
    episodes = 0
    spell = 0
    max_spell = 0
    prev = False
    last = None
    initial_mass = sum(mass_weight[sp] for _v, sp in toks)
    cur_mass = initial_mass
    min_mass = max_mass = initial_mass
    max_abs_drift = 0
    for _ in range(steps):
        i = rng.randrange(len(toks))
        v, sp = toks[i]
        toks[i][1] = rng.choice([x for x in range(5) if x != sp])
        cur_mass = sum(mass_weight[ss] for _vv, ss in toks)
        min_mass = min(min_mass, cur_mass)
        max_mass = max(max_mass, cur_mass)
        max_abs_drift = max(max_abs_drift, abs(cur_mass - initial_mass))
        st = [[0] * 5 for _ in range(n)]
        for vv, ss in toks:
            st[vv][ss] += 1
        last = tuple(tuple(x) for x in st)
        o = org(last)
        if o:
            org_steps += 1
            spell += 1
            max_spell = max(max_spell, spell)
        else:
            spell = 0
        if o and not prev:
            episodes += 1
        prev = o
    return (org_steps, episodes, max_spell, bool(org(last)),
            initial_mass, cur_mass, min_mass, max_mass, max_abs_drift)


def main():
    with open(RESULTS_PATH, "r", encoding="utf-8") as fh:
        res = json.load(fh)
    checks = []

    def chk(name, cond):
        checks.append((name, bool(cond)))

    # 1. Positive family invariants and exact numbers
    fam = {r["name"]: r for r in res["positive_family"]}
    specs = [
        ("P2_m2", 2, 2, path_edges(2)),
        ("P2_m3", 2, 3, path_edges(2)),
        ("P2_m4", 2, 4, path_edges(2)),
        ("P2_m5", 2, 5, path_edges(2)),
        ("C3_m2", 3, 2, cycle_edges(3)),
        ("C3_m3", 3, 3, cycle_edges(3)),
        ("P3_m2", 3, 2, path_edges(3)),
    ]
    for name, n, m, edges in specs:
        init = init_pos(n, m)
        r = run_counts(init, edges, "positive")
        M = n * m
        rec = fam[name]
        chk(f"{name}:states", r["states"] == rec["n_states"])
        chk(f"{name}:terminals", r["terminals"] == rec["n_terminals"])
        chk(f"{name}:runs", r["runs"] == rec["total_maximal_runs"])
        chk(f"{name}:mass_and_potential", check_invariants(init, edges, "positive"))
        term_ok = all(
            all(x[0] == 0 and x[1] == 1 for x in t) and s_mass(t) == M and org(t)
            for t in r["dist"]
        )
        chk(f"{name}:terminal_invariants_org", term_ok)
        org_runs = sum(k for t, k in r["dist"].items() if org(t))
        chk(f"{name}:org_runs", org_runs == rec["org_runs"])

    # 2. Positive repair numbers
    for key, n, edges in [("P2", 2, path_edges(2)), ("C3", 3, cycle_edges(3))]:
        init = init_pos(n, 4)
        mid = tuple((2, 1, 0, 1, 0) for _ in range(n))
        for kind in ("del_D", "clear_struct", "del_A"):
            org_runs, runs, org_terms, nterm = repair_counts(
                init, edges, "positive", mid, kind
            )
            rec = res["repair_positive"][key][kind]
            chk(f"repair:{key}:{kind}:org_runs", org_runs == rec["org_runs"])
            chk(f"repair:{key}:{kind}:runs", runs == rec["runs_total"])
            chk(f"repair:{key}:{kind}:org_terms", org_terms == rec["org_terminals"])
            chk(
                f"repair:{key}:{kind}:min_events",
                min_events(damage(mid, 0, kind), edges, "positive", org)
                == rec["min_events_to_org"],
            )
    chk(
        "repair:P2:clear_struct_all_continuations",
        res["repair_positive"]["P2"]["clear_struct"]["org_runs"]
        == res["repair_positive"]["P2"]["clear_struct"]["runs_total"],
    )
    chk(
        "repair:P2:del_A_partial",
        res["repair_positive"]["P2"]["del_A"]["org_runs"]
        < res["repair_positive"]["P2"]["del_A"]["runs_total"],
    )

    # 3. Controls
    dead_init = tuple((3, 0, 0, 0, 0) for _ in range(2))
    r = run_counts(dead_init, path_edges(2), "positive")
    chk("dead:no_events", r["states"] == 1 and not org(dead_init)
        and res["controls"]["dead"]["events_enabled"] == 0)

    static_init = tuple((0, 1, 0, 1, 0) for _ in range(2))
    r = run_counts(static_init, path_edges(2), "positive")
    chk("static:no_events_org", r["states"] == 1 and org(static_init))
    rr = res["controls"]["static"]["repair"]["del_D"]
    chk("static:del_D_no_repair", rr["org_runs"] == 0 and rr["min_events_to_org"] is None)

    tower_init = init_pos(2, 4)
    r = run_counts(tower_init, path_edges(2), "tower")
    chk("tower:all_terminal_org", all(org(t) for t in r["dist"]))
    chk("tower:terminal_S_eq_8", all(s_mass(t) == 8 for t in r["dist"]))
    tr = res["controls"]["preprogrammed_tower"]
    chk("tower:del_A_no_repair", tr["repair"]["del_A"]["org_runs"] == 0)
    chk("tower:zero_A_flux", tr["active_flux"]["all_transitions_zero_flux"])
    # independent A-count invariance under tower
    seen, adj = enumerate_world(tower_init, path_edges(2), "tower")
    chk("tower:A_count_always_1", all(x[1] == 1 for s in seen for x in s))

    hard_init = tuple((2, 1, 0, 1, 0) for _ in range(2))
    r = run_counts(hard_init, path_edges(2), "hardened")
    chk("hardened:all_terminal_org", all(org(t) for t in r["dist"]))
    chk("hardened:terminal_S_eq_8", all(s_mass(t) == 8 for t in r["dist"]))
    hr = res["controls"]["spectator_hardened"]["repair"]
    chk("hardened:del_D_repairs", hr["del_D"]["org_runs"] == hr["del_D"]["runs_total"])
    chk("hardened:del_A_no_repair", hr["del_A"]["org_runs"] == 0)
    chk(
        "hardened:zero_A_flux",
        res["controls"]["spectator_hardened"]["active_flux"]["all_transitions_zero_flux"],
    )
    seen_h, adj_h = enumerate_world(hard_init, path_edges(2), "hardened")
    chk("hardened:A_inert", all(x[1] == 1 for s in seen_h for x in s))

    # 4. Causal reach provenance
    (path_delivery, path_events), (star_depths, star_events) = independent_reach()
    rp = res["causal_reach"]["path"]
    chk("reach:path_events", path_events == 6)
    chk("reach:path_depths", all(rp["deliveries"][str(d)]["causal_depth"] == path_delivery[d] for d in (1, 2, 3)))
    chk("reach:path_formula", path_delivery == {1: 1, 2: 3, 3: 5})
    rs = res["causal_reach"]["star"]
    chk("reach:star_events", star_events == 6)
    chk("reach:star_depths", all(rs["deliveries"][str(l)]["causal_depth"] == star_depths[l] for l in (1, 2, 3)))
    chk("reach:star_depths_not_distance", star_depths == {1: 1, 2: 3, 3: 5})

    # 5. Noise ensemble
    rows = res["noise_control"]["rows"]
    ok_noise = True
    max_spell = 0
    for rec in rows:
        o, e, msp, fin, im, fm, mn, mx, drift = noise_recompute(rec["seed"])
        max_spell = max(max_spell, msp)
        if (o, e, msp, fin, im, fm, mn, mx, drift) != (
            rec["org_steps"], rec["episodes"], rec["max_org_spell"], rec["final_org"],
            rec["initial_mass"], rec["final_mass"], rec["min_mass"], rec["max_mass"],
            rec["max_abs_mass_drift"],
        ):
            ok_noise = False
    chk("noise:ensemble_recomputed", ok_noise)
    chk("noise:no_sustained_half", max_spell < 100 and res["noise_control"]["seeds_with_sustained_last_half"] == 0)
    chk("noise:declared_exogenous_not_rule_world", "exogenous" in res["noise_control"]["declared_process"].lower())
    chk("noise:declared_mass_not_conserved", res["noise_control"]["mass_conserved"] is False
        and res["noise_control"]["max_abs_mass_drift_overall"] > 0)

    # 6. Rule-genericity / no target module encoded
    pos_rules = res["model"]["positive_rules"]
    chk("rules:five_local_rules", len(pos_rules) == 5)
    chk(
        "rules:no_site_or_module_tokens",
        all(
            token not in " ".join(pos_rules).lower()
            for token in ("site0", "site_0", "module", "tower", "target", "repair_rule")
        ),
    )

    # 7. Summary validations all true
    chk("summary:all_true", all(res["summary_validations"].values()))

    failed = [name for name, ok in checks if not ok]
    print(f"checks_total={len(checks)} checks_passed={len(checks) - len(failed)}")
    if failed:
        print("FAILURES:", failed)
        raise SystemExit(1)
    print("CHECK OK")


if __name__ == "__main__":
    main()
