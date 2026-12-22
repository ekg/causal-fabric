"""Exact unary-context predictor and cost helpers for Round 6 lane 3.

The positive theorem implemented here concerns the existing declared model of
``experiments.r5b_predictors.core``: a finite total deterministic Mealy region
R and a one-state open-loop partial-observation context E=(allowed_inputs, mu)
with unbounded horizon.  The restricted class is:

  * ``allowed_inputs`` is a singleton ``{a}``;
  * the initial set is a singleton ``{s0}``;
  * observation is total on the active-reachable trajectory (no ``DC``).

Under those hypotheses the entire active-reachable behaviour is the single
ultimately periodic observed output stream

    y_t = mu(lambda(delta^t(s0, a), a)),   t >= 0.

The minimal preperiod ``p >= 0`` and period ``q >= 1`` of that stream predict
``C_arb`` states = p + q exactly.  When the full input alphabet is also the
singleton ``{a}``, the raw output stream has minimal preperiod/period
``(p_raw, q_raw)`` and predicts ``C_quot`` states = p_raw + q_raw.  The summary
``(p, q)`` is two integers in ``[0, n]`` (at most ``2*ceil_log2(n+1)`` bits)
and is computed by following at most ``n`` distinct states, i.e. at most
``2n`` table-entry queries.

All operations are exact integer/table computations.
"""

from __future__ import annotations

from typing import Any, Hashable, Sequence

from experiments.context4_partial.semantics import (
    MealyMachine,
    PartialObservationContext,
    ceil_log2,
    validate_context,
    validate_machine,
)

from experiments.r5b_predictors.core import is_dc


def _require_single_active_input(ctx: PartialObservationContext) -> Hashable:
    allowed = tuple(ctx.allowed_inputs)
    if len(allowed) != 1:
        raise ValueError(
            "unary theorem requires exactly one allowed input; got "
            f"{allowed!r}"
        )
    return allowed[0]


def unary_trajectory(
    region: MealyMachine, ctx: PartialObservationContext
) -> dict[str, Any]:
    """Exact trajectory under the single allowed input until first state repeat.

    Returns the distinct visited states, their observed and raw output labels,
    and the state preperiod ``mu`` and cycle length ``lam``.  Requires a
    singleton initial state and singleton active input alphabet.
    """
    validate_machine(region)
    validate_context(region, ctx)
    if len(region.initial) != 1:
        raise ValueError(
            "unary theorem requires a singleton initial set; got "
            f"{region.initial!r}"
        )
    a = _require_single_active_input(ctx)
    s = region.initial[0]
    seen: dict[Hashable, int] = {}
    states: list[Hashable] = []
    observed: list[Any] = []
    raw: list[Any] = []
    while s not in seen:
        seen[s] = len(states)
        states.append(s)
        raw_label = region.output[(s, a)]
        raw.append(raw_label)
        observed.append(ctx.observation_map[raw_label])
        s = region.transition[(s, a)]
    mu = seen[s]
    lam = len(states) - mu
    return {
        "input": a,
        "states": tuple(states),
        "observed": tuple(observed),
        "raw": tuple(raw),
        "mu": mu,
        "lambda": lam,
    }


def minimal_preperiod_period(
    values: Sequence[Any], mu: int, lam: int
) -> tuple[int, int]:
    """Minimal (p, q) with y_{t+q}=y_t for all t>=p.

    ``values`` is a finite prefix of length ``mu + lam`` of the eventually
    periodic infinite stream whose state trajectory enters a cycle of length
    ``lam`` at index ``mu``.  Returns the unique minimal preperiod p >= 0 and
    for that p the minimal period q >= 1.  The search is bounded by
    ``p <= mu`` and ``q <= lam`` because the tail from ``mu`` is periodic with
    period ``lam``.
    """
    if len(values) != mu + lam:
        raise ValueError(
            f"values length {len(values)} must equal mu+lam={mu + lam}"
        )
    if mu < 0 or lam < 1:
        raise ValueError("require mu>=0 and lam>=1")

    def at(index: int) -> Any:
        if index < len(values):
            return values[index]
        return values[mu + (index - mu) % lam]

    # Checking t in [p, mu+lam) is exact: indices >= mu are lam-periodic, so
    # one full lam-block of residues covers every t >= max(p, mu); indices
    # p..mu-1 are finite and checked directly.
    for p in range(mu + 1):
        for q in range(1, lam + 1):
            if all(at(t) == at(t + q) for t in range(p, mu + lam)):
                return p, q
    raise RuntimeError("eventually periodic stream must have a period <= lam")


