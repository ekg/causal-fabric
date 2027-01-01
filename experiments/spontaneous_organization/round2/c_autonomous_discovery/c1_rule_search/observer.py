"""Role M (Measurement/Observer) -- exact operational discovery on public cards.

Reads ONLY public world cards and public calibration cards supplied as the
upstream public-card handoff.  No rule names, target shapes, held-out identities, or outcome
labels are present in the public input; this module reconstructs the declared
homogeneous pair-event semantics from each card, quotients by the exact law
symmetry group via strong lumpability, and commits exact rational predictions.

Stdlib only.  Outputs: predictions.json and commitment.json in the observer
output directory.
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


def frac_s(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


def parse_kernel(card: Dict) -> Kernel:
    K: Kernel = {}
    for a in Q:
        for b in Q:
            raw_row = card["local_kernel"][f"{a},{b}"]
            row: Dict[Pair, Fraction] = {}
            for okey, pstr in raw_row.items():
                c, d = (int(v) for v in okey.split(","))
                num, den = (int(v) for v in pstr.split("/"))
                row[(c, d)] = Fraction(num, den)
            K[(a, b)] = row
    validate_kernel(K)
    return K


def validate_kernel(K: Kernel) -> None:
    for a in Q:
        for b in Q:
            row = K[(a, b)]
            if sum(row.values()) != 1 or any(p < 0 for p in row.values()):
                raise ValueError(f"bad row for {(a, b)}: {row}")
            for (c, d), p in row.items():
                if K[(b, a)].get((d, c), Fraction(0)) != p:
                    raise ValueError("swap equivariance violation")


def complement_symmetric(K: Kernel) -> bool:
    for (a, b), row in K.items():
        for (c, d), p in row.items():
            if K[(1 - a, 1 - b)].get((1 - c, 1 - d), Fraction(0)) != p:
                return False
    return True


def edges_for(n: int, interaction: str) -> List[Tuple[int, int]]:
    if interaction == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if interaction == "cycle":
        return [tuple(sorted((i, (i + 1) % n))) for i in range(n)]
    raise ValueError(interaction)


def canonical_cycle_orbit(x: Tuple[int, ...], comp: bool) -> Tuple[int, ...]:
    n = len(x)
    bases = [x]
    if comp:
        bases.append(tuple(1 - v for v in x))
    best = None
    for b in bases:
        rev = tuple(reversed(b))
        for r in range(n):
            rot = b[r:] + b[:r]
            if best is None or rot < best:
                best = rot
            rr = rev[r:] + rev[:r]
            if rr < best:
                best = rr
    assert best is not None
    return best


def orbit_partition(n: int, interaction: str, comp: bool):
    groups: Dict[Tuple[int, ...], List[Tuple[int, ...]]] = defaultdict(list)
    key_by_state: Dict[Tuple[int, ...], Tuple[int, ...]] = {}
    for x in itertools.product(Q, repeat=n):
        if interaction == "complete":
            sx = tuple(sorted(x))
            if comp:
                sc = tuple(sorted(1 - v for v in x))
                key = min(sx, sc)
            else:
                key = sx
        elif interaction == "cycle":
            key = canonical_cycle_orbit(x, comp)
        else:
            raise ValueError(interaction)
        groups[key].append(x)
        key_by_state[x] = key
    keys = sorted(groups.keys())
    return keys, groups, key_by_state


def quotient_chain(n: int, interaction: str, K: Kernel):
    E = edges_for(n, interaction)
    invE = Fraction(1, len(E))
    comp = complement_symmetric(K)
    keys, groups, key_by_state = orbit_partition(n, interaction, comp)
    kidx = {k: i for i, k in enumerate(keys)}
    m = len(keys)

    def row_of(x: Tuple[int, ...]) -> Dict[int, Fraction]:
        row: Dict[int, Fraction] = defaultdict(Fraction)
        for u, v in E:
            for (c, d), p in K[(x[u], x[v])].items():
                y = list(x)
                y[u] = c
                y[v] = d
                row[kidx[key_by_state[tuple(y)]]] += invE * p
        return {j: p for j, p in row.items() if p != 0}

    Qrows: List[Dict[int, Fraction]] = []
    for key in keys:
        states = groups[key]
        representative = states[0]
        row = row_of(representative)
        # Exact strong-lumpability check over every labeled state in the orbit.
        for x in states[1:]:
            if row_of(x) != row:
                raise AssertionError(f"lumpability failure for orbit {key}")
        Qrows.append(row)

    # Orbit metadata (all are invariant under the declared law symmetry group).
    orbit_size: List[int] = []
    orbit_hetero: List[bool] = []
    orbit_disagreement: List[Fraction] = []
    orbit_spatial: List[Fraction] = []
    orbit_self_loop: List[Fraction] = []
    for key in keys:
        states = groups[key]
        rep = states[0]
        orbit_size.append(len(states))
        orbit_hetero.append(any(len(set(x)) > 1 for x in states))
        disagree = Fraction(
            sum(1 for u, v in E if rep[u] != rep[v]), len(E)
        )
        k = sum(rep)
        baseline = Fraction(2 * k * (n - k), n * (n - 1))
        spatial = disagree - baseline
        if interaction == "complete" and spatial != 0:
            raise AssertionError("complete-graph spatial order must be 0")
        orbit_disagreement.append(disagree)
        orbit_spatial.append(spatial)
        sl = Fraction(0)
        for u, v in E:
            sl += invE * K[(rep[u], rep[v])].get((rep[u], rep[v]), Fraction(0))
        orbit_self_loop.append(sl)

    orbit_uniform_mass = [Fraction(sz, 2 ** n) for sz in orbit_size]
    return {
        "n": n,
        "interaction": interaction,
        "E": E,
        "comp": comp,
        "keys": keys,
        "kidx": kidx,
        "key_by_state": key_by_state,
        "groups": groups,
        "Qrows": Qrows,
        "orbit_size": orbit_size,
        "orbit_hetero": orbit_hetero,
        "orbit_disagreement": orbit_disagreement,
        "orbit_spatial": orbit_spatial,
        "orbit_self_loop": orbit_self_loop,
        "orbit_uniform_mass": orbit_uniform_mass,
    }


def sink_sccs(Qrows: Sequence[Dict[int, Fraction]]) -> List[List[int]]:
    m = len(Qrows)
    adj = [list(row.keys()) for row in Qrows]
    index = 0
    indices = [-1] * m
    low = [0] * m
    on_stack = [False] * m
    stack: List[int] = []
    comps: List[List[int]] = []

    def strongconnect(v: int) -> None:
        nonlocal index
        indices[v] = index
        low[v] = index
        index += 1
        stack.append(v)
        on_stack[v] = True
        for w in adj[v]:
            if indices[w] == -1:
                strongconnect(w)
                low[v] = min(low[v], low[w])
            elif on_stack[w]:
                low[v] = min(low[v], indices[w])
        if low[v] == indices[v]:
            comp: List[int] = []
            while True:
                w = stack.pop()
                on_stack[w] = False
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    import sys

    sys.setrecursionlimit(max(10000, 10 * m + 1000))
    for v in range(m):
        if indices[v] == -1:
            strongconnect(v)
    cid = {v: i for i, comp in enumerate(comps) for v in comp}
    sinks: List[List[int]] = []
    for i, comp in enumerate(comps):
        closed = True
        for v in comp:
            for w in adj[v]:
                if cid[w] != i:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            sinks.append(comp)
    sinks.sort()
    return sinks


def solve_exact(A: List[List[Fraction]], b: List[Fraction]) -> List[Fraction]:
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        pivot = None
        for r in range(col, n):
            if M[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            raise AssertionError("singular exact linear system")
        if pivot != col:
            M[col], M[pivot] = M[pivot], M[col]
        pv = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= pv
        for r in range(n):
            if r != col and M[r][col] != 0:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def stationary_exact(Qrows: Sequence[Dict[int, Fraction]], C: Sequence[int]) -> List[Fraction]:
    C = list(C)
    m = len(C)
    if m == 1:
        pi = [Fraction(1)]
    else:
        A: List[List[Fraction]] = []
        b: List[Fraction] = []
        # m-1 stationarity equations for coordinates j=0..m-2.
        for j in range(m - 1):
            row = []
            for i in range(m):
                val = Qrows[C[i]].get(C[j], Fraction(0))
                if i == j:
                    val -= 1
                row.append(val)
            A.append(row)
            b.append(Fraction(0))
        A.append([Fraction(1)] * m)
        b.append(Fraction(1))
        pi = solve_exact(A, b)
    # Exact residual and sign checks.
    if sum(pi) != 1 or any(p < 0 for p in pi):
        raise AssertionError(f"invalid stationary distribution {pi}")
    for j in range(m):
        lhs = sum(pi[i] * Qrows[C[i]].get(C[j], Fraction(0)) for i in range(m))
        if lhs != pi[j]:
            raise AssertionError("stationary residual nonzero")
    return pi


def reachable_orbits(Qrows, starts: Sequence[int]) -> set:
    seen = set(starts)
    frontier = list(starts)
    while frontier:
        v = frontier.pop()
        for w in Qrows[v]:
            if w not in seen:
                seen.add(w)
                frontier.append(w)
    return seen


def absorption_probs(Qrows, sinks, init_mass: Dict[int, Fraction]) -> List[Fraction]:
    """Exact absorption probabilities into each sink SCC from an initial orbit law."""
    m = len(Qrows)
    sink_of = {}
    for ci, C in enumerate(sinks):
        for v in C:
            sink_of[v] = ci
    transient_all = [v for v in range(m) if v not in sink_of]
    reach = reachable_orbits(Qrows, list(init_mass.keys()))
    transient = [v for v in transient_all if v in reach]
    t_index = {v: i for i, v in enumerate(transient)}
    probs: List[Fraction] = []
    if transient:
        size = len(transient)
        A = [[Fraction(0) for _ in range(size)] for _ in range(size)]
        for i, v in enumerate(transient):
            A[i][i] += 1
            for w, p in Qrows[v].items():
                if w in t_index:
                    A[i][t_index[w]] -= p
        for ci, C in enumerate(sinks):
            if not any(v in reach for v in C):
                probs.append(Fraction(0))
                continue
            Cset = set(C)
            b = []
            for v in transient:
                b.append(sum(p for w, p in Qrows[v].items() if w in Cset))
            h = solve_exact(A, b)
            if any(x < 0 or x > 1 for x in h):
                raise AssertionError("absorption probability out of [0,1]")
            p_total = Fraction(0)
            for v, mass in init_mass.items():
                if v in Cset:
                    p_total += mass
                elif v in t_index:
                    p_total += mass * h[t_index[v]]
            probs.append(p_total)
    else:
        for C in sinks:
            Cset = set(C)
            probs.append(sum(mass for v, mass in init_mass.items() if v in Cset))
    if sum(probs) != 1 or any(p < 0 for p in probs):
        raise AssertionError(f"absorption probabilities do not sum to 1: {probs}")
    return probs


def discover_world(card: Dict) -> Dict:
    n = int(card["n"])
    interaction = card["interaction"]
    K = parse_kernel(card)
    qc = quotient_chain(n, interaction, K)
    Qrows = qc["Qrows"]
    keys = qc["keys"]
    orbit_size = qc["orbit_size"]
    orbit_hetero = qc["orbit_hetero"]
    orbit_spatial = qc["orbit_spatial"]
    orbit_disagreement = qc["orbit_disagreement"]
    orbit_self_loop = qc["orbit_self_loop"]
    orbit_uniform = qc["orbit_uniform_mass"]
    m = len(keys)

    sinks = sink_sccs(Qrows)
    sink_records = []
    for C in sinks:
        Cset = set(C)
        micro_frozen = all(orbit_self_loop[i] == 1 for i in C)
        macro_frozen = all(Qrows[i].get(i, Fraction(0)) == 1 for i in C)
        heterogeneous = any(orbit_hetero[i] for i in C)
        stype = ("frozen" if micro_frozen else "active") + "_" + (
            "heterogeneous" if heterogeneous else "homogeneous"
        )
        pi = stationary_exact(Qrows, C)
        mean_spatial = sum(pi[k] * orbit_spatial[C[k]] for k in range(len(C)))
        mean_disagree = sum(pi[k] * orbit_disagreement[C[k]] for k in range(len(C)))
        mean_hetero_mass = sum(pi[k] for k in range(len(C)) if orbit_hetero[C[k]])
        sink_records.append(
            {
                "orbits": C,
                "type": stype,
                "micro_frozen": micro_frozen,
                "macro_frozen": macro_frozen,
                "heterogeneous": heterogeneous,
                "stationary": pi,
                "mean_spatial": mean_spatial,
                "mean_disagree": mean_disagree,
                "mean_hetero_mass": mean_hetero_mass,
                "total_states": sum(orbit_size[i] for i in C),
            }
        )

    all0_key = qc["key_by_state"][(0,) * n]
    all0_idx = qc["kidx"][all0_key]
    inits_mass = {
        "iid_uniform": {i: orbit_uniform[i] for i in range(m)},
        "all0": {all0_idx: Fraction(1)},
    }
    init_profiles = {}
    for init_name, init_mass in inits_mass.items():
        absorb = absorption_probs(Qrows, sinks, init_mass)
        by_type = {
            "frozen_homogeneous": Fraction(0),
            "frozen_heterogeneous": Fraction(0),
            "active_homogeneous": Fraction(0),
            "active_heterogeneous": Fraction(0),
        }
        type_counts = {k: 0 for k in by_type}
        total_sizes = []
        macro_frozen_prob = Fraction(0)
        stationary_mixture: Dict[int, Fraction] = defaultdict(Fraction)
        for ci, rec in enumerate(sink_records):
            p = absorb[ci]
            if p == 0:
                continue
            by_type[rec["type"]] += p
            type_counts[rec["type"]] += 1
            total_sizes.append(rec["total_states"])
            if rec["macro_frozen"]:
                macro_frozen_prob += p
            for k, orb in enumerate(rec["orbits"]):
                stationary_mixture[orb] += p * rec["stationary"][k]
        if sum(by_type.values()) != 1:
            raise AssertionError("type probabilities do not sum to 1")
        expected_spatial = sum(
            stationary_mixture[i] * orbit_spatial[i] for i in range(m)
        )
        expected_hetero_mass = sum(
            stationary_mixture[i] for i in range(m) if orbit_hetero[i]
        )
        expected_disagree = sum(
            stationary_mixture[i] * orbit_disagreement[i] for i in range(m)
        )
        tv = sum(
            abs(stationary_mixture.get(i, Fraction(0)) - orbit_uniform[i])
            for i in range(m)
        ) / 2
        frozen_prob = by_type["frozen_homogeneous"] + by_type["frozen_heterogeneous"]
        active_prob = by_type["active_homogeneous"] + by_type["active_heterogeneous"]
        active_hetero_prob = by_type["active_heterogeneous"]
        spatial_pos = expected_spatial > 0
        spatial_zero = expected_spatial == 0
        spatial_neg = expected_spatial < 0
        init_profiles[init_name] = {
            "reachable_sink_scc_count": len(total_sizes),
            "reachable_sink_type_counts": type_counts,
            "reachable_sink_total_state_sizes": sorted(total_sizes),
            "absorbed_by_type": {k: frac_s(v) for k, v in by_type.items()},
            "expected_spatial_order": frac_s(expected_spatial),
            "expected_heterogeneity_mass": frac_s(expected_hetero_mass),
            "expected_disagreement": frac_s(expected_disagree),
            "stationary_tv_from_uniform": frac_s(tv),
            "frozen_probability": frac_s(frozen_prob),
            "active_probability": frac_s(active_prob),
            "macro_frozen_probability": frac_s(macro_frozen_prob),
            "uniform_stationary": tv == 0,
            "active_uniform_stationary": active_prob > 0 and tv == 0,
            "micro_active_positive": active_prob > 0,
            "spatial_order_positive": spatial_pos,
            "spatial_order_zero": spatial_zero,
            "spatial_order_negative": spatial_neg,
            "multi_sink_reachable": len(total_sizes) > 1,
            "frozen_only": active_prob == 0,
            "active_heterogeneous_probability_positive": active_hetero_prob > 0,
            "nonuniform_active_heterogeneous": active_hetero_prob > 0 and tv > 0,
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


def read_json(path: Path):
    return json.loads(path.read_text())


def observer_commit(public_dir: Path, out_dir: Path) -> Dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    worlds_path = public_dir / "worlds.json"
    calibration_path = public_dir / "calibration.json"
    payload = read_json(worlds_path)

    # Optional calibration check on the two hand-designed public calibration worlds.
    calibration_check = []
    if calibration_path.exists():
        cal = read_json(calibration_path)
        for w in cal["worlds"]:
            got = discover_world(w)
            expected = w.get("expected_coarse", {})
            ok = True
            for init_name, exp_fields in expected.items():
                prof = got["inits"][init_name]
                for field, val in exp_fields.items():
                    if field == "expected_spatial_order":
                        actual = prof["expected_spatial_order"]
                    elif field in got:
                        actual = got[field]
                    else:
                        actual = prof[field]
                    if actual != val:
                        ok = False
            calibration_check.append({"id": w["id"], "ok": ok})
            if not ok:
                raise AssertionError(f"calibration check failed for {w['id']}")

    predictions = {}
    scored_cards = 0
    for card in payload["worlds"]:
        if card.get("split") != "query":
            continue
        predictions[card["id"]] = discover_world(card)
        scored_cards += 1

    pred_text = json.dumps({"predictions": predictions}, indent=2, sort_keys=True) + "\n"
    (out_dir / "predictions.json").write_text(pred_text)
    commitment = {
        "role": "observer_measurement",
        "protocol": "round2_c1_blinded_homogeneous_rule_search",
        "observer_module": "observer.py",
        "public_worlds_sha256": hashlib.sha256(worlds_path.read_bytes()).hexdigest(),
        "public_calibration_sha256": hashlib.sha256(calibration_path.read_bytes()).hexdigest(),
        "predictions_sha256": hashlib.sha256(pred_text.encode("utf-8")).hexdigest(),
        "scored_query_card_count": scored_cards,
        "train_card_count_ignored": sum(
            1 for w in payload["worlds"] if w.get("split") == "train"
        ),
        "public_input_only": True,
        "stdlib_only": True,
        "calibration_checks": calibration_check,
        "measurement_fields": [
            "orbit_count",
            "sink_scc_count",
            "law_group_order",
            "state_symmetry_order",
            "reachable_sink_scc_count",
            "reachable_sink_type_counts",
            "reachable_sink_total_state_sizes",
            "absorbed_by_type",
            "expected_spatial_order",
            "expected_heterogeneity_mass",
            "expected_disagreement",
            "stationary_tv_from_uniform",
            "frozen_probability",
            "active_probability",
            "macro_frozen_probability",
            "uniform_stationary",
            "active_uniform_stationary",
            "micro_active_positive",
            "spatial_order_positive",
            "spatial_order_zero",
            "spatial_order_negative",
            "multi_sink_reachable",
            "frozen_only",
            "active_heterogeneous_probability_positive",
            "nonuniform_active_heterogeneous",
        ],
    }
    (out_dir / "commitment.json").write_text(
        json.dumps(commitment, indent=2, sort_keys=True) + "\n"
    )
    return commitment


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--public-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()
    commitment = observer_commit(Path(args.public_dir), Path(args.out_dir))
    print(json.dumps(commitment, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
