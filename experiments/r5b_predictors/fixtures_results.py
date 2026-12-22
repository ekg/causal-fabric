"""Exact named-fixture evidence and theorem checks for Round 5B lane 1."""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import product
from typing import Any, Sequence

from experiments.context4_partial.semantics import DC, MealyMachine, PartialObservationContext

from . import fixtures, linear, summaries
from .core import (
    active_inputs_of,
    cost_summary,
    label_key,
    machine_table_key,
)
from .scan import to_jsonable


def _feature_equality(fa: dict[str, Any], fb: dict[str, Any]) -> dict[str, bool]:
    keys = sorted(set(fa) | set(fb))
    return {k: fa.get(k) == fb.get(k) for k in keys}


def _group_equality(fa: dict[str, Any], fb: dict[str, Any]) -> dict[str, bool]:
    return {
        group: summaries.feature_vector(fa, group) == summaries.feature_vector(fb, group)
        for group in summaries.FEATURE_GROUPS
    }


def _pair_record(
    r1: MealyMachine,
    r2: MealyMachine,
    ctx: PartialObservationContext,
) -> dict[str, Any]:
    from .scan import serialize_context, serialize_machine

    c1 = cost_summary(r1, ctx)
    c2 = cost_summary(r2, ctx)
    f1 = summaries.compute_summaries(r1, ctx)
    f2 = summaries.compute_summaries(r2, ctx)
    return {
        "context": serialize_context(ctx),
        "machine_a": serialize_machine(r1),
        "machine_b": serialize_machine(r2),
        "cost_a": c1,
        "cost_b": c2,
        "feature_equal_by_group": _group_equality(f1, f2),
        "feature_equal_by_key": _feature_equality(f1, f2),
        "features_a": {k: to_jsonable(v) for k, v in f1.items()},
        "features_b": {k: to_jsonable(v) for k, v in f2.items()},
    }


# ---------------------------------------------------------------------------
# 1. Distributional / causal-state witness: R_not_a vs R_parity_accumulate
# ---------------------------------------------------------------------------


def _output_word_distribution(
    region: MealyMachine,
    ctx: PartialObservationContext,
    length: int,
) -> dict[tuple[str, ...], Fraction]:
    active = active_inputs_of(ctx)
    start = region.initial[0]
    total = len(active) ** length
    counts: Counter = Counter()
    for word in product(active, repeat=length):
        s = start
        trace = []
        for a in word:
            s, b = region.step(s, a)
            trace.append(label_key(ctx.observation_map[b]))
        counts[tuple(trace)] += 1
    return {trace: Fraction(count, total) for trace, count in counts.items()}


def distributional_pair_result() -> dict[str, Any]:
    ctx = fixtures.binary_context_panel()[0]  # E_full
    r1 = fixtures.r_not_a()
    r2 = fixtures.r_parity_accumulate()
    record = _pair_record(r1, r2, ctx)
    distributions = {}
    for length in range(1, 5):
        d1 = _output_word_distribution(r1, ctx, length)
        d2 = _output_word_distribution(r2, ctx, length)
        tv = sum(abs(d1.get(k, Fraction(0)) - d2.get(k, Fraction(0))) for k in set(d1) | set(d2))
        distributions[str(length)] = {
            "equal": d1 == d2,
            "total_variation": str(tv),
            "support_size_a": len(d1),
            "support_size_b": len(d2),
            "uniform_a": len(set(d1.values())) == 1,
            "uniform_b": len(set(d2.values())) == 1,
        }
    record["iid_uniform_output_distributions"] = distributions
    record["claim"] = (
        "Identical iid-uniform output process distribution (all finite lengths), "
        "identical causal-state count/statistical complexity/output image/entropy/"
        "Hankel rank, but exact C_arb 0 bits vs 1 bit and C_quot 0 vs 1 bit."
    )
    return record


# ---------------------------------------------------------------------------
# 2. Quotient-relative witness: R_parity2 vs R_parity4 under coarse parity
# ---------------------------------------------------------------------------


