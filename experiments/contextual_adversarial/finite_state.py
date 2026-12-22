"""Independent finite-state contextual quotient checker (Round 3, lane 7).

Definitions used here are stated explicitly and are self-contained.

Models
------
Moore machine R = (X, Sigma, delta, lambda): X finite states, Sigma finite
input alphabet, delta(x, a) next state, lambda(x) raw external output.
Mealy machine R = (X, Sigma, delta, lambda): lambda(x, a) is the output on
taking input a in state x.

Open-loop environment context E = (Sigma_E, obs, X0, H):
- Sigma_E subseteq Sigma is the set of environment-supplied input symbols;
- obs maps raw outputs to the externally observed label;
- X0 subseteq X is the initial-state set;
- H is the horizon in input steps (None = infinite).

Contextual residual equivalence: two reachable states are equivalent iff all
externally observed output traces coincide for all words over Sigma_E up to
horizon H.  For deterministic machines this is exactly ordinary partition
refinement (Moore/Mealy) of the projected machine restricted to reachable
states.  The number of classes is the minimal state count of a quotient
replacement; persistent bits = ceil(log2 classes).

The checker implements a second, independent pair-marking minimiser to
cross-check full-context ordinary minimisation, and computes empty-context
and full-context limits on bounded exhaustive suites.
"""

from __future__ import annotations

from collections import deque
from itertools import product
from math import ceil
from typing import Callable, Dict, Hashable, Iterable, List, Optional, Sequence, Tuple


def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


class MooreMachine:
    def __init__(
        self,
        states: Sequence[int],
        alphabet: Sequence[Hashable],
        delta: Dict[Tuple[int, Hashable], int],
        output: Dict[int, Hashable],
        initial: Sequence[int],
    ) -> None:
        self.states = tuple(sorted(states))
        self.alphabet = tuple(alphabet)
        self.delta = dict(delta)
        self.output = dict(output)
        self.initial = tuple(sorted(set(initial)))
        for s in self.states:
            if s not in self.output:
                raise ValueError(f"missing output for state {s}")
        for s in self.states:
            for a in self.alphabet:
                if (s, a) not in self.delta:
                    raise ValueError(f"missing transition {s},{a}")
                if self.delta[(s, a)] not in self.states:
                    raise ValueError("transition leaves state set")


class MealyMachine:
    def __init__(
        self,
        states: Sequence[int],
        alphabet: Sequence[Hashable],
        delta: Dict[Tuple[int, Hashable], int],
        output: Dict[Tuple[int, Hashable], Hashable],
        initial: Sequence[int],
    ) -> None:
        self.states = tuple(sorted(states))
        self.alphabet = tuple(alphabet)
        self.delta = dict(delta)
        self.output = dict(output)
        self.initial = tuple(sorted(set(initial)))
        for s in self.states:
            for a in self.alphabet:
                if (s, a) not in self.delta:
                    raise ValueError(f"missing transition {s},{a}")
                if self.delta[(s, a)] not in self.states:
                    raise ValueError("transition leaves state set")
                if (s, a) not in self.output:
                    raise ValueError(f"missing Mealy output {s},{a}")


def reachable_moore(
    machine: MooreMachine,
    alphabet: Sequence[Hashable],
    initial: Sequence[int],
) -> Tuple[int, ...]:
    init = tuple(sorted(set(initial)))
    for s in init:
        if s not in machine.states:
            raise ValueError("initial state outside state set")
    seen = set(init)
    queue = deque(init)
    while queue:
        s = queue.popleft()
        for a in alphabet:
            t = machine.delta[(s, a)]
            if t not in seen:
                seen.add(t)
                queue.append(t)
    return tuple(sorted(seen))


