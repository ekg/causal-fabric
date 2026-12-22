"""Round-9 exact finite boundary-transducer benchmark core.

Model declaration
-----------------
Rule convention (same as ``context.md``):
    f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1.

Block transducer for width ``w >= 1``:
  * state ``x`` in ``{0,1}^w``; bit ``i`` is cell ``i`` (i=0 left edge,
    i=w-1 right edge);
  * declared initial-state set: all ``2^w`` rows;
  * boundary input alphabet ``U`` is one of ``BOUNDARY_ALPHABETS`` (each
    symbol is a pair ``u=(u_L, u_R)`` and carries two physical boundary
    ports);
  * one-step transition ``delta(x, u)``:
        x'_i = f_R(l_i, x_i, h_i),
        l_i = u_L if i == 0 else x_{i-1},
        h_i = u_R if i == w-1 else x_{i+1};
  * observation map ``o(x)`` is one of ``OBS_CONVENTIONS`` (tuples of
    port bit-tuples); the default ``current_edges`` exposes
    ``y=(x_{t,0}, x_{t,w-1})`` as two 1-bit ports;
  * horizon ``T >= 0``: declared input words are *all* words
    ``u_0, ..., u_{T-1}`` of length ``T`` in ``U^T``;
    state-output conventions observe ``o(x_0), ..., o(x_T)``, while
    ``post_edges`` observes ``o(x_1), ..., o(x_T)`` (initial output omitted,
    i.e. a Mealy output read after each input step).

Everything in this module is exact deterministic finite arithmetic: integer
indices, Boolean/GF(2) bits, and integer counts.  No floating point, sampling,
or wall-clock timing is used.

Behavioral equivalence over horizon ``T``: states are equivalent when every
declared input word of length ``T`` produces the same output trace.  For a
state-output convention the partition is the Moore refinement ``P_T``
(``P_0`` groups by ``o(x)``; each step splits by successor classes).  For
``post_edges`` it is the Mealy refinement ``P_T`` (``P_0`` is universal; each
step splits by transition outputs and successor classes).  The stabilized
partition (refinement fixed point) is the minimal causal realization
(Myhill-Nerode quotient) of the declared transducer.

Bounded panels are supporting evidence only; no asymptotic claim is encoded by
this module.
"""
from __future__ import annotations

from itertools import product
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

U_FULL4: Tuple[Tuple[int, int], ...] = ((0, 0), (0, 1), (1, 0), (1, 1))
U_SYMMETRIC2: Tuple[Tuple[int, int], ...] = ((0, 0), (1, 1))
U_ZERO1: Tuple[Tuple[int, int], ...] = ((0, 0),)

BOUNDARY_ALPHABETS: Dict[str, Tuple[Tuple[int, int], ...]] = {
    "full4": U_FULL4,
    "symmetric2": U_SYMMETRIC2,
    "zero1": U_ZERO1,
}

OBS_CONVENTIONS: Tuple[str, ...] = (
    "current_edges",
    "edges_bundled",
    "left_edge",
    "right_edge",
    "edge_xor",
    "full_state",
    "full_bundled",
    "post_edges",
)

STATE_OBS_CONVENTIONS: Tuple[str, ...] = tuple(
    o for o in OBS_CONVENTIONS if o != "post_edges"
)

# Cap declared for direct signature enumeration (all input words of length T).
SIGNATURE_MAX_WORDS = 256


class CapExceeded(RuntimeError):
    """Raised when an exact bounded computation exceeds its declared cap."""


def ceil_log2(n: int) -> int:
    """Smallest b >= 0 with 2^b >= n; defined for n >= 1."""
    if n < 1:
        raise ValueError("ceil_log2 expects a positive integer")
    return 0 if n == 1 else (n - 1).bit_length()


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def state_bits(w: int, state: int) -> Tuple[int, ...]:
    return tuple((state >> i) & 1 for i in range(w))


def encode_bits(bits: Sequence[int]) -> int:
    out = 0
    for i, bit in enumerate(bits):
        out |= (bit & 1) << i
    return out


