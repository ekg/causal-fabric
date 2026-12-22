"""Round-9 additive CRG lane: exact GF(2) boundary-transducer quotient theorem.

Declared model (default conventions; alternatives are tested separately):
- ECA rule convention ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``.
- Affine rules have the form ``f(l, c, h) = e XOR a*l XOR b*c XOR c*h`` over
  GF(2), with ``(a, b, c)`` the linear part and ``e`` the affine constant.
- Block width ``w >= 1``; state ``x_t in GF(2)^w``; external boundary streams
  ``u_t = (u_L, u_R)``; ghost-cell boundaries ``x_{t,-1} = u_L`` and
  ``x_{t,w} = u_R``; update
  ``x_{t+1,i} = a*x_{t,i-1} + b*x_{t,i} + c*x_{t,i+1} + e`` (GF(2)).
- Default output convention "current_edge_pair": ``y_t = (x_{t,0}, x_{t,w-1})``
  (both ports coincide for ``w = 1``).
- Default initial-state set: all rows GF(2)^w; input words are all finite words
  of length ``T`` over GF(2)^2; horizon ``T`` observes ``y_0, ..., y_T``.
- Arithmetic is exact GF(2) / integer; no floating point or measurement.

The central exact result is the unified row-span rank theorem

    r(w, T) = min(w, alpha*T + 2),   alpha = int(a) + int(c) in {0, 1, 2},

where ``alpha`` is the ordinary integer count of non-zero coupling
coefficients (not a GF(2) sum).  The behavioral quotient over horizon T has
``2**r(w, T)`` equivalence classes.  All proofs are in ``notes.md``; the code
computes exact ranks, explicit Mealy partition refinements, sensitivity
counterexamples, composition compression witnesses and regime tables.
"""
from __future__ import annotations

from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

INPUT_PAIRS: Tuple[Tuple[int, int], ...] = ((0, 0), (0, 1), (1, 0), (1, 1))
OUTPUT_MODES = (
    "current_edge_pair",
    "next_edge_pair",
    "left_edge",
    "right_edge",
    "full_state",
)
BOUNDARY_MODES = (
    "open",
    "open_zero_absorbing",
    "ring",
    "reflecting",
    "clamped_dirichlet",
)


def affine_parts(rule: int) -> Optional[Tuple[Tuple[int, int, int], int]]:
    """Return ``((a, b, c), e)`` if ``rule`` is affine, else ``None``."""
    f = lambda l, c, h: (rule >> (4 * l + 2 * c + h)) & 1
    e = f(0, 0, 0)
    a, b, c = f(1, 0, 0) ^ e, f(0, 1, 0) ^ e, f(0, 0, 1) ^ e
    for l in (0, 1):
        for center in (0, 1):
            for h in (0, 1):
                if f(l, center, h) != (e ^ (a & l) ^ (b & center) ^ (c & h)):
                    return None
    return (a, b, c), e


def affine_rules() -> List[Tuple[int, Tuple[int, int, int], int]]:
    """All 16 affine ECA rules as ``(rule, (a, b, c), e)``."""
    out: List[Tuple[int, Tuple[int, int, int], int]] = []
    for rule in range(256):
        parts = affine_parts(rule)
        if parts is not None:
            out.append((rule, parts[0], parts[1]))
    return out


def alpha(a: int, c: int) -> int:
    """Integer coupling count ``a + c`` in {0, 1, 2}; NOT the GF(2) sum."""
    return int(a) + int(c)


def linear_part_class(a: int, b: int, c: int) -> str:
    """Class name of a linear part; depends only on (a, c)."""
    if a == 0 and c == 0:
        return "independent_cells"
    if a != c:
        return "one_sided"
    return "two_sided"


def formula_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    """Closed-form observability rank ``min(w, alpha*T + 2)``."""
    if w < 1 or T < 0:
        raise ValueError("w >= 1 and T >= 0 required")
    return min(w, alpha(a, c) * T + 2)


def formula_rank_infinite(a: int, b: int, c: int, w: int) -> int:
    """Rank over all finite input words (horizon T -> infinity)."""
    if w < 1:
        raise ValueError("w >= 1 required")
    if w == 1:
        return 1
    if a == 0 and c == 0:
        return min(w, 2)
    return w