def reachable_mealy(
    machine: MealyMachine,
    alphabet: Sequence[Hashable],
    initial: Sequence[int],
) -> Tuple[int, ...]:
    init = tuple(sorted(set(initial)))
    for s in init:
        if s not in machine.states:
            raise ValueError("initial state outside state set")
    seen = set(init)
    queue = deque(init)
    while queue:
        s = queue.popleft()
        for a in alphabet:
            t = machine.delta[(s, a)]
            if t not in seen:
                seen.add(t)
                queue.append(t)
    return tuple(sorted(seen))


def _canonical_blocks(blocks: Iterable[Iterable[int]]) -> Tuple[Tuple[int, ...], ...]:
    return tuple(
        sorted((tuple(sorted(b)) for b in blocks if b), key=lambda b: b[0])
    )


def _refine(
    states: Sequence[int],
    signature: Callable[[int, Dict[int, int]], Hashable],
    rounds: Optional[int],
) -> Tuple[Tuple[int, ...], ...]:
    """Refine a partition by within-block signatures; stable and bounded.

    ``rounds=None`` refines to the fixed point; an integer runs at most that
    many refinement rounds (stopping early if stable).  Comparing the number
    of blocks, not arbitrary label IDs, avoids label-permutation loops.
    """
    blocks = _canonical_blocks([states])
    step = 0
    while rounds is None or step < rounds:
        step += 1
        block_of: Dict[int, int] = {}
        for i, block in enumerate(blocks):
            for s in block:
                block_of[s] = i
        new_blocks: List[Tuple[int, ...]] = []
        for block in blocks:
            groups: Dict[Hashable, List[int]] = {}
            for s in block:
                sig = signature(s, block_of)
                groups.setdefault(sig, []).append(s)
            for group in sorted(groups.values(), key=lambda g: min(g)):
                new_blocks.append(tuple(sorted(group)))
        new_blocks = list(_canonical_blocks(new_blocks))
        if len(new_blocks) == len(blocks):
            blocks = tuple(new_blocks)
            break
        blocks = tuple(new_blocks)
    return blocks


def _blocks_to_result(
    blocks: Sequence[Sequence[int]],
    reach: Sequence[int],
    alphabet: Sequence[Hashable],
    machine: object,
    congruence_check: bool,
) -> dict:
    block_of: Dict[int, int] = {}
    for i, block in enumerate(blocks):
        for s in block:
            block_of[s] = i
    congruence = True
    if congruence_check:
        seen: Dict[Tuple[int, Hashable], int] = {}
        for s in reach:
            for a in alphabet:
                key = (block_of[s], a)
                nxt = block_of[machine.delta[(s, a)]]
                if key in seen and seen[key] != nxt:
                    congruence = False
                seen[key] = nxt
    return {
        "reachable": tuple(reach),
        "blocks": tuple(tuple(b) for b in blocks),
        "block_of": block_of,
        "classes": len(blocks),
        "bits": ceil_log2(len(blocks)),
        "congruence": congruence,
    }


def moore_contextual_partition(
    machine: MooreMachine,
    alphabet: Optional[Sequence[Hashable]] = None,
    obs: Optional[Callable[[Hashable], Hashable]] = None,
    initial: Optional[Sequence[int]] = None,
    horizon: Optional[int] = None,
) -> dict:
    alph = tuple(machine.alphabet if alphabet is None else alphabet)
    obs_fn = (lambda y: y) if obs is None else obs
    init = machine.initial if initial is None else tuple(initial)
    reach = reachable_moore(machine, alph, init)
    if not reach:
        return {
            "reachable": tuple(),
            "blocks": tuple(),
            "block_of": {},
            "classes": 0,
            "bits": 0,
            "congruence": True,
        }
    rounds = None if horizon is None else horizon + 1

    def signature(s: int, block_of: Dict[int, int]) -> Hashable:
        return (
            obs_fn(machine.output[s]),
            tuple(block_of[machine.delta[(s, a)]] for a in alph),
        )

    blocks = _refine(reach, signature, rounds)
    return _blocks_to_result(
        blocks,
        reach,
        alph,
        machine,
        congruence_check=(horizon is None),
    )