def step_state(rule: int, w: int, state: int, boundary: Tuple[int, int]) -> int:
    """One block step with external boundary pair (u_L, u_R)."""
    u_l, u_r = boundary
    bits = state_bits(w, state)
    out = 0
    for i in range(w):
        left = u_l if i == 0 else bits[i - 1]
        center = bits[i]
        right = u_r if i == w - 1 else bits[i + 1]
        out |= rule_bit(rule, left, center, right) << i
    return out


def observation_ports(w: int, state: int, obs: str) -> Tuple[Tuple[int, ...], ...]:
    """Output ports of a state under the declared observation convention.

    ``current_edges`` always exposes two 1-bit ports; for ``w == 1`` both
    ports read the same cell (declared duplicate-interface convention).
    """
    bits = state_bits(w, state)
    if obs in ("current_edges", "post_edges"):
        return ((bits[0],), (bits[-1],))
    if obs == "edges_bundled":
        if w == 1:
            return ((bits[0],),)
        return ((bits[0], bits[-1]),)
    if obs == "left_edge":
        return ((bits[0],),)
    if obs == "right_edge":
        return ((bits[-1],),)
    if obs == "edge_xor":
        return ((bits[0] ^ bits[-1],),)
    if obs == "full_state":
        return tuple((b,) for b in bits)
    if obs == "full_bundled":
        return (bits,)
    raise ValueError(f"unknown observation convention {obs!r}")


def observation_symbol(w: int, state: int, obs: str) -> Tuple[int, ...]:
    """Flat output symbol used for state equality under ``obs``."""
    ports = observation_ports(w, state, obs)
    return tuple(bit for port in ports for bit in port)


def observation_stats(w: int, obs: str) -> Dict[str, Any]:
    ports = observation_ports(w, 0, obs)
    symbols = {
        observation_symbol(w, s, obs) for s in range(1 << w)
    }
    widths = tuple(len(port) for port in ports)
    return {
        "port_widths": widths,
        "output_ports": len(widths),
        "output_interface_bits_per_step": sum(widths),
        "output_alphabet_size": len(symbols),
        "output_symbol_bits": ceil_log2(len(symbols)),
        "initial_observed": obs != "post_edges",
    }


_TRANSITION_CACHE: Dict[
    Tuple[int, int, Tuple[Tuple[int, int], ...]],
    Tuple[Tuple[int, ...], ...],
] = {}


def transition_table(
    rule: int, w: int, alphabet: Tuple[Tuple[int, int], ...]
) -> Tuple[Tuple[int, ...], ...]:
    """Deterministic transition table: rows=states, columns=input symbols."""
    key = (rule, w, alphabet)
    cached = _TRANSITION_CACHE.get(key)
    if cached is not None:
        return cached
    n = 1 << w
    trans = []
    for state in range(n):
        row = tuple(step_state(rule, w, state, sym) for sym in alphabet)
        trans.append(row)
    table = tuple(trans)
    _TRANSITION_CACHE[key] = table
    return table


def _classes_from_keys(
    n_states: int, keys: Sequence[Any]
) -> Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]]:
    groups: Dict[Any, List[int]] = {}
    for state, key in enumerate(keys):
        groups.setdefault(key, []).append(state)
    ordered = sorted(groups.values(), key=lambda g: g[0])
    class_of = [0] * n_states
    for cid, members in enumerate(ordered):
        for state in members:
            class_of[state] = cid
    return tuple(class_of), tuple(tuple(g) for g in ordered)


def _moore_initial_classes(
    w: int, obs: str
) -> Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]]:
    keys = [observation_symbol(w, s, obs) for s in range(1 << w)]
    return _classes_from_keys(1 << w, keys)


def _moore_refine_once(
    classes: Tuple[int, ...],
    trans: Tuple[Tuple[int, ...], ...],
) -> Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]]:
    keys = []
    for state, row in enumerate(trans):
        keys.append(
            (classes[state], tuple(classes[nxt] for nxt in row))
        )
    return _classes_from_keys(len(trans), keys)


def _mealy_initial_classes(n_states: int) -> Tuple[int, ...]:
    return tuple(0 for _ in range(n_states))


def _mealy_out(
    w: int, trans: Tuple[Tuple[int, ...], ...], underlying_obs: str
) -> Tuple[Tuple[Tuple[int, ...], ...], ...]:
    return tuple(
        tuple(observation_symbol(w, nxt, underlying_obs) for nxt in row)
        for row in trans
    )


