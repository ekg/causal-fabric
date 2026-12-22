"""Exact core for Round-15 lane ``sustained-homeostasis``.

This lane implements its own exact finite dynamical systems and event-driven
predictor (no sibling-lane imports):

1. **Rule-54 ECA** on a ring with the declared general temporal-cycle background
   ``B_0=1000 -> B_1=1101 -> B_2=0010 -> B_3=0111`` (spatial period 4, temporal
   period 4, explicitly not pure-shift).  Defects are ``D_t = X_t XOR B_t`` and
   free ``M``/``P`` resources are the declared one-component two-cell moving
   defects with safe-anchor margin 8.

2. A **declared 4-state radius-3 one-dimensional CA construct** (states
   ``0`` background, ``S`` structure, ``M`` left-moving resource, ``P``
   right-moving resource).  This is a declared non-ECA construct, not an
   Elementary Cellular Automaton.  The construct has a trivial all-zero
   background (spatial period 1, raw/signed shift 0, temporal period 1).

All arithmetic is exact integer/Boolean plus SHA-256 over deterministic ASCII;
no floating point, no RNG, no wall-clock dependence.
"""

from __future__ import annotations

import hashlib
import itertools
from functools import lru_cache
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# Rule-54 ECA, declared general temporal-cycle background, resources
# ---------------------------------------------------------------------------

RULE54 = 54
BACKGROUND_WORDS = ("1000", "1101", "0010", "0111")
BACKGROUND_P = 4
BACKGROUND_L = 4
PRIMARY_N = 80
SAFE_MARGIN = 8
DEFAULT_CYCLE_CAP = 6000
SPLIT_GAP = 8