def mealy_contextual_partition(
    machine: MealyMachine,
    alphabet: Optional[Sequence[Hashable]] = None,
    obs: Optional[Callable[[Hashable], Hashable]] = None,
    initial: Optional[Sequence[int]] = None,
    horizon: Optional[int] = None,
) -> dict:
    alph = tuple(machine.alphabet if alphabet is None else alphabet)
    obs_fn = (lambda y: y) if obs is None else obs
    init = machine.initial if initial is None else tuple(initial)
    reach = reachable_mealy(machine, alph, init)
    if not reach:
        return {
            "reachable": tuple(),
            "blocks": tuple(),
            "block_of": {},
            "classes": 0,
            "bits": 0,
            "congruence": True,
        }
    rounds = None if horizon is None else horizon

    def signature(s: int, block_of: Dict[int, int]) -> Hashable:
        return tuple(
            (a, obs_fn(machine.output[(s, a)]), block_of[machine.delta[(s, a)]])
            for a in alph
        )

    blocks = _refine(reach, signature, rounds)
    return _blocks_to_result(
        blocks,
        reach,
        alph,
        machine,
        congruence_check=(horizon is None),
    )


# ---------------------------------------------------------------------------
# Independent pair-marking minimiser (cross-check for full-context limit)


def _classes_from_unmarked(
    reach: Sequence[int], marked: set
) -> Tuple[Tuple[int, ...], ...]:
    classes: List[List[int]] = []
    for s in reach:
        placed = False
        for cl in classes:
            rep = cl[0]
            pair = (rep, s) if rep <= s else (s, rep)
            if pair not in marked:
                cl.append(s)
                placed = True
                break
        if not placed:
            classes.append([s])
    for i, cl in enumerate(classes):
        for x in cl:
            for y in cl:
                if x < y and (x, y) in marked:
                    raise AssertionError("pair-marking relation not transitive")
    for i in range(len(classes)):
        for j in range(i + 1, len(classes)):
            x, y = classes[i][0], classes[j][0]
            if (min(x, y), max(x, y)) not in marked:
                raise AssertionError("distinct classes not distinguished")
    return _canonical_blocks(classes)


def moore_pair_marking(
    machine: MooreMachine,
    alphabet: Optional[Sequence[Hashable]] = None,
    obs: Optional[Callable[[Hashable], Hashable]] = None,
    initial: Optional[Sequence[int]] = None,
) -> dict:
    alph = tuple(machine.alphabet if alphabet is None else alphabet)
    obs_fn = (lambda y: y) if obs is None else obs
    init = machine.initial if initial is None else tuple(initial)
    reach = reachable_moore(machine, alph, init)
    marked = set()
    for i, s in enumerate(reach):
        for t in reach[i + 1 :]:
            if obs_fn(machine.output[s]) != obs_fn(machine.output[t]):
                marked.add((s, t))
    changed = True
    while changed:
        changed = False
        for i, s in enumerate(reach):
            for t in reach[i + 1 :]:
                if (s, t) in marked:
                    continue
                for a in alph:
                    ps = machine.delta[(s, a)]
                    pt = machine.delta[(t, a)]
                    if ps == pt:
                        continue
                    pair = (min(ps, pt), max(ps, pt))
                    if pair in marked:
                        marked.add((s, t))
                        changed = True
                        break
    blocks = _classes_from_unmarked(reach, marked)
    return {
        "reachable": reach,
        "blocks": blocks,
        "classes": len(blocks),
        "bits": ceil_log2(len(blocks)),
    }


