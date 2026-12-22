"""Exact GF(2) linear-systems contextual bridge.

Conventions
-----------
State x in GF(2)^n is a column vector represented as an int (bit i = coordinate
i).  The transition matrix A is given by row masks: (A x)_i = parity(row_i & x).
Control columns B are a list of n-bit state vectors, one per scalar input bit:
B u = XOR of b_j for set bits u_j.  Sensor rows C are a list of n-bit row masks:
y = C x has bit i equal to parity(C_i & x).

Model:
    x_{t+1} = A x_t + B u_t,   u_t in U (allowed input subspace),
    y_t     = C x_t,           t = 0..T,
    x_0     in x0_offset + X0  (X0 a subspace of F_2^n).

Observation context W is represented here by:
    * w_rows: independent row masks of a quotient map applied to y_t, and
    * observed_times: subset of {0,...,T} whose outputs are reported.

All computations are exact GF(2) linear algebra; no floating point is used.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.observability.gf2 import (
    mat_pow,
    mat_vec,
    parity,
    rank,
    rowspace_basis,
    xor_selected,
)


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def identity_rows(n: int) -> List[int]:
    return [1 << i for i in range(n)]


def input_state_effect(b_cols: Sequence[int], u: int) -> int:
    """State vector B u for an input vector u in F_2^p."""
    v = 0
    for j, b in enumerate(b_cols):
        if (u >> j) & 1:
            v ^= b
    return v


def control_image_columns(b_cols: Sequence[int], u_basis: Sequence[int]) -> List[int]:
    """Images B u for a basis u of an allowed input subspace U."""
    return [input_state_effect(b_cols, u) for u in u_basis]


def span_vectors(basis: Sequence[int]) -> List[int]:
    """All vectors in the span of an independent basis, sorted."""
    vectors = [0]
    for b in basis:
        vectors += [v ^ b for v in vectors]
    return sorted(vectors)


def observed_state_rows(
    c_rows: Sequence[int], w_rows: Sequence[int]
) -> List[int]:
    """Rows of the per-time observation map W C acting on the state."""
    return [xor_selected(c_rows, w) for w in w_rows]


def future_observability_rows(
    a_rows: Sequence[int],
    c_rows: Sequence[int],
    w_rows: Sequence[int],
    start_time: int,
    horizon: int,
    observed_times: Sequence[int],
) -> List[int]:
    """Rows on the state at `start_time` for observed outputs t >= start_time."""
    base = observed_state_rows(c_rows, w_rows)
    observed = set(observed_times)
    rows: List[int] = []
    current = list(base)
    for k in range(horizon + 1):
        if start_time + k in observed:
            rows.extend(current)
        current = [xor_selected(a_rows, v) for v in current]
    return rows


def reachable_difference_basis(
    a_rows: Sequence[int],
    b_eff_cols: Sequence[int],
    x0_basis: Sequence[int],
    t: int,
) -> List[int]:
    """Basis of R_t = A^t X0 + span{A^{t-1-j} B u : 0<=j<t, u in U}."""
    gens: List[int] = []
    a_to_t = mat_pow(list(a_rows), t)
    for x in x0_basis:
        gens.append(mat_vec(a_to_t, x))
    for j in range(t):
        a_to_t_minus_1_minus_j = mat_pow(list(a_rows), t - 1 - j)
        for b in b_eff_cols:
            gens.append(mat_vec(a_to_t_minus_1_minus_j, b))
    return rowspace_basis(gens)


def restrict_rows_to_subspace(
    rows: Sequence[int], basis: Sequence[int]
) -> List[int]:
    """Represent linear functionals on state space in coordinates of `basis`.

    Row i becomes the bitmask over basis coordinates j with entry
    parity(rows[i] & basis[j]).  The rank of the result is the rank of the
    original functionals restricted to span(basis).
    """
    out: List[int] = []
    for row in rows:
        mask = 0
        for j, v in enumerate(basis):
            if parity(row & v):
                mask |= 1 << j
        out.append(mask)
    return out


def _normalize_inputs(
    n: int,
    b_cols: Sequence[int],
    x0_basis: Optional[Sequence[int]],
    u_basis: Optional[Sequence[int]],
    c_rows: Sequence[int],
    w_rows: Optional[Sequence[int]],
    observed_times: Optional[Sequence[int]],
    T: int,
):
    if T < 0:
        raise ValueError("horizon T must be nonnegative")
    if x0_basis is None:
        x0_basis = identity_rows(n)
    else:
        x0_basis = rowspace_basis(list(x0_basis))
    p = len(b_cols)
    if u_basis is None:
        u_basis = identity_rows(p)
    else:
        u_basis = rowspace_basis(list(u_basis))
    if w_rows is None:
        w_rows = identity_rows(len(c_rows))
    else:
        w_rows = rowspace_basis(list(w_rows))
    if observed_times is None:
        observed_times = tuple(range(T + 1))
    else:
        observed_times = tuple(sorted(set(int(t) for t in observed_times)))
    return x0_basis, u_basis, w_rows, observed_times


# ---------------------------------------------------------------------------
# Contextual observability rank profile
# ---------------------------------------------------------------------------

def contextual_rank_profile(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    x0_basis: Optional[Sequence[int]] = None,
    u_basis: Optional[Sequence[int]] = None,
    w_rows: Optional[Sequence[int]] = None,
    observed_times: Optional[Sequence[int]] = None,
    x0_offset: int = 0,
) -> dict:
    """Layer-wise contextual quotient ranks for a finite-horizon linear system.

    At layer t the residual function of a state x is the map from allowed
    future inputs to observed outputs at times t..T.  For a linear system the
    input contribution cancels between two states, so x ~ x' iff
        W_{>=t} H_{T-t} (x - x') = 0.
    Restricted to the reachable difference subspace R_t, the number of classes
    is 2^{r_t} with
        r_t = rank(W_{>=t} H_{T-t} |_{R_t}).
    The affine offset x0_offset changes constant outputs but not these
    difference ranks; it is accepted so callers can share arguments with the
    finite-machine builder.
    """
    a_rows = list(a_rows)
    c_rows = list(c_rows)
    x0_basis, u_basis, w_rows, observed_times = _normalize_inputs(
        len(a_rows), b_cols, x0_basis, u_basis, c_rows, w_rows, observed_times, T
    )
    b_eff_cols = control_image_columns(b_cols, u_basis)
    layers = []
    for t in range(T + 1):
        r_basis = reachable_difference_basis(a_rows, b_eff_cols, x0_basis, t)
        rows = future_observability_rows(
            a_rows, c_rows, w_rows, t, T - t, observed_times
        )
        restricted = restrict_rows_to_subspace(rows, r_basis)
        r_t = rank(restricted)
        layers.append(
            {
                "t": t,
                "reachable_difference_dim": len(r_basis),
                "reachable_basis": r_basis,
                "future_observability_rows": rows,
                "restricted_rows": restricted,
                "contextual_rank": r_t,
                "class_count": 1 << r_t,
                "reachable_state_count": 1 << len(r_basis),
            }
        )
    persistent_bits = max(layer["contextual_rank"] for layer in layers)
    return {
        "T": T,
        "n": len(a_rows),
        "x0_basis": x0_basis,
        "u_basis": u_basis,
        "w_rows": w_rows,
        "observed_times": observed_times,
        "effective_control_columns": b_eff_cols,
        "layers": layers,
        "persistent_bits": persistent_bits,
        "max_class_count": 1 << persistent_bits,
    }


# ---------------------------------------------------------------------------
# Contextual Hankel operator at a cut
# ---------------------------------------------------------------------------

def contextual_hankel_matrix(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    t_cut: int,
    x0_basis: Optional[Sequence[int]] = None,
    u_basis: Optional[Sequence[int]] = None,
    w_rows: Optional[Sequence[int]] = None,
    observed_times: Optional[Sequence[int]] = None,
) -> dict:
    """Matrix of the contextual Hankel operator at the cut before layer t_cut.

    Columns are the state at layer t_cut produced by a basis of initial states
    and allowed past inputs; rows are the observed future-output functionals
    on that state.  Its rank is exactly the contextual rank r_{t_cut}.
    With zero initial state and scalar/free inputs, entry (r,s) is
    W C A^{r+s} B for future offset r and past delay s.
    """
    a_rows = list(a_rows)
    c_rows = list(c_rows)
    if not (0 <= t_cut <= T):
        raise ValueError("t_cut must lie in 0..T")
    x0_basis, u_basis, w_rows, observed_times = _normalize_inputs(
        len(a_rows), b_cols, x0_basis, u_basis, c_rows, w_rows, observed_times, T
    )
    b_eff_cols = control_image_columns(b_cols, u_basis)
    columns: List[int] = []
    a_to_t = mat_pow(a_rows, t_cut)
    for x in x0_basis:
        columns.append(mat_vec(a_to_t, x))
    for j in range(t_cut):
        a_to_t_minus_1_minus_j = mat_pow(a_rows, t_cut - 1 - j)
        for b in b_eff_cols:
            columns.append(mat_vec(a_to_t_minus_1_minus_j, b))
    rows = future_observability_rows(
        a_rows, c_rows, w_rows, t_cut, T - t_cut, observed_times
    )
    entry_rows: List[int] = []
    for row in rows:
        mask = 0
        for j, col in enumerate(columns):
            if parity(row & col):
                mask |= 1 << j
        entry_rows.append(mask)
    h_rank = rank(entry_rows)
    return {
        "t_cut": t_cut,
        "columns": columns,
        "row_functionals": rows,
        "entry_rows": entry_rows,
        "rank": h_rank,
    }


def classical_hankel_matrix(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    t_cut: int,
    u_basis: Optional[Sequence[int]] = None,
    w_rows: Optional[Sequence[int]] = None,
    observed_times: Optional[Sequence[int]] = None,
) -> dict:
    """Explicit block Hankel matrix for zero initial state and time-invariant U.

    Rows are future observed outputs at times t_cut + r (r = 0..T-t_cut), with
    per-time output rows W C A^r; columns are past input coordinates
    (time j = t_cut-1-s, s = 0..t_cut-1) restricted to u_basis.  Entries are
    W C A^{r+s} B evaluated on the input basis.  Returns the integer entry
    matrix and its GF(2) rank.
    """
    a_rows = list(a_rows)
    c_rows = list(c_rows)
    if not (0 <= t_cut <= T):
        raise ValueError("t_cut must lie in 0..T")
    _, u_basis, w_rows, observed_times = _normalize_inputs(
        len(a_rows), b_cols, [], u_basis, c_rows, w_rows, observed_times, T
    )
    observed = set(observed_times)
    row_blocks: List[List[int]] = []
    for r in range(T - t_cut + 1):
        if t_cut + r not in observed:
            continue
        # Rows W C A^r.
        orbit = observed_state_rows(c_rows, w_rows)
        for _ in range(r):
            orbit = [xor_selected(a_rows, v) for v in orbit]
        row_blocks.append(orbit)
    matrix: List[List[int]] = []
    for row_block in row_blocks:
        for row in row_block:
            matrix_row: List[int] = []
            for s in range(t_cut):
                # Input at time j = t_cut-1-s contributes A^{s} B u to x_{t_cut}.
                b_eff = control_image_columns(b_cols, u_basis)
                a_to_s = mat_pow(a_rows, s)
                for b in b_eff:
                    col_state = mat_vec(a_to_s, b)
                    matrix_row.append(parity(row & col_state))
            matrix.append(matrix_row)
    gf2_rows = []
    for matrix_row in matrix:
        mask = 0
        for j, val in enumerate(matrix_row):
            if val:
                mask |= 1 << j
        gf2_rows.append(mask)
    return {
        "t_cut": t_cut,
        "matrix": matrix,
        "gf2_row_masks": gf2_rows,
        "rank": rank(gf2_rows),
    }


# ---------------------------------------------------------------------------
# Finite-state contextual quotient: exact backward signatures
# ---------------------------------------------------------------------------

def build_linear_machine(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    x0_basis: Optional[Sequence[int]] = None,
    u_basis: Optional[Sequence[int]] = None,
    w_rows: Optional[Sequence[int]] = None,
    observed_times: Optional[Sequence[int]] = None,
    x0_offset: int = 0,
) -> dict:
    """Exact finite Moore machine of a linear system over its reachable layers.

    State at layer t is x_t; output observed at layer t is the W C x_t code
    (omitted if t is not in observed_times); reading input symbol u in U
    performs x_{t+1} = A x_t + B u.  Input alphabet is the finite set of
    vectors in U (one symbol per vector, not a bit generator).
    """
    a_rows = list(a_rows)
    c_rows = list(c_rows)
    n = len(a_rows)
    x0_basis, u_basis, w_rows, observed_times = _normalize_inputs(
        n, b_cols, x0_basis, u_basis, c_rows, w_rows, observed_times, T
    )
    b_eff_cols = control_image_columns(b_cols, u_basis)
    input_vectors = span_vectors(u_basis)
    obs_rows = observed_state_rows(c_rows, w_rows)
    observed = set(observed_times)

    layer_states: List[List[int]] = []
    for t in range(T + 1):
        r_basis = reachable_difference_basis(a_rows, b_eff_cols, x0_basis, t)
        offset = mat_vec(mat_pow(a_rows, t), x0_offset)
        layer_states.append(sorted({offset ^ v for v in span_vectors(r_basis)}))

    transitions: List[Dict[int, Dict[int, int]]] = []
    for t in range(T):
        next_set = set(layer_states[t + 1])
        transitions_t: Dict[int, Dict[int, int]] = {}
        for x in layer_states[t]:
            row: Dict[int, int] = {}
            for u in input_vectors:
                xn = mat_vec(a_rows, x) ^ input_state_effect(b_cols, u)
                if xn not in next_set:
                    raise AssertionError("transition left reachable layer set")
                row[u] = xn
            transitions_t[x] = row
        transitions.append(transitions_t)

    outputs: List[Dict[int, Optional[int]]] = []
    for t in range(T + 1):
        out_t: Dict[int, Optional[int]] = {}
        for x in layer_states[t]:
            if t in observed:
                code = 0
                for i, row in enumerate(obs_rows):
                    if parity(row & x):
                        code |= 1 << i
                out_t[x] = code
            else:
                out_t[x] = None
        outputs.append(out_t)

    return {
        "T": T,
        "n": n,
        "layer_states": layer_states,
        "input_alphabet": input_vectors,
        "transitions": transitions,
        "outputs": outputs,
        "observed_layers": [t in observed for t in range(T + 1)],
        "output_dim": len(obs_rows),
    }


def backward_context_quotient(
    machine: dict,
) -> dict:
    """Exact residual quotient by backward signatures from the terminal layer.

    Signature at layer T is the observed output at T (or empty if unobserved).
    At layer t < T it is (observed output at t, tuple of successor signatures
    indexed by every allowed input symbol).  Two states are in the same class
    iff their residual output functions over all allowed continuation input
    sequences agree.
    """
    T = machine["T"]
    layer_states = machine["layer_states"]
    transitions = machine["transitions"]
    outputs = machine["outputs"]
    alphabet = machine["input_alphabet"]
    observed_layers = machine["observed_layers"]

    class_of: List[Dict[int, int]] = [{} for _ in range(T + 1)]
    classes: List[List[List[int]]] = [[] for _ in range(T + 1)]
    signature_by_layer: List[Dict[int, object]] = [{} for _ in range(T + 1)]
    signature_keys: List[List[object]] = [[] for _ in range(T + 1)]

    next_sig_by_state: Dict[int, object] = {}
    for t in range(T, -1, -1):
        groups: Dict[object, int] = {}
        sig_for_state: Dict[int, object] = {}
        for x in sorted(layer_states[t]):
            out_part = outputs[t][x] if observed_layers[t] else None
            if t == T:
                key: object = (out_part,)
            else:
                key = (
                    out_part,
                    tuple(next_sig_by_state[transitions[t][x][u]] for u in alphabet),
                )
            sig_for_state[x] = key
            if key not in groups:
                cid = len(groups)
                groups[key] = cid
                classes[t].append([])
                signature_keys[t].append(key)
            cid = groups[key]
            class_of[t][x] = cid
            classes[t][cid].append(x)
        signature_by_layer[t] = sig_for_state
        next_sig_by_state = sig_for_state

    well_defined = True
    for t in range(T):
        for cid, members in enumerate(classes[t]):
            for x in members:
                for x2 in members:
                    for u in alphabet:
                        if (
                            class_of[t + 1][transitions[t][x][u]]
                            != class_of[t + 1][transitions[t][x2][u]]
                        ):
                            well_defined = False
                            break

    class_counts = [len(cls) for cls in classes]
    max_classes = max(class_counts)
    persistent_bits = (max_classes - 1).bit_length() if max_classes > 0 else 0
    return {
        "class_of": class_of,
        "classes": classes,
        "class_counts": class_counts,
        "max_classes": max_classes,
        "persistent_bits": persistent_bits,
        "transitions_well_defined": well_defined,
        "signature_keys": signature_keys,
    }


def affine_coset_partition_check(
    layer_states: Sequence[Sequence[int]],
    class_of: Sequence[Dict[int, int]],
) -> bool:
    """Check that every layer's class partition is a partition into cosets of one subspace."""
    for states, mapping in zip(layer_states, class_of):
        by_class: Dict[int, List[int]] = {}
        for x in states:
            by_class.setdefault(mapping[x], []).append(x)
        classes = list(by_class.values())
        if not classes:
            continue
        first = classes[0]
        base = first[0]
        diff_set = {x ^ base for x in first}
        if 0 not in diff_set:
            return False
        for u in diff_set:
            for v in diff_set:
                if (u ^ v) not in diff_set:
                    return False
        for cls in classes:
            if len(cls) != len(diff_set):
                return False
            b = cls[0]
            if {x ^ b for x in cls} != diff_set:
                return False
    return True


def compare_linear_quotient_and_rank(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    x0_basis: Optional[Sequence[int]] = None,
    u_basis: Optional[Sequence[int]] = None,
    w_rows: Optional[Sequence[int]] = None,
    observed_times: Optional[Sequence[int]] = None,
    x0_offset: int = 0,
) -> dict:
    """Compute both the exact finite quotient and the linear rank profile."""
    profile = contextual_rank_profile(
        a_rows,
        b_cols,
        c_rows,
        T,
        x0_basis=x0_basis,
        u_basis=u_basis,
        w_rows=w_rows,
        observed_times=observed_times,
        x0_offset=x0_offset,
    )
    machine = build_linear_machine(
        a_rows,
        b_cols,
        c_rows,
        T,
        x0_basis=x0_basis,
        u_basis=u_basis,
        w_rows=w_rows,
        observed_times=observed_times,
        x0_offset=x0_offset,
    )
    quotient = backward_context_quotient(machine)
    expected_counts = [layer["class_count"] for layer in profile["layers"]]
    cosets_ok = affine_coset_partition_check(
        machine["layer_states"], quotient["class_of"]
    )
    counts_match = quotient["class_counts"] == expected_counts
    bits_match = quotient["persistent_bits"] == profile["persistent_bits"]
    return {
        "profile": profile,
        "machine": machine,
        "quotient": quotient,
        "expected_class_counts": expected_counts,
        "counts_match": counts_match,
        "bits_match": bits_match,
        "affine_coset_partition": cosets_ok,
        "transitions_well_defined": quotient["transitions_well_defined"],
        "all_ok": bool(
            counts_match
            and bits_match
            and cosets_ok
            and quotient["transitions_well_defined"]
        ),
    }


# ---------------------------------------------------------------------------
# Ordinary observability rank and reachability restriction
# ---------------------------------------------------------------------------

def full_observability_rows(
    a_rows: Sequence[int], c_rows: Sequence[int], horizon: int
) -> List[int]:
    """Stack C A^j for j = 0..horizon."""
    rows: List[int] = []
    current = list(c_rows)
    for _ in range(horizon + 1):
        rows.extend(current)
        current = [xor_selected(a_rows, v) for v in current]
    return rows


def ordinary_observability_rank(
    a_rows: Sequence[int], c_rows: Sequence[int]
) -> int:
    """Steady-horizon observability rank rank([C; CA; ...; CA^{n-1}])."""
    n = len(a_rows)
    return rank(full_observability_rows(a_rows, c_rows, n - 1))


def restricted_observability_rank(
    a_rows: Sequence[int],
    c_rows: Sequence[int],
    horizon: int,
    subspace_basis: Sequence[int],
) -> int:
    rows = full_observability_rows(a_rows, c_rows, horizon)
    return rank(restrict_rows_to_subspace(rows, subspace_basis))


def reachable_restriction_report(
    a_rows: Sequence[int],
    b_cols: Sequence[int],
    c_rows: Sequence[int],
    T: int,
    x0_basis: Optional[Sequence[int]] = None,
    u_basis: Optional[Sequence[int]] = None,
    w_rows: Optional[Sequence[int]] = None,
    observed_times: Optional[Sequence[int]] = None,
) -> dict:
    """Compare the full initial-state quotient with the reachable-control-only quotient.

    At layer t the full differential state space is S_t = A^t X0 + R_t^ctrl,
    while reachable-state-only restriction uses R_t^ctrl (zero initial state).
    The restriction preserves the contextual quotient at layer t iff
        dim W_{>=t} H_{T-t} S_t == dim W_{>=t} H_{T-t} R_t^ctrl,
    i.e. the initial-state image is contained in the control-reachable image.
    """
    a_rows = list(a_rows)
    c_rows = list(c_rows)
    x0_norm, u_norm, w_norm, obs_times = _normalize_inputs(
        len(a_rows), b_cols, x0_basis, u_basis, c_rows, w_rows, observed_times, T
    )
    b_eff = control_image_columns(b_cols, u_norm)
    layers = []
    for t in range(T + 1):
        r_ctrl = reachable_difference_basis(a_rows, b_eff, [], t)
        a_to_t = mat_pow(a_rows, t)
        a_x0 = [mat_vec(a_to_t, x) for x in x0_norm]
        r_full = rowspace_basis(r_ctrl + a_x0)
        rows = future_observability_rows(
            a_rows, c_rows, w_norm, t, T - t, obs_times
        )
        rank_full = rank(restrict_rows_to_subspace(rows, r_full))
        rank_reach = rank(restrict_rows_to_subspace(rows, r_ctrl))
        # Image inclusion check: image on R_full equals image on R_ctrl.
        initial_in_reachable_image = rank_full == rank_reach
        layers.append(
            {
                "t": t,
                "reachable_ctrl_dim": len(r_ctrl),
                "full_difference_dim": len(r_full),
                "rank_full": rank_full,
                "rank_reachable_only": rank_reach,
                "restriction_preserves_rank": initial_in_reachable_image,
            }
        )
    return {
        "layers": layers,
        "full_ranks": [layer["rank_full"] for layer in layers],
        "reachable_only_ranks": [layer["rank_reachable_only"] for layer in layers],
        "full_persistent_bits": max(layer["rank_full"] for layer in layers),
        "reachable_only_persistent_bits": max(
            layer["rank_reachable_only"] for layer in layers
        ),
        "restriction_preserves_every_layer": all(
            layer["restriction_preserves_rank"] for layer in layers
        ),
    }