def A_rows(a: int, b: int, c: int, w: int, boundary: str = "open") -> List[int]:
    """Rows of the GF(2) state-difference operator A as integer bitmasks.

    Bit j of row i is ``A[i][j]``.  ``open`` and ``open_zero_absorbing`` have
    identical difference dynamics; ``ring`` wraps both ends; ``reflecting``
    identifies ghost cells with boundary cells; ``clamped_dirichlet`` applies
    the open update and then zeroes the two boundary state coordinates.
    """
    if boundary not in BOUNDARY_MODES:
        raise ValueError(f"unknown boundary mode: {boundary}")
    if w < 1:
        raise ValueError("w >= 1 required")
    rows: List[int] = []
    for i in range(w):
        row = 0
        if boundary == "ring":
            if b:
                row ^= 1 << i
            if a:
                row ^= 1 << ((i - 1) % w)
            if c:
                row ^= 1 << ((i + 1) % w)
        elif boundary == "reflecting":
            if b:
                row ^= 1 << i
            if a:
                row ^= 1 << (i - 1 if i > 0 else 0)
            if c:
                row ^= 1 << (i + 1 if i + 1 < w else w - 1)
        elif boundary == "clamped_dirichlet":
            if 0 < i < w - 1:
                if b:
                    row ^= 1 << i
                if a:
                    row ^= 1 << (i - 1)
                if c:
                    row ^= 1 << (i + 1)
        else:  # open and open_zero_absorbing
            if b:
                row ^= 1 << i
            if a and i > 0:
                row ^= 1 << (i - 1)
            if c and i + 1 < w:
                row ^= 1 << (i + 1)
        rows.append(row)
    return rows


def _C_rows(w: int, output_mode: str) -> List[int]:
    """Rows of the output map C as integer bitmasks."""
    if output_mode not in OUTPUT_MODES:
        raise ValueError(f"unknown output mode: {output_mode}")
    if output_mode in ("current_edge_pair", "next_edge_pair"):
        return [1] if w == 1 else [1, 1 << (w - 1)]
    if output_mode == "left_edge":
        return [1]
    if output_mode == "right_edge":
        return [1 << (w - 1)]
    return [1 << i for i in range(w)]  # full_state


def row_times_A(v: int, rows: Sequence[int], w: int) -> int:
    """Row vector ``v`` (bitmask) times matrix with rows ``rows``."""
    out = 0
    bits = v
    while bits:
        lsb = bits & -bits
        i = lsb.bit_length() - 1
        out ^= rows[i]
        bits ^= lsb
    return out & ((1 << w) - 1)


def gf2_rank_masks(rows: Iterable[int], ncols: int) -> int:
    """Exact GF(2) rank of bitmask rows with ``ncols`` columns."""
    mask = (1 << ncols) - 1
    basis: Dict[int, int] = {}
    rank = 0
    for value in rows:
        x = value & mask
        while x:
            pivot = x.bit_length() - 1
            if pivot in basis:
                x ^= basis[pivot]
            else:
                basis[pivot] = x
                rank += 1
                break
    return rank


def observability_rank(
    a: int,
    b: int,
    c: int,
    w: int,
    T: int,
    output_mode: str = "current_edge_pair",
    boundary: str = "open",
) -> int:
    """Exact rank of the stacked observation rows over horizon ``T``."""
    if w < 1 or T < 0:
        raise ValueError("w >= 1 and T >= 0 required")
    if output_mode not in OUTPUT_MODES:
        raise ValueError(f"unknown output mode: {output_mode}")
    if boundary not in BOUNDARY_MODES:
        raise ValueError(f"unknown boundary mode: {boundary}")
    rows = A_rows(a, b, c, w, boundary)
    gens = _C_rows(w, output_mode)
    if output_mode == "next_edge_pair":
        # y_t = C x_{t+1} => differences are C A^{t+1} d_0 for t = 0..T.
        gens = [row_times_A(g, rows, w) for g in gens]
    all_rows: List[int] = []
    for _ in range(T + 1):
        all_rows.extend(gens)
        gens = [row_times_A(g, rows, w) for g in gens]
    return gf2_rank_masks(all_rows, w)


def observability_rank_open_zero_absorbing(
    a: int, b: int, c: int, w: int, T: int
) -> int:
    """Rank for a fixed-zero exterior (no external input stream)."""
    return observability_rank(
        a, b, c, w, T, output_mode="current_edge_pair",
        boundary="open_zero_absorbing",
    )


def observability_rank_ring(a: int, b: int, c: int, w: int, T: int) -> int:
    return observability_rank(
        a, b, c, w, T, output_mode="current_edge_pair", boundary="ring"
    )


def observability_rank_reflecting(a: int, b: int, c: int, w: int, T: int) -> int:
    return observability_rank(
        a, b, c, w, T, output_mode="current_edge_pair", boundary="reflecting"
    )


def observability_rank_clamped_dirichlet(
    a: int, b: int, c: int, w: int, T: int
) -> int:
    return observability_rank(
        a, b, c, w, T, output_mode="current_edge_pair",
        boundary="clamped_dirichlet",
    )


