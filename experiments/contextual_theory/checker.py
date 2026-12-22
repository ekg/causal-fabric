"""Exact deterministic checker for lane 1 contextual transducer theory.

Run:
    python3 -m experiments.contextual_theory.checker
Writes experiments/contextual_theory/results.json and raises AssertionError if
any stated finite verification condition fails.
"""

from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Any

from .fixtures import (
    canonical_environment,
    canonical_region,
    cross_profile_environment,
    cross_profile_region,
    empty_environment,
    feedback_parity_region,
    fixture_to_dict,
    fixed_input_observe_environment,
    full_environment,
    load_fixture_json,
    non_subspace_input_affine,
    nonlinear_observation_affine,
    nonlinear_observation_environment,
    offload_affine,
    offload_region,
    parity_feedback_environment,
    restricted_affine_context_example,
    toggle_environment,
)
from .linear import AffineMachine, linear_context_states_equivalence
from .model import (
    Environment,
    MealyMachine,
    check_layered_equivalence,
    ceil_log2,
    check_layered_replacement_in_environment,
    check_stationary_replacement,
    contextual_profile_classes,
    couple,
    find_environment_refinement,
    find_one_state_replacements,
    layered_from_stationary_replacement,
    layered_replacement_coupled_counts,
    layered_residual_realization,
    minimal_quotient_cost,
    minimize_mealy,
    paired_environment_lower_bound,
    product_environment,
    product_region,
    reach_layers,
    reachable_states,
    replacement_coupled_state_counts,
    replacement_from_singleton_state_quotient,
    verify_layered_minimality_certificate,
)


def ceil_log2_int(n: int) -> int:
    return ceil_log2(n)


def to_jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, (set, frozenset)):
        return sorted((to_jsonable(v) for v in obj), key=repr)
    if isinstance(obj, Fraction):
        return f"{obj.numerator}/{obj.denominator}"
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    return repr(obj)


def _require(cond: bool, message: str) -> None:
    if not cond:
        raise AssertionError(message)


def _replacement_summary(
    region: MealyMachine,
    env: Environment,
    replacement: MealyMachine,
    initial_map: dict,
    horizon: int | None,
) -> dict[str, Any]:
    ok, cex = check_stationary_replacement(region, env, replacement, initial_map, horizon=horizon)
    counts = replacement_coupled_state_counts(region, env, replacement, initial_map)
    return {
        "valid": ok,
        "counterexample": cex,
        "coupled_counts": counts,
    }


