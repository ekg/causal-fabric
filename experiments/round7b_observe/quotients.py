"""Clock-free vs layered quotient realizations for the event END interface.

The region emits an ``END(e)`` event at epoch 0 and after every TICK event.
A layered/free-clock quotient may have a different state partition ``P_t`` at
each layer ``t`` (the free layer index is uncharged there).  A clock-free
time-invariant realization has one fixed Moore quotient partition over all
event histories.  An explicit-clock realization recovers the layered behavior
by charging either an internal phase counter or an external PHASE event port.

Every quotient is verified on all configurations (all block states and all
declared boundary event words): exact output replay, transition well-definedness,
and (for the time-invariant quotient) an explicit shortest distinguishing word
for every pair of distinct blocks.
"""

from __future__ import annotations

from collections import deque
from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple

from .core import (
    ALPHABET,
    block_step,
    ceil_log2,
    endpoints_code,
    normalize_rules,
)


def _end_label(x: int, w: int, end_map: Sequence[int]) -> int:
    return int(end_map[endpoints_code(x, w)])


def _suffix_words(alphabet_schedule: Sequence[Sequence[int]], h: int) -> List[List[Tuple[int, ...]]]:
    suffixes: List[List[Tuple[int, ...]]] = [[] for _ in range(h + 1)]
    suffixes[h] = [()]
    for t in range(h - 1, -1, -1):
        bt = tuple(int(b) for b in alphabet_schedule[t])
        if not bt:
            raise ValueError(f"empty boundary alphabet at layer {t}")
        suffixes[t] = [(b,) + rest for b in bt for rest in suffixes[t + 1]]
    return suffixes


def _partition_by_signature(signatures: Sequence) -> Tuple[List[int], List[List[int]]]:
    groups: Dict[object, List[int]] = {}
    for x, sig in enumerate(signatures):
        groups.setdefault(sig, []).append(x)
    ordered = sorted(groups.values(), key=lambda states: states[0])
    class_of = [0] * len(signatures)
    for cid, states in enumerate(ordered):
        for x in states:
            class_of[x] = cid
    return class_of, ordered


