"""Matched controls, shuffles, ablations and the open-ended family."""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import model, observers
from .model import RAW, Event


# ---------------------------------------------------------------------------
# Computation control: supplied finite Mealy transducer
# ---------------------------------------------------------------------------

MEALY_STATES = (0, 1, 2, 3)
MEALY_INPUTS = ("a", "b")
MEALY_DELTA = {
    0: {"a": 1, "b": 0},
    1: {"a": 2, "b": 0},
    2: {"a": 3, "b": 2},
    3: {"a": 0, "b": 2},
}
MEALY_LAMBDA = {
    0: {"a": 0, "b": 1},
    1: {"a": 1, "b": 1},
    2: {"a": 0, "b": 0},
    3: {"a": 1, "b": 0},
}


def _mealy_out(q: int, word: str) -> Tuple[int, ...]:
    out: List[int] = []
    for c in word:
        out.append(MEALY_LAMBDA[q][c])
        q = MEALY_DELTA[q][c]
    return tuple(out)


def _mealy_end(q: int, word: str) -> int:
    for c in word:
        q = MEALY_DELTA[q][c]
    return q


def mealy_control(max_trace_length: int = 10) -> Dict[str, object]:
    """A supplied 4-state Mealy machine: computation without accumulation.

    All transition structure and output symbols are supplied by the machine
    definition; no organization is constructed.  We enumerate exact residual
    output maps and exact distinct I/O traces by input length.  Trace counts can
    grow unboundedly with input length even when the state/residual capacity is
    bounded and no new outcome symbol ever appears.
    """
    # Residual functions: identify state q by its total output map.  For this
    # machine a single input symbol already distinguishes all four states.
    single_input_maps: Dict[Tuple[int, ...], List[int]] = defaultdict(list)
    for q in MEALY_STATES:
        single_input_maps[tuple(_mealy_out(q, c) for c in MEALY_INPUTS)].append(q)

    # Longer-word residual signatures (exact check that no merge occurs).
    residual_partitions_by_length: Dict[str, List[List[int]]] = {}
    for L in range(1, 5):
        buckets: Dict[Tuple[Tuple[int, ...], ...], List[int]] = {}
        for q in MEALY_STATES:
            sig = tuple(
                _mealy_out(q, "".join(w))
                for w in product(MEALY_INPUTS, repeat=L)
            )
            buckets.setdefault(sig, []).append(q)
        residual_partitions_by_length[str(L)] = list(buckets.values())

    # Reachable-state residual capacity from each starting state.
    residual_func3: Dict[int, Tuple[Tuple[Tuple[int, ...], ...], ...]] = {}
    for q in MEALY_STATES:
        seen = {q}
        frontier = [q]
        while frontier:
            u = frontier.pop()
            for c in MEALY_INPUTS:
                v = MEALY_DELTA[u][c]
                if v not in seen:
                    seen.add(v)
                    frontier.append(v)
        funcs = set()
        for s in seen:
            sig = tuple(
                _mealy_out(s, "".join(w))
                for w in product(MEALY_INPUTS, repeat=3)
            )
            funcs.add(sig)
        residual_func3[q] = tuple(funcs)

    trace_counts: Dict[str, int] = {}
    for L in range(0, max_trace_length + 1):
        traces = {
            _mealy_out(0, "".join(w))
            for w in product(MEALY_INPUTS, repeat=L)
        }
        trace_counts[str(L)] = len(traces)

    return {
        "model": "supplied Mealy machine M4",
        "states": list(MEALY_STATES),
        "input_alphabet": list(MEALY_INPUTS),
        "output_alphabet": [0, 1],
        "delta": {str(k): dict(v) for k, v in MEALY_DELTA.items()},
        "lambda": {str(k): dict(v) for k, v in MEALY_LAMBDA.items()},
        "single_input_output_maps": {
            repr(k): v for k, v in single_input_maps.items()
        },
        "distinct_residual_functions": len(single_input_maps),
        "residual_partitions_by_input_length": residual_partitions_by_length,
        "residual_capacity_by_start_state": {
            str(q): len(funcs) for q, funcs in residual_func3.items()
        },
        "distinct_io_traces_by_input_length": trace_counts,
        "trace_counts_unbounded_in_input_length": trace_counts[str(max_trace_length)]
        > trace_counts["1"],
        "capacity_bounded": len(single_input_maps) == 4,
        "no_new_output_symbols": True,
        "no_construction_cost_reduction": True,
        "signature": {
            "reach_expansion": 0,
            "construction_cost_gain": 0,
            "novel_transformation_outcomes": 0,
            "capacity_gain": 0,
            "capacity_ceiling_residual_functions": 4,
            "computation_present": True,
            "cumulative_organization": False,
            "note": (
                "all states strongly connected; residual-function repertoire is "
                "identical (4) from every state; I/O trace count growth with input "
                "length is an observer/input artifact, not new outcomes or capacity"
            ),
        },
    }