def mealy_pair_marking(
    machine: MealyMachine,
    alphabet: Optional[Sequence[Hashable]] = None,
    obs: Optional[Callable[[Hashable], Hashable]] = None,
    initial: Optional[Sequence[int]] = None,
) -> dict:
    alph = tuple(machine.alphabet if alphabet is None else alphabet)
    obs_fn = (lambda y: y) if obs is None else obs
    init = machine.initial if initial is None else tuple(initial)
    reach = reachable_mealy(machine, alph, init)
    marked = set()
    for i, s in enumerate(reach):
        for t in reach[i + 1 :]:
            for a in alph:
                if obs_fn(machine.output[(s, a)]) != obs_fn(machine.output[(t, a)]):
                    marked.add((s, t))
                    break
    changed = True
    while changed:
        changed = False
        for i, s in enumerate(reach):
            for t in reach[i + 1 :]:
                if (s, t) in marked:
                    continue
                for a in alph:
                    ps = machine.delta[(s, a)]
                    pt = machine.delta[(t, a)]
                    if ps == pt:
                        continue
                    pair = (min(ps, pt), max(ps, pt))
                    if pair in marked:
                        marked.add((s, t))
                        changed = True
                        break
    blocks = _classes_from_unmarked(reach, marked)
    return {
        "reachable": reach,
        "blocks": blocks,
        "classes": len(blocks),
        "bits": ceil_log2(len(blocks)),
    }


# ---------------------------------------------------------------------------
# Concrete witnesses and limits


def minimal_context_vs_ordinary_mealy():
    """Smallest Mealy witness: contextual < ordinary on the same reachable set."""
    machine = MealyMachine(
        states=(0, 1),
        alphabet=("a", "b"),
        delta={(0, "a"): 1, (1, "a"): 0, (0, "b"): 0, (1, "b"): 1},
        output={(0, "a"): 0, (1, "a"): 0, (0, "b"): 0, (1, "b"): 1},
        initial=(0,),
    )
    full = mealy_contextual_partition(machine)
    restricted = mealy_contextual_partition(machine, alphabet=("a",))
    ordinary = mealy_pair_marking(machine)
    # Explicit 1-state replacement for the restricted {a} behavior.
    replacement = MealyMachine(
        states=(0,),
        alphabet=("a",),
        delta={(0, "a"): 0},
        output={(0, "a"): 0},
        initial=(0,),
    )

    def trace(mach: MealyMachine, word: Tuple[str, ...], start: int = 0):
        s = start
        out = []
        for a in word:
            out.append(mach.output[(s, a)])
            s = mach.delta[(s, a)]
        return tuple(out)

    words = [w for L in range(0, 5) for w in product(("a",), repeat=L)]
    replacement_checks = []
    for start in machine.states:
        for word in words:
            replacement_checks.append(
                trace(machine, word, start) == trace(replacement, word, 0)
            )
    return {
        "witness": "2-state Mealy, alphabet {a,b}, restrict context to {a}",
        "full_ordinary_classes": ordinary["classes"],
        "full_ordinary_bits": ordinary["bits"],
        "full_context_partition_classes": full["classes"],
        "reachable_under_restricted_alphabet": restricted["reachable"],
        "restricted_context_classes": restricted["classes"],
        "restricted_context_bits": restricted["bits"],
        "replacement_one_state_outputs_on_a": 0,
        "replacement_matches_all_words_len_le_4": all(replacement_checks),
        "explanation": (
            "Ordinary minimisation distinguishes states 0,1 by output on b; "
            "the environment supplies only a, where every output is 0. "
            "This is standard constrained-input automaton minimisation; "
            "reachable-state restriction does not explain it because both "
            "states are reachable under {a}."
        ),
    }