def layered_quotient(
    rules,
    w: int,
    h: int,
    alphabet_schedule: Optional[Sequence[Sequence[int]]] = None,
    end_map: Tuple[int, int, int, int] = (0, 1, 2, 3),
) -> dict:
    """Exact layer-wise residual quotient with a free clock phase.

    Output at epoch t is the (coarsened) endpoint event label.  At layer t the
    residual signature is the tuple of output sequences for every allowed
    suffix boundary word from t..h-1.  Returns partitions, counts, transition
    tables, output labels, and exhaustive verification statistics.
    """
    rules_t = normalize_rules(rules, w)
    if alphabet_schedule is None:
        alphabet_schedule = [ALPHABET] * h
    if len(alphabet_schedule) != h:
        raise ValueError("alphabet_schedule must have length h")
    B = [tuple(int(b) for b in bt) for bt in alphabet_schedule]
    suffixes = _suffix_words(B, h)

    class_of: List[List[int]] = []
    classes: List[List[List[int]]] = []
    output_labels: List[List[int]] = []
    transition_errors = 0
    output_errors = 0
    pair_checks = 0
    distinguished_pairs = 0
    for t in range(h + 1):
        signatures = []
        for x in range(1 << w):
            parts = []
            for word in suffixes[t]:
                cur = x
                seq = [_end_label(cur, w, end_map)]
                for b in word:
                    cur = block_step(rules_t, w, cur, b)
                    seq.append(_end_label(cur, w, end_map))
                parts.append(tuple(seq))
            signatures.append(tuple(parts))
        cof, cls = _partition_by_signature(signatures)
        class_of.append(cof)
        classes.append(cls)
        labels = []
        for states in cls:
            labs = {_end_label(x, w, end_map) for x in states}
            if len(labs) != 1:
                output_errors += 1
            labels.append(min(labs))
        output_labels.append(labels)
        # Pairwise residual equality/difference sanity check.
        n = len(signatures)
        for a in range(n):
            for b in range(a + 1, n):
                pair_checks += 1
                same_class = cof[a] == cof[b]
                same_sig = signatures[a] == signatures[b]
                if same_class != same_sig:
                    transition_errors += 1  # partition construction failure
                elif not same_class:
                    distinguished_pairs += 1

    # Quotient transitions per layer; must be well-defined on each class.
    transitions: List[List[Dict[int, int]]] = []
    for t in range(h):
        layer_trans: List[Dict[int, int]] = []
        for cid, states in enumerate(classes[t]):
            row: Dict[int, int] = {}
            for b in B[t]:
                targets = {class_of[t + 1][block_step(rules_t, w, x, b)] for x in states}
                if len(targets) != 1:
                    transition_errors += 1
                row[b] = min(targets)
            layer_trans.append(row)
        transitions.append(layer_trans)

    # Exhaustive replay on every state and every allowed boundary word.
    words = suffixes[0]
    replay_checks = 0
    replay_mismatches = 0
    for x0 in range(1 << w):
        for word in words:
            cur = x0
            cid = class_of[0][x0]
            if output_labels[0][cid] != _end_label(cur, w, end_map):
                replay_mismatches += 1
            replay_checks += 1
            for t in range(h):
                b = word[t]
                cid = transitions[t][cid][b]
                cur = block_step(rules_t, w, cur, b)
                replay_checks += 1
                if output_labels[t + 1][cid] != _end_label(cur, w, end_map):
                    replay_mismatches += 1

    class_counts = [len(c) for c in classes]
    max_class_count = max(class_counts)
    return {
        "w": w,
        "h": h,
        "end_map": list(end_map),
        "alphabet_schedule": [list(bt) for bt in B],
        "class_counts": class_counts,
        "max_class_count": max_class_count,
        "persistent_bits_free_clock": ceil_log2(max_class_count),
        "classes": classes,
        "class_of": class_of,
        "output_labels": output_labels,
        "transitions": transitions,
        "transition_errors": transition_errors,
        "output_errors": output_errors,
        "pair_checks": pair_checks,
        "distinguished_pairs": distinguished_pairs,
        "replay_checks": replay_checks,
        "replay_mismatches": replay_mismatches,
        "num_output_labels": len({v for row in output_labels for v in row}),
        "suffix_words_at_0": len(words),
        "transition_entries": sum(len(c) * len(B[t]) for t, c in enumerate(classes[:h])),
        "transition_bits": sum(
            len(classes[t]) * len(B[t]) * ceil_log2(len(classes[t + 1]))
            for t in range(h)
        ),
        "initialization_encoder_bits": (1 << w) * ceil_log2(len(classes[0])),
    }