def check_canonical() -> dict[str, Any]:
    here = Path(__file__).resolve().parent
    fixture_path = here / "fixture.json"
    fixture_sha = hashlib.sha256(fixture_path.read_bytes()).hexdigest()
    R = canonical_region()
    E = canonical_environment()
    R_loaded, E_loaded = load_fixture_json(fixture_path)
    _require(fixture_to_dict(R, E) == fixture_to_dict(R_loaded, E_loaded),
             "fixture.json does not round-trip canonical fixture")

    A, B = R.inputs, R.outputs
    E_full = full_environment(A, B)
    E_parity = E
    E_empty0 = empty_environment(A, B, 0)
    E_empty1 = empty_environment(A, B, 1)
    E_fix0_obs = fixed_input_observe_environment(A, B, 0)
    E_fix1_obs = fixed_input_observe_environment(A, B, 1)

    ordinary = minimize_mealy(R)
    _require((ordinary.state_count, ordinary.bits) == (4, 2), "canonical ordinary minimization")

    # --- empty and full sanity limits ---
    empty0_one = find_one_state_replacements(R, E_empty0, horizon=None)
    empty0_profile = contextual_profile_classes(R, E_empty0, None)
    empty0_quot = minimal_quotient_cost(R, E_empty0, None)
    _require(empty0_one["exact_zero_bits"], "empty context must admit a 1-state replacement")
    _require(empty0_profile["state_classes"] == 1 and empty0_profile["bits"] == 0,
             "empty context profile must have one class")
    _require(minimize_mealy(couple(R, E_empty0), restrict_reachable=True).state_count == 1,
             "empty context product must minimize to one class")
    _require(empty0_quot["min_bits"] == 0, "empty context quotient minimum")

    empty1_one = find_one_state_replacements(R, E_empty1, horizon=None)
    empty1_profile = contextual_profile_classes(R, E_empty1, None)
    empty1_quot = minimal_quotient_cost(R, E_empty1, None)
    _require(empty1_one["exact_zero_bits"], "empty fixed-1 context must admit 1-state replacement")
    _require(empty1_profile["bits"] == 0, "empty fixed-1 profile bits")
    _require(empty1_quot["min_bits"] == 2,
             "empty fixed-1 full-track quotient stays 4-state/2-bit (context separation)")

    full_one = find_one_state_replacements(R, E_full, horizon=None)
    full_profile = contextual_profile_classes(R, E_full, None)
    full_paired = paired_environment_lower_bound(R, E_full, None)
    full_prod_min = minimize_mealy(couple(R, E_full), restrict_reachable=True)
    full_quot = minimal_quotient_cost(R, E_full, None)
    full_rep, full_im = replacement_from_singleton_state_quotient(R, E_full)
    full_rep_summary = _replacement_summary(R, E_full, full_rep, full_im, None)
    _require(not full_one["exact_zero_bits"], "full context cannot use 1-state replacement")
    _require(full_profile["state_classes"] == 4 and full_profile["bits"] == 2,
             "full context profile must recover ordinary minimum")
    _require(full_paired["max_classes"] == 4 and full_paired["lower_bound_bits"] == 2,
             "full context paired lower bound")
    _require((full_prod_min.state_count, full_prod_min.bits) == (4, 2),
             "full context product minimum")
    _require(full_quot["min_reachable_states"] == 4 and full_quot["min_bits"] == 2,
             "full context quotient optimum")
    _require(full_rep_summary["valid"] and
             full_rep_summary["coupled_counts"]["replacement_states_reachable"] == 4 and
             full_rep_summary["coupled_counts"]["persistent_bits"] == 2,
             "full context singleton replacement")
    _require(full_profile["bits"] == ordinary.bits, "full context sanity equals ordinary minimization")

    # --- canonical parity context ---
    parity_one = find_one_state_replacements(R, E_parity, horizon=None)
    parity_profile = contextual_profile_classes(R, E_parity, None)
    parity_paired = paired_environment_lower_bound(R, E_parity, None)
    parity_prod_min = minimize_mealy(couple(R, E_parity), restrict_reachable=True)
    parity_quot = minimal_quotient_cost(R, E_parity, None)
    parity_rep, parity_im = replacement_from_singleton_state_quotient(R, E_parity)
    parity_rep_summary = _replacement_summary(R, E_parity, parity_rep, parity_im, None)
    _require(not parity_one["exact_zero_bits"], "canonical parity context needs >1 state")
    _require(parity_profile["state_classes"] == 2 and parity_profile["bits"] == 1,
             "canonical parity profile classes")
    _require(parity_paired["max_classes"] == 2 and parity_paired["lower_bound_bits"] == 1,
             "canonical parity paired lower bound")
    _require((parity_prod_min.state_count, parity_prod_min.bits) == (2, 1),
             "canonical parity product minimum")
    _require(parity_quot["min_reachable_states"] == 4 and parity_quot["min_bits"] == 2,
             "canonical parity Mealy quotient stays 4 states")
    _require(parity_rep_summary["valid"] and
             parity_rep_summary["coupled_counts"]["replacement_states_reachable"] == 2 and
             parity_rep_summary["coupled_counts"]["persistent_bits"] == 1,
             "canonical parity non-quotient replacement")
    _require(parity_rep_summary["coupled_counts"]["persistent_bits"] ==
             parity_profile["bits"] == parity_paired["lower_bound_bits"],
             "canonical parity exact C_arb between lower and upper")

    # The parity replacement is not valid in the full context.
    parity_rep_in_full = check_stationary_replacement(R, E_full, parity_rep, parity_im, horizon=None)
    _require(not parity_rep_in_full[0], "parity replacement must fail in full context")

    # Linear bridge for the canonical parity map [[1,1]].
    canonical_aff = AffineMachine(
        "R_canonical_affine", 2, 1, 2,
        ((0, 1), (1, 0)), ((1,), (0,)), (0, 0),
        ((1, 0), (0, 1)), ((0,), (0,)), (0, 0), initial=(0,),
    )
    parity_linear = linear_context_states_equivalence(canonical_aff, None, ((1, 1),))
    full_linear = linear_context_states_equivalence(canonical_aff, None, None)
    _require(parity_linear["exact_class_count"] == 2 and parity_linear["linear_rank"] == 1,
             "canonical parity linear rank matches exact quotient")
    _require(full_linear["exact_class_count"] == 4 and full_linear["linear_rank"] == 2,
             "canonical full linear rank")

    # Finite horizons.
    horizons: dict[str, Any] = {}
    for T in (1, 2, 3):
        product = couple(R, E_parity)
        lt, layer_classes, init_map = layered_residual_realization(product, T)
        ok, cex = check_layered_equivalence(product, lt, init_map, T)
        cert = verify_layered_minimality_certificate(product, lt, layer_classes, T)
        _require(ok, f"layered residual realization failed for T={T}")
        _require(all(s["output_a"] != s["output_b"] for s in cert["separators"]),
                 "separator certificate did not separate")
        layer_counts = [len(layer_classes[t]) for t in range(T + 1)]
        profile_T = contextual_profile_classes(R, E_parity, T)
        _require(profile_T["layer_class_counts"] == layer_counts,
                 "Q-singleton profile classes equal product layered classes")
        layered_rep = layered_from_stationary_replacement(R, parity_rep, T)
        ok_rep, cex_rep = check_layered_replacement_in_environment(R, E_parity, layered_rep, parity_im, T)
        _require(ok_rep, f"stationary parity replacement layered view failed at T={T}: {cex_rep}")
        rep_counts = layered_replacement_coupled_counts(R, E_parity, layered_rep, parity_im)
        lower_paired = paired_environment_lower_bound(R, E_parity, T)
        bit_lower = ceil_log2(cert["max_class_count"])
        _require(rep_counts["persistent_bits"] == bit_lower,
                 f"layered parity lower/upper bits mismatch T={T}")
        _require(lower_paired["lower_bound_bits"] == bit_lower,
                 f"paired lower bound equals layered max T={T}")
        horizons[str(T)] = {
            "product_layered": {
                "layer_class_counts": layer_counts,
                "max_class_count": cert["max_class_count"],
                "persistent_bits": bit_lower,
                "table_states": sum(layer_counts),
                "separator_count": cert["separator_count"],
                "valid": ok,
            },
            "profile": {
                "layer_class_counts": profile_T["layer_class_counts"],
                "bits": profile_T["bits"],
            },
            "paired_lower_bound": {
                "per_layer_max": lower_paired["per_layer_max"],
                "lower_bound_bits": lower_paired["lower_bound_bits"],
            },
            "replacement": {
                "valid": ok_rep,
                "coupled_counts": rep_counts,
            },
        }

        # Full context finite horizon
        full_product = couple(R, E_full)
        lt_f, lc_f, im_f = layered_residual_realization(full_product, T)
        ok_f, cex_f = check_layered_equivalence(full_product, lt_f, im_f, T)
        cert_f = verify_layered_minimality_certificate(full_product, lt_f, lc_f, T)
        _require(ok_f, f"full layered residual failed T={T}")
        full_profile_T = contextual_profile_classes(R, E_full, T)
        full_layers = [len(lc_f[t]) for t in range(T + 1)]
        _require(full_profile_T["layer_class_counts"] == full_layers,
                 "full context finite profile equals product layered")
        full_layered_rep = layered_from_stationary_replacement(R, full_rep, T)
        ok_fr, cex_fr = check_layered_replacement_in_environment(R, E_full, full_layered_rep, full_im, T)
        _require(ok_fr, f"full finite layered replacement failed T={T}: {cex_fr}")
        full_rep_counts = layered_replacement_coupled_counts(R, E_full, full_layered_rep, full_im)
        _require(full_rep_counts["persistent_bits"] == ceil_log2(cert_f["max_class_count"]),
                 f"full finite bits lower/upper T={T}")
        horizons[str(T)]["full_context"] = {
            "layer_class_counts": full_layers,
            "persistent_bits": ceil_log2(cert_f["max_class_count"]),
            "table_states": sum(full_layers),
            "separator_count": cert_f["separator_count"],
            "profile_bits": full_profile_T["bits"],
            "replacement_coupled_counts": full_rep_counts,
        }

    return {
        "fixture_sha256": fixture_sha,
        "ordinary_minimization": {
            "states": ordinary.state_count,
            "bits": ordinary.bits,
            "classes": [sorted(c, key=repr) for c in ordinary.classes],
        },
        "empty_fixed0": {
            "one_state": empty0_one,
            "profile": {k: empty0_profile[k] for k in ["state_classes", "bits"]},
            "quotient": empty0_quot,
            "c_arb_bits_exact": 0,
        },
        "empty_fixed1": {
            "one_state": empty1_one,
            "profile": {k: empty1_profile[k] for k in ["state_classes", "bits"]},
            "quotient": empty1_quot,
            "c_arb_bits_exact": 0,
        },
        "full": {
            "one_state": full_one,
            "profile": {k: full_profile[k] for k in ["state_classes", "bits"]},
            "paired": full_paired,
            "product_min": {"states": full_prod_min.state_count, "bits": full_prod_min.bits},
            "quotient": full_quot,
            "replacement": full_rep_summary,
            "c_arb_bits_exact": 2,
            "equals_ordinary_min": True,
        },
        "canonical_parity": {
            "one_state": parity_one,
            "profile": {
                "state_classes": parity_profile["state_classes"],
                "bits": parity_profile["bits"],
                "classes": parity_profile["classes"],
                "profiles": parity_profile["profiles"],
                "product_min_classes": parity_profile["product_min_classes"],
            },
            "paired": parity_paired,
            "product_min": {"states": parity_prod_min.state_count, "bits": parity_prod_min.bits},
            "quotient": parity_quot,
            "replacement": parity_rep_summary,
            "replacement_valid_in_full_context": parity_rep_in_full[0],
            "replacement_full_counterexample": parity_rep_in_full[1],
            "c_arb_bits_exact": 1,
            "linear": {
                k: parity_linear[k]
                for k in ["exact_class_count", "exact_bits", "linear_rank", "linear_predicted_bits"]
            },
            "full_linear": {
                k: full_linear[k]
                for k in ["exact_class_count", "exact_bits", "linear_rank", "linear_predicted_bits"]
            },
        },
        "finite_horizons": horizons,
    }


