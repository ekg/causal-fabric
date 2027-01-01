#!/usr/bin/env python3
"""Independent recomputation of the Round-2 G4 certificate.

Does not import g4_core.  Recomputes code properties from raw tuples, behavior
equivalence/residual indices from serialized transition tables, graph distances,
and lower-bound arithmetic.
"""
from __future__ import annotations

import json
from collections import deque
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def hamming(x, y):
    return sum(a != b for a, b in zip(x, y))


def min_distance(C):
    C = sorted(set(C))
    return min((hamming(x, y) for x, y in combinations(C, 2)), default=0)


def difference_supports(C):
    out = set()
    for x, y in combinations(sorted(set(C)), 2):
        m = 0
        for i, (a, b) in enumerate(zip(x, y)):
            if a != b:
                m |= 1 << i
        out.add(m)
    return out


def decodable(C, n):
    ds = difference_supports(C)
    return [E for E in range(1 << n) if all((D & E) != D for D in ds)]


def survival_half(C, n):
    dec = decodable(C, n)
    return Fraction(len(dec), 1 << n)


def tolerance(C, n):
    ds = difference_supports(C)
    return n if not ds else min(bin(D).count("1") for D in ds) - 1


def components(C, k):
    V = sorted(set(C))
    parent = list(range(len(V)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for i in range(len(V)):
        for j in range(i + 1, len(V)):
            d = hamming(V[i], V[j])
            if 1 <= d <= k:
                a, b = find(i), find(j)
                if a != b:
                    parent[b] = a
    return len({find(i) for i in range(len(V))})


def rank_q(M):
    A = [[Fraction(x) for x in row] for row in M]
    if not A:
        return 0
    m, n = len(A), len(A[0])
    r = 0
    for c in range(n):
        piv = next((i for i in range(r, m) if A[i][c] != 0), None)
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        inv = A[r][c]
        A[r] = [x / inv for x in A[r]]
        for i in range(m):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
        if r == m:
            break
    return r


def flat_rank(C, n, S):
    C = sorted(set(C))
    S = tuple(sorted(S))
    Sc = tuple(i for i in range(n) if i not in S)
    rows = sorted({tuple(c[i] for i in S) for c in C})
    cols = sorted({tuple(c[i] for i in Sc) for c in C})
    ri = {a: i for i, a in enumerate(rows)}
    ci = {b: j for j, b in enumerate(cols)}
    M = [[0] * len(cols) for _ in rows]
    for c in C:
        M[ri[tuple(c[i] for i in S)]][ci[tuple(c[i] for i in Sc)]] = 1
    return rank_q(M)


def cut_ranks(C, n):
    out = {}
    for r in range(1, n):
        for S in combinations(range(n), r):
            Sc = tuple(i for i in range(n) if i not in S)
            if S < Sc:
                out["".join(map(str, S)) + "|" + "".join(map(str, Sc))] = flat_rank(C, n, S)
    return out


def box_size(C):
    C = list(C)
    if not C:
        return 0
    total = 1
    for i in range(len(C[0])):
        total *= len({t[i] for t in C})
    return total


def binary_masks_from_sources(vals, full, m):
    out = {0, full}
    for v in vals:
        out.update({v, full ^ v})
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            u, v = vals[i], vals[j]
            for f in range(16):
                r = 0
                for idx in range(m):
                    a = (u >> idx) & 1
                    b = (v >> idx) & 1
                    if (f >> (a | (b << 1))) & 1:
                        r |= 1 << idx
                out.add(r)
    return out


def repair_general(C, n, erased, max_events=4):
    C = sorted(set(C))
    m = len(C)
    masks = []
    for j in range(n):
        mask = 0
        for idx, c in enumerate(C):
            if c[j]:
                mask |= 1 << idx
        masks.append(mask)
    full = (1 << m) - 1
    target = masks[erased]
    init = tuple(-1 if j == erased else masks[j] for j in range(n))
    q = deque([(init, 0)])
    seen = {init}
    while q:
        st, d = q.popleft()
        if d >= max_events:
            continue
        defined = [j for j, v in enumerate(st) if v != -1]
        opts = [()]
        opts += [(st[j],) for j in defined]
        opts += [(st[defined[a]], st[defined[b]])
                 for a in range(len(defined)) for b in range(a + 1, len(defined))]
        possible = set()
        for vals in opts:
            possible |= binary_masks_from_sources(vals, full, m)
        for w in range(n):
            for mask in possible:
                if st[w] == mask:
                    continue
                ns = list(st)
                ns[w] = mask
                nst = tuple(ns)
                if nst[erased] == target:
                    return d + 1
                if nst not in seen:
                    seen.add(nst)
                    q.append((nst, d + 1))
    return None


def repair_linear(C, n, erased, max_events=4):
    C = sorted(set(C))
    surv = [j for j in range(n) if j != erased]
    pos = {j: k for k, j in enumerate(surv)}
    targets = set()
    for form in range(1 << len(surv)):
        ok = True
        for c in C:
            v = 0
            for j in surv:
                if (form >> pos[j]) & 1:
                    v ^= c[j]
            if v != c[erased]:
                ok = False
                break
        if ok:
            targets.add(form)
    init = tuple(-1 if j == erased else (1 << pos[j]) for j in range(n))
    if init[erased] in targets:
        return 0
    q = deque([(init, 0)])
    seen = {init}
    while q:
        st, d = q.popleft()
        if d >= max_events:
            continue
        defined = [j for j, v in enumerate(st) if v != -1]
        cand = {st[j] for j in defined}
        cand |= {st[defined[a]] ^ st[defined[b]]
                 for a in range(len(defined)) for b in range(a, len(defined))}
        for w in range(n):
            for val in cand:
                if st[w] == val:
                    continue
                ns = list(st)
                ns[w] = val
                nst = tuple(ns)
                if nst[erased] in targets:
                    return d + 1
                if nst not in seen:
                    seen.add(nst)
                    q.append((nst, d + 1))
    return None


def residual_index_table(tab):
    states = tab["states"]
    trans = tab["transitions"]
    actions = tab["actions"]
    obs = [tuple(o) for o in tab["observations"]]
    n = len(states)
    groups = {}
    for i in range(n):
        groups.setdefault(obs[i], []).append(i)
    blocks = [sorted(v) for v in groups.values()]
    block = {s: i for i, b in enumerate(blocks) for s in b}
    while True:
        sigs = {}
        for i in range(n):
            succ = tuple(None if trans[i][a] is None else block[trans[i][a]]
                         for a in actions)
            sigs.setdefault((obs[i], succ), []).append(i)
        new_blocks = [sorted(v) for v in sigs.values()]
        if len(new_blocks) == len(blocks):
            return len(new_blocks)
        blocks = new_blocks
        block = {s: j for j, b in enumerate(blocks) for s in b}


def table_bisim(t1, t2):
    o1 = [tuple(o) for o in t1["observations"]]
    o2 = [tuple(o) for o in t2["observations"]]
    acts = sorted(set(t1["actions"]) | set(t2["actions"]))
    a1, a2 = set(t1["actions"]), set(t2["actions"])
    q = deque([(t1["initial_index"], t2["initial_index"])])
    seen = {(t1["initial_index"], t2["initial_index"])}
    while q:
        x, y = q.popleft()
        if o1[x] != o2[y]:
            return False, len(seen)
        for a in acts:
            nx = t1["transitions"][x].get(a) if a in a1 else None
            ny = t2["transitions"][y].get(a) if a in a2 else None
            if (nx is None) != (ny is None):
                return False, len(seen)
            if nx is not None and (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append((nx, ny))
    return True, len(seen)


def bfs_dist(n, edges, src):
    adj = {i: [] for i in range(n)}
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    dist = [-1] * n
    dist[src] = 0
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def ceil_div(a, b):
    return -(-a // b)


def main():
    res = json.loads((HERE / "data" / "g4_results.json").read_text())
    checks = 0

    # --- code witnesses ---
    codes = res["code_witnesses"]
    for name, rec in codes.items():
        C = [tuple(t) for t in rec["tuples"]]
        n = rec["n"]
        assert rec["size"] == len(C), (name, "size")
        assert rec["min_distance"] == min_distance(C), (name, "distance")
        assert rec["erasure_tolerance"] == tolerance(C, n), (name, "tolerance")
        s = survival_half(C, n)
        assert rec["survival_p_half"] == {"numerator": s.numerator, "denominator": s.denominator}, name
        assert rec["known_single_site_capacity"] == components(C, 1), (name, "known cap")
        assert rec["unknown_single_site_overwrite_capacity"] == components(C, 2), (name, "unknown cap")
        assert rec["projection_loss"] == box_size(C) - len(C), (name, "L1")
        assert rec["all_cut_ranks"] == cut_ranks(C, n), (name, "cuts")
        assert rec["mps_bond_profile"] == [flat_rank(C, n, tuple(range(m))) for m in range(1, n)]
        assert rec["repair_events_general_r2"] == [repair_general(C, n, i) for i in range(n)], (name, "gen")
        assert rec["repair_events_linear_r2"] == [repair_linear(C, n, i) for i in range(n)], (name, "lin")
        checks += 10

    # --- relay family from serialized tables ---
    rel = res["relay_family"]
    rr = rel["records"]
    assert [r["k"] for r in rr] == [0, 1, 2, 3, 4]
    for r in rr:
        td, tr = r["direct_transition_system"], r["relay_transition_system"]
        td2 = td; tr2 = tr
        eq, size = table_bisim(td, tr)
        assert eq and r["equivalent_all_words"] and size == r["relation_size"], (r["k"], "relay bisim")
        assert residual_index_table(td) == r["direct_residual_index"] == 4
        assert residual_index_table(tr) == r["relay_residual_index"] == 4
        assert len(td["states"]) == r["direct_n_reachable"] == 4
        assert len(tr["states"]) == r["relay_n_reachable"] == (4 if r["k"] == 0 else 6)
        assert r["direct_pulse_cost"] == 1 and r["relay_pulse_cost"] == r["k"] + 1
        assert r["min_enabled_one_step_cost_direct"] == 1
        assert r["min_enabled_one_step_cost_relay"] == 1
        assert len(td["states"]) == 4
        checks += 7
    assert rel["summary"]["pulse_cost_sequence"] == [1, 2, 3, 4, 5]
    assert rel["summary"]["equivalent_all_k"] is True
    assert rel["summary"]["residual_index_constant"] == [4]
    assert rel["summary"]["relay_reachable_sequence"] == [4, 6, 6, 6, 6]
    checks += 4

    # --- padding and relabel ---
    pad = res["hidden_padding"]
    eq, size = table_bisim(pad["inert_transition_system"], pad["toggled_transition_system"])
    assert eq and pad["equivalent_all_words"] and size == pad["relation_size"]
    assert len(pad["inert_transition_system"]["states"]) == pad["inert_reachable_states"] == 4
    assert len(pad["toggled_transition_system"]["states"]) == pad["toggled_reachable_states"] == 8
    assert residual_index_table(pad["inert_transition_system"]) == 4
    assert residual_index_table(pad["toggled_transition_system"]) == 4
    assert pad["pulse_cost_inert"] == pad["pulse_cost_toggled"] == 1
    relab = res["relabel_invariance"]
    assert relab["equivalent_all_words"] and relab["original_residual_index"] == relab["relabeled_residual_index"] == 4
    assert relab["original_pulse_cost"] == relab["relabeled_pulse_cost"] == 1
    checks += 9

    # --- structural lower bounds ---
    slb = res["structural_lower_bounds"]
    for rec in slb["one_site_write_activation"]["records"]:
        k = rec["k"]
        assert rec["constructed_events"] == rec["lower_bound"] == k and rec["tight"]
        assert rec["initial_observation"] == [0] * k
        assert rec["final_observation"] == [1] * k
        checks += 3
    for rec in slb["dependency_fan_in"]["records"]:
        d, r = rec["d"], rec["r"]
        lb = ceil_div(d - 1, r - 1)
        assert rec["lower_bound"] == lb
        # recompute chunk count independently
        chunks = 1 if d <= r else 1 + ceil_div(d - r, r - 1)
        assert rec["constructed_events"] == chunks == lb and rec["tight"]
        assert rec["all_inputs_verified"] and rec["n_inputs_checked"] == 2 ** d
        checks += 4
    loc = slb["locality_radius"]
    for rec in loc["records"]:
        n = 4
        edges = [tuple(e) for e in rec["edges"]]
        dist = bfs_dist(n, edges, rec["source"])[rec["target"]]
        assert dist == rec["distance"]
        lb = ceil_div(dist, rec["q_hop"])
        assert rec["lower_bound"] == lb and rec["constructed_send_cost"] == lb and rec["tight"]
        deg = [0] * n
        for u, v in edges:
            deg[u] += 1
            deg[v] += 1
        diam = max(max(bfs_dist(n, edges, s)) for s in range(n))
        assert rec["topology"]["diameter"] == diam
        assert rec["topology"]["max_degree"] == max(deg)
        assert rec["topology"]["degree_sequence"] == sorted(deg, reverse=True)
        # validate table residual index is positive and table is consistent
        assert residual_index_table(rec["transition_system"]) >= 1
        checks += 5
    for k, v in loc["behavior_equivalences"].items():
        # independently check pairs of serialized tables by name
        names = k.split("__vs__")
        t1 = next(r["transition_system"] for r in loc["records"] if r["name"] == names[0])
        t2 = next(r["transition_system"] for r in loc["records"] if r["name"] == names[1])
        eq, size = table_bisim(t1, t2)
        assert eq and v["equivalent"] and size == v["relation_size"], k
        checks += 1
    tb = slb["locality_radius"]["topology_boundary"]
    assert tb["same_graph_different_endpoints"]["diameter"] == 2
    assert tb["same_graph_different_endpoints"]["max_degree"] == 3
    assert tb["same_graph_different_endpoints"]["hub_to_leaf_send_cost"] == 1
    assert tb["same_graph_different_endpoints"]["leaf_to_leaf_send_cost"] == 2
    checks += 4

    # --- proxy refutations ---
    def profile(name):
        c = codes[name]
        return {
            "size": c["size"],
            "tol": c["erasure_tolerance"],
            "surv": Fraction(c["survival_p_half"]["numerator"], c["survival_p_half"]["denominator"]),
            "known": c["known_single_site_capacity"],
            "unknown": c["unknown_single_site_overwrite_capacity"],
            "gen": tuple(c["repair_events_general_r2"]),
            "lin": tuple(c["repair_events_linear_r2"]),
            "ranks": tuple(sorted(c["all_cut_ranks"].items())),
            "mps": tuple(c["mps_bond_profile"]),
            "n": c["n"],
        }
    R4, P4, A2, B4, C3 = (profile(x) for x in
                          ["R4_repetition", "P4_even_parity", "A2", "B4", "C3"])
    # R1
    assert R4["gen"] == A2["gen"] == B4["gen"] == (1, 1, 1, 1)
    assert len({(x["tol"], x["surv"], x["known"], x["unknown"]) for x in (R4, A2, B4)}) == 3
    # R2 ordering reversal
    assert R4["gen"] != P4["gen"]
    assert R4["tol"] > P4["tol"] and R4["surv"] > P4["surv"] and R4["unknown"] > P4["unknown"]
    assert P4["known"] > R4["known"]
    # R3 support size same
    assert A2["size"] == R4["size"] == 2 and A2["n"] == R4["n"] == 4
    assert A2["known"] == R4["known"] == 2 and A2["gen"] == R4["gen"]
    assert (A2["tol"], A2["surv"], A2["unknown"]) != (R4["tol"], R4["surv"], R4["unknown"])
    # R4 alphabet sum same
    assert all(codes[x]["alphabet_sum"] == 8 for x in codes)
    assert len({(profile(x)["gen"], profile(x)["tol"], profile(x)["surv"],
                 profile(x)["known"], profile(x)["unknown"]) for x in codes}) > 1
    # R5 tensor ranks same
    assert R4["ranks"] == P4["ranks"] and R4["mps"] == P4["mps"]
    assert R4["gen"] != P4["gen"]
    # R6 rule vocabulary
    assert C3["gen"] == (1, 1, 1, 1) and C3["lin"] == (2, 2, 2, 2)
    assert B4["gen"] == (1, 1, 1, 1) and B4["lin"] == (1, 1, 1, 1)
    # R7/R8/R10 relay
    assert len(set(rel["summary"]["pulse_cost_sequence"])) == 5
    assert all(r["direct_pulse_cost"] == 1 for r in rr)
    assert all(r["n_sites"] == r["k"] + 2 for r in rr)
    # R9 topology
    star_ll = next(r for r in loc["records"] if r["name"] == "star_leaf_leaf")
    star_hl = next(r for r in loc["records"] if r["name"] == "star_hub_leaf")
    assert star_ll["topology"] == star_hl["topology"]
    assert star_ll["constructed_send_cost"] == 2 and star_hl["constructed_send_cost"] == 1
    assert next(r for r in loc["records"] if r["name"] == "path4")["constructed_send_cost"] == 3
    assert next(r for r in loc["records"] if r["name"] == "complete4")["constructed_send_cost"] == 1
    checks += 14

    print(f"independent recomputation PASS ({checks} grouped checks, 0 mismatches)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