def build_mealy_transducer(
    a: int, b: int, c: int, e: int, w: int
) -> Tuple[List[Tuple[int, int]], List[List[int]]]:
    """Explicit finite Mealy/Moore transducer on all states GF(2)^w.

    Returns ``(outputs, transitions)`` where ``outputs[x]`` is the current
    edge-pair output of state x and ``transitions[x][u_index]`` is the next
    state for ``INPUT_PAIRS[u_index]`` under the declared open-port model.
    """
    if w < 1:
        raise ValueError("w >= 1 required")
    n = 1 << w
    outputs: List[Tuple[int, int]] = [
        (x & 1, (x >> (w - 1)) & 1) for x in range(n)
    ]
    transitions: List[List[int]] = [[0] * 4 for _ in range(n)]
    for x in range(n):
        for u_index, (u_left, u_right) in enumerate(INPUT_PAIRS):
            y = 0
            for i in range(w):
                left = u_left if i == 0 else (x >> (i - 1)) & 1
                center = (x >> i) & 1
                right = u_right if i == w - 1 else (x >> (i + 1)) & 1
                bit = e ^ (a & left) ^ (b & center) ^ (c & right)
                y |= (bit & 1) << i
            transitions[x][u_index] = y
    return outputs, transitions


def _canonical_labels(items: Sequence[object]) -> List[int]:
    table: Dict[object, int] = {}
    labels: List[int] = []
    for item in items:
        if item not in table:
            table[item] = len(table)
        labels.append(table[item])
    return labels


def _refine_once(labels: Sequence[int], transitions: Sequence[Sequence[int]]) -> List[int]:
    signatures = [
        (labels[x],)
        + tuple(labels[target] for target in transitions[x])
        for x in range(len(labels))
    ]
    return _canonical_labels(signatures)


def mealy_equivalence_classes(
    a: int, b: int, c: int, e: int, w: int, T: Optional[int] = None
) -> List[int]:
    """Partition refinement over explicit Mealy transducers.

    ``T`` finite gives horizon-T behavioral classes; ``T = None`` refines
    until stabilization (all finite input words).
    """
    outputs, transitions = build_mealy_transducer(a, b, c, e, w)
    labels = _canonical_labels(outputs)
    if T is None:
        while True:
            new_labels = _refine_once(labels, transitions)
            if len(set(new_labels)) == len(set(labels)):
                return new_labels
            labels = new_labels
    if T < 0:
        raise ValueError("T >= 0 required")
    for _ in range(T):
        old_count = len(set(labels))
        labels = _refine_once(labels, transitions)
        if len(set(labels)) == old_count:
            break
    return labels


def mealy_class_count(
    a: int, b: int, c: int, e: int, w: int, T: Optional[int] = None
) -> int:
    return len(set(mealy_equivalence_classes(a, b, c, e, w, T)))


def reachable_states_from(
    a: int, b: int, c: int, e: int, w: int, initial_state: int = 0
) -> List[int]:
    """Reachable states under all open-port input words from a fixed row."""
    _, transitions = build_mealy_transducer(a, b, c, e, w)
    seen = {initial_state}
    frontier = [initial_state]
    while frontier:
        x = frontier.pop()
        for target in transitions[x]:
            if target not in seen:
                seen.add(target)
                frontier.append(target)
    return sorted(seen)


def cost_vector(
    a: int, b: int, c: int, w: int, T: int, boundary: str = "open"
) -> Dict[str, object]:
    """Declared separate cost tuple for the horizon-T behavioral quotient."""
    r = observability_rank(a, b, c, w, T, "current_edge_pair", boundary)
    q = 1 << r
    ring = boundary == "ring"
    input_bits = 0 if ring else 2
    input_alphabet = 1 if ring else 4
    effective_output_bits = 1 if w == 1 else 2
    return {
        "width": w,
        "horizon_T": T,
        "boundary": boundary,
        "linear_part_class": linear_part_class(a, b, c),
        "alpha_integer": alpha(a, c),
        "quotient_state_bits": r,
        "quotient_state_count": q,
        "input_ports_bits_per_step": input_bits,
        "input_alphabet_size": input_alphabet,
        "output_ports_bits_per_step": 2,
        "effective_output_bits": effective_output_bits,
        "interface_port_bits_per_step": input_bits + 2,
        "clock_bits": 0,
        "transition_table_entries": q * input_alphabet,
        "output_table_entries": q,
        "transition_table_bits_declared": q * input_alphabet * max(1, r),
        "output_table_bits_declared": q * effective_output_bits,
        "encoder_cost_declared": "not_charged_in_static_quotient; separate_if_stored",
    }


