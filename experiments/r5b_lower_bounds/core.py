"""Exact finite-state contextual lower-bound hierarchy.

Declared model for this module (open-loop deterministic Mealy semantics)
------------------------------------------------------------------------
A *region* is a finite deterministic Mealy machine
``M = (S, A, B, delta, lambda, S0)`` with nonempty declared initial set ``S0``.
The open-loop context presents an arbitrary input word ``w in A^T`` (all inputs
allowed, all outputs observed) for horizon ``T`` steps.  At layer ``t`` the
reachable states are ``S_t = delta(S0, A^t)``.  The layer-``t`` residual
function of ``s in S_t`` maps every continuation word ``u in A^(T-t)`` to the
output trace ``lambda(s, u) in B^(T-t)``.

Cost unit: state count / persistent bits with a free clock (layer index).  For
layer class counts ``q_t`` the persistent bit cost is
``ceil(log2(max_t q_t))``; transition/output tables, encoder bits and runtime
are counted separately and are not part of these state-count theorems.

All computations are exact finite tables, integer arithmetic, GF(2) linear
algebra, or exact rational arithmetic (``fractions.Fraction``).  No floating
point, SVD, or asymptotic extrapolation is used.
"""

from __future__ import annotations

import itertools
from fractions import Fraction
from typing import Any, Hashable, Mapping, Sequence

from experiments.contextual_theory.model import (
    MealyMachine,
    ceil_log2,
    layered_residual_realization,
)


# ---------------------------------------------------------------------------
# Open-loop residual profile, reachable states, one-way / streaming / OBDD
# ---------------------------------------------------------------------------

def reachable_layers(machine: MealyMachine, horizon: int) -> list[tuple[Hashable, ...]]:
    """Reachable states at layers t = 0..horizon under exact-length words."""
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    layers: list[tuple[Hashable, ...]] = [
        tuple(sorted(set(machine.initial), key=repr))
    ]
    for _ in range(horizon):
        nxt = {
            machine.transition[(s, a)]
            for s in layers[-1]
            for a in machine.inputs
        }
        layers.append(tuple(sorted(nxt, key=repr)))
    return layers


def contextual_profile(machine: MealyMachine, horizon: int) -> dict[str, Any]:
    """Exact layer-wise contextual quotient profile of a finite Mealy machine.

    Backward residual signatures: at layer T every reachable state has the
    empty residual (one terminal class); at layer t two states are equivalent
    iff their immediate outputs and successor residual classes agree for every
    input symbol.  This is the finite-horizon Myhill-Nerode quotient.
    """
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    T = horizon
    layers = reachable_layers(machine, T)
    class_of: list[dict[Hashable, int]] = [{} for _ in range(T + 1)]
    classes: list[list[tuple[Hashable, ...]]] = [[] for _ in range(T + 1)]
    signatures: list[dict[Hashable, Any]] = [{} for _ in range(T + 1)]

    ordered_T = layers[T]
    classes[T] = [tuple(ordered_T)]
    for s in ordered_T:
        class_of[T][s] = 0
        signatures[T][s] = ()
    next_class = class_of[T]

    for t in range(T - 1, -1, -1):
        groups: dict[Any, int] = {}
        members: list[list[Hashable]] = []
        for s in layers[t]:
            key = tuple(
                (idx, machine.output[(s, a)], next_class[machine.transition[(s, a)]])
                for idx, a in enumerate(machine.inputs)
            )
            signatures[t][s] = key
            if key not in groups:
                groups[key] = len(members)
                members.append([])
            cid = groups[key]
            class_of[t][s] = cid
            members[cid].append(s)
        classes[t] = [tuple(group) for group in members]
        next_class = class_of[t]

    well_defined = True
    for t in range(T):
        for group in classes[t]:
            for s in group:
                for s2 in group:
                    for a in machine.inputs:
                        if (
                            class_of[t + 1][machine.transition[(s, a)]]
                            != class_of[t + 1][machine.transition[(s2, a)]]
                        ):
                            well_defined = False
                            break

    class_counts = [len(group) for group in classes]
    max_classes = max(class_counts) if class_counts else 0
    persistent_bits = ceil_log2(max_classes) if max_classes > 1 else 0
    return {
        "horizon": T,
        "reachable_counts": [len(layer) for layer in layers],
        "reachable_layers": [list(layer) for layer in layers],
        "classes": [[list(group) for group in layer] for layer in classes],
        "class_of": class_of,
        "signature_keys": signatures,
        "class_counts": class_counts,
        "max_classes": max_classes,
        "persistent_bits": persistent_bits,
        "transitions_well_defined": well_defined,
    }