def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def step_naive(rule: int, x: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (x >> ((i - 1) % n)) & 1
        c = (x >> i) & 1
        h = (x >> ((i + 1) % n)) & 1
        if rule_bit(rule, l, c, h):
            y |= 1 << i
    return y


def anf_coefficients(rule: int) -> List[int]:
    a = [rule_bit(rule, (k >> 2) & 1, (k >> 1) & 1, k & 1) for k in range(8)]
    coeff = [0] * 8
    for m in range(8):
        v = 0
        for k in range(8):
            if (k & m) == k:
                v ^= a[k]
        coeff[m] = v
    return coeff


def make_stepper(rule: int, n: int):
    mask = (1 << n) - 1
    coeff = anf_coefficients(rule)

    def step(x: int) -> int:
        left = ((x << 1) & mask) | (x >> (n - 1))
        centre = x & mask
        right = (x >> 1) | ((x & 1) << (n - 1))
        y = 0
        if coeff[0]:
            y ^= mask
        if coeff[1]:
            y ^= right
        if coeff[2]:
            y ^= centre
        if coeff[3]:
            y ^= centre & right
        if coeff[4]:
            y ^= left
        if coeff[5]:
            y ^= left & right
        if coeff[6]:
            y ^= left & centre
        if coeff[7]:
            y ^= left & centre & right
        return y

    return step


def verify_eca_stepper(
    rules: Sequence[int] = (54, 110, 184, 30, 90, 0, 255),
    widths: Sequence[int] = (1, 2, 3, 4, 5),
) -> Dict[str, object]:
    checks = 0
    failures: List[List[object]] = []
    for rule in rules:
        for width in widths:
            fast = make_stepper(rule, width)
            for x in range(1 << width):
                checks += 1
                if fast(x) != step_naive(rule, x, width):
                    failures.append([rule, width, x])
    return {"checks": checks, "failures": failures}


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def rows_sha256(rows: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in rows)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def shift_k_int(x: int, k: int, n: int) -> int:
    """``shift_k(x)[i] = x[(i-k) mod n]`` (pattern moves right for k>0)."""
    y = 0
    for i in range(n):
        if (x >> ((i - k) % n)) & 1:
            y |= 1 << i
    return y


@lru_cache(maxsize=None)
def _bg_row_cached(n: int, t: int) -> int:
    word = BACKGROUND_WORDS[t % BACKGROUND_L]
    x = 0
    for i in range(n):
        if word[i % BACKGROUND_P] == "1":
            x |= 1 << i
    return x


def bg_row(n: int, t: int) -> int:
    return _bg_row_cached(n, t % BACKGROUND_L)


def background_verification(n: int = PRIMARY_N) -> Dict[str, object]:
    step = make_stepper(RULE54, n)
    bg_checks = 0
    period_checks = 0
    failures: List[List[object]] = []
    for t in range(BACKGROUND_L):
        bg_checks += 1
        if step(bg_row(n, t)) != bg_row(n, t + 1):
            failures.append(["F(B_t)=B_{t+1}", t])
    for t in range(BACKGROUND_L):
        period_checks += 1
        if bg_row(n, t) != bg_row(n, t + BACKGROUND_L):
            failures.append(["B_{t+4}=B_t", t])
    minimal_spatial = all(
        bg_row(n, 0) != shift_k_int(bg_row(n, 0), k, n) for k in (1, 2, 3)
    )
    b0 = word_to_int("1000")
    f_b0 = make_stepper(RULE54, 4)(b0)
    rotations_b0 = {shift_k_int(b0, k, 4) for k in range(4)}
    pure_shift_applicable = f_b0 in rotations_b0
    return {
        "background_words": list(BACKGROUND_WORDS),
        "spatial_period_p": BACKGROUND_P,
        "temporal_period_L": BACKGROUND_L,
        "background_checks": bg_checks,
        "period_checks": period_checks,
        "background_failures": failures,
        "minimal_spatial_period_4": bool(minimal_spatial),
        "F_of_1000": int_to_word(f_b0, 4),
        "pure_shift_s": None,
        "pure_shift_applicable": bool(pure_shift_applicable),
        "signed_s": None,
        "note": (
            "general temporal 4-cycle B_0=1000 -> B_1=1101 -> B_2=0010 -> "
            "B_3=0111; spatial period p=4, temporal period L=4; not pure-shift, "
            "so raw s and signed representative are not applicable"
        ),
    }


def build_domain_row(
    n: int,
    label: Tuple[int, int],
    start: int,
    length: int,
    background: Tuple[int, int] = (0, 0),
) -> int:
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        b, k = lab
        wd = BACKGROUND_WORDS[b]
        if int(wd[(i - k) % BACKGROUND_P]):
            x |= 1 << i
    return x


def defect_cells(x: int, n: int, t: int) -> List[int]:
    d = x ^ bg_row(n, t)
    return [i for i in range(n) if (d >> i) & 1]


def components_from_cells(cells: Sequence[int], n: int) -> List[List[int]]:
    if not cells:
        return []
    clusters: List[List[int]] = []
    cur = [cells[0]]
    for i in cells[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            clusters.append(cur)
            cur = [i]
    clusters.append(cur)
    if len(clusters) > 1 and clusters[0][0] == 0 and clusters[-1][-1] == n - 1:
        clusters[0] = clusters[-1] + clusters[0]
        clusters.pop()
    return clusters


def defect_components(x: int, n: int, t: int) -> List[List[int]]:
    return components_from_cells(defect_cells(x, n, t), n)


def cycle_of(step, x0: int, cap: int = DEFAULT_CYCLE_CAP):
    seen: Dict[int, int] = {}
    rows: List[int] = []
    x = x0
    for _ in range(cap):
        if x in seen:
            start = seen[x]
            return rows[start:], start, len(rows) - start
        seen[x] = len(rows)
        rows.append(x)
        x = step(x)
    return None, None, None


def canon_rotation(x: int, n: int) -> int:
    mask = (1 << n) - 1
    best = x
    y = x
    for _ in range(n):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (n - 1))
    return best


def cycle_key(cycle: Sequence[int], n: int) -> Tuple[int, ...]:
    return tuple(sorted({canon_rotation(x, n) for x in cycle}))


def cycle_key_sha256(key: Sequence[int], n: int) -> str:
    text = "\n".join(int_to_word(x, n) for x in key)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def orbit_rotations(cycle: Sequence[int], n: int) -> set:
    mask = (1 << n) - 1
    out = set()
    for row in cycle:
        y = row
        for _ in range(n):
            out.add(y)
            y = ((y << 1) & mask) | (y >> (n - 1))
    return out


def first_orbit_hit(
    step, state: int, orbit: set, horizon: int
) -> Optional[int]:
    x = state
    for t in range(horizon + 1):
        if x in orbit:
            return t
        x = step(x)
    return None


def inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    elif species == "P":
        c = (2 + t + 4 * anchor) % n
    else:
        raise ValueError("species must be 'M' or 'P'")
    return c, (c + 1) % n


def inject(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = inject_cells(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def safe_anchors(
    x: int, n: int, t: int, species: str, margin: int = SAFE_MARGIN
) -> List[int]:
    cells = defect_cells(x, n, t)
    out: List[int] = []
    for m in range(n // 4):
        a, b = inject_cells(n, t, species, m)
        ok = True
        for cc in (a, b):
            for dc in cells:
                if min((cc - dc) % n, (dc - cc) % n) < margin:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(m)
    return out


def build_domain_cycle(n: int, order: int, cap: int = DEFAULT_CYCLE_CAP):
    x0 = build_domain_row(n, (0, 2), 0, 2 * order)
    return cycle_of(make_stepper(RULE54, n), x0, cap)


# ---------------------------------------------------------------------------
# Declared 4-state radius-3 construct (non-ECA, explicitly declared)
# ---------------------------------------------------------------------------

C_BG = 0
C_S = 1
C_M = 2  # left-moving resource (velocity -1)
C_P = 3  # right-moving resource (velocity +1)
CONSTRUCT_STATES = 4
CONSTRUCT_RADIUS = 3
CONSTRUCT_SETPOINT = 3
CONSTRUCT_CHARS = {C_BG: ".", C_S: "S", C_M: "M", C_P: "P"}
CONSTRUCT_INV = {v: k for k, v in CONSTRUCT_CHARS.items()}
CONSTRUCT_DEFAULT_FLAGS = {
    "allow_refusal": True,
    "allow_repair": True,
    "allow_hole_fill": True,
    "allow_shedding": True,
    "radius": CONSTRUCT_RADIUS,
}


def construct_get(x: int, i: int) -> int:
    return (x >> (2 * i)) & 3


def construct_set(x: int, i: int, value: int) -> int:
    sh = 2 * i
    return (x & ~(3 << sh)) | (value << sh)


def construct_word(x: int, n: int) -> str:
    return "".join(CONSTRUCT_CHARS[(x >> (2 * i)) & 3] for i in range(n))


def construct_from_word(word: str, n: Optional[int] = None) -> int:
    if n is None:
        n = len(word)
    word = word + "." * (n - len(word))
    if len(word) != n:
        raise ValueError("word longer than ring n")
    x = 0
    for i, ch in enumerate(word):
        x |= CONSTRUCT_INV[ch] << (2 * i)
    return x


def construct_rows_sha256(rows: Sequence[int], n: int) -> str:
    text = "\n".join(construct_word(x, n) for x in rows)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def construct_decide(
    center: int,
    left3: int,
    left2: int,
    left1: int,
    right1: int,
    right2: int,
    right3: int,
    flags: Optional[Dict[str, object]] = None,
) -> int:
    """Declared local rule for the 4-state radius-3 construct.

    The function is total on ``{0,S,M,P}^7`` and is the exact microscopic rule.
    No global program or lattice stepping outside the local rule is used.
    """
    if flags is None:
        flags = CONSTRUCT_DEFAULT_FLAGS
    allow_refusal = bool(flags.get("allow_refusal", True))
    allow_repair = bool(flags.get("allow_repair", True))
    allow_hole_fill = bool(flags.get("allow_hole_fill", True))
    allow_shedding = bool(flags.get("allow_shedding", True))
    radius = int(flags.get("radius", CONSTRUCT_RADIUS))

    def at(d: int) -> int:
        if abs(d) > radius:
            return C_BG
        if d == -3:
            return left3
        if d == -2:
            return left2
        if d == -1:
            return left1
        if d == 1:
            return right1
        if d == 2:
            return right2
        if d == 3:
            return right3
        return C_BG

    if center == C_S:
        if (
            allow_shedding
            and at(-1) == C_BG
            and at(1) == C_S
            and at(2) == C_S
            and at(3) == C_S
        ):
            return C_BG
        if any(at(d) == C_S for d in (-2, -1, 1, 2)):
            return C_S
        return C_BG

    if center == C_P:
        if at(1) == C_M:
            return C_BG
        if at(1) == C_P:
            return C_P
        if at(1) == C_S:
            run = 0
            for d in (1, 2, 3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return C_BG if allow_refusal else C_S
            return C_S if allow_repair else C_BG
        return C_BG

    if center == C_M:
        if at(-1) == C_P:
            return C_BG
        if at(-1) == C_M:
            return C_M
        if at(-1) == C_S:
            run = 0
            for d in (-1, -2, -3):
                if at(d) == C_S:
                    run += 1
                else:
                    break
            if run >= CONSTRUCT_SETPOINT:
                return C_BG if allow_refusal else C_S
            return C_S if allow_repair else C_BG
        return C_BG

    # center == C_BG
    if (
        allow_hole_fill
        and at(-1) == C_S
        and at(1) == C_S
        and sum(1 for d in range(-3, 4) if at(d) == C_S) <= 2
    ):
        return C_S
    p_in = at(-1) == C_P
    m_in = at(1) == C_M
    if p_in and m_in:
        return C_BG
    if p_in:
        return C_P
    if m_in:
        return C_M
    return C_BG


@lru_cache(maxsize=None)
def _construct_table() -> Tuple[int, ...]:
    """Cached 4^7 local lookup table (index = offsets -3..+3 in base-4)."""
    table = [0] * (CONSTRUCT_STATES ** 7)
    for idx in range(CONSTRUCT_STATES ** 7):
        window: List[int] = []
        v = idx
        for _ in range(7):
            window.append(v & 3)
            v >>= 2
        table[idx] = construct_decide(
            window[3], window[0], window[1], window[2],
            window[4], window[5], window[6],
        )
    return tuple(table)


def construct_step(x: int, n: int, flags: Optional[Dict[str, object]] = None) -> int:
    if flags is not None:
        y = 0

        def at(xx: int, i: int, d: int) -> int:
            rad = int(flags.get("radius", CONSTRUCT_RADIUS))
            if abs(d) > rad:
                return C_BG
            return construct_get(xx, (i + d) % n)

        for i in range(n):
            out = construct_decide(
                construct_get(x, i),
                at(x, i, -3), at(x, i, -2), at(x, i, -1),
                at(x, i, 1), at(x, i, 2), at(x, i, 3),
                flags,
            )
            y |= out << (2 * i)
        return y
    tab = _construct_table()
    cells = [(x >> (2 * i)) & 3 for i in range(n)]
    y = 0
    shift = 0
    offsets = (-3, -2, -1, 0, 1, 2, 3)
    for i in range(n):
        idx = 0
        for k, d in enumerate(offsets):
            idx |= cells[(i + d) % n] << (2 * k)
        y |= tab[idx] << shift
        shift += 2
    return y


# Alias used by the test monkeypatch guard; the predictor path never calls it.
construct_ring_step = construct_step


def construct_rule_table() -> Dict[str, object]:
    lines = []
    counts = {C_BG: 0, C_S: 0, C_M: 0, C_P: 0}
    for tup in itertools.product(range(CONSTRUCT_STATES), repeat=7):
        out = construct_decide(
            tup[3], tup[0], tup[1], tup[2], tup[4], tup[5], tup[6]
        )
        counts[out] += 1
        lines.append("".join(str(v) for v in tup) + "->" + str(out))
    text = "\n".join(lines) + "\n"
    return {
        "neighborhood_entries": len(lines),
        "states": CONSTRUCT_STATES,
        "radius": CONSTRUCT_RADIUS,
        "window_cells": 7,
        "rule_table_sha256": hashlib.sha256(text.encode("ascii")).hexdigest(),
        "rule_table_bytes": len(text.encode("ascii")),
        "output_counts": {str(k): v for k, v in counts.items()},
    }


def structure_runs(x: int, n: int) -> List[List[int]]:
    cells = [i for i in range(n) if construct_get(x, i) == C_S]
    if not cells:
        return []
    runs: List[List[int]] = []
    cur = [cells[0]]
    for c in cells[1:]:
        if c == cur[-1] + 1:
            cur.append(c)
        else:
            runs.append(cur)
            cur = [c]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    return runs


def max_s_run(x: int, n: int) -> int:
    return max((len(r) for r in structure_runs(x, n)), default=0)


def resource_cells(x: int, n: int) -> List[int]:
    return [i for i in range(n) if construct_get(x, i) in (C_M, C_P)]


def organization_intact(x: int, n: int) -> bool:
    """Structure readout: exactly one S-run of length 3 (resources ignored)."""
    runs = structure_runs(x, n)
    return len(runs) == 1 and len(runs[0]) == CONSTRUCT_SETPOINT


def is_target(x: int, n: int) -> bool:
    """Set-point class: organization intact and no resource cells in the ring."""
    return organization_intact(x, n) and not resource_cells(x, n)


def target_state(n: int, start: Optional[int] = None) -> Tuple[int, int]:
    if start is None:
        start = n // 3
    x = 0
    for i in range(CONSTRUCT_SETPOINT):
        x |= C_S << (2 * ((start + i) % n))
    return x, start


def block_start(n: int) -> int:
    return n // 3


def internal_state_readout(x: int, n: int) -> Dict[str, object]:
    """Internal structural state readout, ignoring environmental resources."""
    runs = structure_runs(x, n)
    lengths = sorted(len(r) for r in runs)
    return {
        "s_count": sum(lengths),
        "run_lengths": lengths,
        "n_runs": len(runs),
        "max_s_run": max(lengths, default=0),
    }


def row_summary(x: int, n: int) -> Tuple[bool, bool, int, int, int, int]:
    """Single-pass ``(is_target, intact, max_s_run, n_runs, s_count, n_res)``."""
    cells = [(x >> (2 * i)) & 3 for i in range(n)]
    s_cells = [i for i, v in enumerate(cells) if v == C_S]
    n_res = sum(1 for v in cells if v in (C_M, C_P))
    if not s_cells:
        return (False, False, 0, 0, 0, n_res)
    runs: List[List[int]] = []
    cur = [s_cells[0]]
    for c in s_cells[1:]:
        if c == cur[-1] + 1:
            cur.append(c)
        else:
            runs.append(cur)
            cur = [c]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
        runs[0] = runs[-1] + runs[0]
        runs.pop()
    lengths = [len(r) for r in runs]
    intact = len(runs) == 1 and lengths[0] == CONSTRUCT_SETPOINT
    return (
        bool(intact and n_res == 0),
        bool(intact),
        max(lengths),
        len(runs),
        sum(lengths),
        n_res,
    )


# ---------------------------------------------------------------------------
# Sustained periodic disturbance/resource schedule (period P = 50)
# ---------------------------------------------------------------------------

SCHEDULE_PERIOD = 50
EVENT_PATCH_RANGE = (-14, 10)  # relative offsets to block start, zero outside

# Event spec fields:
#   id, phase, duration, damage ((offset,state),), resources ((offset,state),)
SCHEDULE_EVENTS: Tuple[Dict[str, object], ...] = (
    {
        "id": "overgrowth_add",
        "phase": 0,
        "duration": 1,
        "damage": ((-1, C_S),),
        "resources": (),
        "kind": "structure_perturbation",
    },
    {
        "id": "hole_delete",
        "phase": 2,
        "duration": 1,
        "damage": ((1, C_BG),),
        "resources": (),
        "kind": "structure_perturbation",
    },
    {
        "id": "boundary_left_delete_P_repair",
        "phase": 4,
        "duration": 3,
        "damage": ((0, C_BG),),
        "resources": ((-2, C_P),),
        "kind": "damage_plus_resource",
    },
    {
        "id": "refusal_probe_P",
        "phase": 9,
        "duration": 2,
        "damage": (),
        "resources": ((-2, C_P),),
        "kind": "resource_only",
    },
    {
        "id": "refusal_probe_M",
        "phase": 13,
        "duration": 2,
        "damage": (),
        "resources": ((4, C_M),),
        "kind": "resource_only",
    },
    {
        "id": "boundary_right_delete_M_repair",
        "phase": 17,
        "duration": 2,
        "damage": ((2, C_BG),),
        "resources": ((3, C_M),),
        "kind": "damage_plus_resource",
    },
    {
        "id": "long_transit_P_refusal",
        "phase": 22,
        "duration": 10,
        "damage": (),
        "resources": ((-10, C_P),),
        "kind": "resource_only",
    },
    {
        "id": "excess_P_batch",
        "phase": 35,
        "duration": 6,
        "damage": (),
        "resources": ((-4, C_P), (-3, C_P), (-2, C_P)),
        "kind": "excess_resource_batch",
    },
    {
        "id": "excess_M_batch",
        "phase": 42,
        "duration": 6,
        "damage": (),
        "resources": ((4, C_M), (5, C_M), (6, C_M)),
        "kind": "excess_resource_batch",
    },
)

# Forced-control actuator phases: external writes of missing S cells.
ACTUATOR_REPAIR_EVENTS = ((5, 0), (18, 2))  # (phase, offset) -> write C_S


def event_at_phase(phase: int) -> Optional[Dict[str, object]]:
    """Return the event starting at row phase ``phase mod P`` (if any)."""
    r = phase % SCHEDULE_PERIOD
    for event in SCHEDULE_EVENTS:
        if int(event["phase"]) == r:
            return event
    return None


def active_event_at_row_phase(
    phase: int,
) -> Optional[Tuple[Dict[str, object], int]]:
    """Return ``(event, elapsed)`` for the event window containing row phase."""
    r = phase % SCHEDULE_PERIOD
    for event in SCHEDULE_EVENTS:
        p = int(event["phase"])
        d = int(event["duration"])
        if p <= r < p + d:
            return event, r - p
    return None


def event_window_rows() -> List[Tuple[int, int, str]]:
    """All active transient windows as (phase, elapsed, event_id)."""
    out: List[Tuple[int, int, str]] = []
    for event in SCHEDULE_EVENTS:
        p = int(event["phase"])
        for elapsed in range(int(event["duration"])):
            out.append((p, elapsed, str(event["id"])))
    return out


def schedule_table() -> List[Dict[str, object]]:
    return [
        {
            "id": str(e["id"]),
            "phase": int(e["phase"]),
            "duration": int(e["duration"]),
            "kind": str(e["kind"]),
            "damage_writes": [[int(o), int(v)] for o, v in e["damage"]],
            "resource_writes": [[int(o), int(v)] for o, v in e["resources"]],
            "resource_species": [
                "P" if v == C_P else "M" for _, v in e["resources"]
            ],
        }
        for e in SCHEDULE_EVENTS
    ]


def schedule_summary() -> Dict[str, object]:
    windows = []
    for e in SCHEDULE_EVENTS:
        p = int(e["phase"])
        d = int(e["duration"])
        windows.append((p, p + d))
    disjoint = all(
        windows[i][1] <= windows[i + 1][0] for i in range(len(windows) - 1)
    )
    assert disjoint
    resource_phases = sorted(
        {int(e["phase"]) for e in SCHEDULE_EVENTS if e["resources"]}
    )
    off_phases = [
        p for p in range(SCHEDULE_PERIOD) if p not in resource_phases
    ]
    resources_per_block = sum(len(e["resources"]) for e in SCHEDULE_EVENTS)
    damage_writes_per_block = sum(len(e["damage"]) for e in SCHEDULE_EVENTS)
    species_per_block = [
        "P" if v == C_P else "M"
        for e in SCHEDULE_EVENTS
        for _, v in e["resources"]
    ]
    return {
        "period": SCHEDULE_PERIOD,
        "events_per_block": len(SCHEDULE_EVENTS),
        "active_transient_rows_per_block": sum(
            int(e["duration"]) for e in SCHEDULE_EVENTS
        ),
        "event_windows": [[p, q] for p, q in windows],
        "event_windows_disjoint": bool(disjoint),
        "resource_on_phases": resource_phases,
        "resource_off_phases": off_phases,
        "resources_per_block": resources_per_block,
        "P_resources_per_block": sum(1 for s in species_per_block if s == "P"),
        "M_resources_per_block": sum(1 for s in species_per_block if s == "M"),
        "damage_writes_per_block": damage_writes_per_block,
        "resource_species_sequence_per_block": species_per_block,
        "other_resource_species": "not applicable (declared alphabet {0,S,M,P})",
        "background_phase_changes": (
            "vacuous: declared construct background is the single all-zero "
            "phase with p=1, s=0, L=1"
        ),
    }


# ---------------------------------------------------------------------------
# Certified local event-patch lookup (built once from local radius-3 rule)
# ---------------------------------------------------------------------------

def _base_target_offset_value(offset: int) -> int:
    return C_S if offset in (0, 1, 2) else C_BG


def _local_patch_step(patch: Dict[int, int]) -> Dict[int, int]:
    lo, hi = EVENT_PATCH_RANGE
    offsets = list(range(lo, hi + 1))
    arr = [patch.get(o, C_BG) for o in offsets]
    out: Dict[int, int] = {}
    m = len(arr)
    for i, o in enumerate(offsets):
        window = []
        for d in range(-3, 4):
            j = i + d
            window.append(arr[j] if 0 <= j < m else C_BG)
        out[o] = construct_decide(
            window[3], window[0], window[1], window[2],
            window[4], window[5], window[6],
        )
    return out


@lru_cache(maxsize=None)
def event_patch_lookup() -> Dict[str, Tuple[Dict[int, int], ...]]:
    """Certified local control table: event_id -> elapsed -> relative patch.

    Each patch is a mapping relative offset (to block start) -> state for the
    cells that differ from the base target ``S at offsets 0,1,2``.  Built once
    from the declared local radius-3 rule on the declared local patch range
    ``-14..+10`` with zero outer boundary; verified against direct ring CA in
    ``run_all`` on rings 16/24/32/40.
    """
    lookup: Dict[str, Tuple[Dict[int, int], ...]] = {}
    lo, hi = EVENT_PATCH_RANGE
    offsets = list(range(lo, hi + 1))
    for event in SCHEDULE_EVENTS:
        state = {o: _base_target_offset_value(o) for o in offsets}
        for o, v in event["damage"]:
            state[int(o)] = int(v)
        for o, v in event["resources"]:
            state[int(o)] = int(v)
        patches: List[Dict[int, int]] = []
        for elapsed in range(int(event["duration"])):
            diff = {
                o: v
                for o, v in state.items()
                if v != _base_target_offset_value(o)
            }
            patches.append(diff)
            state = _local_patch_step(state)
        lookup[str(event["id"])] = tuple(patches)
    return lookup


def apply_patch(base_state: int, patch: Dict[int, int], n: int, b: int) -> int:
    x = base_state
    for off, val in patch.items():
        x = construct_set(x, (b + off) % n, val)
    return x


def predict_row(t: int, n: int, lookup: Dict[str, Tuple[Dict[int, int], ...]]) -> int:
    """Event-driven prediction of row ``X_t`` with zero lattice stepping.

    Uses only the period-50 schedule, the certified per-event patch lookup and
    the declared base target state.
    """
    r = t % SCHEDULE_PERIOD
    base, b = target_state(n)
    active = active_event_at_row_phase(r)
    if active is None:
        return base
    event, elapsed = active
    patch = lookup[str(event["id"])][elapsed]
    return apply_patch(base, patch, n, b)


def predict_trajectory(
    horizon: int, n: int, lookup: Dict[str, Tuple[Dict[int, int], ...]]
) -> List[int]:
    return [predict_row(t, n, lookup) for t in range(horizon + 1)]


def prediction_operation_counts(horizon: int) -> Dict[str, int]:
    """Exact event/lookup/recurrence operation counts over rows [0, horizon]."""
    active_per_block = sum(int(e["duration"]) for e in SCHEDULE_EVENTS)
    full_blocks = horizon // SCHEDULE_PERIOD
    rem = horizon % SCHEDULE_PERIOD
    active_rows = full_blocks * active_per_block
    for p in range(rem + 1):
        if active_event_at_row_phase(p) is not None:
            active_rows += 1
    total_rows = horizon + 1
    events_inclusive = full_blocks * len(SCHEDULE_EVENTS)
    resources_exclusive = full_blocks * sum(
        len(e["resources"]) for e in SCHEDULE_EVENTS
    )
    damage_exclusive = full_blocks * sum(
        len(e["damage"]) for e in SCHEDULE_EVENTS
    )
    damage_inclusive = damage_exclusive
    for p in range(rem + 1):
        ev = event_at_phase(p)
        if ev is not None:
            events_inclusive += 1
            damage_inclusive += len(ev["damage"])
    # t in [0, horizon) also includes the partial block phases 0..rem-1
    partial_resources = 0
    partial_damage = 0
    for p in range(rem):
        ev = event_at_phase(p)
        if ev is not None:
            partial_resources += len(ev["resources"])
            partial_damage += len(ev["damage"])
    resources_exclusive += partial_resources
    damage_exclusive += partial_damage
    return {
        "prediction_rows_evaluated": total_rows,
        "prediction_event_patch_lookups": active_rows,
        "prediction_baseline_rows": total_rows - active_rows,
        "prediction_lattice_steps": 0,
        "prediction_period_reductions": total_rows,
        "recurrence_blocks": full_blocks,
        "event_starts_inclusive": events_inclusive,
        "resources_injected_exclusive": resources_exclusive,
        "damage_writes_exclusive": damage_exclusive,
        "damage_writes_inclusive": damage_inclusive,
    }


# ---------------------------------------------------------------------------
# Direct microscopic simulation and negative-control schedules
# ---------------------------------------------------------------------------

def run_direct(
    n: int,
    horizon: int,
    apply_events: bool = True,
    resources: bool = True,
    actuator: bool = False,
    extra=None,
) -> Tuple[List[int], Dict[str, int]]:
    """Direct radius-3 ring CA evolution with declared external events.

    Convention: at time ``t`` event writes scheduled at phase ``t mod P`` (and
    optional controls) are applied to the pre-event state, then the post-event
    row ``X_t`` is recorded; the next pre-event state is one CA step.  ``X_0``
    is therefore the post-event row at phase 0 (overgrowth at the set-point).
    """
    b = block_start(n)
    x, _ = target_state(n)
    rows: List[int] = []
    counts = {
        "lattice_steps": 0,
        "cell_steps": 0,
        "resource_writes": 0,
        "damage_writes": 0,
        "actuator_repair_writes": 0,
        "events_applied": 0,
    }
    for t in range(horizon + 1):
        if apply_events:
            ev = event_at_phase(t % SCHEDULE_PERIOD)
            if ev is not None:
                counts["events_applied"] += 1
                for off, val in ev["damage"]:
                    x = construct_set(x, (b + int(off)) % n, int(val))
                    counts["damage_writes"] += 1
                if resources:
                    for off, val in ev["resources"]:
                        x = construct_set(x, (b + int(off)) % n, int(val))
                        counts["resource_writes"] += 1
        if actuator:
            r = t % SCHEDULE_PERIOD
            for phase, off in ACTUATOR_REPAIR_EVENTS:
                if r == phase:
                    cell = (b + off) % n
                    if construct_get(x, cell) != C_S:
                        x = construct_set(x, cell, C_S)
                        counts["actuator_repair_writes"] += 1
        if extra is not None:
            x = extra(x, t)
        rows.append(x)
        if t < horizon:
            x = construct_step(x, n)
            counts["lattice_steps"] += 1
            counts["cell_steps"] += n
    return rows, counts


def make_excess_channel(n: int):
    """Deterministic continuous 4-channel excess supply (env writes if BG)."""
    b = block_start(n)
    sites = [
        ((b + off) % n, val)
        for off, val in ((-4, C_P), (5, C_M), (-8, C_P), (9, C_M))
    ]

    def extra(x: int, t: int) -> int:
        for cell, val in sites:
            if construct_get(x, cell) == C_BG:
                x = construct_set(x, cell, val)
        return x

    return extra
