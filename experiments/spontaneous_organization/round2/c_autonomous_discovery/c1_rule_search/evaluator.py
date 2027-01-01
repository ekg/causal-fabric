"""Role E (Evaluator/Adversary) -- independent truth, scoring and search summary.

Reads private hidden rule/split specification, public world cards, and the
observer's committed predictions.  Independently reconstructs the H360 class,
verifies the public split/cards, computes exact truth profiles, scores every
committed prediction field, reports search base rates and control checks.

The evaluator does not import observer.py or generator.py.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

Q = (0, 1)
Pair = Tuple[int, int]
Kernel = Dict[Pair, Dict[Pair, Fraction]]
HOLDOUT_SEED = "round2-c1-holdout-v1"
QUERY_RULE_COUNT = 90
SEARCH_SIZES = (4, 5, 6, 7, 8)
FABRICS = ("complete", "cycle")
STATS = {
    "complete_quotients": 0,
    "cycle_quotients": 0,
    "complete_spatial_zero_orbit_checks": 0,
    "complete_complement_lumpability_checks": 0,
}


def frac_s(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


# ---------------------------------------------------------------------------
# Independent H360 / kernel reconstruction
# ---------------------------------------------------------------------------

def h360_equal_options(a: int) -> List[Dict[Pair, Fraction]]:
    b = 1 - a
    h = Fraction(1, 2)
    same = (a, a)
    other = (b, b)
    sp1 = (a, b)
    sp2 = (b, a)
    return [
        {same: Fraction(1)},
        {other: Fraction(1)},
        {sp1: h, sp2: h},
        {same: h, other: h},
        {same: h, sp1: Fraction(1, 4), sp2: Fraction(1, 4)},
        {other: h, sp1: Fraction(1, 4), sp2: Fraction(1, 4)},
    ]


def h360_mixed_options() -> List[Dict[Pair, Fraction]]:
    outs = [(0, 0), (1, 1), (0, 1), (1, 0)]
    h = Fraction(1, 2)
    res: List[Dict[Pair, Fraction]] = [{o: Fraction(1)} for o in outs]
    for i in range(4):
        for j in range(i + 1, 4):
            res.append({outs[i]: h, outs[j]: h})
    return res


EQ0 = h360_equal_options(0)
EQ1 = h360_equal_options(1)
MIX = h360_mixed_options()


def h360_kernel(e0: int, e1: int, m: int) -> Kernel:
    K: Kernel = {
        (0, 0): dict(EQ0[e0]),
        (1, 1): dict(EQ1[e1]),
        (0, 1): dict(MIX[m]),
    }
    K[(1, 0)] = {(d, c): p for (c, d), p in MIX[m].items()}
    return K


def h360_rule_id(e0: int, e1: int, m: int) -> str:
    return f"H360:e0={e0}:e1={e1}:mix={m}"


def h360_is_g36(e0: int, e1: int, m: int) -> bool:
    return e0 in (0, 1, 2) and e1 in (0, 1, 2) and m in (0, 1, 2, 3)


def h360_catalog() -> List[Dict]:
    out = []
    for e0 in range(6):
        for e1 in range(6):
            for m in range(10):
                out.append(
                    {
                        "rule_id": h360_rule_id(e0, e1, m),
                        "params": (e0, e1, m),
                        "kernel": h360_kernel(e0, e1, m),
                        "is_g36": h360_is_g36(e0, e1, m),
                    }
                )
    return out


def control_kernels() -> Dict[str, Kernel]:
    q = Fraction(1, 4)
    reset = {
        (a, b): {(0, 0): q, (0, 1): q, (1, 0): q, (1, 1): q}
        for a in Q
        for b in Q
    }
    return {
        "identity": h360_kernel(0, 0, 2),
        "random_reset": reset,
        "voter": h360_kernel(0, 0, 4),
        "split_anti": h360_kernel(2, 2, 2),
        "flipboth": h360_kernel(1, 1, 2),
        "constant0": h360_kernel(0, 1, 0),
    }


def parse_kernel_from_json(kj: Dict[str, Dict[str, str]]) -> Kernel:
    K: Kernel = {}
    for a in Q:
        for b in Q:
            row = {}
            for okey, pstr in kj[f"{a},{b}"].items():
                c, d = (int(v) for v in okey.split(","))
                num, den = (int(v) for v in pstr.split("/"))
                row[(c, d)] = Fraction(num, den)
            K[(a, b)] = row
    return K


def kernel_to_json(K: Kernel) -> Dict[str, Dict[str, str]]:
    return {
        f"{a},{b}": {f"{c},{d}": frac_s(p) for (c, d), p in sorted(row.items())}
        for a in Q
        for b in Q
        for row in [K[(a, b)]]
    }


def validate_kernel(K: Kernel) -> None:
    for a in Q:
        for b in Q:
            row = K[(a, b)]
            assert sum(row.values()) == 1 and all(p >= 0 for p in row.values())
            for (c, d), p in row.items():
                assert K[(b, a)].get((d, c), Fraction(0)) == p


def complement_symmetric(K: Kernel) -> bool:
    return all(
        K[(1 - a, 1 - b)].get((1 - c, 1 - d), Fraction(0)) == p
        for (a, b), row in K.items()
        for (c, d), p in row.items()
    )


# ---------------------------------------------------------------------------
# Exact quotient construction
# ---------------------------------------------------------------------------

def edges_for(n: int, interaction: str) -> List[Tuple[int, int]]:
    if interaction == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if interaction == "cycle":
        return [tuple(sorted((i, (i + 1) % n))) for i in range(n)]
    raise ValueError(interaction)


def complete_quotient(n: int, K: Kernel) -> Dict:
    """Combinatorial count-orbit quotient for complete K_n (independent method)."""
    STATS["complete_quotients"] += 1
    comp = complement_symmetric(K)
    pair_total = math.comb(n, 2)
    orbit_keys = sorted(set(min(k, n - k) if comp else k for k in range(n + 1)))
    kidx = {key: i for i, key in enumerate(orbit_keys)}
    m = len(orbit_keys)

    def key_of_count(k: int) -> int:
        return kidx[min(k, n - k) if comp else k]

    def count_row(k: int) -> Dict[int, Fraction]:
        n00 = math.comb(n - k, 2) if n - k >= 2 else 0
        n11 = math.comb(k, 2) if k >= 2 else 0
        n01 = k * (n - k)
        row: Dict[int, Fraction] = defaultdict(Fraction)
        for (c, d), p in K[(0, 0)].items():
            if n00:
                kp = k + c + d
                row[key_of_count(kp)] += Fraction(n00, pair_total) * p
        for (c, d), p in K[(1, 1)].items():
            if n11:
                kp = k - 2 + c + d
                row[key_of_count(kp)] += Fraction(n11, pair_total) * p
        # Mixed pairs: all have the same multiset output distribution under swap equivariance.
        for (c, d), p in K[(0, 1)].items():
            if n01:
                kp = k - 1 + c + d
                row[key_of_count(kp)] += Fraction(n01, pair_total) * p
        return {j: p for j, p in row.items() if p != 0}

    Qrows = [count_row(key) for key in orbit_keys]
    if comp:
        # Strong-lumpability check between count k and its complement n-k.
        for k in range(n + 1):
            assert count_row(k) == count_row(n - k)
        STATS["complete_complement_lumpability_checks"] += n + 1

    orbit_size, orbit_hetero, orbit_disagreement, orbit_spatial, orbit_self_loop = (
        [],
        [],
        [],
        [],
        [],
    )
    for key in orbit_keys:
        ks = [k for k in range(n + 1) if key_of_count(k) == kidx[key]]
        assert ks
        size = sum(math.comb(n, k) for k in ks)
        rep_k = ks[0]
        orbit_size.append(size)
        orbit_hetero.append(any(0 < k < n for k in ks))
        dis = Fraction(2 * rep_k * (n - rep_k), n * (n - 1))
        orbit_disagreement.append(dis)
        orbit_spatial.append(Fraction(0))  # exact complete-graph identity
        STATS["complete_spatial_zero_orbit_checks"] += 1
        n00 = math.comb(n - rep_k, 2) if n - rep_k >= 2 else 0
        n11 = math.comb(rep_k, 2) if rep_k >= 2 else 0
        n01 = rep_k * (n - rep_k)
        sl = Fraction(0)
        if n00:
            sl += Fraction(n00, pair_total) * K[(0, 0)].get((0, 0), Fraction(0))
        if n11:
            sl += Fraction(n11, pair_total) * K[(1, 1)].get((1, 1), Fraction(0))
        if n01:
            sl += Fraction(n01, pair_total) * K[(0, 1)].get((0, 1), Fraction(0))
        orbit_self_loop.append(sl)
    return {
        "n": n,
        "interaction": "complete",
        "comp": comp,
        "Qrows": Qrows,
        "orbit_size": orbit_size,
        "orbit_hetero": orbit_hetero,
        "orbit_disagreement": orbit_disagreement,
        "orbit_spatial": orbit_spatial,
        "orbit_self_loop": orbit_self_loop,
        "orbit_uniform_mass": [Fraction(sz, 2 ** n) for sz in orbit_size],
        "all0_orbit": key_of_count(0),
    }


def cycle_canonical(x: Tuple[int, ...], comp: bool) -> Tuple[int, ...]:
    n = len(x)
    bases = [x] + ([tuple(1 - v for v in x)] if comp else [])
    best = None
    for b in bases:
        for r in range(n):
            rc = b[r:] + b[:r]
            if best is None or rc < best:
                best = rc
        rev = tuple(reversed(b))
        for r in range(n):
            rc = rev[r:] + rev[:r]
            if best is None or rc < best:
                best = rc
    assert best is not None
    return best


def cycle_quotient(n: int, K: Kernel) -> Dict:
    STATS["cycle_quotients"] += 1
    comp = complement_symmetric(K)
    E = edges_for(n, "cycle")
    invE = Fraction(1, len(E))
    groups: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = defaultdict(list)
    key_by_state = {}
    for x in itertools.product(Q, repeat=n):
        key = cycle_canonical(x, comp)
        groups[key].append(x)
        key_by_state[x] = key
    keys = sorted(groups)
    kidx = {k: i for i, k in enumerate(keys)}

    def row_of(x):
        row: Dict[int, Fraction] = defaultdict(Fraction)
        for u, v in E:
            for (c, d), p in K[(x[u], x[v])].items():
                y = list(x)
                y[u] = c
                y[v] = d
                row[kidx[key_by_state[tuple(y)]]] += invE * p
        return {j: p for j, p in row.items() if p != 0}

    Qrows = []
    for key in keys:
        states = groups[key]
        rep = states[0]
        row = row_of(rep)
        for x in states[1:]:
            assert row_of(x) == row
        Qrows.append(row)

    orbit_size, orbit_hetero, orbit_disagreement, orbit_spatial, orbit_self_loop = (
        [],
        [],
        [],
        [],
        [],
    )
    for key in keys:
        states = groups[key]
        rep = states[0]
        orbit_size.append(len(states))
        orbit_hetero.append(any(len(set(x)) > 1 for x in states))
        dis = Fraction(sum(1 for u, v in E if rep[u] != rep[v]), len(E))
        k = sum(rep)
        baseline = Fraction(2 * k * (n - k), n * (n - 1))
        orbit_disagreement.append(dis)
        orbit_spatial.append(dis - baseline)
        sl = Fraction(0)
        for u, v in E:
            sl += invE * K[(rep[u], rep[v])].get((rep[u], rep[v]), Fraction(0))
        orbit_self_loop.append(sl)
    return {
        "n": n,
        "interaction": "cycle",
        "comp": comp,
        "Qrows": Qrows,
        "orbit_size": orbit_size,
        "orbit_hetero": orbit_hetero,
        "orbit_disagreement": orbit_disagreement,
        "orbit_spatial": orbit_spatial,
        "orbit_self_loop": orbit_self_loop,
        "orbit_uniform_mass": [Fraction(sz, 2 ** n) for sz in orbit_size],
        "all0_orbit": kidx[key_by_state[(0,) * n]],
    }


def quotient_for(n: int, interaction: str, K: Kernel) -> Dict:
    if interaction == "complete":
        return complete_quotient(n, K)
    return cycle_quotient(n, K)


# ---------------------------------------------------------------------------
# Exact recurrent profile
# ---------------------------------------------------------------------------

def sink_sccs(Qrows: Sequence[Dict[int, Fraction]]) -> List[List[int]]:
    m = len(Qrows)
    adj = [list(r.keys()) for r in Qrows]
    idx = 0
    indices = [-1] * m
    low = [0] * m
    stack: List[int] = []
    on = [False] * m
    comps: List[List[int]] = []

    def sc(v: int) -> None:
        nonlocal idx
        indices[v] = low[v] = idx
        idx += 1
        stack.append(v)
        on[v] = True
        for w in adj[v]:
            if indices[w] == -1:
                sc(w)
                low[v] = min(low[v], low[w])
            elif on[w]:
                low[v] = min(low[v], indices[w])
        if low[v] == indices[v]:
            comp = []
            while True:
                w = stack.pop()
                on[w] = False
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    import sys

    sys.setrecursionlimit(max(10000, 10 * m + 1000))
    for v in range(m):
        if indices[v] == -1:
            sc(v)
    cid = {v: i for i, c in enumerate(comps) for v in c}
    sinks = []
    for i, c in enumerate(comps):
        if all(cid[w] == i for v in c for w in adj[v]):
            sinks.append(c)
    sinks.sort()
    return sinks


def exact_solve(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    n = len(A)
    M = [A[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for r in range(col, n):
            if M[r][col] != 0:
                piv = r
                break
        if piv is None:
            raise AssertionError("singular system")
        if piv != col:
            M[col], M[piv] = M[piv], M[col]
        q = M[col][col]
        M[col] = [x / q for x in M[col]]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col]
                M[r] = [M[r][j] - f * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]


def stationary(Qrows, C) -> List[Fraction]:
    C = list(C)
    m = len(C)
    if m == 1:
        pi = [Fraction(1)]
    else:
        A = []
        b = []
        for j in range(m - 1):
            A.append(
                [
                    Qrows[C[i]].get(C[j], Fraction(0)) - (1 if i == j else 0)
                    for i in range(m)
                ]
            )
            b.append(Fraction(0))
        A.append([Fraction(1)] * m)
        b.append(Fraction(1))
        pi = exact_solve(A, b)
    assert sum(pi) == 1 and all(p >= 0 for p in pi)
    for j in range(m):
        assert sum(pi[i] * Qrows[C[i]].get(C[j], Fraction(0)) for i in range(m)) == pi[j]
    return pi


def reach_set(Qrows, starts):
    seen = set(starts)
    frontier = list(starts)
    while frontier:
        v = frontier.pop()
        for w in Qrows[v]:
            if w not in seen:
                seen.add(w)
                frontier.append(w)
    return seen


def absorption(Qrows, sinks, init_mass):
    sink_of = {v: i for i, C in enumerate(sinks) for v in C}
    transient = [v for v in range(len(Qrows)) if v not in sink_of]
    reach = reach_set(Qrows, list(init_mass))
    transient = [v for v in transient if v in reach]
    tix = {v: i for i, v in enumerate(transient)}
    probs = []
    if transient:
        size = len(transient)
        A = [[Fraction(0) for _ in range(size)] for _ in range(size)]
        for i, v in enumerate(transient):
            A[i][i] += 1
            for w, p in Qrows[v].items():
                if w in tix:
                    A[i][tix[w]] -= p
        for C in sinks:
            if not any(v in reach for v in C):
                probs.append(Fraction(0))
                continue
            Cset = set(C)
            b = [
                sum(p for w, p in Qrows[v].items() if w in Cset)
                for v in transient
            ]
            h = exact_solve(A, b)
            assert all(0 <= x <= 1 for x in h)
            total = Fraction(0)
            for v, mass in init_mass.items():
                if v in Cset:
                    total += mass
                elif v in tix:
                    total += mass * h[tix[v]]
            probs.append(total)
    else:
        for C in sinks:
            Cset = set(C)
            probs.append(sum(mass for v, mass in init_mass.items() if v in Cset))
    assert sum(probs) == 1 and all(p >= 0 for p in probs)
    return probs


def profile_world(n: int, interaction: str, K: Kernel) -> Dict:
    qc = quotient_for(n, interaction, K)
    Qrows = qc["Qrows"]
    keys = list(range(len(Qrows)))
    orbit_size = qc["orbit_size"]
    orbit_hetero = qc["orbit_hetero"]
    orbit_spatial = qc["orbit_spatial"]
    orbit_disagreement = qc["orbit_disagreement"]
    orbit_self_loop = qc["orbit_self_loop"]
    orbit_uniform = qc["orbit_uniform_mass"]
    m = len(keys)

    sinks = sink_sccs(Qrows)
    records = []
    for C in sinks:
        micro_frozen = all(orbit_self_loop[i] == 1 for i in C)
        macro_frozen = all(Qrows[i].get(i, Fraction(0)) == 1 for i in C)
        hetero = any(orbit_hetero[i] for i in C)
        stype = ("frozen" if micro_frozen else "active") + "_" + (
            "heterogeneous" if hetero else "homogeneous"
        )
        pi = stationary(Qrows, C)
        records.append(
            {
                "orbits": C,
                "type": stype,
                "macro_frozen": macro_frozen,
                "stationary": pi,
                "mean_spatial": sum(pi[k] * orbit_spatial[C[k]] for k in range(len(C))),
                "mean_disagree": sum(pi[k] * orbit_disagreement[C[k]] for k in range(len(C))),
                "total_states": sum(orbit_size[i] for i in C),
            }
        )
    inits = {
        "iid_uniform": {i: orbit_uniform[i] for i in range(m)},
        "all0": {qc["all0_orbit"]: Fraction(1)},
    }
    init_profiles = {}
    for name, init_mass in inits.items():
        absorb = absorption(Qrows, sinks, init_mass)
        by_type = {
            "frozen_homogeneous": Fraction(0),
            "frozen_heterogeneous": Fraction(0),
            "active_homogeneous": Fraction(0),
            "active_heterogeneous": Fraction(0),
        }
        type_counts = {k: 0 for k in by_type}
        total_sizes = []
        macro_frozen_prob = Fraction(0)
        mix: Dict[int, Fraction] = defaultdict(Fraction)
        for ci, rec in enumerate(records):
            p = absorb[ci]
            if p == 0:
                continue
            by_type[rec["type"]] += p
            type_counts[rec["type"]] += 1
            total_sizes.append(rec["total_states"])
            if rec["macro_frozen"]:
                macro_frozen_prob += p
            for k, orb in enumerate(rec["orbits"]):
                mix[orb] += p * rec["stationary"][k]
        spatial = sum(mix[i] * orbit_spatial[i] for i in range(m))
        hetero_mass = sum(mix[i] for i in range(m) if orbit_hetero[i])
        disagree = sum(mix[i] * orbit_disagreement[i] for i in range(m))
        tv = sum(abs(mix.get(i, Fraction(0)) - orbit_uniform[i]) for i in range(m)) / 2
        frozen_prob = by_type["frozen_homogeneous"] + by_type["frozen_heterogeneous"]
        active_prob = by_type["active_homogeneous"] + by_type["active_heterogeneous"]
        init_profiles[name] = {
            "reachable_sink_scc_count": len(total_sizes),
            "reachable_sink_type_counts": type_counts,
            "reachable_sink_total_state_sizes": sorted(total_sizes),
            "absorbed_by_type": {k: frac_s(v) for k, v in by_type.items()},
            "expected_spatial_order": frac_s(spatial),
            "expected_heterogeneity_mass": frac_s(hetero_mass),
            "expected_disagreement": frac_s(disagree),
            "stationary_tv_from_uniform": frac_s(tv),
            "frozen_probability": frac_s(frozen_prob),
            "active_probability": frac_s(active_prob),
            "macro_frozen_probability": frac_s(macro_frozen_prob),
            "uniform_stationary": tv == 0,
            "active_uniform_stationary": active_prob > 0 and tv == 0,
            "micro_active_positive": active_prob > 0,
            "spatial_order_positive": spatial > 0,
            "spatial_order_zero": spatial == 0,
            "spatial_order_negative": spatial < 0,
            "multi_sink_reachable": len(total_sizes) > 1,
            "frozen_only": active_prob == 0,
            "active_heterogeneous_probability_positive": by_type["active_heterogeneous"] > 0,
            "nonuniform_active_heterogeneous": (
                by_type["active_heterogeneous"] > 0 and tv > 0
            ),
        }
    state_sym = 2 if qc["comp"] else 1
    site_sym = math.factorial(n) if interaction == "complete" else 2 * n
    return {
        "orbit_count": m,
        "sink_scc_count": len(sinks),
        "law_group_order": site_sym * state_sym,
        "state_symmetry_order": state_sym,
        "inits": init_profiles,
    }


# ---------------------------------------------------------------------------
# Comparison and estimation
# ---------------------------------------------------------------------------

def flatten(obj, prefix=""):
    out = {}
    if isinstance(obj, dict):
        for k in sorted(obj):
            out.update(flatten(obj[k], f"{prefix}.{k}" if prefix else k))
    else:
        out[prefix] = obj
    return out


def score_predictions(predictions, truth):
    total_fields = 0
    matched_fields = 0
    exact_worlds = 0
    mismatches = []
    field_mismatch_counts = defaultdict(int)
    for wid in sorted(truth):
        pred = predictions.get(wid)
        if pred is None:
            mismatches.append(f"{wid}: missing prediction")
            continue
        exp = truth[wid]
        fpred = flatten(pred, wid)
        fexp = flatten(exp, wid)
        total_fields += len(fexp)
        all_paths = set(fexp) | set(fpred)
        world_mismatch = []
        for path in sorted(all_paths):
            if path not in fpred:
                world_mismatch.append(f"{path}: missing in prediction")
            elif path not in fexp:
                world_mismatch.append(f"{path}: extra in prediction")
            elif fpred[path] != fexp[path]:
                world_mismatch.append(f"{path}: {fpred[path]!r} != {fexp[path]!r}")
                field_mismatch_counts[path.split(".")[-1]] += 1
            else:
                matched_fields += 1
        if not world_mismatch:
            exact_worlds += 1
        else:
            mismatches.extend(world_mismatch)
    return {
        "world_count": len(truth),
        "world_exact_match_count": exact_worlds,
        "world_exact_match_rate": exact_worlds / len(truth) if truth else None,
        "field_total": total_fields,
        "field_matches": matched_fields,
        "field_match_rate": matched_fields / total_fields if total_fields else None,
        "mismatch_count": len(mismatches),
        "mismatches_sample": mismatches[:40],
        "field_mismatch_counts": dict(field_mismatch_counts),
    }


def classify_profile(prof: Dict) -> Dict[str, bool]:
    """Flatten init profile exact booleans for search summaries."""
    out = {
        "frozen_only": prof["frozen_only"],
        "active_hetero": prof["active_heterogeneous_probability_positive"],
        "active_hetero_nonuniform": prof["nonuniform_active_heterogeneous"],
        "active_hetero_uniform_stationary": (
            prof["active_heterogeneous_probability_positive"]
            and prof["uniform_stationary"]
        ),
        "active_homogeneous_positive": prof["absorbed_by_type"]["active_homogeneous"] != "0/1",
        "frozen_hetero_only": prof["absorbed_by_type"]["frozen_heterogeneous"] == "1/1",
        "frozen_homogeneous_only": prof["absorbed_by_type"]["frozen_homogeneous"] == "1/1",
        "multi_sink": prof["multi_sink_reachable"],
        "uniform_stationary": prof["uniform_stationary"],
        "spatial_positive": prof["spatial_order_positive"],
        "spatial_negative": prof["spatial_order_negative"],
        "spatial_zero": prof["spatial_order_zero"],
        "macro_frozen_positive": prof["macro_frozen_probability"] != "0/1",
        "micro_active_positive": prof["micro_active_positive"],
    }
    return out


def blank_summary():
    return {
        "structural_counts": {},
        "property_counts": {},
        "exemplars": {},
        "init_property_counts": {},
    }


def add_count(d, key, n=1):
    d[key] = d.get(key, 0) + n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--private-file", required=True)
    ap.add_argument("--public-file", required=True)
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--search-sizes", default="4,5,6,7,8")
    args = ap.parse_args()
    search_sizes = [int(x) for x in args.search_sizes.split(",") if x.strip()]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    hidden = json.loads(Path(args.private_file).read_text())
    public = json.loads(Path(args.public_file).read_text())
    predictions_payload = json.loads(Path(args.predictions).read_text())
    predictions = predictions_payload.get("predictions", predictions_payload)

    # ---- independent reconstruction and split verification -----------------
    catalog = h360_catalog()
    assert len(catalog) == 360 and sum(r["is_g36"] for r in catalog) == 36
    hidden_rules = {r["rule_id"]: r for r in hidden["rules"]}
    assert set(hidden_rules) == {r["rule_id"] for r in catalog}
    for r in catalog:
        h = hidden_rules[r["rule_id"]]
        assert h["kernel"] == kernel_to_json(r["kernel"])
        assert h["is_g36"] == r["is_g36"]
        validate_kernel(r["kernel"])
    # Recompute the pre-registered outcome-independent held-out split.
    ranked = sorted(
        catalog,
        key=lambda r: (
            hashlib.sha256((HOLDOUT_SEED + "|" + r["rule_id"]).encode()).hexdigest(),
            r["rule_id"],
        ),
    )
    expected_query_ids = {r["rule_id"] for r in ranked[:QUERY_RULE_COUNT]}
    actual_query_ids = {r["rule_id"] for r in hidden["rules"] if r["split"] == "query"}
    assert expected_query_ids == actual_query_ids
    assert len(actual_query_ids) == QUERY_RULE_COUNT

    controls = control_kernels()
    assert set(controls) == set(hidden["controls"])
    for name, K in controls.items():
        assert hidden["controls"][name]["kernel"] == kernel_to_json(K)
        validate_kernel(K)

    # Verify public query cards correspond exactly to hidden specifications.
    pub_by_id = {w["id"]: w for w in public["worlds"]}
    hidden_by_id = {w["id"]: w for w in hidden["worlds"]}
    query_ids = list(hidden["query_world_ids"])
    assert set(query_ids) == {w["id"] for w in public["worlds"] if w["split"] == "query"}
    assert set(query_ids).issubset(set(hidden_by_id))
    public_card_matches = 0
    for wid in query_ids:
        hw = hidden_by_id[wid]
        pw = pub_by_id[wid]
        assert pw["n"] == hw["n"] and pw["interaction"] == hw["interaction"]
        if hw["kind"] == "heldout_rule":
            p = hidden_rules[hw["rule_id"]]["params"]
            K = h360_kernel(p["eq0"], p["eq1"], p["mix"])
            assert pw["local_kernel"] == kernel_to_json(K)
        elif hw["kind"] == "control":
            assert pw["local_kernel"] == kernel_to_json(controls[hw["control"]])
        else:
            raise AssertionError("query card of unexpected kind")
        public_card_matches += 1

    # ---- truth for scored query/control worlds ------------------------------
    truth_query = {}
    for wid in query_ids:
        hw = hidden_by_id[wid]
        if hw["kind"] == "heldout_rule":
            p = hidden_rules[hw["rule_id"]]["params"]
            K = h360_kernel(p["eq0"], p["eq1"], p["mix"])
        else:
            K = controls[hw["control"]]
        truth_query[wid] = profile_world(hw["n"], hw["interaction"], K)

    score = score_predictions(predictions, truth_query)

    # ---- control checks ------------------------------------------------------
    control_checks = []
    for name in sorted(controls):
        wids = hidden["control_world_ids"][name]
        ok_all = True
        details = []
        for wid in wids:
            hw = hidden_by_id[wid]
            n = hw["n"]
            fabric = hw["interaction"]
            t = truth_query[wid]
            for init_name in ("iid_uniform", "all0"):
                pr = t["inits"][init_name]
                ok = True
                if name == "identity":
                    ok = (
                        pr["frozen_only"]
                        and pr["active_probability"] == "0/1"
                        and not pr["micro_active_positive"]
                        and pr["expected_spatial_order"] == "0/1"
                    )
                elif name == "random_reset":
                    ok = (
                        t["sink_scc_count"] == 1
                        and pr["frozen_only"] is False
                        and pr["active_heterogeneous_probability_positive"] is True
                        and pr["absorbed_by_type"]["active_heterogeneous"] == "1/1"
                        and pr["uniform_stationary"] is True
                        and pr["expected_spatial_order"] == "0/1"
                        and pr["expected_disagreement"] == "1/2"
                    )
                elif name == "voter":
                    ok = (
                        t["sink_scc_count"] == 1
                        and pr["frozen_only"] is True
                        and pr["absorbed_by_type"]["frozen_homogeneous"] == "1/1"
                        and pr["expected_spatial_order"] == "0/1"
                        and pr["expected_disagreement"] == "0/1"
                    )
                elif name == "constant0":
                    ok = (
                        t["sink_scc_count"] == 1
                        and pr["frozen_only"] is True
                        and pr["absorbed_by_type"]["frozen_homogeneous"] == "1/1"
                        and pr["expected_spatial_order"] == "0/1"
                        and pr["expected_disagreement"] == "0/1"
                    )
                elif name == "split_anti":
                    if fabric == "complete":
                        ok = (
                            pr["expected_spatial_order"] == "0/1"
                            and pr["spatial_order_zero"] is True
                        )
                    else:
                        expected = (
                            Fraction(n - 2, 2 * (n - 1))
                            if n % 2 == 0
                            else Fraction(n - 3, 2 * n)
                        )
                        ok = pr["expected_spatial_order"] == frac_s(expected)
                elif name == "flipboth":
                    ok = True  # recorded exact truth; no qualitative pre-constraint
                if not ok:
                    ok_all = False
                    details.append(
                        {
                            "world_id": wid,
                            "n": n,
                            "interaction": fabric,
                            "init": init_name,
                            "profile": pr,
                        }
                    )
        control_checks.append(
            {"control": name, "all_pre_registered_checks_pass": ok_all, "failures": details[:4]}
        )

    # ---- exhaustive search summary ------------------------------------------
    search_summary = {}
    for fabric in FABRICS:
        for n in search_sizes:
            totals = {"iid_uniform": defaultdict(int), "all0": defaultdict(int)}
            counts_all = {i: defaultdict(int) for i in totals}
            counts_g36 = {i: defaultdict(int) for i in totals}
            counts_non = {i: defaultdict(int) for i in totals}
            joint_all = {i: defaultdict(int) for i in totals}
            joint_g36 = {i: defaultdict(int) for i in totals}
            joint_non = {i: defaultdict(int) for i in totals}
            exemplars = {i: defaultdict(list) for i in totals}
            total_all = total_g36 = total_non = 0
            sink_dist = {i: defaultdict(int) for i in totals}
            for r in catalog:
                prof = profile_world(n, fabric, r["kernel"])
                total_all += 1
                if r["is_g36"]:
                    total_g36 += 1
                else:
                    total_non += 1
                for init_name in ("iid_uniform", "all0"):
                    pinit = prof["inits"][init_name]
                    flags = classify_profile(pinit)
                    add_count(sink_dist[init_name], str(prof["sink_scc_count"]))
                    if pinit["frozen_only"]:
                        regime = "frozen"
                    elif pinit["active_heterogeneous_probability_positive"]:
                        regime = "active_hetero"
                    elif pinit["absorbed_by_type"]["active_homogeneous"] != "0/1":
                        regime = "active_homogeneous"
                    else:
                        regime = "other"
                    sp = (
                        "pos"
                        if pinit["spatial_order_positive"]
                        else ("neg" if pinit["spatial_order_negative"] else "zero")
                    )
                    jkey = f"{regime}|{sp}"
                    joint_all[init_name][jkey] += 1
                    if r["is_g36"]:
                        joint_g36[init_name][jkey] += 1
                    else:
                        joint_non[init_name][jkey] += 1
                    for prop, val in flags.items():
                        if val:
                            counts_all[init_name][prop] += 1
                            if r["is_g36"]:
                                counts_g36[init_name][prop] += 1
                            else:
                                counts_non[init_name][prop] += 1
                            if len(exemplars[init_name][prop]) < 8:
                                exemplars[init_name][prop].append(r["rule_id"])
            for init_name in ("iid_uniform", "all0"):
                key = f"{fabric}|n={n}|{init_name}"
                search_summary[key] = {
                    "total_rules": total_all,
                    "g36_rules": total_g36,
                    "non_g36_rules": total_non,
                    "sink_scc_count_distribution": dict(sorted(sink_dist[init_name].items(), key=lambda kv: int(kv[0]))),
                    "property_counts_all": dict(sorted(counts_all[init_name].items())),
                    "property_counts_g36": dict(sorted(counts_g36[init_name].items())),
                    "property_counts_non_g36": dict(sorted(counts_non[init_name].items())),
                    "joint_regime_spatial_counts_all": dict(sorted(joint_all[init_name].items())),
                    "joint_regime_spatial_counts_g36": dict(sorted(joint_g36[init_name].items())),
                    "joint_regime_spatial_counts_non_g36": dict(sorted(joint_non[init_name].items())),
                    "exemplars_first8": {k: v for k, v in sorted(exemplars[init_name].items())},
                }

    control_exact_profiles = {}
    for name in sorted(controls):
        for wid in hidden["control_world_ids"][name]:
            hw = hidden_by_id[wid]
            t = truth_query[wid]
            for init_name in ("iid_uniform", "all0"):
                pr = t["inits"][init_name]
                control_exact_profiles[f"{name}|n={hw['n']}|{hw['interaction']}|{init_name}"] = {
                    "sink_scc_count": t["sink_scc_count"],
                    "orbit_count": t["orbit_count"],
                    "absorbed_by_type": pr["absorbed_by_type"],
                    "expected_spatial_order": pr["expected_spatial_order"],
                    "expected_disagreement": pr["expected_disagreement"],
                    "expected_heterogeneity_mass": pr["expected_heterogeneity_mass"],
                    "stationary_tv_from_uniform": pr["stationary_tv_from_uniform"],
                    "macro_frozen_probability": pr["macro_frozen_probability"],
                    "active_probability": pr["active_probability"],
                    "uniform_stationary": pr["uniform_stationary"],
                }

    # Representative rule profiles at n=6 (and n=4,5 for scaling checks).
    rep_rule_ids = [
        "H360:e0=1:e1=2:mix=1",
        "H360:e0=2:e1=2:mix=2",
        "H360:e0=0:e1=1:mix=2",
        "H360:e0=0:e1=0:mix=4",
        "H360:e0=0:e1=0:mix=2",
        "H360:e0=2:e1=2:mix=9",
    ]
    catalog_by_id = {r["rule_id"]: r for r in catalog}
    representative_profiles = {}
    for rid in rep_rule_ids:
        for fabric in FABRICS:
            for n in (4, 5, 6):
                prof = profile_world(n, fabric, catalog_by_id[rid]["kernel"])
                for init_name in ("iid_uniform", "all0"):
                    pr = prof["inits"][init_name]
                    representative_profiles[f"{rid}|{fabric}|n={n}|{init_name}"] = {
                        "sink_scc_count": prof["sink_scc_count"],
                        "orbit_count": prof["orbit_count"],
                        "absorbed_by_type": pr["absorbed_by_type"],
                        "expected_spatial_order": pr["expected_spatial_order"],
                        "expected_disagreement": pr["expected_disagreement"],
                        "expected_heterogeneity_mass": pr["expected_heterogeneity_mass"],
                        "stationary_tv_from_uniform": pr["stationary_tv_from_uniform"],
                        "macro_frozen_probability": pr["macro_frozen_probability"],
                        "active_probability": pr["active_probability"],
                        "uniform_stationary": pr["uniform_stationary"],
                    }

    report = {
        "role": "evaluator",
        "protocol": "round2_c1_blinded_homogeneous_rule_search",
        "preregistered_split_verified": True,
        "public_card_matches": public_card_matches,
        "search_sizes": search_sizes,
        "exact_verification_stats": dict(STATS),
        "score": score,
        "control_checks": control_checks,
        "control_exact_profiles": control_exact_profiles,
        "representative_profiles": representative_profiles,
        "search_summary": search_summary,
    }
    (out_dir / "evaluation_report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n"
    )
    # compact text summary for quick inspection
    lines = [
        "Round2 C1 evaluator summary",
        f"public cards matched: {public_card_matches}",
        f"scored worlds: {score['world_count']} exact worlds: {score['world_exact_match_count']}",
        f"fields matched: {score['field_matches']}/{score['field_total']} mismatches: {score['mismatch_count']}",
    ]
    for c in control_checks:
        lines.append(
            f"control {c['control']}: {'PASS' if c['all_pre_registered_checks_pass'] else 'FAIL'}"
        )
    (out_dir / "evaluation_summary.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