def simulate_trace(
    machine: MealyMachine,
    state: Hashable,
    word: Sequence[Hashable],
) -> tuple[Hashable, ...]:
    out = []
    s = state
    for a in word:
        out.append(machine.output[(s, a)])
        s = machine.transition[(s, a)]
    return tuple(out)


def residual_trace_rows(
    machine: MealyMachine,
    horizon: int,
    layer: int,
) -> dict[str, Any]:
    """Directly enumerate residual functions at one layer.

    Rows are reachable states at ``layer``; columns are all continuation words
    of length ``horizon - layer``; entries are exact output traces.
    """
    if not (0 <= layer <= horizon):
        raise ValueError("layer must lie in 0..horizon")
    states = reachable_layers(machine, horizon)[layer]
    remaining = horizon - layer
    words = list(itertools.product(machine.inputs, repeat=remaining))
    rows = [
        [simulate_trace(machine, s, word) for word in words]
        for s in states
    ]
    return {
        "states": list(states),
        "words": words,
        "rows": rows,
        "distinct_row_count": len({tuple(row) for row in rows}),
    }


def direct_residual_row_counts(machine: MealyMachine, horizon: int) -> list[int]:
    """Independent forward enumeration of distinct residual rows per layer."""
    counts = []
    for t in range(horizon + 1):
        counts.append(
            residual_trace_rows(machine, horizon, t)["distinct_row_count"]
        )
    return counts


def one_way_dcc_report(machine: MealyMachine, horizon: int) -> dict[str, Any]:
    """One-way deterministic communication cost of each residual table.

    Alice holds a reachable state at layer t, sends one message; Bob holds the
    continuation word and must output the exact trace.  Minimum worst-case
    fixed-length binary message length is ceil(log2(#distinct rows)).
    """
    profile = contextual_profile(machine, horizon)
    per_layer = []
    for t, count in enumerate(profile["class_counts"]):
        per_layer.append(
            {
                "t": t,
                "distinct_rows": count,
                "bits": ceil_log2(count) if count > 1 else 0,
            }
        )
    return {
        "per_layer": per_layer,
        "persistent_bits": max(item["bits"] for item in per_layer),
        "matches_contextual": (
            max(item["bits"] for item in per_layer)
            == profile["persistent_bits"]
        ),
    }


def arbitrary_replacement_report(machine: MealyMachine, horizon: int) -> dict[str, Any]:
    """Exact open-loop layered quotient vs layered-residual realization.

    In this completely specified open-loop model the minimum exact layered
    deterministic replacement has ``q_t`` states at layer t (Theorem LB1 in
    notes.md).  This routine independently computes ``q_t`` via the Round-3
    ``layered_residual_realization`` helper and compares it with the profile.
    """
    profile = contextual_profile(machine, horizon)
    _, layer_classes, _ = layered_residual_realization(machine, horizon)
    model_counts = [len(layer_classes[t]) for t in range(horizon + 1)]
    model_bits = (
        ceil_log2(max(model_counts)) if model_counts and max(model_counts) > 1 else 0
    )
    return {
        "quotient_class_counts": profile["class_counts"],
        "layered_residual_counts": model_counts,
        "quotient_persistent_bits": profile["persistent_bits"],
        "layered_residual_bits": model_bits,
        "counts_equal": model_counts == profile["class_counts"],
        "bits_equal": model_bits == profile["persistent_bits"],
    }