def _mealy_refine_once(
    classes: Tuple[int, ...],
    trans: Tuple[Tuple[int, ...], ...],
    mealy_out: Tuple[Tuple[Tuple[int, ...], ...], ...],
) -> Tuple[Tuple[int, ...], Tuple[Tuple[int, ...], ...]]:
    keys = []
    for state, row in enumerate(trans):
        keys.append(
            (
                classes[state],
                tuple(
                    (mealy_out[state][b], classes[nxt])
                    for b, nxt in enumerate(row)
                ),
            )
        )
    return _classes_from_keys(len(trans), keys)


def _profile_uncached(
    rule: int,
    w: int,
    alphabet: Tuple[Tuple[int, int], ...],
    obs: str,
    max_horizon: int,
    stabilize: bool,
) -> Dict[str, Any]:
    if max_horizon < 0:
        raise ValueError("max_horizon must be nonnegative")
    n_states = 1 << w
    trans = transition_table(rule, w, alphabet)
    if obs == "post_edges":
        mealy_out = _mealy_out(w, trans, "current_edges")
        classes = _mealy_initial_classes(n_states)
        counts = [1]
        partitions = [classes]
        max_steps = (n_states + 1) if stabilize else max_horizon
        stabilized = False
        stabilization_round: Optional[int] = None
        for depth in range(max_steps):
            new_classes, groups = _mealy_refine_once(
                classes, trans, mealy_out
            )
            new_count = len(groups)
            if new_count == counts[-1]:
                stabilized = True
                stabilization_round = depth
                break
            classes = new_classes
            partitions.append(classes)
            counts.append(new_count)
        if not stabilize and not stabilized:
            stabilized = stabilization_round is not None
        return {
            "kind": "mealy",
            "partitions": tuple(partitions),
            "counts": tuple(counts),
            "stabilized": stabilized,
            "stabilization_round": stabilization_round,
        }

    classes, _ = _moore_initial_classes(w, obs)
    counts = [len(set(classes))]
    partitions = [classes]
    max_steps = (n_states + 1) if stabilize else max_horizon
    stabilized = False
    stabilization_round = None
    for depth in range(max_steps):
        new_classes, groups = _moore_refine_once(classes, trans)
        new_count = len(groups)
        if new_count == counts[-1]:
            stabilized = True
            stabilization_round = depth
            break
        classes = new_classes
        partitions.append(classes)
        counts.append(new_count)
    if not stabilize and not stabilized:
        stabilized = stabilization_round is not None
    return {
        "kind": "moore",
        "partitions": tuple(partitions),
        "counts": tuple(counts),
        "stabilized": stabilized,
        "stabilization_round": stabilization_round,
    }


_PROFILE_CACHE: Dict[Tuple[Any, ...], Dict[str, Any]] = {}


def profile(
    rule: int,
    w: int,
    alphabet: Tuple[Tuple[int, int], ...],
    obs: str,
    max_horizon: int,
    stabilize: bool = False,
) -> Dict[str, Any]:
    """Exact refinement profile up to ``max_horizon`` (or fixed point)."""
    key = (rule, w, alphabet, obs, max_horizon, stabilize)
    cached = _PROFILE_CACHE.get(key)
    if cached is None:
        cached = _profile_uncached(
            rule, w, alphabet, obs, max_horizon, stabilize
        )
        _PROFILE_CACHE[key] = cached
    return cached


def horizon_classes(
    rule: int, w: int, alphabet: Tuple[Tuple[int, int], ...], obs: str, T: int
) -> Tuple[int, ...]:
    prof = profile(rule, w, alphabet, obs, max_horizon=T, stabilize=False)
    partitions = prof["partitions"]
    if T < len(partitions):
        return partitions[T]
    return partitions[-1]


def horizon_state_count(
    rule: int, w: int, alphabet: Tuple[Tuple[int, int], ...], obs: str, T: int
) -> int:
    prof = profile(rule, w, alphabet, obs, max_horizon=T, stabilize=False)
    counts = prof["counts"]
    if T < len(counts):
        return counts[T]
    return counts[-1]