def observation_filter_witness():
    """3-state Moore witness where output-filter coarsening merges states."""
    machine = MooreMachine(
        states=(0, 1, 2),
        alphabet=("a",),
        delta={(s, "a"): s for s in (0, 1, 2)},
        output={0: 0, 1: 1, 2: 2},
        initial=(0, 1, 2),
    )
    full = moore_contextual_partition(machine)
    obs = lambda y: "u" if y in (0, 1) else "v"
    filtered = moore_contextual_partition(machine, obs=obs)
    return {
        "witness": "3-state identity Moore machine, filter 0,1->u and 2->v",
        "full_ordinary_classes": full["classes"],
        "filtered_classes": filtered["classes"],
        "filtered_bits": filtered["bits"],
        "reachable": filtered["reachable"],
        "explanation": (
            "All states are reachable; the reduction is exactly ordinary "
            "minimisation after output coarsening (partial observation)."
        ),
    }


def empty_and_full_context_limits():
    """On one machine: empty observation gives bits 0; full recovers ordinary."""
    machine = MooreMachine(
        states=(0, 1, 2),
        alphabet=("a",),
        delta={(0, "a"): 1, (1, "a"): 2, (2, "a"): 2},
        output={0: 0, 1: 0, 2: 1},
        initial=(0,),
    )
    full = moore_contextual_partition(machine)
    ordinary = moore_pair_marking(machine)
    empty = moore_contextual_partition(machine, obs=lambda y: None)
    return {
        "full_context_classes": full["classes"],
        "full_ordinary_classes": ordinary["classes"],
        "empty_observation_classes": empty["classes"],
        "empty_observation_bits": empty["bits"],
        "empty_state_count_interval": (1, 1),
        "note": (
            "Empty-observation cost is 0 only in persistent bits; the minimal "
            "realisation still has 1 class/state, not 0 states."
        ),
    }