def compose_minimize_exact(
    a: int, b: int, c: int, w1: int, w2: int, T: int
) -> Dict[str, object]:
    """Exact global quotient rank vs product of locally minimized subblocks."""
    r1 = observability_rank(a, b, c, w1, T)
    r2 = observability_rank(a, b, c, w2, T)
    r_global = observability_rank(a, b, c, w1 + w2, T)
    pair_bits = r1 + r2
    return {
        "w1": w1,
        "w2": w2,
        "w": w1 + w2,
        "T": T,
        "local_ranks": [r1, r2],
        "local_product_state_bits": pair_bits,
        "global_minimized_state_bits": r_global,
        "compression_bits": pair_bits - r_global,
        "strict_compression": bool(r_global < pair_bits),
    }


def dyadic_compose_table(
    a: int, b: int, c: int, T: int, k_max: int = 7
) -> List[Dict[str, object]]:
    """Exact iterated dyadic compose->minimize table for k = 1..k_max."""
    rows: List[Dict[str, object]] = []
    for k in range(1, k_max + 1):
        w = 1 << k
        half = w >> 1
        r_half = observability_rank(a, b, c, half, T)
        r_global = observability_rank(a, b, c, w, T)
        pair_bits = 2 * r_half
        rows.append(
            {
                "k": k,
                "w": w,
                "T": T,
                "half_width": half,
                "half_rank": r_half,
                "local_product_state_bits": pair_bits,
                "global_minimized_state_bits": r_global,
                "compression_bits": pair_bits - r_global,
                "strict_compression": bool(r_global < pair_bits),
                "naive_unit_product_bits": w * observability_rank(a, b, c, 1, T),
                "global_states": 1 << r_global,
            }
        )
    return rows


def regime_schedules() -> Dict[str, Callable[[int], int]]:
    """Declared horizon schedules indexed by dyadic scale k, w_k = 2^k."""
    return {
        "constant_T1": lambda k: 1,
        "log_Tk": lambda k: k,
        "linear_Tw": lambda k: 1 << k,
    }


def regime_table(
    a: int, b: int, c: int, k_max: int = 7
) -> Dict[str, List[Dict[str, object]]]:
    """Exact dyadic rank/cost series for all three declared horizon schedules."""
    out: Dict[str, List[Dict[str, object]]] = {}
    for name, schedule in regime_schedules().items():
        rows: List[Dict[str, object]] = []
        for k in range(0, k_max + 1):
            w = 1 << k
            T = int(schedule(k))
            r_exact = observability_rank(a, b, c, w, T)
            r_formula = formula_rank(a, b, c, w, T)
            q = 1 << r_exact
            rows.append(
                {
                    "k": k,
                    "w": w,
                    "T": T,
                    "rank_exact": r_exact,
                    "rank_formula": r_formula,
                    "state_bits": r_exact,
                    "state_count": q,
                    "transition_table_entries": 4 * q,
                    "transition_table_bits_declared": 4 * q * max(1, r_exact),
                    "interface_port_bits_per_step": 4,
                    "clock_bits": 0,
                    "normalized_state_bits_per_cell": r_exact / w,
                }
            )
        out[name] = rows
    return out


def regime_classification() -> Dict[str, Dict[str, Dict[str, str]]]:
    """H1-H4 classification per linear-part class and horizon schedule.

    Cost units are kept separate: ``state_bits``, ``state_count`` and
    ``table_entries`` each carry their own H-label.  The labels are derived
    from the proved rank theorem; the tables in ``regime_table`` are exact
    finite support.
    """
    return {
        "independent_cells": {
            "constant_T1": {
                "state_bits": "H1: min(w,2) -> 2 constant for w>=2",
                "state_count": "H1: 2^r = 4 constant for w>=2",
                "table_entries": "H1: 4*2^r = 16 constant for w>=2",
            },
            "log_Tk": {
                "state_bits": "H1: min(w,2) -> 2 constant; T cannot increase rank (alpha=0)",
                "state_count": "H1: 4 constant",
                "table_entries": "H1: 16 constant",
            },
            "linear_Tw": {
                "state_bits": "H1: min(w,2) -> 2 constant; T cannot increase rank (alpha=0)",
                "state_count": "H1: 4 constant",
                "table_entries": "H1: 16 constant",
            },
        },
        "one_sided": {
            "constant_T1": {
                "state_bits": "H1: min(w,3) -> 3 constant for w>=3",
                "state_count": "H1: 2^r = 8 constant for w>=3",
                "table_entries": "H1: 4*2^r = 32 constant for w>=3",
            },
            "log_Tk": {
                "state_bits": "H2: r=min(2^k,k+2)=k+2=Theta(log w) for k>=2",
                "state_count": "H2 in bits: q=2^(k+2)=4w (polynomial in w, not constant)",
                "table_entries": "H2 in bits: 4q=16w (polynomial in w)",
            },
            "linear_Tw": {
                "state_bits": "H3: r=min(2^k,2^k+2)=2^k=w (proportional to boundary width)",
                "state_count": "H4: q=2^w (exponential / full-state; not exponential in state bits)",
                "table_entries": "H4: 4*2^w (exponential in w)",
            },
        },
        "two_sided": {
            "constant_T1": {
                "state_bits": "H1: min(w,4) -> 4 constant for w>=4",
                "state_count": "H1: 2^r = 16 constant for w>=4",
                "table_entries": "H1: 4*2^r = 64 constant for w>=4",
            },
            "log_Tk": {
                "state_bits": "H2: r=min(2^k,2k+2)=2k+2=Theta(log w) for k>=3",
                "state_count": "H2 in bits: q=2^(2k+2)=4w^2 (polynomial in w, not constant)",
                "table_entries": "H2 in bits: 4q=16w^2 (polynomial in w)",
            },
            "linear_Tw": {
                "state_bits": "H3: r=min(2^k,2*2^k+2)=2^k=w (proportional to boundary width)",
                "state_count": "H4: q=2^w (exponential / full-state; not exponential in state bits)",
                "table_entries": "H4: 4*2^w (exponential in w)",
            },
        },
    }


