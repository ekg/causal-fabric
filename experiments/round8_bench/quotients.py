"""Track C: exact finite partial-observation / feedback quotient benchmark.

Model (declared precisely):
  * Region state x in {0,1}^w (cell j is bit j).
  * At each step the environment supplies a boundary pair b=(left,right) from
    a declared finite input alphabet A.  The block step applies the fixed
    radius-one elementary rule with those boundary cells on the ends.
  * Raw output is the endpoint pair (left_cell, right_cell) in {0,1}^2.
  * A partial observation map mu: {0,1}^2 -> labels U {-1}; -1 is the
    "unobserved" symbol.  For exact interface replay -1 is a distinct observed
    symbol (seeing nothing vs seeing a label differ).  Merging -1 with a
    concrete label is only a negative-control don't-care mistake.
  * Feedback policies deterministically choose the next boundary pair from an
    environment state q and either the observed symbol or the raw endpoint
    output.  The raw-feedback policy models a controller that sees more than
    the declared external observer; it exposes quotient-well-definedness
    boundary failures.

Counters distinguish realization cost (states, persistent bits, transition
entries/bits, output table bits, program memory) from exact construction and
replay work (rule evals, bit ops, index ops).
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .core import (
    CandidateRejected,
    ResourceLimitError,
    affine_coefficients,
    anf_gate_ops,
    ceil_log2,
    is_affine_rule,
    rule_bit,
    step_ring,
    total_ops,
    zero_counters,
)

ALL_BOUNDARY = ((0, 0), (0, 1), (1, 0), (1, 1))
RESTRICTED_BOUNDARY = ((0, 0), (1, 1))
HIDDEN = -1


@dataclass(frozen=True)
class RegionSpec:
    name: str
    rule: int
    w: int
    alphabet: Tuple[Tuple[int, int], ...]
    obs_map: Tuple[int, ...]  # length 4, entries >=0 or -1

    @property
    def n_states(self) -> int:
        return 1 << self.w

    @property
    def label_count(self) -> int:
        return len(set(self.obs_map))


def default_spec(
    name: str,
    rule: int,
    w: int,
    obs_kind: str = "full",
    alphabet: Tuple[Tuple[int, int], ...] = ALL_BOUNDARY,
) -> RegionSpec:
    # raw code = 2*left_cell + right_cell
    if obs_kind == "full":
        obs = (0, 1, 2, 3)
    elif obs_kind == "parity":
        obs = (0, 1, 1, 0)
    elif obs_kind == "left":
        obs = (0, 0, 1, 1)
    elif obs_kind == "right":
        obs = (0, 1, 0, 1)
    elif obs_kind == "hidden":
        obs = (HIDDEN, HIDDEN, HIDDEN, HIDDEN)
    elif obs_kind == "coarse_dc":
        obs = (0, HIDDEN, HIDDEN, 1)
    elif obs_kind == "all_zero":
        obs = (0, 0, 0, 0)
    else:
        raise ValueError(f"unknown obs_kind {obs_kind!r}")
    return RegionSpec(name, rule, w, tuple(alphabet), obs)


def raw_code(spec: RegionSpec, state: int) -> int:
    left = state & 1
    right = (state >> (spec.w - 1)) & 1
    return (left << 1) | right


def observed_symbol(spec: RegionSpec, state: int) -> int:
    return int(spec.obs_map[raw_code(spec, state)])


def block_step(spec: RegionSpec, state: int, boundary: Tuple[int, int]) -> int:
    bl, br = boundary
    bits = [(state >> j) & 1 for j in range(spec.w)]
    out = 0
    for j in range(spec.w):
        left = bl if j == 0 else bits[j - 1]
        right = br if j == spec.w - 1 else bits[j + 1]
        val = rule_bit(spec.rule, left, bits[j], right)
        out |= (val & 1) << j
    return out


def ring_boundary(spec: RegionSpec, state: int) -> Tuple[int, int]:
    left = (state >> (spec.w - 1)) & 1
    right = state & 1
    return (left, right)


def ring_step(spec: RegionSpec, state: int) -> int:
    return block_step(spec, state, ring_boundary(spec, state))


def _partition_by_signature(signatures: Sequence[Any]) -> Tuple[List[int], List[List[int]]]:
    groups: Dict[Any, List[int]] = {}
    for state, sig in enumerate(signatures):
        groups.setdefault(sig, []).append(state)
    ordered = sorted(groups.values(), key=lambda states: states[0])
    class_of = [0] * len(signatures)
    for cid, states in enumerate(ordered):
        for state in states:
            class_of[state] = cid
    return class_of, ordered


def _words(alphabet: Sequence[Any], length: int) -> List[Tuple[Any, ...]]:
    if length == 0:
        return [()]
    return [tuple(w) for w in product(alphabet, repeat=length)]


# ---------------------------------------------------------------------------
# Layered (free-clock) quotient
# ---------------------------------------------------------------------------


def layered_quotient(
    spec: RegionSpec, h: int, max_words: int = 512
) -> Dict[str, Any]:
    n = spec.n_states
    B = [tuple(spec.alphabet) for _ in range(h)]
    suffixes: List[List[Tuple[Tuple[int, int], ...]]] = [[] for _ in range(h + 1)]
    suffixes[h] = [()]
    for t in range(h - 1, -1, -1):
        suffixes[t] = [(b,) + rest for b in B[t] for rest in suffixes[t + 1]]
        if len(suffixes[t]) > max_words:
            raise ResourceLimitError(f"layered suffix words exceed cap {max_words}")
    stats = {"rule_evals": 0, "bit_ops": 0, "index_ops": 0, "signature_outputs": 0}
    class_of: List[List[int]] = []
    classes: List[List[List[int]]] = []
    output_labels: List[List[int]] = []
    transition_errors = 0
    output_errors = 0
    pair_checks = 0
    distinguished_pairs = 0
    for t in range(h + 1):
        signatures = []
        for state in range(n):
            parts = []
            for word in suffixes[t]:
                cur = state
                seq = []
                sym = observed_symbol(spec, cur)
                seq.append(sym)
                stats["signature_outputs"] += 1
                stats["bit_ops"] += 1
                for b in word:
                    cur = block_step(spec, cur, b)
                    stats["rule_evals"] += 1
                    stats["bit_ops"] += 4 + anf_gate_ops(spec.rule)
                    sym = observed_symbol(spec, cur)
                    seq.append(sym)
                    stats["signature_outputs"] += 1
                    stats["bit_ops"] += 1
                parts.append(tuple(seq))
            signatures.append(tuple(parts))
        cof, cls = _partition_by_signature(signatures)
        class_of.append(cof)
        classes.append(cls)
        labels = []
        for states in cls:
            labs = {observed_symbol(spec, x) for x in states}
            if len(labs) != 1:
                output_errors += 1
            labels.append(min(labs))
        output_labels.append(labels)
        # Pairwise equal-signature / same-class consistency audit.
        for a in range(n):
            for b in range(a + 1, n):
                pair_checks += 1
                stats["index_ops"] += 1
                if (cof[a] == cof[b]) != (signatures[a] == signatures[b]):
                    transition_errors += 1
                elif cof[a] != cof[b]:
                    distinguished_pairs += 1

    transitions: List[List[Dict[Tuple[int, int], int]]] = []
    transition_entries = 0
    transition_bits = 0
    for t in range(h):
        layer_trans: List[Dict[Tuple[int, int], int]] = []
        next_count = len(classes[t + 1])
        dest_bits = ceil_log2(next_count)
        for cid, states in enumerate(classes[t]):
            row: Dict[Tuple[int, int], int] = {}
            for b in B[t]:
                targets = set()
                for x in states:
                    targets.add(class_of[t + 1][block_step(spec, x, b)])
                    stats["rule_evals"] += 1
                    stats["bit_ops"] += 4 + anf_gate_ops(spec.rule)
                if len(targets) != 1:
                    transition_errors += 1
                row[b] = min(targets)
                transition_entries += 1
                transition_bits += dest_bits
            layer_trans.append(row)
        transitions.append(layer_trans)

    # Exhaustive replay on every state and every allowed horizon-h word.
    words0 = suffixes[0]
    replay_checks = 0
    replay_mismatches = 0
    replay_rule_evals = 0
    for x0 in range(n):
        for word in words0:
            cur = x0
            cid = class_of[0][x0]
            replay_checks += 1
            if output_labels[0][cid] != observed_symbol(spec, cur):
                replay_mismatches += 1
            for t in range(h):
                b = word[t]
                cid = transitions[t][cid][b]
                cur = block_step(spec, cur, b)
                replay_rule_evals += 1
                replay_checks += 1
                if output_labels[t + 1][cid] != observed_symbol(spec, cur):
                    replay_mismatches += 1

    counts = [len(c) for c in classes]
    max_classes = max(counts) if counts else 0
    label_bits = ceil_log2(max(1, spec.label_count))
    output_table_bits = sum(len(c) * label_bits for c in classes)
    persistent_bits = ceil_log2(max(1, max_classes))
    realization_memory = persistent_bits + transition_bits + output_table_bits
    counters = zero_counters()
    counters["rule_evals"] = stats["rule_evals"]
    counters["bit_ops"] = stats["bit_ops"]
    counters["index_ops"] = stats["index_ops"]
    return {
        "algorithm": "layered_quotient",
        "applicable": True,
        "h": h,
        "class_counts": counts,
        "max_class_count": max_classes,
        "total_classes": sum(counts),
        "persistent_bits_free_clock": persistent_bits,
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "output_table_bits": output_table_bits,
        "realization_memory_bits": realization_memory,
        "initialization_encoder_bits": n * persistent_bits,
        "transition_errors": transition_errors,
        "output_errors": output_errors,
        "pair_checks": pair_checks,
        "distinguished_pairs": distinguished_pairs,
        "replay_checks": replay_checks,
        "replay_mismatches": replay_mismatches,
        "replay_rule_evals": replay_rule_evals,
        "counters": counters,
        "build_total_ops": total_ops(counters),
        "per_query_lookup_ops": h * 4 + (h + 1),  # declared transition/read lookup ops
        "classes": [[list(c) for c in layer] for layer in classes],
        "class_of": [list(row) for row in class_of],
        "output_labels": output_labels,
        "transitions": [
            [{f"{b[0]},{b[1]}": dest for b, dest in row.items()} for row in layer]
            for layer in transitions
        ],
    }


# ---------------------------------------------------------------------------
# Time-invariant Moore quotient
# ---------------------------------------------------------------------------


def time_invariant_quotient(spec: RegionSpec, verification_horizon: int = 2) -> Dict[str, Any]:
    n = spec.n_states
    alphabet = tuple(spec.alphabet)
    if not alphabet:
        raise ValueError("empty input alphabet")
    label_of = [observed_symbol(spec, x) for x in range(n)]
    # Initial Moore partition by observed symbol.
    groups: Dict[int, List[int]] = {}
    for x, lab in enumerate(label_of):
        groups.setdefault(lab, []).append(x)
    ordered = sorted(groups.values(), key=lambda states: states[0])
    block_of = [0] * n
    for cid, states in enumerate(ordered):
        for x in states:
            block_of[x] = cid
    iterations = 0
    rule_evals = 0
    bit_ops = 0
    index_ops = 0
    gate = anf_gate_ops(spec.rule)
    while True:
        signatures = []
        for x in range(n):
            sig = []
            for b in alphabet:
                y = block_step(spec, x, b)
                rule_evals += 1
                bit_ops += 4 + gate
                sig.append(block_of[y])
            index_ops += len(alphabet)
            signatures.append((label_of[x], tuple(sig)))
        new_block_of, new_ordered = _partition_by_signature(signatures)
        # Canonicalize by first state for stable convergence.
        canon_ordered = sorted(new_ordered, key=lambda states: states[0])
        canon = [0] * n
        for cid, states in enumerate(canon_ordered):
            for x in states:
                canon[x] = cid
        if canon == block_of:
            break
        block_of = canon
        ordered = canon_ordered
        iterations += 1
        if iterations > n + 2:
            raise RuntimeError("quotient refinement did not stabilize")

    blocks = sorted(
        [[x for x in range(n) if block_of[x] == cid] for cid in range(max(block_of) + 1)],
        key=lambda states: states[0],
    )
    block_of = [0] * n
    for cid, states in enumerate(blocks):
        for x in states:
            block_of[x] = cid
    p = len(blocks)

    outputs = []
    output_errors = 0
    for states in blocks:
        labs = {label_of[x] for x in states}
        if len(labs) != 1:
            output_errors += 1
        outputs.append(min(labs))

    transitions: List[Dict[Tuple[int, int], int]] = []
    transition_errors = 0
    for states in blocks:
        row: Dict[Tuple[int, int], int] = {}
        for b in alphabet:
            targets = {block_of[block_step(spec, x, b)] for x in states}
            for x in states:
                rule_evals += 1
                bit_ops += 4 + gate
            if len(targets) != 1:
                transition_errors += 1
            row[b] = min(targets)
        transitions.append(row)

    # Exhaustive replay up to verification_horizon.
    words = _words(alphabet, verification_horizon)
    replay_checks = 0
    replay_mismatches = 0
    for x0 in range(n):
        for word in words:
            cur = x0
            bid = block_of[x0]
            replay_checks += 1
            if outputs[bid] != label_of[cur]:
                replay_mismatches += 1
            for b in word:
                bid = transitions[bid][b]
                cur = block_step(spec, cur, b)
                rule_evals += 1
                bit_ops += 4 + gate
                replay_checks += 1
                if outputs[bid] != label_of[cur]:
                    replay_mismatches += 1

    # Shortest distinguishing word BFS for every pair of distinct blocks.
    pair_count = 0
    distinguish_failures = 0
    max_word_len = 0
    distinguish_checks = 0
    witness_samples: List[Dict[str, Any]] = []
    for a in range(p):
        for b in range(a + 1, p):
            pair_count += 1
            if outputs[a] != outputs[b]:
                word: Tuple[Tuple[int, int], ...] = ()
            else:
                from collections import deque

                start = (a, b)
                seen = {start: ()}
                queue = deque([start])
                found_word = None
                while queue and found_word is None:
                    u, v = queue.popleft()
                    prefix = seen[(u, v)]
                    if len(prefix) > p * p + 2:
                        break
                    for sym in alphabet:
                        nu, nv = transitions[u][sym], transitions[v][sym]
                        if outputs[nu] != outputs[nv]:
                            found_word = prefix + (sym,)
                            break
                        if (nu, nv) not in seen:
                            seen[(nu, nv)] = prefix + (sym,)
                            queue.append((nu, nv))
                if found_word is None:
                    distinguish_failures += 1
                    continue
                word = found_word
            max_word_len = max(max_word_len, len(word))
            # Verify directly on representatives.
            xa = blocks[a][0]
            xb = blocks[b][0]
            ca, cb = xa, xb
            seq_a = [label_of[ca]]
            seq_b = [label_of[cb]]
            for sym in word:
                ca = block_step(spec, ca, sym)
                cb = block_step(spec, cb, sym)
                seq_a.append(label_of[ca])
                seq_b.append(label_of[cb])
            distinguish_checks += 1
            if seq_a == seq_b:
                distinguish_failures += 1
            if len(witness_samples) < 5:
                witness_samples.append(
                    {
                        "classes": [a, b],
                        "word": [[sym[0], sym[1]] for sym in word],
                    }
                )

    label_bits = ceil_log2(max(1, spec.label_count))
    transition_entries = p * len(alphabet)
    transition_bits = transition_entries * ceil_log2(max(1, p))
    output_table_bits = p * label_bits
    persistent_bits = ceil_log2(max(1, p))
    realization_memory = persistent_bits + transition_bits + output_table_bits
    counters = zero_counters()
    counters["rule_evals"] = rule_evals
    counters["bit_ops"] = bit_ops
    counters["index_ops"] = index_ops + pair_count + distinguish_checks
    return {
        "algorithm": "time_invariant_quotient",
        "applicable": True,
        "class_count": p,
        "blocks": [list(x) for x in blocks],
        "block_of": list(block_of),
        "outputs": outputs,
        "transitions": [
            {f"{b[0]},{b[1]}": dest for b, dest in row.items()} for row in transitions
        ],
        "refinement_iterations": iterations,
        "output_errors": output_errors,
        "transition_errors": transition_errors,
        "replay_horizon": verification_horizon,
        "replay_words": len(words),
        "replay_checks": replay_checks,
        "replay_mismatches": replay_mismatches,
        "pair_count": pair_count,
        "distinguish_failures": distinguish_failures,
        "max_distinguishing_word_length": max_word_len,
        "distinguish_checks": distinguish_checks,
        "shortest_word_witness_samples": witness_samples,
        "persistent_bits": persistent_bits,
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "output_table_bits": output_table_bits,
        "realization_memory_bits": realization_memory,
        "initialization_encoder_bits": n * persistent_bits,
        "counters": counters,
        "build_total_ops": total_ops(counters),
        "per_query_lookup_ops": 4,  # one class lookup + output read (declared unit)
    }


# ---------------------------------------------------------------------------
# Baselines: retain all bits, linear ranks, query caching, explicit clock
# ---------------------------------------------------------------------------


def retain_all_bits_baseline(spec: RegionSpec, h: int) -> Dict[str, Any]:
    n = spec.n_states
    alphabet = tuple(spec.alphabet)
    label_bits = ceil_log2(max(1, spec.label_count))
    transition_entries = n * len(alphabet)
    transition_bits = transition_entries * spec.w
    output_table_bits = n * label_bits
    persistent_bits = spec.w
    memory = persistent_bits + transition_bits + output_table_bits
    gate = anf_gate_ops(spec.rule)
    # One query trajectory of length h: h rule evals + h+1 observation reads.
    rule_evals = h
    bit_ops = h * (4 + gate) + (h + 1)
    counters = zero_counters()
    counters["rule_evals"] = n * (1 + h)  # table construction + query
    counters["bit_ops"] = bit_ops
    counters["index_ops"] = transition_entries
    return {
        "algorithm": "retain_all_bits_baseline",
        "applicable": True,
        "h": h,
        "state_count": n,
        "persistent_bits": persistent_bits,
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "output_table_bits": output_table_bits,
        "realization_memory_bits": memory,
        "initialization_encoder_bits": 0,
        "per_query_rule_evals": h,
        "per_query_bit_ops": bit_ops,
        "counters": counters,
        "build_total_ops": total_ops(counters),
    }


def phase_clock_costs(counts: Sequence[int], h: int) -> Dict[str, Any]:
    max_classes = max(counts) if counts else 0
    free_bits = ceil_log2(max(1, max_classes))
    internal_states = sum(counts)
    acyclic_states = h + 1
    cyclic_states = h if h > 0 else 0
    phase_bits = ceil_log2(max(1, h + 1))
    return {
        "max_class_count": max_classes,
        "free_clock_persistent_bits": free_bits,
        "internal_phase_state_count": internal_states,
        "internal_phase_persistent_bits": ceil_log2(max(1, internal_states)),
        "acyclic_clock_states": acyclic_states,
        "acyclic_clock_bits": ceil_log2(max(1, acyclic_states)),
        "cyclic_clock_states": cyclic_states,
        "cyclic_clock_bits": ceil_log2(max(1, cyclic_states)) if cyclic_states else 0,
        "phase_bits_per_event": phase_bits,
        "clock_events_after_reset": h,
        "clock_events_including_initial": h + 1,
        "clock_payload_bits_after_reset": h * phase_bits,
        "clock_payload_bits_including_initial": (h + 1) * phase_bits,
    }


def explicit_clock_recovery(layered: Dict[str, Any], spec: RegionSpec) -> Dict[str, Any]:
    """Verify layered quotient replay with an explicit internal/external phase."""
    h = int(layered["h"])
    class_of = layered["class_of"]
    output_labels = layered["output_labels"]
    transitions = layered["transitions"]
    class_counts = layered["class_counts"]
    # Reconstruct transitions from serialized string keys for this lane's dicts.
    trans_int: List[List[Dict[Tuple[int, int], int]]] = []
    for layer in transitions:
        layer_rows = []
        for row in layer:
            fixed: Dict[Tuple[int, int], int] = {}
            for key, dest in row.items():
                a, b = key.split(",")
                fixed[(int(a), int(b))] = int(dest)
            layer_rows.append(fixed)
        trans_int.append(layer_rows)
    words = _words(tuple(spec.alphabet), h)
    checks = 0
    mismatches = 0
    for x0 in range(spec.n_states):
        for word in words:
            cur = x0
            cid = class_of[0][x0]
            checks += 1
            if output_labels[0][cid] != observed_symbol(spec, cur):
                mismatches += 1
            for t in range(h):
                b = word[t]
                cid = trans_int[t][cid][b]
                cur = block_step(spec, cur, b)
                checks += 1
                if output_labels[t + 1][cid] != observed_symbol(spec, cur):
                    mismatches += 1
    costs = phase_clock_costs(class_counts, h)
    return {
        "checks": checks,
        "mismatches": mismatches,
        "clock_costs": costs,
    }


# ---------------------------------------------------------------------------
# Linear GF(2) baselines
# ---------------------------------------------------------------------------


def _gf2_rank(rows: Sequence[int], n_cols: int) -> Tuple[int, int]:
    """Exact GF(2) row rank; returns (rank, row_xor_ops)."""
    basis: List[int] = []
    ops = 0
    for row in rows:
        r = row
        for b in basis:
            pivot = b.bit_length() - 1
            if (r >> pivot) & 1:
                r ^= b
                ops += 1
        if r:
            basis.append(r)
            basis.sort(reverse=True)
    return len(basis), ops


def _compose_rows(left_obs: Sequence[int], matrix_rows: Sequence[int]) -> Tuple[List[int], int]:
    """Compose linear forms in ``left_obs`` with linear map ``matrix_rows``."""
    out = []
    ops = 0
    for mask in left_obs:
        row = 0
        for i in range(len(matrix_rows)):
            if (mask >> i) & 1:
                row ^= matrix_rows[i]
                ops += 1
        out.append(row)
    return out, ops


def linear_baselines(spec: RegionSpec, h: int, mode: str = "zero_input") -> Dict[str, Any]:
    """Ordinary GF(2) observability and time-cut rank baselines.

    Applicable only to affine rules (differences evolve by the homogeneous
    linear part).  ``mode='zero_input'`` uses zero boundary; ``mode='ring'``
    uses the periodic ring boundary.  Raw observations are the two endpoint
    bits (linear forms in the state).
    """
    if not is_affine_rule(spec.rule):
        return {
            "applicable": False,
            "reason": "non_affine_rule",
            "rule": spec.rule,
        }
    a, b, c, _e = affine_coefficients(spec.rule)
    w = spec.w
    # Linear part: A_left, B_center, C_right.  f_lin(l,c,h)=a*l xor b*c xor c*h.
    # Boundary zero or ring-coupled.
    matrix_rows: List[int] = []
    for j in range(w):
        row = 0
        # center bit contributes if b==1
        if b:
            row ^= 1 << j
        # left neighbor of cell j is bl if j==0 else bit j-1
        if a:
            if mode == "ring" and j == 0:
                row ^= 1 << (w - 1)
            elif j > 0:
                row ^= 1 << (j - 1)
        # right neighbor of cell j is br if j==w-1 else bit j+1
        if c:
            if mode == "ring" and j == w - 1:
                row ^= 1 << 0
            elif j + 1 < w:
                row ^= 1 << (j + 1)
        matrix_rows.append(row)
    obs_rows = []
    # raw code = (left << 1) | right -> left bit row 0, right bit row w-1
    obs_rows.append(1 << 0)
    if w > 1:
        obs_rows.append(1 << (w - 1))
    else:
        obs_rows = [1 << 0]
    power_rows = [1 << i for i in range(w)]
    stacked: List[int] = []
    bit_ops = 0
    for t in range(h + 1):
        composed, ops = _compose_rows(obs_rows, power_rows)
        stacked.extend(composed)
        bit_ops += ops
        if t < h:
            power_rows, ops2 = _compose_rows_matrix(matrix_rows, power_rows)
            bit_ops += ops2
    rank, rank_ops = _gf2_rank(stacked, w)
    bit_ops += rank_ops
    time_cut_rank, cut_ops = _gf2_rank(power_rows, w)
    bit_ops += cut_ops
    counters = zero_counters()
    counters["bit_ops"] = bit_ops
    counters["index_ops"] = (h + 1) * len(obs_rows) + h * w
    return {
        "applicable": True,
        "mode": mode,
        "rule": spec.rule,
        "w": w,
        "h": h,
        "linear_observability_rank": rank,
        "linear_persistent_bits": rank,
        "time_cut_state_rank": time_cut_rank,
        "matrix_storage_bits": (h + 1) * len(obs_rows) * w,
        "total_memory_bits": rank + (h + 1) * len(obs_rows) * w,
        "counters": counters,
        "build_total_ops": total_ops(counters),
        "note": (
            "Ordinary GF(2) observability rank of raw endpoint outputs; it is a "
            "linear baseline, not an exact predictor for coarsened observations."
        ),
    }


def _compose_rows_matrix(A: Sequence[int], P: Sequence[int]) -> Tuple[List[int], int]:
    """Rows of A composed with rows of P (i.e. A * P)."""
    out = []
    ops = 0
    for i in range(len(A)):
        row = 0
        mask = A[i]
        for k in range(len(P)):
            if (mask >> k) & 1:
                row ^= P[k]
                ops += 1
        out.append(row)
    return out, ops


def query_cache_baseline(spec: RegionSpec, word: Sequence[Tuple[int, int]]) -> Dict[str, Any]:
    """Cache distinct (epoch,state) entries for all initial states on one word."""
    n = spec.n_states
    h = len(word)
    entries = set()
    rule_evals = 0
    for x0 in range(n):
        cur = x0
        entries.add((0, cur))
        for t, b in enumerate(word):
            cur = block_step(spec, cur, b)
            rule_evals += 1
            entries.add((t + 1, cur))
    gate = anf_gate_ops(spec.rule)
    memory_bits = len(entries) * (spec.w + ceil_log2(max(1, h + 1)))
    counters = zero_counters()
    counters["rule_evals"] = rule_evals
    counters["bit_ops"] = rule_evals * (4 + gate) + len(entries)
    counters["index_ops"] = n * (h + 1)
    return {
        "algorithm": "query_cache_baseline",
        "applicable": True,
        "word": [[b[0], b[1]] for b in word],
        "distinct_state_epoch_entries": len(entries),
        "memory_bits": memory_bits,
        "counters": counters,
        "build_total_ops": total_ops(counters),
        "note": (
            "Cache is valid for one input schedule; it is not a realization "
            "that answers arbitrary allowed words."
        ),
    }


# ---------------------------------------------------------------------------
# Feedback coupling and false-positive probes
# ---------------------------------------------------------------------------


def _feedback_signal(spec: RegionSpec, state: int, kind: str) -> int:
    if kind == "observed":
        return observed_symbol(spec, state)
    if kind == "raw":
        return raw_code(spec, state)
    if kind == "none":
        return 0
    raise ValueError(kind)


def _feedback_policy(
    alphabet: Sequence[Tuple[int, int]], env_q: int, signal: int
) -> Tuple[int, Tuple[int, int]]:
    # Deterministic time-homogeneous controller over Q={0,1}.
    idx = (signal + env_q) % len(alphabet)
    next_q = env_q ^ (signal & 1)
    return next_q, alphabet[idx]


def _run_joint_feedback(
    spec: RegionSpec, state: int, h: int, kind: str
) -> Tuple[List[int], List[int], List[Tuple[int, int]], int]:
    """Full trajectory: observed outputs, raw outputs at epochs 0..h, inputs."""
    q = 0
    cur = state
    outputs = [observed_symbol(spec, cur)]
    raw_outputs = [raw_code(spec, cur)]
    inputs: List[Tuple[int, int]] = []
    rule_evals = 0
    for _ in range(h):
        signal = _feedback_signal(spec, cur, kind)
        q, b = _feedback_policy(spec.alphabet, q, signal)
        inputs.append(b)
        cur = block_step(spec, cur, b)
        rule_evals += 1
        outputs.append(observed_symbol(spec, cur))
        raw_outputs.append(raw_code(spec, cur))
    return outputs, raw_outputs, inputs, rule_evals


def _quotient_feedback_replay(
    spec: RegionSpec,
    quotient: Dict[str, Any],
    h: int,
    kind: str,
    compare: str = "observed",
) -> Dict[str, Any]:
    """Replay feedback in the quotient, using representative raw outputs.

    For raw feedback the quotient only stores classes; a state class's
    representative supplies its signal.  This is the natural candidate
    realization from a region-only quotient.  ``compare`` selects whether the
    quotient output is compared against the external observed sequence or the
    raw endpoint sequence (for refined feedback quotients).
    """
    class_of = quotient.get("class_of")
    if class_of is None:
        class_of = quotient.get("block_of")
    transitions_raw = quotient["transitions"]
    outputs = quotient["outputs"]
    blocks = quotient["blocks"]
    transitions: List[Dict[Tuple[int, int], int]] = []
    for row in transitions_raw:
        fixed: Dict[Tuple[int, int], int] = {}
        for key, dest in row.items():
            a, b = key.split(",")
            fixed[(int(a), int(b))] = int(dest)
        transitions.append(fixed)
    replay_checks = 0
    replay_mismatches = 0
    for x0 in range(spec.n_states):
        full_obs, full_raw, full_inputs, _ = _run_joint_feedback(spec, x0, h, kind)
        expected = full_obs if compare == "observed" else full_raw
        cid = class_of[x0]
        q_env = 0
        q_out = []
        for t in range(h + 1):
            q_out.append(outputs[cid])
            if t == h:
                break
            rep = blocks[cid][0]
            signal = _feedback_signal(spec, rep, kind)
            q_env, b = _feedback_policy(spec.alphabet, q_env, signal)
            cid = transitions[cid][b]
        if q_out != expected:
            replay_mismatches += 1
        replay_checks += 1
    return {
        "feedback_kind": kind,
        "compare": compare,
        "replay_checks": replay_checks,
        "replay_mismatches": replay_mismatches,
    }


def _feedback_well_definedness(
    spec: RegionSpec, quotient: Dict[str, Any], kind: str
) -> Dict[str, Any]:
    """Check whether class transitions under the feedback policy are unambiguous.

    For each class and environment state q, members may emit different feedback
    signals; if those signals choose different boundary inputs or next classes,
    no realization of the quotient alone can implement the closed-loop policy.
    """
    class_of = quotient.get("block_of")
    if class_of is None:
        class_of = quotient.get("class_of")
    blocks = quotient["blocks"]
    ambiguity_witness = None
    ambiguous_classes = 0
    member_checks = 0
    for cid, states in enumerate(blocks):
        for q_env in (0, 1):
            outcomes = set()
            for x in states:
                member_checks += 1
                signal = _feedback_signal(spec, x, kind)
                _nq, b = _feedback_policy(spec.alphabet, q_env, signal)
                y = block_step(spec, x, b)
                outcomes.add((b, class_of[y]))
            if len(outcomes) > 1:
                ambiguous_classes += 1
                if ambiguity_witness is None:
                    ambiguity_witness = {
                        "class": cid,
                        "states": list(states),
                        "env_q": q_env,
                        "outcome_count": len(outcomes),
                    }
    return {
        "feedback_kind": kind,
        "member_checks": member_checks,
        "ambiguous_class_env_pairs": ambiguous_classes,
        "well_defined": ambiguous_classes == 0,
        "witness": ambiguity_witness,
    }


def feedback_analysis(spec: RegionSpec, h: int, kind: str) -> Dict[str, Any]:
    """Compare region-only quotient vs feedback-refined quotient."""
    obs_quot = time_invariant_quotient(spec, verification_horizon=min(h, 2))
    region_replay = _quotient_feedback_replay(spec, obs_quot, h, kind, compare="observed")
    region_well_defined = _feedback_well_definedness(spec, obs_quot, kind)
    # Refined quotient observation map: include feedback signal when hidden from mu.
    if kind == "raw":
        # Raw endpoint observation makes the feedback signal a class function.
        refined_spec = RegionSpec(
            spec.name + "_rawref",
            spec.rule,
            spec.w,
            spec.alphabet,
            (0, 1, 2, 3),
        )
        refined_compare = "raw"
    elif kind == "observed":
        refined_spec = spec
        refined_compare = "observed"
    else:
        refined_spec = spec
        refined_compare = "observed"
    refined_quot = time_invariant_quotient(refined_spec, verification_horizon=min(h, 2))
    refined_replay = _quotient_feedback_replay(
        spec, refined_quot, h, kind, compare=refined_compare
    )
    refined_well_defined = _feedback_well_definedness(spec, refined_quot, kind)

    # Exact minimal joint quotient of deterministic (q,x) feedback automaton.
    # We minimize deterministic reachable states by future observed sequences
    # via standard Moore refinement on states (q,x).
    joint_states = [(q, x) for q in (0, 1) for x in range(spec.n_states)]
    idx = {s: i for i, s in enumerate(joint_states)}
    joint_outputs = [observed_symbol(spec, x) for (q, x) in joint_states]
    joint_trans = []
    for q, x in joint_states:
        signal = _feedback_signal(spec, x, kind)
        nq, b = _feedback_policy(spec.alphabet, q, signal)
        joint_trans.append(idx[(nq, block_step(spec, x, b))])
    # Moore refinement on deterministic transition.
    blocks_map: Dict[int, int] = {}
    ordered_vals = sorted(set(joint_outputs))
    for lab_idx, lab in enumerate(ordered_vals):
        for i, out in enumerate(joint_outputs):
            if out == lab:
                blocks_map[i] = lab_idx
    joint_iterations = 0
    while True:
        sigs = [(joint_outputs[i], blocks_map[joint_trans[i]]) for i in range(len(joint_states))]
        new_block_of, new_ordered = _partition_by_signature(sigs)
        canon_ordered = sorted(new_ordered, key=lambda states: states[0])
        canon = [0] * len(joint_states)
        for cid, states in enumerate(canon_ordered):
            for i in states:
                canon[i] = cid
        if canon == [blocks_map[i] for i in range(len(joint_states))]:
            break
        blocks_map = {i: canon[i] for i in range(len(joint_states))}
        joint_iterations += 1
        if joint_iterations > len(joint_states) + 2:
            raise RuntimeError("joint quotient did not stabilize")
    joint_classes = len({blocks_map[i] for i in range(len(joint_states))})
    return {
        "algorithm": "feedback_analysis",
        "applicable": True,
        "h": h,
        "feedback_kind": kind,
        "region_quotient_classes": obs_quot["class_count"],
        "region_quotient_bits": obs_quot["persistent_bits"],
        "region_replay": region_replay,
        "region_well_defined": region_well_defined,
        "refined_quotient_classes": refined_quot["class_count"],
        "refined_quotient_bits": refined_quot["persistent_bits"],
        "refined_replay": refined_replay,
        "refined_well_defined": refined_well_defined,
        "joint_product_classes": 2 * refined_quot["class_count"],
        "joint_minimal_classes": joint_classes,
        "joint_minimal_bits": ceil_log2(max(1, joint_classes)),
        "joint_refinement_iterations": joint_iterations,
        "well_defined_under_feedback": region_well_defined["well_defined"]
        and region_replay["replay_mismatches"] == 0,
    }


def horizon_screen_false_positive(spec: RegionSpec) -> Dict[str, Any]:
    """Find a pair merged by shallower refinement but distinguished later.

    Uses the fixed-point time-invariant quotient (exact all-words Moore
    quotient) and labels the false-positive mechanism: a screen that stops
    partition refinement after one iteration (or checks only depth<=1) can
    merge states that a longer word distinguishes.
    """
    n = spec.n_states
    alphabet = tuple(spec.alphabet)
    label_of = [observed_symbol(spec, x) for x in range(n)]
    # One-iteration partition: label + one-step label transitions.
    groups: Dict[int, List[int]] = {}
    for x, lab in enumerate(label_of):
        groups.setdefault(lab, []).append(x)
    ordered = sorted(groups.values(), key=lambda s: s[0])
    block1 = [0] * n
    for cid, states in enumerate(ordered):
        for x in states:
            block1[x] = cid
    sigs1 = []
    for x in range(n):
        sigs1.append(
            (label_of[x], tuple(block1[block_step(spec, x, b)] for b in alphabet))
        )
    block2, _ = _partition_by_signature(sigs1)
    exact = time_invariant_quotient(spec, verification_horizon=min(2, 4))
    block_exact = exact["block_of"]
    false_pos = 0
    witness = None
    for x in range(n):
        for y in range(x + 1, n):
            if block2[x] == block2[y] and block_exact[x] != block_exact[y]:
                false_pos += 1
                if witness is None:
                    # Shortest distinguishing word from exact quotient sample.
                    witness = {"states": [x, y]}
    return {
        "rule": spec.rule,
        "w": spec.w,
        "obs_map": list(spec.obs_map),
        "depth1_class_count": len({block2[i] for i in range(n)}),
        "exact_class_count": exact["class_count"],
        "false_positive_pairs": false_pos,
        "witness": witness,
    }


def donotcare_merge_false_positive(spec: RegionSpec, h: int) -> Dict[str, Any]:
    """Negative control: merge states with -1 (DC) and concrete labels.

    Build a "compatibility" map where any -1 output is compatible with every
    label by coarsening the observation to one symbol whenever mixture exists.
    Compare its quotient to exact observed replay under feedback/observed
    words; report replay mismatches.
    """
    # Coarsen: keep exact labels only between non-DC states; map all states
    # having any -1 into a merged class with the most common label (if any).
    obs = list(spec.obs_map)
    new_obs = []
    if HIDDEN in obs and any(v != HIDDEN for v in obs):
        labels = sorted({v for v in obs if v != HIDDEN})
        for v in obs:
            if v == HIDDEN:
                new_obs.append(labels[0])
            else:
                new_obs.append(v)
    else:
        new_obs = obs
    coarsened = RegionSpec(spec.name + "_dcmerge", spec.rule, spec.w, spec.alphabet, tuple(new_obs))
    q_obs = time_invariant_quotient(spec, verification_horizon=min(h, 2))
    q_dc = time_invariant_quotient(coarsened, verification_horizon=min(h, 2))
    # Compare outputs on all states; mismatch is the don't-care merge false positive.
    mismatches = 0
    witness = None
    for x in range(spec.n_states):
        got_label = q_dc["outputs"][q_dc["block_of"][x]]
        want_label = observed_symbol(spec, x)
        if got_label != want_label:
            mismatches += 1
            if witness is None:
                witness = {"state": x, "expected": want_label, "got": got_label}
    return {
        "rule": spec.rule,
        "w": spec.w,
        "obs_map": list(spec.obs_map),
        "exact_classes": q_obs["class_count"],
        "dc_merged_classes": q_dc["class_count"],
        "output_mismatches": mismatches,
        "witness": witness,
    }
