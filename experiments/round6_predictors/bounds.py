"""Exact query and one-way communication lower-bound families (Round 6 lane 3).

All witnesses are total deterministic binary Mealy machines in the declared
Round 5B model.  Every cost value is computed by the exact generic solver in
``experiments.r5b_predictors.core.cost_summary``.
"""

from __future__ import annotations

from functools import lru_cache
from itertools import product
from typing import Any, Sequence

from experiments.context4_partial.semantics import MealyMachine, PartialObservationContext

from experiments.r5b_predictors.core import cost_summary


# ---------------------------------------------------------------------------
# Contexts
# ---------------------------------------------------------------------------


def full_observation_context(
    inputs: Sequence[Any] = (0, 1),
    outputs: Sequence[Any] = (0, 1),
    name: str = "E_full",
) -> PartialObservationContext:
    return PartialObservationContext(
        name=name,
        allowed_inputs=tuple(inputs),
        observation_map={b: b for b in outputs},
    )


def unary_context(
    input_symbol: Any = "a",
    output_alphabet: Sequence[Any] = (0, 1),
    name: str = "E_unary",
) -> PartialObservationContext:
    return PartialObservationContext(
        name=name,
        allowed_inputs=(input_symbol,),
        observation_map={b: b for b in output_alphabet},
    )


# ---------------------------------------------------------------------------
# Deterministic query lower-bound chain family
# ---------------------------------------------------------------------------


def chain_machine(n: int, name: str = "chain_full") -> MealyMachine:
    """Full-observation chain machine with C_arb = C_quot = n.

    States 0..n-1, input 0 advances (saturating at n-1), input 1 probes the
    output 1 of state n-1.  States are pairwise distinguishable by the delay
    to the output-1 event and all n states are reachable from initial 0.
    """
    if n < 1:
        raise ValueError("chain_machine requires n >= 1")
    states = tuple(range(n))
    inputs = (0, 1)
    outputs = (0, 1)
    trans = {}
    out = {}
    for s in states:
        trans[(s, 0)] = s + 1 if s < n - 1 else n - 1
        trans[(s, 1)] = s
        out[(s, 0)] = 0
        out[(s, 1)] = 1 if s == n - 1 else 0
    return MealyMachine(
        name=name,
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=trans,
        output=out,
        initial=(0,),
    )


def chain_critical_entries(n: int) -> list[tuple[str, int]]:
    """The n single entries whose one-entry change lowers cost from n to 1."""
    if n < 2:
        return []
    entries: list[tuple[str, int]] = []
    for s in range(n - 1):
        entries.append(("delta_0", s))
    entries.append(("lambda_1", n - 1))
    return entries


def chain_single_entry_variant(
    n: int, entry_kind: str, index: int, name: str = "chain_variant"
) -> MealyMachine:
    """Return chain_machine(n) with exactly one critical entry changed."""
    base = chain_machine(n)
    trans = dict(base.transition)
    out = dict(base.output)
    if entry_kind == "delta_0":
        if not (0 <= index < n - 1):
            raise ValueError("delta_0 critical index must be in 0..n-2")
        trans[(index, 0)] = 0
    elif entry_kind == "lambda_1":
        if index != n - 1:
            raise ValueError("lambda_1 critical index must be n-1")
        out[(n - 1, 1)] = 0
    else:
        raise ValueError(f"unknown critical entry kind {entry_kind!r}")
    return MealyMachine(
        name=name,
        states=base.states,
        inputs=base.inputs,
        outputs=base.outputs,
        transition=trans,
        output=out,
        initial=base.initial,
    )


def chain_query_evidence(n: int) -> dict[str, Any]:
    """Compute base/variant costs and certify all n entries are critical."""
    ctx = full_observation_context()
    base = cost_summary(chain_machine(n), ctx)
    variants = []
    all_differ = True
    for entry_kind, index in chain_critical_entries(n):
        variant_machine = chain_single_entry_variant(n, entry_kind, index)
        variant_cost = cost_summary(variant_machine, ctx)
        differs = (
            variant_cost["c_arb_states"] != base["c_arb_states"]
            and variant_cost["c_quot_states"] != base["c_quot_states"]
        )
        all_differ = all_differ and differs
        variants.append(
            {
                "entry_kind": entry_kind,
                "index": index,
                "c_arb_states": variant_cost["c_arb_states"],
                "c_quot_states": variant_cost["c_quot_states"],
                "c_arb_bits": variant_cost["c_arb_bits"],
            }
        )
    return {
        "n": n,
        "base_c_arb_states": base["c_arb_states"],
        "base_c_quot_states": base["c_quot_states"],
        "base_c_arb_bits": base["c_arb_bits"],
        "critical_entries": len(variants),
        "all_variants_change_cost": all_differ,
        "variants": variants,
    }


