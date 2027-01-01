"""Independent exact verifier for H3 RCR data.

Reads only data/rcr_exact_results.json (world definitions and reported claims),
recomputes every reported structural, reachability, invariant, cycle and
fairness claim by independent algorithms (brute-force subset checks, extreme-ray
enumeration, independent BFS/SCC, independent simulation), and reports PASS/FAIL.

Exits nonzero on any mismatch.  No third-party dependencies.
"""

from __future__ import annotations

import json
import sys
from collections import deque
from fractions import Fraction
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data" / "rcr_exact_results.json"

ERRORS = []
CHECKS = 0


def check(cond, msg):
    global CHECKS
    CHECKS += 1
    if not cond:
        ERRORS.append(msg)


# ---------------------------------------------------------------------------
# Parse JSON world records
# ---------------------------------------------------------------------------

def parse_world(rec):
    places = tuple(rec["places"])
    events = {}
    for e, d in rec["events"].items():
        events[e] = (
            {p: int(v) for p, v in d["inputs"].items()},
            {p: int(v) for p, v in d["outputs"].items()},
        )
    m0 = tuple(int(rec["m0"].get(p, 0)) for p in places)
    return {
        "places": places,
        "events": events,
        "event_names": tuple(sorted(events)),
        "m0": m0,
        "index": {p: i for i, p in enumerate(places)},
    }


def enabled(w, m, e):
    inp, _ = w["events"][e]
    return all(m[w["index"][p]] >= v for p, v in inp.items())


def fire(w, m, e):
    inp, out = w["events"][e]
    vals = list(m)
    for p, v in inp.items():
        vals[w["index"][p]] -= v
    for p, v in out.items():
        vals[w["index"][p]] += v
    return tuple(vals)


def succ(w, m):
    return [(e, fire(w, m, e)) for e in w["event_names"] if enabled(w, m, e)]


def to_tuple(w, d):
    return tuple(int(d.get(p, 0)) for p in w["places"])


def dict_positive(w, m):
    return {p: m[i] for i, p in enumerate(w["places"]) if m[i] > 0}


def canon_dict(d):
    return tuple(sorted((p, int(v)) for p, v in d.items() if int(v) != 0))


# ---------------------------------------------------------------------------
# Independent exact linear algebra
# ---------------------------------------------------------------------------