# ---------------------------------------------------------------------------
# Dependency-rewire shuffle
# ---------------------------------------------------------------------------

def _orbit_from_one(f: Sequence[int], K: int) -> List[int]:
    """Reachable type set from seed type 1 under a shuffled lift map f.

    ``f[t-1]`` is the output type written by the lift rule whose catalyst is t,
    for t=1..K-1.  Starting from a single type 1, reachable types are the orbit
    of 1, stopping when type K is reached (no lift rule for K) or a type repeats.
    """
    seen: Set[int] = set()
    orbit: List[int] = [1]
    seen.add(1)
    t = 1
    while t != K and 1 <= t < K:
        nxt = f[t - 1]
        if nxt in seen:
            break
        seen.add(nxt)
        orbit.append(nxt)
        t = nxt
    return orbit


def dependency_orbit_stats(K: int) -> Dict[str, object]:
    """Exhaustively enumerate all K^(K-1) one-outcome lift-map rewires.

    Types count, lift-rule count (K-1), seed type (1) and one output per rule
    are held fixed; only the dependency target mapping is shuffled.  For K>=3
    a full-coverage map must visit all K types before stopping; the exact count
    is (K-2)! and the fraction among all maps is (K-2)! / K^(K-1).
    """
    hist: Counter = Counter()
    full = 0
    injective = 0
    injective_full = 0
    examples: List[List[int]] = []
    for f in product(range(1, K + 1), repeat=K - 1):
        orbit = _orbit_from_one(f, K)
        hist[len(orbit)] += 1
        if len(orbit) == K:
            full += 1
            if len(examples) < 3:
                examples.append(list(f))
        if sorted(f) == list(range(2, K + 1)):
            injective += 1
            if len(orbit) == K:
                injective_full += 1
    total = K ** (K - 1)
    return {
        "K": K,
        "site_assumption": f"n >= {K} (path room for full chain)",
        "total_maps": total,
        "full_coverage_count": full,
        "full_coverage_fraction": str(Fraction(full, total)),
        "orbit_length_histogram": {str(k): hist[k] for k in sorted(hist)},
        "injective_maps": injective,
        "injective_full_coverage": injective_full,
        "full_coverage_examples": examples,
        "analytic_full_count": None if K < 3 else _factorial(K - 2),
    }


def _factorial(n: int) -> int:
    out = 1
    for i in range(2, n + 1):
        out *= i
    return out


# ---------------------------------------------------------------------------
# Matched-count / placement / reflection controls
# ---------------------------------------------------------------------------

def same_multiset_effect_variation(
    n: int = 5, K: int = 4, mode: str = "cumulative", limit: int = 8
) -> Dict[str, object]:
    """Reachable states with equal type multisets but different effect sets."""
    s0 = (RAW,) * n
    dist = model.bfs(s0, n, K, mode)
    groups: Dict[Tuple[int, ...], Set[Tuple[int, ...]]] = defaultdict(set)
    for s, dd in dist.items():
        multiset = tuple(sorted(v for v in s if v != RAW))
        groups[multiset].add(tuple(sorted(model.effect_values(s, n, K, mode))))
    variable = {m: effs for m, effs in groups.items() if len(effs) > 1}
    witnesses = []
    for ms, effs in sorted(variable.items()):
        states_by_eff: Dict[Tuple[int, ...], Tuple[Tuple[int, ...], int]] = {}
        for s, dd in dist.items():
            if tuple(sorted(v for v in s if v != RAW)) != ms:
                continue
            eff = tuple(sorted(model.effect_values(s, n, K, mode)))
            if eff not in states_by_eff:
                states_by_eff[eff] = (s, dd)
        ordered = sorted(states_by_eff.items(), key=lambda kv: (len(kv[0]), kv[1][0]))
        lo, hi = ordered[0], ordered[-1]
        witnesses.append(
            {
                "multiset": list(ms),
                "state_low_effect": list(lo[1][0]),
                "cost_low_effect": lo[1][1],
                "effect_low": list(lo[0]),
                "state_high_effect": list(hi[1][0]),
                "cost_high_effect": hi[1][1],
                "effect_high": list(hi[0]),
            }
        )
    return {
        "n": n,
        "K": K,
        "mode": mode,
        "reachable_states": len(dist),
        "multisets_with_effect_variation": len(variable),
        "witnesses": witnesses[:limit],
    }


