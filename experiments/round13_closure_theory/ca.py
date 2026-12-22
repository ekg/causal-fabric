"""Exact elementary-cellular-automaton primitives for the closure-theory lane.

Conventions (canonical, ROUND13_BRIEF.md):

- ``f_R(l, c, h) = (R >> (4*l + 2*c + h)) & 1``;
- line: cell ``i`` is bit ``i`` of an integer; open zero-padded outside the
  declared window ``0..width-1``; synchronous radius-one update;
- ring: cell ``i`` is bit ``i`` of an integer; neighbours ``(i-1) mod N`` and
  ``(i+1) mod N``.

Only exact integer/Boolean arithmetic is used.
"""

from __future__ import annotations

from typing import Dict, List, Tuple


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    """Return the ECA output bit for neighbourhood ``(left, centre, right)``."""
    return (rule >> (4 * left + 2 * centre + right)) & 1


def step_line(rule: int, state: int, width: int) -> int:
    """One synchronous open-line step with zero padding outside ``0..width-1``."""
    out = 0
    for i in range(width):
        centre = (state >> i) & 1
        left = (state >> (i - 1)) & 1 if i - 1 >= 0 else 0
        right = (state >> (i + 1)) & 1 if i + 1 < width else 0
        bit = rule_bit(rule, left, centre, right)
        out |= bit << i
    return out


def step_ring(rule: int, state: int, size: int) -> int:
    """One synchronous ring step on ``size`` cells with modular neighbours."""
    out = 0
    for i in range(size):
        centre = (state >> i) & 1
        left = (state >> ((i - 1) % size)) & 1
        right = (state >> ((i + 1) % size)) & 1
        bit = rule_bit(rule, left, centre, right)
        out |= bit << i
    return out


def line_rows(rule: int, state: int, width: int, steps: int) -> List[int]:
    """Rows ``t = 0..steps`` of the zero-padded open-line evolution."""
    rows = [state]
    cur = state
    for _ in range(steps):
        cur = step_line(rule, cur, width)
        rows.append(cur)
    return rows


def ring_rows(rule: int, state: int, size: int, steps: int) -> List[int]:
    """Rows ``t = 0..steps`` of the ring evolution."""
    rows = [state]
    cur = state
    for _ in range(steps):
        cur = step_ring(rule, cur, size)
        rows.append(cur)
    return rows


def bits_to_word(state: int, width: int) -> str:
    """Render cells ``0..width-1`` left-to-right (cell 0 leftmost)."""
    return "".join("1" if (state >> i) & 1 else "0" for i in range(width))


def word_to_bits(word: str) -> int:
    """Inverse of :func:`bits_to_word` (cell 0 is the leftmost character)."""
    state = 0
    for i, ch in enumerate(word):
        if ch == "1":
            state |= 1 << i
    return state


def one_positions(state: int, width: int) -> Tuple[int, ...]:
    """Sorted cell indices of 1-bits inside ``0..width-1``."""
    return tuple(i for i in range(width) if (state >> i) & 1)


def contiguous_runs(positions: Tuple[int, ...]) -> Tuple[Tuple[int, int], ...]:
    """Maximal contiguous runs of occupied cells as inclusive ``(lo, hi)`` pairs."""
    runs: List[Tuple[int, int]] = []
    for pos in positions:
        if runs and pos == runs[-1][1] + 1:
            runs[-1] = (runs[-1][0], pos)
        else:
            runs.append((pos, pos))
    return tuple(runs)


def line_evolution_table(rule: int, initial_word: str, padding: int, steps: int) -> Dict:
    """Exact zero-padded line evolution with declared padding.

    The initial word occupies cells ``padding .. padding + len(word) - 1`` of a
    window of width ``width = len(word) + 2*padding``.  The window is treated
    as an open zero-padded line; the caller must declare ``padding >= steps``
    so that the light cone stays inside the window for the requested horizon.
    """
    width = len(initial_word) + 2 * padding
    state = word_to_bits(initial_word) << padding
    rows = line_rows(rule, state, width, steps)
    return {
        "rule": rule,
        "width": width,
        "padding": padding,
        "steps": steps,
        "initial_word": initial_word,
        "rows": [bits_to_word(row, width) for row in rows],
        "row_bits": rows,
        "ones_per_row": [one_positions(row, width) for row in rows],
    }
