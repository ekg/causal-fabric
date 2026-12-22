"""Exact cyclic tag system component and program-block encoding checks.

This is a bounded component check for the Neary-Woods / Cook reduction chain
(TM -> clockwise TM -> cyclic tag system -> Rule 110).  Only the cyclic tag
system (CTS) itself and the periodic encoding of its program table are
verified here; no embedding into Rule 110 is implemented.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

Word = Tuple[int, ...]


def _validate_bits(word: Sequence[int], name: str) -> Word:
    out = tuple(int(b) for b in word)
    for b in out:
        if b not in (0, 1):
            raise ValueError(f"{name} must contain only 0/1")
    return out


def cts_step(
    appendants: Sequence[Word], data: Sequence[int], phase: int
) -> Dict[str, object]:
    """One cyclic tag system step.

    Convention: if ``data`` is empty the system halts.  Otherwise let ``b`` be
    the first symbol, delete it, and if ``b == 1`` append ``appendants[phase]``
    to the right; the phase advances modulo the number of appendants each
    step.  This is the standard Cook/Neary-Woods cyclic tag system step.
    """
    app = tuple(_validate_bits(w, "appendant") for w in appendants)
    if not app:
        raise ValueError("at least one appendant is required")
    d = _validate_bits(data, "data")
    p = len(app)
    phase %= p
    if not d:
        return {
            "was_halted": True,
            "appended": False,
            "empty_after": True,
            "data": d,
            "phase": phase,
            "appendants": app,
        }
    first = d[0]
    rest = d[1:]
    appended = first == 1
    if appended:
        rest = rest + app[phase]
    return {
        "was_halted": False,
        "appended": appended,
        "empty_after": len(rest) == 0,
        "data": rest,
        "phase": (phase + 1) % p,
        "appendants": app,
    }


def run_cts(
    appendants: Sequence[Word], data: Sequence[int], steps: int, phase: int = 0
) -> Dict[str, object]:
    """Run a CTS for at most ``steps`` steps, recording the exact trace."""
    if steps < 0:
        raise ValueError("steps must be non-negative")
    app = tuple(_validate_bits(w, "appendant") for w in appendants)
    cur_data = _validate_bits(data, "data")
    cur_phase = phase % len(app)
    trace = [
        {
            "t": 0,
            "data": "".join(str(b) for b in cur_data),
            "data_len": len(cur_data),
            "phase": cur_phase,
            "halted": len(cur_data) == 0,
            "appended": False,
        }
    ]
    executed = 0
    halted = len(cur_data) == 0
    for step in range(1, steps + 1):
        if halted:
            break
        result = cts_step(app, cur_data, cur_phase)
        cur_data = result["data"]
        cur_phase = result["phase"]
        halted = len(cur_data) == 0
        executed = step
        trace.append(
            {
                "t": step,
                "data": "".join(str(b) for b in cur_data),
                "data_len": len(cur_data),
                "phase": cur_phase,
                "halted": halted,
                "appended": result["appended"],
            }
        )
    return {
        "appendants": ["".join(str(b) for b in w) for w in app],
        "steps_requested": steps,
        "steps_executed": executed,
        "halted": halted,
        "final_data": "".join(str(b) for b in cur_data),
        "final_phase": cur_phase,
        "trace": trace,
    }


# ---------------------------------------------------------------------------
# Periodic encoding of a cyclic tag system program table
# ---------------------------------------------------------------------------


def encode_cts_program(appendants: Sequence[Word]) -> Word:
    """Encode appendants as a bit table: ``[3-bit length][word]`` per entry.

    The 3-bit length prefix supports appendant lengths 0..7.  Used only for
    small bounded program tables.
    """
    out: List[int] = []
    for word in appendants:
        w = _validate_bits(word, "appendant")
        if len(w) > 7:
            raise ValueError("bounded encoder supports appendant length <= 7")
        length_bits = [(len(w) >> shift) & 1 for shift in (2, 1, 0)]
        out.extend(length_bits)
        out.extend(w)
    return tuple(out)


def decode_cts_program(table: Sequence[int], entry_count: int) -> Tuple[Word, ...]:
    """Inverse of :func:`encode_cts_program` for a known start/entry count."""
    bits = _validate_bits(table, "program table")
    idx = 0
    out: List[Word] = []
    for _ in range(entry_count):
        if idx + 3 > len(bits):
            raise ValueError("truncated length prefix")
        length = (bits[idx] << 2) | (bits[idx + 1] << 1) | bits[idx + 2]
        idx += 3
        if idx + length > len(bits):
            raise ValueError("truncated appendant word")
        out.append(tuple(bits[idx : idx + length]))
        idx += length
    if idx != len(bits):
        raise ValueError("trailing bits after decoding")
    return tuple(out)


def program_table_block(
    appendants: Sequence[Word], repeats: int
) -> Word:
    """Explicit small table ``program_word`` repeated ``repeats`` times."""
    if repeats < 0:
        raise ValueError("repeats must be non-negative")
    word = encode_cts_program(appendants)
    return word * repeats


def decode_program_table_block(
    table: Sequence[int], entry_count: int, repeats: int
) -> Tuple[Tuple[Word, ...], ...]:
    """Decode a repeated small program table back into appendants per copy."""
    if repeats < 0:
        raise ValueError("repeats must be non-negative")
    if repeats == 0:
        if len(table) != 0:
            raise ValueError("non-empty table with zero repeats")
        return ()
    if len(table) % repeats != 0:
        raise ValueError("table length not divisible by repeats")
    block_len = len(table) // repeats
    decoded_blocks: List[Tuple[Word, ...]] = []
    for copy in range(repeats):
        block = table[copy * block_len : (copy + 1) * block_len]
        decoded_blocks.append(decode_cts_program(block, entry_count))
    return tuple(decoded_blocks)