def obdd_width_profile(machine: MealyMachine, horizon: int) -> dict[str, Any]:
    """Reduced layered multi-output OBDD widths in the declared time order.

    A node at layer t is a distinct residual function from reachable layer-t
    states to the remaining output trace.  Its outgoing edge for input ``a``
    is labelled ``(immediate output, next residual node)``.  The declared
    initial set is treated as an initial-choice block read before the stream;
    with a singleton initial set layer-0 width is 1.
    """
    profile = contextual_profile(machine, horizon)
    node_count = profile["class_counts"]
    edges: list[list[tuple[tuple[Hashable, int], ...]]] = []
    for t in range(max(0, horizon)):
        layer_edges = []
        for cid, group in enumerate(profile["classes"][t]):
            rep = group[0]
            layer_edges.append(
                tuple(
                    (
                        machine.output[(rep, a)],
                        profile["class_of"][t + 1][machine.transition[(rep, a)]],
                    )
                    for a in machine.inputs
                )
            )
        edges.append(layer_edges)
    width_bits = (
        ceil_log2(max(node_count)) if node_count and max(node_count) > 1 else 0
    )
    return {
        "width_profile": node_count,
        "width_bits": width_bits,
        "edges": edges,
        "matches_contextual": node_count == profile["class_counts"],
        "well_defined": profile["transitions_well_defined"],
    }


def streaming_memory_report(machine: MealyMachine, horizon: int) -> dict[str, Any]:
    """Exact deterministic one-pass streaming memory with a free layer clock."""
    profile = contextual_profile(machine, horizon)
    return {
        "layer_state_lower_bounds": profile["class_counts"],
        "state_count": profile["max_classes"],
        "persistent_bits": profile["persistent_bits"],
        "free_clock": True,
    }


def distinguishing_word(
    machine: MealyMachine,
    s1: Hashable,
    s2: Hashable,
    max_len: int,
) -> tuple[Hashable, ...] | None:
    """Shortest lexicographic word of length <= max_len separating two states."""
    def rec(x: Hashable, y: Hashable, rem: int, prefix: tuple[Hashable, ...]):
        if rem == 0:
            return None
        for a in machine.inputs:
            if machine.output[(x, a)] != machine.output[(y, a)]:
                return prefix + (a,)
            sub = rec(
                machine.transition[(x, a)],
                machine.transition[(y, a)],
                rem - 1,
                prefix + (a,),
            )
            if sub is not None:
                return sub
        return None

    return rec(s1, s2, max_len, ())


# ---------------------------------------------------------------------------
# Exact Boolean matrix / communication-complexity lower bounds
# ---------------------------------------------------------------------------

def distinct_rows(matrix: Sequence[Sequence[Any]]) -> int:
    return len({tuple(row) for row in matrix})


def sign_matrix(matrix: Sequence[Sequence[int]]) -> list[list[int]]:
    return [[1 if int(v) else -1 for v in row] for row in matrix]


def rank_over_q(matrix: Sequence[Sequence[Any]]) -> int:
    """Exact rank over Q (``Fraction``) by Gaussian elimination."""
    if not matrix:
        return 0
    n = len(matrix)
    m = len(matrix[0])
    a = [[Fraction(x) for x in row] for row in matrix]
    r = 0
    for c in range(m):
        pivot = None
        for i in range(r, n):
            if a[i][c] != 0:
                pivot = i
                break
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        pv = a[r][c]
        a[r] = [x / pv for x in a[r]]
        for i in range(n):
            if i != r and a[i][c] != 0:
                factor = a[i][c]
                a[i] = [x - factor * y for x, y in zip(a[i], a[r])]
        r += 1
        if r == n:
            break
    return r


def gf2_rank(matrix: Sequence[Sequence[int]]) -> int:
    """Exact rank over GF(2) of a binary matrix."""
    if not matrix:
        return 0
    n = len(matrix)
    m = len(matrix[0])
    rows = []
    for row in matrix:
        mask = 0
        for j, value in enumerate(row):
            if int(value) & 1:
                mask |= 1 << j
        rows.append(mask)
    r = 0
    for c in range(m):
        pivot = None
        for i in range(r, n):
            if (rows[i] >> c) & 1:
                pivot = i
                break
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        for i in range(n):
            if i != r and ((rows[i] >> c) & 1):
                rows[i] ^= rows[r]
        r += 1
        if r == n:
            break
    return r