def time_invariant_quotient(
    rules,
    w: int,
    alphabet: Sequence[int] = ALPHABET,
    end_map: Tuple[int, int, int, int] = (0, 1, 2, 3),
    verification_horizon: Optional[int] = None,
) -> dict:
    """Minimal time-invariant Moore quotient of the END-event transducer.

    States are equivalent when all finite boundary event words emit the same
    output sequence.  Verification covers all block states and all boundary
    words up to ``verification_horizon``; minimality is certified by an
    explicit shortest distinguishing word for every pair of distinct blocks.
    """
    rules_t = normalize_rules(rules, w)
    alphabet_t = tuple(int(b) for b in alphabet)
    if not alphabet_t:
        raise ValueError("empty alphabet")
    n_states = 1 << w
    out_labels_state = [_end_label(x, w, end_map) for x in range(n_states)]

    # Initial partition by Moore output label.
    label_groups: Dict[int, List[int]] = {}
    for x, lab in enumerate(out_labels_state):
        label_groups.setdefault(lab, []).append(x)
    ordered = [label_groups[k] for k in sorted(label_groups)]
    block_of = [0] * n_states
    for cid, states in enumerate(ordered):
        for x in states:
            block_of[x] = cid
    iterations = 0
    while True:
        signatures = []
        for x in range(n_states):
            signatures.append((
                out_labels_state[x],
                tuple(block_of[block_step(rules_t, w, x, b)] for b in alphabet_t),
            ))
        new_block_of, new_ordered = _partition_by_signature(signatures)
        # Canonicalize block ids by first state to make convergence check stable.
        grows = sorted(new_ordered, key=lambda states: states[0])
        canon = [0] * n_states
        for cid, states in enumerate(grows):
            for x in states:
                canon[x] = cid
        if canon == block_of:
            break
        block_of = canon
        ordered = grows
        iterations += 1
        if iterations > n_states + 2:
            raise RuntimeError("quotient refinement did not stabilize")

    blocks = sorted(
        [[x for x in range(n_states) if block_of[x] == cid] for cid in range(max(block_of) + 1)],
        key=lambda states: states[0],
    )
    # Reindex after canonical sort.
    new_block_of = [0] * n_states
    for cid, states in enumerate(blocks):
        for x in states:
            new_block_of[x] = cid
    block_of = new_block_of
    p = len(blocks)

    outputs = []
    output_errors = 0
    for states in blocks:
        labs = {out_labels_state[x] for x in states}
        if len(labs) != 1:
            output_errors += 1
        outputs.append(min(labs))

    transitions: List[Dict[int, int]] = []
    transition_errors = 0
    for states in blocks:
        rep = states[0]
        row = {}
        for b in alphabet_t:
            targets = {block_of[block_step(rules_t, w, rep, b)]}
            # Check well-definedness on all members (congruence).
            for x in states[1:]:
                targets.add(block_of[block_step(rules_t, w, x, b)])
            if len(targets) != 1:
                transition_errors += 1
            row[b] = min(targets)
        transitions.append(row)

    # Exhaustive replay up to verification_horizon.
    if verification_horizon is None:
        verification_horizon = min(3, max(1, w - 1))  # bounded default; callers override
    words = [tuple(word) for word in product(alphabet_t, repeat=verification_horizon)]
    replay_checks = 0
    replay_mismatches = 0
    for x0 in range(n_states):
        for word in words:
            cur = x0
            bid = block_of[x0]
            if outputs[bid] != out_labels_state[cur]:
                replay_mismatches += 1
            replay_checks += 1
            for b in word:
                bid = transitions[bid][b]
                cur = block_step(rules_t, w, cur, b)
                replay_checks += 1
                if outputs[bid] != out_labels_state[cur]:
                    replay_mismatches += 1

    # Shortest distinguishing word for every pair of distinct blocks.
    # BFS over pairs of blocks; each pair found at most once (p^2 bounded).
    pair_count = 0
    distinguish_failures = 0
    max_word_len = 0
    shortest_words: Dict[Tuple[int, int], Tuple[int, ...]] = {}
    for a in range(p):
        for b in range(a + 1, p):
            pair_count += 1
            if outputs[a] != outputs[b]:
                word: Tuple[int, ...] = ()
            else:
                # BFS on pair states.
                start = (a, b)
                seen = {start: ()}
                queue = deque([start])
                found = None
                found_word = None
                while queue and found is None:
                    u, v = queue.popleft()
                    w_so_far = seen[(u, v)]
                    if len(w_so_far) > p * p + 2:
                        break
                    for sym in alphabet_t:
                        nu, nv = transitions[u][sym], transitions[v][sym]
                        if outputs[nu] != outputs[nv]:
                            found = (nu, nv)
                            found_word = w_so_far + (sym,)
                            break
                        if (nu, nv) not in seen:
                            seen[(nu, nv)] = w_so_far + (sym,)
                            queue.append((nu, nv))
                if found_word is None:
                    distinguish_failures += 1
                    continue
                word = found_word
            shortest_words[(a, b)] = word
            max_word_len = max(max_word_len, len(word))
            # Verify on direct region representatives.
            xa = blocks[a][0]
            xb = blocks[b][0]
            ca = xa
            cb = xb
            seq_a = [_end_label(ca, w, end_map)]
            seq_b = [_end_label(cb, w, end_map)]
            for sym in word:
                ca = block_step(rules_t, w, ca, sym)
                cb = block_step(rules_t, w, cb, sym)
                seq_a.append(_end_label(ca, w, end_map))
                seq_b.append(_end_label(cb, w, end_map))
            if seq_a == seq_b:
                distinguish_failures += 1

    return {
        "w": w,
        "alphabet": list(alphabet_t),
        "end_map": list(end_map),
        "class_count": p,
        "persistent_bits": ceil_log2(p),
        "blocks": blocks,
        "block_of": block_of,
        "outputs": outputs,
        "transitions": transitions,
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
        "shortest_distinguishing_words": {
            f"{a},{b}": list(word) for (a, b), word in sorted(shortest_words.items())
        },
        "transition_entries": p * len(alphabet_t),
        "transition_bits": p * len(alphabet_t) * ceil_log2(p),
        "initialization_encoder_bits": (1 << w) * ceil_log2(p),
    }