def quotient_relative_result() -> dict[str, Any]:
    ctx = fixtures.coarse_parity_context()
    r2 = fixtures.r_parity2()
    r4 = fixtures.r_parity4()
    record = _pair_record(r2, r4, ctx)
    # Exact E-restricted observed response traces for all words up to length 12
    # (the input alphabet has one symbol, so there is one word per length).
    equal_lengths = []
    for length in range(0, 13):
        tr2 = []
        tr4 = []
        s2, s4 = r2.initial[0], r4.initial[0]
        for _ in range(length):
            s2, b2 = r2.step(s2, 0)
            s4, b4 = r4.step(s4, 0)
            tr2.append(label_key(ctx.observation_map[b2]))
            tr4.append(label_key(ctx.observation_map[b4]))
        equal_lengths.append(tr2 == tr4)
    record["restricted_response_equal_lengths_0_to_12"] = equal_lengths
    record["restricted_response_equal_all_checked"] = all(equal_lengths)
    record["all_cheap_feature_equal"] = record["feature_equal_by_group"]["all_cheap"]
    record["claim"] = (
        "Identical complete E-restricted response for all finite words "
        "(coarse parity observation) and identical all_cheap summary vector; "
        "C_arb is 2 states/1 bit for both, while C_quot is 2 states/1 bit vs "
        "4 states/2 bits. Thus no function of the E-restricted response (and "
        "in particular no summary in all_cheap) can predict C_quot."
    )
    return record


# ---------------------------------------------------------------------------
# 3. Free-DC closed-cover witness S3
# ---------------------------------------------------------------------------


def s3_result() -> dict[str, Any]:
    r = fixtures.r_s3()
    ctx = fixtures.e_s3()
    cost = cost_summary(r, ctx)
    # Cross-check with the independently implemented Round-4 lane-2 solvers.
    from experiments.context4_partial.algorithms import (
        min_closed_cover,
        min_partition_quotient,
        min_quotient_of_region,
    )
    from experiments.context4_partial.semantics import induced_spec

    spec = induced_spec(r, ctx)
    mcc = min_closed_cover(spec)
    mpq = min_partition_quotient(spec)
    qr = min_quotient_of_region(r, ctx)
    return {
        "height": "3-state S3 free-DC witness (two declared initial states)",
        "cost_summary": cost,
        "min_closed_cover_states": mcc["min_states"],
        "min_partition_quotient_states": mpq["min_states"],
        "min_full_region_quotient_states": qr["min_reachable_states"],
        "strict_cover_beats_partition": mcc["min_states"] < mpq["min_states"],
        "strict_cover_beats_quotient": mcc["min_states"] < qr["min_reachable_states"],
        "claim": (
            "Under free DC, minimum closed cover (C_arb) can be 2 states/1 bit "
            "while every partition quotient (and the full-interface quotient) "
            "needs 3 states/2 bits; a finite-prefix partition summary over a "
            "DC specification is not a substitute for the closed-cover cost."
        ),
    }


# ---------------------------------------------------------------------------
# 4. Delay family: fixed-horizon summary no-go even for C_arb
# ---------------------------------------------------------------------------