def stabilized_classes(
    rule: int, w: int, alphabet: Tuple[Tuple[int, int], ...], obs: str
) -> Tuple[Tuple[int, ...], int, bool]:
    prof = profile(
        rule, w, alphabet, obs, max_horizon=0, stabilize=True
    )
    return (
        prof["partitions"][-1],
        prof["counts"][-1],
        prof["stabilized"],
    )


def direct_signature_partition(
    rule: int,
    w: int,
    alphabet: Tuple[Tuple[int, int], ...],
    obs: str,
    T: int,
    max_words: int = SIGNATURE_MAX_WORDS,
) -> Tuple[Tuple[int, ...], int]:
    """Definition-based horizon-``T`` partition over all input words.

    Enumerates every word in ``U^T`` and groups states by the complete output
    trace.  Raises ``CapExceeded`` if ``|U|^T > max_words``.
    """
    n_inputs = len(alphabet)
    n_words = n_inputs ** T
    if n_words > max_words:
        raise CapExceeded(
            f"|U|^T={n_words} exceeds max_words={max_words} "
            f"(rule={rule}, w={w}, T={T})"
        )
    n_states = 1 << w
    trans = transition_table(rule, w, alphabet)
    initial_observed = obs != "post_edges"
    underlying = "current_edges" if obs == "post_edges" else obs
    out_syms = [
        observation_symbol(w, s, underlying) for s in range(n_states)
    ]
    words = list(product(range(n_inputs), repeat=T))
    keys = []
    for state in range(n_states):
        traces = []
        for word in words:
            cur = state
            seq: List[Tuple[int, ...]] = []
            if initial_observed:
                seq.append(out_syms[cur])
            for sym_index in word:
                cur = trans[cur][sym_index]
                seq.append(out_syms[cur])
            traces.append(tuple(seq))
        keys.append(tuple(traces))
    classes, groups = _classes_from_keys(n_states, keys)
    return classes, len(groups)


# ---------------------------------------------------------------------------
# Additive (affine) rank formula
# ---------------------------------------------------------------------------


def affine_parts(
    rule: int,
) -> Optional[Tuple[Tuple[int, int, int], int]]:
    """Return ((a,b,c), constant) if rule is affine, else None."""
    e = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ e
    b = rule_bit(rule, 0, 1, 0) ^ e
    c = rule_bit(rule, 0, 0, 1) ^ e
    for left in (0, 1):
        for center in (0, 1):
            for right in (0, 1):
                expected = (
                    e
                    ^ (a & left)
                    ^ (b & center)
                    ^ (c & right)
                )
                if rule_bit(rule, left, center, right) != expected:
                    return None
    return (a, b, c), e


def affine_rules() -> List[Tuple[int, Tuple[int, int, int], int]]:
    out = []
    for rule in range(256):
        parts = affine_parts(rule)
        if parts is not None:
            out.append((rule, parts[0], parts[1]))
    return out


def linear_part_coeffs(rule: int) -> Tuple[int, int, int]:
    """Linear ANF coefficients (a,b,c) of any rule, dropping nonlinear terms."""
    e = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ e
    b = rule_bit(rule, 0, 1, 0) ^ e
    c = rule_bit(rule, 0, 0, 1) ^ e
    return a, b, c


def formula_rank(a: int, b: int, c: int, w: int, T: int) -> int:
    """Additive rank formula reproduced from round9_coord_horizon/core.py."""
    if w < 1 or T < 0:
        raise ValueError("w>=1 and T>=0 required")
    if a == 0 and c == 0:
        return min(w, 1 if w == 1 else 2)
    if a != c:
        return min(w, T + 2)
    return min(w, 2 * T + 2)


def formula_state_count(a: int, b: int, c: int, w: int, T: int) -> int:
    return 1 << formula_rank(a, b, c, w, T)


def affine_formula_states(rule: int, w: int, T: int) -> Optional[int]:
    parts = affine_parts(rule)
    if parts is None:
        return None
    (a, b, c), _e = parts
    return formula_state_count(a, b, c, w, T)


def linear_part_formula_states(rule: int, w: int, T: int) -> int:
    """Extrapolation of the additive formula via the rule's linear ANF part.

    Outside the affine theorem domain; used only to exhibit failure cases.
    """
    a, b, c = linear_part_coeffs(rule)
    return formula_state_count(a, b, c, w, T)


