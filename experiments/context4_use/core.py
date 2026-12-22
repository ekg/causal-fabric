"""Exact operational benchmark core for Round 4 lane 10 (C(R|E) at h>=2).

This module extends the Round 3 operational benchmark
(``experiments/contextual_use/core.py``) without modifying it.  It reuses
the exact block/ring conventions and adds:

* an independent **full environment-restricted output-behavior baseline**:
  response-function enumeration (raw task map) and the minimal task machine
  obtained by grouping states with equal residual output behavior; the
  minimal task machine is the behavioral realization of the same task whose
  cost must coincide with the contextual quotient C(R|E) under exact
  deterministic semantics;
* explicit **cost accounting** that keeps persistent bits, transition and
  output tables, all-layer state encoders, initialization encoders,
  environment interface tables, build/preprocessing work and runtime
  operations separate, plus named total-storage fields;
* **GF(2) observability-rank baselines**: exact affine contextual/free
  linear observability, the response-function GF(2) span rank (an upper
  bound on ceil(log2(#distinct behaviors), exact for affine rules), and
  exact ring/free linear sensor observability conditions for affine rules;
* exact small **sensor placement** accounting (decoder/readout tables,
  observation stream bits) and **actuator placement**: pin actuators on
  block cells with the declared layer boundary alphabets; a mask is feasible
  iff for every declared initial block state and every boundary word there
  is a control word driving the block to the declared target.  Exact search
  uses backward good-set dynamic programming over all boundary suffixes;
  greedy baselines and an affine linear controllability rank criterion are
  included.

Every quantity is an exact integer / exact GF(2) rank / exact enumeration.
No asymptotic claim is made from these finite sizes.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_use import core as base
from experiments.transducer.linalg import gf2_rank_rows

# Re-export the exact Round 3 conventions used by every task.
ALPHABET = base.ALPHABET
rule_bit = base.rule_bit
normalize_rules = base.normalize_rules
block_step = base.block_step
endpoints_code = base.endpoints_code
ceil_log2 = base.ceil_log2
free_environment = base.free_environment
fixed_boundary_environment = base.fixed_boundary_environment
ring_environment = base.ring_environment
build_quotient = base.build_quotient
verify_quotient_structure = base.verify_quotient_structure
verify_quotient_minimality = base.verify_quotient_minimality
verify_allowed_rollouts = base.verify_allowed_rollouts
verify_coupled_ring = base.verify_coupled_ring
verify_robust_consistency = base.verify_robust_consistency
cost_quotient = base.cost_quotient
linear_observability_profile = base.linear_observability_profile
affine_form = base.affine_form
static_invariant_signature = base.static_invariant_signature
mpo_bond_profile = base.mpo_bond_profile
ring_trajectories = base.ring_trajectories
free_trajectories = base.free_trajectories
sensor_search = base.sensor_search
verify_sensor_mask = base.verify_sensor_mask
reachable_layers = base.reachable_layers


# ---------------------------------------------------------------------------
# Suffix words and forward reachable states
# ---------------------------------------------------------------------------


def suffix_words(alphabet: Sequence[Sequence[int]]) -> List[List[Tuple[int, ...]]]:
    """All suffix boundary words from each layer to the horizon."""
    h = len(alphabet)
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    words: List[List[Tuple[int, ...]]] = [[] for _ in range(h + 1)]
    words[h] = [()]
    for t in range(h - 1, -1, -1):
        if not B[t]:
            raise ValueError(f"empty boundary alphabet at layer {t}")
        words[t] = [(b,) + rest for b in B[t] for rest in words[t + 1]]
    return words


def output_transcript_bits(w: int, h: int, final_interior: bool, length: int) -> int:
    """Number of output bits in a residual transcript of ``length`` steps."""
    return 2 * length + (w if final_interior else 0)


# ---------------------------------------------------------------------------
# Full environment-restricted output-behavior baseline
# ---------------------------------------------------------------------------


def _behavior_vector(
    rules: Tuple[int, ...], w: int, x: int, words: Sequence[Tuple[int, ...]],
    final_interior: bool
) -> Tuple[int, ...]:
    """Direct simulation of every boundary suffix word from block state x."""
    out: List[int] = []
    for word in words:
        cur = x
        for b in word:
            e = endpoints_code(cur, w)
            out.append((e >> 1) & 1)
            out.append(e & 1)
            cur = block_step(rules, w, cur, b)
        if final_interior:
            for i in range(w):
                out.append((cur >> i) & 1)
    return tuple(out)


def response_function_analysis(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], final_interior: bool = False
) -> dict:
    """Enumerate the full environment-restricted output behavior directly.

    For every layer t and reachable block state x, the residual behavior is
    the output transcript over every allowed suffix word in
    B_t x ... x B_{h-1}.  Grouping states by equal residual behavior gives
    the minimal task machine for the declared task; no backward partition
    code from ``build_quotient`` is called here.  The same vectors yield the
    exact GF(2) span rank of output-bit functions on differences of states.
    """
    rules_t = normalize_rules(rules, w)
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    init_t = tuple(sorted({int(x) for x in init_states}))
    if len(B) != h:
        raise ValueError("alphabet must have one entry per layer")
    X = reachable_layers(rules_t, w, h, B, init_t)
    words = suffix_words(B)

    behavior_vectors: List[Dict[int, Tuple[int, ...]]] = []
    classes_layers: List[List[List[int]]] = []
    class_of_layers: List[Dict[int, int]] = []
    class_counts: List[int] = []
    partitions: List[Tuple[Tuple[int, ...], ...]] = []
    vector_counts: List[int] = []
    for t in range(h + 1):
        vecs: Dict[int, Tuple[int, ...]] = {}
        groups: Dict[Tuple[int, ...], List[int]] = {}
        for x in sorted(X[t]):
            vec = _behavior_vector(rules_t, w, x, words[t], final_interior)
            vecs[x] = vec
            groups.setdefault(vec, []).append(x)
        keys = sorted(groups.keys())
        classes = [groups[k] for k in keys]
        class_of = {x: cid for cid, members in enumerate(classes) for x in members}
        behavior_vectors.append(vecs)
        classes_layers.append(classes)
        class_of_layers.append(class_of)
        class_counts.append(len(classes))
        partitions.append(tuple(sorted(tuple(sorted(m)) for m in classes)))
        vector_counts.append(len(words[t]) * output_transcript_bits(w, h, final_interior, h - t))

    transitions: List[List[Dict[int, int]]] = []
    transition_well_defined = True
    for t in range(h):
        layer_trans: List[Dict[int, int]] = []
        for members in classes_layers[t]:
            rep = members[0]
            row: Dict[int, int] = {}
            for b in B[t]:
                nx = block_step(rules_t, w, rep, b)
                cid = class_of_layers[t + 1][nx]
                row[b] = cid
                for x in members[1:]:
                    nx2 = block_step(rules_t, w, x, b)
                    if class_of_layers[t + 1][nx2] != cid:
                        transition_well_defined = False
            layer_trans.append(row)
        transitions.append(layer_trans)

    def _vec_to_int(vec: Tuple[int, ...]) -> int:
        value = 0
        for idx, bit in enumerate(vec):
            if bit & 1:
                value |= 1 << idx
        return value

    layer_gf2_ranks: List[int] = []
    for t in range(h + 1):
        values = [_vec_to_int(behavior_vectors[t][x]) for x in sorted(X[t])]
        if values:
            base_val = values[0]
            diffs = [v ^ base_val for v in values]
            layer_gf2_ranks.append(gf2_rank_rows(diffs))
        else:
            layer_gf2_ranks.append(0)

    persistent_bits = ceil_log2(max(class_counts))
    max_classes = max(class_counts)
    transition_entries = sum(len(classes_layers[t]) * len(B[t]) for t in range(h))
    output_bits = sum(2 * len(classes_layers[t]) for t in range(h))
    next_class_bits = sum(
        len(classes_layers[t]) * len(B[t]) * ceil_log2(len(classes_layers[t + 1]))
        for t in range(h)
    )
    transition_bits = output_bits + next_class_bits
    terminal_output_table_bits = (
        len(classes_layers[h]) * w if final_interior else 0
    )
    state_counts = [len(s) for s in X]
    init_encoder_bits = state_counts[0] * ceil_log2(class_counts[0])
    all_layer_encoder_bits = sum(
        state_counts[t] * ceil_log2(class_counts[t]) for t in range(h + 1)
    )

    raw_initial_entries = len(X[0]) * len(words[0])
    raw_initial_bits = raw_initial_entries * output_transcript_bits(
        w, h, final_interior, h
    )
    raw_residual_bits = sum(
        len(X[t]) * len(words[t]) * output_transcript_bits(
            w, h, final_interior, h - t
        )
        for t in range(h + 1)
    )

    return {
        "rules": list(rules_t),
        "w": w,
        "h": h,
        "alphabet": [list(bt) for bt in B],
        "init_states": list(init_t),
        "final_interior": bool(final_interior),
        "states": [sorted(s) for s in X],
        "state_counts": state_counts,
        "class_counts": class_counts,
        "persistent_bits": persistent_bits,
        "max_classes": max_classes,
        "partitions": partitions,
        "transition_next": transitions,
        "transition_well_defined": transition_well_defined,
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "terminal_output_table_bits": terminal_output_table_bits,
        "initialization_encoder_bits": init_encoder_bits,
        "all_layer_encoder_bits": all_layer_encoder_bits,
        "suffix_word_counts": [len(wt) for wt in words],
        "raw_response_table_entries": raw_initial_entries,
        "raw_response_table_bits": raw_initial_bits,
        "raw_residual_response_table_bits": raw_residual_bits,
        "raw_response_preprocessing_cell_evals": raw_initial_entries * h * w,
        "behavior_vector_total_bits_per_layer": vector_counts,
        "layer_gf2_response_ranks": layer_gf2_ranks,
        "gf2_response_observability_bits": max(layer_gf2_ranks) if layer_gf2_ranks else 0,
        "gf2_rank_matches_log_class_counts": all(
            class_counts[t] == (1 << layer_gf2_ranks[t]) for t in range(h + 1)
        ),
    }


def canonical_quotient_partitions(quot: dict) -> List[Tuple[Tuple[int, ...], ...]]:
    return [
        tuple(sorted(tuple(sorted(members)) for members in classes))
        for classes in quot["classes"]
    ]


def compare_response_to_quotient(response: dict, quot: dict) -> dict:
    """Check whether the independent response task machine equals C(R|E)."""
    mismatches: List[str] = []
    if response["class_counts"] != quot["class_counts"]:
        mismatches.append(
            f"class_counts response={response['class_counts']} quotient={quot['class_counts']}"
        )
    if response["persistent_bits"] != quot["persistent_bits"]:
        mismatches.append("persistent_bits differ")
    if response["partitions"] != canonical_quotient_partitions(quot):
        mismatches.append("partitions differ")
    if response["transition_bits"] != cost_quotient(quot)["transition_bits"]:
        mismatches.append("transition_bits differ")
    if not response["transition_well_defined"]:
        mismatches.append("response transition not well defined on behavior classes")
    if response["state_counts"] != quot["state_counts"]:
        mismatches.append("state_counts differ")
    return {
        "matches": not mismatches,
        "mismatches": mismatches[:10],
        "class_counts_match": response["class_counts"] == quot["class_counts"],
        "partition_match": response["partitions"] == canonical_quotient_partitions(quot),
        "persistent_bits_match": response["persistent_bits"] == quot["persistent_bits"],
        "transition_bits_match": response["transition_bits"] == cost_quotient(quot)["transition_bits"],
    }


# ---------------------------------------------------------------------------
# Extended cost accounting
# ---------------------------------------------------------------------------


def _cost_from_counts(
    class_counts: Sequence[int], state_counts: Sequence[int],
    alphabet: Sequence[Sequence[int]], w: int, h: int, final_interior: bool,
    env: dict, charge_interface: bool
) -> dict:
    counts = [int(c) for c in class_counts]
    states = [int(s) for s in state_counts]
    B = [list(bt) for bt in alphabet]
    output_bits = sum(2 * counts[t] for t in range(h))
    next_class_bits = sum(
        counts[t] * len(B[t]) * ceil_log2(counts[t + 1]) for t in range(h)
    )
    transition_bits = output_bits + next_class_bits
    transition_entries = sum(counts[t] * len(B[t]) for t in range(h))
    terminal_output_table_bits = counts[h] * w if final_interior else 0
    initialization_encoder_bits = states[0] * ceil_log2(counts[0])
    all_layer_encoder_bits = sum(
        states[t] * ceil_log2(counts[t]) for t in range(h + 1)
    )
    env_state_bits = env["env_state_bits"]
    interface_bits = env["interface_table_bits"] if charge_interface else 0
    persistent_bits = ceil_log2(max(counts))
    persistent_memory_bits = env_state_bits + persistent_bits
    runtime_stored_bits = (
        persistent_memory_bits
        + transition_bits
        + terminal_output_table_bits
        + initialization_encoder_bits
        + interface_bits
    )
    full_description_bits = (
        persistent_memory_bits
        + transition_bits
        + terminal_output_table_bits
        + all_layer_encoder_bits
        + interface_bits
    )
    preprocessing_transitions = sum(states[t] * len(B[t]) for t in range(h))
    return {
        "persistent_bits": persistent_bits,
        "persistent_memory_bits": persistent_memory_bits,
        "class_counts": list(counts),
        "state_counts": list(states),
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "output_class_bits": output_bits,
        "next_class_bits": next_class_bits,
        "terminal_output_table_bits": terminal_output_table_bits,
        "transition_output_bits": transition_bits + terminal_output_table_bits,
        "initialization_encoder_bits": initialization_encoder_bits,
        "encoder_table_bits": all_layer_encoder_bits,
        "all_layer_encoder_bits": all_layer_encoder_bits,
        "interface_table_bits": interface_bits,
        "environment_state_bits": env_state_bits,
        "runtime_stored_bits": runtime_stored_bits,
        "full_description_bits": full_description_bits,
        "preprocessing_transitions": preprocessing_transitions,
        "preprocessing_cell_evals": preprocessing_transitions * w,
        "environment_preprocessing_cell_evals": env.get("env_preprocessing_cell_evals", 0),
        "runtime_block_table_lookups_per_step": 1,
        "runtime_block_cell_evals_per_step": 0,
        "runtime_initial_encoder_lookups": 1,
    }


def extended_quotient_cost(
    quot: dict, env: dict, charge_interface: bool = True
) -> dict:
    """Full cost accounting for an exact contextual quotient."""
    cost = _cost_from_counts(
        quot["class_counts"], quot["state_counts"], quot["alphabet"],
        quot["w"], quot["h"], quot["final_interior"], env, charge_interface,
    )
    cost["environment_kind"] = env["kind"]
    cost["environment_B"] = [list(bt) for bt in env["B"]]
    cost["environment_reachable_states"] = env.get("env_reachable_states", 0)
    return cost


def response_machine_cost(
    response: dict, env: dict, charge_interface: bool = True
) -> dict:
    """Cost of the minimal task machine built from residual response classes."""
    cost = _cost_from_counts(
        response["class_counts"], response["state_counts"], response["alphabet"],
        response["w"], response["h"], response["final_interior"], env,
        charge_interface,
    )
    cost["environment_kind"] = env["kind"]
    cost["environment_B"] = [list(bt) for bt in env["B"]]
    cost["environment_reachable_states"] = env.get("env_reachable_states", 0)
    return cost


def response_table_cost(
    response: dict, env: dict, charge_interface: bool = True
) -> dict:
    """Non-causal full response-function table baseline (offline task map).

    The table stores, for each declared initial block state and each allowed
    boundary word, the complete output transcript.  It is a direct
    description of the environment-restricted output behavior, not a causal
    online machine; the causal minimal task machine is priced separately.
    """
    w = response["w"]
    env_state_bits = env["env_state_bits"]
    interface_bits = env["interface_table_bits"] if charge_interface else 0
    persistent_bits = w
    persistent_memory_bits = env_state_bits + persistent_bits
    table_bits = response["raw_response_table_bits"]
    total = persistent_memory_bits + table_bits + interface_bits
    return {
        "persistent_bits": persistent_bits,
        "persistent_memory_bits": persistent_memory_bits,
        "class_counts": list(response["class_counts"]),
        "state_counts": list(response["state_counts"]),
        "transition_entries": response["raw_response_table_entries"],
        "transition_bits": table_bits,
        "terminal_output_table_bits": 0,
        "transition_output_bits": table_bits,
        "initialization_encoder_bits": 0,
        "encoder_table_bits": 0,
        "all_layer_encoder_bits": 0,
        "interface_table_bits": interface_bits,
        "environment_state_bits": env_state_bits,
        "runtime_stored_bits": total,
        "full_description_bits": total,
        "preprocessing_transitions": response["raw_response_table_entries"],
        "preprocessing_cell_evals": response["raw_response_preprocessing_cell_evals"],
        "environment_preprocessing_cell_evals": env.get("env_preprocessing_cell_evals", 0),
        "runtime_block_table_lookups_per_step": 0,
        "runtime_full_transcript_lookups": response["raw_response_table_entries"],
        "runtime_block_cell_evals_per_step": 0,
        "environment_kind": env["kind"],
        "environment_B": [list(bt) for bt in env["B"]],
    }


def full_state_mode_costs(
    w: int, h: int, alphabet: Sequence[Sequence[int]],
    state_layers: Sequence[Sequence[int]], env: dict
) -> dict:
    """Full-state retention modes with exact table/preprocessing accounting."""
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    states = [list(s) for s in state_layers]
    env_state_bits = env["env_state_bits"]
    reach_entries = sum(len(states[t]) * len(B[t]) for t in range(h))
    reach_table_bits = sum(
        len(states[t]) * len(B[t]) * ceil_log2(len(states[t + 1]))
        for t in range(h)
    )
    reach_prep_evals = reach_entries * w
    on_the_fly = {
        "persistent_bits": w,
        "persistent_memory_bits": env_state_bits + w,
        "class_counts": [len(s) for s in states],
        "state_counts": [len(s) for s in states],
        "transition_entries": 0,
        "transition_bits": 0,
        "terminal_output_table_bits": 0,
        "transition_output_bits": 0,
        "initialization_encoder_bits": 0,
        "encoder_table_bits": 0,
        "all_layer_encoder_bits": 0,
        "interface_table_bits": 0,
        "environment_state_bits": env_state_bits,
        "runtime_stored_bits": env_state_bits + w,
        "full_description_bits": env_state_bits + w,
        "preprocessing_transitions": 0,
        "preprocessing_cell_evals": 0,
        "environment_preprocessing_cell_evals": 0,
        "runtime_block_table_lookups_per_step": 0,
        "runtime_block_cell_evals_per_step": w,
        "runtime_env_cell_evals_per_step": env.get("m", 0),
    }
    with_table = {
        "persistent_bits": w,
        "persistent_memory_bits": env_state_bits + w,
        "class_counts": [len(s) for s in states],
        "state_counts": [len(s) for s in states],
        "transition_entries": reach_entries,
        "transition_bits": reach_table_bits,
        "terminal_output_table_bits": 0,
        "transition_output_bits": reach_table_bits,
        "initialization_encoder_bits": 0,
        "encoder_table_bits": 0,
        "all_layer_encoder_bits": 0,
        "interface_table_bits": 0,
        "environment_state_bits": env_state_bits,
        "runtime_stored_bits": env_state_bits + w + reach_table_bits,
        "full_description_bits": env_state_bits + w + reach_table_bits,
        "preprocessing_transitions": reach_entries,
        "preprocessing_cell_evals": reach_prep_evals,
        "environment_preprocessing_cell_evals": 0,
        "runtime_block_table_lookups_per_step": 1,
        "runtime_block_cell_evals_per_step": 0,
        "runtime_env_cell_evals_per_step": env.get("m", 0),
    }
    return {"full_on_the_fly": on_the_fly, "full_with_env_table": with_table}


def add_environment_state_to_mode(cost: dict, env_state_bits: int) -> dict:
    """Include the physical environment state in a baseline mode's memory totals.

    An uncontextual replacement still runs in the actual environment, so the
    environment state bits are shared overhead present in every mode.  Block
    region/table/encoder bits are unaffected; only memory/total fields change.
    """
    delta = int(env_state_bits) - cost.get("environment_state_bits", 0)
    if delta == 0:
        return cost
    cost["environment_state_bits"] = int(env_state_bits)
    cost["persistent_memory_bits"] += delta
    cost["runtime_stored_bits"] += delta
    cost["full_description_bits"] += delta
    return cost


def retained_state_mode_costs(
    quot_ctx: dict, env_ctx: dict, quot_free: dict, env_free: dict,
    response_ctx: dict, response_free: dict
) -> dict:
    """All retained-state modes for one (rule, config) with full accounting."""
    w, h = quot_ctx["w"], quot_ctx["h"]
    modes = full_state_mode_costs(
        w, h, quot_ctx["alphabet"], quot_ctx["states"], env_ctx
    )
    env_state = env_ctx["env_state_bits"]
    free_q = extended_quotient_cost(
        quot_free, env_free, charge_interface=False
    )
    modes["uncontextual_quotient"] = add_environment_state_to_mode(free_q, env_state)
    modes["contextual_quotient"] = extended_quotient_cost(
        quot_ctx, env_ctx, charge_interface=True
    )
    modes["minimal_task_machine"] = response_machine_cost(
        response_ctx, env_ctx, charge_interface=True
    )
    free_raw = response_table_cost(
        response_free, env_free, charge_interface=False
    )
    modes["uncontextual_response_function_table"] = add_environment_state_to_mode(
        free_raw, env_state
    )
    modes["response_function_table"] = response_table_cost(
        response_ctx, env_ctx, charge_interface=True
    )
    return modes


# ---------------------------------------------------------------------------
# Observability rank baselines
# ---------------------------------------------------------------------------


def affine_observability_baseline(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], final_interior: bool
) -> Optional[dict]:
    """Exact GF(2) contextual linear observability for affine block rules."""
    profile = linear_observability_profile(
        rules, w, h, alphabet, init_states, final_interior
    )
    if profile is None:
        return None
    return {
        "layer_ranks": list(profile["layer_ranks"]),
        "persistent_bits": profile["persistent_bits"],
        "expected_class_counts": list(profile["expected_class_counts"]),
        "difference_dims": list(profile["difference_dims"]),
    }


def _dot(row: int, vec: int) -> int:
    return (row & vec).bit_count() & 1


def _mat_vec(rows: Sequence[int], vec: int) -> int:
    out = 0
    for i, row in enumerate(rows):
        if _dot(row, vec):
            out |= 1 << i
    return out


def _left_mul_row(row: int, rows: Sequence[int]) -> int:
    out = 0
    for i, r in enumerate(rows):
        if (row >> i) & 1:
            out ^= r
    return out


def _row_power(row: int, rows: Sequence[int], steps: int) -> int:
    v = row
    for _ in range(steps):
        v = _left_mul_row(v, rows)
    return v


def _vec_power(rows: Sequence[int], vec: int, steps: int) -> int:
    v = vec
    for _ in range(steps):
        v = _mat_vec(rows, v)
    return v


def affine_linear_system_rows(rule: int, n: int) -> Optional[List[int]]:
    """Linear part of an affine homogeneous CA on a ring of size n."""
    form = affine_form(rule)
    if form is None:
        return None
    alpha, beta, gamma, _const = form
    rows: List[int] = []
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


def block_affine_linear_model(rules, w: int) -> Optional[dict]:
    """Affine block model (A rows, boundary columns, constant) if affine."""
    rules_t = normalize_rules(rules, w)
    if not all(affine_form(r) is not None for r in rules_t):
        return None
    base_val = block_step(rules_t, w, 0, 0)
    a_cols = [block_step(rules_t, w, 1 << j, 0) ^ base_val for j in range(w)]
    a_rows: List[int] = []
    for i in range(w):
        row = 0
        for j in range(w):
            if (a_cols[j] >> i) & 1:
                row |= 1 << j
        a_rows.append(row)
    bl = block_step(rules_t, w, 0, 2) ^ base_val
    br = block_step(rules_t, w, 0, 1) ^ base_val
    return {"A_rows": a_rows, "BL": bl, "BR": br, "const": base_val}


def sensor_linear_contextual_feasible(
    rule: int, w: int, h: int, N: int, mask: int,
    block_positions: Optional[Sequence[int]] = None
) -> Optional[bool]:
    """Affine GF(2) observability condition for a coupled ring sensor mask.

    Rows observe selected block cells at times 0..h.  A mask is linearly
    feasible iff no kernel vector of the observation matrix has nonzero block
    coordinates, i.e. rank(O) - rank(O restricted to exterior columns) == w.
    """
    rows_ring = affine_linear_system_rows(rule, N)
    if rows_ring is None:
        return None
    block_pos = list(range(w)) if block_positions is None else [int(p) for p in block_positions]
    block_set = set(block_pos)
    ext_positions = [p for p in range(N) if p not in block_set]
    obs_rows: List[int] = []
    for t in range(h + 1):
        for cell in range(w):
            if (mask >> cell) & 1:
                row = 1 << block_pos[cell]
                obs_rows.append(_row_power(row, rows_ring, t))
    ext_mask = 0
    for p in ext_positions:
        ext_mask |= 1 << p
    rank_all = gf2_rank_rows(obs_rows)
    rank_ext = gf2_rank_rows([r & ext_mask for r in obs_rows])
    return (rank_all - rank_ext) == w


def sensor_linear_free_feasible(rule: int, w: int, h: int, mask: int) -> Optional[bool]:
    """Affine GF(2) observability condition for a free-boundary sensor mask.

    Variables are the block initial difference (w bits) and the boundary
    difference bits at every step (2h bits).  Correctness for all boundary
    words requires no kernel vector with nonzero initial-state coordinate:
    rank(O) - rank(O restricted to boundary-input columns) == w.
    """
    model = block_affine_linear_model(rule, w)
    if model is None:
        return None
    a_rows = model["A_rows"]
    bl = model["BL"]
    br = model["BR"]
    obs_rows: List[int] = []
    for t in range(h + 1):
        for cell in range(w):
            if not ((mask >> cell) & 1):
                continue
            state_row = _row_power(1 << cell, a_rows, t)
            row_mask = state_row
            for s in range(t):
                k = t - 1 - s
                basis_row = _row_power(1 << cell, a_rows, k)
                if _dot(basis_row, bl):
                    row_mask ^= 1 << (w + 2 * s)
                if _dot(basis_row, br):
                    row_mask ^= 1 << (w + 2 * s + 1)
            obs_rows.append(row_mask)
    rank_all = gf2_rank_rows(obs_rows)
    rank_ctrl = gf2_rank_rows([r >> w for r in obs_rows])
    return (rank_all - rank_ctrl) == w


def linear_sensor_min_count(
    rule: int, w: int, h: int, N: int, mode: str
) -> Optional[dict]:
    """Exact minimum mask size under the affine linear observability baseline."""
    if affine_form(rule) is None:
        return None
    evaluations: Dict[int, bool] = {}
    for mask in range(1, 1 << w):
        ok = (
            sensor_linear_contextual_feasible(rule, w, h, N, mask)
            if mode == "contextual"
            else sensor_linear_free_feasible(rule, w, h, mask)
        )
        evaluations[mask] = bool(ok)
    for cost in range(1, w + 1):
        masks = [m for m in range(1, 1 << w) if m.bit_count() == cost and evaluations[m]]
        if masks:
            return {
                "min_sensors": cost,
                "optimal_masks": masks,
                "mask_feasibility": {str(k): v for k, v in sorted(evaluations.items())},
            }
    return {"min_sensors": None, "optimal_masks": [], "mask_feasibility": {str(k): v for k, v in sorted(evaluations.items())}}


# ---------------------------------------------------------------------------
# Exact pin-actuator placement
# ---------------------------------------------------------------------------


def _block_step_table(rules, w: int) -> List[List[int]]:
    rules_t = normalize_rules(rules, w)
    return [
        [block_step(rules_t, w, x, b) for b in range(4)]
        for x in range(1 << w)
    ]


def _pin_override_patterns(w: int, mask: int) -> List[int]:
    cells = [i for i in range(w) if (mask >> i) & 1]
    patterns = []
    for sub in range(1 << len(cells)):
        value = 0
        for j, cell in enumerate(cells):
            if (sub >> j) & 1:
                value |= 1 << cell
        patterns.append(value)
    return patterns


def pin_step_value(
    step_table: Sequence[Sequence[int]], w: int, x: int, b: int,
    mask: int, override: int
) -> int:
    """One block step with pinned cells overwritten by ``override`` bits."""
    y = step_table[x][b]
    return (y & ~mask) | (override & mask)


def _pin_next_set_masks(
    step_table: Sequence[Sequence[int]], w: int, mask: int
) -> List[List[int]]:
    """For each b, x: bitmask of all next states under the actuator mask."""
    patterns = _pin_override_patterns(w, mask)
    out: List[List[int]] = []
    for b in range(4):
        per_b: List[int] = []
        for x in range(1 << w):
            y = step_table[x][b]
            untouched = y & ~mask
            next_mask = 0
            for override in patterns:
                next_mask |= 1 << (untouched | (override & mask))
            per_b.append(next_mask)
        out.append(per_b)
    return out


def actuator_mask_evaluation(
    step_table: Sequence[Sequence[int]], w: int, h: int,
    alphabet: Sequence[Sequence[int]], init_states: Iterable[int],
    mask: int, target: int = 0
) -> dict:
    """Exact backward good-set DP for one pin mask.

    G(h, ()) = {target}; G(t, (b_t, suffix)) is the set of states x such
    that some control on pinned cells sends x under b_t into G(t+1, suffix).
    Mask is feasible iff every declared initial state lies in G(0, word) for
    every boundary word.
    """
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    init_t = sorted({int(x) for x in init_states})
    if len(B) != h:
        raise ValueError("alphabet must have one entry per layer")
    next_sets = _pin_next_set_masks(step_table, w, mask)
    next_good: Dict[Tuple[int, ...], int] = {(): 1 << target}
    dp_checks = 0
    for t in range(h - 1, -1, -1):
        cur: Dict[Tuple[int, ...], int] = {}
        for b in B[t]:
            nb = next_sets[b]
            for rest, good_next in next_good.items():
                good = 0
                for x in range(1 << w):
                    if nb[x] & good_next:
                        good |= 1 << x
                    dp_checks += 1
                cur[(b,) + rest] = good
        next_good = cur
    init_mask = 0
    for x in init_t:
        init_mask |= 1 << x
    total_pairs = len(init_t) * len(next_good)
    covered = sum((init_mask & good).bit_count() for good in next_good.values())
    failing_words = sum(
        1 for good in next_good.values() if (init_mask & ~good) != 0
    )
    return {
        "mask": mask,
        "cells": [i for i in range(w) if (mask >> i) & 1],
        "actuator_count": mask.bit_count(),
        "feasible": covered == total_pairs,
        "covered_pairs": covered,
        "total_pairs": total_pairs,
        "uncovered_pairs": total_pairs - covered,
        "failing_words": failing_words,
        "boundary_words": len(next_good),
        "dp_state_word_checks": dp_checks,
    }


def _greedy_actuator(
    evaluations: Dict[int, dict], w: int, key: str
) -> dict:
    chosen = 0
    while not evaluations[chosen]["feasible"]:
        best_cell: Optional[int] = None
        best_score = None
        for cell in range(w):
            if (chosen >> cell) & 1:
                continue
            cand = chosen | (1 << cell)
            e = evaluations[cand]
            if key == "coverage":
                score = (-e["uncovered_pairs"], e["failing_words"], -cell)
            elif key == "failing_words":
                score = (-e["failing_words"], -e["uncovered_pairs"], -cell)
            else:
                raise ValueError(key)
            if best_score is None or score > best_score:
                best_score = score
                best_cell = cell
        if best_cell is None:
            break
        chosen |= 1 << best_cell
    return {
        "mask": chosen,
        "cells": [i for i in range(w) if (chosen >> i) & 1],
        "cost": chosen.bit_count(),
        "feasible": evaluations[chosen]["feasible"],
    }


def actuator_search(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], target: int = 0
) -> dict:
    """Exact minimum pin-actuator placement over all 2^w masks plus greedy."""
    rules_t = normalize_rules(rules, w)
    step_table = _block_step_table(rules_t, w)
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    init_t = sorted({int(x) for x in init_states})
    evaluations: Dict[int, dict] = {}
    for mask in range(1 << w):
        evaluations[mask] = actuator_mask_evaluation(
            step_table, w, h, B, init_t, mask, target=target
        )
    min_cost: Optional[int] = None
    optimal_masks: List[int] = []
    for cost in range(0, w + 1):
        masks = [
            m for m in range(1 << w)
            if m.bit_count() == cost and evaluations[m]["feasible"]
        ]
        if masks:
            min_cost = cost
            optimal_masks = masks
            break
    greedy_cov = _greedy_actuator(evaluations, w, "coverage")
    greedy_fail = _greedy_actuator(evaluations, w, "failing_words")
    return {
        "exact_min_actuator_count": min_cost,
        "optimal_masks": optimal_masks,
        "mask_evaluations": evaluations,
        "greedy_coverage": {
            **greedy_cov,
            "suboptimal": min_cost is not None and greedy_cov["cost"] > min_cost,
        },
        "greedy_failing_words": {
            **greedy_fail,
            "suboptimal": min_cost is not None and greedy_fail["cost"] > min_cost,
        },
        "full_mask_evaluation": evaluations[(1 << w) - 1],
        "zero_mask_evaluation": evaluations[0],
        "preprocessing": {
            "boundary_words": evaluations[(1 << w) - 1]["boundary_words"],
            "dp_state_word_checks_total_search": sum(
                e["dp_state_word_checks"] for e in evaluations.values()
            ),
            "block_step_table_cell_evals": (1 << w) * 4 * w,
            "masks_evaluated": 1 << w,
        },
    }


def actuator_plan_accounting(
    search: dict, w: int, h: int, mask: int,
    alphabet: Sequence[Sequence[int]], init_states: Iterable[int],
    env: dict, charge_interface: bool = True
) -> dict:
    """Open-loop clairvoyant plan-table accounting for a chosen mask."""
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    n0 = len(sorted({int(x) for x in init_states}))
    words = 1
    for bt in B:
        words *= len(bt)
    k = mask.bit_count()
    plan_entries = n0 * words
    plan_table_bits = plan_entries * h * k
    mask_configuration_bits = w
    interface_bits = env["interface_table_bits"] if charge_interface else 0
    evaluation = search["mask_evaluations"][mask]
    return {
        "mask": mask,
        "actuator_count": k,
        "mask_configuration_bits": mask_configuration_bits,
        "plan_table_entries": plan_entries,
        "plan_table_bits": plan_table_bits,
        "interface_table_bits": interface_bits,
        "total_description_bits": mask_configuration_bits + plan_table_bits + interface_bits,
        "environment_state_bits": env["env_state_bits"],
        "persistent_memory_bits": env["env_state_bits"],
        "preprocessing_dp_state_word_checks": evaluation["dp_state_word_checks"],
        "preprocessing_search_dp_checks": search["preprocessing"]["dp_state_word_checks_total_search"],
        "runtime_control_lookups_per_step": 1,
        "runtime_control_bits_per_step": k,
        "runtime_block_cell_evals_per_step": 0,
    }


def verify_actuator_mask_bruteforce(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], mask: int, target: int = 0
) -> dict:
    """Independent brute-force check of a mask by enumerating control words."""
    rules_t = normalize_rules(rules, w)
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    init_t = sorted({int(x) for x in init_states})
    cells = [i for i in range(w) if (mask >> i) & 1]
    k = len(cells)
    control_symbols = list(product(range(1 << k), repeat=h))
    step_table = _block_step_table(rules_t, w)
    errors: List[str] = []
    checks = 0
    for x0 in init_t:
        for word in product(*B):
            found = False
            for cword in control_symbols:
                x = x0
                for t, b in enumerate(word):
                    sub = cword[t]
                    override = 0
                    for j, cell in enumerate(cells):
                        if (sub >> j) & 1:
                            override |= 1 << cell
                    x = pin_step_value(step_table, w, x, b, mask, override)
                if x == target:
                    found = True
                    break
            checks += 1
            if not found:
                errors.append(f"x0={x0} word={word} unreachable")
    return {
        "ok": not errors,
        "errors": errors[:10],
        "pairs_checked": checks,
        "control_words_enumerated": len(control_symbols),
    }


def _is_affine_subspace(subset: Sequence[int]) -> bool:
    vals = sorted({int(v) for v in subset})
    if not vals:
        return False
    base_v = vals[0]
    span = {0}
    for v in vals[1:]:
        d = v ^ base_v
        span |= {s ^ d for s in list(span)}
    return {base_v ^ s for s in span} == set(vals)


def linear_actuator_criterion_min(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], target: int = 0
) -> Optional[dict]:
    """Affine linear controllability span criterion for pin actuators.

    For an affine block and pin mask S, the final state with zero controls is
    affine in the initial state and boundary bits.  The criterion requires
    the nominal target residual and every state/boundary variation generator
    to lie in the span of pin-control effects over the horizon.  This is
    exact when every layer boundary alphabet is an affine subspace of GF(2)^2
    (sizes 1, 2 or 4); for a size-3 alphabet it is a sufficient relaxation.
    """
    rules_t = normalize_rules(rules, w)
    model = block_affine_linear_model(rules_t, w)
    if model is None:
        return None
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    init_t = sorted({int(x) for x in init_states})
    if not init_t:
        raise ValueError("initial set must be nonempty")
    alphabet_exact = all(_is_affine_subspace(bt) for bt in B)
    base_x = init_t[0]
    base_word = [bt[0] for bt in B]

    def feasible_for_masks(mask: int) -> bool:
        a_s = [
            0 if (mask >> i) & 1 else model["A_rows"][i]
            for i in range(w)
        ]
        keep = ((1 << w) - 1) ^ mask
        bl_s = model["BL"] & keep
        br_s = model["BR"] & keep
        const_s = model["const"] & keep
        control_cols: List[int] = []
        for cell in range(w):
            if (mask >> cell) & 1:
                v = 1 << cell
                for _ in range(h):
                    control_cols.append(v)
                    v = _mat_vec(a_s, v)
        control_rank = gf2_rank_rows(control_cols)

        def in_span(v: int) -> bool:
            if v == 0:
                return True
            return gf2_rank_rows(control_cols + [v]) == control_rank

        x = base_x
        for t in range(h):
            b = base_word[t]
            l_bit = (b >> 1) & 1
            r_bit = b & 1
            x = _mat_vec(a_s, x)
            if l_bit:
                x ^= bl_s
            if r_bit:
                x ^= br_s
            x ^= const_s
        if not in_span(target ^ x):
            return False
        for x0 in init_t:
            if not in_span(_vec_power(a_s, x0 ^ base_x, h)):
                return False
        for t in range(h):
            for b in B[t]:
                delta = b ^ base_word[t]
                dl = (delta >> 1) & 1
                dr = delta & 1
                eff = (bl_s if dl else 0) ^ (br_s if dr else 0)
                eff = _vec_power(a_s, eff, h - 1 - t)
                if not in_span(eff):
                    return False
        return True

    evaluations = {mask: feasible_for_masks(mask) for mask in range(1 << w)}
    min_cost: Optional[int] = None
    optimal_masks: List[int] = []
    for cost in range(0, w + 1):
        masks = [m for m in range(1 << w) if m.bit_count() == cost and evaluations[m]]
        if masks:
            min_cost = cost
            optimal_masks = masks
            break
    return {
        "min_actuators": min_cost,
        "optimal_masks": optimal_masks,
        "mask_feasibility": {str(k): v for k, v in sorted(evaluations.items())},
        "exact_for_affine_alphabet_subspaces": alphabet_exact,
    }


# ---------------------------------------------------------------------------
# Sensor placement accounting extensions
# ---------------------------------------------------------------------------


def sensor_accounting(
    sensor_result: dict, w: int, h: int, mask: int
) -> dict:
    """Decoder/mask/observation accounting for a sensor mask evaluation."""
    mask_eval = sensor_result["mask_evaluations"][str(mask)]
    k = mask.bit_count()
    distinct = mask_eval["distinct_signatures"]
    decoder_bits = distinct * w
    observation_stream_bits = k * (h + 1)
    mask_bits = w
    return {
        "mask": mask,
        "cells": [i for i in range(w) if (mask >> i) & 1],
        "sensor_count": k,
        "identifies": bool(mask_eval["identifies"]),
        "distinct_signatures": distinct,
        "colliding_signatures": mask_eval["colliding_signatures"],
        "mask_configuration_bits": mask_bits,
        "decoder_table_bits": decoder_bits,
        "observation_stream_bits_per_window": observation_stream_bits,
        "total_interface_bits": mask_bits + decoder_bits,
        "total_stored_plus_stream_bits": mask_bits + decoder_bits + observation_stream_bits,
        "runtime_observation_bits_per_step": k,
    }
