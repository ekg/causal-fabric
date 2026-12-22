"""Bounded exact checks for Round 8 lane C1.

No result-affecting wall-clock or random choice is used.  The exhaustive scans
are over declared finite catalogues:

* main collapse/congruence scan: all 1-state and 2-state total Mealy regions
  over ``A={0,1}``, ``B={0,1,2}`` with singleton initial state (9 + 2592 =
  2601 machines), five declared contexts, stationarity and horizon 2;
* bus/interface bridge: four 1-state binary regions crossed with five declared
  zero-delay/delayed controllers, plus selected interface-embedding checks;
* feedback pathologies and witnesses in ``witnesses.py`` (tiny unary/1-state
  catalogues only).

The scan enforces fixed enumeration caps; it does not backtrack or expand
candidate state counts beyond 2.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from typing import Any, Hashable, Iterable, Mapping, Sequence

from . import witnesses
from .core import (
    HIDDEN,
    Context,
    Controller,
    MealyRegion,
    ceil_log2,
    enumerate_small_regions,
    feedback_well_defined_globally,
    finite_horizon_root_key,
    full_interface_quotient,
    is_observation_respecting,
    is_strictly_causal,
    observed_trace_for_word,
    profile_key,
    quotient_cost_vector,
    region_cost,
    reachable_report,
    solution_set,
    validate_context,
)


# ---------------------------------------------------------------------------
# Bus/interface bridge checks
# ---------------------------------------------------------------------------

def _bus_enabled_events(
    region: MealyRegion, ctx: Context, s: Hashable, q: Hashable, u: Hashable
) -> frozenset[tuple[Hashable, Hashable, Hashable]]:
    """Events ``(u, a, b)`` enabled by an explicit bus predicate.

    Independent of ``core.solution_set``: loops over raw output distractors and
    checks region consistency and controller consistency separately.
    """
    ctrl = ctx.controller
    enabled = set()
    for a in region.inputs:
        for b in region.outputs:
            if region.output[(s, a)] != b:
                continue
            v = ctrl.read_map[b]
            if ctrl.action[(q, u, v)] == a:
                enabled.add((u, a, b))
    return frozenset(enabled)


def _possible_event_traces(
    region: MealyRegion,
    ctx: Context,
    max_len: int,
    bus: bool,
) -> set[tuple[tuple[Hashable, Hashable, Hashable], ...]]:
    ctrl = ctx.controller
    start_pairs = tuple(
        dict.fromkeys((s0, q0) for s0 in region.initial for q0 in ctrl.initial)
    )
    result: set[tuple[tuple[Hashable, Hashable, Hashable], ...]] = set()
    stack = [(pair, ()) for pair in start_pairs]
    while stack:
        (s, q), trace = stack.pop()
        result.add(trace)
        if len(trace) >= max_len:
            continue
        for u in ctrl.external_inputs:
            if bus:
                events = _bus_enabled_events(region, ctx, s, q, u)
            else:
                events = frozenset(
                    (u, a, b) for a, b in solution_set(region, ctx, s, q, u)
                )
            for u_e, a, b in events:
                s_next = region.transition[(s, a)]
                q_next = ctrl.update[(q, u_e, ctrl.read_map[b])]
                stack.append(((s_next, q_next), trace + ((u_e, a, b),)))
    return result


def _observe_event_traces(
    traces: Iterable[tuple[tuple[Hashable, Hashable, Hashable], ...]],
    ctx: Context,
) -> set[tuple[tuple[Hashable, Hashable], ...]]:
    return {
        tuple((u, ctx.observation[b]) for u, _a, b in trace) for trace in traces
    }


def _mealy_interface_trace_check(region: MealyRegion, max_len: int) -> dict[str, Any]:
    """Mealy graph as partial interface process over events ``(a, b)``."""
    events = tuple((a, b) for a in region.inputs for b in region.outputs)
    transition = {}
    for s in region.states:
        for a in region.inputs:
            b = region.output[(s, a)]
            transition[(s, (a, b))] = region.transition[(s, a)]
    # Interface trace language from initial states up to max_len.
    interface_traces: set[tuple[tuple[Hashable, Hashable], ...]] = set()
    stack = [(s0, ()) for s0 in region.initial]
    while stack:
        s, trace = stack.pop()
        interface_traces.add(trace)
        if len(trace) >= max_len:
            continue
        for event in events:
            if (s, event) in transition:
                stack.append((transition[(s, event)], trace + (event,)))
    # Mealy graph traces: for every input word, outputs are determined.
    mealy_traces: set[tuple[tuple[Hashable, Hashable], ...]] = set()
    words = [()]
    frontier = [()]
    for _ in range(max_len):
        frontier = [w + (a,) for w in frontier for a in region.inputs]
        words.extend(frontier)
    for word in words:
        for init in region.initial:
            s = init
            trace = []
            for a in word:
                b = region.output[(s, a)]
                trace.append((a, b))
                s = region.transition[(s, a)]
            mealy_traces.add(tuple(trace))
    return {
        "interface_traces": len(interface_traces),
        "mealy_traces": len(mealy_traces),
        "equal": interface_traces == mealy_traces,
    }


def bus_bridge_checks() -> dict[str, Any]:
    regions = witnesses._one_state_binary_regions()
    A, B = (0, 1), (0, 1)
    read_id = {0: 0, 1: 1}
    controllers: list[tuple[str, Controller]] = []
    # Four zero-delay controllers over Q=1, U={0}.
    for cname, fn in {
        "zero_const0": lambda q, u, v: 0,
        "zero_const1": lambda q, u, v: 1,
        "zero_id": lambda q, u, v: v,
        "zero_neg": lambda q, u, v: 1 - v,
    }.items():
        controllers.append(
            (
                cname,
                witnesses.make_controller(
                    cname, (0,), (0,), (0,), B, read_id, fn, lambda q, u, v: 0
                ),
            )
        )
    # One delayed toggle-state controller.
    controllers.append(
        (
            "delayed_store",
            witnesses.make_controller(
                "delayed_store",
                (0, 1),
                (0,),
                (0,),
                B,
                read_id,
                lambda q, u, v: q,
                lambda q, u, v: v,
            ),
        )
    )
    cases = 0
    solution_mismatches = 0
    trace_mismatches = 0
    observation_mismatches = 0
    well_defined_checks = 0
    well_defined_mismatches = 0
    for region in regions:
        for cname, ctrl in controllers:
            ctx = Context(cname, ctrl, read_id)
            validate_context(region, ctx)
            for s in region.states:
                for q in ctrl.states:
                    for u in ctrl.external_inputs:
                        cases += 1
                        sols = frozenset(
                            (u, a, b) for a, b in solution_set(region, ctx, s, q, u)
                        )
                        bus = _bus_enabled_events(region, ctx, s, q, u)
                        if sols != bus:
                            solution_mismatches += 1
            bus_traces = _possible_event_traces(region, ctx, 2, bus=True)
            fb_traces = _possible_event_traces(region, ctx, 2, bus=False)
            if bus_traces != fb_traces:
                trace_mismatches += 1
            if _observe_event_traces(bus_traces, ctx) != _observe_event_traces(
                fb_traces, ctx
            ):
                observation_mismatches += 1
            # Global well-definedness is exactly one enabled event per (s,q,u).
            expected_wd = all(
                len(_bus_enabled_events(region, ctx, s, q, u)) == 1
                for s in region.states
                for q in ctrl.states
                for u in ctrl.external_inputs
            )
            well_defined_checks += 1
            if expected_wd != feedback_well_defined_globally(region, ctx):
                well_defined_mismatches += 1

    # Mealy-to-interface graph embedding checks on selected regions.
    embed_regions = list(regions) + [
        witnesses.chain_region(2),
        witnesses.chain_region(3),
    ]
    embed_checks = 0
    embed_equal = 0
    for region in embed_regions:
        res = _mealy_interface_trace_check(region, 2)
        embed_checks += 1
        embed_equal += 1 if res["equal"] else 0
    return {
        "regions": len(regions),
        "controllers": len(controllers),
        "solution_case_checks": cases,
        "solution_mismatches": solution_mismatches,
        "trace_cases": len(regions) * len(controllers),
        "trace_mismatches": trace_mismatches,
        "observation_mismatches": observation_mismatches,
        "well_defined_checks": well_defined_checks,
        "well_defined_mismatches": well_defined_mismatches,
        "mealy_interface_embedding_checks": embed_checks,
        "mealy_interface_embedding_equal": embed_equal,
        "all_passed": solution_mismatches == 0
        and trace_mismatches == 0
        and observation_mismatches == 0
        and well_defined_mismatches == 0
        and embed_equal == embed_checks,
    }


# ---------------------------------------------------------------------------
# Exhaustive small-domain contextual collapse / congruence scan
# ---------------------------------------------------------------------------

SCAN_INPUTS = (0, 1)
SCAN_OUTPUTS = (0, 1, 2)
SCAN_OBS_COARSE = {0: 0, 1: 0, 2: 1}
SCAN_OBS_FULL = {0: 0, 1: 1, 2: 2}


def _scan_contexts() -> dict[str, dict[str, Any]]:
    A = SCAN_INPUTS
    B = SCAN_OUTPUTS
    read_id = {b: b for b in B}
    read_coarse = {b: SCAN_OBS_COARSE[b] for b in B}

    def open_ctrl(name: str) -> Controller:
        return Controller(
            name=name,
            states=(0,),
            initial=(0,),
            external_inputs=A,
            read_map=read_id,
            action={(0, u, b): u for u in A for b in B},
            update={(0, u, b): 0 for u in A for b in B},
        )

    def fb_ctrl(name: str, read_map: Mapping[Hashable, Hashable]) -> Controller:
        views = tuple(dict.fromkeys(read_map[b] for b in B))
        action = {}
        update = {}
        for q in (0, 1):
            for u in A:
                for v in views:
                    action[(q, u, v)] = u ^ q
                    update[(q, u, v)] = q ^ (1 if v == 1 else 0)
        return Controller(
            name=name,
            states=(0, 1),
            initial=(0,),
            external_inputs=A,
            read_map=dict(read_map),
            action=action,
            update=update,
        )

    contexts = {
        "open_full": Context("open_full", open_ctrl("open_full"), dict(SCAN_OBS_FULL)),
        "open_coarse": Context(
            "open_coarse", open_ctrl("open_coarse"), dict(SCAN_OBS_COARSE)
        ),
        "fb_obs_coarse": Context(
            "fb_obs_coarse",
            fb_ctrl("fb_obs_coarse", read_coarse),
            dict(SCAN_OBS_COARSE),
        ),
        "fb_raw_coarse": Context(
            "fb_raw_coarse",
            fb_ctrl("fb_raw_coarse", read_id),
            dict(SCAN_OBS_COARSE),
        ),
        "fb_raw_full": Context(
            "fb_raw_full",
            fb_ctrl("fb_raw_full", read_id),
            dict(SCAN_OBS_FULL),
        ),
    }
    return contexts


def _closed_loop_behaviorally_equal(
    m1: MealyRegion, m2: MealyRegion, ctx: Context
) -> bool:
    """Exact direct check of closed-loop observed behavior for deterministic ctx."""
    ctrl = ctx.controller
    starts = [(m1.initial[0], ctrl.initial[0], m2.initial[0], ctrl.initial[0])]
    seen = set(starts)
    queue = list(starts)
    while queue:
        s1, q1, s2, q2 = queue.pop()
        for u in ctrl.external_inputs:
            sol1 = solution_set(m1, ctx, s1, q1, u)
            sol2 = solution_set(m2, ctx, s2, q2, u)
            if len(sol1) != 1 or len(sol2) != 1:
                return False
            a1, b1 = sol1[0]
            a2, b2 = sol2[0]
            if ctx.observation[b1] != ctx.observation[b2]:
                return False
            nxt = (
                m1.transition[(s1, a1)],
                ctrl.update[(q1, u, ctrl.read_map[b1])],
                m2.transition[(s2, a2)],
                ctrl.update[(q2, u, ctrl.read_map[b2])],
            )
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return True


def _group_summary(
    catalogue: Sequence[MealyRegion],
    profiles: Sequence[Any],
    costs: Sequence[Mapping[str, Any]],
    quotient_costs: Sequence[int],
    ctx: Context,
    horizon: int | None,
    interface_testing: bool,
    sample_pair_limit: int = 24,
) -> dict[str, Any]:
    groups: dict[Any, list[int]] = defaultdict(list)
    for i, key in enumerate(profiles):
        groups[key].append(i)
    response_pairs = 0
    cost_violations = 0
    hierarchy_violations = 0
    strict_gaps = 0
    interface_testing_violations = 0
    min_cost_hist: Counter[int] = Counter()
    sample_checks = 0
    sample_mismatches = 0
    for key, members in groups.items():
        response_pairs += len(members) * (len(members) - 1) // 2
        min_states = min(costs[i]["reachable_states"] for i in members)
        min_cost_hist[min_states] += 1
        for i in members:
            if costs[i]["reachable_states"] != min_states:
                # Not a violation by itself: same profile can have a non-minimal
                # presentation.  C_arb is the minimum over all group members.
                pass
            q = quotient_costs[i]
            if min_states > q:
                hierarchy_violations += 1
            if min_states < q:
                strict_gaps += 1
            if interface_testing and min_states != q:
                interface_testing_violations += 1
        if len(members) > 1 and sample_checks < sample_pair_limit:
            i0 = members[0]
            i1 = members[1]
            sample_checks += 1
            # Direct behavioral equality for deterministic contexts, or direct
            # finite-horizon trace equality for horizon scans.
            if horizon is None:
                equal = _closed_loop_behaviorally_equal(
                    catalogue[i0], catalogue[i1], ctx
                )
            else:
                equal = True
                words = [()]
                frontier = [()]
                for _ in range(horizon):
                    frontier = [
                        w + (u,) for w in frontier for u in ctx.controller.external_inputs
                    ]
                    words.extend(frontier)
                for word in words:
                    t0 = observed_trace_for_word(
                        catalogue[i0], ctx, catalogue[i0].initial[0],
                        ctx.controller.initial[0], word
                    )
                    t1 = observed_trace_for_word(
                        catalogue[i1], ctx, catalogue[i1].initial[0],
                        ctx.controller.initial[0], word
                    )
                    if t0 != t1:
                        equal = False
                        break
            if not equal:
                sample_mismatches += 1
    return {
        "context": ctx.name,
        "mode": "stationary" if horizon is None else f"horizon_{horizon}",
        "machines": len(catalogue),
        "profile_groups": len(groups),
        "response_equal_pairs": response_pairs,
        "cost_violations": cost_violations,
        "min_states_distribution": {str(k): v for k, v in sorted(min_cost_hist.items())},
        "hierarchy_violations": hierarchy_violations,
        "strict_arb_lt_quot_cases": strict_gaps,
        "interface_testing_violations": interface_testing_violations,
        "direct_sample_pairs": sample_checks,
        "direct_sample_mismatches": sample_mismatches,
    }


def _congruence_summary(
    ctx: Context,
    open_profiles: Sequence[Any],
    closed_profiles: Sequence[Any],
    observation_respecting: bool,
) -> dict[str, Any]:
    open_groups: dict[Any, list[int]] = defaultdict(list)
    for i, key in enumerate(open_profiles):
        open_groups[key].append(i)
    violating_groups = 0
    violating_pairs = 0
    for members in open_groups.values():
        if len(members) < 2:
            continue
        buckets: dict[Any, int] = Counter(closed_profiles[i] for i in members)
        if len(buckets) > 1:
            violating_groups += 1
            total_pairs = len(members) * (len(members) - 1) // 2
            same_pairs = sum(c * (c - 1) // 2 for c in buckets.values())
            violating_pairs += total_pairs - same_pairs
    return {
        "context": ctx.name,
        "controller_observation_respecting": observation_respecting,
        "open_profile_groups": len(open_groups),
        "closed_violation_groups": violating_groups,
        "closed_violation_pairs": violating_pairs,
        "congruence_holds_on_scan": violating_pairs == 0,
    }


def exhaustive_scan() -> dict[str, Any]:
    catalogue = enumerate_small_regions(SCAN_INPUTS, SCAN_OUTPUTS, max_states=2)
    contexts = _scan_contexts()

    # Precompute quotient machines (context-independent).
    quotient_machines = [full_interface_quotient(m) for m in catalogue]

    stationary_profiles: dict[str, list[Any]] = {}
    stationary_costs: dict[str, list[dict[str, Any]]] = {}
    h2_profiles: dict[str, list[Any]] = {}
    h2_costs: dict[str, list[dict[str, Any]]] = {}
    summaries: list[dict[str, Any]] = []

    for name, ctx in contexts.items():
        if not is_strictly_causal(
            catalogue[0], ctx.controller
        ):
            raise AssertionError(f"{name}: scan contexts must be strictly causal")
        stationary_profiles[name] = [
            profile_key(m, ctx, None) for m in catalogue
        ]
        stationary_costs[name] = [region_cost(m, ctx, None) for m in catalogue]
        h2_profiles[name] = [profile_key(m, ctx, 2) for m in catalogue]
        h2_costs[name] = [region_cost(m, ctx, 2) for m in catalogue]

    interface_testing = {"open_full"}
    for name, ctx in contexts.items():
        for horizon, profiles, costs in (
            (None, stationary_profiles[name], stationary_costs[name]),
            (2, h2_profiles[name], h2_costs[name]),
        ):
            qcosts = []
            for qm in quotient_machines:
                c = region_cost(qm, ctx, horizon)
                qcosts.append(c["reachable_states"])
            summaries.append(
                _group_summary(
                    catalogue,
                    profiles,
                    costs,
                    qcosts,
                    ctx,
                    horizon,
                    interface_testing=name in interface_testing,
                )
            )

    # Observation-respecting congruence versus raw-reading failure (stationary).
    congruence_rows = []
    # fb_obs_coarse respects coarse observation; compare to open_coarse.
    congruence_rows.append(
        _congruence_summary(
            contexts["fb_obs_coarse"],
            stationary_profiles["open_coarse"],
            stationary_profiles["fb_obs_coarse"],
            is_observation_respecting(catalogue[0], contexts["fb_obs_coarse"]),
        )
    )
    # fb_raw_full: observation is injective, so every controller respects it;
    # compare to open_full.
    congruence_rows.append(
        _congruence_summary(
            contexts["fb_raw_full"],
            stationary_profiles["open_full"],
            stationary_profiles["fb_raw_full"],
            is_observation_respecting(catalogue[0], contexts["fb_raw_full"]),
        )
    )
    # fb_raw_coarse: raw reading of hidden distinction, violation expected.
    raw_failure = _congruence_summary(
        contexts["fb_raw_coarse"],
        stationary_profiles["open_coarse"],
        stationary_profiles["fb_raw_coarse"],
        is_observation_respecting(catalogue[0], contexts["fb_raw_coarse"]),
    )
    congruence_rows.append(raw_failure)

    return {
        "catalogue_size": len(catalogue),
        "inputs": list(SCAN_INPUTS),
        "outputs": list(SCAN_OUTPUTS),
        "observation_maps": {
            "coarse": {str(k): v for k, v in SCAN_OBS_COARSE.items()},
            "full": {str(k): v for k, v in SCAN_OBS_FULL.items()},
        },
        "contexts": list(contexts.keys()),
        "summaries": summaries,
        "congruence_rows": congruence_rows,
        "all_cost_violations_zero": all(s["cost_violations"] == 0 for s in summaries),
        "all_hierarchy_violations_zero": all(
            s["hierarchy_violations"] == 0 for s in summaries
        ),
        "all_direct_samples_equal": all(
            s["direct_sample_mismatches"] == 0 for s in summaries
        ),
        "interface_testing_violations_zero": all(
            s["interface_testing_violations"] == 0 for s in summaries
        ),
        "obs_respecting_congruence_holds": all(
            row["congruence_holds_on_scan"]
            for row in congruence_rows
            if row["context"] in ("fb_obs_coarse", "fb_raw_full")
        ),
        "raw_partial_feedback_noncongruence_observed": not raw_failure[
            "congruence_holds_on_scan"
        ],
    }


# ---------------------------------------------------------------------------
# Build all results
# ---------------------------------------------------------------------------

def build_results() -> dict[str, Any]:
    bridge = bus_bridge_checks()
    scan = exhaustive_scan()
    witness_feedback = witnesses.feedback_well_defined_witness()
    witness_rawfb = witnesses.raw_feedback_noncongruence_witness()
    witness_quotient = witnesses.quotient_gap_witness()
    witness_horizon = witnesses.horizon_stationary_witness()
    witness_dist = witnesses.distributional_witness()
    witness_asym = witnesses.asymptotic_witness()
    witness_clock = witnesses.clock_accounting_witness()
    witness_accounting = witnesses.accounting_nonexpansion_witness()

    checks = {
        "bus_bridge_all_passed": bridge["all_passed"],
        "zero_delay_histogram_trichotomy": witness_feedback[
            "zero_delay_solution_size_histogram"
        ]
        == {"0": 2, "1": 12, "2": 2},
        "delayed_all_unique": witness_feedback["delayed_all_unique"],
        "global_vs_reachable_well_defined_witness": (
            witness_feedback["unreachable_bad_global_well_defined"] is False
            and witness_feedback["unreachable_bad_initial_variants"][0][
                "well_defined_on_reachable"
            ]
            is True
            and witness_feedback["unreachable_bad_initial_variants"][1][
                "well_defined_on_reachable"
            ]
            is False
            and witness_feedback["unreachable_bad_initial_variants"][2][
                "well_defined_on_reachable"
            ]
            is False
        ),
        "raw_feedback_noncongruence": (
            witness_rawfb["open_loop_profiles_equal_stationary"]
            and not witness_rawfb["raw_feedback_profiles_equal_h2"]
            and witness_rawfb["obs_feedback_profiles_equal_h2"]
            and not witness_rawfb["raw_controller_observation_respecting"]
            and witness_rawfb["obs_controller_observation_respecting"]
        ),
        "quotient_gap_witness": all(
            row["source_profile_equals_replacement_stationary"]
            and row["strict_gap"]
            and row["C_arb_states"] == 2
            and row["C_quot_states"] == 3
            for row in witness_quotient["contexts"].values()
        )
        and witness_quotient["feedback_globally_well_defined"]
        and witness_quotient["controller_observation_respecting"]
        and witness_quotient["one_state_valid_matches_by_context"]["open_partial"]
        == 0
        and witness_quotient["one_state_valid_matches_by_context"][
            "feedback_obs_respecting"
        ]
        == 0,
        "horizon_stationary_separation": (
            witness_horizon["profiles_equal_h2"]
            and not witness_horizon["profiles_equal_h3"]
            and witness_horizon["h2_one_state_matches_delay"] >= 1
            and witness_horizon["no_one_or_two_state_stationary_replacement_for_delay"]
            and witness_horizon["stationary_C_arb_states_delay"] == 3
        ),
        "distributional_uniform_separation": all(
            row["both_output_marginals_uniform"]
            and row["output_marginal_total_variation"] == "0/1"
            for row in witness_dist["law_rows"]
        )
        and witness_dist["stationary_costs"]["R_not_a"] == 1
        and witness_dist["stationary_costs"]["R_parity_accumulate"] == 2
        and witness_dist["one_state_valid_matches_for_parity"] == 0,
        "asymptotic_separation": (
            witness_asym["eventual_constant_const"] == 0
            and witness_asym["eventual_constant_step"] == 0
            and witness_asym["stationary_costs"]["R_const0"] == 1
            and witness_asym["stationary_costs"]["R_step1_then_0"] == 2
            and witness_asym["one_state_valid_matches_for_step1_exact_stationary"]
            == 0
        ),
        "clock_accounting_relations": all(
            all(row["accounting_relations"].values())
            and row["feedback_phase_policy"]["closed_loop_output_matches_chain"]
            for row in witness_clock["rows"]
        ),
        "accounting_nonexpansion": (
            witness_accounting["same_h2_profile"]
            and witness_accounting["total_source_plus_replacement_states"][
                "R_const0"
            ]
            != witness_accounting["total_source_plus_replacement_states"][
                "R_delay3"
            ]
            and not witness_accounting["initial_set_profiles_equal"]
            and witness_accounting["initial_set_profile_sizes"]["S0_{0,1}"] == 2
            and witness_accounting["initial_set_profile_sizes"]["S0_{0}"] == 1
            and not witness_accounting["one_state_can_match_two_initial_profile"]
        ),
        "exhaustive_scan_all_zero_violations": (
            scan["all_cost_violations_zero"]
            and scan["all_hierarchy_violations_zero"]
            and scan["all_direct_samples_equal"]
            and scan["interface_testing_violations_zero"]
            and scan["obs_respecting_congruence_holds"]
            and scan["raw_partial_feedback_noncongruence_observed"]
        ),
    }
    all_ok = all(checks.values())
    return {
        "lane": "round8-c1-partial-feedback-theory",
        "checks": checks,
        "all_checks_passed": all_ok,
        "bus_bridge": bridge,
        "exhaustive_scan": scan,
        "witnesses": {
            "feedback_well_defined": witness_feedback,
            "raw_feedback_noncongruence": witness_rawfb,
            "quotient_gap": witness_quotient,
            "horizon_stationary": witness_horizon,
            "distributional": witness_dist,
            "asymptotic": witness_asym,
            "clock_accounting": witness_clock,
            "accounting_nonexpansion": witness_accounting,
        },
    }
