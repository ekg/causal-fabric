"""Canonical small fixtures for the lane-9 cross-model bridge.

These are candidate shared Round-3 fixtures:
(a) a finite-state contextual quotient, and
(b) the matching linear contextual rank profile.

They are defined directly from the model equations in notes.md and are small
enough to reproduce by hand or by exhaustive enumeration.
"""

from __future__ import annotations

from typing import Dict

from .counterexamples import nonlinear_output_counterexample
from .linear_bridge import compare_linear_quotient_and_rank
from .tensor_bridge import contextual_linear_rank


LINEAR_FIXTURE_SPEC: Dict = {
    "name": "bridge_linear_swap_sensor_x0_horizon2",
    "n": 2,
    "a_rows": [0b10, 0b01],  # swap (x0,x1) -> (x1,x0)
    "b_cols": [0b01],  # scalar input adds e0
    "c_rows": [0b01],  # y_t = x_t[0]
    "T": 2,
    "x0_basis": None,  # full F_2^2
    "u_basis": None,  # full scalar input subspace F_2
    "w_rows": None,  # full output y_t
    "observed_times": (0, 1, 2),
}

LINEAR_FIXTURE_EXPECTED: Dict = {
    "contextual_ranks": [2, 2, 1],
    "class_counts": [4, 4, 2],
    "persistent_bits": 2,
    "reachable_difference_dims": [2, 2, 2],
}

ZERO_INIT_FIXTURE_SPEC: Dict = {
    "name": "bridge_linear_swap_sensor_x0_zero_init",
    "n": 2,
    "a_rows": [0b10, 0b01],
    "b_cols": [0b01],
    "c_rows": [0b01],
    "T": 2,
    "x0_basis": [],  # fixed zero initial state
    "u_basis": None,
    "w_rows": None,
    "observed_times": (0, 1, 2),
}

ZERO_INIT_FIXTURE_EXPECTED: Dict = {
    "contextual_ranks": [0, 1, 1],
    "class_counts": [1, 2, 2],
    "persistent_bits": 1,
    "reachable_difference_dims": [0, 1, 2],
}

NONLINEAR_FIXTURE_EXPECTED: Dict = {
    "class_counts": [3, 3],
    "persistent_bits": 2,
    "classes": [[0, 2], [1], [3]],
    "not_power_of_two": True,
    "affine_coset_partition": False,
}


def linear_fixture_report() -> dict:
    comp = compare_linear_quotient_and_rank(
        LINEAR_FIXTURE_SPEC["a_rows"],
        LINEAR_FIXTURE_SPEC["b_cols"],
        LINEAR_FIXTURE_SPEC["c_rows"],
        LINEAR_FIXTURE_SPEC["T"],
        x0_basis=LINEAR_FIXTURE_SPEC["x0_basis"],
        u_basis=LINEAR_FIXTURE_SPEC["u_basis"],
        w_rows=LINEAR_FIXTURE_SPEC["w_rows"],
        observed_times=LINEAR_FIXTURE_SPEC["observed_times"],
    )
    ranks = [layer["contextual_rank"] for layer in comp["profile"]["layers"]]
    r_dims = [layer["reachable_difference_dim"] for layer in comp["profile"]["layers"]]
    report = {
        "spec": LINEAR_FIXTURE_SPEC,
        "expected": LINEAR_FIXTURE_EXPECTED,
        "contextual_ranks": ranks,
        "class_counts": comp["quotient"]["class_counts"],
        "persistent_bits": comp["quotient"]["persistent_bits"],
        "reachable_difference_dims": r_dims,
        "quotient_classes": comp["quotient"]["classes"],
        "affine_coset_partition": comp["affine_coset_partition"],
        "transitions_well_defined": comp["quotient"]["transitions_well_defined"],
        "matches_expected": bool(
            ranks == LINEAR_FIXTURE_EXPECTED["contextual_ranks"]
            and comp["quotient"]["class_counts"]
            == LINEAR_FIXTURE_EXPECTED["class_counts"]
            and comp["quotient"]["persistent_bits"]
            == LINEAR_FIXTURE_EXPECTED["persistent_bits"]
            and r_dims == LINEAR_FIXTURE_EXPECTED["reachable_difference_dims"]
        ),
        "all_ok": comp["all_ok"],
    }
    return report