def log2_bound_int(value: int) -> int:
    """ceil(log2(value)) for positive integer values (0 for value <= 1)."""
    if value <= 1:
        return 0
    return (value - 1).bit_length()


def max_fooling_set(
    matrix: Sequence[Sequence[int]],
    value: int | None = None,
) -> dict[str, Any]:
    """Exact maximum monochromatic fooling set over values 0 and/or 1.

    A set of entries (x_i, y_i) all equal to ``b`` is a b-fooling set when for
    every pair at least one cross entry is different from ``b``.  Entries of a
    fooling set occupy distinct rows and distinct columns, so its size is at
    most the number of distinct rows.
    """
    n = len(matrix)
    m = len(matrix[0]) if n else 0
    values = [0, 1] if value is None else [value]

    def one_value(b: int) -> dict[str, Any]:
        entries = [
            (i, j)
            for i in range(n)
            for j in range(m)
            if int(matrix[i][j]) == b
        ]
        k = len(entries)
        if k == 0:
            return {"size": 0, "entries": []}
        compatible = [0] * k
        for a in range(k):
            i, j = entries[a]
            for c in range(a + 1, k):
                i2, j2 = entries[c]
                if not (
                    int(matrix[i][j2]) == b and int(matrix[i2][j]) == b
                ):
                    compatible[a] |= 1 << c
                    compatible[c] |= 1 << a
        best = {"size": 0, "mask": 0}

        def rec(cand: int, size: int, chosen: int) -> None:
            if size + cand.bit_count() <= best["size"]:
                return
            if cand == 0:
                if size > best["size"]:
                    best["size"] = size
                    best["mask"] = chosen
                return
            v = (cand & -cand).bit_length() - 1
            rec(cand & compatible[v], size + 1, chosen | (1 << v))
            rec(cand & ~(1 << v), size, chosen)

        rec((1 << k) - 1, 0, 0)
        chosen_entries = [
            entries[idx] for idx in range(k) if (best["mask"] >> idx) & 1
        ]
        return {"size": best["size"], "entries": chosen_entries}

    per_value = {b: one_value(b) for b in values}
    max_size = max(item["size"] for item in per_value.values())
    witnesses = {
        str(b): item for b, item in per_value.items() if item["size"] == max_size
    }
    return {"max_size": max_size, "per_value": per_value, "max_witnesses": witnesses}


def _matrix_is_full_pattern(matrix: Sequence[Sequence[int]]) -> int | None:
    """If rows are all 2^m binary patterns on m columns, return m."""
    if not matrix:
        return None
    n = len(matrix)
    m = len(matrix[0])
    if m < 1 or n != (1 << m):
        return None
    rows = {tuple(int(v) for v in row) for row in matrix}
    all_rows = {tuple((x >> j) & 1 for j in range(m)) for x in range(1 << m)}
    if rows != all_rows:
        return None
    return m


