"""Embedding an open rectangle inside a closed or heterogeneous exterior CA.

The open-rectangle transducer exposes the two exogenous neighbour bits of a
block as free boundary inputs.  In a cellular automaton exterior those bits
are not free: they are the states of adjacent exterior cells and are coupled
to the block's endpoint outputs.  This module enumerates exact ring
trajectories on small N to:

1. verify that every ring-derived block input/output belongs to the free
   open-rectangle relation (soundness under embedding),
2. count realised boundary streams/input pairs versus all 4^h streams,
3. compare cut ranks of the environment-restricted tensor and free tensor,
4. compare reachable block states and quotients with the input alphabet
   restricted to the pairs actually realised by the exterior.
"""

from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from .benchmark import build_quotient, decode_pair
from .rectangle import (
    BlockTransducer,
    build_block,
    entry_port_bits,
    rank_profile,
    rank_profile_from_entries,
)
from .rules import bit, rule_bit, endpoints


def _extract_block(g: int, block_positions: Sequence[int]) -> int:
    x = 0
    for i, p in enumerate(block_positions):
        x |= ((g >> p) & 1) << i
    return x


def _ring_step(
    g: int,
    N: int,
    cell_rules: Sequence[int],
    block_set: set,
    freeze_exterior: bool,
) -> int:
    ng = 0
    for c in range(N):
        if freeze_exterior and c not in block_set:
            y = (g >> c) & 1
        else:
            l = (g >> ((c - 1) % N)) & 1
            cc = (g >> c) & 1
            r = (g >> ((c + 1) % N)) & 1
            y = rule_bit(cell_rules[c], l, cc, r)
        ng |= y << c
    return ng


def _initial_ring_states(
    N: int,
    block_positions: Sequence[int],
    initial_mode: str,
) -> List[int]:
    if initial_mode == "all":
        return list(range(1 << N))
    block_set = set(block_positions)
    ext_positions = [i for i in range(N) if i not in block_set]
    if initial_mode == "zero":
        return [0]
    if initial_mode == "ext_zero":
        states = []
        for x in range(1 << len(block_positions)):
            g = 0
            for i, p in enumerate(block_positions):
                g |= ((x >> i) & 1) << p
            states.append(g)
        return states
    if initial_mode == "block_zero_ext_all":
        states = []
        for e in range(1 << len(ext_positions)):
            g = 0
            for i, p in enumerate(ext_positions):
                g |= ((e >> i) & 1) << p
            states.append(g)
        return states
    raise ValueError(f"unknown initial_mode {initial_mode}")