def delay_family_result() -> dict[str, Any]:
    ctx = fixtures.binary_context_panel()[0]  # E_full
    rows = []
    feats_by_k = {}
    costs_by_k = {}
    for k in (2, 3, 4, 5, 6, 7, 8, 9, 12):
        r = fixtures.delay_region(k)
        c = cost_summary(r, ctx)
        f = summaries.compute_summaries(r, ctx)
        feats_by_k[k] = f
        costs_by_k[k] = c
        rows.append({
            "k": k,
            "c_arb_states": c["c_arb_states"],
            "c_arb_bits": c["c_arb_bits"],
            "c_quot_states": c["c_quot_states"],
            "c_quot_bits": c["c_quot_bits"],
            "all_cheap": to_jsonable(summaries.feature_vector(f, "all_cheap")),
            "all_cheap_plus_syntax": to_jsonable(
                summaries.feature_vector(f, "all_cheap_plus_syntax")
            ),
        })
    pair = _pair_record(fixtures.delay_region(6), fixtures.delay_region(9), ctx)
    pair["all_cheap_equal_6_9"] = (
        summaries.feature_vector(feats_by_k[6], "all_cheap")
        == summaries.feature_vector(feats_by_k[9], "all_cheap")
    )
    pair["all_cheap_equal_6_7_8_9"] = all(
        summaries.feature_vector(feats_by_k[6], "all_cheap")
        == summaries.feature_vector(feats_by_k[k], "all_cheap")
        for k in (7, 8, 9)
    )
    # Deterministic held-out split by delay size: train on k=2..8, evaluate
    # k=9 and k=12 (both share the same all_cheap vector as k=6..8).
    train_ks = (2, 3, 4, 5, 6, 7, 8)
    heldout_ks = (9, 12)
    lookup: dict[tuple, Counter] = {}
    for k in train_ks:
        key = summaries.feature_vector(feats_by_k[k], "all_cheap")
        lookup.setdefault(key, Counter())[costs_by_k[k]["c_arb_bits"]] += 1
    heldout_rows = []
    for k in heldout_ks:
        key = summaries.feature_vector(feats_by_k[k], "all_cheap")
        proj = lookup.get(key)
        if proj:
            pred = min(proj.items(), key=lambda kv: (-kv[1], kv[0]))[0]
        else:
            pred = None
        heldout_rows.append({
            "k": k,
            "true_c_arb_bits": costs_by_k[k]["c_arb_bits"],
            "true_c_arb_states": costs_by_k[k]["c_arb_states"],
            "predicted_c_arb_bits": pred,
            "key_seen_in_train": key in lookup,
        })
    return {
        "rows": rows,
        "counterexample_pair_6_9": pair,
        "delay_heldout_lookup": {
            "train_ks": list(train_ks),
            "heldout_ks": list(heldout_ks),
            "heldout_rows": heldout_rows,
        },
        "horizon_max_used_by_all_cheap": summaries.BEHAVIOR_HORIZON_MAX,
        "claim": (
            "Delay family D_k (outputs 0 for k-1 steps, then 1 forever) has "
            "C_arb=C_quot=k states, ceil(log2 k) bits, while all fixed-horizon "
            "compact features in all_cheap coincide for all k >= 6 (and for "
            "any fixed horizon H, for all k >= H+1). Hence no fixed-horizon "
            "behavioral summary in this class predicts C_arb or C_quot exactly "
            "on all finite Mealy machines; a size-split held-out lookup on "
            "k=2..8 mispredicts held-out k=9 and k=12."
        ),
    }


# ---------------------------------------------------------------------------
# 5. Linear observability rank theorem and feedthrough Hankel counterexample
# ---------------------------------------------------------------------------


def linear_feedthrough_result() -> dict[str, Any]:
    # n=1 state bit, one input bit, one output bit:
    # delta(s,a)=a (M=0,N=1), lambda(s,a)=a (P=0,Q=1).
    n, m, p = 1, 1, 1
    M, N, P, Q = (0,), (1,), (0,), (1,)
    active = (0, 1)
    R_obs = (1,)
    region = linear.build_linear_region(n, m, p, M, N, P, Q, name="R_linear_feedthrough")
    ctx = linear.build_linear_context(1, p, R_obs, active, name="E_linear_full")
    cost = cost_summary(region, ctx)
    pred = linear.linear_cost_prediction(n, m, p, M, N, P, Q, active, R_obs)
    feats = summaries.compute_summaries(region, ctx)
    return {
        "parameters": {"n": n, "m": m, "p": p, "M": list(M), "N": list(N),
                       "P": list(P), "Q": list(Q), "active": list(active),
                       "R_obs": list(R_obs)},
        "cost_summary": cost,
        "observability_prediction": pred,
        "features": {k: to_jsonable(v) for k, v in feats.items()},
        "claim": (
            "In the linear class the observability-rank formula is exact "
            "(predicted 1 state / 0 bits here), whereas the raw scalar "
            "terminal-output Hankel rank over the same response is 2 because "
            "input feedthrough Q is mixed into the Hankel matrix; raw Hankel "
            "rank is therefore not an exact predictor even inside the linear "
            "class without separating feedthrough."
        ),
    }


def linear_theorem_result() -> dict[str, Any]:
    res = linear.check_linear_theorem_domain(max_n=2, include_p2=True)
    res["claim"] = (
        "Exhaustive check of the observability-rank theorem over 4,688 linear "
        "regions (n<=2, m=1, p in {1,2}) and 52,032 context instances "
        "(active subspaces {0},{0,1}; linear observation maps incl. identity, "
        "projections, parity, zero): 0 mismatches against exact generic "
        "C_arb/C_quot computation."
    )
    return res


# ---------------------------------------------------------------------------
# 6. CA cut-spectrum collision (imported Round-3 exact quotient engine)
# ---------------------------------------------------------------------------