def full_pattern_partition_number(m: int) -> dict[str, Any]:
    """Exact minimum monochromatic rectangle partition number of the full pattern matrix.

    Matrix rows are all ``2^m`` binary strings of length m; entry (x, j) is
    bit j of x.  Exact minimum is ``2m``.

    Lower bound: for each column j, row ``e_j`` (only bit j set) has a 1 at
    (e_j, j) and 0 in every other column; any monochromatic 1-rectangle
    containing it therefore has column set exactly ``{j}``.  Similarly row
    ``all_ones_except_j`` has its only 0 at column j, forcing every
    monochromatic 0-rectangle covering it to have column set ``{j}``.  The
    2m forced rectangles are distinct.  Upper bound: for each j, rows with
    bit j = 1 times {j}, and rows with bit j = 0 times {j}, partition all cells.
    """
    if m < 1:
        raise ValueError("m must be positive")
    all_ones = (1 << m) - 1
    critical_cells = []
    for j in range(m):
        constraint = 1 << j
        e_j = constraint
        e_j_zeros = all_ones ^ constraint
        critical_cells.append(
            {
                "cell": (e_j, j),
                "value": 1,
                "reason": "row has 1 only in column j; rectangle columns subset {j}",
                "row_zeros_on_columns": [j],
            }
        )
        critical_cells.append(
            {
                "cell": (e_j_zeros, j),
                "value": 0,
                "reason": "row has 0 only in column j; rectangle columns subset {j}",
                "row_zeros_on_columns": [j],
            }
        )
    explicit_rectangles = []
    for j in range(m):
        ones_rows = [x for x in range(1 << m) if (x >> j) & 1]
        zeros_rows = [x for x in range(1 << m) if not ((x >> j) & 1)]
        explicit_rectangles.append({"rows": ones_rows, "cols": [j], "value": 1})
        explicit_rectangles.append({"rows": zeros_rows, "cols": [j], "value": 0})
    # Verify the explicit rectangles are disjoint and cover all cells exactly.
    covered = set()
    for rect in explicit_rectangles:
        for x in rect["rows"]:
            for j in rect["cols"]:
                assert (x, j) not in covered
                covered.add((x, j))
    assert len(covered) == (1 << m) * m
    return {
        "m": m,
        "partition_number": 2 * m,
        "lower_bound_certificate": critical_cells,
        "explicit_rectangles": explicit_rectangles,
    }


def rectangle_partition_number_small(
    matrix: Sequence[Sequence[int]],
    return_witness: bool = False,
) -> dict[str, Any]:
    """Exact monochromatic rectangle partition number for tiny matrices (<=16 cells).

    Enumerates every monochromatic combinatorial rectangle (nonempty row
    subset times nonempty column subset), then solves the exact disjoint-cover
    DP on the cell mask.
    """
    n = len(matrix)
    m = len(matrix[0]) if n else 0
    if n == 0 or m == 0:
        return {"partition_number": 0, "witness": []}
    if n * m > 16:
        raise ValueError("small exact partition solver guard: n*m must be <= 16")
    candidate_map: dict[int, tuple[int, int, int]] = {}
    for row_mask in range(1, 1 << n):
        for col_mask in range(1, 1 << m):
            values = {
                int(matrix[i][j])
                for i in range(n)
                if (row_mask >> i) & 1
                for j in range(m)
                if (col_mask >> j) & 1
            }
            if len(values) != 1:
                continue
            cell_mask = 0
            for i in range(n):
                if (row_mask >> i) & 1:
                    for j in range(m):
                        if (col_mask >> j) & 1:
                            cell_mask |= 1 << (i * m + j)
            if cell_mask not in candidate_map:
                candidate_map[cell_mask] = (row_mask, col_mask, next(iter(values)))
    if not candidate_map:
        raise ValueError("no candidate rectangles")
    candidates = sorted(candidate_map, key=lambda mask: -mask.bit_count())
    by_cell: list[list[int]] = [[] for _ in range(n * m)]
    for mask in candidates:
        bits = mask
        while bits:
            bit = bits & -bits
            by_cell[bit.bit_length() - 1].append(mask)
            bits ^= bit
    full = (1 << (n * m)) - 1
    memo: dict[int, int] = {0: 0}
    choice: dict[int, int] = {}

    def rec(uncovered: int) -> int:
        if uncovered in memo:
            return memo[uncovered]
        # Pick an uncovered cell with the fewest currently legal rectangles.
        best_cands = None
        bits = uncovered
        while bits:
            bit = bits & -bits
            idx = bit.bit_length() - 1
            cands = [mask for mask in by_cell[idx] if (mask & uncovered) == mask]
            if best_cands is None or len(cands) < len(best_cands):
                best_cands = cands
                if len(cands) == 1:
                    break
            bits ^= bit
        if not best_cands:
            memo[uncovered] = 10**9
            return 10**9
        best_cands.sort(key=lambda mask: -(mask & uncovered).bit_count())
        best_value = 10**9
        best_mask = 0
        for mask in best_cands:
            value = 1 + rec(uncovered & ~mask)
            if value < best_value:
                best_value = value
                best_mask = mask
        memo[uncovered] = best_value
        choice[uncovered] = best_mask
        return best_value

    number = rec(full)
    witness = []
    if return_witness:
        uncovered = full
        while uncovered:
            mask = choice[uncovered]
            row_mask, col_mask, value = candidate_map[mask]
            witness.append(
                {
                    "rows": [i for i in range(n) if (row_mask >> i) & 1],
                    "cols": [j for j in range(m) if (col_mask >> j) & 1],
                    "value": value,
                }
            )
            uncovered &= ~mask
    return {
        "partition_number": number,
        "witness": witness,
        "candidate_count": len(candidates),
    }