# ---------------------------------------------------------------------------
# Quotient and cost vector
# ---------------------------------------------------------------------------


def quotient_transducer(
    rule: int,
    w: int,
    alphabet: Tuple[Tuple[int, int], ...],
    obs: str,
) -> Dict[str, Any]:
    """Minimal stabilized quotient transducer of the declared block.

    Returns quotient states/transitions, representative original states,
    well-definedness counters, and quotient state count.  For Moore
    conventions the per-state quotient output is included; for ``post_edges``
    the transition output is included.
    """
    classes, q, stabilized = stabilized_classes(rule, w, alphabet, obs)
    if not stabilized:
        raise RuntimeError(
            f"refinement did not stabilize (rule={rule}, w={w}, obs={obs})"
        )
    n_states = 1 << w
    trans = transition_table(rule, w, alphabet)
    representatives = [None] * q
    for state in range(n_states):
        cid = classes[state]
        if representatives[cid] is None:
            representatives[cid] = state
    qtrans = []
    for cid in range(q):
        rep = representatives[cid]
        qtrans.append(tuple(classes[nxt] for nxt in trans[rep]))
    underlying = "current_edges" if obs == "post_edges" else obs
    state_out = [
        observation_symbol(w, s, underlying) for s in range(n_states)
    ]
    transition_consistent = all(
        qtrans[classes[state]][b] == classes[trans[state][b]]
        for state in range(n_states)
        for b in range(len(alphabet))
    )
    output_consistent = True
    mealy_out = None
    if obs == "post_edges":
        mealy_out = []
        for cid in range(q):
            rep = representatives[cid]
            mealy_out.append(
                tuple(
                    state_out[nxt] for nxt in trans[rep]
                )
            )
        output_consistent = all(
            mealy_out[classes[state]][b] == state_out[trans[state][b]]
            for state in range(n_states)
            for b in range(len(alphabet))
        )
        qout = None
    else:
        qout = [state_out[rep] for rep in representatives]
        output_consistent = all(
            qout[classes[state]] == state_out[state]
            for state in range(n_states)
        )
    return {
        "q": q,
        "classes": classes,
        "representatives": tuple(representatives),
        "trans": tuple(qtrans),
        "outputs": tuple(qout) if qout is not None else None,
        "mealy_outputs": tuple(mealy_out) if mealy_out is not None else None,
        "transition_well_defined": transition_consistent,
        "output_well_defined": output_consistent,
        "stabilized": stabilized,
    }


def minimize_raw_automaton(
    n_states: int,
    trans: Tuple[Tuple[int, ...], ...],
    outputs: Optional[Sequence[Any]] = None,
    mealy_outputs: Optional[Tuple[Tuple[Any, ...], ...]] = None,
    initial_observed: bool = True,
) -> Dict[str, Any]:
    """Stabilized Moore/Mealy minimization on an arbitrary finite automaton."""
    if initial_observed:
        if outputs is None:
            raise ValueError("state outputs required for initial_observed=True")
        keys = list(outputs)
        classes, groups = _classes_from_keys(n_states, keys)
        counts = [len(groups)]
        max_steps = n_states + 1
        for depth in range(max_steps):
            new_classes, new_groups = _moore_refine_once(classes, trans)
            if len(new_groups) == counts[-1]:
                return {
                    "classes": classes,
                    "class_count": counts[-1],
                    "stabilized": True,
                    "stabilization_round": depth,
                }
            classes = new_classes
            counts.append(len(new_groups))
        return {
            "classes": classes,
            "class_count": counts[-1],
            "stabilized": False,
            "stabilization_round": None,
        }
    if mealy_outputs is None:
        raise ValueError("mealy outputs required for initial_observed=False")
    classes = _mealy_initial_classes(n_states)
    counts = [1]
    max_steps = n_states + 1
    for depth in range(max_steps):
        new_classes, new_groups = _mealy_refine_once(
            classes, trans, mealy_outputs
        )
        if len(new_groups) == counts[-1]:
            return {
                "classes": classes,
                "class_count": counts[-1],
                "stabilized": True,
                "stabilization_round": depth,
            }
        classes = new_classes
        counts.append(len(new_groups))
    return {
        "classes": classes,
        "class_count": counts[-1],
        "stabilized": False,
        "stabilization_round": None,
    }


