"""Exact finite boundary processes for open-loop and feedback-coupled CA blocks.

Two process kinds are implemented:

* ``BoundaryAutomaton``: a layered finite automaton whose accepted length-h
  words are the allowed boundary-input streams.  States are generator states
  (possibly hidden initial state), edges are labelled by boundary codes
  ``b = 2*L + R in {0,1,2,3}``, and accepted paths select the exact language.
  This covers constant/all-0/all-1 streams, parity-constrained streams,
  periodic-phase streams, autonomous exterior CA embeddings and arbitrary
  small finite languages.
* ``FeedbackRingProcess``: a block of width ``w`` embedded in a ring of size
  ``N`` whose exterior cells react to the block's emitted endpoint pair.  The
  boundary input at time ``t`` is read from the exterior cells immediately
  left and right of the block.  Initial exterior/global configurations are
  enumerated explicitly and the environment transition depends on the
  replacement's endpoint interface output, so coupled product verification is
  mandatory.

All quantities are exact integers; no floating point is used.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.contextual_ca import core


def ceil_log2(n: int) -> int:
    if n <= 0:
        raise ValueError("n must be positive")
    return core.ceil_log2(n)


# ---------------------------------------------------------------------------
# Layered boundary automaton
# ---------------------------------------------------------------------------


@dataclass
class BoundaryAutomaton:
    name: str
    family: str
    h: int
    layer_states: Tuple[Tuple[int, ...], ...]
    initial_states: Tuple[int, ...]
    accepting_states: Tuple[int, ...]
    transitions: Tuple[Dict[Tuple[int, int], Tuple[int, ...]], ...]
    alphabet: Tuple[int, ...]
    description: Dict[str, object] = field(default_factory=dict)

    def layer_outgoing(self, t: int) -> Dict[int, List[Tuple[int, int]]]:
        """Outgoing ``(label, next_state)`` edges grouped by source state."""
        out: Dict[int, List[Tuple[int, int]]] = {q: [] for q in self.layer_states[t]}
        for (q, b), nexts in sorted(self.transitions[t].items()):
            for qn in nexts:
                out.setdefault(q, []).append((int(b), int(qn)))
        return out

    def paths(self) -> List[Tuple[int, Tuple[int, ...]]]:
        """Enumerate every accepted path as ``(initial_state, word)``.

        Multiplicity from different hidden generator initial states is kept;
        two initial states yielding the same word produce two paths.
        """
        out: List[Tuple[int, Tuple[int, ...]]] = []
        outgoing = [self.layer_outgoing(t) for t in range(self.h)]
        accepting = set(self.accepting_states)

        def rec(t: int, q: int, init: int, word: List[int]) -> None:
            if t == self.h:
                if q in accepting:
                    out.append((init, tuple(word)))
                return
            for b, qn in outgoing[t].get(q, ()):
                word.append(b)
                rec(t + 1, qn, init, word)
                word.pop()

        for q0 in self.initial_states:
            rec(0, int(q0), int(q0), [])
        return sorted(out)

    def allowed_words(self) -> Tuple[Tuple[int, ...], ...]:
        return tuple(sorted({word for _, word in self.paths()}))

    def per_time_alphabets(self) -> Tuple[Tuple[int, ...], ...]:
        words = self.allowed_words()
        if not words:
            raise ValueError(f"boundary automaton {self.name!r} has no accepted words")
        return tuple(
            tuple(sorted({int(word[t]) for word in words})) for t in range(self.h)
        )

    def word_count(self) -> int:
        return len(self.allowed_words())

    def path_count(self) -> int:
        return len(self.paths())

    def accounting(self) -> dict:
        paths = self.paths()
        words = self.allowed_words()
        layer_state_counts = [len(s) for s in self.layer_states]
        max_states = max(layer_state_counts)
        initial_count = len(self.initial_states)
        accepting_count = len(self.accepting_states)
        edges = 0
        table_bits = 0
        edges_by_layer = []
        for t in range(self.h):
            e_t = sum(len(nexts) for nexts in self.transitions[t].values())
            edges_t = e_t
            edges += edges_t
            edges_by_layer.append(edges_t)
            target_bits = ceil_log2(max(1, len(self.layer_states[t + 1])))
            table_bits += edges_t * (2 + target_bits)
        alphabets = self.per_time_alphabets()
        return {
            "family": self.family,
            "name": self.name,
            "horizon": self.h,
            "declared_alphabet": list(self.alphabet),
            "per_time_alphabets": [list(a) for a in alphabets],
            "layer_state_counts": layer_state_counts,
            "max_layer_states": max_states,
            "process_online_state_bits": ceil_log2(max_states),
            "process_initial_state_count": initial_count,
            "process_hidden_initial_bits": ceil_log2(initial_count),
            "process_accepting_state_count": accepting_count,
            "process_path_count": len(paths),
            "process_unique_word_count": len(words),
            "process_transition_edges": edges,
            "process_transition_edges_by_layer": edges_by_layer,
            "process_transition_table_bits": table_bits,
            "per_time_alphabet_schedule_bits": 4 * self.h,
            "accounting_note": (
                "process state bits are the hidden/predictive boundary-process state, "
                "not charged to the region; transition table bits are raw labelled edges "
                "(2 label bits + target index bits)"
            ),
        }

    def summary(self, include_description: bool = True) -> dict:
        out = {
            "name": self.name,
            "family": self.family,
            "h": self.h,
            "alphabet": list(self.alphabet),
            "per_time_alphabets": [list(a) for a in self.per_time_alphabets()],
            "word_count": self.word_count(),
            "path_count": self.path_count(),
        }
        if include_description:
            out["description"] = dict(self.description)
        return out


def constant_streams(name: str, alphabet: Sequence[int], h: int) -> BoundaryAutomaton:
    """Only constant streams ``b^h`` for ``b in alphabet`` (all-0 / all-1)."""
    alpha = tuple(sorted({int(b) for b in alphabet}))
    if not alpha or any(b < 0 or b > 3 for b in alpha):
        raise ValueError("alphabet must be a nonempty subset of 0..3")
    layer_states = tuple(tuple(alpha) for _ in range(h + 1))
    transitions = tuple(
        {(q, q): (q,) for q in alpha}
        for _ in range(h)
    )
    return BoundaryAutomaton(
        name=name,
        family="constant_streams",
        h=h,
        layer_states=layer_states,
        initial_states=alpha,
        accepting_states=alpha,
        transitions=transitions,
        alphabet=alpha,
        description={
            "family": "constant_streams",
            "allowed_rule": "w_t = b for all t, b fixed at initial generator state",
            "hidden_initial_states": list(alpha),
            "per_time_alphabet_equals_declared": True,
        },
    )


def parity_streams(
    name: str, alphabet: Sequence[int], h: int, parity: int = 0
) -> BoundaryAutomaton:
    """Streams over ``alphabet`` with XOR of boundary-code LSBs equal ``parity``.

    For ``b = 2*L + R`` the LSB is ``R``, so this is even/odd parity on the
    right boundary cell (equivalently ``sum(b) mod 2`` since codes are 0..3).
    Generator state is the parity accumulator; initial parity is 0.
    """
    alpha = tuple(sorted({int(b) for b in alphabet}))
    if not alpha or any(b < 0 or b > 3 for b in alpha):
        raise ValueError("alphabet must be a nonempty subset of 0..3")
    parity = int(parity) & 1
    layer_states = tuple((0, 1) for _ in range(h + 1))
    transitions = tuple(
        {(p, b): ((p ^ (b & 1)),) for p in (0, 1) for b in alpha}
        for _ in range(h)
    )
    return BoundaryAutomaton(
        name=name,
        family="parity_streams",
        h=h,
        layer_states=layer_states,
        initial_states=(0,),
        accepting_states=(parity,),
        transitions=transitions,
        alphabet=alpha,
        description={
            "family": "parity_streams",
            "constraint": "xor_{t} (b_t & 1) == parity",
            "parity": parity,
            "initial_parity_state": 0,
        },
    )


def periodic_phase_streams(
    name: str, pattern: Sequence[int], h: int
) -> BoundaryAutomaton:
    """All cyclic shifts of periodic ``pattern`` (hidden initial phase)."""
    pat = tuple(int(b) for b in pattern)
    if not pat or any(b < 0 or b > 3 for b in pat):
        raise ValueError("pattern must be a nonempty sequence of codes 0..3")
    p = len(pat)
    alpha = tuple(sorted(set(pat)))
    layer_states = tuple(tuple(range(p)) for _ in range(h + 1))
    transitions = tuple(
        {(s, pat[s]): (((s + 1) % p),) for s in range(p)}
        for _ in range(h)
    )
    return BoundaryAutomaton(
        name=name,
        family="periodic_phase_streams",
        h=h,
        layer_states=layer_states,
        initial_states=tuple(range(p)),
        accepting_states=tuple(range(p)),
        transitions=transitions,
        alphabet=alpha,
        description={
            "family": "periodic_phase_streams",
            "pattern": list(pat),
            "period": p,
            "hidden_initial_phases": list(range(p)),
        },
    )


def autonomous_exterior_ca(
    name: str,
    exterior_rules: Sequence[int] | int,
    m: int,
    h: int,
    *,
    mode: str = "periodic_cycle",
    freeze: int = 0,
) -> BoundaryAutomaton:
    """Autonomous exterior CA with hidden initial exterior configuration.

    ``m`` exterior cells evolve independently of the block.  For
    ``mode='periodic_cycle'`` the exterior cells form an ``m``-cycle with
    wrap-around neighbours.  For ``mode='frozen_block'`` they form a path whose
    block-facing ends see the constant cell value ``freeze`` (0 or 1).  The
    boundary pair emitted at time ``t`` is ``2*e_{m-1} + e_0``, i.e. the left
    and right cells adjacent to the block in ring order.  Every one of the
    ``2^m`` initial exterior configurations is a hidden generator initial
    state.
    """
    if m <= 0:
        raise ValueError("m must be positive")
    if isinstance(exterior_rules, int):
        rules = tuple([int(exterior_rules)] * m)
    else:
        rules = tuple(int(r) for r in exterior_rules)
    if len(rules) != m:
        raise ValueError("exterior_rules must be an int or a sequence of length m")
    if any(r < 0 or r > 255 for r in rules):
        raise ValueError("elementary CA rules must be in 0..255")
    if mode == "periodic_cycle":
        def step(e: int) -> int:
            ne = 0
            for i in range(m):
                left = core.bit(e, (i - 1) % m)
                center = core.bit(e, i)
                right = core.bit(e, (i + 1) % m)
                y = core.rule_bit(rules[i], left, center, right)
                ne |= y << i
            return ne
    elif mode == "frozen_block":
        freeze = 1 if int(freeze) else 0
        def step(e: int) -> int:
            ne = 0
            for i in range(m):
                left = freeze if i == 0 else core.bit(e, i - 1)
                center = core.bit(e, i)
                right = freeze if i == m - 1 else core.bit(e, i + 1)
                y = core.rule_bit(rules[i], left, center, right)
                ne |= y << i
            return ne
    else:
        raise KeyError(f"unknown autonomous exterior mode {mode!r}")
    states = tuple(range(1 << m))
    layer_states = tuple(states for _ in range(h + 1))
    transitions = []
    for t in range(h):
        tab: Dict[Tuple[int, int], Tuple[int, ...]] = {}
        for e in states:
            b = (core.bit(e, m - 1) << 1) | core.bit(e, 0)
            tab[(e, b)] = (step(e),)
        transitions.append(tab)
    alphabet = tuple(sorted({b for tab in transitions for (_, b) in tab}))
    if not alphabet:
        alphabet = tuple(sorted({
            (core.bit(e, m - 1) << 1) | core.bit(e, 0) for e in states
        }))
    return BoundaryAutomaton(
        name=name,
        family="autonomous_exterior_ca",
        h=h,
        layer_states=layer_states,
        initial_states=states,
        accepting_states=states,
        transitions=tuple(transitions),
        alphabet=alphabet,
        description={
            "family": "autonomous_exterior_ca",
            "mode": mode,
            "m": m,
            "exterior_rules": list(rules),
            "freeze": freeze,
            "boundary_formula": "b_t = 2*e_{m-1} + e_0",
            "hidden_initial_exterior_configs": len(states),
        },
    )


def cartesian_alphabet_automaton(
    name: str, alphabets_by_time: Sequence[Sequence[int]], h: int
) -> BoundaryAutomaton:
    """Robust alphabet abstraction: any combination of per-time alphabets."""
    if len(alphabets_by_time) != h:
        raise ValueError("need one alphabet per layer")
    alphas = [tuple(sorted({int(b) for b in a})) for a in alphabets_by_time]
    if any(not a for a in alphas):
        raise ValueError("empty per-time alphabet")
    layer_states = tuple((0,) for _ in range(h + 1))
    transitions = tuple(
        {(0, b): (0,) for b in alphas[t]}
        for t in range(h)
    )
    union = tuple(sorted({b for a in alphas for b in a}))
    return BoundaryAutomaton(
        name=name,
        family="robust_alphabet_cartesian",
        h=h,
        layer_states=layer_states,
        initial_states=(0,),
        accepting_states=(0,),
        transitions=transitions,
        alphabet=union,
        description={
            "family": "robust_alphabet_cartesian",
            "per_time_alphabets": [list(a) for a in alphas],
            "allowed_rule": "all Cartesian products of per-time alphabets",
        },
    )


def word_language_automaton(
    name: str, words: Sequence[Sequence[int]], h: int
) -> BoundaryAutomaton:
    """Explicit finite language via a layered prefix trie."""
    word_tuples = tuple(sorted({tuple(int(b) for b in w) for w in words}))
    if not word_tuples:
        raise ValueError("word language must be nonempty")
    if any(len(w) != h for w in word_tuples):
        raise ValueError("every word must have length h")
    if any(b < 0 or b > 3 for w in word_tuples for b in w):
        raise ValueError("boundary codes must be in 0..3")
    prefixes_by_layer: List[List[Tuple[int, ...]]] = []
    for t in range(h + 1):
        prefixes = sorted({w[:t] for w in word_tuples})
        prefixes_by_layer.append(prefixes)
    id_of = [
        {prefix: i for i, prefix in enumerate(prefixes_by_layer[t])}
        for t in range(h + 1)
    ]
    transitions = []
    for t in range(h):
        tab: Dict[Tuple[int, int], Tuple[int, ...]] = {}
        for prefix in prefixes_by_layer[t]:
            q = id_of[t][prefix]
            for w in word_tuples:
                if w[:t] == prefix and len(w) > t:
                    b = w[t]
                    qn = id_of[t + 1][w[: t + 1]]
                    tab[(q, b)] = (qn,)
        transitions.append(tab)
    layer_states = tuple(tuple(range(len(p))) for p in prefixes_by_layer)
    alphabet = tuple(sorted({b for w in word_tuples for b in w}))
    return BoundaryAutomaton(
        name=name,
        family="finite_language",
        h=h,
        layer_states=layer_states,
        initial_states=(id_of[0][()],),
        accepting_states=tuple(id_of[h][w] for w in word_tuples),
        transitions=tuple(transitions),
        alphabet=alphabet,
        description={
            "family": "finite_language",
            "explicit_word_count": len(word_tuples),
        },
    )


# ---------------------------------------------------------------------------
# Feedback-coupled ring process
# ---------------------------------------------------------------------------


@dataclass
class FeedbackRingProcess:
    name: str
    family: str
    rule: int
    w: int
    h: int
    N: int
    pos: int
    initial_mode: str
    cell_rules: Tuple[int, ...]
    block_positions: Tuple[int, ...]
    exterior_positions: Tuple[int, ...]
    initial_globals: Tuple[int, ...]
    description: Dict[str, object] = field(default_factory=dict)

    @property
    def m(self) -> int:
        return self.N - self.w

    def exterior_mask(self) -> int:
        mask = 0
        for c in self.exterior_positions:
            mask |= 1 << c
        return mask


def feedback_ring_process(
    name: str,
    rule: int,
    w: int,
    h: int,
    N: int,
    *,
    pos: int = 0,
    exterior_rules: Optional[Sequence[int]] = None,
    initial_mode: str = "all",
    family: str = "feedback_ring",
) -> FeedbackRingProcess:
    if N <= w:
        raise ValueError("ring needs at least one exterior cell")
    if w <= 0:
        raise ValueError("w must be positive")
    block_positions = tuple(((pos + i) % N) for i in range(w))
    block_set = set(block_positions)
    exterior_positions = tuple(((pos + w + k) % N) for k in range(N - w))
    cell_rules = [int(rule)] * N
    homogeneous = exterior_rules is None
    if exterior_rules is not None:
        ext_rules = [int(r) for r in exterior_rules]
        if len(ext_rules) != N - w:
            raise ValueError("exterior_rules must have length N-w")
        for p, r in zip(exterior_positions, ext_rules):
            cell_rules[p] = r
    initial_globals = tuple(
        sorted(core.ring_initial_globals(N, block_positions, initial_mode))
    )
    return FeedbackRingProcess(
        name=name,
        family=family,
        rule=int(rule),
        w=w,
        h=h,
        N=N,
        pos=pos,
        initial_mode=initial_mode,
        cell_rules=tuple(cell_rules),
        block_positions=block_positions,
        exterior_positions=exterior_positions,
        initial_globals=initial_globals,
        description={
            "family": family,
            "rule": int(rule),
            "w": w,
            "h": h,
            "N": N,
            "pos": pos,
            "m": N - w,
            "homogeneous_exterior": homogeneous,
            "cell_rules": list(cell_rules),
            "block_positions": list(block_positions),
            "exterior_positions": list(exterior_positions),
            "initial_mode": initial_mode,
            "joint_initial_count": len(initial_globals),
        },
    )


def feedback_ring_rows(process: FeedbackRingProcess) -> List[dict]:
    """Exact joint region trajectories for every initial global configuration."""
    block_set = set(process.block_positions)
    rows: List[dict] = []
    for g0 in process.initial_globals:
        g = int(g0)
        block_states: List[int] = []
        inputs: List[int] = []
        for t in range(process.h + 1):
            block_states.append(core.extract_positions(g, process.block_positions))
            if t < process.h:
                L = core.bit(g, (process.pos - 1) % process.N)
                R = core.bit(g, (process.pos + process.w) % process.N)
                inputs.append((L << 1) | R)
                g = core.ring_step_global(
                    g, process.N, list(process.cell_rules), block_set
                )
        rows.append({
            "initial_global": int(g0),
            "initial_block": int(block_states[0]),
            "block_states": block_states,
            "inputs": inputs,
        })
    return rows


def feedback_ring_trajectories(
    process: FeedbackRingProcess,
) -> Tuple[Tuple[Tuple[int, ...], Tuple[int, ...]], ...]:
    rows = feedback_ring_rows(process)
    return tuple(sorted({
        (tuple(row["block_states"]), tuple(row["inputs"])) for row in rows
    }))


def feedback_ring_accounting(process: FeedbackRingProcess) -> dict:
    ext_mask = process.exterior_mask()
    distinct_initial_ext = sorted({
        int(g) & ext_mask for g in process.initial_globals
    })
    m = process.m
    # Raw local-rule description: 8 bits per exterior cell rule.
    raw_rule_bits = 8 * m
    homogeneous_rule_bits = 8 if process.description.get("homogeneous_exterior") else raw_rule_bits
    return {
        "family": process.family,
        "name": process.name,
        "ring_size": process.N,
        "block_width": process.w,
        "exterior_cells": m,
        "block_positions": list(process.block_positions),
        "exterior_positions": list(process.exterior_positions),
        "cell_rules": list(process.cell_rules),
        "initial_mode": process.initial_mode,
        "joint_initial_global_count": len(process.initial_globals),
        "distinct_initial_exterior_config_count": len(distinct_initial_ext),
        "process_online_state_bits": m,
        "process_hidden_initial_bits": ceil_log2(len(distinct_initial_ext)),
        "exterior_rule_description_bits_raw": raw_rule_bits,
        "exterior_rule_description_bits_homogeneous_compressed": homogeneous_rule_bits,
        "exterior_runtime_cell_evals_per_step": m,
        "full_system_state_bits_block_plus_exterior": process.w + m,
        "accounting_note": (
            "exterior state bits are the hidden/ongoing environment state; "
            "homogeneous rings may compress the m identical 8-bit rule entries to 8 bits"
        ),
    }