def rectangle_partition_number(
    matrix: Sequence[Sequence[int]],
    return_witness: bool = False,
) -> dict[str, Any]:
    """Dispatch exact partition number for tiny matrices or full pattern matrices."""
    n = len(matrix)
    m = len(matrix[0]) if n else 0
    if n * m <= 16:
        result = rectangle_partition_number_small(matrix, return_witness=return_witness)
        result["method"] = "exhaustive_cell_dp"
        return result
    full_m = _matrix_is_full_pattern(matrix)
    if full_m is not None:
        result = full_pattern_partition_number(full_m)
        result["method"] = "full_pattern_certificate"
        return result
    raise ValueError(
        "exact partition solver supports n*m <= 16 or full pattern matrices"
    )


def boolean_hierarchy_row(
    matrix: Sequence[Sequence[int]],
    include_partition_witness: bool = False,
) -> dict[str, Any]:
    """Exact comparison of residual-table bounds against contextual bits Q.

    Matrix rows are distinct-input domain elements (e.g. reachable states) and
    columns are query/continuation inputs; entries are Boolean outputs.
    """
    q = distinct_rows(matrix)
    Q = log2_bound_int(q)
    sign_r = rank_over_q(sign_matrix(matrix))
    rank_bound = log2_bound_int(sign_r)
    gf2_r = gf2_rank(matrix)
    binary_r = rank_over_q(matrix)
    fool = max_fooling_set(matrix)
    fool_bound = log2_bound_int(fool["max_size"])
    part = rectangle_partition_number(
        matrix, return_witness=include_partition_witness
    )
    part_number = part["partition_number"]
    partition_bound = log2_bound_int(part_number)
    row = {
        "rows": len(matrix),
        "cols": len(matrix[0]) if matrix else 0,
        "distinct_rows_q": q,
        "contextual_bits_Q": Q,
        "sign_rank": sign_r,
        "rank_bound_bits": rank_bound,
        "binary_rank_Q": binary_r,
        "gf2_rank": gf2_r,
        "max_fooling_size": fool["max_size"],
        "fooling_entries": fool["per_value"],
        "fooling_bound_bits": fool_bound,
        "rectangle_partition_number": part_number,
        "rectangle_partition_bound_bits": partition_bound,
        "rank_bound_le_Q": rank_bound <= Q,
        "fooling_bound_le_Q": fool_bound <= Q,
        "partition_vs_Q": (
            "-" if partition_bound < Q else "=" if partition_bound == Q else "+"
        ),
        "rank_vs_Q": (
            "-" if rank_bound < Q else "=" if rank_bound == Q else "+"
        ),
        "fooling_vs_Q": (
            "-" if fool_bound < Q else "=" if fool_bound == Q else "+"
        ),
        "partition": {
            "number": part_number,
            "bound_bits": partition_bound,
            "method": part.get("method"),
        },
    }
    if include_partition_witness:
        row["partition"]["witness"] = part.get("witness", [])
    return row