def reflection_invariance_check(
    n: int = 5, K: int = 4, mode: str = "cumulative"
) -> Dict[str, object]:
    """Path reversal is an automorphism; exact measures must be invariant."""
    state = model.chain_state(min(3, n), n)
    rev = tuple(reversed(state))
    d1 = model.bfs(state, n, K, mode)
    d2 = model.bfs(rev, n, K, mode)
    eff1 = model.effect_values(state, n, K, mode)
    eff2 = model.effect_values(rev, n, K, mode)
    nov1 = model.novel_outcomes(state, n, K, mode)
    nov2 = model.novel_outcomes(rev, n, K, mode)
    return {
        "state": list(state),
        "reversed_state": list(rev),
        "reachable_counts_equal": len(d1) == len(d2),
        "effect_values_equal": eff1 == eff2,
        "novel_outcomes_equal": nov1 == nov2,
        "profiles_bundle_counts_equal": len(
            observers.profile_set(state, 2, n, K, mode, "bundle")
        )
        == len(observers.profile_set(rev, 2, n, K, mode, "bundle")),
        "recovery_cost_multiset_equal": sorted(
            (r["repair_exact"] for r in model.recovery_rows(state, n, K, mode)),
            key=lambda v: (v is None, v),
        )
        == sorted(
            (r["repair_exact"] for r in model.recovery_rows(rev, n, K, mode)),
            key=lambda v: (v is None, v),
        ),
    }


# ---------------------------------------------------------------------------
# Retention/consumption ablation
# ---------------------------------------------------------------------------