def check_environments_and_monotonicity() -> dict[str, Any]:
    R = canonical_region()
    A, B = R.inputs, R.outputs
    envs = [
        empty_environment(A, B, 0),
        empty_environment(A, B, 1),
        fixed_input_observe_environment(A, B, 0),
        fixed_input_observe_environment(A, B, 1),
        canonical_environment(),
        full_environment(A, B),
    ]
    names = [e.name for e in envs]
    matrix: list[list[bool]] = []
    witnesses: dict[str, Any] = {}
    for i, e1 in enumerate(envs):
        row = []
        for j, e2 in enumerate(envs):
            w = find_environment_refinement(e1, e2)
            row.append(w is not None)
            if w is not None and i != j:
                witnesses[f"{e1.name}=>{e2.name}"] = {
                    "input_embedding": w.input_embedding,
                    "output_map": w.output_map,
                    "relation_size": len(w.relation),
                }
        matrix.append(row)

    modes = {
        "finite_T1": 1,
        "finite_T2": 2,
        "finite_T3": 3,
        "infinite": None,
    }
    profile_bits: dict[str, list[int]] = {}
    violations: dict[str, list[Any]] = {}
    for label, horizon in modes.items():
        bits = [contextual_profile_classes(R, e, horizon)["bits"] for e in envs]
        profile_bits[label] = bits
        bad = []
        for i in range(len(envs)):
            for j in range(len(envs)):
                if i != j and matrix[i][j] and bits[i] > bits[j]:
                    bad.append([names[i], names[j], bits[i], bits[j]])
        violations[label] = bad
        _require(not bad, f"monotonicity violation for mode {label}: {bad}")

    # Representative refinement chain: empty0 <= fixed0_observe <= parity <= full.
    chain = [
        (0, 2),
        (2, 5),
        (0, 4),
        (4, 5),
        (0, 5),
    ]
    for i, j in chain:
        _require(matrix[i][j], f"expected refinement {names[i]} <= {names[j]}")

    # Validity inclusion check: canonical full replacement is valid in every
    # environment, and the parity replacement is valid in every environment
    # E with parity <= E.
    full_rep, full_im = replacement_from_singleton_state_quotient(R, full_environment(A, B))
    full_valid_in = {}
    for e in envs:
        ok, _ = check_stationary_replacement(R, e, full_rep, full_im, horizon=None)
        full_valid_in[e.name] = ok
        _require(ok, f"quotient replacement unexpectedly invalid in {e.name}")

    parity_rep, parity_im = replacement_from_singleton_state_quotient(R, canonical_environment())
    parity_valid_in_coarser = {}
    for j, e1 in enumerate(envs):
        if j != 4 and matrix[j][4]:  # e1 <= parity: validity in parity implies validity in e1
            ok, _ = check_stationary_replacement(R, e1, parity_rep, parity_im, horizon=None)
            parity_valid_in_coarser[e1.name] = ok
            _require(ok, f"replacement valid in parity but not in coarser {e1.name}")
    return {
        "environment_names": names,
        "refinement_matrix": matrix,
        "witnesses": witnesses,
        "profile_bits": profile_bits,
        "monotonicity_violations": violations,
        "full_quotient_valid_in_all": full_valid_in,
        "parity_replacement_valid_in_coarser": parity_valid_in_coarser,
    }