def h5_candidate() -> Dict[str, object]:
    """H5 note: exact rank profile vs effective-dynamics overclaim boundary."""
    return {
        "proved_rank_profile": (
            "r(w,T)/w = min(1, (alpha*T+2)/w) -> min(1, alpha*rho) for w->infinity, "
            "T=rho*w, with alpha=a+c in {0,1,2}"
        ),
        "label": "rank profile proved corollary; full effective-dynamics recurrence conjectural",
        "three_alpha_classes": {
            "0": "independent_cells: r=min(w,2); normalized profile -> 0",
            "1": "one_sided: r=min(w,T+2); normalized profile -> min(1, rho)",
            "2": "two_sided: r=min(w,2T+2); normalized profile -> min(1, 2*rho)",
        },
        "not_claimed": (
            "no claim that the quotient Mealy transition/output table is isomorphic across "
            "scales: its entries depend on b,e and boundary encoding; only the quotient "
            "state-count law and alpha class recur."
        ),
    }


def _scan_alternative(
    rank_fn: Callable[[int, int, int, int, int], int],
    rules: Sequence[Tuple[int, Tuple[int, int, int], int]],
    w_values: Sequence[int],
    T_values: Sequence[int],
) -> Dict[str, object]:
    checks = 0
    mismatch_count = 0
    mismatches: List[Dict[str, object]] = []
    mismatch_rules = set()
    for rule, (a, b, c), e in rules:
        for w in w_values:
            for T in T_values:
                got = rank_fn(a, b, c, w, T)
                exp = formula_rank(a, b, c, w, T)
                checks += 1
                if got != exp:
                    mismatch_count += 1
                    mismatch_rules.add(rule)
                    if len(mismatches) < 6:
                        mismatches.append(
                            {
                                "rule": rule,
                                "a": a,
                                "b": b,
                                "c": c,
                                "e": e,
                                "w": w,
                                "T": T,
                                "exact_rank": got,
                                "formula_rank": exp,
                            }
                        )
    return {
        "checks": checks,
        "mismatch_count": mismatch_count,
        "mismatch_rules": sorted(mismatch_rules),
        "first_mismatches": mismatches,
    }


def alternative_rank_witness(
    rule: int,
    w: int,
    T: int,
    output_mode: str = "current_edge_pair",
    boundary: str = "open",
) -> Dict[str, object]:
    parts = affine_parts(rule)
    if parts is None:
        raise ValueError(f"rule {rule} is not affine")
    (a, b, c), e = parts
    got = observability_rank(a, b, c, w, T, output_mode, boundary)
    exp = formula_rank(a, b, c, w, T)
    return {
        "rule": rule,
        "a": a,
        "b": b,
        "c": c,
        "e": e,
        "linear_part_class": linear_part_class(a, b, c),
        "output_mode": output_mode,
        "boundary": boundary,
        "w": w,
        "T": T,
        "exact_rank": got,
        "declared_formula_rank": exp,
        "differs": bool(got != exp),
    }


def initial_state_witness() -> Dict[str, object]:
    """Exact witness that all-rows vs fixed-background initial set changes q."""
    rule = 204  # a=0, b=1, c=0, e=0
    parts = affine_parts(rule)
    assert parts is not None
    (a, b, c), e = parts
    w, T = 4, 0
    r = formula_rank(a, b, c, w, T)
    reachable = reachable_states_from(a, b, c, e, w, initial_state=0)
    return {
        "rule": rule,
        "a": a,
        "b": b,
        "c": c,
        "e": e,
        "w": w,
        "T": T,
        "all_rows_quotient_state_bits": r,
        "all_rows_quotient_state_count": 1 << r,
        "fixed_background_initial_state": 0,
        "reachable_state_count": len(reachable),
        "fixed_background_behavior_count": len(reachable),
        "differs": bool(len(reachable) != (1 << r)),
    }