def explicit_clock_recovery(
    layered: dict,
    rules,
    w: int,
    h: int,
    alphabet_schedule: Optional[Sequence[Sequence[int]]] = None,
) -> dict:
    """Construct and verify explicit-clock realizations of a layered quotient.

    Two explicit-clock realizations are checked on every state and boundary
    word:

    * ``external_phase_port``: region persistent bits equal the free-clock
      layered bits; the phase is delivered by a ``PHASE(t)`` input event.  We
      charge one phase event after reset per transition (``h`` events) and also
      report the conservative count including an initial phase event.
    * ``internal_phase_state``: no clock port/events; phase is stored in the
      realization state, with exact reachable state count ``sum_t |P_t|``.

    Both must reproduce the layered output labels at every epoch 0..h.
    """
    rules_t = normalize_rules(rules, w)
    if alphabet_schedule is None:
        alphabet_schedule = [ALPHABET] * h
    B = [tuple(int(b) for b in bt) for bt in alphabet_schedule]
    class_of = layered["class_of"]
    transitions = layered["transitions"]
    output_labels = layered["output_labels"]
    end_map = layered["end_map"]
    class_counts = layered["class_counts"]
    suffixes = _suffix_words(B, h)
    words = suffixes[0]

    max_classes = max(class_counts)
    external_persistent_bits = ceil_log2(max_classes)
    internal_state_count = sum(class_counts)
    internal_persistent_bits = ceil_log2(internal_state_count)
    phase_labels = h + 1  # phase values 0..h
    phase_bits_per_event = ceil_log2(phase_labels)
    clock_events_after_reset = h
    clock_events_including_initial = h + 1
    clock_payload_bits_after_reset = h * phase_bits_per_event
    clock_payload_bits_including_initial = (h + 1) * phase_bits_per_event

    external_checks = 0
    external_mismatches = 0
    internal_checks = 0
    internal_mismatches = 0
    for x0 in range(1 << w):
        for word in words:
            # Direct region output sequence.
            cur = x0
            direct = [_end_label(cur, w, end_map)]
            for b in word:
                cur = block_step(rules_t, w, cur, b)
                direct.append(_end_label(cur, w, end_map))

            # External phase port machine: class id reused across phases;
            # transition uses PHASE(t) to select the layer table.
            cls = class_of[0][x0]
            seq_ext = [output_labels[0][cls]]
            ok = True
            for t in range(h):
                b = word[t]
                if cls >= len(transitions[t]):
                    ok = False
                    break
                cls = transitions[t][cls][b]
                if cls >= len(output_labels[t + 1]):
                    ok = False
                    break
                seq_ext.append(output_labels[t + 1][cls])
            external_checks += len(direct)
            if not ok or seq_ext != direct:
                external_mismatches += 1

            # Internal phase state machine: state is (phase, class).
            phase = 0
            cls2 = class_of[0][x0]
            seq_int = [output_labels[phase][cls2]]
            ok2 = True
            for t in range(h):
                b = word[t]
                cls2 = transitions[t][cls2][b]
                phase = t + 1
                seq_int.append(output_labels[phase][cls2])
            internal_checks += len(direct)
            if not ok2 or seq_int != direct:
                internal_mismatches += 1

    return {
        "h": h,
        "class_counts": list(class_counts),
        "free_clock_persistent_bits": ceil_log2(max_classes),
        "external_phase_port": {
            "persistent_state_bits": external_persistent_bits,
            "clock_events_after_reset": clock_events_after_reset,
            "clock_events_including_initial": clock_events_including_initial,
            "phase_labels": phase_labels,
            "phase_bits_per_event": phase_bits_per_event,
            "clock_payload_bits_after_reset": clock_payload_bits_after_reset,
            "clock_payload_bits_including_initial": clock_payload_bits_including_initial,
            "replay_checks": external_checks,
            "replay_mismatches": external_mismatches,
        },
        "internal_phase_state": {
            "persistent_state_bits": internal_persistent_bits,
            "exact_reachable_states": internal_state_count,
            "clock_events": 0,
            "replay_checks": internal_checks,
            "replay_mismatches": internal_mismatches,
        },
        "recovery_verified": (external_mismatches == 0 and internal_mismatches == 0),
    }
