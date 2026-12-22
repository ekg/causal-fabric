"""Exact finite-state costs and compact feature summaries for Round 5B lane 1.

Declared model (all finite, deterministic, exact integer tables)
----------------------------------------------------------------
Region R = (S, A, B, delta, lambda, S0) is a total deterministic Mealy
machine (reuse of ``experiments.context4_partial.semantics.MealyMachine``).

Context E = (A_E, mu) is a one-state open-loop partial-observation context
(reuse of ``PartialObservationContext``):
  * A_E subseteq A is the set of interface inputs the environment can emit
    (nonempty in all declared fixtures);
  * mu : B -> L union {DC} maps raw outputs to observed labels or the free
    don't-care marker DC;
  * the horizon is unbounded (all finite words over A_E);
  * E is open-loop (no feedback depending on R's output).

Costs
-----
C_arb(R|E): minimum number of states of any total deterministic Mealy
replacement R' with interface (A, B) and an initial map from S0 into Init(R')
that matches every specified (non-DC) observed output along every word over
A_E from every declared initial state.  Equivalently (Round 4 lane 2):

  * if no reachable cell has observed label DC, the minimum observed Mealy
    machine size on the A_E-reachable states;
  * otherwise the minimum closed cover by pairwise-compatible state sets
    (Paull-Unger fixed-point compatibility).

persistent_bits = ceil(log2(states)), 0 for one state.

C_quot(R|E): minimum number of states reachable in the coupled product of a
full-interface Mealy congruence quotient of R under A_E.  Because every Mealy
congruence is valid in every one-state open-loop context and the coarsest
congruence (ordinary full-interface behavioral equivalence) is the unique
minimum quotient, this equals the number of distinct ordinary Mealy
equivalence classes among the A_E-reachable states.  This is a relative class
(quotients of R): it may depend on unobserved inputs/outputs and is therefore
not a function of the E-restricted response alone.

All functions below are exact: integer bitmasks/tables, no floating-point
decisions (entropy features are derived from exact rational count
histograms and are used only as summaries).
"""

from __future__ import annotations

from collections import deque
from itertools import combinations, product
from typing import Any, Hashable, Iterable, Mapping, Sequence  # noqa: F401

from experiments.context4_partial.semantics import (
    DC,
    MealyMachine,
    PartialObservationContext,
    ceil_log2,
    validate_context,
    validate_machine,
)

# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def is_dc(value: Any) -> bool:
    """True iff ``value`` is the free don't-care marker DC."""
    return value == DC


def label_key(value: Any) -> str:
    """Total deterministic string encoding of an observed label (incl. DC)."""
    if is_dc(value):
        return "DC"
    return f"{type(value).__name__}:{value!r}"


def canonical_label_histogram(values: Iterable[Any]) -> tuple[tuple[str, int], ...]:
    """Sorted (label_key, count) tuple; exact representation of a histogram."""
    counts: dict[str, int] = {}
    for value in values:
        key = label_key(value)
        counts[key] = counts.get(key, 0) + 1
    return tuple(sorted(counts.items()))


def active_inputs_of(ctx: PartialObservationContext) -> tuple[Hashable, ...]:
    """Active interface inputs in a canonical deterministic order."""
    return tuple(sorted(ctx.allowed_inputs, key=repr))


def reachable_states_under_active(
    region: MealyMachine, ctx: PartialObservationContext
) -> tuple[Hashable, ...]:
    """A_E-reachable states from R.initial, in canonical region.states order."""
    validate_machine(region)
    validate_context(region, ctx)
    active = active_inputs_of(ctx)
    seen = set(region.initial)
    queue = deque(region.initial)
    while queue:
        s = queue.popleft()
        for a in active:
            t = region.transition[(s, a)]
            if t not in seen:
                seen.add(t)
                queue.append(t)
    return tuple(s for s in region.states if s in seen)


# ---------------------------------------------------------------------------
# Observed Mealy minimization and full-interface equivalence
# ---------------------------------------------------------------------------


def refine_partition(
    states: Sequence[Hashable],
    inputs: Sequence[Hashable],
    output_fn,
    transition_fn,
    *,
    max_rounds: int | None = None,
) -> dict[Hashable, int]:
    """Exact iterative partition refinement on ``states``.

    Two states are in the same block after round h iff they produce equal
    observed outputs for every input word of length <= h and land in the same
    block after round h.  With ``max_rounds=None`` this runs to the coarsest
    congruence / behavioral equivalence on the subset (which must be closed
    under the inputs).
    """
    cls = {s: 0 for s in states}
    rounds = 0
    while max_rounds is None or rounds < max_rounds:
        signatures: dict[Hashable, tuple[Any, ...]] = {}
        for s in states:
            signatures[s] = tuple(
                (
                    label_key(output_fn(s, a)),
                    cls[transition_fn(s, a)],
                )
                for a in inputs
            )
        unique: dict[tuple[Any, ...], int] = {}
        new_cls: dict[Hashable, int] = {}
        for s in states:
            sig = signatures[s]
            if sig not in unique:
                unique[sig] = len(unique)
            new_cls[s] = unique[sig]
        rounds += 1
        if max_rounds is None and len(unique) == len(set(cls.values())):
            # A refinement that does not increase the number of blocks is
            # stable because refinement is monotone.
            cls = new_cls
            break
        cls = new_cls
        if max_rounds is not None and rounds >= max_rounds:
            break
    return cls