def rref_zero(rows, ncols):
    M = [[Fraction(x) for x in row] for row in rows]
    piv = []
    r = 0
    for c in range(ncols):
        sel = None
        for i in range(r, len(M)):
            if M[i][c] != 0:
                sel = i
                break
        if sel is None:
            continue
        M[r], M[sel] = M[sel], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                fac = M[i][c]
                M[i] = [M[i][j] - fac * M[r][j] for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == len(M):
            break
    return M, piv


def rank(rows, ncols):
    if not rows:
        return 0
    _M, piv = rref_zero(rows, ncols)
    return len(piv)


def nullspace_one(rows, ncols):
    if not rows:
        if ncols == 1:
            return [Fraction(1)]
        return None
    M, piv = rref_zero(rows, ncols)
    free = [c for c in range(ncols) if c not in piv]
    if len(free) != 1:
        return None
    fc = free[0]
    v = [Fraction(0)] * ncols
    v[fc] = Fraction(1)
    for i, pc in enumerate(piv):
        v[pc] = -M[i][fc]
    return v


def extreme_ray_supports(w):
    """All supports of nonzero nonnegative y with y^T C = 0, via extreme rays."""
    places = w["places"]
    p = len(places)
    E = w["event_names"]
    # K rows: event equations sum_p y_p C[p,e] = 0
    K = []
    for e in E:
        inp, out = w["events"][e]
        K.append([
            Fraction(out.get(pl, 0) - inp.get(pl, 0)) for pl in places
        ])
    d = p - rank(K, p)
    if d <= 0:
        return [], []
    rays = set()
    for Z in combinations(range(p), d - 1):
        rows = [list(row) for row in K]
        for zi in Z:
            row = [Fraction(0)] * p
            row[zi] = Fraction(1)
            rows.append(row)
        v = nullspace_one(rows, p)
        if v is None:
            continue
        first = None
        for x in v:
            if x != 0:
                first = x
                break
        if first is None:
            continue
        if first < 0:
            v = [-x for x in v]
        if any(x < 0 for x in v):
            continue
        s = sum(v)
        if s > 0:
            rays.add(tuple(x / s for x in v))
    rays = sorted(rays)
    ray_supports = []
    for v in rays:
        ray_supports.append([places[i] for i, x in enumerate(v) if x > 0])
    supports = set()
    for r in range(1, len(rays) + 1):
        for comb in combinations(rays, r):
            Q = frozenset(
                places[i]
                for v in comb
                for i, x in enumerate(v)
                if x > 0
            )
            supports.add(Q)
    return sorted(supports, key=lambda q: (len(q), sorted(q))), ray_supports


# ---------------------------------------------------------------------------
# Independent structural checks
# ---------------------------------------------------------------------------

def trap(w, Q):
    Q = set(Q)
    if not Q:
        return False
    for e in w["event_names"]:
        inp, out = w["events"][e]
        if any(inp.get(p, 0) > 0 for p in Q) and not any(out.get(p, 0) > 0 for p in Q):
            return False
    return True


def siphon(w, Q):
    Q = set(Q)
    if not Q:
        return False
    for e in w["event_names"]:
        inp, out = w["events"][e]
        if any(out.get(p, 0) > 0 for p in Q) and not any(inp.get(p, 0) > 0 for p in Q):
            return False
    return True


def product_closed(w, Q):
    Q = set(Q)
    for e in w["event_names"]:
        inp, out = w["events"][e]
        if set(inp) <= Q and not set(out) <= Q:
            return False
    return True


def marked(w, Q, m=None):
    if m is None:
        m = w["m0"]
    return sum(m[w["index"][p]] for p in Q) > 0


def minimal_sets(family):
    fam = [frozenset(q) for q in family]
    out = [q for q in fam if not any(t < q for t in fam)]
    return sorted(set(out), key=lambda q: (len(q), sorted(q)))


def all_nonempty_subsets(places):
    for r in range(1, len(places) + 1):
        for Q in combinations(places, r):
            yield Q


# ---------------------------------------------------------------------------
# Independent reachability and SCC
# ---------------------------------------------------------------------------

def reach(w, max_states=5000):
    m0 = w["m0"]
    seen = {m0}
    q = deque([m0])
    edges = []
    trunc = False
    while q:
        m = q.popleft()
        for e, m2 in succ(w, m):
            if m2 not in seen and len(seen) >= max_states:
                trunc = True
                continue
            edges.append((m, e, m2))
            if m2 not in seen:
                seen.add(m2)
                q.append(m2)
    states = sorted(seen)

    def sccs_from(states, edges):
        adj = {s: [] for s in states}
        radj = {s: [] for s in states}
        for u, _e, v in edges:
            adj[u].append(v)
            radj[v].append(u)
        visited = set()
        order = []
        for s in states:
            if s in visited:
                continue
            stack = [(s, 0)]
            visited.add(s)
            while stack:
                v, i = stack[-1]
                if i < len(adj[v]):
                    nb = adj[v][i]
                    stack[-1] = (v, i + 1)
                    if nb not in visited:
                        visited.add(nb)
                        stack.append((nb, 0))
                else:
                    order.append(v)
                    stack.pop()
        seen2 = set()
        comps = []
        for s in reversed(order):
            if s in seen2:
                continue
            comp = []
            stack = [s]
            seen2.add(s)
            while stack:
                v = stack.pop()
                comp.append(v)
                for nb in radj[v]:
                    if nb not in seen2:
                        seen2.add(nb)
                        stack.append(nb)
            comps.append(sorted(comp))
        comp_of = {}
        for k, c in enumerate(comps):
            for s in c:
                comp_of[s] = k
        terminal = [c for c in comps if all(comp_of[v] == comp_of[u] for u in c for v in adj[u])]
        return comps, terminal

    comps, terminal = sccs_from(states, edges)
    return {
        "states": states,
        "edges": edges,
        "truncated": trunc,
        "sccs": comps,
        "terminal": terminal,
    }


# ---------------------------------------------------------------------------
# Independent graph / fairness helpers
# ---------------------------------------------------------------------------

def simple_cycles(states, edges):
    adj = {s: set() for s in states}
    for u, _e, v in edges:
        adj[u].add(v)
    cycles = set()

    def dfs(start, cur, path, seen):
        for nb in sorted(adj[cur]):
            if nb == start:
                cycles.add(tuple(path))
            elif nb not in seen and nb >= start:
                dfs(start, nb, path + [nb], seen | {nb})

    for s in sorted(states):
        dfs(s, s, [s], {s})
    return cycles


def reachable_avoiding(w, target_event, max_states=5000):
    seen = {w["m0"]}
    q = deque([w["m0"]])
    while q:
        m = q.popleft()
        for e, m2 in succ(w, m):
            if e == target_event:
                continue
            if m2 not in seen:
                if len(seen) >= max_states:
                    raise RuntimeError("avoiding-reachability cap hit")
                seen.add(m2)
                q.append(m2)
    return seen


def shortest_distance(w, start, target, max_steps=30):
    s = to_tuple(w, start)
    t = to_tuple(w, target)
    if s == t:
        return 0
    seen = {s}
    q = deque([(s, 0)])
    while q:
        m, d = q.popleft()
        if d >= max_steps:
            continue
        for _e, m2 in succ(w, m):
            if m2 == t:
                return d + 1
            if m2 not in seen:
                seen.add(m2)
                q.append((m2, d + 1))
    return None


def cycle_profile(w, rec):
    start = to_tuple(w, rec["start"])
    m = start
    visited = []
    fired = []
    for e in rec["events"]:
        if not enabled(w, m, e):
            return {"legal": False}
        visited.append(m)
        fired.append(e)
        m = fire(w, m, e)
    periodic = (m == start)
    if not periodic:
        return {"legal": True, "periodic": False}
    enabled_sets = [
        {e for e in w["event_names"] if enabled(w, s, e)} for s in visited
    ]
    union = set().union(*enabled_sets) if enabled_sets else set()
    always = set.intersection(*enabled_sets) if enabled_sets else set()
    fired_set = set(fired)
    weak = not any(e in always and e not in fired_set for e in w["event_names"])
    strong = not any(e in union and e not in fired_set for e in w["event_names"])
    changes = sum(1 for i, s in enumerate(visited) if fire(w, s, fired[i]) != s)
    return {
        "legal": True,
        "periodic": True,
        "fired_events": sorted(fired_set),
        "enabled_union": sorted(union),
        "enabled_always": sorted(always),
        "weak_fair": weak,
        "strong_fair": strong,
        "marking_changes": changes,
        "nondegenerate": changes > 0,
    }


# ---------------------------------------------------------------------------
# Verification routine
# ---------------------------------------------------------------------------

def main():
    DATA_OBJ = json.loads(DATA.read_text())
    worlds = {name: parse_world(rec) for name, rec in DATA_OBJ["worlds"].items()}

    # 1. World count / names consistency
    check(DATA_OBJ["world_count"] == len(worlds),
          "world_count mismatch")
    check(set(DATA_OBJ["world_names"]) == set(worlds),
          "world_names mismatch")

    # 2. Per-world structural and reachability verification
    for name, rec in DATA_OBJ["worlds"].items():
        w = worlds[name]
        st = rec["structure"]
        places = w["places"]

        # brute-force traps and siphons
        traps = [Q for Q in all_nonempty_subsets(places) if trap(w, Q)]
        siphons = [Q for Q in all_nonempty_subsets(places) if siphon(w, Q)]
        min_traps = minimal_sets(traps)
        min_siphons = minimal_sets(siphons)
        trap_set = {frozenset(q) for q in traps}
        siphon_set = {frozenset(q) for q in siphons}

        check({frozenset(q) for q in st["traps"]} == trap_set,
              f"{name}: traps mismatch")
        check({frozenset(q) for q in st["siphons"]} == siphon_set,
              f"{name}: siphons mismatch")
        check({frozenset(q) for q in st["minimal_traps"]} == set(min_traps),
              f"{name}: minimal traps mismatch")
        check({frozenset(q) for q in st["minimal_siphons"]} == set(min_siphons),
              f"{name}: minimal siphons mismatch")
        marked_traps = {frozenset(q) for q in traps if marked(w, q)}
        marked_min_traps = {frozenset(q) for q in min_traps if marked(w, q)}
        check({frozenset(q) for q in st["marked_traps"]} == marked_traps,
              f"{name}: marked traps mismatch")
        check({frozenset(q) for q in st["marked_minimal_traps"]} == marked_min_traps,
              f"{name}: marked minimal traps mismatch")
        initial_empty = {frozenset(q) for q in siphons if not marked(w, q)}
        check({frozenset(q) for q in st["initial_empty_siphons"]} == initial_empty,
              f"{name}: initial empty siphons mismatch")
        max_traps = {frozenset(q) for q in traps
                     if not any(frozenset(q) < frozenset(t) for t in traps)}
        check({frozenset(q) for q in st["maximal_traps"]} == max_traps,
              f"{name}: maximal traps mismatch")

        # exact structural theorems
        check(st["structural_checks"]["traps_union_closed"] == all(
            (frozenset(a) | frozenset(b)) in trap_set for a in traps for b in traps),
            f"{name}: traps_union_closed mismatch")
        check(st["structural_checks"]["siphons_union_closed"] == all(
            (frozenset(a) | frozenset(b)) in siphon_set for a in siphons for b in siphons),
            f"{name}: siphons_union_closed mismatch")

        unique_max_ok = True
        for D in siphons:
            contained = [frozenset(T) for T in traps if set(T) <= set(D)]
            if not contained:
                continue
            union = frozenset().union(*contained)
            if union not in trap_set or not all(c <= union for c in contained):
                unique_max_ok = False
        check(st["structural_checks"]["every_siphon_contains_unique_maximal_trap"] == unique_max_ok,
              f"{name}: unique maximal trap property mismatch")

        # P-invariant supports via independent extreme-ray enumeration
        exp_supports, rays = extreme_ray_supports(w)
        got_supports = [frozenset(rec2["support"]) for rec2 in st["p_invariant_supports"]]
        check(set(got_supports) == set(exp_supports),
              f"{name}: P-invariant supports mismatch: got {got_supports}, expected {exp_supports}")
        check(len(got_supports) == len(set(got_supports)),
              f"{name}: duplicate P-invariant supports")
        min_exp = minimal_sets(exp_supports) if exp_supports else []
        check({frozenset(q) for q in st["minimal_p_invariant_supports"]} == set(min_exp),
              f"{name}: minimal P-invariant supports mismatch")

        # every P-invariant support trap+siphon; witnesses exact
        pinv_ok = True
        for rec2 in st["p_invariant_supports"]:
            Q = frozenset(rec2["support"])
            if Q not in trap_set or Q not in siphon_set:
                pinv_ok = False
            wit_y = {p: Fraction(v) for p, v in rec2["weights"].items()}
            for e in w["event_names"]:
                inp, out = w["events"][e]
                val = sum(
                    wit_y.get(p, Fraction(0)) * Fraction(out.get(p, 0) - inp.get(p, 0))
                    for p in places
                )
                if val != 0:
                    pinv_ok = False
            if any(v <= 0 for v in wit_y.values()):
                pinv_ok = False
            if set(wit_y) != set(Q):
                pinv_ok = False
        check(st["structural_checks"]["pinvariant_support_is_trap_and_siphon"] == pinv_ok,
              f"{name}: P-invariant trap/siphon check mismatch")
        check(pinv_ok, f"{name}: P-invariant witness or support theorem failed")

        both = [q for q in traps if frozenset(q) in siphon_set]
        exp_both_not_pinv = sorted(
            [sorted(q) for q in both if frozenset(q) not in set(exp_supports)],
            key=lambda x: (len(x), x),
        )
        check(sorted([sorted(q) for q in st["structural_checks"]["trap_and_siphon_but_not_pinv_support"]],
                     key=lambda x: (len(x), x)) == exp_both_not_pinv,
              f"{name}: trap+siphon-not-P-invariant list mismatch")

        # product-closed subsets
        exp_pc = sorted(
            [(list(q), product_closed(w, q)) for q in all_nonempty_subsets(places)],
            key=lambda x: (len(x[0]), x[0]),
        )
        got_pc = sorted(
            [(r["support"], r["product_closed"]) for r in st["product_closed_subsets"]],
            key=lambda x: (len(x[0]), x[0]),
        )
        check(got_pc == exp_pc, f"{name}: product_closed_subsets mismatch")

        # reachability
        rr = rec["reachability"]
        if rec["events"] and not rr["status"] == "not_enumerated":
            pass
        if rr["status"] == "not_enumerated":
            check(name in ("W_add_preserves", "W_common_no_pinv"),
                  f"{name}: unexpected not_enumerated status")
        else:
            exp_reach = reach(w)
            check(rr["status"] == ("truncated" if exp_reach["truncated"] else "complete"),
                  f"{name}: reachability status mismatch")
            check(rr["num_states"] == len(exp_reach["states"]),
                  f"{name}: reachable state count mismatch")
            got_states = {canon_dict(d) for d in rr["states"]}
            exp_states = {canon_dict(dict_positive(w, m)) for m in exp_reach["states"]}
            check(got_states == exp_states, f"{name}: reachable states mismatch")
            got_edges = {
                (canon_dict(rr["states"][ed["from"]]), ed["event"], canon_dict(rr["states"][ed["to"]]))
                for ed in rr["edges"]
            }
            exp_edges = {
                (canon_dict(dict_positive(w, u)), e, canon_dict(dict_positive(w, v)))
                for (u, e, v) in exp_reach["edges"]
            }
            check(got_edges == exp_edges, f"{name}: reachability edges mismatch")
            got_term = {
                frozenset(canon_dict(rr["states"][i]) for i in comp)
                for comp in rr["terminal_sccs"]
            }
            exp_term = {
                frozenset(canon_dict(dict_positive(w, m)) for m in comp)
                for comp in exp_reach["terminal"]
            }
            check(got_term == exp_term, f"{name}: terminal SCCs mismatch")
            # reachability_extinction fields
            rex = rec.get("reachability_extinction")
            check(rex is not None, f"{name}: missing reachability_extinction")
            if rex is not None:
                reached_empty = {
                    frozenset(q) for q in siphons
                    if any(not marked(w, q, m) for m in exp_reach["states"])
                }
                emptied_init = {
                    frozenset(q) for q in siphons
                    if marked(w, q) and any(not marked(w, q, m) for m in exp_reach["states"])
                }
                newly_marked = {
                    frozenset(q) for q in traps
                    if not marked(w, q) and any(marked(w, q, m) for m in exp_reach["states"])
                }
                check({frozenset(q) for q in rex["reachable_empty_siphons"]} == reached_empty,
                      f"{name}: reachable_empty_siphons mismatch")
                check({frozenset(q) for q in rex["initially_marked_siphons_that_emptied"]} == emptied_init,
                      f"{name}: emptied initial siphons mismatch")
                check({frozenset(q) for q in rex["initially_unmarked_traps_that_became_marked"]} == newly_marked,
                      f"{name}: newly marked traps mismatch")
        if rr["status"] == "not_enumerated":
            check(rec["reachability_extinction"] == {"status": "not_computed_unbounded"},
                  f"{name}: unbounded reachability_extinction marker mismatch")

    # 3. State-equation gap
    sg = DATA_OBJ["state_equation_gap"]
    w = worlds["W_state_gap"]
    x = sg["firing_vector"]
    target_t = to_tuple(w, sg["target"])
    computed = []
    for i, p in enumerate(w["places"]):
        val = w["m0"][i]
        for e in w["event_names"]:
            inp, out = w["events"][e]
            val += (out.get(p, 0) - inp.get(p, 0)) * int(x.get(e, 0))
        computed.append(val)
    check(tuple(computed) == target_t, "state_equation_gap: computed target mismatch")
    check(all(int(v) >= 0 for v in x.values()), "state_equation_gap: negative firing count")
    check(sg["satisfies_state_equation"] is True, "state_equation_gap: flag false")
    er = reach(w)
    check(target_t not in set(er["states"]), "state_equation_gap: target unexpectedly reachable")
    check(sg["target_reachable"] is False, "state_equation_gap: target_reachable flag mismatch")
    check({canon_dict(d) for d in sg["reachable_states"]} ==
          {canon_dict(dict_positive(w, m)) for m in er["states"]},
          "state_equation_gap: reachable_states mismatch")

    # 4. Latent persistence
    lp = DATA_OBJ["latent_persistence"]
    w = worlds["W_latent"]
    er = reach(w)
    check(lp["place_p_marked_in_all_reachable"] == all(m[w["index"]["p"]] > 0 for m in er["states"]),
          "latent: p persistence mismatch")
    check(lp["singleton_p_is_trap"] == trap(w, ("p",)),
          "latent: singleton p trap flag mismatch")
    check({frozenset(q) for q in lp["minimal_traps"]} == set(minimal_sets(
        [q for q in all_nonempty_subsets(w["places"]) if trap(w, q)])),
        "latent: minimal traps mismatch")
    check(lp["marked_minimal_traps"] == [], "latent: expected no marked minimal trap")

    # 5. Closure vs trap independence records
    for key, expected in DATA_OBJ["closure_vs_trap"].items():
        w = worlds[expected["world"]]
        Q = expected["support"]
        if "product_closed" in expected:
            check(expected["product_closed"] == product_closed(w, Q),
                  f"closure_vs_trap/{key}: product_closed mismatch")
        check(expected["trap"] == trap(w, Q), f"closure_vs_trap/{key}: trap mismatch")
        if "siphon" in expected:
            check(expected["siphon"] == siphon(w, Q), f"closure_vs_trap/{key}: siphon mismatch")
        check(expected["marked_initial"] == marked(w, Q),
              f"closure_vs_trap/{key}: marked mismatch")

    # 6. Extension checks
    ext = DATA_OBJ["extension_checks_from_W_osc"]
    w = worlds["W_osc"]
    Q = set(ext["support"])
    base_trap = trap(w, Q)
    base_siphon = siphon(w, Q)
    base_product = product_closed(w, Q)
    check(ext["baseline"]["trap"] == base_trap, "extension: baseline trap mismatch")
    check(ext["baseline"]["siphon"] == base_siphon, "extension: baseline siphon mismatch")
    check(ext["baseline"]["product_closed"] == base_product, "extension: baseline product mismatch")
    for key, ev in ext["added_events"].items():
        inp = ev["event_inputs"]
        out = ev["event_outputs"]
        consumes = bool(set(inp) & Q)
        produces = bool(set(out) & Q)
        tr_after = base_trap and (not consumes or produces)
        si_after = base_siphon and (not produces or consumes)
        pc_after = base_product and (not (set(inp) <= Q) or set(out) <= Q)
        check(ev["consumes_Q"] == consumes, f"extension/{key}: consumes_Q mismatch")
        check(ev["produces_into_Q"] == produces, f"extension/{key}: produces_into_Q mismatch")
        check(ev["trap_after"] == tr_after, f"extension/{key}: trap_after mismatch")
        check(ev["siphon_after"] == si_after, f"extension/{key}: siphon_after mismatch")
        check(ev["product_closed_after"] == pc_after, f"extension/{key}: product_after mismatch")

    # 7. Cycle profiles
    for key, rec in DATA_OBJ["cycle_profiles"].items():
        wname = key.split("_")[0] + "_" + key.split("_")[1] if key.startswith("W_") else None
        # keys: W_osc_cycle, W_noise_cycle, W_noise_fair_cycle, W_fair_..., W_generate_...
        matched = next((wn for wn in worlds if key.startswith(wn + "_")), None)
        check(matched is not None, f"cycle_profile {key}: no matching world")
        if matched is None:
            continue
        w = worlds[matched]
        exp = cycle_profile(w, rec)
        for field in ("legal",):
            check(rec.get(field) == exp.get(field), f"cycle/{key}: {field} mismatch")
        if rec.get("legal") and exp.get("legal"):
            for field in ("periodic", "fired_events", "enabled_union", "enabled_always",
                          "weak_fair", "strong_fair", "marking_changes", "nondegenerate"):
                if field in exp:
                    check(rec.get(field) == exp[field], f"cycle/{key}: {field} mismatch")

    # 8. Fairness forcing checks
    for key, recout in DATA_OBJ["fairness_forcing_checks"].items():
        wname = next((wn for wn in worlds if key.startswith(wn + "_")), None)
        check(wname is not None, f"fairness forcing {key}: no world")
        if wname is None:
            continue
        w = worlds[wname]
        for target_event, rec in recout.items():
            reach_avoid = reachable_avoiding(w, target_event)
            # edges among avoiding states
            edges = []
            for u in reach_avoid:
                for e, v in succ(w, u):
                    if e == target_event:
                        continue
                    if v in reach_avoid:
                        edges.append((u, e, v))
            cycles = simple_cycles(reach_avoid, edges)
            exp_cycles = {
                tuple(canon_dict(dict_positive(w, m)) for m in cyc)
                for cyc in cycles
            }
            got_cycles_states = set()
            for cyc in rec["avoiding_simple_cycles"]:
                got_cycles_states.add(tuple(canon_dict(d) for d in cyc["cycle_states"]))
            check(got_cycles_states == exp_cycles,
                  f"fairness/{key}/{target_event}: cycle sets mismatch got {got_cycles_states} exp {exp_cycles}")
            check({canon_dict(d) for d in rec["states_reachable_without_target"]} ==
                  {canon_dict(dict_positive(w, m)) for m in reach_avoid},
                  f"fairness/{key}/{target_event}: reachable-without-target mismatch")
            exp_all = all(any(enabled(w, m, target_event) for m in cyc) for cyc in cycles) if cycles else None
            check(rec["all_avoiding_cycles_enable_target_somewhere"] == exp_all,
                  f"fairness/{key}/{target_event}: forcing boolean mismatch")

    # 9. Generativity
    gg = DATA_OBJ["generativity_W_generate"]
    w = worlds["W_generate"]
    word = gg["generative_word"]
    m = w["m0"]
    for e in word:
        check(enabled(w, m, e), f"generativity: word event {e} disabled")
        m = fire(w, m, e)
    check(dict_positive(w, m) == gg["state_after_word"], "generativity: state after word mismatch")
    Q = set(gg["Q"])
    Q2 = set(gg["Q2"])
    check(not marked(w, Q2), "generativity: Q2 should be unmarked initially")
    check(marked(w, Q2, m), "generativity: Q2 should be marked after word")
    check(marked(w, Q, m), "generativity: Q should remain marked after word")
    er = reach(w)
    check(gg["reachable_state_count"] == len(er["states"]), "generativity: reachable count mismatch")
    check(gg["terminal_scc_state_count"] == len(er["terminal"][0]) if er["terminal"] else 0,
          "generativity: terminal SCC count mismatch")
    # ablated initial marking: set Q places to zero
    m0_abl = list(w["m0"])
    for q in Q:
        m0_abl[w["index"][q]] = 0
    # build a local copy with m0 ablated and recompute
    w2 = dict(w)
    w2["m0"] = tuple(m0_abl)
    er2 = reach(w2)
    check(gg["ablated_reachable_state_count"] == len(er2["states"]),
          "generativity: ablated reach count mismatch")
    exp_abl_q2 = any(marked(w, Q2, m) for m in er2["states"])
    check(gg["Q2_reachable_without_Q_initial_tokens"] == exp_abl_q2,
          "generativity: ablation Q2 reachability mismatch")
    # minimal traps and initially marked minimal traps
    traps = [q for q in all_nonempty_subsets(w["places"]) if trap(w, q)]
    check({frozenset(q) for q in gg["minimal_traps"]} == set(minimal_sets(traps)),
          "generativity: minimal traps mismatch")
    check({frozenset(q) for q in gg["marked_minimal_traps_initial"]} ==
          {frozenset(q) for q in minimal_sets(traps) if marked(w, q)},
          "generativity: initial marked minimal traps mismatch")

    # 10. Directed accessibility
    for key, rec in DATA_OBJ["directed_accessibility"].items():
        w = worlds[rec["world"]]
        exp = shortest_distance(w, rec["start"], rec["target"])
        check(rec["shortest_distance"] == exp,
              f"accessibility/{key}: got {rec['shortest_distance']} expected {exp}")

    # 11. Minimal single-token enumeration (independent implementation)
    total = 0
    active = []
    for n in (1, 2):
        places = tuple(chr(ord("a") + i) for i in range(n))
        ev_types = [(p, q) for p in places for q in places]
        for k in (0, 1, 2):
            for evs in combinations(ev_types, k):
                for m0 in places:
                    total += 1
                    # marking-changing cycle reachable from m0 in the one-token graph
                    adj = {p: set() for p in places}
                    for p, q in evs:
                        adj[p].add(q)
                    reach_set = {m0}
                    stack = [m0]
                    while stack:
                        x = stack.pop()
                        for y in adj[x]:
                            if y not in reach_set:
                                reach_set.add(y)
                                stack.append(y)
                    # a reachable marking-changing cycle exists iff some reachable
                    # nontrivial SCC or cycle uses an edge p != q
                    # Brute enumerate simple cycles over reach_set.
                    found = False

                    def dfs(start, cur, path, seen):
                        nonlocal found
                        if found:
                            return
                        for nb in adj[cur]:
                            if nb == start:
                                if any(path[i] != path[(i + 1) % len(path)] for i in range(len(path))):
                                    found = True
                                    return
                            elif nb not in seen:
                                dfs(start, nb, path + [nb], seen | {nb})

                    for s in reach_set:
                        dfs(s, s, [s], {s})
                        if found:
                            break
                    if found:
                        active.append((n, tuple(sorted(evs)), m0))
    me = DATA_OBJ["minimal_single_token_enumeration"]
    check(me["total_worlds"] == total, f"minenum: total {me['total_worlds']} != {total}")
    exp_active = [(a["places"], tuple(sorted(tuple(x) for x in a["events"])), a["m0"])
                  for a in me["active_marking_changing_worlds"]]
    got_active = [(list(pl), tuple(sorted(evs)), m0) for (n, evs, m0) in active
                  for pl in [tuple(chr(ord("a") + i) for i in range(n))]]
    check(len(exp_active) == len(got_active), "minenum: active count mismatch")
    check(sorted(exp_active) == sorted(got_active), "minenum: active set mismatch")

    # summary
    if ERRORS:
        print(f"FAIL: {len(ERRORS)} errors across {CHECKS} checks")
        for err in ERRORS[:50]:
            print(" -", err)
        sys.exit(1)
    print(f"ALL CHECKS PASSED: {CHECKS} exact checks across {len(worlds)} worlds")


if __name__ == "__main__":
    main()