def exhaustive_3x3_hierarchy_scan() -> dict[str, Any]:
    """Exhaust exact hierarchy inequalities over all 512 3x3 Boolean matrices."""
    total = 0
    relations = {
        "rank_bound_lt_Q": 0,
        "rank_bound_eq_Q": 0,
        "rank_bound_gt_Q": 0,
        "fooling_bound_lt_Q": 0,
        "fooling_bound_eq_Q": 0,
        "fooling_bound_gt_Q": 0,
        "partition_bound_lt_Q": 0,
        "partition_bound_eq_Q": 0,
        "partition_bound_gt_Q": 0,
    }
    examples: dict[str, Any] = {}
    partition_histogram: dict[int, int] = {}
    Q_histogram: dict[int, int] = {}
    for mask in range(1 << 9):
        matrix = [
            [(mask >> (i * 3 + j)) & 1 for j in range(3)]
            for i in range(3)
        ]
        row = boolean_hierarchy_row(matrix)
        total += 1
        Q = row["contextual_bits_Q"]
        Q_histogram[Q] = Q_histogram.get(Q, 0) + 1
        part_number = row["rectangle_partition_number"]
        partition_histogram[part_number] = partition_histogram.get(part_number, 0) + 1
        for prefix, key in (
            ("rank_bound", "rank_vs_Q"),
            ("fooling_bound", "fooling_vs_Q"),
            ("partition_bound", "partition_vs_Q"),
        ):
            relation = row[key]
            suffix = {"-": "lt", "=": "eq", "+": "gt"}[relation]
            relations[f"{prefix}_{suffix}_Q"] += 1
            if relation == "-" and f"{prefix}_lt_example" not in examples:
                examples[f"{prefix}_lt_example"] = {
                    "mask": mask,
                    "matrix": matrix,
                    "hierarchy": row,
                }
            if relation == "+" and f"{prefix}_gt_example" not in examples:
                examples[f"{prefix}_gt_example"] = {
                    "mask": mask,
                    "matrix": matrix,
                    "hierarchy": row,
                }
        assert row["rank_bound_le_Q"], "rank bound violated contextual bits"
        assert row["fooling_bound_le_Q"], "fooling bound violated contextual bits"
    return {
        "total": total,
        "relations": relations,
        "Q_histogram": dict(sorted(Q_histogram.items())),
        "partition_histogram": dict(sorted(partition_histogram.items())),
        "examples": examples,
        "all_rank_bounds_le_Q": relations["rank_bound_gt_Q"] == 0,
        "all_fooling_bounds_le_Q": relations["fooling_bound_gt_Q"] == 0,
    }


# ---------------------------------------------------------------------------
# Matrix witnesses for the equality / INDEX communication tables
# ---------------------------------------------------------------------------

def equality_matrix(n: int) -> list[list[int]]:
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def index_matrix(k: int) -> list[list[int]]:
    """Rows x in {0,1}^k, columns coordinates j=0..k-1, entry bit_j(x)."""
    return [
        [(x >> j) & 1 for j in range(k)]
        for x in range(1 << k)
    ]


def two_way_protocol_bounds(kind: str, parameter: int) -> dict[str, Any]:
    """Explicit protocol upper bounds and partition lower bound for named tables.

    equality_n: Alice sends her symbol in ceil(log2 n) bits; Bob computes the
    equality bit and sends it back (1 bit).  Total ceil(log2 n)+1 bits.

    index_k: Bob sends his coordinate index in ceil(log2 k) bits; Alice sends
    the selected state bit in 1 bit.  Total ceil(log2 k)+1 bits.
    """
    if kind == "equality":
        matrix = equality_matrix(parameter)
        one_way_upper = log2_bound_int(parameter)
        two_way_upper = one_way_upper + 1
    elif kind == "index":
        matrix = index_matrix(parameter)
        one_way_upper = parameter
        two_way_upper = log2_bound_int(parameter) + 1
    else:
        raise ValueError(f"unknown family {kind!r}")
    row = boolean_hierarchy_row(matrix)
    partition_lower = row["rectangle_partition_bound_bits"]
    return {
        "kind": kind,
        "parameter": parameter,
        "matrix": matrix,
        "one_way_Alice_to_Bob_bits": one_way_upper,
        "one_way_matches_distinct_rows": (
            one_way_upper == row["contextual_bits_Q"]
        ),
        "two_way_upper_bits": two_way_upper,
        "two_way_partition_lower_bits": partition_lower,
        "two_way_exact_bits": (
            two_way_upper
            if two_way_upper == partition_lower
            else None
        ),
        "hierarchy": row,
    }