def check_counterexamples() -> dict[str, Any]:
    out: dict[str, Any] = {}

    # --- Cross-q finite-horizon profile overestimation ---
    R = cross_profile_region()
    E = cross_profile_environment()
    one2 = find_one_state_replacements(R, E, horizon=2)
    profile2 = contextual_profile_classes(R, E, 2)
    paired2 = paired_environment_lower_bound(R, E, 2)
    product = couple(R, E)
    lt, lc, im = layered_residual_realization(product, 2)
    ok_prod, cex_prod = check_layered_equivalence(product, lt, im, 2)
    _require(one2["exact_zero_bits"], "cross-profile one-state replacement should be valid at T=2")
    _require(profile2["bits"] == 1, "cross-profile state profile should need 1 bit")
    _require(paired2["lower_bound_bits"] == 0, "cross-profile paired lower bound should be 0 bits")
    _require(ok_prod and [len(lc[t]) for t in range(3)] == [1, 1, 1],
             "cross-profile product layered realization should collapse")
    out["cross_profile_T2"] = {
        "one_state": one2,
        "profile_layer_counts": profile2["layer_class_counts"],
        "profile_bits": profile2["bits"],
        "profile_classes": profile2["layer_classes"],
        "paired_per_layer": paired2["per_layer_per_environment_state"],
        "paired_bits": paired2["lower_bound_bits"],
        "product_layer_counts": [len(lc[t]) for t in range(3)],
        "product_persistent_bits": 0,
        "c_arb_bits_exact": 0,
        "state_profile_strictly_overestimates": True,
    }
    one3 = find_one_state_replacements(R, E, horizon=3)
    out["cross_profile_T3_one_state"] = one3

    # --- Toggle/offload: environment memory offloads R state ---
    Ro = offload_region()
    aff_o = offload_affine()
    Et = toggle_environment(Ro.inputs, Ro.outputs)
    one = find_one_state_replacements(Ro, Et, horizon=None)
    profile = contextual_profile_classes(Ro, Et, None)
    paired = paired_environment_lower_bound(Ro, Et, None)
    prod_min = minimize_mealy(couple(Ro, Et), restrict_reachable=True)
    quot = minimal_quotient_cost(Ro, Et, None)
    ordinary = minimize_mealy(Ro)
    obs_rank = aff_o.ordinary_observability_rank()
    _require(one["exact_zero_bits"], "toggle offload should have a 1-state replacement")
    _require(profile["bits"] == 1 and profile["state_classes"] == 2,
             "toggle profile over all Q has 2 classes")
    _require(prod_min.state_count == 1 and paired["lower_bound_bits"] == 0,
             "toggle product collapses to one class")
    _require(quot["min_bits"] == 1, "toggle quotient stays 2 states")
    _require(ordinary.bits == 1 and obs_rank == 1, "toggle ordinary min/observability rank")
    # One-state replacement valid in toggle but not in full context.
    one_rep = MealyMachine(
        "one_state_toggle_valid",
        states=(0,),
        inputs=Ro.inputs,
        outputs=Ro.outputs,
        transition={(0, a): 0 for a in Ro.inputs},
        output={(0, a): 1 for a in Ro.inputs},
        initial=(0,),
    )
    ok_t, _ = check_stationary_replacement(Ro, Et, one_rep, {0: 0}, horizon=None)
    ok_f, cex_f = check_stationary_replacement(
        Ro, full_environment(Ro.inputs, Ro.outputs), one_rep, {0: 0}, horizon=None
    )
    _require(ok_t and not ok_f, "toggle replacement context dependence")
    out["toggle_offload"] = {
        "one_state": one,
        "profile_infinite": {
            "state_classes": profile["state_classes"],
            "bits": profile["bits"],
            "classes": profile["classes"],
        },
        "paired_infinite": paired,
        "product_min": {"states": prod_min.state_count, "bits": prod_min.bits},
        "quotient": quot,
        "ordinary_min": {"states": ordinary.state_count, "bits": ordinary.bits},
        "ordinary_observability_rank": obs_rank,
        "one_state_valid_in_toggle": ok_t,
        "one_state_valid_in_full": ok_f,
        "one_state_full_counterexample": cex_f,
        "c_arb_bits_exact": 0,
        "differs_from_ordinary_min": ordinary.bits != 0,
        "differs_from_observability_rank": obs_rank != 0,
        "profile_overestimates_arbitrary": profile["bits"] != 0,
    }
    for T in (1, 2):
        prof_t = contextual_profile_classes(Ro, Et, T)
        out["toggle_offload"][f"finite_T{T}"] = {
            "profile_layer_counts": prof_t["layer_class_counts"],
            "profile_bits": prof_t["bits"],
        }

    # --- Feedback parity environment ---
    Rf = feedback_parity_region()
    Efb = parity_feedback_environment()
    Efempty = empty_environment(Rf.inputs, Rf.outputs, 0)
    refine_fb = find_environment_refinement(Efempty, Efb)
    _require(refine_fb is not None, "empty context should refine to feedback parity context")
    empty_one = find_one_state_replacements(Rf, Efempty, horizon=None)
    fb_one = find_one_state_replacements(Rf, Efb, horizon=None)
    fb_valid_R = check_stationary_replacement(Rf, Efb, Rf, {0: 0}, horizon=None)
    fb_profile = contextual_profile_classes(Rf, Efb, None)
    fb_paired = paired_environment_lower_bound(Rf, Efb, None)
    _require(empty_one["exact_zero_bits"], "feedback example empty context C=0")
    _require(not fb_one["exact_zero_bits"], "feedback example needs >1 state")
    _require(fb_valid_R[0], "R itself is a 2-state valid feedback replacement")
    _require(fb_profile["bits"] == 1 and fb_paired["lower_bound_bits"] == 1,
             "feedback example exact 1-bit complexity")
    feedback_strict = {
        "empty_one_state": empty_one,
        "feedback_one_state": fb_one,
        "R_valid_in_feedback": fb_valid_R,
        "profile_infinite": {
            "state_classes": fb_profile["state_classes"],
            "bits": fb_profile["bits"],
        },
        "paired_infinite": fb_paired,
        "product_min_classes": fb_profile["product_min_classes"],
        "c_arb_bits_empty_exact": 0,
        "c_arb_bits_feedback_exact": 1,
        "strict_increase": True,
        "refinement_witness": {
            "input_embedding": refine_fb.input_embedding,
            "output_map": refine_fb.output_map,
            "relation_size": len(refine_fb.relation),
        },
    }
    for T in (1, 2, 3, 4):
        prof_t = contextual_profile_classes(Rf, Efb, T)
        feedback_strict[f"finite_T{T}"] = {
            "profile_layer_counts": prof_t["layer_class_counts"],
            "profile_bits": prof_t["bits"],
        }
    out["feedback_strict"] = feedback_strict

    # --- Nonlinear observation ---
    aff = nonlinear_observation_affine()
    Rn = aff.to_mealy()
    En = nonlinear_observation_environment()
    ordinary_n = minimize_mealy(Rn)
    profile_n = contextual_profile_classes(Rn, En, None)
    paired_n = paired_environment_lower_bound(Rn, En, None)
    rep_n, im_n = replacement_from_singleton_state_quotient(Rn, En)
    rep_n_summary = _replacement_summary(Rn, En, rep_n, im_n, None)
    quot_n = minimal_quotient_cost(Rn, En, None)
    _require(ordinary_n.state_count == 4, "nonlinear example ordinary min")
    _require(profile_n["state_classes"] == 3 and profile_n["bits"] == 2,
             "nonlinear example has 3 contextual classes")
    _require(profile_n["state_classes"] not in (1, 2, 4), "nonlinear class count is not a power of two")
    _require(rep_n_summary["valid"] and
             rep_n_summary["coupled_counts"]["replacement_states_reachable"] == 3,
             "nonlinear replacement has 3 states")
    _require(paired_n["lower_bound_states"] == 3, "nonlinear paired lower bound 3")
    out["nonlinear_observation"] = {
        "ordinary_min": {"states": ordinary_n.state_count, "bits": ordinary_n.bits},
        "ordinary_observability_rank": aff.ordinary_observability_rank(),
        "affine_rank_predicted_states": 1 << aff.ordinary_observability_rank(),
        "profile": {
            "state_classes": profile_n["state_classes"],
            "bits": profile_n["bits"],
            "classes": profile_n["classes"],
        },
        "paired": paired_n,
        "replacement": rep_n_summary,
        "quotient": quot_n,
        "c_arb_bits_exact": 2,
        "exact_state_count": 3,
        "non_power_of_two_classes": True,
    }

    # --- Linear context bridge / restricted inputs ---
    aff_ns = non_subspace_input_affine()
    ns = linear_context_states_equivalence(aff_ns, [1], None)
    aff_r = restricted_affine_context_example()
    rr = linear_context_states_equivalence(aff_r, [0], None)
    _require(ns["exact_class_count"] == 3 and ns["linear_predicted_states"] == 4,
             "non-subspace allowed input exposes rank overestimate")
    _require(rr["exact_class_count"] == 2 and rr["exact_bits"] == 1 and
             rr["linear_rank"] == 1 and aff_r.ordinary_observability_rank() == 2,
             "restricted input separates ordinary observability rank from contextual C")
    out["linear_context_examples"] = {
        "non_subspace_allowed_input": {
            k: ns[k] for k in [
                "allowed_inputs", "exact_class_count", "exact_bits",
                "linear_rank", "linear_predicted_states", "linear_predicted_bits",
            ]
        } | {"classes": [sorted(c, key=repr) for c in ns["classes"]]},
        "restricted_input": {
            k: rr[k] for k in [
                "allowed_inputs", "exact_class_count", "exact_bits",
                "linear_rank", "linear_predicted_states", "linear_predicted_bits",
            ]
        } | {
            "ordinary_uncontextual_observability_rank": aff_r.ordinary_observability_rank(),
            "classes": [sorted(c, key=repr) for c in rr["classes"]],
        },
    }
    return out


