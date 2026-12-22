"""Formal model registry for the Round-8 X4 A/B/C bridge.

The lane compares three families of formal objects:

* ``A`` -- SLP-compressed spacetime prediction for a fixed radius-one CA:
  instance ``(R, G, i, T)`` (or rule in input), row represented by a
  straight-line program ``G``, output ``w_T[i]``.
* ``B`` -- reduction/gadget target model used for Rule-110 (and q-ary
  universal CA) hardness: an instance map from a machine/circuit problem to a
  CA prediction instance, optionally a uniform local block simulation
  (gadget) ``E o F_q = F_bin o E``.
* ``C`` -- clock-free partial-observation/feedback interface realization: a
  finite time-invariant interface process ``P=(Pi,Sigma,S,S0,delta)`` with
  partial deterministic transitions, bus composition with partial projections,
  observation projection and optional feedback wiring; cost is a vector.

This module contains only the machine-readable declarations.  The exact
finite checks that distinguish every axis value live in ``core.py``,
``counterexamples.py`` and ``checks.py``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


AXES: dict[str, tuple[str, ...]] = {
    # Model A/B rule representation axes.
    "rule_encoding": (
        "fixed_8bit_eca",
        "rule_in_input_8bit",
        "fixed_qary_universal",
        "rule_table_in_input_qary",
    ),
    "time_encoding": ("unary_T", "binary_T"),
    "row_representation": (
        "explicit",
        "slp_arbitrary",
        "slp_seed_padding",
        "pure_periodic",
    ),
    "boundary": ("periodic_ring", "zero_padded_line"),
    "slp_access": ("black_box_cell_queries", "slp_structure"),
    "output": ("single_bit", "whole_row", "light_cone_field"),
    # Model B reduction/gadget axes.
    "reduction_kind": (
        "decision_reduction",
        "local_gadget_homomorphism",
        "block_simulation",
    ),
    # Model C interface axes.
    "c_observation": ("total", "hidden", "coarsened"),
    "c_feedback": ("open_loop", "closed_bus"),
    "c_phase": ("free_clock_layered", "time_invariant", "explicit_clock"),
    # Cost units kept separate across A/B/C.
    "cost_unit": (
        "slp_node_visits",
        "blackbox_cell_queries",
        "local_rule_evaluations",
        "input_bits",
        "output_bits",
        "memory_bits",
        "persistent_state_bits",
        "table_entries",
        "program_bits",
        "sensor_channels",
        "actuator_channels",
        "read_events",
        "horizon_ticks",
        "wallclock_durations",
        "gadget_width",
        "gadget_time_dilation",
        "clock_stream_bits",
        "rule_table_bits",
    ),
}


@dataclass(frozen=True)
class PredictionModel:
    """Model A: one-shot compressed prediction."""

    name: str
    rule_encoding: tuple[str, ...]
    time_encoding: tuple[str, ...]
    row_representation: tuple[str, ...]
    boundary: tuple[str, ...]
    slp_access: tuple[str, ...]
    output: tuple[str, ...]
    target_quantity: str


MODEL_A = PredictionModel(
    name="A_slp_ca_prediction",
    rule_encoding=("fixed_8bit_eca", "rule_in_input_8bit"),
    time_encoding=("unary_T", "binary_T"),
    row_representation=("explicit", "slp_arbitrary", "slp_seed_padding", "pure_periodic"),
    boundary=("periodic_ring", "zero_padded_line"),
    slp_access=("black_box_cell_queries", "slp_structure"),
    output=("single_bit", "whole_row", "light_cone_field"),
    target_quantity="one output bit w_T[i] after T synchronous rule applications",
)


@dataclass(frozen=True)
class ReductionModel:
    """Model B: instance reduction or local gadget simulation target."""

    name: str
    reduction_kind: tuple[str, ...]
    rule_encoding: tuple[str, ...]
    time_encoding: tuple[str, ...]
    row_representation: tuple[str, ...]
    boundary: tuple[str, ...]
    hypotheses: tuple[str, ...]
    claimed_transfer: str


MODEL_B = ReductionModel(
    name="B_rule110_reduction_gadget",
    reduction_kind=("decision_reduction", "local_gadget_homomorphism", "block_simulation"),
    rule_encoding=("fixed_8bit_eca", "fixed_qary_universal", "rule_table_in_input_qary"),
    time_encoding=("unary_T", "binary_T"),
    row_representation=("explicit", "slp_arbitrary", "slp_seed_padding", "pure_periodic"),
    boundary=("periodic_ring", "zero_padded_line"),
    hypotheses=("H1", "H110_ring", "none_for_local_lemmas"),
    claimed_transfer=(
        "instance-answer preservation (decision reduction) or trajectory commutation "
        "E o F_q^t = F_bin^t o E (gadget); these are distinct properties"
    ),
)


@dataclass(frozen=True)
class RealizationModel:
    """Model C: time-invariant partial-observation/feedback realization."""

    name: str
    c_observation: tuple[str, ...]
    c_feedback: tuple[str, ...]
    c_phase: tuple[str, ...]
    interface: str
    cost_units: tuple[str, ...]
    validity: str


MODEL_C = RealizationModel(
    name="C_clockfree_partial_feedback",
    c_observation=("total", "hidden", "coarsened"),
    c_feedback=("open_loop", "closed_bus"),
    c_phase=("free_clock_layered", "time_invariant", "explicit_clock"),
    interface=(
        "partial deterministic interface process P=(Pi,Sigma,S,S0,delta); "
        "bus events with partial projections; observation projection pi_O; "
        "feedback is event sharing on a cyclic bus"
    ),
    cost_units=(
        "persistent_state_bits",
        "table_entries",
        "program_bits",
        "sensor_channels",
        "actuator_channels",
        "read_events",
        "horizon_ticks",
        "wallclock_durations",
        "clock_stream_bits",
    ),
    validity=(
        "for every source initial state and every allowed environment trace up "
        "to declared horizon h, observed realization traces equal source traces"
    ),
)


MODEL_SPECS: dict[str, Any] = {
    "A": MODEL_A,
    "B": MODEL_B,
    "C": MODEL_C,
}


# Identifications that the bridge explicitly forbids.  Each entry names the
# axis pair, the exact counterexample computed in checks.py, and the status
# of the corresponding restricted bridge if one exists.
FORBIDDEN_IDENTIFICATIONS: tuple[dict[str, str], ...] = (
    {
        "id": "fixed_rule_vs_rule_input",
        "forbidden": "treating fixed-ECA and q-ary rule-table-input complexity as one axis",
        "counterexample": "rule_table_bits_and_eca_lookup",
        "bridge": "finite_eca_fixed_input_collapse",
    },
    {
        "id": "unary_T_vs_binary_T",
        "forbidden": "transferring a unary-T P-completeness statement to binary T unchanged",
        "counterexample": "time_encoding_input_bits",
        "bridge": "pure_periodic_collapse_with_binary_T",
    },
    {
        "id": "explicit_row_vs_slp_row",
        "forbidden": "identifying explicit-row and SLP-row complexity at binary T",
        "counterexample": "explicit_vs_slp_size",
        "bridge": "explicit_to_slp_reduction_preserves",
    },
    {
        "id": "ring_vs_zero_padded_line",
        "forbidden": "using line prediction formulas on a wrapping ring",
        "counterexample": "boundary_line_ring_witnesses",
        "bridge": "window_lemma_nonwrapping_cone",
    },
    {
        "id": "query_vs_sensor_channel",
        "forbidden": "identifying A black-box cell queries with C sensor channels or READ events",
        "counterexample": "rule102_queries_vs_channels",
        "bridge": "ca_block_interface_embedding",
    },
    {
        "id": "observation_vs_feedback",
        "forbidden": "identifying hiding/coarsening observation with cyclic feedback wiring",
        "counterexample": "observation_feedback_factorial",
        "bridge": "ring_feedback_bus_isomorphism",
    },
    {
        "id": "state_bits_vs_table_entries",
        "forbidden": "scalarising persistent bits and transition/program entries",
        "counterexample": "cost_unit_witnesses",
        "bridge": "cost_vector_required",
    },
    {
        "id": "horizon_vs_wallclock",
        "forbidden": "treating interaction event count/horizon as wall-clock duration",
        "counterexample": "event_units_witness",
        "bridge": "event_interface_separation",
    },
    {
        "id": "reduction_vs_gadget_homomorphism",
        "forbidden": "reading a q-ary rule-in-input decision reduction as a fixed binary Rule-110 gadget",
        "counterexample": "block_gadget_obstruction",
        "bridge": "cvp_qary_reduction_small_check",
    },
)


def axis_registry() -> dict[str, Any]:
    """Serialisable declaration used in results.json and the tests."""
    return {
        "axes": {k: list(v) for k, v in AXES.items()},
        "models": {
            "A": {
                "name": MODEL_A.name,
                "rule_encoding": list(MODEL_A.rule_encoding),
                "time_encoding": list(MODEL_A.time_encoding),
                "row_representation": list(MODEL_A.row_representation),
                "boundary": list(MODEL_A.boundary),
                "slp_access": list(MODEL_A.slp_access),
                "output": list(MODEL_A.output),
                "target_quantity": MODEL_A.target_quantity,
            },
            "B": {
                "name": MODEL_B.name,
                "reduction_kind": list(MODEL_B.reduction_kind),
                "rule_encoding": list(MODEL_B.rule_encoding),
                "time_encoding": list(MODEL_B.time_encoding),
                "row_representation": list(MODEL_B.row_representation),
                "boundary": list(MODEL_B.boundary),
                "hypotheses": list(MODEL_B.hypotheses),
                "claimed_transfer": MODEL_B.claimed_transfer,
            },
            "C": {
                "name": MODEL_C.name,
                "c_observation": list(MODEL_C.c_observation),
                "c_feedback": list(MODEL_C.c_feedback),
                "c_phase": list(MODEL_C.c_phase),
                "interface": MODEL_C.interface,
                "cost_units": list(MODEL_C.cost_units),
                "validity": MODEL_C.validity,
            },
        },
        "forbidden_identifications": [dict(x) for x in FORBIDDEN_IDENTIFICATIONS],
    }


def validate_registry() -> list[str]:
    """Return a list of declaration errors (empty means consistent)."""
    errors: list[str] = []
    for key, model in MODEL_SPECS.items():
        if not model.name:
            errors.append(f"model {key} has empty name")
    for item in FORBIDDEN_IDENTIFICATIONS:
        if not item["counterexample"] or not item["bridge"] or not item["forbidden"]:
            errors.append(f"incomplete forbidden identification {item.get('id')}")
    for field in (
        "rule_encoding",
        "time_encoding",
        "row_representation",
        "boundary",
        "slp_access",
        "output",
    ):
        allowed = set(AXES[field])
        for value in getattr(MODEL_A, field):
            if value not in allowed:
                errors.append(f"MODEL_A.{field} unknown value {value}")
    for field in ("reduction_kind", "rule_encoding", "time_encoding", "row_representation", "boundary"):
        allowed = set(AXES[field])
        for value in getattr(MODEL_B, field):
            if value not in allowed:
                errors.append(f"MODEL_B.{field} unknown value {value}")
    for field in ("c_observation", "c_feedback", "c_phase"):
        allowed = set(AXES[field])
        for value in getattr(MODEL_C, field):
            if value not in allowed:
                errors.append(f"MODEL_C.{field} unknown value {value}")
    allowed_costs = set(AXES["cost_unit"])
    for unit in MODEL_C.cost_units:
        if unit not in allowed_costs:
            errors.append(f"MODEL_C unknown cost unit {unit}")
    return errors