def verify_limits_and_monotonicity_exhaustive():
    """Bounded exhaustive checks over all 2-state machines on {a,b}, {0,1}."""
    counts = {
        "moore_machines": 0,
        "moore_full_limit_checks": 0,
        "moore_empty_limit_checks": 0,
        "moore_context_le_ordinary_checks": 0,
        "moore_monotonicity_pairs_checked": 0,
        "moore_monotonicity_failures": 0,
        "mealy_machines": 0,
        "mealy_full_limit_checks": 0,
        "mealy_empty_limit_checks": 0,
        "mealy_context_le_ordinary_checks": 0,
    }
    alphabet = ("a", "b")
    initial_sets = [(0,), (1,), (0, 1)]
    alphabet_subsets = [("a",), ("b",), ("a", "b")]
    obs_kinds = ("none", "full")
    horizons = (1, None)

    def obs_value(kind: str, y: Hashable) -> Hashable:
        return None if kind == "none" else y

    def refines(kind_fine: str, kind_coarse: str, output_values) -> bool:
        # fine observation determines coarse observation
        pairs = {}
        for y in output_values:
            fy = obs_value(kind_fine, y)
            cy = obs_value(kind_coarse, y)
            if fy in pairs and pairs[fy] != cy:
                return False
            pairs[fy] = cy
        return True

    def horizon_le(h1: Optional[int], h2: Optional[int]) -> bool:
        if h2 is None:
            return True
        if h1 is None:
            return False
        return h1 <= h2

    # --- Moore machines: 2^(2*2) transitions * 2^2 outputs = 64
    for trans in product((0, 1), repeat=4):
        delta = {}
        idx = 0
        for s in (0, 1):
            for a in alphabet:
                delta[(s, a)] = trans[idx]
                idx += 1
        for outs in product((0, 1), repeat=2):
            output = {0: outs[0], 1: outs[1]}
            machine = MooreMachine((0, 1), alphabet, delta, output, (0,))
            counts["moore_machines"] += 1
            ordinary_cache = {}
            context_classes = {}
            contexts = []
            for alph in alphabet_subsets:
                for kind in obs_kinds:
                    for init in initial_sets:
                        for H in horizons:
                            key = (alph, kind, init, H)
                            contexts.append(key)
                            res = moore_contextual_partition(
                                machine,
                                alphabet=alph,
                                obs=lambda y, k=kind: obs_value(k, y),
                                initial=init,
                                horizon=H,
                            )
                            context_classes[key] = res["classes"]
            output_values = tuple(sorted(set(output.values())))
            for alph in alphabet_subsets:
                for init in initial_sets:
                    for kind in obs_kinds:
                        for H in horizons:
                            key = (alph, kind, init, H)
                            full_key = (alphabet, "full", init, None)
                            if full_key not in ordinary_cache:
                                pair = moore_pair_marking(
                                    machine,
                                    alphabet=alphabet,
                                    obs=lambda y: y,
                                    initial=init,
                                )
                                ordinary_cache[full_key] = pair["classes"]
                                full_res = moore_contextual_partition(
                                    machine,
                                    alphabet=alphabet,
                                    obs=lambda y: y,
                                    initial=init,
                                    horizon=None,
                                )
                                assert full_res["classes"] == pair["classes"]
                                counts["moore_full_limit_checks"] += 1
                                for a2 in alphabet_subsets:
                                    empty_res = moore_contextual_partition(
                                        machine,
                                        alphabet=a2,
                                        obs=lambda y: None,
                                        initial=init,
                                        horizon=None,
                                    )
                                    assert empty_res["classes"] == 1
                                    assert empty_res["bits"] == 0
                                    counts["moore_empty_limit_checks"] += 1
                            assert context_classes[key] <= ordinary_cache[full_key]
                            counts["moore_context_le_ordinary_checks"] += 1
            # monotonicity over ordered pairs satisfying the declared order
            for alph1 in alphabet_subsets:
                for kind1 in obs_kinds:
                    for init1 in initial_sets:
                        for h1 in horizons:
                            E1 = (alph1, kind1, init1, h1)
                            for alph2 in alphabet_subsets:
                                if not set(alph1) <= set(alph2):
                                    continue
                                for kind2 in obs_kinds:
                                    if not refines(kind2, kind1, output_values):
                                        continue
                                    for init2 in initial_sets:
                                        if not set(init1) <= set(init2):
                                            continue
                                        for h2 in horizons:
                                            if not horizon_le(h1, h2):
                                                continue
                                            counts["moore_monotonicity_pairs_checked"] += 1
                                            if context_classes[E1] > context_classes[(alph2, kind2, init2, h2)]:
                                                counts["moore_monotonicity_failures"] += 1

    # --- Mealy machines with context alphabet = full or {a}; obs none/full
    for trans in product((0, 1), repeat=4):
        delta = {}
        idx = 0
        for s in (0, 1):
            for a in alphabet:
                delta[(s, a)] = trans[idx]
                idx += 1
        for outs in product((0, 1), repeat=4):
            output = {}
            idx = 0
            for s in (0, 1):
                for a in alphabet:
                    output[(s, a)] = outs[idx]
                    idx += 1
            machine = MealyMachine((0, 1), alphabet, delta, output, (0,))
            counts["mealy_machines"] += 1
            for init in initial_sets:
                pair = mealy_pair_marking(machine, alphabet=alphabet, initial=init)
                full = mealy_contextual_partition(machine, alphabet=alphabet, initial=init)
                assert full["classes"] == pair["classes"]
                counts["mealy_full_limit_checks"] += 1
                empty = mealy_contextual_partition(
                    machine, alphabet=alphabet, obs=lambda y: None, initial=init
                )
                assert empty["classes"] == 1 and empty["bits"] == 0
                counts["mealy_empty_limit_checks"] += 1
                for alph in alphabet_subsets:
                    for kind in obs_kinds:
                        res = mealy_contextual_partition(
                            machine,
                            alphabet=alph,
                            obs=lambda y, k=kind: obs_value(k, y),
                            initial=init,
                        )
                        assert res["classes"] <= pair["classes"]
                        counts["mealy_context_le_ordinary_checks"] += 1
    return counts