def count_classes(cls: Mapping[Hashable, int]) -> int:
    return len(set(cls.values())) if cls else 0


# ---------------------------------------------------------------------------
# Exact linear algebra ranks (small matrices)
# ---------------------------------------------------------------------------


def gf2_rank(rows: Sequence[Sequence[int]]) -> int:
    """Exact GF(2) rank of a small binary matrix."""
    basis: dict[int, int] = {}
    rank = 0
    ncols = len(rows[0]) if rows else 0
    for row in rows:
        x = 0
        for j, val in enumerate(row):
            if int(val) & 1:
                x |= 1 << (ncols - 1 - j)
        while x:
            pivot = x.bit_length() - 1
            if pivot in basis:
                x ^= basis[pivot]
            else:
                basis[pivot] = x
                rank += 1
                break
    return rank


def rational_rank(rows: Sequence[Sequence[int]]) -> int:
    """Exact rank over Q by Gaussian elimination (input entries are ints/0-1)."""
    from fractions import Fraction

    if not rows:
        return 0
    matrix = [[Fraction(int(v)) for v in row] for row in rows]
    nrows = len(matrix)
    ncols = len(matrix[0]) if nrows else 0
    rank = 0
    for col in range(ncols):
        pivot = None
        for r in range(rank, nrows):
            if matrix[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        pv = matrix[rank][col]
        for r in range(rank + 1, nrows):
            factor = matrix[r][col] / pv
            if factor != 0:
                for c in range(col, ncols):
                    matrix[r][c] -= factor * matrix[rank][c]
        rank += 1
        if rank == nrows:
            break
    return rank


def full_mealy_equivalence(
    region: MealyMachine,
    *,
    states: Sequence[Hashable] | None = None,
) -> dict[Hashable, int]:
    """Ordinary full-interface Mealy behavioral equivalence on ``states``.

    All states (or the supplied closed subset) are refined using every full
    interface input and exact raw outputs.
    """
    domain = tuple(region.states if states is None else states)
    return refine_partition(
        domain,
        tuple(region.inputs),
        lambda s, a: region.output[(s, a)],
        lambda s, a: region.transition[(s, a)],
    )


# ---------------------------------------------------------------------------
# Closed-cover minimum for free-DC specs
# ---------------------------------------------------------------------------


def compatibility_matrix_for_context(
    region: MealyMachine,
    ctx: PartialObservationContext,
    states: Sequence[Hashable],
) -> tuple[list[list[bool]], dict[Hashable, int]]:
    """Greatest fixed point of Paull-Unger compatibility on ``states``.

    Outputs are compared only where both sides are specified (not DC);
    transitions are total in a Mealy region and always compared.
    """
    index = {s: i for i, s in enumerate(states)}
    n = len(states)
    comp = [[True] * n for _ in range(n)]
    active = active_inputs_of(ctx)
    changed = True
    while changed:
        changed = False
        for i in range(n):
            for j in range(i + 1, n):
                if not comp[i][j]:
                    continue
                si, sj = states[i], states[j]
                ok = True
                for a in active:
                    oi = ctx.observation_map[region.output[(si, a)]]
                    oj = ctx.observation_map[region.output[(sj, a)]]
                    if not is_dc(oi) and not is_dc(oj) and oi != oj:
                        ok = False
                        break
                    ti = region.transition[(si, a)]
                    tj = region.transition[(sj, a)]
                    if not comp[index[ti]][index[tj]]:
                        ok = False
                        break
                if not ok:
                    comp[i][j] = False
                    comp[j][i] = False
                    changed = True
    return comp, index


def min_closed_cover_size(
    region: MealyMachine,
    ctx: PartialObservationContext,
    states: Sequence[Hashable] | None = None,
    *,
    max_states_guard: int = 7,
) -> int:
    """Exact minimum closed-cover block count for a free-DC induced spec.

    Enumerates compatible subsets and searches families in increasing size.
    Only intended for tiny finite machines (guarded); all declared fixtures and
    exhaustive scan domains have at most four reachable states.
    """
    if states is None:
        states = reachable_states_under_active(region, ctx)
    states = tuple(states)
    n = len(states)
    if n == 0:
        return 0
    if n > max_states_guard:
        raise ValueError(
            f"min_closed_cover_size guard: {n} states > {max_states_guard}"
        )
    comp, index = compatibility_matrix_for_context(region, ctx, states)
    active = active_inputs_of(ctx)

    blocks: list[int] = []
    for mask in range(1, 1 << n):
        members = [i for i in range(n) if (mask >> i) & 1]
        if all(comp[members[a]][members[b]]
               for a in range(len(members))
               for b in range(a + 1, len(members))):
            blocks.append(mask)

    successor_masks: dict[int, tuple[int, ...]] = {}
    for mask in blocks:
        succ_per_input = []
        for a in active:
            succ = 0
            for i in range(n):
                if (mask >> i) & 1:
                    t = region.transition[(states[i], a)]
                    succ |= 1 << index[t]
            succ_per_input.append(succ)
        successor_masks[mask] = tuple(succ_per_input)

    full = (1 << n) - 1
    for k in range(1, n + 1):
        for chosen in combinations(blocks, k):
            union = 0
            for mask in chosen:
                union |= mask
            if union != full:
                continue
            closed = True
            for mask in chosen:
                for succ in successor_masks[mask]:
                    if not any((succ & other) == succ for other in chosen):
                        closed = False
                        break
                if not closed:
                    break
            if closed:
                return k
    raise RuntimeError("identity blocks are always a closed cover")


# ---------------------------------------------------------------------------
# Exact cost summary
# ---------------------------------------------------------------------------


def cost_summary(region: MealyMachine, ctx: PartialObservationContext) -> dict[str, Any]:
    """Exact C_arb and C_quot state/bit costs for (R, E)."""
    validate_machine(region)
    validate_context(region, ctx)
    active = active_inputs_of(ctx)
    reachable = reachable_states_under_active(region, ctx)

    labels_on_reachable = [
        ctx.observation_map[region.output[(s, a)]]
        for s in reachable
        for a in active
    ]
    has_dc = any(is_dc(v) for v in labels_on_reachable)
    if has_dc:
        c_arb_states = min_closed_cover_size(region, ctx, reachable)
        c_arb_method = "closed_cover"
    else:
        cls = refine_partition(
            reachable,
            active,
            lambda s, a: ctx.observation_map[region.output[(s, a)]],
            lambda s, a: region.transition[(s, a)],
        )
        c_arb_states = count_classes(cls)
        c_arb_method = "observed_mealy_minimization"

    full_cls = full_mealy_equivalence(region)
    c_quot_states = len({full_cls[s] for s in reachable})
    return {
        "c_arb_states": c_arb_states,
        "c_arb_bits": ceil_log2(c_arb_states),
        "c_arb_method": c_arb_method,
        "c_quot_states": c_quot_states,
        "c_quot_bits": ceil_log2(c_quot_states),
        "reachable_region_states": len(reachable),
        "has_dc": has_dc,
    }


# ---------------------------------------------------------------------------
# Generic finite Mealy enumeration for exhaustive small domains
# ---------------------------------------------------------------------------


def enumerate_binary_mealy_machines(
    n_states: int,
    *,
    inputs: tuple[int, ...] = (0, 1),
    outputs: tuple[int, ...] = (0, 1),
    initial: tuple[int, ...] = (0,),
):
    """Yield all deterministic Mealy tables with n_states states.

    Canonical state labels are 0..n_states-1; transition entries enumerate
    n_states^(n_states*|inputs|) and output entries |outputs|^(n_states*|inputs|)
    in lexicographic order.  Deterministic and reproducible.
    """
    states = tuple(range(n_states))
    cells = [(s, a) for s in states for a in inputs]
    trans_choices = list(product(states, repeat=len(cells)))
    out_choices = list(product(outputs, repeat=len(cells)))
    for trans_vals in trans_choices:
        trans = {cells[k]: trans_vals[k] for k in range(len(cells))}
        for out_vals in out_choices:
            out = {cells[k]: out_vals[k] for k in range(len(cells))}
            yield MealyMachine(
                name=f"R(n={n_states},t={trans_vals},o={out_vals})",
                states=states,
                inputs=tuple(inputs),
                outputs=tuple(outputs),
                transition=trans,
                output=out,
                initial=initial,
            )


def machine_table_key(region: MealyMachine) -> tuple:
    """Canonical deterministic key of a Mealy table for splits/hashes."""
    cells = [(s, a) for s in region.states for a in region.inputs]
    return (
        tuple(region.states),
        tuple(region.inputs),
        tuple(region.outputs),
        tuple(region.initial),
        tuple(region.transition[cell] for cell in cells),
        tuple(region.output[cell] for cell in cells),
    )
