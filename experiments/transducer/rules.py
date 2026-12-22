"""Local binary radius-one rules and exact synchronous block simulation.

Rule convention (matches seed.py and context.md):
    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1
where l, c, h are the left, centre and right bits at the current time.

Bit/state convention for a block of width w:
- state x is an int; bit i of x is cell i, with cell 0 the leftmost cell
  and cell w-1 the rightmost cell.
- an input pair to one step is an int b in 0..3 with
  b = 2*L + R, where L is the external left-neighbour bit and R is the
  external right-neighbour bit at the current time.
- step(rule, w, x, b) returns (x_next, (left_endpoint, right_endpoint))
  where the endpoint pair is read from x_next (after the synchronous update).
- time convention: x^0 is the state at time 0; update t uses boundary pair
  (L_t, R_t) and produces x^(t+1).  Endpoint traces for a horizon h are
  sequences (x^t_0)_{t=0}^{h-1} and (x^t_{w-1})_{t=0}^{h-1}; the final
  state x^h is reported separately.
"""

from __future__ import annotations

from typing import Iterator, List, Optional, Sequence, Tuple


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    """Evaluate the elementary rule lookup table."""
    return (rule >> (4 * left + 2 * centre + right)) & 1


def linear_affine_form(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return (a, b, c, d) with f(l,c,r) = a*l ^ b*c ^ c*r ^ d, or None.

    This tests whether the 8-entry truth table is affine over GF(2).
    """
    d = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ d
    b = rule_bit(rule, 0, 1, 0) ^ d
    c = rule_bit(rule, 0, 0, 1) ^ d
    for l in (0, 1):
        for centre in (0, 1):
            for r in (0, 1):
                expected = (a * l) ^ (b * centre) ^ (c * r) ^ d
                if rule_bit(rule, l, centre, r) != expected:
                    return None
    return (a, b, c, d)


def bit(x: int, i: int) -> int:
    return (x >> i) & 1


def endpoints(x: int, w: int) -> Tuple[int, int]:
    """(left endpoint, right endpoint) of a width-w state."""
    return x & 1, (x >> (w - 1)) & 1


def step(rule: int, w: int, x: int, b: int) -> Tuple[int, Tuple[int, int]]:
    """Apply one synchronous step with external pair b = 2*L + R."""
    L = (b >> 1) & 1
    R = b & 1
    x_next = 0
    for i in range(w):
        left = L if i == 0 else bit(x, i - 1)
        centre = bit(x, i)
        right = R if i == w - 1 else bit(x, i + 1)
        y = rule_bit(rule, left, centre, right)
        x_next |= y << i
    return x_next, endpoints(x_next, w)


def simulate_trajectory(
    rule: int,
    w: int,
    h: int,
    x0: int,
    left_stream: int,
    right_stream: int,
) -> Tuple[List[int], Tuple[int, int, int]]:
    """Return (states x^0..x^h, (final, left_trace, right_trace)).

    left_stream/right_stream have bit t equal to the external neighbour bit
    at time t, for t = 0..h-1.
    """
    states = [x0]
    x = x0
    for t in range(h):
        b = (((left_stream >> t) & 1) << 1) | ((right_stream >> t) & 1)
        x, _ = step(rule, w, x, b)
        states.append(x)
    ltrace = 0
    rtrace = 0
    for t in range(h):
        lbit, rbit = endpoints(states[t], w)
        ltrace |= lbit << t
        rtrace |= rbit << t
    return states, (states[h], ltrace, rtrace)


def all_inputs(w: int, h: int) -> Iterator[Tuple[int, int, int]]:
    """Yield every (x0, left_stream, right_stream) for a w x h rectangle."""
    for x0 in range(1 << w):
        for ls in range(1 << h):
            for rs in range(1 << h):
                yield x0, ls, rs