def ca_cut_spectrum_result() -> dict[str, Any]:
    from experiments.contextual_ca import atlas, core

    def cut_profile_for(rule: int) -> dict[str, Any]:
        trajs = core.build_open_trajectories(rule, 2, 1, list(range(4)), [(0, 1, 2, 3)])
        entries = atlas.trajectory_port_entries(trajs, 2, 1)
        prof = atlas.static_cut_profile(
            entries, 2, 1, with_spectrum=False, compute_crosschecks=True
        )
        ranks = {
            name: info["rank"]["rational_rank"]
            for name, info in prof["cuts"].items()
        }
        zero_trajs = core.build_open_trajectories(rule, 2, 1, list(range(4)), [(0,)])
        q = core.min_contextual_quotient(zero_trajs, 1, ["none"], "full", 2)
        return {
            "rule": rule,
            "static_cut_rational_ranks": ranks,
            "zero_boundary_final_full_persistent_bits": q["persistent_bits"],
            "zero_boundary_class_counts": q["class_counts"],
            "zero_boundary_method": q["method"],
        }

    r90 = cut_profile_for(90)
    r150 = cut_profile_for(150)
    return {
        "w": 2, "h": 1, "initial_mode": "all", "boundary_alphabet": [0, 1, 2, 3],
        "rule_90": r90,
        "rule_150": r150,
        "static_cut_spectra_equal": (
            r90["static_cut_rational_ranks"] == r150["static_cut_rational_ranks"]
        ),
        "zero_boundary_costs_differ": (
            r90["zero_boundary_final_full_persistent_bits"]
            != r150["zero_boundary_final_full_persistent_bits"]
        ),
        "claim": (
            "Open CA block w=2,h=1: rules 90 and 150 have identical exact "
            "rational static cut ranks on all seven four-party cuts, yet their "
            "zero-boundary final-full contextual quotient costs are 2 bits "
            "([4,4]) vs 1 bit ([2,2]). Cut spectra alone do not determine the "
            "contextual quotient cost. (Computed with the existing exact "
            "contextual_ca engine; scope is the declared CA block context.)"
        ),
    }


def cost_solver_crosscheck_result() -> dict[str, Any]:
    """Cross-check lane cost functions against Round-4 lane-2 exact solvers."""
    from experiments.context4_partial.algorithms import (
        min_closed_cover,
        min_quotient_of_region,
    )
    from experiments.context4_partial.semantics import induced_spec

    panel = fixtures.binary_context_panel()
    checked = 0
    mismatches = 0
    examples = []
    from .core import enumerate_binary_mealy_machines

    for region in enumerate_binary_mealy_machines(2):
        for ctx in panel:
            cs = cost_summary(region, ctx)
            spec = induced_spec(region, ctx)
            mcc = min_closed_cover(spec)
            qr = min_quotient_of_region(region, ctx)
            checked += 1
            if (
                cs["c_arb_states"] != mcc["min_states"]
                or cs["c_arb_bits"] != mcc["min_bits"]
                or cs["c_quot_states"] != qr["min_reachable_states"]
                or cs["c_quot_bits"] != qr["min_bits"]
            ):
                mismatches += 1
                if len(examples) < 5:
                    examples.append({
                        "machine": repr(region.name),
                        "context": ctx.name,
                        "lane_cost": cs,
                        "round4_c_arb_states": mcc["min_states"],
                        "round4_c_quot_states": qr["min_reachable_states"],
                    })
    return {
        "checked": checked,
        "mismatches": mismatches,
        "mismatch_examples": examples,
        "claim": (
            "All 256 two-state tables x 6 contexts (1,536 instances): lane "
            "C_arb equals min_closed_cover and lane C_quot equals "
            "min_quotient_of_region from Round-4 lane-2 exact solvers with 0 "
            "mismatches."
        ),
    }


def build_fixture_results() -> dict[str, Any]:
    return {
        "distributional_pair": distributional_pair_result(),
        "quotient_relative_pair": quotient_relative_result(),
        "s3_free_dc": s3_result(),
        "delay_family": delay_family_result(),
        "linear_feedthrough": linear_feedthrough_result(),
        "linear_theorem_check": linear_theorem_result(),
        "cost_solver_crosscheck": cost_solver_crosscheck_result(),
        "ca_cut_spectrum_90_150": ca_cut_spectrum_result(),
    }