def check_composition() -> dict[str, Any]:
    R1 = canonical_region()
    E1 = canonical_environment()
    R2 = feedback_parity_region()
    E2 = full_environment(R2.inputs, R2.outputs)
    Rprod = product_region(R1, R2)
    Eprod = product_environment(E1, E2)

    R1p, im1 = replacement_from_singleton_state_quotient(R1, E1)
    R2p = R2  # valid in full context and 2 states
    im2 = {0: 0}
    Rprod_p = product_region(R1p, R2p)
    im_prod = {(s1, s2): (im1[s1], im2[s2]) for s1 in R1.initial for s2 in R2.initial}

    ok_c, cex_c = check_stationary_replacement(Rprod, Eprod, Rprod_p, im_prod, horizon=None)
    _require(ok_c, f"product replacement failed: {cex_c}")
    counts = replacement_coupled_state_counts(Rprod, Eprod, Rprod_p, im_prod)
    c1 = contextual_profile_classes(R1, E1, None)
    c2 = contextual_profile_classes(R2, E2, None)
    cp = contextual_profile_classes(Rprod, Eprod, None)
    paired_p = paired_environment_lower_bound(Rprod, Eprod, None)
    _require(c1["bits"] == 1 and c2["bits"] == 1, "component contextual bits")
    _require(cp["bits"] == 2 and cp["state_classes"] == 4, "product contextual profile")
    _require(cp["state_classes"] <= c1["state_classes"] * c2["state_classes"],
             "profile submultiplicativity")
    _require(counts["persistent_bits"] == 2 <= c1["bits"] + c2["bits"],
             "state-count composition inequality")
    _require(paired_p["lower_bound_bits"] == 2, "composition paired lower bound")
    _require(counts["replacement_states_reachable"] <= 2 * 2,
             "product replacement states bound")

    return {
        "component_1": {
            "profile_bits": c1["bits"],
            "profile_classes": c1["state_classes"],
            "replacement_states": replacement_coupled_state_counts(
                R1, E1, R1p, im1
            )["replacement_states_reachable"],
        },
        "component_2": {
            "profile_bits": c2["bits"],
            "profile_classes": c2["state_classes"],
            "replacement_states": 2,
        },
        "product": {
            "profile_bits": cp["bits"],
            "profile_classes": cp["state_classes"],
            "paired": paired_p,
            "replacement_valid": ok_c,
            "replacement_counts": counts,
            "inequality_bits": "C(R1 x R2 | E1 x E2) <= C(R1|E1) + C(R2|E2)",
            "satisfied": counts["persistent_bits"] <= c1["bits"] + c2["bits"],
        },
    }