def retention_ablation_study(n: int = 6, K: int = 5) -> Dict[str, object]:
    s0 = (RAW,) * n
    d_cum = model.bfs(s0, n, K, "cumulative")
    d_ret = model.bfs(s0, n, K, "retention_ablation")

    breadth_rows = []
    for k in range(1, K + 1):
        wanted = set(range(1, k + 1))
        cum_dist, cum_witness, _ = model.simultaneous_cost(wanted, n, K, "cumulative")
        ret_dist, ret_witness, _ = model.simultaneous_cost(
            wanted, n, K, "retention_ablation"
        )
        ch = model.chain_state(k, n)
        cum_rec = model.recovery_rows(ch, n, K, "cumulative")
        ret_rec = (
            model.recovery_rows(ret_witness, n, K, "retention_ablation")
            if ret_witness is not None
            else []
        )
        breadth_rows.append(
            {
                "k_types": k,
                "cumulative_breadth_cost": cum_dist,
                "cumulative_chain_state": list(ch),
                "cumulative_max_repair_cost": max(
                    (r["repair_exact"] for r in cum_rec if r["repair_exact"] is not None),
                    default=None,
                ),
                "retention_breadth_cost": ret_dist,
                "retention_witness": list(ret_witness) if ret_witness else None,
                "retention_max_repair_cost": max(
                    (r["repair_exact"] for r in ret_rec if r["repair_exact"] is not None),
                    default=None,
                ),
            }
        )

    # Single retained product in the ablation can still extend one step cheaply
    # (and even shows the same one-step novel outcome), but cannot retain breadth.
    single_product_rows = []
    for k in range(1, K):
        ret_state = tuple([k] + [RAW] * (n - 1))
        if ret_state not in d_ret:
            continue
        dist_to_next, _, _ = model.shortest_to_type(
            ret_state, k + 1, n, K, "retention_ablation"
        )
        raw_to_next, _, _ = model.shortest_to_type(s0, k + 1, n, K, "retention_ablation")
        ch = model.chain_state(k, n)
        sustained_ret = observers.sustained_novel_outcomes(
            ret_state, 1, n, K, "retention_ablation"
        )
        sustained_cum = observers.sustained_novel_outcomes(
            ch, 1, n, K, "cumulative"
        )
        single_product_rows.append(
            {
                "k": k,
                "retention_state_one_type": list(ret_state),
                "retention_cost_to_state": d_ret[ret_state],
                "retention_next_type_cost": dist_to_next,
                "retention_raw_next_type_cost": raw_to_next,
                "retention_next_step_gain": raw_to_next - dist_to_next,
                "retention_sustained_novel_b1": sustained_ret,
                "cumulative_chain_state": list(ch),
                "cumulative_sustained_novel_b1": sustained_cum,
                "cumulative_max_repair_cost": max(
                    (
                        r["repair_exact"]
                        for r in model.recovery_rows(ch, n, K, "cumulative")
                        if r["repair_exact"] is not None
                    ),
                    default=None,
                ),
            }
        )

    # Cost-conditioned simultaneous repertoire capacity.
    max_ret_depth = max(d_ret.values())
    capacity_by_cost = []
    for budget in range(1, min(15, max_ret_depth) + 1):
        cum_states = [s for s, dd in d_cum.items() if dd <= budget]
        ret_states = [s for s, dd in d_ret.items() if dd <= budget]
        capacity_by_cost.append(
            {
                "budget": budget,
                "cumulative_max_distinct": max(
                    (len(model.present_types(s)) for s in cum_states), default=0
                ),
                "retention_max_distinct": max(
                    (len(model.present_types(s)) for s in ret_states), default=0
                ),
            }
        )

    return {
        "n": n,
        "K": K,
        "cumulative_reachable_states": len(d_cum),
        "retention_reachable_states": len(d_ret),
        "breadth_and_repair": breadth_rows,
        "single_product_vs_chain": single_product_rows,
        "capacity_by_construction_budget": capacity_by_cost,
        "findings": {
            "single_next_step_cost_gain_identical": all(
                r["retention_next_step_gain"] == r["k"]
                for r in single_product_rows
            ),
            "sustained_novelty_separates_consumption": all(
                r["retention_sustained_novel_b1"] == [] for r in single_product_rows
            )
            and all(
                r["cumulative_sustained_novel_b1"] == [r["k"] + 1]
                for r in single_product_rows
            ),
            "breadth_cost_cumulative_linear": [
                r["cumulative_breadth_cost"] for r in breadth_rows
            ],
            "breadth_cost_retention_triangular": [
                r["retention_breadth_cost"] for r in breadth_rows
            ],
            "cumulative_repair_all_one": all(
                all(
                    row["repair_exact"] == 1
                    for row in model.recovery_rows(
                        model.chain_state(k, n), n, K, "cumulative"
                    )
                )
                for k in range(1, K + 1)
            ),
        },
    }


# ---------------------------------------------------------------------------
# Open-ended family and finite saturation
# ---------------------------------------------------------------------------