def simulate_ring(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int = 0,
    exterior_rule: Optional[int] = None,
    cell_rules: Optional[Sequence[int]] = None,
    initial_mode: str = "all",
    freeze_exterior: bool = False,
) -> dict:
    """Enumerate ring trajectories for a block of width w on an N-cell ring."""
    if N <= w:
        raise ValueError("need at least one exterior cell")
    block_positions = [((pos + i) % N) for i in range(w)]
    block_set = set(block_positions)
    if cell_rules is None:
        er = rule if exterior_rule is None else exterior_rule
        rules = [rule if i in block_set else er for i in range(N)]
    else:
        if len(cell_rules) != N:
            raise ValueError("cell_rules must have length N")
        rules = list(cell_rules)
        for p in block_positions:
            rules[p] = rule
    initial_states = _initial_ring_states(N, block_positions, initial_mode)
    block_entries: Dict[Tuple[int, int, int], Tuple[int, int, int]] = {}
    trajectories: List[dict] = []
    realized_streams = set()
    realized_input_pairs = set()
    input_pairs_by_time = [set() for _ in range(h)]
    reachable_states = [set() for _ in range(h + 1)]
    for g0 in initial_states:
        states = [g0]
        g = g0
        for _ in range(h):
            g = _ring_step(g, N, rules, block_set, freeze_exterior)
            states.append(g)
        block_states = [_extract_block(s, block_positions) for s in states]
        left_stream = 0
        right_stream = 0
        inputs_seq: List[int] = []
        outputs_seq: List[int] = []
        for t in range(h):
            L = (states[t] >> ((pos - 1) % N)) & 1
            R = (states[t] >> ((pos + w) % N)) & 1
            left_stream |= L << t
            right_stream |= R << t
            b = (L << 1) | R
            inputs_seq.append(b)
            realized_input_pairs.add(b)
            input_pairs_by_time[t].add(b)
            lp, rp = endpoints(block_states[t + 1], w)
            outputs_seq.append((lp << 1) | rp)
        ltrace = 0
        rtrace = 0
        for t in range(h):
            lp, rp = endpoints(block_states[t], w)
            ltrace |= lp << t
            rtrace |= rp << t
        key = (block_states[0], left_stream, right_stream)
        out = (block_states[h], ltrace, rtrace)
        prev = block_entries.get(key)
        if prev is not None and prev != out:
            raise AssertionError("ring trajectories disagree on block relation entry")
        block_entries[key] = out
        realized_streams.add((left_stream, right_stream))
        for t, x in enumerate(block_states):
            reachable_states[t].add(x)
        trajectories.append(
            {
                "global_states": tuple(states),
                "block_states": tuple(block_states),
                "left_stream": left_stream,
                "right_stream": right_stream,
                "inputs_seq": tuple(inputs_seq),
                "outputs_seq": tuple(outputs_seq),
            }
        )
    # Soundness check against the free open transducer.
    free = build_block(rule, w, h)
    for key, out in block_entries.items():
        if free.relation.get(key) != out:
            raise AssertionError("ring entry not in free open-rectangle relation")
    return {
        "rule": rule,
        "w": w,
        "h": h,
        "N": N,
        "pos": pos,
        "block_positions": block_positions,
        "cell_rules": rules,
        "initial_mode": initial_mode,
        "freeze_exterior": freeze_exterior,
        "trajectory_count": len(initial_states),
        "block_entries": block_entries,
        "block_trajectories": trajectories,
        "realized_streams": realized_streams,
        "realized_input_pairs": realized_input_pairs,
        "input_pairs_by_time": input_pairs_by_time,
        "reachable_block_states": reachable_states,
    }


def environment_report(
    rule: int,
    w: int,
    h: int,
    N: int,
    pos: int = 0,
    exterior_rule: Optional[int] = None,
    cell_rules: Optional[Sequence[int]] = None,
    initial_mode: str = "all",
    freeze_exterior: bool = False,
    check_fraction: bool = True,
) -> dict:
    """Compare environment-restricted and free transducers/quotients."""
    sim = simulate_ring(
        rule,
        w,
        h,
        N,
        pos=pos,
        exterior_rule=exterior_rule,
        cell_rules=cell_rules,
        initial_mode=initial_mode,
        freeze_exterior=freeze_exterior,
    )
    block = build_block(rule, w, h)
    entry_vals = [
        entry_port_bits(key, out, w, h)
        for key, out in sim["block_entries"].items()
    ]
    restricted_prof = rank_profile_from_entries(
        w, h, entry_vals, check_fraction=check_fraction
    )
    free_prof = rank_profile(block, check_fraction=check_fraction)
    alphabet = sorted(sim["realized_input_pairs"])
    if not alphabet:
        alphabet = [0]
    if initial_mode in ("all", "ext_zero"):
        block_init = "all"
    else:
        block_init = "zero"
    restricted_quotients = {}
    free_quotients = {}
    for fi in (False, True):
        free_quotients[fi] = build_quotient(
            rule, w, h, block_init, fi, (0, 1, 2, 3)
        )
        restricted_quotients[fi] = build_quotient(
            rule, w, h, block_init, fi, alphabet
        )
    free_counts = {fi: free_quotients[fi]["class_counts"] for fi in (False, True)}
    rest_counts = {
        fi: restricted_quotients[fi]["class_counts"] for fi in (False, True)
    }
    # Check free reachability contains ring reachability.
    free_S = free_quotients[False]["reachable_sets"]
    reach_contained = all(
        sim["reachable_block_states"][t] <= free_S[t] for t in range(h + 1)
    )
    return {
        "N": N,
        "pos": pos,
        "exterior_rule": exterior_rule,
        "cell_rules": sim["cell_rules"],
        "initial_mode": initial_mode,
        "freeze_exterior": freeze_exterior,
        "trajectory_count": sim["trajectory_count"],
        "realized_block_entries": len(sim["block_entries"]),
        "free_block_entries": 1 << (w + 2 * h),
        "realized_streams": len(sim["realized_streams"]),
        "possible_streams": 1 << (2 * h),
        "realized_input_pairs": alphabet,
        "realized_input_pair_pairs": [decode_pair(b) for b in alphabet],
        "input_pairs_by_time": [
            sorted(s) for s in sim["input_pairs_by_time"]
        ],
        "reachable_block_counts": [
            len(s) for s in sim["reachable_block_states"]
        ],
        "free_reachable_counts": [len(s) for s in free_S],
        "ring_reachable_subset_of_free": reach_contained,
        "free_rank_profile": {
            k: v["rational_rank"] for k, v in free_prof.items()
        },
        "restricted_rank_profile": {
            k: v["rational_rank"] for k, v in restricted_prof.items()
        },
        "free_class_counts": free_counts,
        "restricted_alphabet_class_counts": rest_counts,
        "free_persistent_bits": {
            fi: free_quotients[fi]["persistent_bits"] for fi in (False, True)
        },
        "restricted_alphabet_persistent_bits": {
            fi: restricted_quotients[fi]["persistent_bits"]
            for fi in (False, True)
        },
        "_sim": sim,
        "_block": block,
    }