def unary_summary(
    region: MealyMachine, ctx: PartialObservationContext
) -> dict[str, Any]:
    """Compute the exact cheap unary summary and its cost predictions.

    Raises ``ValueError`` if the context is not unary, the initial set is not a
    singleton, or the active-reachable observed stream contains ``DC``.  For
    ``C_quot`` the exact prediction is provided only when ``region.inputs`` is
    a singleton as well (no hidden interface inputs); otherwise
    ``predicted_c_quot_states`` is ``None`` because C_quot depends on the full
    interface and is not determined by the unary stream.
    """
    traj = unary_trajectory(region, ctx)
    observed = traj["observed"]
    raw = traj["raw"]
    mu = traj["mu"]
    lam = traj["lambda"]
    if any(is_dc(label) for label in observed):
        raise ValueError(
            "unary_summary requires total observation (no DC on the reachable "
            "trajectory)"
        )
    p_obs, q_obs = minimal_preperiod_period(observed, mu, lam)
    p_raw, q_raw = minimal_preperiod_period(raw, mu, lam)
    c_arb_states = p_obs + q_obs
    n = len(region.states)
    bits_per_integer = ceil_log2(n + 1)

    if len(region.inputs) == 1:
        c_quot_states = p_raw + q_raw
        c_quot_bits = ceil_log2(c_quot_states)
    else:
        c_quot_states = None
        c_quot_bits = None

    return {
        "n": n,
        "mu": mu,
        "lambda": lam,
        "p_obs": p_obs,
        "q_obs": q_obs,
        "p_raw": p_raw,
        "q_raw": q_raw,
        "predicted_c_arb_states": c_arb_states,
        "predicted_c_arb_bits": ceil_log2(c_arb_states),
        "predicted_c_quot_states": c_quot_states,
        "predicted_c_quot_bits": c_quot_bits,
        "summary_bits": 2 * bits_per_integer,
        "trajectory_queries": 2 * (len(traj["states"])),
        "trajectory_states": len(traj["states"]),
        "observed_stream_prefix": list(observed),
        "raw_stream_prefix": list(raw),
    }


def build_unary_region(
    n: int,
    transitions: Sequence[int],
    outputs: Sequence[int],
    initial: int,
    input_symbol: Hashable = "a",
    output_alphabet: Sequence[Any] = (0, 1),
    name: str = "R_unary",
) -> MealyMachine:
    """Construct a unary deterministic Mealy region from one transition/output per state."""
    if len(transitions) != n or len(outputs) != n:
        raise ValueError("transitions and outputs must have length n")
    states = tuple(range(n))
    inputs = (input_symbol,)
    trans = {(s, input_symbol): transitions[s] for s in states}
    out = {(s, input_symbol): outputs[s] for s in states}
    return MealyMachine(
        name=name,
        states=states,
        inputs=inputs,
        outputs=tuple(output_alphabet),
        transition=trans,
        output=out,
        initial=(initial,),
    )


def build_unary_context(
    observation_map: dict[Any, Any],
    input_symbol: Hashable = "a",
    name: str = "E_unary",
) -> PartialObservationContext:
    return PartialObservationContext(
        name=name,
        allowed_inputs=(input_symbol,),
        observation_map=observation_map,
    )