def open_ended_family(d_max: int = 6) -> Dict[str, object]:
    """Parameter family of cumulative worlds with increasing declared depth.

    For depth d use n = K = d+2 sites/types.  The chain 1..d is reachable in d
    events.  It unlocks novel outcome d+1 in one further event although raw
    requires d+1 events for that type.  All quantities below are exact BFS
    values; the induction proof of the general family is recorded in
    ``report.md`` and checked for the finite prefix here.
    """
    rows: List[Dict[str, object]] = []
    s0 = None
    for d in range(1, d_max + 1):
        n = d + 2
        K = d + 2
        s0 = (RAW,) * n
        dist0 = model.bfs(s0, n, K, "cumulative")
        ch = model.chain_state(d, n)
        dist_ch = model.bfs(ch, n, K, "cumulative")
        nxt_cost, nxt_witness, nxt_path = model.shortest_to_type(
            ch, d + 1, n, K, "cumulative"
        )
        raw_cost, _, _ = model.shortest_to_type(s0, d + 1, n, K, "cumulative")
        new_b1 = observers.new_target_types_within(ch, 1, n, K, "cumulative")
        new_b2 = observers.new_target_types_within(ch, 2, n, K, "cumulative")
        sust_b1 = observers.sustained_novel_outcomes(ch, 1, n, K, "cumulative")
        maxlev_b1 = observers.max_level_within(ch, 1, n, K, "cumulative")
        raw_maxlev_b1 = observers.max_level_within(s0, 1, n, K, "cumulative")
        breadth_cost, _, _ = model.simultaneous_cost(
            range(1, d + 2), n, K, "cumulative"
        )
        rows.append(
            {
                "depth_d": d,
                "n": n,
                "K": K,
                "reachable_states_from_raw": len(dist0),
                "chain_state": list(ch),
                "chain_cost_from_raw": dist0[ch],
                "next_type": d + 1,
                "next_type_cost_from_chain": nxt_cost,
                "next_type_cost_from_raw": raw_cost,
                "construction_cost_gain": raw_cost - nxt_cost,
                "chain_effect": sorted(model.effect_values(ch, n, K, "cumulative")),
                "chain_novel_outcomes": sorted(
                    model.novel_outcomes(ch, n, K, "cumulative")
                ),
                "new_targets_within_b1": new_b1,
                "new_targets_within_b2": new_b2,
                "sustained_novel_b1": sust_b1,
                "max_level_within_b1": maxlev_b1,
                "raw_max_level_within_b1": raw_maxlev_b1,
                "frontier_capacity_gain_b1": maxlev_b1 - raw_maxlev_b1,
                "simultaneous_breadth_cost_types_1_to_d_plus_1": breadth_cost,
                "witness_path": [
                    {
                        "kind": ev.kind,
                        "target": ev.target,
                        "written": ev.written,
                        "neighbor": ev.neighbor,
                    }
                    for ev in nxt_path
                ],
                "reachable_from_chain": len(dist_ch),
            }
        )
    return {
        "rows": rows,
        "family_claim": {
            "statement": (
                "For every depth d >= 1, in the cumulative world with n=K>=d+1 "
                "sites, the chain 1..d is reachable in d constructive events; "
                "type d+1 then costs 1 additional event from the chain versus "
                "d+1 from all-raw, so cost gain = d; the chain also unlocks a "
                "novel one-step outcome outside the primitive set and raises "
                "the fixed-budget frontier by d."
            ),
            "scope": (
                "domain-relative: the lift schema is uniform in the type index "
                "but the growing alphabet K is declared.  A fixed finite "
                "alphabet strictly saturates (see fixed_saturation)."
            ),
        },
    }


def fixed_saturation(n: int = 6, K: int = 5) -> Dict[str, object]:
    """Finite cumulative world reaches an outcome/capacity ceiling at type K."""
    s0 = (RAW,) * n
    dist0 = model.bfs(s0, n, K, "cumulative")
    rows = []
    for d in range(1, min(n, K) + 1):
        ch = model.chain_state(d, n)
        if ch not in dist0:
            continue
        rows.append(
            {
                "depth_d": d,
                "chain_state": list(ch),
                "cost_from_raw": dist0[ch],
                "effect_values": sorted(model.effect_values(ch, n, K, "cumulative")),
                "novel_outcomes": sorted(
                    model.novel_outcomes(ch, n, K, "cumulative")
                ),
                "new_targets_within_b1": observers.new_target_types_within(
                    ch, 1, n, K, "cumulative"
                ),
                "max_level_within_b1": observers.max_level_within(
                    ch, 1, n, K, "cumulative"
                ),
            }
        )
    return {
        "n": n,
        "K": K,
        "rows": rows,
        "saturates": len(rows) == K
        and rows[-1]["novel_outcomes"] == []
        and rows[-1]["new_targets_within_b1"] == [],
        "note": (
            "after the top declared type is reached no non-primitive one-step "
            "outcome remains; capacity is bounded by the fixed alphabet/sites"
        ),
    }


# ---------------------------------------------------------------------------
# Signature row builders for the five phenomena
# ---------------------------------------------------------------------------