def unary_chain_machine(n: int, name: str = "unary_chain") -> MealyMachine:
    """Unary-input chain machine with C_arb = C_quot = n.

    The observed raw stream is 0^(n-1) 1^infinity, so joint minimal
    preperiod/period is (n-1, 1) and the unary theorem predicts n states.
    """
    if n < 1:
        raise ValueError("unary_chain_machine requires n >= 1")
    states = tuple(range(n))
    inputs = ("a",)
    outputs = (0, 1)
    trans = {(s, "a"): (s + 1 if s < n - 1 else n - 1) for s in states}
    out = {(s, "a"): (1 if s == n - 1 else 0) for s in states}
    return MealyMachine(
        name=name,
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=trans,
        output=out,
        initial=(0,),
    )


def unary_chain_critical_entries(n: int) -> list[tuple[str, int]]:
    if n < 2:
        return []
    entries = [("delta_0", s) for s in range(n - 1)]
    entries.append(("lambda_0", n - 1))
    return entries


def unary_chain_single_entry_variant(
    n: int, entry_kind: str, index: int, name: str = "unary_chain_variant"
) -> MealyMachine:
    base = unary_chain_machine(n)
    trans = dict(base.transition)
    out = dict(base.output)
    if entry_kind == "delta_0":
        if not (0 <= index < n - 1):
            raise ValueError("delta_0 critical index must be in 0..n-2")
        trans[(index, "a")] = 0
    elif entry_kind == "lambda_0":
        if index != n - 1:
            raise ValueError("lambda_0 critical index must be n-1")
        out[(n - 1, "a")] = 0
    else:
        raise ValueError(f"unknown critical entry kind {entry_kind!r}")
    return MealyMachine(
        name=name,
        states=base.states,
        inputs=base.inputs,
        outputs=base.outputs,
        transition=trans,
        output=out,
        initial=base.initial,
    )


def unary_chain_query_evidence(n: int) -> dict[str, Any]:
    ctx = unary_context()
    base = cost_summary(unary_chain_machine(n), ctx)
    variants = []
    all_differ = True
    for entry_kind, index in unary_chain_critical_entries(n):
        variant_cost = cost_summary(
            unary_chain_single_entry_variant(n, entry_kind, index), ctx
        )
        differs = (
            variant_cost["c_arb_states"] != base["c_arb_states"]
            and variant_cost["c_quot_states"] != base["c_quot_states"]
        )
        all_differ = all_differ and differs
        variants.append(
            {
                "entry_kind": entry_kind,
                "index": index,
                "c_arb_states": variant_cost["c_arb_states"],
                "c_quot_states": variant_cost["c_quot_states"],
            }
        )
    return {
        "n": n,
        "base_c_arb_states": base["c_arb_states"],
        "base_c_quot_states": base["c_quot_states"],
        "base_c_arb_bits": base["c_arb_bits"],
        "critical_entries": len(variants),
        "all_variants_change_cost": all_differ,
        "variants": variants,
    }


# ---------------------------------------------------------------------------
# One-way communication INDEX family
# ---------------------------------------------------------------------------


def index_machine(k: int, x_bits: Sequence[int], i: int, name: str = "index_family") -> MealyMachine:
    """INDEX-family machine on n = k+1 states (k >= 1, i in 1..k).

    Alice holds output bits x_1..x_k (setting lambda(j,1)=x_j for j=1..k);
    Bob holds the transition entry delta(0,0)=i.  All other entries are public.
    Then C_arb = C_quot = 2 if x_i=1 else 1.
    """
    if k < 1:
        raise ValueError("index_machine requires k >= 1")
    if len(x_bits) != k:
        raise ValueError("x_bits must have length k")
    if not (1 <= i <= k):
        raise ValueError("i must be in 1..k")
    n = k + 1
    states = tuple(range(n))
    inputs = (0, 1)
    outputs = (0, 1)
    trans = {}
    out = {}
    for s in states:
        trans[(s, 0)] = 0
        trans[(s, 1)] = 0
        out[(s, 0)] = 0
        out[(s, 1)] = 0
    trans[(0, 0)] = i
    trans[(0, 1)] = 0
    for j in range(1, k + 1):
        trans[(j, 0)] = 0
        trans[(j, 1)] = j
        out[(j, 0)] = 0
        out[(j, 1)] = int(x_bits[j - 1])
    return MealyMachine(
        name=name,
        states=states,
        inputs=inputs,
        outputs=outputs,
        transition=trans,
        output=out,
        initial=(0,),
    )