def zero_init_fixture_report() -> dict:
    comp = compare_linear_quotient_and_rank(
        ZERO_INIT_FIXTURE_SPEC["a_rows"],
        ZERO_INIT_FIXTURE_SPEC["b_cols"],
        ZERO_INIT_FIXTURE_SPEC["c_rows"],
        ZERO_INIT_FIXTURE_SPEC["T"],
        x0_basis=ZERO_INIT_FIXTURE_SPEC["x0_basis"],
        u_basis=ZERO_INIT_FIXTURE_SPEC["u_basis"],
        w_rows=ZERO_INIT_FIXTURE_SPEC["w_rows"],
        observed_times=ZERO_INIT_FIXTURE_SPEC["observed_times"],
    )
    ranks = [layer["contextual_rank"] for layer in comp["profile"]["layers"]]
    r_dims = [layer["reachable_difference_dim"] for layer in comp["profile"]["layers"]]
    return {
        "spec": ZERO_INIT_FIXTURE_SPEC,
        "expected": ZERO_INIT_FIXTURE_EXPECTED,
        "contextual_ranks": ranks,
        "class_counts": comp["quotient"]["class_counts"],
        "persistent_bits": comp["quotient"]["persistent_bits"],
        "reachable_difference_dims": r_dims,
        "quotient_classes": comp["quotient"]["classes"],
        "affine_coset_partition": comp["affine_coset_partition"],
        "matches_expected": bool(
            ranks == ZERO_INIT_FIXTURE_EXPECTED["contextual_ranks"]
            and comp["quotient"]["class_counts"]
            == ZERO_INIT_FIXTURE_EXPECTED["class_counts"]
            and comp["quotient"]["persistent_bits"]
            == ZERO_INIT_FIXTURE_EXPECTED["persistent_bits"]
            and r_dims == ZERO_INIT_FIXTURE_EXPECTED["reachable_difference_dims"]
        ),
        "all_ok": comp["all_ok"],
    }


def nonlinear_fixture_report() -> dict:
    ce = nonlinear_output_counterexample()
    report = {
        "spec": {
            "name": "bridge_nonlinear_output_three_classes",
            "n": 2,
            "T": 1,
            "output_map": "h(x0,x1) = (x0, x0 AND x1)",
            "dynamics": "identity on GF(2)^2, single zero input symbol",
        },
        "expected": NONLINEAR_FIXTURE_EXPECTED,
        "class_counts": ce["class_counts"],
        "classes": ce["classes"],
        "persistent_bits": ce["persistent_bits"],
        "not_power_of_two": ce["not_power_of_two"],
        "affine_coset_partition": ce["affine_coset_partition"],
        "matches_expected": bool(
            ce["class_counts"] == NONLINEAR_FIXTURE_EXPECTED["class_counts"]
            and ce["persistent_bits"] == NONLINEAR_FIXTURE_EXPECTED["persistent_bits"]
            and ce["classes"][0] == NONLINEAR_FIXTURE_EXPECTED["classes"]
            and ce["not_power_of_two"] is True
            and ce["affine_coset_partition"] is False
        ),
    }
    return report


def static_tensor_fixture_report() -> dict:
    """Small static contextual rank fixture: M=swap, U=span(e0), W full.

    M e0 = e1 has rank 1; restricting W to output coordinate 0 kills it.
    """
    # M rows: (M x)_0 = x1, (M x)_1 = x0.
    m_rows = [0b10, 0b01]
    u_basis = [0b01]
    w_rows = [0b01, 0b10]
    direct = contextual_linear_rank(m_rows, u_basis, w_rows)
    killed = contextual_linear_rank(m_rows, u_basis, [0b01])
    return {
        "spec": {
            "name": "bridge_static_swap_restricted",
            "m_rows": m_rows,
            "u_basis": u_basis,
            "w_rows": w_rows,
        },
        "r": direct["r"],
        "expected_r": 1,
        "composed_rows": direct["composed_rows"],
        "restricted_rows": direct["restricted_rows"],
        "r_with_W_killing_output1": killed["r"],
        "matches_expected": direct["r"] == 1 and killed["r"] == 0,
    }