def environment_observed_diagnostics(
    sim: dict, rule: int, w: int, h: int
) -> dict:
    """Diagnostic on environment-observed future suffixes.

    This is not claimed to be the exact minimal machine for a coupled
    environment, because future boundary streams depend on the exterior
    state; it records which free-quotient distinctions are actually exercised
    by observed ring trajectories.
    """
    # Map (t, block_state, suffix) -> future output sequence (+ terminal state).
    table: Dict[Tuple[int, int, Tuple[int, ...]], Tuple[tuple, Optional[int]]] = {}
    observed_suffixes: List[set] = [set() for _ in range(h + 1)]
    observed_states: List[set] = [set() for _ in range(h + 1)]
    for rec in sim["block_trajectories"]:
        states = rec["block_states"]
        inputs = rec["inputs_seq"]
        outputs = rec["outputs_seq"]
        for t in range(h + 1):
            suffix = inputs[t:]
            outs = outputs[t:]
            payload = states[h]
            key = (t, states[t], suffix)
            val = (outs, payload)
            prev = table.get(key)
            if prev is not None and prev != val:
                raise AssertionError(
                    "observed environment behavior inconsistent for state/suffix"
                )
            table[key] = val
            observed_suffixes[t].add(suffix)
            observed_states[t].add(states[t])
    # Compare with the free all-input quotient, final interior returned.
    q = build_quotient(rule, w, h, "all", True, (0, 1, 2, 3))
    conflicts = 0
    checked_pairs = 0
    for t in range(h + 1):
        states = sorted(observed_states[t])
        suffixes = sorted(observed_suffixes[t])
        for i in range(len(states)):
            for j in range(i + 1, len(states)):
                x1, x2 = states[i], states[j]
                c1 = q["class_of"][t][x1]
                c2 = q["class_of"][t][x2]
                if c1 == c2:
                    # Same free class must agree on every suffix.
                    for suf in suffixes:
                        v1 = table.get((t, x1, suf))
                        v2 = table.get((t, x2, suf))
                        if v1 is not None and v2 is not None and v1 != v2:
                            conflicts += 1
                            break
                else:
                    # Different free classes: record whether any observed
                    # shared suffix actually separates them.
                    checked_pairs += 1
    return {
        "observed_states_per_layer": [len(s) for s in observed_states],
        "observed_suffixes_per_layer": [len(s) for s in observed_suffixes],
        "free_class_conflicts_on_observed_suffixes": conflicts,
        "cross_class_state_pairs_observed": checked_pairs,
        "note": (
            "Diagnostic only: coupled-environment future streams depend on "
            "exterior state, so this is not an exact environment-aware "
            "quotient. The free-boundary quotient is sound for every "
            "environment but is worst-case over all 4^h streams."
        ),
    }
