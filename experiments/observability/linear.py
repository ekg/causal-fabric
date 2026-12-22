"""Exact GF(2) observability, reachability, and grouped sensor/actuator cover.

Conventions
-----------
State x in GF(2)^n is a column vector (bit i = coordinate i).  A is given by
rows: row i is e_i^T A, so (A x)_i = parity(row_i & x).  Sensor rows C are
row vectors; C A^j is computed by repeated right multiplication of rows by A.
Actuator columns B are column vectors; A^j B is computed by repeated left
multiplication by A.

Time window convention: an observation trace for a sensor location over the
inclusive window t = 0, 1, ..., T consists of rows C_i, C_i A, ..., C_i A^T.
A reachability trace for an actuator location over delays j = 0, ..., T
consists of columns B_i, A B_i, ..., A^T B_i.

Cost conventions
----------------
* individual observation: one (location, time) row, cost 1 each.
* grouped location: one location trace (all times in the window), cost 1.
"""

from __future__ import annotations

from itertools import combinations

from .gf2 import (
    mat_pow,
    mat_vec,
    parity,
    rank,
    rowspace_basis,
    xor_selected,
)


# ---------------------------------------------------------------------------
# Elementary linear cellular automata
# ---------------------------------------------------------------------------

def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """Elementary CA local rule f_r(l, c, h) = (r >> (4l + 2c + h)) & 1."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def linear_coefficients(rule: int) -> tuple[int, int, int] | None:
    """Return (alpha, beta, gamma) with f = alpha*l ^ beta*c ^ gamma*h, or None.

    Returns None if the elementary radius-one rule is not GF(2)-linear
    (equivalently, not of the form 0 or a nonzero linear form on 3 bits).
    """
    if rule_bit(rule, 0, 0, 0) != 0:
        return None
    table = {
        (l, c, h): rule_bit(rule, l, c, h)
        for l in (0, 1) for c in (0, 1) for h in (0, 1)
    }
    alpha = table[(1, 0, 0)]
    beta = table[(0, 1, 0)]
    gamma = table[(0, 0, 1)]
    for (l, c, h), val in table.items():
        if val != (alpha * l ^ beta * c ^ gamma * h):
            return None
    return alpha, beta, gamma


LINEAR_RULES: tuple[int, ...] = tuple(
    r for r in range(256) if linear_coefficients(r) is not None
)


def ca_matrix(rule: int, n: int) -> list[int]:
    """Row representation of one synchronous radius-one CA step on a ring."""
    coeffs = linear_coefficients(rule)
    if coeffs is None:
        raise ValueError(f"rule {rule} is not GF(2)-linear")
    alpha, beta, gamma = coeffs
    rows: list[int] = []
    for i in range(n):
        row = 0
        if alpha:
            row ^= 1 << ((i - 1) % n)
        if beta:
            row ^= 1 << i
        if gamma:
            row ^= 1 << ((i + 1) % n)
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# Observability and reachability rows/columns
# ---------------------------------------------------------------------------

def row_orbit(c: int, a_rows: list[int], steps: int) -> list[int]:
    """c, c A, ..., c A^steps over GF(2)."""
    out = []
    v = c
    for _ in range(steps + 1):
        out.append(v)
        v = xor_selected(a_rows, v)
    return out


def observability_traces(
    a_rows: list[int], c_rows: list[int], t_horizon: int
) -> list[list[int]]:
    """Per-sensor-location trace rows c_i A^j for j = 0..t_horizon."""
    return [row_orbit(c, a_rows, t_horizon) for c in c_rows]


def observability_matrix(
    a_rows: list[int], c_rows: list[int], t_horizon: int
) -> list[int]:
    """All rows C A^j stacked (j = 0..t_horizon)."""
    rows: list[int] = []
    for trace in observability_traces(a_rows, c_rows, t_horizon):
        rows.extend(trace)
    return rows


def col_orbit(b: int, a_rows: list[int], steps: int) -> list[int]:
    """b, A b, ..., A^steps b over GF(2)."""
    out = []
    v = b
    for _ in range(steps + 1):
        out.append(v)
        v = mat_vec(a_rows, v)
    return out


def reachability_traces(
    a_rows: list[int], b_cols: list[int], t_horizon: int
) -> list[list[int]]:
    """Per-actuator-location trace columns A^j b_i for j = 0..t_horizon."""
    return [col_orbit(b, a_rows, t_horizon) for b in b_cols]


def reachability_matrix(
    a_rows: list[int], b_cols: list[int], t_horizon: int
) -> list[int]:
    rows: list[int] = []
    for trace in reachability_traces(a_rows, b_cols, t_horizon):
        rows.extend(trace)
    return rows


# ---------------------------------------------------------------------------
# Trace subspaces and grouped cover
# ---------------------------------------------------------------------------

def trace_subspaces(traces: list[list[int]]) -> list[list[int]]:
    return [rowspace_basis(t) for t in traces]


def individual_min_observations(
    a_rows: list[int], c_rows: list[int], t_horizon: int
) -> dict:
    """Minimum individual (location, time) observations to span the observable space.

    Individual rows are vectors; their rank function is a matroid rank, so
    greedy basis selection (in location-major, time-minor order) is exact.
    """
    traces = observability_traces(a_rows, c_rows, t_horizon)
    n = len(a_rows)
    collected: list[int] = []
    selected: list[tuple[int, int]] = []
    order = 0
    for loc, trace in enumerate(traces):
        for time_idx, v in enumerate(trace):
            order += 1
            if rank(collected + [v]) > rank(collected):
                collected.append(v)
                selected.append((loc, time_idx))
    obs_dim = len(collected)
    return {
        "observable_dim": obs_dim,
        "fully_observable": obs_dim == n,
        "min_individual_observations": obs_dim,  # span observable subspace
        "selected_observations": selected,
    }


def greedy_grouped_cover(traces: list[list[int]], target_dim: int | None = None) -> dict:
    """Deterministic greedy cover: max marginal rank gain, smallest index ties."""
    bases = [rowspace_basis(t) for t in traces]
    union = rowspace_basis([v for b in bases for v in b])
    if target_dim is None:
        target_dim = len(union)
    chosen: list[int] = []
    current: list[int] = []
    cur_dim = 0
    while cur_dim < target_dim:
        best_i = None
        best_gain = 0
        for i, b in enumerate(bases):
            if i in chosen:
                continue
            gain = rank(current + b) - cur_dim
            if gain > best_gain:
                best_gain = gain
                best_i = i
        if best_i is None:
            return {
                "success": False,
                "chosen": chosen,
                "cost": None,
                "target_dim": target_dim,
                "achieved_dim": cur_dim,
            }
        chosen.append(best_i)
        current = rowspace_basis(current + bases[best_i])
        cur_dim = len(current)
    return {
        "success": True,
        "chosen": chosen,
        "cost": len(chosen),
        "target_dim": target_dim,
        "achieved_dim": cur_dim,
    }


def exact_grouped_cover(
    traces: list[list[int]],
    target_dim: int | None = None,
    collect_all: bool = False,
) -> dict:
    """Exact minimum location cover by exhaustive subset enumeration.

    Subsets are tested in increasing cardinality; all subsets of the optimal
    cardinality are collected when collect_all is True.  For small instances
    (the intended regime) this visits every subset up to the optimum.
    """
    bases = [rowspace_basis(t) for t in traces]
    union = rowspace_basis([v for b in bases for v in b])
    union_dim = len(union)
    if target_dim is None:
        target_dim = union_dim
    n_locations = len(bases)
    if target_dim > union_dim:
        return {
            "success": False,
            "cost": None,
            "optimal_subsets": [],
            "subsets_checked": 0,
            "target_dim": target_dim,
            "union_dim": union_dim,
        }
    if target_dim == 0:
        return {
            "success": True,
            "cost": 0,
            "optimal_subsets": [[]],
            "subsets_checked": 0,
            "target_dim": 0,
            "union_dim": 0,
        }
    subsets_checked = 0
    for size in range(1, n_locations + 1):
        found: list[list[int]] = []
        for comb in combinations(range(n_locations), size):
            subsets_checked += 1
            rows: list[int] = []
            for i in comb:
                rows.extend(bases[i])
            if rank(rows) == target_dim:
                found.append(list(comb))
                if not collect_all:
                    break
        if found:
            return {
                "success": True,
                "cost": size,
                "optimal_subsets": found,
                "subsets_checked": subsets_checked,
                "target_dim": target_dim,
                "union_dim": union_dim,
            }
    return {
        "success": False,
        "cost": None,
        "optimal_subsets": [],
        "subsets_checked": subsets_checked,
        "target_dim": target_dim,
        "union_dim": union_dim,
    }


def grouped_sensor_analysis(
    a_rows: list[int], c_rows: list[int], t_horizon: int
) -> dict:
    """Compare individual observations, exact grouped cover, and grouped greedy."""
    n = len(a_rows)
    traces = observability_traces(a_rows, c_rows, t_horizon)
    bases = trace_subspaces(traces)
    union = rowspace_basis([v for b in bases for v in b])
    obs_dim = len(union)
    exact = exact_grouped_cover(traces, target_dim=obs_dim, collect_all=True)
    indiv = individual_min_observations(a_rows, c_rows, t_horizon)
    pure_greedy = greedy_grouped_cover(bases, target_dim=obs_dim)
    return {
        "n": n,
        "t_horizon": t_horizon,
        "num_locations": len(c_rows),
        "observable_dim": obs_dim,
        "fully_observable": obs_dim == n,
        "trace_dims": [len(b) for b in bases],
        "individual": indiv,
        "exact_grouped": exact,
        "greedy_grouped": pure_greedy,
        "greedy_suboptimal": (
            pure_greedy["success"]
            and exact["success"]
            and pure_greedy["cost"] > exact["cost"]
        ),
    }


# ---------------------------------------------------------------------------
# Matroid exchange diagnostics
# ---------------------------------------------------------------------------

def rank_of_subset(rows: list[int], subset: list[int]) -> int:
    return rank([rows[i] for i in subset])


def check_matroid_exchange(rows: list[int]) -> bool:
    r"""Exact matroid exchange check for small sets of observation vectors.

    For every pair of independent subsets I, J with |I| < |J|, there must be
    j in J \ I with I + {j} independent.  Here independence is rank == size,
    and the greedy basis algorithm for individual observations is exact
    precisely because these vectors form a matroid.
    """
    m = len(rows)
    ranks = {mask: 0 for mask in range(1 << m)}
    for mask in range(1 << m):
        ranks[mask] = rank([rows[i] for i in range(m) if (mask >> i) & 1])
    for i_mask in range(1 << m):
        if ranks[i_mask] != i_mask.bit_count():
            continue
        for j_mask in range(1 << m):
            if ranks[j_mask] != j_mask.bit_count():
                continue
            if i_mask.bit_count() >= j_mask.bit_count():
                continue
            ok = any(
                ranks[i_mask | (1 << i)] > ranks[i_mask]
                for i in range(m)
                if ((j_mask >> i) & 1) and not ((i_mask >> i) & 1)
            )
            if not ok:
                return False
    return True


def check_grouped_submodularity(traces: list[list[int]]) -> bool:
    """Check r(A)+r(B) >= r(A|B)+r(A&B) for grouped location trace rank."""
    bases = [rowspace_basis(t) for t in traces]
    m = len(bases)
    ranks = {mask: 0 for mask in range(1 << m)}
    for mask in range(1 << m):
        rows: list[int] = []
        for i in range(m):
            if (mask >> i) & 1:
                rows.extend(bases[i])
        ranks[mask] = rank(rows)
    for a in range(1 << m):
        for b in range(1 << m):
            if ranks[a] + ranks[b] < ranks[a | b] + ranks[a & b]:
                return False
    return True


def check_all_sets_augmentation(traces: list[list[int]]) -> bool:
    """Brute-force r(A+{b})>r(A) check for all subsets with |A|<|B|.

    This augmentation property is not required of a submodular/polymatroid
    rank function and fails for grouped traces (the relevant matroid
    exchange axiom applies to independent sets of unit-rank elements).
    """
    bases = [rowspace_basis(t) for t in traces]
    m = len(bases)
    ranks = {mask: 0 for mask in range(1 << m)}
    for mask in range(1 << m):
        rows: list[int] = []
        for i in range(m):
            if (mask >> i) & 1:
                rows.extend(bases[i])
        ranks[mask] = rank(rows)
    for a in range(1 << m):
        for b in range(1 << m):
            if a.bit_count() >= b.bit_count():
                continue
            ok = any(
                ranks[a | (1 << i)] > ranks[a]
                for i in range(m)
                if ((b >> i) & 1) and not ((a >> i) & 1)
            )
            if not ok:
                return False
    return True


# ---------------------------------------------------------------------------
# Open-loop output forcing from reachability columns
# ---------------------------------------------------------------------------

def force_output_open_loop(
    a_rows: list[int],
    b_cols: list[int],
    c_row: int,
    t_deadline: int,
    desired: int,
    uncertainty_basis: list[int] | None = None,
    base_state: int = 0,
) -> dict:
    """Open-loop forcing of y_T = c x_T to `desired` over x_0 in uncertainty.

    Dynamics: x_{t+1} = A x_t + B u_t with scalar input bits u_t for each
    actuator column of B; x_T = A^T x_0 + sum_{t=0}^{T-1} A^{T-1-t} B u_t.
    Cost is number of scalar input bits set to 1 (minimum number of
    interventions).  If uncertainty_basis is None, uncertainty is all of
    GF(2)^n; otherwise x_0 ranges over base_state + span(uncertainty_basis).
    """
    n = len(a_rows)
    if uncertainty_basis is None:
        uncertainty_basis = [1 << i for i in range(n)]
        base_state = 0
    # Row functional on x_0 at the deadline.
    c_final = c_row
    for _ in range(t_deadline):
        c_final = xor_selected(a_rows, c_final)

    # c_final must vanish on every uncertainty direction.
    if any(parity(c_final & v) for v in uncertainty_basis):
        return {
            "possible": False,
            "reason": "initial-state uncertainty affects deadline output",
            "min_interventions": None,
            "control_effect_nonzero": None,
        }
    base_output = parity(c_final & base_state)

    # Control effect: columns A^j b_i for j = 0..T-1.
    effect_bits: list[int] = []
    for j in range(t_deadline):
        a_pow_b = [mat_vec(mat_pow(a_rows, j), b) for b in b_cols]
        for col in a_pow_b:
            effect_bits.append(parity(c_row & col))
    control_effect_nonzero = any(effect_bits)
    if base_output == desired:
        return {
            "possible": True,
            "reason": "output already matches for every state in uncertainty set",
            "min_interventions": 0,
            "control_effect_nonzero": control_effect_nonzero,
        }
    if control_effect_nonzero:
        return {
            "possible": True,
            "reason": "one control bit flips deadline output prediction",
            "min_interventions": 1,
            "control_effect_nonzero": control_effect_nonzero,
        }
    return {
        "possible": False,
        "reason": "no actuator column affects deadline output and output is fixed",
        "min_interventions": None,
        "control_effect_nonzero": control_effect_nonzero,
    }


# ---------------------------------------------------------------------------
# Small explicit witnesses
# ---------------------------------------------------------------------------

def greedy_witness_dim4() -> dict:
    """Smallest tie-sensitive greedy failure: n=4, 3 locations, T=1.

    State basis e0..e3.  Rows of A act on row vectors as
    e0 -> 0, e1 -> e0, e2 -> e2, e3 -> e2.
    Sensor traces:
      loc 0: span(e0+e2, e2)         = span(e0, e2)
      loc 1: span(e1, e0)            = span(e0, e1)
      loc 2: span(e3, e2)            = span(e2, e3)
    All trace ranks are 2.  Greedy picks loc0 (smallest index on tie), then
    loc1, then loc2: cost 3.  Exact optimum {loc1, loc2} has cost 2 and spans
    all of GF(2)^4.
    """
    a_rows = [0b0000, 0b0001, 0b0100, 0b0100]
    c_rows = [0b0101, 0b0010, 0b1000]  # e0+e2, e1, e3
    return {
        "name": "greedy_tie_dim4",
        "a_rows": a_rows,
        "c_rows": c_rows,
        "t_horizon": 1,
        "analysis": grouped_sensor_analysis(a_rows, c_rows, 1),
    }


def greedy_witness_dim6_strict() -> dict:
    """Strict-margin greedy failure: n=6, 3 locations, T=3.

    Rows of A act on row vectors as
      e0 -> e0+e1, e1 -> e1, e2 -> e0,
      e3 -> e4, e4 -> e3+e4, e5 -> e3.
    Sensor traces:
      loc 0 (c=e0+e3): V0 = span(e0,e1,e3,e4), dim 4
      loc 1 (c=e2):    V1 = span(e0,e1,e2),    dim 3
      loc 2 (c=e5):    V2 = span(e3,e4,e5),    dim 3
    V1+V2 = GF(2)^6 (cost 2); greedy starts with unique max-rank V0, then adds
    one rank from each of V1 and V2, cost 3 regardless of ties after step 1.
    """
    # rows: e0->e0+e1=0b000011, e1->e1=0b000010, e2->e0=0b000001,
    #       e3->e4=0b010000, e4->e3+e4=0b011000, e5->e3=0b001000
    a_rows = [
        0b000011,
        0b000010,
        0b000001,
        0b010000,
        0b011000,
        0b001000,
    ]
    c_rows = [0b001001, 0b000100, 0b100000]  # e0+e3, e2, e5
    return {
        "name": "greedy_strict_dim6",
        "a_rows": a_rows,
        "c_rows": c_rows,
        "t_horizon": 3,
        "analysis": grouped_sensor_analysis(a_rows, c_rows, 3),
    }


def exchange_failure_witness() -> dict:
    r"""Grouped location rank fails matroid exchange: n=2, 3 locations, T=1.

    A rows: e0 -> 0, e1 -> e1.  Sensor rows c_A=e0+e1, c_B1=e0, c_B2=e1.
    Trace of c_A is span(e0+e1, e1) = GF(2)^2 (rank 2); traces of c_B1 and
    c_B2 have rank 1 each.  With A_set={locA} and B_set={locB1,locB2},
    |A_set|<|B_set| but no b in B_set\A_set raises rank(A_set), which is
    already 2 = rank(B_set).
    """
    a_rows = [0b00, 0b10]
    c_rows = [0b11, 0b01, 0b10]
    traces = trace_subspaces(observability_traces(a_rows, c_rows, 1))
    return {
        "name": "grouped_exchange_failure",
        "a_rows": a_rows,
        "c_rows": c_rows,
        "t_horizon": 1,
        "traces": traces,
        "all_sets_augmentation_holds": check_all_sets_augmentation(traces),
        "singleton_ranks": [len(t) for t in traces],
        "submodular": check_grouped_submodularity(traces),
    }