def index_family_evidence(k: int) -> dict[str, Any]:
    """Exhaust all x in {0,1}^k and i in 1..k for the INDEX family."""
    ctx = full_observation_context()
    mismatches = 0
    instances = 0
    rows: list[tuple[int, ...]] = []
    for x_code in range(1 << k):
        x_bits = tuple((x_code >> j) & 1 for j in range(k))
        row = []
        for i in range(1, k + 1):
            expected = 2 if x_bits[i - 1] else 1
            cost = cost_summary(index_machine(k, x_bits, i), ctx)
            row.append(expected)
            instances += 1
            if (
                cost["c_arb_states"] != expected
                or cost["c_quot_states"] != expected
            ):
                mismatches += 1
        rows.append(tuple(row))
    distinct_rows = len(set(rows))
    return {
        "k": k,
        "n_states": k + 1,
        "instances": instances,
        "mismatches": mismatches,
        "distinct_rows": distinct_rows,
        "all_rows_distinct": distinct_rows == (1 << k),
        "one_way_message_lower_bound_bits": k,
        "one_way_message_upper_bound_bits": k,
    }


# ---------------------------------------------------------------------------
# Exact deterministic table-query minimax for small n
# ---------------------------------------------------------------------------


def _minimax_table_queries(
    machines: list[tuple[tuple[int, ...], int]],
    domains: Sequence[Sequence[int]],
) -> int:
    """Exact deterministic query decision-tree depth for a finite machine list.

    ``machines`` holds (full assignment tuple, target value).  A query reveals
    one coordinate of the assignment; ``domains[i]`` lists its possible values.
    This is bounded minimax dynamic programming over partial assignments; only
    used for the explicitly small n=2/n=3 exact values.
    """
    m = len(domains)

    @lru_cache(maxsize=None)
    def dp(partial: tuple[int, ...]) -> int:
        values = {
            target
            for assignment, target in machines
            if all(
                known == -1 or assignment[index] == known
                for index, known in enumerate(partial)
            )
        }
        if len(values) <= 1:
            return 0
        best = 10**9
        for index, known in enumerate(partial):
            if known != -1:
                continue
            worst = 0
            for value in domains[index]:
                child = partial[:index] + (value,) + partial[index + 1 :]
                worst = max(worst, dp(child))
            best = min(best, 1 + worst)
        return best

    return dp(tuple([-1] * m))


def exact_minimax_full_n2() -> int:
    """Exact worst-case table-entry queries for C_arb on n=2 binary machines."""
    ctx = full_observation_context()
    machines: list[tuple[tuple[int, ...], int]] = []
    # Entry order: delta(0,0), delta(0,1), delta(1,0), delta(1,1),
    #              lambda(0,0), lambda(0,1), lambda(1,0), lambda(1,1).
    for bits in product((0, 1), repeat=8):
        trans = {
            (0, 0): bits[0],
            (0, 1): bits[1],
            (1, 0): bits[2],
            (1, 1): bits[3],
        }
        out = {
            (0, 0): bits[4],
            (0, 1): bits[5],
            (1, 0): bits[6],
            (1, 1): bits[7],
        }
        region = MealyMachine(
            "R_full_n2",
            (0, 1),
            (0, 1),
            (0, 1),
            trans,
            out,
            (0,),
        )
        machines.append((bits, cost_summary(region, ctx)["c_arb_states"]))
    return _minimax_table_queries(machines, [(0, 1)] * 8)


def exact_minimax_unary(n: int) -> int:
    """Exact worst-case table-entry queries for C_arb on n-state unary machines."""
    if n > 3:
        raise ValueError("bounded exact minimax is only implemented for n <= 3")
    ctx = unary_context()
    domains: list[tuple[int, ...]] = [tuple(range(n))] * n + [(0, 1)] * n
    machines: list[tuple[tuple[int, ...], int]] = []
    for transitions in product(range(n), repeat=n):
        for outputs in product((0, 1), repeat=n):
            assignment = tuple(transitions) + tuple(outputs)
            region = MealyMachine(
                "R_unary_n",
                tuple(range(n)),
                ("a",),
                (0, 1),
                {(s, "a"): transitions[s] for s in range(n)},
                {(s, "a"): outputs[s] for s in range(n)},
                (0,),
            )
            machines.append((assignment, cost_summary(region, ctx)["c_arb_states"]))
    return _minimax_table_queries(machines, domains)
