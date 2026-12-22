"""Lane 9 (Round 5B): incompressibility/hardness of spacetime grammar/DAG compression.

Conventions
-----------
Local elementary rule (same as context.md / seed.py):
    f_r(l, c, h) = (r >> (4*l + 2*c + h)) & 1.

A shape ``(w, h)`` is a periodic ring of ``w`` binary cells evolved for
``h - 1`` synchronous radius-one steps, producing an ``h x w`` spacetime
matrix.  The *diagram string* is row-major: row 0 is the initial state
(leftmost cell first, cell 0 .. cell w-1), followed by rows 1 .. h-1.  For a
fixed rule and shape, every one of the ``2**w`` initial configurations gives
a distinct diagram string because row 0 is retained.  All values in this lane
are exact integers/rationals unless explicitly labelled as a derived float
(log2 display) or as an external literature theorem.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from itertools import product
from typing import Dict, Iterable, List, Sequence, Tuple

# Rules whose local truth table depends on at most one of (l, c, h) but is
# not constant.  Exact set: projection onto l, c, or h, positive or negative.
SINGLE_VARIABLE_RULES = frozenset({15, 51, 85, 170, 204, 240})

RULE_CLASS_ORDER = (
    "constant",
    "single_variable",
    "affine_multi",
    "degree2",
    "degree3",
)


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def anf_coefficients(rule: int) -> Tuple[int, ...]:
    """Algebraic normal form coefficients over GF(2) in monomial-mask order.

    Bit ``i = 4*l + 2*c + h`` of ``rule`` is f_r at truth-table point i.
    The returned tuple ``coeff[mask]`` is the coefficient of the monomial
    whose variable mask is ``mask`` (bit 0 = h, bit 1 = c, bit 2 = l).
    """
    a = [(rule >> i) & 1 for i in range(8)]
    for bit in range(3):
        for mask in range(8):
            if mask & (1 << bit):
                a[mask] ^= a[mask ^ (1 << bit)]
    return tuple(a)


def anf_degree(rule: int) -> int:
    coeffs = anf_coefficients(rule)
    degrees = [mask.bit_count() for mask in range(8) if coeffs[mask]]
    return max(degrees) if degrees else 0


def rule_class(rule: int) -> str:
    """Integer-valued class used for exact phase summaries in this lane."""
    degree = anf_degree(rule)
    if degree == 0:
        return "constant"
    if rule in SINGLE_VARIABLE_RULES:
        return "single_variable"
    if degree == 1:
        return "affine_multi"
    if degree == 2:
        return "degree2"
    if degree == 3:
        return "degree3"
    raise ValueError(f"unexpected ANF degree {degree} for rule {rule}")


def rule_classes() -> Dict[str, List[int]]:
    out: Dict[str, List[int]] = {name: [] for name in RULE_CLASS_ORDER}
    for rule in range(256):
        out[rule_class(rule)].append(rule)
    return out


def step_ring(rule: int, state: Sequence[int]) -> Tuple[int, ...]:
    """One synchronous step on a periodic ring; cell 0 is leftmost."""
    w = len(state)
    if w == 0:
        raise ValueError("empty ring")
    return tuple(
        rule_bit(rule, state[(i - 1) % w], state[i], state[(i + 1) % w])
        for i in range(w)
    )


def step_ring_int(rule: int, x: int, w: int) -> int:
    """One synchronous ring step on integer state x (bit i = cell i)."""
    y = 0
    for i in range(w):
        left = (x >> ((i - 1) % w)) & 1
        center = (x >> i) & 1
        right = (x >> ((i + 1) % w)) & 1
        y |= rule_bit(rule, left, center, right) << i
    return y


def initial_state(w: int, x: int) -> Tuple[int, ...]:
    return tuple((x >> i) & 1 for i in range(w))


def diagram_rows(rule: int, w: int, h: int, x: int) -> Tuple[Tuple[int, ...], ...]:
    if h < 1:
        raise ValueError("h must be >= 1")
    state = initial_state(w, x)
    rows = []
    for t in range(h):
        rows.append(state)
        if t + 1 < h:
            state = step_ring(rule, state)
    return tuple(rows)


def diagram_string(rule: int, w: int, h: int, x: int) -> str:
    rows = diagram_rows(rule, w, h, x)
    return "".join("".join(str(int(b)) for b in row) for row in rows)


def all_diagrams(rule: int, w: int, h: int) -> List[str]:
    """Diagrams for initial integers x = 0 .. 2**w - 1 (cell i = bit i)."""
    return [diagram_string(rule, w, h, x) for x in range(1 << w)]


def evolved_suffix_string(rule: int, w: int, h: int, x: int) -> str:
    """Rows 1..h-1 only (empty string when h == 1)."""
    rows = diagram_rows(rule, w, h, x)
    return "".join("".join(str(int(b)) for b in row) for row in rows[1:])


def evolved_image_sizes(rule: int, w: int, h: int) -> Dict[str, int]:
    """Exact image sizes for entropy lower bounds.

    ``diagram_image_size`` is always ``2**w`` because row 0 is retained.
    ``suffix_image_size`` counts distinct evolved suffixes (rows 1..h-1).
    ``final_image_size`` counts distinct last rows (time h-1).
    """
    full = {diagram_string(rule, w, h, x) for x in range(1 << w)}
    suffix = {evolved_suffix_string(rule, w, h, x) for x in range(1 << w)}
    final = {diagram_rows(rule, w, h, x)[-1] for x in range(1 << w)}
    return {
        "diagram_image_size": len(full),
        "suffix_image_size": len(suffix),
        "final_image_size": len(final),
    }


def distinct_ring_maps(w: int) -> Dict[str, object]:
    """Exact collapse of the 256 rules as global one-step maps on width w."""
    table_to_rules: Dict[Tuple[int, ...], List[int]] = {}
    for rule in range(256):
        table = tuple(step_ring_int(rule, x, w) for x in range(1 << w))
        table_to_rules.setdefault(table, []).append(rule)
    sizes = Counter(len(v) for v in table_to_rules.values())
    return {
        "distinct_maps": len(table_to_rules),
        "class_size_histogram": {str(k): int(v) for k, v in sorted(sizes.items())},
        "max_rules_per_map": max(sizes),
    }


# ---------------------------------------------------------------------------
# Small deterministic hashing/JSON helpers used by scan and manifest
# ---------------------------------------------------------------------------


def canonical_json(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
