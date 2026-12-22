"""Exact radius-one cellular-automaton and Turing-machine simulation helpers.

All computations are exact integer/boolean arithmetic.  The module provides:

* binary radius-one ring simulation and an exact causal-cone predictor;
* general ``q``-ary radius-one ring simulation with explicit rule tables;
* a compiler from a deterministic single-tape Turing machine to a ``q``-ary
  radius-one cellular automaton (one CA step simulates one TM step);
* encoding/decoding helpers between TM configurations and CA rows.

No wall-clock, floating-point, or asymptotic claim is made here.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Binary radius-one CA (reference calibration convention)
# ---------------------------------------------------------------------------


def binary_rule_output(rule: int, left: int, center: int, right: int) -> int:
    """Rule convention ``f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1``."""
    if not 0 <= rule <= 255:
        raise ValueError(rule)
    if left not in (0, 1) or center not in (0, 1) or right not in (0, 1):
        raise ValueError("binary CA symbols must be 0 or 1")
    return (rule >> (4 * left + 2 * center + right)) & 1


def simulate_binary_ring(
    row: Sequence[int], rule: int, steps: int
) -> Tuple[int, ...]:
    if steps < 0:
        raise ValueError("steps must be non-negative")
    n = len(row)
    if n == 0:
        raise ValueError("empty ring")
    current = tuple(int(v) & 1 for v in row)
    for _ in range(steps):
        current = tuple(
            binary_rule_output(
                rule,
                current[(i - 1) % n],
                current[i],
                current[(i + 1) % n],
            )
            for i in range(n)
        )
    return current


def predict_binary_cone(
    point_query: Callable[[int], Tuple[int, int]],
    n: int,
    rule: int,
    index: int,
    steps: int,
) -> Dict[str, int]:
    """Predict ``x_steps[index]`` using only the causal cone.

    ``point_query(pos)`` returns ``(symbol, inspected_nodes)``.  If
    ``2*steps + 1 < n`` the cone is a non-wrapping arc of that width and the
    computation shrinks it by two cells per synchronous step; otherwise the
    whole ring (of size ``n <= 2*steps+1``) is materialized and simulated.

    Returns the predicted value and exact work counters.  This is the
    polynomial-time algorithm for unary ``steps`` on an SLP-compressed row.
    """
    if n <= 0:
        raise ValueError("ring must be nonempty")
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if not 0 <= index < n:
        raise IndexError(index)
    if steps == 0:
        value, visited = point_query(index)
        return {
            "value": value,
            "initial_queries": 1,
            "initial_query_visits": visited,
            "rule_evaluations": 0,
            "max_window": 1,
            "mode": 0,
        }

    if 2 * steps + 1 >= n:
        values: List[int] = []
        visits = 0
        for pos in range(n):
            bit, visited = point_query(pos)
            values.append(bit)
            visits += visited
        evals = 0
        for _ in range(steps):
            new: List[int] = []
            for i in range(n):
                new.append(
                    binary_rule_output(
                        rule,
                        values[(i - 1) % n],
                        values[i],
                        values[(i + 1) % n],
                    )
                )
            values = new
            evals += n
        return {
            "value": values[index],
            "initial_queries": n,
            "initial_query_visits": visits,
            "rule_evaluations": evals,
            "max_window": n,
            "mode": 1,
        }

    width = 2 * steps + 1
    values = []
    visits = 0
    for k in range(width):
        pos = (index - steps + k) % n
        bit, visited = point_query(pos)
        values.append(bit)
        visits += visited
    evals = 0
    for _ in range(steps):
        new_len = len(values) - 2
        values = [
            binary_rule_output(rule, values[k], values[k + 1], values[k + 2])
            for k in range(new_len)
        ]
        evals += new_len
    return {
        "value": values[0],
        "initial_queries": width,
        "initial_query_visits": visits,
        "rule_evaluations": evals,
        "max_window": width,
        "mode": 2,
    }


# ---------------------------------------------------------------------------
# General q-ary radius-one CA
# ---------------------------------------------------------------------------


def build_rule_table(q: int, rule_fn: Callable[[int, int, int], int]) -> List[int]:
    if q <= 0:
        raise ValueError("q must be positive")
    table = [0] * (q ** 3)
    for left in range(q):
        for center in range(q):
            for right in range(q):
                table[(left * q + center) * q + right] = int(
                    rule_fn(left, center, right)
                )
    return table


def table_output(table: Sequence[int], q: int, left: int, center: int, right: int) -> int:
    return table[(left * q + center) * q + right]


def simulate_qary_ring(
    row: Sequence[int],
    q: int,
    rule_fn_or_table,
    steps: int,
) -> Tuple[int, ...]:
    if steps < 0:
        raise ValueError("steps must be non-negative")
    n = len(row)
    if n == 0:
        raise ValueError("empty ring")
    current = tuple(int(v) for v in row)
    for v in current:
        if not 0 <= v < q:
            raise ValueError("symbol out of q-ary alphabet")
    table = rule_fn_or_table if isinstance(rule_fn_or_table, (list, tuple)) else None
    for _ in range(steps):
        nxt: List[int] = []
        for i in range(n):
            l = current[(i - 1) % n]
            c = current[i]
            r = current[(i + 1) % n]
            if table is not None:
                nxt.append(table_output(table, q, l, c, r))
            else:
                nxt.append(int(rule_fn_or_table(l, c, r)))
        current = tuple(nxt)
    return current


def predict_qary_cone(
    symbol_at: Callable[[int], int],
    n: int,
    q: int,
    rule_fn_or_table,
    index: int,
    steps: int,
) -> Dict[str, int]:
    """Cone predictor for q-ary radius-one CA (same shrinking-window proof)."""
    if n <= 0 or not 0 <= index < n or steps < 0:
        raise ValueError("invalid ring/index/horizon")
    table = rule_fn_or_table if isinstance(rule_fn_or_table, (list, tuple)) else None

    def one_step(l: int, c: int, r: int) -> int:
        if table is not None:
            return table_output(table, q, l, c, r)
        return int(rule_fn_or_table(l, c, r))

    if steps == 0:
        return {"value": symbol_at(index), "rule_evaluations": 0, "max_window": 1}
    if 2 * steps + 1 >= n:
        values = [symbol_at(i) for i in range(n)]
        evals = 0
        for _ in range(steps):
            values = [
                one_step(values[(i - 1) % n], values[i], values[(i + 1) % n])
                for i in range(n)
            ]
            evals += n
        return {"value": values[index], "rule_evaluations": evals, "max_window": n}
    width = 2 * steps + 1
    values = [symbol_at((index - steps + k) % n) for k in range(width)]
    evals = 0
    for _ in range(steps):
        new_len = len(values) - 2
        values = [
            one_step(values[k], values[k + 1], values[k + 2])
            for k in range(new_len)
        ]
        evals += new_len
    return {"value": values[0], "rule_evaluations": evals, "max_window": width}


# ---------------------------------------------------------------------------
# Deterministic single-tape Turing machine and its radius-one CA compiler
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TM:
    """Deterministic single-tape TM on a cyclic tape of length ``n``.

    ``delta[(state, symbol)] = (next_state, written_symbol, move)`` with
    ``move in {-1, 0, +1}``.  Halting states leave the configuration
    unchanged forever (an absorbing halt convention convenient for
    prediction at an exact horizon).
    """

    n_symbols: int
    n_states: int
    delta: Dict[Tuple[int, int], Tuple[int, int, int]]
    start_state: int
    halt_states: FrozenSet[int]

    def validate(self) -> None:
        if self.n_symbols <= 0 or self.n_states <= 0:
            raise ValueError("TM must have positive alphabet and state counts")
        if not 0 <= self.start_state < self.n_states:
            raise ValueError("bad start state")
        for (state, sym), (nq, ns, mv) in self.delta.items():
            if not 0 <= state < self.n_states or not 0 <= sym < self.n_symbols:
                raise ValueError("transition state/symbol out of range")
            if not 0 <= nq < self.n_states or not 0 <= ns < self.n_symbols:
                raise ValueError("transition result out of range")
            if mv not in (-1, 0, 1):
                raise ValueError("move must be -1, 0 or +1")
        for state in self.halt_states:
            if not 0 <= state < self.n_states:
                raise ValueError("bad halt state")


def _tm_step(
    tm: TM, tape: List[int], head: int, state: int
) -> Tuple[int, int]:
    n = len(tape)
    if state in tm.halt_states:
        return head, state
    key = (state, tape[head])
    if key not in tm.delta:
        raise KeyError(f"undefined TM transition {key}")
    nq, ns, mv = tm.delta[key]
    tape[head] = ns
    head = (head + mv) % n
    state = nq
    return head, state


def run_tm(
    tm: TM,
    tape: Sequence[int],
    head: int,
    state: Optional[int],
    steps: int,
) -> Tuple[Tuple[int, ...], int, int]:
    tm.validate()
    if steps < 0:
        raise ValueError("steps must be non-negative")
    if not tape:
        raise ValueError("empty tape")
    if state is None:
        state = tm.start_state
    buf = [int(v) for v in tape]
    for v in buf:
        if not 0 <= v < tm.n_symbols:
            raise ValueError("tape symbol out of range")
    n = len(buf)
    head %= n
    for _ in range(steps):
        head, state = _tm_step(tm, buf, head, state)
    return tuple(buf), head, state


def run_tm_trace(
    tm: TM,
    tape: Sequence[int],
    head: int,
    state: Optional[int],
    steps: int,
) -> List[Tuple[Tuple[int, ...], int, int]]:
    tm.validate()
    if steps < 0:
        raise ValueError("steps must be non-negative")
    buf = [int(v) for v in tape]
    n = len(buf)
    head %= n
    if state is None:
        state = tm.start_state
    trace = [(tuple(buf), head, state)]
    for _ in range(steps):
        head, state = _tm_step(tm, buf, head, state)
        trace.append((tuple(buf), head, state))
    return trace


# TM -> CA encoding.  Alphabet size q = A + A*Q.  Plain tape symbol s is 0..A-1;
# a head cell (s, qstate) is encoded as A + s*Q + qstate.


def tm_ca_alphabet_size(tm: TM) -> int:
    return tm.n_symbols + tm.n_symbols * tm.n_states


def encode_head_symbol(tape_symbol: int, state: int, tm: TM) -> int:
    return tm.n_symbols + tape_symbol * tm.n_states + state


def decode_ca_symbol(symbol: int, tm: TM) -> Tuple[int, Optional[int]]:
    a = tm.n_symbols
    if 0 <= symbol < a:
        return symbol, None
    idx = symbol - a
    if idx < 0 or idx >= a * tm.n_states:
        raise ValueError("CA symbol out of range")
    return idx // tm.n_states, idx % tm.n_states


def tape_symbol_of_ca_symbol(symbol: int, tm: TM) -> int:
    return decode_ca_symbol(symbol, tm)[0]


def encode_tm_config(
    tape: Sequence[int], head: int, state: int, tm: TM
) -> Tuple[int, ...]:
    n = len(tape)
    row = list(int(v) for v in tape)
    row[head % n] = encode_head_symbol(row[head % n], state, tm)
    return tuple(row)


def tm_ca_step_symbol(tm: TM, left: int, center: int, right: int) -> int:
    """Local radius-one rule of the TM-simulating q-ary CA.

    On every configuration with at most one head, one application to all
    cells equals one TM step of ``tm`` (proved by cases in notes.md).
    """
    l_sym, l_state = decode_ca_symbol(left, tm)
    c_sym, c_state = decode_ca_symbol(center, tm)
    r_sym, r_state = decode_ca_symbol(right, tm)

    # Head at the center cell: execute its TM transition.
    if c_state is not None:
        if c_state in tm.halt_states:
            return encode_head_symbol(c_sym, c_state, tm)
        trans = tm.delta.get((c_state, c_sym))
        if trans is None:
            return encode_head_symbol(c_sym, c_state, tm)
        nq, ns, mv = trans
        if mv == 0:
            return encode_head_symbol(ns, nq, tm)
        # Head leaves the cell; the destination neighbour becomes the head.
        return ns

    # Plain center cell: check whether a neighbouring head is moving into it.
    if l_state is not None and l_state not in tm.halt_states:
        trans = tm.delta.get((l_state, l_sym))
        if trans is not None and trans[2] == 1:
            return encode_head_symbol(c_sym, trans[0], tm)
    if r_state is not None and r_state not in tm.halt_states:
        trans = tm.delta.get((r_state, r_sym))
        if trans is not None and trans[2] == -1:
            return encode_head_symbol(c_sym, trans[0], tm)
    return c_sym


def tm_ca_rule_table(tm: TM, max_alphabet: int = 200) -> List[int]:
    """Materialize the full q^3 rule table (bounded for explicit validation)."""
    q = tm_ca_alphabet_size(tm)
    if q > max_alphabet:
        raise ValueError(f"alphabet q={q} exceeds explicit table cap {max_alphabet}")
    return build_rule_table(q, lambda l, c, r: tm_ca_step_symbol(tm, l, c, r))


def simulate_tm_ca(
    tm: TM,
    tape: Sequence[int],
    head: int,
    state: Optional[int],
    steps: int,
    use_table: bool = True,
    table: Optional[Sequence[int]] = None,
) -> Tuple[Tuple[int, ...], int]:
    """Run the compiled CA for ``steps`` and return (CA row, q)."""
    if state is None:
        state = tm.start_state
    q = tm_ca_alphabet_size(tm)
    if table is None and use_table:
        table = tm_ca_rule_table(tm)
    if table is not None:
        row = list(encode_tm_config(tape, head, state, tm))
        n = len(row)
        for _ in range(steps):
            row = [
                table_output(
                    table,
                    q,
                    row[(i - 1) % n],
                    row[i],
                    row[(i + 1) % n],
                )
                for i in range(n)
            ]
        return tuple(row), q

    def rule_fn(l: int, c: int, r: int) -> int:
        return tm_ca_step_symbol(tm, l, c, r)

    row = encode_tm_config(tape, head, state, tm)
    return simulate_qary_ring(row, q, rule_fn, steps), q