def cost_vector(
    rule: int,
    w: int,
    alphabet_name: str,
    obs: str,
    T: int,
    q_horizon: int,
    q_stabilized: int,
) -> Dict[str, Any]:
    """Declared cost-vector entry; components are kept separate."""
    alphabet = BOUNDARY_ALPHABETS[alphabet_name]
    n_inputs = len(alphabet)
    stats = observation_stats(w, obs)
    input_interface_bits = 2  # physical boundary pair (u_L, u_R)
    input_alphabet_bits = ceil_log2(n_inputs)
    output_interface_bits = stats["output_interface_bits_per_step"]
    sb_h = ceil_log2(q_horizon)
    sb_s = ceil_log2(q_stabilized)
    trans_entries_h = q_horizon * n_inputs
    trans_entries_s = q_stabilized * n_inputs
    out_entries_h = q_horizon
    out_entries_s = q_stabilized
    trans_bits_h = trans_entries_h * sb_h
    trans_bits_s = trans_entries_s * sb_s
    out_table_bits_h = out_entries_h * output_interface_bits
    out_table_bits_s = out_entries_s * output_interface_bits
    program_bits_h = trans_bits_h + out_table_bits_h
    program_bits_s = trans_bits_s + out_table_bits_s
    encoder_bits_h = (1 << w) * sb_h
    encoder_bits_s = (1 << w) * sb_s
    return {
        "rule": rule,
        "w": w,
        "T": T,
        "boundary_alphabet": alphabet_name,
        "alphabet_size": n_inputs,
        "observation": obs,
        "initial_observed": stats["initial_observed"],
        "q_horizon": q_horizon,
        "state_bits_horizon": sb_h,
        "q_stabilized": q_stabilized,
        "state_bits_stabilized": sb_s,
        "input_ports": 2,
        "input_interface_bits_per_step": input_interface_bits,
        "input_alphabet_bits_per_step": input_alphabet_bits,
        "output_ports": stats["output_ports"],
        "output_port_widths": list(stats["port_widths"]),
        "output_interface_bits_per_step": output_interface_bits,
        "output_alphabet_size": stats["output_alphabet_size"],
        "output_symbol_bits": stats["output_symbol_bits"],
        "transition_entries_horizon": trans_entries_h,
        "transition_bits_horizon": trans_bits_h,
        "output_table_entries_horizon": out_entries_h,
        "output_table_bits_horizon": out_table_bits_h,
        "program_bits_table_horizon": program_bits_h,
        "program_bits_rule": 8,
        "encoder_table_bits_horizon": encoder_bits_h,
        "transition_entries_stabilized": trans_entries_s,
        "transition_bits_stabilized": trans_bits_s,
        "output_table_entries_stabilized": out_entries_s,
        "output_table_bits_stabilized": out_table_bits_s,
        "program_bits_table_stabilized": program_bits_s,
        "encoder_table_bits_stabilized": encoder_bits_s,
        "clock_bits": 0,
        "interface_bits_per_step": input_interface_bits + output_interface_bits,
    }


COST_VECTOR_COLUMNS: Tuple[str, ...] = (
    "panel",
    "rule",
    "w",
    "T",
    "boundary_alphabet",
    "alphabet_size",
    "observation",
    "initial_observed",
    "q_horizon",
    "state_bits_horizon",
    "q_stabilized",
    "state_bits_stabilized",
    "input_ports",
    "input_interface_bits_per_step",
    "input_alphabet_bits_per_step",
    "output_ports",
    "output_port_widths",
    "output_interface_bits_per_step",
    "output_alphabet_size",
    "output_symbol_bits",
    "transition_entries_horizon",
    "transition_bits_horizon",
    "output_table_entries_horizon",
    "output_table_bits_horizon",
    "program_bits_table_horizon",
    "program_bits_rule",
    "encoder_table_bits_horizon",
    "transition_entries_stabilized",
    "transition_bits_stabilized",
    "output_table_entries_stabilized",
    "output_table_bits_stabilized",
    "program_bits_table_stabilized",
    "encoder_table_bits_stabilized",
    "clock_bits",
    "interface_bits_per_step",
)