def cumulative_signature(n: int = 6, K: int = 5, k: int = 3) -> Dict[str, object]:
    s0 = (RAW,) * n
    ch = model.chain_state(k, n)
    cp = model.copies_state(k, n)
    cost_rows = observers.cost_profile_vs_raw(ch, n, K, "cumulative")
    next_row = next(r for r in cost_rows if r["target_type"] == k + 1)
    return {
        "world": {"n": n, "K": K, "mode": "cumulative"},
        "representative_state": list(ch),
        "representative_cost_from_raw": model.bfs(s0, n, K, "cumulative")[ch],
        "matched_copies_state": list(cp),
        "matched_copies_cost_from_raw": model.bfs(s0, n, K, "cumulative")[cp],
        "reach_expansion_b1_vs_copies": observers.behavior_expansion(
            ch, cp, 1, n, K, "cumulative"
        ),
        "cost_profile": cost_rows,
        "target_next_cost_gain": next_row,
        "effect": observers.effect_breadth(ch, n, K, "cumulative"),
        "sustained_novel_b1": observers.sustained_novel_outcomes(
            ch, 1, n, K, "cumulative"
        ),
        "frontier_capacity_b1": observers.frontier_capacity_gain(
            ch, 1, n, K, "cumulative"
        ),
        "max_distinct_within_b1": observers.max_distinct_types_within(
            ch, 1, n, K, "cumulative"
        ),
        "dissipation_repair": model.recovery_rows(ch, n, K, "cumulative"),
    }


def replication_signature(n: int = 6, K: int = 5, k: int = 3) -> Dict[str, object]:
    s0 = (RAW,) * n
    cp = model.copies_state(k, n)
    dist = model.bfs(s0, n, K, "replication")
    return {
        "world": {"n": n, "K": K, "mode": "replication"},
        "max_copies_observable": n,
        "reachable_states_from_raw": len(dist),
        "representative_state": list(cp),
        "representative_cost_from_raw": dist[cp],
        "effect": observers.effect_breadth(cp, n, K, "replication"),
        "max_distinct_types": max(
            (len(model.present_types(s)) for s in dist), default=0
        ),
        "cost_to_type_2_or_higher": observers.cost_profile_vs_raw(
            cp, n, K, "replication", targets=range(2, K + 1)
        ),
        "frontier_capacity_b1": observers.frontier_capacity_gain(
            cp, 1, n, K, "replication"
        ),
        "sustained_novel_b1": observers.sustained_novel_outcomes(
            cp, 1, n, K, "replication"
        ),
        "signature": {
            "counts_grow": True,
            "novel_transformation_outcomes": 0,
            "capacity_gain": 0,
            "construction_cost_gain_for_new_types": 0,
            "cumulative_organization": False,
        },
    }


def differentiation_signature(n: int = 6, K: int = 5, k: int = 3) -> Dict[str, object]:
    s0 = (RAW,) * n
    st = tuple(range(1, k + 1)) + (RAW,) * (n - k)
    dist = model.bfs(s0, n, K, "differentiation")
    return {
        "world": {"n": n, "K": K, "mode": "differentiation"},
        "reachable_states_from_raw": len(dist),
        "max_distinct_types_reachable": max(
            (len(model.present_types(s)) for s in dist), default=0
        ),
        "representative_state": list(st),
        "representative_cost_from_raw": dist[st],
        "effect": observers.effect_breadth(st, n, K, "differentiation"),
        "cost_profile_from_state": observers.cost_profile_vs_raw(
            st, n, K, "differentiation"
        ),
        "frontier_capacity_b1": observers.frontier_capacity_gain(
            st, 1, n, K, "differentiation"
        ),
        "sustained_novel_b1": observers.sustained_novel_outcomes(
            st, 1, n, K, "differentiation"
        ),
        "signature": {
            "diversity_high": True,
            "menu_supplied_by_primitive_rules": True,
            "construction_cost_gain": 0,
            "novel_transformation_outcomes": 0,
            "organization_enabled_capacity_gain": 0,
            "cumulative_organization": False,
        },
    }


def open_ended_signature(d: int = 4) -> Dict[str, object]:
    family = open_ended_family(d_max=d)
    row = family["rows"][-1]
    return {
        "depth_d": d,
        "row": row,
        "signature": {
            "construction_cost_gain": row["construction_cost_gain"],
            "novel_transformation_outcomes": len(row["sustained_novel_b1"]),
            "frontier_capacity_gain": row["frontier_capacity_gain_b1"],
            "reachable_new_targets_b1": row["new_targets_within_b1"],
            "scope": family["family_claim"]["scope"],
        },
    }