def check_law_dependence() -> dict[str, Any]:
    """Exact rational demonstration that distributional equivalence can depend on input law."""
    from itertools import product as it_product

    # Deterministic self-loop machines: s0 outputs 1 on input0, 0 on input1;
    # s1 is the complement.  Under i.i.d. fair inputs, both generate uniform
    # output words of every length.  Under all-zero input, they differ.
    def out(state: int, a: int) -> int:
        if state == 0:
            return 1 if a == 0 else 0
        return 0 if a == 0 else 1

    horizon = 2
    fair_distributions = {}
    for state in (0, 1):
        dist: dict[tuple[int, ...], Fraction] = {}
        for input_word in it_product((0, 1), repeat=horizon):
            output_word = tuple(out(state, a) for a in input_word)
            dist[output_word] = dist.get(output_word, Fraction(0)) + Fraction(1, 2 ** horizon)
        fair_distributions[state] = dist
    equal_under_fair = fair_distributions[0] == fair_distributions[1]
    all_zero_output = {
        state: tuple(out(state, 0) for _ in range(horizon)) for state in (0, 1)
    }
    _require(equal_under_fair, "fair-law output distributions should coincide")
    _require(all_zero_output[0] != all_zero_output[1], "all-zero input should separate states")
    return {
        "horizon": horizon,
        "fair_law_distribution_state0": {str(k): v for k, v in fair_distributions[0].items()},
        "fair_law_distribution_state1": {str(k): v for k, v in fair_distributions[1].items()},
        "equal_under_fair_iid_law": equal_under_fair,
        "all_zero_output_state0": all_zero_output[0],
        "all_zero_output_state1": all_zero_output[1],
        "different_under_all_zero_input": all_zero_output[0] != all_zero_output[1],
        "caveat": (
            "Distributional equivalence under a fixed input law is law-dependent; "
            "this deterministic-transducer example shows the input law alone changes "
            "residual equivalence.  Stochastic transitions additionally require "
            "probabilistic bisimulation/lumpability rather than deterministic "
            "residual-class transitions."
        ),
    }


def run_checks() -> dict[str, Any]:
    results = {
        "schema": "contextual_theory_lane1_v1",
        "canonical": check_canonical(),
        "environments_monotonicity": check_environments_and_monotonicity(),
        "counterexamples": check_counterexamples(),
        "composition": check_composition(),
        "law_dependence_caveat": check_law_dependence(),
    }
    return to_jsonable(results)


def main() -> None:
    results = run_checks()
    out = Path(__file__).resolve().parent / "results.json"
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