def monotonicity_initial_set_counterexample():
    """Nested observation/alphabet refinement but non-nested initial states."""
    machine = MooreMachine(
        states=(0, 1, 2),
        alphabet=("a",),
        delta={(s, "a"): s for s in (0, 1, 2)},
        output={0: 0, 1: 1, 2: 2},
        initial=(0, 1, 2),
    )
    obs1 = lambda y: 0 if y in (0, 1) else 1
    obs2 = lambda y: y
    E1 = moore_contextual_partition(machine, obs=obs1, initial=(0, 1, 2))
    E2 = moore_contextual_partition(machine, obs=obs2, initial=(0,))
    return {
        "E1": {"obs": "0,1->0; 2->1", "initial": (0, 1, 2), "classes": E1["classes"], "bits": E1["bits"]},
        "E2": {"obs": "identity (finer)", "initial": (0,), "classes": E2["classes"], "bits": E2["bits"]},
        "initial_sets_nested": False,
        "note": (
            "E2 observation refines E1, but E2 starts only in state 0; "
            "C(E1)=2 > C(E2)=1. Monotonicity requires nested initial/reachable sets."
        ),
    }


def feedback_monotonicity_counterexample():
    """Observation refinement in a closed feedback loop reduces product cost.

    R = 3-state Moore machine: raw output y(s)=s; input a cycles 0->1->2->0,
    input b holds the state.  Environment Q={0,1}, q0=0, mu(0)=a, mu(1)=b,
    eta(q, z) = 0 if z==0 else 1.  E1 observes pi1(0)=pi1(1)=0, pi1(2)=1;
    E2 observes pi2(y)=y (strictly finer).  External product output is raw
    y; only the environment's feedback observation changes.
    """
    raw = {0: 0, 1: 1, 2: 2}
    delta_r = {}
    for s in (0, 1, 2):
        delta_r[(s, "a")] = (s + 1) % 3
        delta_r[(s, "b")] = s
    mu = {0: "a", 1: "b"}

    def eta(q: int, z: Hashable) -> int:
        return 0 if z == 0 else 1

    def product_machine(pi: Callable[[int], Hashable]) -> MooreMachine:
        pairs = [(x, q) for x in (0, 1, 2) for q in (0, 1)]
        index = {pair: i for i, pair in enumerate(pairs)}
        delta = {}
        output = {}
        for x, q in pairs:
            tgt = (delta_r[(x, mu[q])], eta(q, pi(raw[x])))
            delta[(index[(x, q)], "step")] = index[tgt]
            output[index[(x, q)]] = raw[x]  # external output kept raw
        return MooreMachine(
            states=tuple(range(len(pairs))),
            alphabet=("step",),
            delta=delta,
            output=output,
            initial=(index[(0, 0)],),
        )

    pi1 = lambda y: 0 if y in (0, 1) else 1
    pi2 = lambda y: y
    m1 = product_machine(pi1)
    m2 = product_machine(pi2)
    r1 = moore_contextual_partition(m1)
    r2 = moore_contextual_partition(m2)
    r1_pair = moore_pair_marking(m1)
    r2_pair = moore_pair_marking(m2)
    assert r1["classes"] == r1_pair["classes"]
    assert r2["classes"] == r2_pair["classes"]
    return {
        "E1_observation": "0,1->0; 2->1",
        "E2_observation": "identity (strictly finer)",
        "E1_product_reachable": r1["reachable"],
        "E1_product_classes": r1["classes"],
        "E1_product_bits": r1["bits"],
        "E2_product_reachable": r2["reachable"],
        "E2_product_classes": r2["classes"],
        "E2_product_bits": r2["bits"],
        "note": (
            "Same Q, mu, eta as a function of the observed label; only the "
            "environment's observation is refined. E2 steers into fewer "
            "reachable product states, so C drops from 4 to 3. Monotonicity "
            "requires fixed reachability/transition policy or observation-"
            "independent dynamics, not merely observation refinement."
        ),
    }