def run_all() -> Dict[str, object]:
    rules = affine_rules()
    by_rule = {rule: (a, b, c, e) for rule, (a, b, c), e in rules}

    # 1. Exact rank vs closed-form theorem, all 16 affine rules.
    rank_checks = 0
    rank_failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in rules:
        for w in range(1, 11):
            for T in range(0, 9):
                got = observability_rank(a, b, c, w, T)
                exp = formula_rank(a, b, c, w, T)
                rank_checks += 1
                if got != exp:
                    rank_failures.append(
                        {"rule": rule, "w": w, "T": T, "got": got, "exp": exp}
                    )

    # 2. Explicit Mealy partition refinement checks.
    mealy_checks = 0
    mealy_failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in rules:
        for w in range(1, 7):
            for T in range(0, 5):
                got = mealy_class_count(a, b, c, e, w, T)
                exp = 1 << formula_rank(a, b, c, w, T)
                mealy_checks += 1
                if got != exp:
                    mealy_failures.append(
                        {"rule": rule, "w": w, "T": T, "got": got, "exp": exp}
                    )
    mealy_infinite_checks = 0
    mealy_infinite_failures: List[Dict[str, object]] = []
    for rule, (a, b, c), e in rules:
        for w in range(1, 7):
            got = mealy_class_count(a, b, c, e, w, None)
            exp = 1 << formula_rank_infinite(a, b, c, w)
            mealy_infinite_checks += 1
            if got != exp:
                mealy_infinite_failures.append(
                    {"rule": rule, "w": w, "got": got, "exp": exp}
                )

    # 3. Sensitivity to output conventions and boundary models.
    w_scan = list(range(1, 7))
    T_scan = list(range(0, 5))
    sensitivity: Dict[str, object] = {
        "output_conventions": {
            "next_edge_pair": _scan_alternative(
                lambda a, b, c, w, T: observability_rank(
                    a, b, c, w, T, "next_edge_pair", "open"
                ),
                rules, w_scan, T_scan,
            ),
            "left_edge_only": _scan_alternative(
                lambda a, b, c, w, T: observability_rank(
                    a, b, c, w, T, "left_edge", "open"
                ),
                rules, w_scan, T_scan,
            ),
            "full_state": _scan_alternative(
                lambda a, b, c, w, T: observability_rank(
                    a, b, c, w, T, "full_state", "open"
                ),
                rules, w_scan, T_scan,
            ),
        },
        "boundary_models": {
            "open_zero_absorbing": {
                "note": "fixed-zero exterior, no input stream; difference operator equals open A, so rank formulas are unchanged (proved by cancellation lemma)",
                **_scan_alternative(
                    observability_rank_open_zero_absorbing,
                    rules, w_scan, T_scan,
                ),
            },
            "ring_periodic": {
                "note": "periodic wrap; scanned w=1..16, T=0..10; exact ranks matched the declared formula on all checks, but this is bounded numerical support, not a general proof; interface input alphabet is 0 bits/step and wrap wiring cost is not charged",
                **_scan_alternative(
                    observability_rank_ring, rules, list(range(1, 17)),
                    list(range(0, 11)),
                ),
            },
            "reflecting": {
                "note": "ghost cells identified with boundary cells; scanned w=1..8, T=0..6; no mismatch found (bounded support only)",
                **_scan_alternative(
                    observability_rank_reflecting, rules,
                    list(range(1, 9)), list(range(0, 7)),
                ),
            },
            "clamped_dirichlet": {
                "note": "open update then boundary cells pinned to zero; boundary rows become zero, reducing observability",
                **_scan_alternative(
                    observability_rank_clamped_dirichlet, rules,
                    w_scan, T_scan,
                ),
            },
        },
        "exact_witnesses": {
            "next_edge_pair_rule90_w3_T0": alternative_rank_witness(
                90, 3, 0, "next_edge_pair", "open"
            ),
            "next_edge_pair_rule0_w2_T0": alternative_rank_witness(
                0, 2, 0, "next_edge_pair", "open"
            ),
            "left_edge_only_rule102_w2_T0": alternative_rank_witness(
                102, 2, 0, "left_edge", "open"
            ),
            "full_state_rule90_w4_T0": alternative_rank_witness(
                90, 4, 0, "full_state", "open"
            ),
            "clamped_dirichlet_rule90_w4_T1": alternative_rank_witness(
                90, 4, 1, "current_edge_pair", "clamped_dirichlet"
            ),
            "ring_current_rule90_w6_T2": alternative_rank_witness(
                90, 6, 2, "current_edge_pair", "ring"
            ),
            "reflecting_current_rule102_w4_T2": alternative_rank_witness(
                102, 4, 2, "current_edge_pair", "reflecting"
            ),
            "initial_state_background_rule204_w4_T0": initial_state_witness(),
        },
    }

    # 4. Iterated spatial compose->minimize and submultiplicativity.
    submult_checks = 0
    submult_failures: List[Dict[str, object]] = []
    w_values = (1, 2, 3, 4, 6, 8)
    T_values = (0, 1, 2, 4, 8)
    for rule, (a, b, c), e in rules:
        for w1 in w_values:
            for w2 in w_values:
                for T in T_values:
                    r1 = observability_rank(a, b, c, w1, T)
                    r2 = observability_rank(a, b, c, w2, T)
                    rg = observability_rank(a, b, c, w1 + w2, T)
                    submult_checks += 1
                    if rg > r1 + r2:
                        submult_failures.append(
                            {"rule": rule, "w1": w1, "w2": w2, "T": T,
                             "rg": rg, "r1_plus_r2": r1 + r2}
                        )
    dyadic_tables: Dict[str, object] = {}
    reps = {"independent_cells": 204, "one_sided": 102, "two_sided": 90}
    for cls, rule in reps.items():
        a, b, c, e = by_rule[rule]
        dyadic_tables[cls] = {
            "rule": rule,
            "a": a, "b": b, "c": c, "e": e,
            "T0": dyadic_compose_table(a, b, c, 0, k_max=6),
            "T1": dyadic_compose_table(a, b, c, 1, k_max=6),
            "T2": dyadic_compose_table(a, b, c, 2, k_max=6),
        }
    strict_witnesses = {
        "independent_cells_rule204_T1_w4_split2_2": compose_minimize_exact(
            0, 1, 0, 2, 2, 1
        ),
        "one_sided_rule102_T2_w8_split4_4": compose_minimize_exact(
            0, 1, 1, 4, 4, 2
        ),
        "two_sided_rule90_T1_w8_split4_4": compose_minimize_exact(
            1, 0, 1, 4, 4, 1
        ),
    }
    equality_witnesses = {
        "independent_cells_rule204_T0_w2_split1_1": compose_minimize_exact(
            0, 1, 0, 1, 1, 0
        ),
        "one_sided_rule102_T0_w2_split1_1": compose_minimize_exact(
            0, 1, 1, 1, 1, 0
        ),
        "two_sided_rule90_T1_w4_split2_2": compose_minimize_exact(
            1, 0, 1, 2, 2, 1
        ),
    }

    # 5. Regimes H1-H4 and H5 note.
    regime_tables: Dict[str, object] = {}
    classifications = regime_classification()
    for cls, rule in reps.items():
        a, b, c, e = by_rule[rule]
        regime_tables[cls] = {
            "rule": rule,
            "alpha_integer": alpha(a, c),
            "schedules": regime_table(a, b, c, k_max=7),
            "classification": classifications[cls],
        }

    # 6. Declared separate cost examples.
    cost_examples = []
    for cls, rule in reps.items():
        a, b, c, e = by_rule[rule]
        for w, T in ((2, 0), (4, 1), (8, 2)):
            cost_examples.append(cost_vector(a, b, c, w, T, "open"))
    ring_cost_example = cost_vector(*by_rule[90][:3], 4, 1, "ring")

    counts_by_mode = {
        "next_edge_pair": sensitivity["output_conventions"]["next_edge_pair"]["mismatch_count"],
        "left_edge_only": sensitivity["output_conventions"]["left_edge_only"]["mismatch_count"],
        "full_state": sensitivity["output_conventions"]["full_state"]["mismatch_count"],
        "open_zero_absorbing": sensitivity["boundary_models"]["open_zero_absorbing"]["mismatch_count"],
        "ring_periodic": sensitivity["boundary_models"]["ring_periodic"]["mismatch_count"],
        "reflecting": sensitivity["boundary_models"]["reflecting"]["mismatch_count"],
        "clamped_dirichlet": sensitivity["boundary_models"]["clamped_dirichlet"]["mismatch_count"],
    }
    checks_by_mode = {
        "next_edge_pair": sensitivity["output_conventions"]["next_edge_pair"]["checks"],
        "left_edge_only": sensitivity["output_conventions"]["left_edge_only"]["checks"],
        "full_state": sensitivity["output_conventions"]["full_state"]["checks"],
        "open_zero_absorbing": sensitivity["boundary_models"]["open_zero_absorbing"]["checks"],
        "ring_periodic": sensitivity["boundary_models"]["ring_periodic"]["checks"],
        "reflecting": sensitivity["boundary_models"]["reflecting"]["checks"],
        "clamped_dirichlet": sensitivity["boundary_models"]["clamped_dirichlet"]["checks"],
    }

    class_counts = {
        "independent_cells": sum(
            1 for _, (a, b, c), _ in rules if linear_part_class(a, b, c) == "independent_cells"
        ),
        "one_sided": sum(
            1 for _, (a, b, c), _ in rules if linear_part_class(a, b, c) == "one_sided"
        ),
        "two_sided": sum(
            1 for _, (a, b, c), _ in rules if linear_part_class(a, b, c) == "two_sided"
        ),
    }

    return {
        "lane": "round9_renorm_additive",
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "field": "GF(2)",
            "initial_state_set": "all rows GF(2)^w",
            "input_words": "all finite words of length T over GF(2)^2",
            "output_convention": "current_edge_pair y_t=(x_{t,0}, x_{t,w-1}); both ports coincide for w=1",
            "boundary_model": "open port: ghost cells x_{t,-1}=u_L, x_{t,w}=u_R",
            "horizon": "observations y_0,...,y_T",
            "arithmetic": "exact GF(2) / integer; no floating point",
            "theorem": "r(w,T) = min(w, (a+c)*T + 2), with integer alpha=a+c in {0,1,2}",
            "theorem_by_class": {
                "independent_cells": "a=c=0: r(w,T)=min(w,2) for w>=2, and r(1,T)=1",
                "one_sided": "exactly one of a,c=1: r(w,T)=min(w,T+2) for w>=2, and r(1,T)=1",
                "two_sided": "a=c=1: r(w,T)=min(w,2T+2) for w>=2, and r(1,T)=1",
                "affine_constant_effect": "e cancels in state differences; quotient cardinality is independent of e and of b",
            },
        },
        "affine_rules": [
            {
                "rule": rule,
                "a": a, "b": b, "c": c, "e": e,
                "linear_part_class": linear_part_class(a, b, c),
                "alpha_integer": alpha(a, c),
            }
            for rule, (a, b, c), e in rules
        ],
        "class_counts": class_counts,
        "theorem_checks": {
            "description": "exact GF(2) observability rank vs closed-form theorem",
            "range": {"w": [1, 10], "T": [0, 8], "all_affine_rules": True},
            "checks": rank_checks,
            "failure_count": len(rank_failures),
            "failures": rank_failures,
        },
        "mealy_checks": {
            "description": "explicit partition refinement of finite Mealy transducer",
            "range": {"w": [1, 6], "T": [0, 4], "all_affine_rules": True},
            "checks": mealy_checks,
            "failure_count": len(mealy_failures),
            "failures": mealy_failures,
            "infinite_horizon_checks": mealy_infinite_checks,
            "infinite_horizon_failure_count": len(mealy_infinite_failures),
            "infinite_horizon_failures": mealy_infinite_failures,
        },
        "sensitivity": sensitivity,
        "renormalization": {
            "submultiplicativity": {
                "statement": "r(w1+w2,T) <= r(w1,T)+r(w2,T)",
                "checks": submult_checks,
                "failure_count": len(submult_failures),
                "failures": submult_failures,
            },
            "dyadic_tables": dyadic_tables,
            "strict_compression_witnesses": strict_witnesses,
            "equality_witnesses": equality_witnesses,
        },
        "regimes": {
            "declared_schedules": {
                "constant_T1": "T_k = 1 for all k (constant)",
                "log_Tk": "T_k = k = Theta(log w_k) with w_k = 2^k",
                "linear_Tw": "T_k = w_k = 2^k = Theta(w_k)",
            },
            "class_tables": regime_tables,
            "cost_units_note": "state_bits, state_count, transition_table_entries and transition_table_bits_declared are separate; interface_port_bits_per_step=4 and clock_bits=0 are reported separately",
            "h5_candidate": h5_candidate(),
        },
        "cost_examples": cost_examples,
        "ring_cost_example": ring_cost_example,
        "summary": {
            "affine_rules_count": len(rules),
            "class_counts": class_counts,
            "theorem_rank_checks": rank_checks,
            "theorem_rank_failures": len(rank_failures),
            "mealy_checks": mealy_checks,
            "mealy_failures": len(mealy_failures),
            "mealy_infinite_checks": mealy_infinite_checks,
            "mealy_infinite_failures": len(mealy_infinite_failures),
            "sensitivity_checks_by_mode": checks_by_mode,
            "sensitivity_mismatches_by_mode": counts_by_mode,
            "submultiplicativity_checks": submult_checks,
            "submultiplicativity_failures": len(submult_failures),
            "strict_compression_witness_count": sum(
                1 for x in strict_witnesses.values() if x["strict_compression"]
            ),
        },
    }


if __name__ == "__main__":
    import json

    print(json.dumps(run_all(), indent=2, sort_keys=True))
