"""Finite CA spacetime rectangles and transducers for grammar inference.

Declared conventions (identical to ``context.md`` and
``experiments/transducer/rules.py``)
------------------------------------------------------------------
Local rule: ``f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1`` for radius-one
binary elementary cellular automata.

Two finite binary tables are generated for each ``(rule, shape)``:

``open_rectangle_transducer(rule, w, h)``
    The exact deterministic open-rectangle relation of width ``w`` internal
    cells and horizon ``h``.  Input variables are the ``w + 2h`` input bits
    ``(x0_0..x0_{w-1}, L_0..L_{h-1}, R_0..R_{h-1})``; row index is
    ``x0 | (L_stream << w) | (R_stream << (w+h))``.  Output bits are the
    ``w + 2h`` bits ``(F_0..F_{w-1}, LT_0..LT_{h-1}, RT_0..RT_{h-1})`` where
    ``F = x^h``, ``LT_t = x^t_0``, ``RT_t = x^t_{w-1}`` for ``t=0..h-1``.
    Every input assignment has exactly one output row (total deterministic
    relation).  Row word bit ``j`` is output bit ``j``.

``closed_ring_spacetime(rule, N, h)``
    The finite spacetime ensemble of the homogeneous periodic ring of ``N``
    cells evolved ``h`` steps from every one of the ``2^N`` initial states.
    Input variables are the ``N`` initial cell bits; row index is the initial
    bitmask (cell ``i`` = bit ``i``).  Output bits (``(h+1) * N`` of them) are
    time-major: output bit ``t*N + i`` is cell ``i`` at time ``t``.

Both tables are represented as a ``BinaryTable``: a tuple of row words plus
explicit width metadata.  All values are exact integers/bits; no floating
point or approximation is used.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

from experiments.transducer.rules import rule_bit, simulate_trajectory


def _ring_step(rule: int, n: int, state_mask: int) -> int:
    out = 0
    for i in range(n):
        left = (state_mask >> ((i - 1) % n)) & 1
        centre = (state_mask >> i) & 1
        right = (state_mask >> ((i + 1) % n)) & 1
        value = rule_bit(rule, left, centre, right)
        out |= value << i
    return out


@dataclass(frozen=True)
class BinaryTable:
    """Finite Boolean table: ``2^n_vars`` input rows by ``n_outputs`` bits."""

    kind: str
    rule: int
    w: int
    h: int
    n_vars: int
    n_outputs: int
    rows: Tuple[int, ...]
    extra: Tuple[Tuple[str, int], ...] = ()

    def __post_init__(self) -> None:
        expected_rows = 1 << self.n_vars
        if len(self.rows) != expected_rows:
            raise ValueError("row count must equal 2**n_vars")
        limit = 1 << self.n_outputs
        if any((r < 0 or r >= limit) for r in self.rows):
            raise ValueError("row word outside declared output width")

    @property
    def num_rows(self) -> int:
        return 1 << self.n_vars

    @property
    def payload_bits(self) -> int:
        return self.num_rows * self.n_outputs

    @property
    def relation_bits(self) -> int:
        """Explicit dictionary-style key+value bits: rows*(n_vars+n_outputs)."""
        return self.num_rows * (self.n_vars + self.n_outputs)

    def extra_dict(self) -> Dict[str, int]:
        return dict(self.extra)

    def flat_bits(self) -> Tuple[int, ...]:
        """Row-major output bits: row 0 bits 0..n_outputs-1, then row 1, ..."""
        out = []
        width = self.n_outputs
        for token in self.rows:
            for j in range(width):
                out.append((token >> j) & 1)
        return tuple(out)

    def columns(self) -> Tuple[Tuple[int, ...], ...]:
        """One truth-table bit column per output bit, indexed by row."""
        cols = []
        for j in range(self.n_outputs):
            cols.append(tuple((token >> j) & 1 for token in self.rows))
        return tuple(cols)

    def row_at(self, index: int) -> int:
        return self.rows[index]

    def describe(self) -> Dict[str, object]:
        return {
            "kind": self.kind,
            "rule": self.rule,
            "w": self.w,
            "h": self.h,
            "n_vars": self.n_vars,
            "n_outputs": self.n_outputs,
            "num_rows": self.num_rows,
            "payload_bits": self.payload_bits,
            "relation_bits": self.relation_bits,
            "extra": self.extra_dict(),
        }


def open_rectangle_input_index(
    x0: int, left_stream: int, right_stream: int, w: int, h: int
) -> int:
    if x0 < 0 or x0 >= (1 << w):
        raise ValueError("x0 outside width")
    if left_stream < 0 or left_stream >= (1 << h):
        raise ValueError("left_stream outside horizon")
    if right_stream < 0 or right_stream >= (1 << h):
        raise ValueError("right_stream outside horizon")
    return int(x0) | (int(left_stream) << w) | (int(right_stream) << (w + h))


def open_rectangle_output_ports(
    token: int, w: int, h: int
) -> Tuple[int, int, int]:
    """Return ``(final_state, left_trace_mask, right_trace_mask)``."""
    final = token & ((1 << w) - 1)
    lt = (token >> w) & ((1 << h) - 1)
    rt = (token >> (w + h)) & ((1 << h) - 1)
    return final, lt, rt


def open_rectangle_table(rule: int, w: int, h: int) -> BinaryTable:
    if not 0 <= rule <= 255:
        raise ValueError("rule must be in 0..255")
    if w < 1 or h < 1:
        raise ValueError("need w >= 1 and h >= 1")
    n_vars = w + 2 * h
    n_outputs = w + 2 * h
    rows = [0] * (1 << n_vars)
    for right_stream in range(1 << h):
        for left_stream in range(1 << h):
            for x0 in range(1 << w):
                _, (final, lt, rt) = simulate_trajectory(
                    rule, w, h, x0, left_stream, right_stream
                )
                token = int(final) | (int(lt) << w) | (int(rt) << (w + h))
                idx = open_rectangle_input_index(
                    x0, left_stream, right_stream, w, h
                )
                rows[idx] = token
    return BinaryTable(
        kind="open_rectangle_transducer",
        rule=rule,
        w=w,
        h=h,
        n_vars=n_vars,
        n_outputs=n_outputs,
        rows=tuple(rows),
    )


def ring_spacetime_index(cells: int, n: int) -> int:
    if cells < 0 or cells >= (1 << n):
        raise ValueError("cells mask outside ring width")
    return int(cells)


def ring_spacetime_output_at(
    token: int, t: int, cell: int, n: int
) -> int:
    return (token >> (t * n + cell)) & 1


def ring_spacetime_table(rule: int, n: int, h: int) -> BinaryTable:
    if not 0 <= rule <= 255:
        raise ValueError("rule must be in 0..255")
    if n < 1 or h < 1:
        raise ValueError("need n >= 1 and h >= 1")
    n_outputs = (h + 1) * n
    rows = [0] * (1 << n)
    for initial in range(1 << n):
        state = initial
        token = 0
        for t in range(h + 1):
            for cell in range(n):
                if (state >> cell) & 1:
                    token |= 1 << (t * n + cell)
            if t < h:
                state = _ring_step(rule, n, state)
        rows[initial] = token
    return BinaryTable(
        kind="closed_ring_spacetime",
        rule=rule,
        w=n,
        h=h,
        n_vars=n,
        n_outputs=n_outputs,
        rows=tuple(rows),
        extra=(("ring_cells", n),),
    )


def verify_open_rectangle_against_ports(
    table: BinaryTable, sample_inputs: int = 0
) -> Dict[str, object]:
    """Exact reconstruction cross-check of a table against direct port simulation."""
    if table.kind != "open_rectangle_transducer":
        raise ValueError("not an open rectangle table")
    w, h, rule = table.w, table.h, table.rule
    checked = 0
    mismatches = 0
    indices = range(1 << table.n_vars)
    if sample_inputs > 0 and sample_inputs < (1 << table.n_vars):
        # Deterministic stride sample if requested; default checks all inputs.
        step = max(1, (1 << table.n_vars) // sample_inputs)
        indices = range(0, 1 << table.n_vars, step)
    for idx in indices:
        x0 = idx & ((1 << w) - 1)
        ls = (idx >> w) & ((1 << h) - 1)
        rs = (idx >> (w + h)) & ((1 << h) - 1)
        _, (final, lt, rt) = simulate_trajectory(rule, w, h, x0, ls, rs)
        expected = int(final) | (int(lt) << w) | (int(rt) << (w + h))
        checked += 1
        if table.rows[idx] != expected:
            mismatches += 1
    return {"checked": checked, "mismatches": mismatches, "ok": mismatches == 0}


def verify_ring_spacetime_against_direct(
    table: BinaryTable,
) -> Dict[str, object]:
    if table.kind != "closed_ring_spacetime":
        raise ValueError("not a ring spacetime table")
    n, h, rule = table.w, table.h, table.rule
    checked = 0
    mismatches = 0
    for initial in range(1 << n):
        state = initial
        for t in range(h + 1):
            for cell in range(n):
                got = ring_spacetime_output_at(table.rows[initial], t, cell, n)
                want = (state >> cell) & 1
                checked += 1
                if got != want:
                    mismatches += 1
            if t < h:
                # Independent direct implementation of the local rule convention.
                nxt = 0
                for cell in range(n):
                    left = (state >> ((cell - 1) % n)) & 1
                    centre = (state >> cell) & 1
                    right = (state >> ((cell + 1) % n)) & 1
                    bit = (rule >> (4 * left + 2 * centre + right)) & 1
                    nxt |= bit << cell
                state = nxt
    return {"checked": checked, "mismatches": mismatches, "ok": mismatches == 0}
