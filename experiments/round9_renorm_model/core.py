"""Round-9 canonical mathematical model and exact reference primitives.

This module defines the shared Round-9 model used by sibling lanes:

1. Deterministic total Mealy machine interface with declared finite input and
   output alphabets, state set, transition, output, and initial-state set.
2. Exact behavioral equivalence and minimal deterministic quotient (partition
   refinement), validated against brute residual-behavior equivalence on tiny
   machines; exact cost tuple with explicit clock/phase conventions.
3. ``ca_block_transducer(rule, w, boundary_model)`` for fixed elementary
   cellular automata under ``port`` (external boundary inputs), ``open`` (ports
   fixed to 0), and ``ring`` (ends connected) boundary models.
4. Exact semantics/signatures for spatial gluing, temporal cascade, block
   coarse-graining/merge, and a Galilean frame shift primitive.
5. Hypotheses H1--H5 with exact measurement definitions and finite-window
   supporting checks only (no asymptotic claim).

Conventions (shared with ``experiments/round9_coord_horizon``):

- ECA rule ``f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1`` with ``l`` the left
  neighbour bit, ``c`` the centre bit, and ``h`` the right neighbour bit.
- Block width ``w >= 1`` holds a row ``x in GF(2)^w``; bit ``i`` of the integer
  state is cell ``i``, with cell ``0`` the leftmost cell (LSB).
- Boundary models:
  * ``"port"``: external input ``u = (u_L, u_R) in {0,1}^2`` with
    ``x_{-1} = u_L`` and ``x_w = u_R``;
  * ``"open"``: fixed zero ports ``x_{-1} = x_w = 0`` (null input symbol);
  * ``"ring"``: ends connected ``x_{-1} = x_{w-1}`` and ``x_w = x_0``
    (null input symbol); for ``w=1`` this gives neighbourhood ``(b,b,b)``.
- Output conventions: ``"current_edge"`` (default) outputs the current-window
  edge pair ``y_t = (x_{t,0}, x_{t,w-1})`` and therefore ignores the input
  symbol; ``"next_edge"`` outputs the edge pair of the post-transition row.
  For ``w=1`` both output ports carry the same bit.
- All arithmetic is exact integer / GF(2) / Boolean / ``fractions.Fraction``.
  No floating point, sampling, or randomness enters any decision.  Seeded
  pseudo-random data are used only to generate deterministic tiny test
  machines and their seed is recorded.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
import random
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

ECA_FIELD = "GF(2)/Boolean"
BOUNDARY_MODELS = ("port", "open", "ring")
OUTPUT_CONVENTIONS = ("current_edge", "next_edge")
PROGRAM_ENCODING = "dense_table_direct_port_symbols_v1"
LAYERED_PROGRAM_ENCODING = "layered_used_entries_per_round7_v1"
CLOCK_CONVENTION = (
    "time-invariant machines carry 0 clock bits; an explicit periodic clock of "
    "period p adds ceil(log2 p) phase bits separately, never folded into state_bits"
)
INITIAL_DECLARATIONS = ("all", "background_zero")

SLAB_INPUT_ALPHABET_CAP = 4096
BRUTE_WORD_CAP = 100000
EXHAUSTIVE_MACHINE_CAP = 1000

# =============================================================================
# 1. Deterministic Mealy machine interface
# =============================================================================


@dataclass(frozen=True)
class MealyMachine:
    """Finite total deterministic Mealy machine.

    ``transition[(s,u)]`` is the next state and ``output[(s,u)]`` is the output
    symbol emitted on reading input symbol ``u`` in state ``s``.  The declared
    initial-state set is nonempty.  ``meta`` records declared interface widths,
    model labels, and construction provenance; it is descriptive metadata and
    is validated by the primitive that builds the machine.
    """

    name: str
    input_alphabet: Tuple[object, ...]
    output_alphabet: Tuple[object, ...]
    states: Tuple[object, ...]
    transition: Dict[Tuple[object, object], object]
    output: Dict[Tuple[object, object], object]
    initial_states: FrozenSet[object]
    meta: Dict[str, object] = field(default_factory=dict)

    def step(self, state: object, symbol: object) -> Tuple[object, object]:
        return self.transition[(state, symbol)], self.output[(state, symbol)]


def alphabet_bits(size: int) -> int:
    """Exact ceil(log2(size)) for size >= 1, with 0 bits for a singleton."""
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise ValueError(f"alphabet_bits requires integer size >= 1, got {size!r}")
    return (size - 1).bit_length()


def unique_in_order(values: Iterable[object]) -> Tuple[object, ...]:
    seen: Dict[object, None] = {}
    out: List[object] = []
    for v in values:
        if v not in seen:
            seen[v] = None
            out.append(v)
    return tuple(out)


def validate_mealy(machine: MealyMachine) -> None:
    """Raise ValueError unless machine is a complete finite total Mealy machine."""
    if not isinstance(machine, MealyMachine):
        raise ValueError("expected a MealyMachine")
    if not machine.input_alphabet:
        raise ValueError("input alphabet must be nonempty")
    if not machine.output_alphabet:
        raise ValueError("output alphabet must be nonempty")
    if not machine.states:
        raise ValueError("state set must be nonempty")
    state_set = set(machine.states)
    if len(state_set) != len(machine.states):
        raise ValueError("state set must not contain duplicates")
    if not machine.initial_states:
        raise ValueError("declared initial-state set must be nonempty")
    if not machine.initial_states <= state_set:
        raise ValueError("declared initial-state set must be a subset of states")
    output_set = set(machine.output_alphabet)
    n_keys = len(machine.states) * len(machine.input_alphabet)
    if len(machine.transition) != n_keys or len(machine.output) != n_keys:
        raise ValueError(
            "transition and output maps must be total and contain exactly "
            "|states|*|input_alphabet| entries"
        )
    for s in machine.states:
        for u in machine.input_alphabet:
            key = (s, u)
            if key not in machine.transition:
                raise ValueError(f"missing transition entry {key!r}")
            if key not in machine.output:
                raise ValueError(f"missing output entry {key!r}")
            if machine.transition[key] not in state_set:
                raise ValueError(f"transition target {machine.transition[key]!r} not a state")
            if machine.output[key] not in output_set:
                raise ValueError(f"output symbol {machine.output[key]!r} not in output alphabet")


# =============================================================================
# 2. ECA block transducers
# =============================================================================


def eca_bit(rule: int, left: int, center: int, right: int) -> int:
    """Rule bit f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1."""
    return (rule >> (4 * left + 2 * center + right)) & 1


def ca_state_bit(state: int, i: int) -> int:
    """Bit i of a row state; cell 0 is the leftmost cell and the LSB."""
    return (state >> i) & 1


def ca_state_edge(w: int, state: int) -> Tuple[int, int]:
    """Declared current-window edge pair (left edge, right edge)."""
    return (ca_state_bit(state, 0), ca_state_bit(state, w - 1))


def parse_initial_states(spec: object, w: int) -> FrozenSet[int]:
    """Parse a declared initial-state declaration into a nonempty state set."""
    n_states = 1 << w
    if spec == "all":
        return frozenset(range(n_states))
    if spec in ("zero", "background_zero"):
        return frozenset({0})
    if isinstance(spec, int) and not isinstance(spec, bool):
        if not (0 <= spec < n_states):
            raise ValueError(f"singleton initial state {spec} outside 0..{n_states - 1}")
        return frozenset({spec})
    try:
        vals = frozenset(spec)  # type: ignore[arg-type]
    except TypeError as exc:  # noqa: PERF203
        raise ValueError(f"unsupported initial-state declaration {spec!r}") from exc
    if not vals:
        raise ValueError("initial-state set must be nonempty")
    for s in vals:
        if not isinstance(s, int) or isinstance(s, bool) or not (0 <= s < n_states):
            raise ValueError(f"initial state {s!r} outside 0..{n_states - 1}")
    return frozenset(vals)


def initial_declaration_label(spec: object, w: int) -> str:
    if spec == "all":
        return "all"
    if spec in ("zero", "background_zero"):
        return "background_zero"
    if isinstance(spec, int) and not isinstance(spec, bool):
        return f"singleton:{spec}"
    vals = parse_initial_states(spec, w)
    return "explicit:" + ",".join(str(s) for s in sorted(vals))


def step_row(rule: int, w: int, boundary_model: str, state: int, symbol: object) -> int:
    """One synchronous ECA update of a width-w row under a declared boundary."""
    if not isinstance(rule, int) or isinstance(rule, bool) or not (0 <= rule <= 255):
        raise ValueError(f"rule must be an integer in 0..255, got {rule!r}")
    if not isinstance(w, int) or isinstance(w, bool) or w < 1:
        raise ValueError(f"width must be an integer >= 1, got {w!r}")
    if boundary_model not in BOUNDARY_MODELS:
        raise ValueError(f"boundary_model must be one of {BOUNDARY_MODELS}, got {boundary_model!r}")
    if boundary_model == "port":
        try:
            u_left, u_right = symbol  # type: ignore[misc]
        except Exception as exc:  # noqa: BLE001
            raise ValueError(f"port boundary requires symbol (u_L,u_R), got {symbol!r}") from exc
        if u_left not in (0, 1) or u_right not in (0, 1):
            raise ValueError(f"port boundary symbols must be bits, got {symbol!r}")
    elif boundary_model == "open":
        u_left = u_right = 0
    else:  # ring
        u_left = ca_state_bit(state, w - 1)
        u_right = ca_state_bit(state, 0)
    next_state = 0
    for i in range(w):
        left = u_left if i == 0 else ca_state_bit(state, i - 1)
        center = ca_state_bit(state, i)
        right = u_right if i == w - 1 else ca_state_bit(state, i + 1)
        if eca_bit(rule, left, center, right):
            next_state |= 1 << i
    return next_state


def ca_block_transducer(
    rule: int,
    w: int,
    boundary_model: str = "port",
    initial_states: object = "all",
    output_convention: str = "current_edge",
) -> MealyMachine:
    """Exact one-step Mealy transducer of a width-w ECA block."""
    if boundary_model not in BOUNDARY_MODELS:
        raise ValueError(f"boundary_model must be one of {BOUNDARY_MODELS}")
    if output_convention not in OUTPUT_CONVENTIONS:
        raise ValueError(f"output_convention must be one of {OUTPUT_CONVENTIONS}")
    n_states = 1 << w
    states = tuple(range(n_states))
    if boundary_model == "port":
        input_alphabet: Tuple[object, ...] = tuple(
            (l, r) for l in (0, 1) for r in (0, 1)
        )
        declared_input_bits = 2
    else:
        input_alphabet = ((),)
        declared_input_bits = 0
    transition: Dict[Tuple[object, object], object] = {}
    output: Dict[Tuple[object, object], object] = {}
    for s in states:
        for u in input_alphabet:
            nxt = step_row(rule, w, boundary_model, s, u)
            transition[(s, u)] = nxt
            if output_convention == "current_edge":
                output[(s, u)] = ca_state_edge(w, s)
            else:
                output[(s, u)] = ca_state_edge(w, nxt)
    used_outputs = unique_in_order(output.values())
    init = parse_initial_states(initial_states, w)
    meta: Dict[str, object] = {
        "kind": "ca_block",
        "field": ECA_FIELD,
        "rule": rule,
        "width": w,
        "boundary_model": boundary_model,
        "output_convention": output_convention,
        "state_encoding": "bit i = cell i; cell 0 = leftmost = LSB",
        "per_step_input_alphabet_size": len(input_alphabet),
        "declared_input_alphabet_size": len(input_alphabet),
        "declared_input_symbol_bits": declared_input_bits,
        "declared_output_alphabet_size": 4,
        "declared_output_symbol_bits": 2,
        "declared_interface_bits_per_step": declared_input_bits + 2,
        "declared_interface_bits_per_symbol": declared_input_bits + 2,
        "initial_declaration": initial_declaration_label(initial_states, w),
        "initial_set_size": len(init),
    }
    machine = MealyMachine(
        name=(
            f"ca_block(rule={rule},w={w},boundary={boundary_model},"
            f"output={output_convention},initial={meta['initial_declaration']})"
        ),
        input_alphabet=input_alphabet,
        output_alphabet=used_outputs,
        states=states,
        transition=transition,
        output=output,
        initial_states=init,
        meta=meta,
    )
    validate_mealy(machine)
    return machine


def ca_block_slab_transducer(
    rule: int,
    w: int,
    T: int,
    boundary_model: str = "port",
    output_convention: str = "current_edge",
    initial_states: object = "all",
    include_terminal_edge: bool = False,
) -> MealyMachine:
    """Time-blocked slab Mealy transducer of T physical steps per symbol.

    Each slab input symbol is a length-T word of per-step boundary inputs; each
    slab output symbol is the length-T trace of per-step outputs, optionally
    followed by the terminal edge pair of the final row when
    ``include_terminal_edge`` is true.  The slab state space and declared
    initial set are unchanged, so repeated slabs compose in time.
    """
    if not isinstance(T, int) or isinstance(T, bool) or T < 0:
        raise ValueError(f"slab horizon T must be integer >= 0, got {T!r}")
    base = ca_block_transducer(
        rule, w, boundary_model, initial_states=initial_states, output_convention=output_convention
    )
    input_words = tuple(product(base.input_alphabet, repeat=T))
    if len(input_words) > SLAB_INPUT_ALPHABET_CAP:
        raise ValueError(
            f"slab input alphabet size {len(input_words)} exceeds declared cap "
            f"{SLAB_INPUT_ALPHABET_CAP} (T={T}, boundary_model={boundary_model})"
        )
    per_step_in_bits = int(base.meta["declared_input_symbol_bits"])
    per_step_out_bits = int(base.meta["declared_output_symbol_bits"])
    per_step_iface = int(base.meta["declared_interface_bits_per_step"])
    declared_input_symbol_bits = T * per_step_in_bits
    trace_components = T + (1 if include_terminal_edge else 0)
    declared_output_symbol_bits = trace_components * per_step_out_bits
    declared_output_alphabet_size = 4 ** trace_components
    transition: Dict[Tuple[object, object], object] = {}
    output: Dict[Tuple[object, object], object] = {}
    for s in base.states:
        for word in input_words:
            cur = s
            trace: List[object] = []
            for u in word:
                trace.append(base.output[(cur, u)])
                cur = base.transition[(cur, u)]
            if include_terminal_edge:
                trace.append(ca_state_edge(w, cur))
            transition[(s, word)] = cur
            output[(s, word)] = tuple(trace)
    used_outputs = unique_in_order(output.values())
    init = parse_initial_states(initial_states, w)
    meta: Dict[str, object] = {
        "kind": "ca_block_slab",
        "field": ECA_FIELD,
        "rule": rule,
        "width": w,
        "slab_steps": T,
        "boundary_model": boundary_model,
        "output_convention": output_convention,
        "include_terminal_edge": bool(include_terminal_edge),
        "state_encoding": base.meta["state_encoding"],
        "per_step_input_alphabet_size": len(base.input_alphabet),
        "slab_input_word_count": len(input_words),
        "declared_input_alphabet_size": len(input_words),
        "declared_input_symbol_bits": declared_input_symbol_bits,
        "declared_output_alphabet_size": declared_output_alphabet_size,
        "declared_output_symbol_bits": declared_output_symbol_bits,
        "declared_interface_bits_per_step": per_step_iface,
        "declared_interface_bits_per_symbol": declared_input_symbol_bits
        + declared_output_symbol_bits,
        "initial_declaration": base.meta["initial_declaration"],
        "initial_set_size": len(init),
    }
    machine = MealyMachine(
        name=(
            f"ca_slab(rule={rule},w={w},T={T},boundary={boundary_model},"
            f"output={output_convention},terminal_edge={include_terminal_edge})"
        ),
        input_alphabet=input_words,
        output_alphabet=used_outputs,
        states=base.states,
        transition=transition,
        output=output,
        initial_states=init,
        meta=meta,
    )
    validate_mealy(machine)
    return machine


# =============================================================================
# 3. Behavioral equivalence, minimal quotient, replay
# =============================================================================


def reachable_states(machine: MealyMachine) -> FrozenSet[object]:
    """States reachable from the declared initial-state set under any input."""
    validate_mealy(machine)
    seen = set(machine.initial_states)
    frontier = list(machine.initial_states)
    while frontier:
        s = frontier.pop()
        for u in machine.input_alphabet:
            nxt = machine.transition[(s, u)]
            if nxt not in seen:
                seen.add(nxt)
                frontier.append(nxt)
    return frozenset(seen)


def reachable_by_exact_depth(machine: MealyMachine, depth: int) -> Tuple[FrozenSet[object], ...]:
    """Exact-depth reachable sets Reach_0..Reach_depth (no <= union)."""
    validate_mealy(machine)
    if not isinstance(depth, int) or isinstance(depth, bool) or depth < 0:
        raise ValueError("depth must be integer >= 0")
    layers: List[FrozenSet[object]] = [frozenset(machine.initial_states)]
    cur = set(machine.initial_states)
    for _ in range(depth):
        nxt = set()
        for s in cur:
            for u in machine.input_alphabet:
                nxt.add(machine.transition[(s, u)])
        cur = nxt
        layers.append(frozenset(cur))
    return tuple(layers)


def refinement_partition(
    machine: MealyMachine, subset: Optional[Iterable[object]] = None
) -> Tuple[Tuple[Tuple[object, ...], ...], Dict[object, int]]:
    """Exact behavioral-equivalence partition by Mealy partition refinement.

    Returns canonical classes in first-appearance order over ``machine.states``
    together with a state-to-class index map.  If ``subset`` is given it must
    be transition-closed; the result is the behavioral quotient restricted to
    the supplied state subset.
    """
    validate_mealy(machine)
    if subset is None:
        ordered = list(machine.states)
    else:
        wanted = set(subset)
        ordered = [s for s in machine.states if s in wanted]
        if not ordered:
            raise ValueError("subset must be nonempty")
        if len(wanted) != len(ordered):
            raise ValueError("subset contains states not in machine.states")
        if any(machine.transition[(s, u)] not in wanted for s in ordered for u in machine.input_alphabet):
            raise ValueError("subset must be closed under transitions")
    classes: Dict[object, int] = {s: 0 for s in ordered}
    n_classes = 1
    while True:
        sig_map: Dict[object, int] = {}
        new_classes: Dict[object, int] = {}
        for s in ordered:
            sig = tuple(
                (machine.output[(s, u)], classes[machine.transition[(s, u)]])
                for u in machine.input_alphabet
            )
            if sig not in sig_map:
                sig_map[sig] = len(sig_map)
            new_classes[s] = sig_map[sig]
        new_n = len(sig_map)
        if new_n == n_classes:
            classes = new_classes
            break
        classes = new_classes
        n_classes = new_n
    # Canonical class ids by first appearance in ordered states.
    canon: Dict[int, int] = {}
    final: Dict[object, int] = {}
    class_members: List[List[object]] = []
    for s in ordered:
        cid = classes[s]
        if cid not in canon:
            canon[cid] = len(canon)
            class_members.append([])
        final[s] = canon[cid]
        class_members[canon[cid]].append(s)
    return tuple(tuple(members) for members in class_members), final


def replay_output(machine: MealyMachine, state: object, word: Sequence[object]) -> Tuple[Tuple[object, ...], object]:
    """Replay a finite input word; return (output trace, final state)."""
    validate_mealy(machine)
    s = state
    trace: List[object] = []
    for u in word:
        trace.append(machine.output[(s, u)])
        s = machine.transition[(s, u)]
    return tuple(trace), s


def all_input_words(machine: MealyMachine, max_len: int) -> Iterable[Tuple[object, ...]]:
    """Deterministic bounded enumeration of words of length max_len down to 1."""
    if not isinstance(max_len, int) or isinstance(max_len, bool) or max_len < 0:
        raise ValueError("max_len must be integer >= 0")
    words: List[Tuple[object, ...]] = []
    for length in range(1, max_len + 1):
        words.extend(product(machine.input_alphabet, repeat=length))
        if len(words) > BRUTE_WORD_CAP:
            raise ValueError(
                f"brute word enumeration exceeds declared cap {BRUTE_WORD_CAP} "
                f"at length {length}"
            )
    return words


def behavioral_equivalence_brute(
    machine: MealyMachine, max_word_len: Optional[int] = None
) -> Tuple[Tuple[Tuple[object, ...], ...], Dict[object, int]]:
    """Brute residual-behavior equivalence over all words up to a bound.

    For a q-state Mealy machine, words of length <= q-1 separate every
    inequivalent state pair; the default uses q-1.  Intended for tiny machines
    because enumeration is |input_alphabet|^{q-1}.
    """
    validate_mealy(machine)
    q = len(machine.states)
    if max_word_len is None:
        max_word_len = max(0, q - 1)
    words = list(all_input_words(machine, max_word_len))
    canon: Dict[object, int] = {}
    final: Dict[object, int] = {}
    class_members: List[List[object]] = []
    for s in machine.states:
        signature = tuple(replay_output(machine, s, w)[0] for w in words)
        # Signatures are hashable tuples of output tuples; use first-appearance
        # ordering so ids are canonical without needing symbols to be orderable.
        if signature not in canon:
            canon[signature] = len(canon)
            class_members.append([])
        idx = canon[signature]
        final[s] = idx
        class_members[idx].append(s)
    return tuple(tuple(members) for members in class_members), final


def partitions_equivalent(
    p1: Dict[object, int], p2: Dict[object, int], states: Iterable[object]
) -> bool:
    """True iff two state maps induce the same equivalence relation."""
    st = list(states)
    for i, a in enumerate(st):
        for b in st[i + 1 :]:
            if (p1[a] == p1[b]) != (p2[a] == p2[b]):
                return False
    return True


def minimize_mealy(machine: MealyMachine, restrict_reachable: bool = True) -> MealyMachine:
    """Exact minimal deterministic behavioral quotient.

    With ``restrict_reachable=True`` the minimal realization of the declared
    initial behavior is returned: the state set is restricted to states
    reachable from the declared initial-state set and then quotiented by
    behavioral equivalence.  With ``False`` the whole declared state set is
    quotiented (useful when comparing all-rows declarations or as an upper
    bound for an unreachable-state declaration).
    """
    validate_mealy(machine)
    subset = reachable_states(machine) if restrict_reachable else frozenset(machine.states)
    classes, part = refinement_partition(machine, subset)
    q = len(classes)
    states = tuple(range(q))
    transition: Dict[Tuple[object, object], object] = {}
    output: Dict[Tuple[object, object], object] = {}
    for cid, members in enumerate(classes):
        rep = members[0]
        for u in machine.input_alphabet:
            target_class = part[machine.transition[(rep, u)]]
            out_symbol = machine.output[(rep, u)]
            # Exact well-definedness check over all members of the class.
            for s in members[1:]:
                if part[machine.transition[(s, u)]] != target_class:
                    raise RuntimeError("refinement partition is not a congruence on transitions")
                if machine.output[(s, u)] != out_symbol:
                    raise RuntimeError("refinement partition is not a congruence on outputs")
            transition[(cid, u)] = target_class
            output[(cid, u)] = out_symbol
    used_outputs = unique_in_order(output.values())
    init = frozenset(part[s] for s in machine.initial_states if s in part)
    meta = dict(machine.meta)
    meta.update(
        {
            "quotient_of": machine.name,
            "quotient_restrict_reachable": bool(restrict_reachable),
            "quotient_classes": tuple(tuple(members) for members in classes),
            "original_state_count": len(machine.states),
            "quotient_state_count": q,
            "quotient_class_count": q,
        }
    )
    quotient = MealyMachine(
        name=f"min({machine.name})",
        input_alphabet=machine.input_alphabet,
        output_alphabet=used_outputs,
        states=states,
        transition=transition,
        output=output,
        initial_states=init,
        meta=meta,
    )
    validate_mealy(quotient)
    return quotient


def quotient_replay_check(
    machine: MealyMachine,
    quotient: Optional[MealyMachine] = None,
    restrict_reachable: bool = True,
    max_word_len: int = 2,
) -> Dict[str, object]:
    """Exact replay check that the quotient preserves all outputs up to a bound."""
    if quotient is None:
        quotient = minimize_mealy(machine, restrict_reachable=restrict_reachable)
    words = list(all_input_words(machine, max_word_len))
    part = {s: None for s in machine.states}
    # Recover class map by replaying single-step equivalence?  Instead rebuild the
    # same canonical partition used by minimize_mealy.
    subset = reachable_states(machine) if restrict_reachable else frozenset(machine.states)
    classes, part = refinement_partition(machine, subset)
    checks = 0
    failures: List[Dict[str, object]] = []
    for s in sorted(subset, key=lambda x: machine.states.index(x)):
        qstate = part[s]
        for word in words:
            orig_trace, orig_end = replay_output(machine, s, word)
            quot_trace, quot_end = replay_output(quotient, qstate, word)
            checks += 1
            if orig_trace != quot_trace:
                failures.append(
                    {"state": s, "word": word, "orig": orig_trace, "quot": quot_trace}
                )
            elif quot_end != part[orig_end]:
                failures.append(
                    {"state": s, "word": word, "orig_end": orig_end, "quot_end": quot_end}
                )
            if len(failures) >= 5:
                break
        if len(failures) >= 5:
            break
    return {
        "state_count": len(machine.states),
        "quotient_state_count": len(quotient.states),
        "max_word_len": max_word_len,
        "replay_checks": checks,
        "replay_failures": failures,
    }


def minimize_idempotence_check(machine: MealyMachine, restrict_reachable: bool = True) -> Dict[str, object]:
    """Exact idempotence check: minimizing the quotient yields the same q."""
    q1 = minimize_mealy(machine, restrict_reachable=restrict_reachable)
    q2 = minimize_mealy(q1, restrict_reachable=restrict_reachable)
    return {
        "first_state_count": len(q1.states),
        "second_state_count": len(q2.states),
        "idempotent": len(q1.states) == len(q2.states),
        "first_state_bits": alphabet_bits(len(q1.states)),
        "second_state_bits": alphabet_bits(len(q2.states)),
    }


# =============================================================================
# 4. Exact cost tuple and clock conventions
# =============================================================================


def machine_cost(
    machine: MealyMachine, clock_period: Optional[int] = None, encoder_bits: int = 0
) -> Dict[str, object]:
    """Exact cost tuple under the declared table encoding and clock convention.

    Reported separately and never conflated: state count and state bits;
    declared input/output alphabet sizes and symbol bits; effective emitted
    output symbols; interface bits per step and per symbol; transition/output
    table entry counts; program bits under ``PROGRAM_ENCODING``; encoder bits;
    initial-state pointer bits; and clock/phase bits (0 for time-invariant
    machines, ``ceil(log2 p)`` when an explicit periodic clock of period p is
    declared).
    """
    validate_mealy(machine)
    if encoder_bits < 0 or not isinstance(encoder_bits, int) or isinstance(encoder_bits, bool):
        raise ValueError("encoder_bits must be a nonnegative integer")
    if clock_period is not None:
        if not isinstance(clock_period, int) or isinstance(clock_period, bool) or clock_period < 1:
            raise ValueError("clock_period must be None or an integer >= 1")
    q = len(machine.states)
    state_bits = alphabet_bits(q)
    declared_input_bits = int(
        machine.meta.get("declared_input_symbol_bits", alphabet_bits(len(machine.input_alphabet)))
    )
    declared_output_bits = int(
        machine.meta.get("declared_output_symbol_bits", alphabet_bits(len(machine.output_alphabet)))
    )
    declared_output_alphabet_size = int(
        machine.meta.get("declared_output_alphabet_size", len(machine.output_alphabet))
    )
    raw_interface_step = machine.meta.get(
        "declared_interface_bits_per_step", declared_input_bits + declared_output_bits
    )
    if raw_interface_step is None:
        raise ValueError(
            "declared_interface_bits_per_step is undefined for this composite "
            "(components disagree on per-step interface width); report per-symbol bits instead"
        )
    interface_per_step = int(raw_interface_step)
    raw_interface_symbol = machine.meta.get(
        "declared_interface_bits_per_symbol", declared_input_bits + declared_output_bits
    )
    if raw_interface_symbol is None:
        raise ValueError("declared_interface_bits_per_symbol is undefined for this composite")
    interface_per_symbol = int(raw_interface_symbol)
    n_entries = q * len(machine.input_alphabet)
    transition_entries = n_entries
    output_entries = n_entries
    table_entries = transition_entries + output_entries
    program_bits = transition_entries * state_bits + output_entries * declared_output_bits
    clock_phase_bits = 0 if clock_period is None else alphabet_bits(clock_period)
    return {
        "state_count": q,
        "state_bits": state_bits,
        "input_alphabet_size": len(machine.input_alphabet),
        "declared_input_symbol_bits": declared_input_bits,
        "declared_output_alphabet_size": declared_output_alphabet_size,
        "declared_output_symbol_bits": declared_output_bits,
        "effective_output_symbols": len(machine.output_alphabet),
        "effective_output_symbol_bits": alphabet_bits(len(machine.output_alphabet)),
        "interface_bits_per_step": interface_per_step,
        "interface_bits_per_symbol": interface_per_symbol,
        "transition_entries": transition_entries,
        "output_entries": output_entries,
        "table_entries": table_entries,
        "program_bits": program_bits,
        "program_encoding": PROGRAM_ENCODING,
        "encoder_bits": encoder_bits,
        "clock_period": clock_period,
        "clock_phase_bits": clock_phase_bits,
        "clock_convention": CLOCK_CONVENTION,
        "initial_set_size": len(machine.initial_states),
        "initial_pointer_bits": alphabet_bits(len(machine.initial_states)),
    }


# =============================================================================
# 5. Finite-horizon equivalence and layered region analysis
# =============================================================================


def _terminal_key(terminal_output: object, state: object) -> object:
    if terminal_output is None:
        return None
    if callable(terminal_output):
        return terminal_output(state)
    if isinstance(terminal_output, dict):
        return terminal_output[state]
    raise TypeError("terminal_output must be None, callable, or a state->symbol dict")


def finite_horizon_partitions(
    machine: MealyMachine, max_horizon: int, terminal_output: object = None
) -> Tuple[Tuple[Dict[object, int], ...], Tuple[Tuple[Tuple[object, ...], ...], ...]]:
    """Exact finite-horizon behavior relations E_0..E_max_horizon.

    E_0 compares terminal observations (universal if ``terminal_output`` is
    None).  E_h for h>=1 compares, for every one-step input symbol, the emitted
    output symbol and the E_{h-1}-class of the successor.  Thus E_h is exact
    equality of all output traces over h transitions plus the terminal
    observation at time h, without enumerating input words.
    """
    validate_mealy(machine)
    if not isinstance(max_horizon, int) or isinstance(max_horizon, bool) or max_horizon < 0:
        raise ValueError("max_horizon must be integer >= 0")
    ordered = list(machine.states)
    # h = 0
    if terminal_output is None:
        part0 = {s: 0 for s in ordered}
        classes0: Tuple[Tuple[object, ...], ...] = (tuple(ordered),)
    else:
        buckets: Dict[object, int] = {}
        part0 = {}
        members: List[List[object]] = []
        for s in ordered:
            key = _terminal_key(terminal_output, s)
            if key not in buckets:
                buckets[key] = len(members)
                members.append([])
            cid = buckets[key]
            part0[s] = cid
            members[cid].append(s)
        classes0 = tuple(tuple(m) for m in members)
    parts: List[Dict[object, int]] = [part0]
    class_lists: List[Tuple[Tuple[object, ...], ...]] = [classes0]
    prev = part0
    for _h in range(1, max_horizon + 1):
        sig_map: Dict[object, int] = {}
        new_part: Dict[object, int] = {}
        members = []
        for s in ordered:
            sig = tuple(
                (machine.output[(s, u)], prev[machine.transition[(s, u)]])
                for u in machine.input_alphabet
            )
            if sig not in sig_map:
                sig_map[sig] = len(members)
                members.append([])
            cid = sig_map[sig]
            new_part[s] = cid
            members[cid].append(s)
        parts.append(new_part)
        class_lists.append(tuple(tuple(m) for m in members))
        prev = new_part
    return tuple(parts), tuple(class_lists)


def finite_horizon_partition(
    machine: MealyMachine, horizon: int, terminal_output: object = None
) -> Tuple[Tuple[Tuple[object, ...], ...], Dict[object, int]]:
    """Partition E_horizon (see ``finite_horizon_partitions``)."""
    parts, class_lists = finite_horizon_partitions(machine, horizon, terminal_output)
    return class_lists[horizon], parts[horizon]


def finite_horizon_region_analysis(
    rule: int,
    w: int,
    T: int,
    boundary_model: str = "port",
    initial_states: object = "all",
    output_convention: str = "current_edge",
    include_terminal_edge: bool = True,
    include_time_invariant_quotient: bool = True,
) -> Dict[str, object]:
    """Exact finite-horizon and time-invariant analysis of a width-w ECA region.

    The declared finite-horizon region R=[a,b)x[0,T) exposes per-step boundary
    outputs at steps 0..T-1 and, when ``include_terminal_edge`` is true, the
    terminal edge pair at time T.  ``horizon_class_count`` is the number of
    E_T classes on the whole declared state set (all 2^w rows); this is the
    exact general-Mealy counterpart of the additive finite-horizon quotient
    rank.  The layered realization uses q_t classes under E_{T-t} on the
    exact-depth reachable set Reach_t from the declared initial-state set; its
    cost follows Round-7 layered conventions (free-clock baseline charges 0
    clock information by definition; an explicit phase clock is charged
    separately).
    """
    base = ca_block_transducer(
        rule,
        w,
        boundary_model,
        initial_states=initial_states,
        output_convention=output_convention,
    )
    terminal = (lambda s: ca_state_edge(w, s)) if include_terminal_edge else None
    parts, class_lists = finite_horizon_partitions(base, T, terminal)
    horizon_part = parts[T]
    horizon_class_count = len(class_lists[T])
    reach_layers = reachable_by_exact_depth(base, T)
    level_counts: List[int] = []
    level_reachable_counts: List[int] = []
    for t in range(T + 1):
        part_h = parts[T - t]
        reachable_t = reach_layers[t]
        level_reachable_counts.append(len(reachable_t))
        level_counts.append(len({part_h[s] for s in reachable_t}))
    layered_state_count = max(level_counts) if level_counts else 1
    layered_state_bits = alphabet_bits(layered_state_count)
    per_step_in_bits = int(base.meta["declared_input_symbol_bits"])
    per_step_out_bits = int(base.meta["declared_output_symbol_bits"])
    per_step_iface = int(base.meta["declared_interface_bits_per_step"])
    base_input_words = len(base.input_alphabet)
    used_program_entries = sum(level_counts[t] * base_input_words for t in range(T))
    layered_program_bits = used_program_entries * (layered_state_bits + per_step_out_bits)
    full_table_entries = layered_state_count * base_input_words * max(T, 1)
    boundary_bits = T * per_step_iface + (2 if include_terminal_edge else 0)
    explicit_phase_alphabet_bits = alphabet_bits(max(T, 1))
    explicit_phase_stream_bits = T * explicit_phase_alphabet_bits
    explicit_phase_generator_state_bits = alphabet_bits(max(T, 1))
    initial_is_all = base.initial_states == frozenset(base.states)
    result: Dict[str, object] = {
        "rule": rule,
        "width": w,
        "T": T,
        "boundary_model": boundary_model,
        "output_convention": output_convention,
        "include_terminal_edge": bool(include_terminal_edge),
        "initial_declaration": base.meta["initial_declaration"],
        "initial_set_size": len(base.initial_states),
        "initial_set_is_all_states": initial_is_all,
        "horizon_class_count_all": horizon_class_count,
        "horizon_state_bits_all": alphabet_bits(horizon_class_count),
        "layered_level_class_counts": level_counts,
        "layered_level_reachable_counts": level_reachable_counts,
        "layered_state_count": layered_state_count,
        "layered_state_bits": layered_state_bits,
        "declared_input_symbol_bits": per_step_in_bits,
        "declared_output_symbol_bits": per_step_out_bits,
        "declared_interface_bits_per_step": per_step_iface,
        "boundary_bits": boundary_bits,
        "layered_used_program_entries": used_program_entries,
        "layered_program_bits": layered_program_bits,
        "layered_full_table_entries": full_table_entries,
        "layered_program_encoding": LAYERED_PROGRAM_ENCODING,
        "clock_time_invariant_bits": 0,
        "clock_explicit_phase_stream_bits": explicit_phase_stream_bits,
        "clock_explicit_phase_generator_state_bits": explicit_phase_generator_state_bits,
        "clock_convention": CLOCK_CONVENTION,
        "encoder_bits": 0,
        "initial_pointer_bits": alphabet_bits(len(base.initial_states)),
    }
    if include_time_invariant_quotient:
        q_reach = minimize_mealy(base, restrict_reachable=True)
        q_full = minimize_mealy(base, restrict_reachable=False)
        result["time_invariant"] = {
            "reachable_quotient_state_count": len(q_reach.states),
            "reachable_quotient_state_bits": alphabet_bits(len(q_reach.states)),
            "full_quotient_state_count": len(q_full.states),
            "full_quotient_state_bits": alphabet_bits(len(q_full.states)),
            "minimal_cost": machine_cost(q_reach),
            "full_quotient_cost": machine_cost(q_full),
        }
    return result


def minimal_time_invariant_cost(machine: MealyMachine, clock_period: Optional[int] = None) -> Dict[str, object]:
    """Cost tuple of the minimal reachable time-invariant quotient."""
    quotient = minimize_mealy(machine, restrict_reachable=True)
    return machine_cost(quotient, clock_period=clock_period)


# =============================================================================
# 6. Composition, coarse-graining, temporal cascade, frame shift contracts
# =============================================================================


def _require_ca_port_component(machine: MealyMachine, role: str) -> int:
    validate_mealy(machine)
    kind = machine.meta.get("kind")
    if kind not in ("ca_block", "ca_spatial_glue"):
        raise ValueError(
            f"spatial_glue {role} must be a CA block or CA spatial glue machine, got kind={kind!r}"
        )
    if machine.meta.get("boundary_model") != "port":
        raise ValueError(
            f"spatial_glue {role} requires boundary_model='port', got "
            f"{machine.meta.get('boundary_model')!r}"
        )
    w = machine.meta.get("width")
    if not isinstance(w, int) or w < 1:
        raise ValueError(f"spatial_glue {role} lacks a declared width")
    expected_states = tuple(range(1 << w))
    if machine.states != expected_states:
        raise ValueError(
            f"spatial_glue {role} requires standard state encoding 0..2^w-1; "
            f"w={w} but states differ"
        )
    if tuple(machine.input_alphabet) != tuple((l, r) for l in (0, 1) for r in (0, 1)):
        raise ValueError(f"spatial_glue {role} requires canonical port input alphabet")
    return w


def spatial_glue(m1: MealyMachine, m2: MealyMachine) -> MealyMachine:
    """Exact spatial gluing (with internal feedback) of two port CA blocks.

    Contract: ``m1`` (left block, width w1) and ``m2`` (right block, width w2)
    both use the port boundary model, canonical port input alphabet
    ``{(u_L,u_R)}``, canonical right-edge output pair ``(y_L,y_R)`` and the
    standard integer state encoding (bit i = cell i, cell 0 = leftmost = LSB).
    The right external input of the left block is identified with the leftmost
    cell of the right block, and the left external input of the right block is
    identified with the rightmost cell of the left block.  The composite state
    is ``s1 | (s2 << w1)``; composite input is the outer pair ``(u_L,u_R)``;
    composite output is the outer pair ``(left output of m1, right output of m2)``.
    Composite initial states are the product of the declared initial sets.
    For equal rules and equal output conventions the composite is literally the
    width-(w1+w2) CA block transducer.
    """
    w1 = _require_ca_port_component(m1, "left")
    w2 = _require_ca_port_component(m2, "right")
    if tuple(m1.input_alphabet) != tuple(m2.input_alphabet):
        raise ValueError("spatial_glue requires matching port input alphabets")
    states = tuple(range(1 << (w1 + w2)))
    input_alphabet = m1.input_alphabet
    transition: Dict[Tuple[object, object], object] = {}
    output: Dict[Tuple[object, object], object] = {}
    for s1 in m1.states:
        right_edge1 = ca_state_bit(s1, w1 - 1)  # type: ignore[arg-type]
        for s2 in m2.states:
            left_edge2 = ca_state_bit(s2, 0)  # type: ignore[arg-type]
            combined = s1 | (s2 << w1)  # type: ignore[operator]
            for u in input_alphabet:
                u_left, u_right = u  # type: ignore[misc]
                u1 = (u_left, left_edge2)
                u2 = (right_edge1, u_right)
                n1 = m1.transition[(s1, u1)]
                n2 = m2.transition[(s2, u2)]
                transition[(combined, u)] = n1 | (n2 << w1)  # type: ignore[operator]
                o1 = m1.output[(s1, u1)]
                o2 = m2.output[(s2, u2)]
                output[(combined, u)] = (o1[0], o2[1])  # type: ignore[index]
    used_outputs = unique_in_order(output.values())
    init = frozenset(
        s1 | (s2 << w1)  # type: ignore[operator]
        for s1 in m1.initial_states
        for s2 in m2.initial_states
    )
    conv1 = m1.meta.get("output_convention")
    conv2 = m2.meta.get("output_convention")
    out_conv = conv1 if conv1 == conv2 else "mixed"
    meta: Dict[str, object] = {
        "kind": "ca_spatial_glue",
        "field": ECA_FIELD,
        "width": w1 + w2,
        "component_widths": (w1, w2),
        "boundary_model": "port",
        "output_convention": out_conv,
        "component_output_conventions": (conv1, conv2),
        "state_encoding": "bit i = cell i; cell 0 = leftmost = LSB; s=s1|(s2<<w1)",
        "per_step_input_alphabet_size": len(input_alphabet),
        "declared_input_alphabet_size": len(input_alphabet),
        "declared_input_symbol_bits": 2,
        "declared_output_alphabet_size": 4,
        "declared_output_symbol_bits": 2,
        "declared_interface_bits_per_step": 4,
        "declared_interface_bits_per_symbol": 4,
        "initial_declaration": (
            f"product({m1.meta.get('initial_declaration')},"
            f"{m2.meta.get('initial_declaration')})"
        ),
        "initial_set_size": len(init),
    }
    machine = MealyMachine(
        name=f"spatial_glue({m1.name},{m2.name})",
        input_alphabet=input_alphabet,
        output_alphabet=used_outputs,
        states=states,
        transition=transition,
        output=output,
        initial_states=init,
        meta=meta,
    )
    validate_mealy(machine)
    return machine


def temporal_cascade(m1: MealyMachine, m2: MealyMachine) -> MealyMachine:
    """Exact temporal cascade of two Mealy machines sharing a state space.

    Contract: ``m1.states`` and ``m2.states`` must be the same state label set
    (the shared cross-section/interface passed between time slabs), and the
    declared initial sets must have nonempty intersection.  A composite input
    symbol is the pair ``(u1,u2)`` with ``u1 in m1.input_alphabet`` and
    ``u2 in m2.input_alphabet``; m1 acts first from the current state and m2
    acts next from m1's resulting state.  The composite output symbol is the
    pair ``(o1,o2)``.  Composite initial states are the declared-set
    intersection.  For CA slabs of lengths T1 and T2 this is the two-slab
    cascade; flattening nested input/output tuples recovers the
    ``T1+T2``-step slab transducer.
    """
    validate_mealy(m1)
    validate_mealy(m2)
    if set(m1.states) != set(m2.states):
        raise ValueError("temporal_cascade requires identical shared state sets")
    init = m1.initial_states & m2.initial_states
    if not init:
        raise ValueError("temporal_cascade initial-state sets have empty intersection")
    states = tuple(m1.states)
    input_alphabet = tuple(
        (u1, u2) for u1 in m1.input_alphabet for u2 in m2.input_alphabet
    )
    transition: Dict[Tuple[object, object], object] = {}
    output: Dict[Tuple[object, object], object] = {}
    for s in states:
        for u1 in m1.input_alphabet:
            t1 = m1.transition[(s, u1)]
            o1 = m1.output[(s, u1)]
            for u2 in m2.input_alphabet:
                t2 = m2.transition[(t1, u2)]
                o2 = m2.output[(t1, u2)]
                transition[(s, (u1, u2))] = t2
                output[(s, (u1, u2))] = (o1, o2)
    used_outputs = unique_in_order(output.values())
    in_bits1 = int(m1.meta.get("declared_input_symbol_bits", alphabet_bits(len(m1.input_alphabet))))
    in_bits2 = int(m2.meta.get("declared_input_symbol_bits", alphabet_bits(len(m2.input_alphabet))))
    out_bits1 = int(m1.meta.get("declared_output_symbol_bits", alphabet_bits(len(m1.output_alphabet))))
    out_bits2 = int(m2.meta.get("declared_output_symbol_bits", alphabet_bits(len(m2.output_alphabet))))
    iface1 = m1.meta.get("declared_interface_bits_per_step")
    iface2 = m2.meta.get("declared_interface_bits_per_step")
    iface_step = iface1 if iface1 == iface2 else None
    steps1 = m1.meta.get("slab_steps", 1)
    steps2 = m2.meta.get("slab_steps", 1)
    meta: Dict[str, object] = {
        "kind": "temporal_cascade",
        "field": ECA_FIELD,
        "boundary_model": m1.meta.get("boundary_model", m2.meta.get("boundary_model")),
        "width": m1.meta.get("width"),
        "component_slab_steps": (steps1, steps2),
        "slab_steps": (steps1 + steps2) if isinstance(steps1, int) and isinstance(steps2, int) else None,
        "declared_input_alphabet_size": len(input_alphabet),
        "declared_input_symbol_bits": in_bits1 + in_bits2,
        "declared_output_symbol_bits": out_bits1 + out_bits2,
        "declared_interface_bits_per_step": iface_step,
        "declared_interface_bits_per_symbol": in_bits1 + in_bits2 + out_bits1 + out_bits2,
        "initial_declaration": "intersection",
        "initial_set_size": len(init),
    }
    machine = MealyMachine(
        name=f"temporal_cascade({m1.name},{m2.name})",
        input_alphabet=input_alphabet,
        output_alphabet=used_outputs,
        states=states,
        transition=transition,
        output=output,
        initial_states=init,
        meta=meta,
    )
    validate_mealy(machine)
    return machine


def coarse_grain_spatial(
    rule: int,
    w: int,
    boundary_model: str = "port",
    initial_states: object = "all",
    output_convention: str = "current_edge",
) -> Dict[str, object]:
    """One spatial CRG coarse-graining/merge step: width w -> 2w then minimize.

    The merge is the exact spatial gluing of two width-w blocks of the same
    rule, which equals the width-2w block transducer; minimization is exact
    behavioral quotienting of the declared initial behavior.  Returns the
    minimal quotient and its exact cost tuple plus merge/replay diagnostics.
    """
    left = ca_block_transducer(rule, w, boundary_model, initial_states=initial_states, output_convention=output_convention)
    right = ca_block_transducer(rule, w, boundary_model, initial_states=initial_states, output_convention=output_convention)
    if boundary_model == "port":
        merged = spatial_glue(left, right)
        direct = ca_block_transducer(rule, 2 * w, boundary_model, initial_states=initial_states, output_convention=output_convention)
        merge_matches_direct = (
            merged.states == direct.states
            and merged.transition == direct.transition
            and merged.output == direct.output
            and merged.initial_states == direct.initial_states
        )
    else:
        merged = ca_block_transducer(rule, 2 * w, boundary_model, initial_states=initial_states, output_convention=output_convention)
        direct = merged
        merge_matches_direct = True
    quotient = minimize_mealy(merged, restrict_reachable=True)
    idem = minimize_idempotence_check(merged, restrict_reachable=True)
    return {
        "rule": rule,
        "input_width": w,
        "output_width": 2 * w,
        "boundary_model": boundary_model,
        "output_convention": output_convention,
        "initial_declaration": merged.meta.get("initial_declaration"),
        "merged_state_count": len(merged.states),
        "minimal_state_count": len(quotient.states),
        "minimal_state_bits": alphabet_bits(len(quotient.states)),
        "merge_matches_direct_block": merge_matches_direct,
        "minimal_cost": machine_cost(quotient),
        "idempotent": idem["idempotent"],
        "quotient": quotient,
    }


def coarse_grain_temporal(
    rule: int,
    w: int,
    T: int,
    boundary_model: str = "port",
    initial_states: object = "all",
    output_convention: str = "current_edge",
    include_terminal_edge: bool = False,
) -> Dict[str, object]:
    """One temporal CRG coarse-graining step: time-block T steps then minimize."""
    slab = ca_block_slab_transducer(
        rule,
        w,
        T,
        boundary_model=boundary_model,
        output_convention=output_convention,
        initial_states=initial_states,
        include_terminal_edge=include_terminal_edge,
    )
    quotient = minimize_mealy(slab, restrict_reachable=True)
    idem = minimize_idempotence_check(slab, restrict_reachable=True)
    return {
        "rule": rule,
        "width": w,
        "T": T,
        "boundary_model": boundary_model,
        "output_convention": output_convention,
        "include_terminal_edge": bool(include_terminal_edge),
        "slab_state_count": len(slab.states),
        "minimal_state_count": len(quotient.states),
        "minimal_state_bits": alphabet_bits(len(quotient.states)),
        "minimal_cost": machine_cost(quotient),
        "idempotent": idem["idempotent"],
        "quotient": quotient,
    }


def frame_shift_transducer(
    rule: int,
    w: int,
    velocity: int,
    initial_states: object = "all",
    output_convention: str = "current_edge",
) -> MealyMachine:
    """Exact Galilean/moving-frame primitive for integer velocity v.

    Declared frame: the observed region is ``R_t = [a + v*t, b + v*t)`` with
    width w, so the window advances by v cells per time step.  The state is the
    width-w row on ``R_t``.  The causal cone of ``R_{t+1}`` from time t always
    has w+2 sites (radius-1 rule).  For v > 0 the transducer consumes v+1
    incoming leading bits on the right, listed left-to-right in spatial order
    (sites w, w+1, ..., w+v relative to the current window origin); for v < 0
    it consumes |v|+1 incoming leading bits on the left, ordered farthest-left
    to nearest (sites -(m+1), ..., -1 with m=|v|).  For v = 0 this function is
    exactly ``ca_block_transducer(rule, w, "port")`` with input (u_L,u_R).
    Declared output convention is the edge pair of the current or next moving
    window.  This is a spatial-frame contract: it charges incoming port bits,
    not any physical translation energy.
    """
    if not isinstance(velocity, int) or isinstance(velocity, bool):
        raise ValueError("velocity must be an integer")
    if output_convention not in OUTPUT_CONVENTIONS:
        raise ValueError(f"output_convention must be one of {OUTPUT_CONVENTIONS}")
    if velocity == 0:
        return ca_block_transducer(
            rule, w, "port", initial_states=initial_states, output_convention=output_convention
        )
    states = tuple(range(1 << w))
    if velocity > 0:
        v = velocity
        input_alphabet: Tuple[object, ...] = tuple(product((0, 1), repeat=v + 1))
        declared_input_bits = v + 1
        incoming_side = "right"
    else:
        m = -velocity
        input_alphabet = tuple(product((0, 1), repeat=m + 1))
        declared_input_bits = m + 1
        incoming_side = "left"
    transition: Dict[Tuple[object, object], object] = {}
    output: Dict[Tuple[object, object], object] = {}
    for s in states:
        for p in input_alphabet:
            if velocity > 0:
                v = velocity

                def old_bit(c: int, _s: int = s, _p: object = p, _v: int = v) -> int:
                    if 0 <= c < w:
                        return ca_state_bit(_s, c)
                    return _p[c - w]  # type: ignore[index]

                nxt = 0
                for j in range(w):
                    c = v + j
                    if eca_bit(rule, old_bit(c - 1), old_bit(c), old_bit(c + 1)):
                        nxt |= 1 << j
            else:
                m = -velocity

                def old_bit(c: int, _s: int = s, _p: object = p, _m: int = m) -> int:
                    if 0 <= c < w:
                        return ca_state_bit(_s, c)
                    if c >= w:
                        raise RuntimeError("unexpected right-external coordinate in left-moving frame")
                    return _p[c + _m + 1]  # type: ignore[index]

                nxt = 0
                for j in range(w):
                    c = -m + j
                    if eca_bit(rule, old_bit(c - 1), old_bit(c), old_bit(c + 1)):
                        nxt |= 1 << j
            transition[(s, p)] = nxt
            if output_convention == "current_edge":
                output[(s, p)] = ca_state_edge(w, s)
            else:
                output[(s, p)] = ca_state_edge(w, nxt)
    used_outputs = unique_in_order(output.values())
    init = parse_initial_states(initial_states, w)
    meta: Dict[str, object] = {
        "kind": "ca_frame_shift",
        "field": ECA_FIELD,
        "rule": rule,
        "width": w,
        "velocity": velocity,
        "frame_region": "R_t=[a+v*t, b+v*t)",
        "incoming_side": incoming_side,
        "incoming_site_count": declared_input_bits,
        "incoming_order": "left-to-right spatial order relative to window origin",
        "boundary_model": "port",
        "output_convention": output_convention,
        "state_encoding": "window-local bit i = cell i; cell 0 = leftmost = LSB",
        "per_step_input_alphabet_size": len(input_alphabet),
        "declared_input_alphabet_size": len(input_alphabet),
        "declared_input_symbol_bits": declared_input_bits,
        "declared_output_alphabet_size": 4,
        "declared_output_symbol_bits": 2,
        "declared_interface_bits_per_step": declared_input_bits + 2,
        "declared_interface_bits_per_symbol": declared_input_bits + 2,
        "initial_declaration": initial_declaration_label(initial_states, w),
        "initial_set_size": len(init),
    }
    machine = MealyMachine(
        name=(
            f"frame_shift(rule={rule},w={w},v={velocity},"
            f"output={output_convention},initial={meta['initial_declaration']})"
        ),
        input_alphabet=input_alphabet,
        output_alphabet=used_outputs,
        states=states,
        transition=transition,
        output=output,
        initial_states=init,
        meta=meta,
    )
    validate_mealy(machine)
    return machine


def direct_line_step(rule: int, length: int, state: int) -> int:
    """Open-boundary (zero outside) synchronous update of a length-L line."""
    out = 0
    for i in range(length):
        left = ca_state_bit(state, i - 1) if i > 0 else 0
        center = ca_state_bit(state, i)
        right = ca_state_bit(state, i + 1) if i + 1 < length else 0
        if eca_bit(rule, left, center, right):
            out |= 1 << i
    return out


def frame_shift_replay_check(
    rule: int,
    w: int,
    velocity: int,
    T: int,
    initial_rows: Optional[Iterable[int]] = None,
) -> Dict[str, object]:
    """Exact replay check of the frame-shift primitive against a direct line.

    A wide open-boundary finite line is simulated directly from each chosen
    initial window row.  At every step the frame transducer is fed the leading
    external sites read from the direct line, and its output and next window
    row are compared with the direct line's moving window.  Padding is chosen
    wider than the maximal causal cone for T steps, so line boundaries never
    influence the window.
    """
    if not isinstance(T, int) or isinstance(T, bool) or T < 0:
        raise ValueError("T must be integer >= 0")
    machine = frame_shift_transducer(rule, w, velocity)
    if initial_rows is None:
        rows = range(1 << w)
    else:
        rows = list(initial_rows)
    span = abs(velocity)
    pad = (span + 1) * (T + 2) + 4
    length = 2 * pad + w + span * T + 2
    checks = 0
    failures: List[Dict[str, object]] = []
    for row in rows:
        line = row << pad  # window initially at positions pad..pad+w-1
        frame_state = row
        for t in range(T):
            start = pad + velocity * t
            # Read line rows over t..T.
            if velocity == 0:
                u = (
                    ca_state_bit(line, start - 1) if start - 1 >= 0 else 0,
                    ca_state_bit(line, start + w) if start + w < length else 0,
                )
            elif velocity > 0:
                v = velocity
                u = tuple(
                    ca_state_bit(line, start + w + k) if start + w + k < length else 0
                    for k in range(v + 1)
                )
            else:
                m = -velocity
                u = tuple(
                    ca_state_bit(line, start - (m + 1) + k) if start - (m + 1) + k >= 0 else 0
                    for k in range(m + 1)
                )
            expected_next_line = direct_line_step(rule, length, line)
            next_start = pad + velocity * (t + 1)
            expected_window_next = 0
            for j in range(w):
                if ca_state_bit(expected_next_line, next_start + j):
                    expected_window_next |= 1 << j
            next_frame_state = machine.transition[(frame_state, u)]
            out = machine.output[(frame_state, u)]
            expected_out = (
                ca_state_edge(w, frame_state)
                if machine.meta["output_convention"] == "current_edge"
                else ca_state_edge(w, expected_window_next)
            )
            checks += 2
            if next_frame_state != expected_window_next:
                failures.append(
                    {
                        "row": row,
                        "t": t,
                        "kind": "transition",
                        "got": next_frame_state,
                        "expected": expected_window_next,
                    }
                )
            if out != expected_out:
                failures.append(
                    {"row": row, "t": t, "kind": "output", "got": out, "expected": expected_out}
                )
            if failures:
                break
            frame_state = next_frame_state
            line = expected_next_line
        if failures:
            break
    return {
        "rule": rule,
        "width": w,
        "velocity": velocity,
        "T": T,
        "line_length": length,
        "checks": checks,
        "failures": failures,
    }


# =============================================================================
# 7. Hypotheses H1--H5: exact measurement definitions and finite-window checks
# =============================================================================


HYPOTHESIS_DEFINITIONS: Dict[str, Dict[str, object]] = {
    "H1": {
        "name": "constant",
        "coordinates": ("state_bits", "state_count", "layered_program_bits"),
        "measurement_definition": (
            "Along a declared scaling schedule (w_k,T_k) with exact region cost "
            "tuple M_k, H1 measures whether state_bits(k)=ceil(log2(layered_state_count(k))) "
            "is bounded above by a constant independent of k (equivalently state_count(k) "
            "and table/program entries are bounded). Exact finite-window proxy: spread "
            "max_k state_bits(k)-min_k state_bits(k); no asymptotic claim is made from a finite window."
        ),
        "finite_window_proxy": "state_bits_constant_on_window = (max state_bits == min state_bits)",
    },
    "H2": {
        "name": "logarithmic",
        "coordinates": ("state_bits",),
        "measurement_definition": (
            "For dyadic spatial scale w_k=2^k (k>=1), H2 measures the exact rational "
            "sequence state_bits(k)/log2(w_k)=state_bits(k)/k and whether it is bounded "
            "above and below by positive constants as k grows. Exact finite-window output: "
            "the list of exact Fractions and whether all are positive; no fit or exponent claim."
        ),
        "finite_window_proxy": "ratios_all_positive = all(state_bits(k)/k > 0)",
    },
    "H3": {
        "name": "boundary-proportional",
        "coordinates": ("state_bits", "boundary_bits"),
        "measurement_definition": (
            "Declared temporal boundary size is boundary_bits(k)=T_k*interface_bits_per_step"
            " + (2 if include_terminal_edge else 0), i.e. the exact number of declared boundary "
            "port bits exposed across the region (per-step input+output port bits times T_k plus "
            "the declared terminal edge pair). H3 measures the exact rational sequence "
            "state_bits(k)/boundary_bits(k) and whether it is bounded above and below by positive "
            "constants; finite windows report exact Fractions only."
        ),
        "finite_window_proxy": "ratios_all_positive = all(state_bits(k)/boundary_bits(k) > 0)",
    },
    "H4": {
        "name": "rapid/full-state",
        "coordinates": ("state_bits", "state_count", "layered_program_bits"),
        "measurement_definition": (
            "H4 measures state_bits(k)/w_k (full-state fraction, in [0,1]) and state_count(k)=2^{state_bits(k)}. "
            "The asymptotic definition of rapid/full-state growth is liminf_k state_bits(k)/w_k > 0 "
            "(state count at least exponential in block width w_k; full-state when the ratio tends to 1), "
            "with layered_program_bits(k) reported separately. Finite windows report exact Fractions only."
        ),
        "finite_window_proxy": (
            "ratios_all_positive = all(state_bits(k)/w_k > 0); "
            "full_state_at_last_scale = (state_bits(last) == w_last)"
        ),
    },
    "H5": {
        "name": "recursive/self-similar summary",
        "coordinates": (
            "state_bits",
            "state_bits/w",
            "state_bits/log2(w)",
            "state_bits/boundary_bits",
            "layered_program_bits/w",
            "layered_program_bits/boundary_bits",
        ),
        "measurement_definition": (
            "For each scale k define the exact scale-normalized profile P_k of cost coordinates "
            "(Fractions): state_bits/w, state_bits/k (w=2^k), state_bits/boundary_bits, "
            "layered_program_bits/w, layered_program_bits/boundary_bits. H5 measures exact "
            "recurrence of this declared summary along the schedule via P_{k+1} == P_k. This is "
            "a necessary-condition cost-profile proxy; full quotient-transducer isomorphism under "
            "a declared interface rescaling map is an additional check left to sibling lanes."
        ),
        "finite_window_proxy": "consecutive_profile_records = list of exact equality booleans P_{k+1}==P_k",
    },
}


def normalized_cost_profile(row: Dict[str, object]) -> Dict[str, object]:
    """Exact Fraction scale-normalized profile P_k for one measurement row."""
    w = int(row["width"])  # type: ignore[arg-type]
    k = int(row["k"])  # type: ignore[arg-type]
    state_bits = int(row["state_bits"])  # type: ignore[arg-type]
    program_bits = int(row["layered_program_bits"])  # type: ignore[arg-type]
    boundary_bits = int(row["boundary_bits"])  # type: ignore[arg-type]
    profile: Dict[str, object] = {
        "state_bits_per_width": Fraction(state_bits, w),
        "state_bits_per_boundary_bits": (
            Fraction(state_bits, boundary_bits) if boundary_bits > 0 else None
        ),
        "program_bits_per_width": Fraction(program_bits, w),
        "program_bits_per_boundary_bits": (
            Fraction(program_bits, boundary_bits) if boundary_bits > 0 else None
        ),
    }
    if w == (1 << k) and k > 0:
        profile["state_bits_per_log2_width"] = Fraction(state_bits, k)
    else:
        profile["state_bits_per_log2_width"] = None
    return profile


def hypothesis_measurement_rows(
    rule: int,
    schedule: Sequence[Tuple[int, int, int]],
    boundary_model: str = "port",
    initial_states: object = "all",
    output_convention: str = "current_edge",
    include_terminal_edge: bool = True,
    include_time_invariant_quotient: bool = False,
) -> List[Dict[str, object]]:
    """Compute exact measurement rows for a declared (k,w_k,T_k) schedule.

    Each row records the exact layered finite-horizon cost tuple and exact
    normalized profile Fractions.  No asymptotic verdict is inferred here.
    """
    rows: List[Dict[str, object]] = []
    for k, w, T in schedule:
        analysis = finite_horizon_region_analysis(
            rule,
            w,
            T,
            boundary_model=boundary_model,
            initial_states=initial_states,
            output_convention=output_convention,
            include_terminal_edge=include_terminal_edge,
            include_time_invariant_quotient=include_time_invariant_quotient,
        )
        row: Dict[str, object] = {
            "k": k,
            "width": w,
            "T": T,
            "state_bits": analysis["layered_state_bits"],
            "state_count": analysis["layered_state_count"],
            "horizon_state_count_all": analysis["horizon_class_count_all"],
            "horizon_state_bits_all": analysis["horizon_state_bits_all"],
            "layered_level_class_counts": analysis["layered_level_class_counts"],
            "layered_level_reachable_counts": analysis["layered_level_reachable_counts"],
            "layered_used_program_entries": analysis["layered_used_program_entries"],
            "layered_program_bits": analysis["layered_program_bits"],
            "layered_full_table_entries": analysis["layered_full_table_entries"],
            "boundary_bits": analysis["boundary_bits"],
            "declared_interface_bits_per_step": analysis["declared_interface_bits_per_step"],
            "declared_input_symbol_bits": analysis["declared_input_symbol_bits"],
            "declared_output_symbol_bits": analysis["declared_output_symbol_bits"],
            "clock_time_invariant_bits": analysis["clock_time_invariant_bits"],
            "clock_explicit_phase_stream_bits": analysis["clock_explicit_phase_stream_bits"],
            "clock_explicit_phase_generator_state_bits": analysis[
                "clock_explicit_phase_generator_state_bits"
            ],
        }
        row["normalized_profile"] = normalized_cost_profile(row)
        rows.append(row)
    return rows


def hypothesis_finite_window_summary(rows: Sequence[Dict[str, object]]) -> Dict[str, object]:
    """Exact finite-window measurement sequences and equality booleans only."""
    state_bits = [int(r["state_bits"]) for r in rows]
    state_counts = [int(r["state_count"]) for r in rows]
    widths = [int(r["width"]) for r in rows]
    ks = [int(r["k"]) for r in rows]
    boundary_bits = [int(r["boundary_bits"]) for r in rows]
    h2_ratios = [
        Fraction(sb, k) for sb, k, w in zip(state_bits, ks, widths) if w == (1 << k) and k > 0
    ]
    h3_ratios = [
        Fraction(sb, bb) for sb, bb in zip(state_bits, boundary_bits) if bb > 0
    ]
    h4_ratios = [Fraction(sb, w) for sb, w in zip(state_bits, widths)]
    profiles = [r["normalized_profile"] for r in rows]
    recurrence = [profiles[i + 1] == profiles[i] for i in range(len(profiles) - 1)]
    return {
        "state_bits_sequence": state_bits,
        "state_count_sequence": state_counts,
        "H1": {
            "spread": (max(state_bits) - min(state_bits)) if state_bits else 0,
            "state_bits_constant_on_window": (max(state_bits) == min(state_bits))
            if state_bits
            else True,
        },
        "H2": {
            "state_bits_per_log2_width": h2_ratios,
            "ratios_all_positive": all(r > 0 for r in h2_ratios) if h2_ratios else None,
        },
        "H3": {
            "state_bits_per_boundary_bits": h3_ratios,
            "ratios_all_positive": all(r > 0 for r in h3_ratios) if h3_ratios else None,
        },
        "H4": {
            "state_bits_per_width": h4_ratios,
            "ratios_all_positive": all(r > 0 for r in h4_ratios) if h4_ratios else None,
            "full_state_at_last_scale": (state_bits[-1] == widths[-1]) if state_bits else None,
        },
        "H5": {
            "consecutive_profile_records": recurrence,
            "consecutive_profile_matches": sum(1 for x in recurrence if x),
        },
        "note": (
            "Exact finite-window supporting measurements only; no asymptotic "
            "hypothesis is proved or refuted from this window."
        ),
    }


def schedule_dyadic(k_values: Sequence[int], T_function: Callable[[int], int]) -> List[Tuple[int, int, int]]:
    """Build declared dyadic schedule rows (k, w_k=2^k, T_k)."""
    out: List[Tuple[int, int, int]] = []
    for k in k_values:
        w = 1 << k
        T = T_function(k)
        out.append((k, w, T))
    return out
