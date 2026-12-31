#!/usr/bin/env python3
"""Independent stdlib-only verifier for the Lane-E cumulative study.

Does NOT import project modules.  Re-implements the operational event rules,
exact BFS, random-schedule probability propagation, dependency orbits, open
family rows, retention ablation, placement variation and the Mealy control from
scratch, then compares against data/results.json and manifest hashes.
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, defaultdict, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
RAW = 0


def nb(i, n):
    return [j for j in (i - 1, i + 1) if 0 <= j < n]


def events(x, n, K, mode):
    out = []
    x = list(x)
    if mode in ("cumulative", "cumulative_copy", "replication", "retention_ablation"):
        for i in range(n):
            if x[i] == RAW:
                y = x.copy(); y[i] = 1
                out.append((tuple(y), "seed", i, 1, None))
    if mode == "differentiation":
        for i in range(n):
            if x[i] == RAW:
                for t in range(1, K + 1):
                    y = x.copy(); y[i] = t
                    out.append((tuple(y), "seed_type", i, t, None))
    if mode in ("cumulative_copy", "replication"):
        for i in range(n):
            if x[i] == RAW:
                for j in nb(i, n):
                    t = x[j]
                    if t > 0:
                        y = x.copy(); y[i] = t
                        out.append((tuple(y), "copy", i, t, j))
    if mode in ("cumulative", "cumulative_copy"):
        for i in range(n):
            if x[i] == RAW:
                for j in nb(i, n):
                    t = x[j]
                    if 1 <= t < K:
                        y = x.copy(); y[i] = t + 1
                        out.append((tuple(y), "lift", i, t + 1, j))
    if mode == "retention_ablation":
        for i in range(n):
            if x[i] == RAW:
                for j in nb(i, n):
                    t = x[j]
                    if 1 <= t < K:
                        y = x.copy(); y[i] = t + 1; y[j] = RAW
                        out.append((tuple(y), "burn_lift", i, t + 1, j))
    return out


def bfs(start, n, K, mode):
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for ev in events(u, n, K, mode):
            v = ev[0]
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def s0(n):
    return (RAW,) * n


def chain(d, n):
    return tuple(range(1, d + 1)) + (RAW,) * (n - d)


def copies(k, n):
    return (1,) * k + (RAW,) * (n - k)


def present(s):
    return {v for v in s if v != RAW}


def effect(s, n, K, mode):
    return {ev[3] for ev in events(s, n, K, mode) if ev[3] != RAW}


def prim(n, K, mode):
    return {ev[3] for ev in events(s0(n), n, K, mode) if ev[3] != RAW}


def novel(s, n, K, mode):
    return effect(s, n, K, mode) - present(s) - prim(n, K, mode)


def shortest_type(start, t, n, K, mode):
    dist = bfs(start, n, K, mode)
    return min((d for s, d in dist.items() if t in s), default=None)


def simultaneous(types, n, K, mode):
    wanted = set(types)
    dist = bfs(s0(n), n, K, mode)
    return min((d for s, d in dist.items() if wanted <= present(s)), default=None)


def recovery_exact_costs(state, n, K, mode):
    rows = []
    for i, v in enumerate(state):
        if v == RAW:
            continue
        dis = list(state); dis[i] = RAW
        dist = bfs(tuple(dis), n, K, mode)
        rows.append(dist.get(state))
    return rows


def placement_variation(n, K, mode):
    dist = bfs(s0(n), n, K, mode)
    groups = defaultdict(set)
    for s in dist:
        ms = tuple(sorted(v for v in s if v != RAW))
        groups[ms].add(tuple(sorted(effect(s, n, K, mode))))
    return sum(1 for effs in groups.values() if len(effs) > 1)


def random_schedule(n, K, mode="cumulative", weight="event_instances"):
    s0t = s0(n)
    dist = bfs(s0t, n, K, mode)
    evs = {s: events(s, n, K, mode) for s in dist}
    prob = {s0t: Fraction(1)}
    for s in sorted(dist, key=lambda t: (sum(t), t)):
        p = prob.get(s, Fraction(0))
        if p == 0:
            continue
        es = evs[s]
        if not es:
            continue
        if weight == "event_instances":
            share = p / len(es)
            for ev in es:
                prob[ev[0]] = prob.get(ev[0], Fraction(0)) + share
        else:
            targets = {ev[0] for ev in es}
            share = p / len(targets)
            for y in targets:
                prob[y] = prob.get(y, Fraction(0)) + share
    terminal = {s: p for s, p in prob.items() if not evs[s]}
    return terminal


def orbit_stats(K):
    hist = Counter()
    full = 0
    for f in product(range(1, K + 1), repeat=K - 1):
        seen = {1}; orbit = [1]; t = 1
        while t != K and 1 <= t < K:
            nxt = f[t - 1]
            if nxt in seen:
                break
            seen.add(nxt); orbit.append(nxt); t = nxt
        hist[len(orbit)] += 1
        if len(orbit) == K:
            full += 1
    return full, K ** (K - 1), hist


def factorial(n):
    out = 1
    for i in range(2, n + 1):
        out *= i
    return out


def mealy_tables():
    states = (0, 1, 2, 3)
    inputs = ("a", "b")
    delta = {0: {"a": 1, "b": 0}, 1: {"a": 2, "b": 0},
             2: {"a": 3, "b": 2}, 3: {"a": 0, "b": 2}}
    lam = {0: {"a": 0, "b": 1}, 1: {"a": 1, "b": 1},
           2: {"a": 0, "b": 0}, 3: {"a": 1, "b": 0}}
    return states, inputs, delta, lam


def mealy_out(delta, lam, q, word):
    out = []
    for c in word:
        out.append(lam[q][c])
        q = delta[q][c]
    return tuple(out)


def compute_expected():
    out = {}
    n, K = 6, 5
    # mode summaries n=6,K=5
    modes = {}
    for mode in ("cumulative", "cumulative_copy", "replication",
                 "differentiation", "retention_ablation"):
        dist = bfs(s0(n), n, K, mode)
        full = [s for s in dist if all(v != RAW for v in s)]
        term = [s for s in dist if not events(s, n, K, mode)]
        modes[mode] = {
            "reachable_states": len(dist),
            "reachable_full_states": len(full),
            "terminal_constructive_states": len(term),
            "terminal_equals_full": set(full) == set(term),
            "primitive_outcomes": sorted(prim(n, K, mode)),
        }
    out["modes_n6_K5"] = modes

    # n=5,K=4 chain vs copies
    n5, K4 = 5, 4
    d5 = bfs(s0(n5), n5, K4, "cumulative")
    out["chain_rows_n5_K4"] = {
        k: {
            "chain_cost": d5[chain(k, n5)],
            "chain_effect": sorted(effect(chain(k, n5), n5, K4, "cumulative")),
            "chain_novel": sorted(novel(chain(k, n5), n5, K4, "cumulative")),
            "copies_cost": d5[copies(k, n5)],
            "copies_novel": sorted(novel(copies(k, n5), n5, K4, "cumulative")),
        }
        for k in range(1, n5)
    }
    out["placement_variation_count"] = placement_variation(n5, K4, "cumulative")

    # retention ablation
    n6, K5 = 6, 5
    d_cum = bfs(s0(n6), n6, K5, "cumulative")
    d_ret = bfs(s0(n6), n6, K5, "retention_ablation")
    breadth = []
    for k in range(1, K5 + 1):
        breadth.append({
            "k": k,
            "cum": simultaneous(range(1, k + 1), n6, K5, "cumulative"),
            "ret": simultaneous(range(1, k + 1), n6, K5, "retention_ablation"),
            "cum_recovery": recovery_exact_costs(chain(k, n6), n6, K5, "cumulative"),
        })
    out["retention_breadth"] = breadth
    out["retention_nonone_recovery_witnesses"] = {
        "k3": recovery_exact_costs((0, 0, 0, 1, 2, 3), n6, K5, "retention_ablation"),
        "k4": recovery_exact_costs((0, 0, 1, 2, 3, 4), n6, K5, "retention_ablation"),
    }

    # dependency orbits
    out["dep"] = {}
    for K in (3, 4, 5, 6):
        full, total, hist = orbit_stats(K)
        out["dep"][str(K)] = (full, total, {str(k): hist[k] for k in sorted(hist)},
                              factorial(K - 2))

    # random schedules cumulative n=5,K=4 and 5,K=5
    out["schedules"] = {}
    for n_, K_ in ((5, 4), (5, 5)):
        term = random_schedule(n_, K_, "cumulative", "event_instances")
        pK = sum(p for s, p in term.items() if K_ in s)
        p1 = term.get((1,) * n_, Fraction(0))
        out["schedules"][f"{n_}_{K_}"] = (str(pK), str(p1), all(all(v != RAW for v in s) for s in term))

    # Mealy
    states, inputs, delta, lam = mealy_tables()
    funcs = {tuple(mealy_out(delta, lam, q, c) for c in inputs) for q in states}
    traces = {
        str(L): len({mealy_out(delta, lam, 0, "".join(w)) for w in product(inputs, repeat=L)})
        for L in range(0, 11)
    }
    out["mealy"] = {"residual_funcs": len(funcs), "traces": traces}

    # Open family d=1..6
    fam = []
    for d in range(1, 7):
        n_, K_ = d + 2, d + 2
        dist = bfs(s0(n_), n_, K_, "cumulative")
        ch = chain(d, n_)
        nxt = shortest_type(ch, d + 1, n_, K_, "cumulative")
        raw = shortest_type(s0(n_), d + 1, n_, K_, "cumulative")
        fam.append({
            "d": d,
            "chain_cost": dist[ch],
            "next_from_chain": nxt,
            "next_from_raw": raw,
            "gain": raw - nxt,
            "novel": sorted(novel(ch, n_, K_, "cumulative")),
            "effect": sorted(effect(ch, n_, K_, "cumulative")),
        })
    out["open_family"] = fam
    return out


def sha256_file(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    results = json.loads((DATA / "results.json").read_text())
    manifest = json.loads((HERE / "manifest.json").read_text())
    exp = compute_expected()
    errs = []

    # Hash checks
    if sha256_file(DATA / "results.json") != manifest["results_sha256"]:
        errs.append("results.json hash != manifest")
    if sha256_file(DATA / "trajectories.json") != manifest["trajectories_sha256"]:
        errs.append("trajectories.json hash != manifest")
    for rel, h in manifest["source_sha256"].items():
        if sha256_file(HERE / rel) != h:
            errs.append(f"source hash mismatch {rel}")

    # Mode summaries
    got_modes = results["generator"]["mode_summary_n6_K5"]
    for mode, row in exp["modes_n6_K5"].items():
        g = got_modes[mode]
        for key in ("reachable_states", "reachable_full_states",
                    "terminal_constructive_states", "terminal_equals_full",
                    "primitive_outcomes"):
            if g[key] != row[key]:
                errs.append(f"mode {mode} {key}: {g[key]} != {row[key]}")

    # Chain rows
    got_chain = {r["k"]: r for r in results["exact_core"]["cumulative_chain_rows_n5_K4"]}
    for k, row in exp["chain_rows_n5_K4"].items():
        g = got_chain[k]
        checks = [
            ("chain_cost_from_raw", row["chain_cost"]),
            ("chain_effect", row["chain_effect"]),
            ("chain_novel_outcomes", row["chain_novel"]),
            ("copies_cost_from_raw", row["copies_cost"]),
            ("copies_novel_outcomes", row["copies_novel"]),
        ]
        for key, val in checks:
            if g[key] != val:
                errs.append(f"chain k={k} {key}: {g[key]} != {val}")

    if results["exact_core"]["placement_effect_variation"]["multisets_with_effect_variation"] != exp["placement_variation_count"]:
        errs.append("placement variation count mismatch")

    # Retention breadth
    got_b = results["exact_core"]["retention_ablation"]["breadth_and_repair"]
    for grow, want in zip(got_b, exp["retention_breadth"]):
        if grow["cumulative_breadth_cost"] != want["cum"] or grow["retention_breadth_cost"] != want["ret"]:
            errs.append(f"retention breadth k={want['k']} mismatch")
        if not all(v == 1 for v in want["cum_recovery"]):
            errs.append(f"cumulative recovery not 1 at k={want['k']}")
    # Packed retention witness recovery costs match independent check
    for name, state, key in [
        ("k3", (0, 0, 0, 1, 2, 3), "k3"),
        ("k4", (0, 0, 1, 2, 3, 4), "k4"),
    ]:
        # state is a min-cost witness for containing 1..k in retention ablation
        dist = bfs(s0(6), 6, 5, "retention_ablation")
        if dist.get(state) != (6 if name == "k3" else 10):
            errs.append(f"retention witness {name} cost mismatch")
        if max(exp["retention_nonone_recovery_witnesses"][key]) < 2:
            errs.append(f"retention recovery {name} unexpectedly trivial")

    # Dependency orbits
    for K, (full, total, hist, formula) in exp["dep"].items():
        g = results["dependency_shuffle"][K]
        if (g["full_coverage_count"] != full or g["total_maps"] != total
                or g["orbit_length_histogram"] != hist
                or g["full_coverage_count"] != formula):
            errs.append(f"dependency shuffle K={K} mismatch")

    # Random schedules
    for key, (pK, p1, allfull) in exp["schedules"].items():
        n_, K_ = map(int, key.split("_"))
        g = next(x for x in results["random_schedules"]
                 if x["n"] == n_ and x["K"] == K_ and x["weight"] == "event_instances")
        if g["prob_contains_K"] != pK or g["prob_all_type_1"] != p1 or not allfull:
            errs.append(f"random schedule {key} mismatch")

    # Mealy
    g = results["signatures"]["computation"]
    if g["distinct_residual_functions"] != exp["mealy"]["residual_funcs"]:
        errs.append("Mealy residual funcs mismatch")
    if g["distinct_io_traces_by_input_length"] != exp["mealy"]["traces"]:
        errs.append("Mealy trace counts mismatch")

    # Open family
    got_fam = results["open_ended_family"]["rows"]
    for grow, want in zip(got_fam, exp["open_family"]):
        checks = [
            ("chain_cost_from_raw", want["chain_cost"]),
            ("next_type_cost_from_chain", want["next_from_chain"]),
            ("next_type_cost_from_raw", want["next_from_raw"]),
            ("construction_cost_gain", want["gain"]),
            ("chain_novel_outcomes", want["novel"]),
            ("chain_effect", want["effect"]),
        ]
        for key, val in checks:
            if grow[key] != val:
                errs.append(f"open family d={want['d']} {key}: {grow[key]} != {val}")

    if not results["fixed_saturation"]["saturates"]:
        errs.append("fixed saturation flag false")

    if errs:
        print(json.dumps({"verifier": "FAIL", "errors": errs}, indent=2))
        sys.exit(1)
    print(json.dumps({
        "verifier": "PASS",
        "checks": [
            "manifest_hashes",
            "mode_summaries_n6_K5",
            "chain_vs_copies_n5_K4",
            "placement_effect_variation",
            "retention_breadth_and_recovery",
            "dependency_shuffle_K3_to_K6",
            "random_schedule_probabilities",
            "mealy_residual_and_traces",
            "open_family_d1_to_d6",
            "fixed_saturation",
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
