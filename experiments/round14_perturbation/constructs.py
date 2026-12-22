"""Declared Round-14 B1 construct panel, backgrounds and target classes.

Every construct is declared explicitly with rule, geometry (open window with
infinite-background padding or finite ring), pure-shift background, initial
row, observation window/horizon and target class.  All builders are exact
integer/Boolean computations using only :mod:`experiments.round14_perturbation.core`.
"""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import core

# ---------------------------------------------------------------------------
# Named backgrounds (declared, each certified pure-shift in build_constructs)
# ---------------------------------------------------------------------------

RULE110_ETHER_WORD = "00010011011111"
RULE54_BACKGROUND_WORD = "00010111"
RULE184_ALTERNATING_WORD = "01"

#: Natural uniform vacuum overrides for affine/trivial control rules.  Rules
#: 30, 45 and 22 use the declared census selection policy (max p, max L, then
#: lexicographically smallest canonical word) over p <= 8.
CONTROL_BACKGROUND_OVERRIDES: Dict[int, str] = {
    0: "0",
    255: "1",
    90: "0",
    170: "0",
    204: "0",
    60: "0",
    102: "0",
}
CONTROL_CENSUS_RULES: Tuple[int, ...] = (30, 45, 22)

# Rule-54 organization walls ``(cut, charge)``, anchor phase 4 (Round-12/13
# committed organization witness; independently rebuilt by our own builder).
RULE54_WALLS: Tuple[Tuple[int, int], ...] = (
    (40, 4),
    (96, 1),
    (152, 1),
    (208, 1),
    (248, 1),
)
RULE54_ANCHOR_PHASE = 4
RULE54_RING_N = 320
RULE54_INTERFACE_WINDOW = 10
RULE54_RECURRENCE_PERIOD = 250
RULE54_RECURRENCE_SHIFT = 238
RULE54_INITIAL_SHA256 = (
    "8a09d02c6a12964593132c17f09ad3a3e363159f908a50ad8e4eb066d09358c6"
)
RULE54_X250_SHA256 = (
    "9b6e6ef4268eb62be505992e1b605e4c8104391a93406d776eb733306c84751b"
)

# Declared caps (mirrored in run_all.CAPS and manifest parameters).
CAPS: Dict[str, object] = {
    "deterministic_seed": "none (no RNG used)",
    "panel_rules": list(core.PANEL),
    "construct_rules": list(core.CONSTRUCT_RULES),
    "control_rules": list(core.CONTROL_RULES),
    # Rule-110 glider (line) baseline + extensions
    "glider_line_width": 600,
    "glider_line_phi": 0,
    "glider_line_t0": 0,
    "glider_line_defects": [152, 154, 155],
    "glider_line_reference_horizon": 90,
    "glider_line_baseline_cells": list(range(150, 158)),
    "glider_line_extended_cells": list(range(142, 169)),
    "glider_multi_bit_window": list(range(148, 160)),
    "glider_multi_bit_pair_size": 2,
    "glider_multi_bit_triple_core": list(range(151, 157)),
    "glider_multi_bit_triple_size": 3,
    "glider_region_starts": [148, 150, 152, 154, 156, 158],
    "glider_region_lengths": [2, 3, 4],
    "glider_timed_times": [0, 3, 6, 9, 12, 15, 18, 21, 24, 27],
    "glider_perturbation_horizon": 60,
    "glider_mode_width_cap": 7,
    "glider_gauge_shifts": [-14, 0, 14],
    # Rule-110 glider (ring 602)
    "glider_ring_n": 602,
    "glider_ring_horizon": 120,
    "glider_ring_scan_cells": list(range(148, 162)) + [0, 300, 450],
    "glider_ring_exact_cycle_horizon": 1000,
    # Rule-110 two-interface separating pair (ring 1120, committed witness family)
    "interface_pair_ring_n": 1120,
    "interface_pair_interval": [281, 302],
    "interface_pair_phase_delta": 8,
    "interface_pair_horizon": 120,
    "interface_pair_sample_times": [0, 84, 120],
    "interface_pair_scan_cells": [
        279, 280, 281, 282, 283, 299, 300, 301, 302, 303, 304, 500, 900,
    ],
    "interface_pair_timed_times": [0, 10, 20, 30, 40],
    "interface_pair_recruitment_cells": [281, 560, 900],
    # Rule-184 car (line)
    "car_line_width": 160,
    "car_line_defect": 20,
    "car_line_baseline_cells": list(range(17, 24)),
    "car_line_extended_cells": list(range(14, 31)),
    "car_line_horizon": 60,
    "car_mode_width_cap": 6,
    # Rule-184 car (ring)
    "car_ring_n": 160,
    "car_ring_defect": 20,
    "car_ring_horizon": 80,
    "car_ring_all_cells": list(range(160)),
    "car_ring_region_starts": [18, 20, 22, 60, 100],
    "car_ring_region_lengths": [2, 3],
    "car_ring_timed_times": [0, 10, 20, 30, 40, 50],
    # Rule-184 alternating domain-wall ring
    "alternating_wall_ring_n": 80,
    "alternating_wall_interval": [30, 40],
    "alternating_wall_horizon": 120,
    "alternating_wall_all_cells": list(range(80)),
    # Rule-54 interface organization ring
    "rule54_ring_n": RULE54_RING_N,
    "rule54_recruitment_horizon": 1500,
    "rule54_recurrence_checks": 751,
    "rule54_single_cell_cells": list(range(320)),
    "rule54_perturbation_horizon": 1000,
    "rule54_region_starts": [38, 39, 40, 41, 42, 80, 120, 200, 300],
    "rule54_region_lengths": [2, 3],
    "rule54_wall_region_starts": [96, 152, 208, 248],
    "rule54_damage_window": 3,
    "rule54_timed_times": [0, 50, 100, 150, 200, 250, 300, 350],
    "rule54_timed_cells": [39, 100],
    "rule54_recruitment_charges": [1, 2, 3, 4, 5, 6, 7],
    "rule54_recruitment_position": 280,
    "rule54_recruitment_length": 8,
    "rule54_recruitment_positions": [100, 280, 300],
    "rule54_recruitment_lengths": [4, 8, 12],
    "rule54_iterated_positions": [100, 20],
    "rule54_interface_window": RULE54_INTERFACE_WINDOW,
    # Rule-232 all-ones repair-positive control (declared off-panel)
    "r232_ring_n": 16,
    "r232_horizon": 4,
    # Panel-control perturbation probes
    "panel_control_p_max": 8,
    "panel_control_ring_min_n": 48,
    "panel_control_horizon": 24,
    "panel_control_mode_width_cap": 12,
    # Recruitment on line/ring resources
    "glider_resource_tokens": [
        {"pos": 160, "length": 1, "time": 0},
        {"pos": 165, "length": 1, "time": 0},
        {"pos": 170, "length": 1, "time": 0},
        {"pos": 140, "length": 1, "time": 0},
        {"pos": 145, "length": 1, "time": 0},
        {"pos": 165, "length": 1, "time": 15},
        {"pos": 0, "length": 1, "time": 0},
        {"pos": 599, "length": 1, "time": 0},
    ],
    "car_resource_tokens": [
        {"pos": 60, "length": 1},
        {"pos": 100, "length": 1},
        {"pos": 140, "length": 1},
        {"pos": 60, "length": 2},
        {"pos": 100, "length": 2},
        {"pos": 60, "length": 3},
        {"pos": 100, "length": 3},
    ],
    "car_line_boundary_tokens": [{"pos": 158}, {"pos": 159}],
    "neg_control_exhaustive_width_max": 6,
}


def background_spec(rule: int) -> Dict[str, object]:
    """Declared control background certificate for a panel rule."""
    if rule == 110:
        cert = core.pure_shift_certificate(rule, RULE110_ETHER_WORD)
        cert["selection_note"] = "declared committed Rule-110 ether word (p=14)"
        return cert
    if rule == 54:
        cert = core.pure_shift_certificate(rule, RULE54_BACKGROUND_WORD)
        cert["selection_note"] = "declared committed Rule-54 p=8 background"
        return cert
    if rule == 184:
        cert = core.pure_shift_certificate(rule, RULE184_ALTERNATING_WORD)
        cert["selection_note"] = "declared alternating background 01 (p=2)"
        return cert
    if rule in CONTROL_BACKGROUND_OVERRIDES:
        word = CONTROL_BACKGROUND_OVERRIDES[rule]
        cert = core.pure_shift_certificate(rule, word)
        cert["selection_note"] = "declared natural uniform vacuum override"
        return cert
    if rule in CONTROL_CENSUS_RULES:
        sel = core.select_background(rule, int(CAPS["panel_control_p_max"]))
        cert = dict(sel["selected"])
        cert["selection_note"] = sel["selection_policy"]
        cert["census_orbits_total"] = sel["census_orbits_total"]
        return cert
    raise ValueError(f"no declared background policy for rule {rule}")


def _ring_background_rows(word: str, s: int, n: int) -> set:
    """All rotations of the background phase rows (finite phase orbit set)."""
    p = len(word)
    out = set()
    for t in range(p):
        row = core.background_row(word, s, t, n, 0)
        out.update(core.rotations(row, n))
    return out


def _target_rotation_set(cycle_rows: Sequence[int], n: int) -> set:
    out = set()
    for row in cycle_rows:
        out.update(core.rotations(row, n))
    return out


def _target_lookup(cycle_rows: Sequence[int], n: int) -> Dict[int, Tuple[int, int]]:
    lookup: Dict[int, Tuple[int, int]] = {}
    for idx, row in enumerate(cycle_rows):
        cur = row
        mask = (1 << n) - 1
        for k in range(n):
            if cur not in lookup:
                lookup[cur] = (idx, k)
            cur = ((cur << 1) & mask) | (cur >> (n - 1))
    return lookup


# ---------------------------------------------------------------------------
# Target-class predicates
# ---------------------------------------------------------------------------


def shift_mask(mask: int, k: int, n: int) -> int:
    """Translate defect bits ``i -> i + k``, clipping to the window ``0..n-1``."""
    if k >= 0:
        return (mask << k) & ((1 << n) - 1)
    return mask >> (-k)


def line_background(spec: Dict[str, object], t: int) -> int:
    bg = spec["background"]
    return core.background_row(
        str(bg["word"]),
        int(bg["s"]),
        int(spec["t0"]) + t,
        int(spec["n"]),
        int(spec["phi"]),
    )


def line_defect(spec: Dict[str, object], row: int, t: int) -> int:
    return row ^ line_background(spec, t)


def line_target_class(
    spec: Dict[str, object], row: int, t: int, reference_row: int
) -> bool:
    kind = spec["target"]["kind"]
    D = line_defect(spec, row, t)
    if kind == "mode_shape":
        R = line_defect(spec, reference_row, t)
        return any(
            shift_mask(R, int(k), int(spec["n"])) == D
            for k in spec["target"]["gauge_shifts"]
        )
    if kind == "single_defect":
        return core.popcount(D) == 1
    raise ValueError(f"unknown line target kind {kind}")


def ring_target_class(
    spec: Dict[str, object], row: int, t: int, reference_row: int
) -> bool:
    kind = spec["target"]["kind"]
    if kind == "rotation_cycle":
        return row in spec["target_rows"]
    if kind == "rotation_cycle_or_exact":
        return row in spec["target_rows"]
    if kind == "popcount":
        return core.popcount(row) == int(spec["target"]["value"])
    if kind == "all_ones":
        return row == (1 << int(spec["n"])) - 1
    if kind == "two_domain_arc":
        n = int(spec["n"])
        bg = spec["background"]
        phi_t = (int(spec["t0"]) + t) * 0  # phase formula handled by background_row
        ph0 = core.background_row(
            str(bg["word"]), int(bg["s"]), int(spec["t0"]) + t, n, int(spec["phi"])
        )
        phd = core.background_row(
            str(bg["word"]),
            int(bg["s"]),
            int(spec["t0"]) + t,
            n,
            int(spec["target"]["phase_delta"]),
        )
        return _is_two_domain_arc(row, ph0, phd, n)
    if kind == "alternating_interval":
        n = int(spec["n"])
        D = row ^ core.background_row(
            str(spec["background"]["word"]),
            int(spec["background"]["s"]),
            int(spec["t0"]) + t,
            n,
            int(spec["phi"]),
        )
        expected = min(10 + 2 * t, n)
        return core.popcount(D) == expected and _is_contiguous_cyclic(D, n)
    raise ValueError(f"unknown ring target kind {kind}")


def _is_contiguous_cyclic(mask: int, n: int) -> bool:
    """True iff ``mask`` is the full ring or one nonempty cyclic interval."""
    if mask == 0:
        return False
    if mask == (1 << n) - 1:
        return True
    # linear (non-wrapping) contiguous block or complement of one
    pos = [i for i in range(n) if (mask >> i) & 1]
    if not pos:
        return False
    # count runs on the cycle
    runs = 0
    for i in range(n):
        cur = (mask >> i) & 1
        prev = (mask >> ((i - 1) % n)) & 1
        if cur == 1 and prev == 0:
            runs += 1
    return runs == 1


def _is_two_domain_arc(row: int, ph0: int, phd: int, n: int) -> bool:
    """Exact two-domain membership: some cyclic interval I has phase phd on I,
    phase ph0 outside I, i.e. mismatches to ph0 lie inside a single cyclic arc
    that contains no mismatch to phd."""
    S0 = row ^ ph0
    Sd = row ^ phd
    if S0 == 0:
        return True
    pos: List[int] = []
    y = S0
    while y:
        lsb = y & -y
        pos.append(lsb.bit_length() - 1)
        y ^= lsb
    if len(pos) >= n:
        return False
    k = len(pos)
    best_gap = -1
    best_i = 0
    for i in range(k):
        a = pos[i]
        b = pos[(i + 1) % k]
        gap = (b - a) % n
        if gap == 0:
            gap = n
        if gap > best_gap:
            best_gap = gap
            best_i = i
    start = pos[(best_i + 1) % k]
    end = pos[best_i]
    length = (end - start) % n + 1
    arc_mask = 0
    for j in range(length):
        arc_mask |= 1 << ((start + j) % n)
    return (Sd & arc_mask) == 0


# ---------------------------------------------------------------------------
# Construct builders
# ---------------------------------------------------------------------------


def _glider_line() -> Dict[str, object]:
    bg = background_spec(110)
    n = int(CAPS["glider_line_width"])
    phi = int(CAPS["glider_line_phi"])
    t0 = int(CAPS["glider_line_t0"])
    defects = list(CAPS["glider_line_defects"])
    initial = core.background_row(str(bg["word"]), int(bg["s"]), t0, n, phi)
    for pos in defects:
        initial ^= 1 << pos
    ref_horizon = int(CAPS["glider_line_reference_horizon"])
    ref_rows = core.line_rows_with_background(
        initial, 110, str(bg["word"]), int(bg["s"]), n, ref_horizon, phi, t0
    )
    spec = {
        "name": "r110_glider_line",
        "role": "localized_glider_baseline",
        "rule": 110,
        "geometry": "line",
        "background": bg,
        "phi": phi,
        "t0": t0,
        "n": n,
        "defects": defects,
        "walls": None,
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": ref_horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": int(CAPS["glider_mode_width_cap"]),
        "target": {
            "kind": "mode_shape",
            "gauge_shifts": list(CAPS["glider_gauge_shifts"]),
            "declaration": "defect pattern equals reference defect pattern "
            "translated by a multiple of the background period p=14",
        },
    }
    return spec


def _glider_ring() -> Dict[str, object]:
    bg = background_spec(110)
    n = int(CAPS["glider_ring_n"])
    defects = list(CAPS["glider_line_defects"])
    initial = core.background_row(str(bg["word"]), int(bg["s"]), 0, n, 0)
    for pos in defects:
        initial ^= 1 << pos
    horizon = int(CAPS["glider_ring_horizon"])
    ref_rows = core.ring_rows(initial, 110, n, horizon)
    # canonical cycle of the reference ring trajectory (period 3, shift 2)
    canon = core.find_canonical_cycle(initial, 110, n, 20)
    cycle_rows = ref_rows[: int(canon["period"])]
    target_rows = _target_rotation_set(cycle_rows, n)
    spec = {
        "name": "r110_glider_ring",
        "role": "localized_glider_ring",
        "rule": 110,
        "geometry": "ring",
        "background": bg,
        "phi": 0,
        "t0": 0,
        "n": n,
        "defects": defects,
        "walls": None,
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": int(CAPS["glider_mode_width_cap"]),
        "canonical_cycle": {
            "period": canon["period"],
            "shift": canon["canonical_shift"],
            "transient": canon["transient"],
        },
        "target_rows": target_rows,
        "background_rows": _ring_background_rows(
            str(bg["word"]), int(bg["s"]), n
        ),
        "target": {
            "kind": "rotation_cycle",
            "declaration": "spatial translation orbit (gauge) of the three "
            "canonical cycle phases R_{t+3}=shift_2(R_t)",
        },
    }
    return spec


def _car_line() -> Dict[str, object]:
    bg = core.pure_shift_certificate(184, "0")
    bg["selection_note"] = "declared uniform zero background for the single car"
    n = int(CAPS["car_line_width"])
    pos = int(CAPS["car_line_defect"])
    initial = 1 << pos
    horizon = int(CAPS["car_line_horizon"])
    ref_rows = core.line_rows_with_background(
        initial, 184, str(bg["word"]), int(bg["s"]), n, horizon, 0, 0
    )
    spec = {
        "name": "r184_car_line",
        "role": "single_particle_baseline",
        "rule": 184,
        "geometry": "line",
        "background": bg,
        "phi": 0,
        "t0": 0,
        "n": n,
        "defects": [pos],
        "walls": None,
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": int(CAPS["car_mode_width_cap"]),
        "target": {
            "kind": "single_defect",
            "declaration": "exactly one particle (defect) anywhere in the window",
        },
    }
    return spec


def _car_ring() -> Dict[str, object]:
    bg = core.pure_shift_certificate(184, "0")
    bg["selection_note"] = "declared uniform zero background for the single car"
    n = int(CAPS["car_ring_n"])
    pos = int(CAPS["car_ring_defect"])
    initial = 1 << pos
    horizon = int(CAPS["car_ring_horizon"])
    ref_rows = core.ring_rows(initial, 184, n, horizon)
    spec = {
        "name": "r184_car_ring",
        "role": "single_particle_ring",
        "rule": 184,
        "geometry": "ring",
        "background": bg,
        "phi": 0,
        "t0": 0,
        "n": n,
        "defects": [pos],
        "walls": None,
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": int(CAPS["car_mode_width_cap"]),
        "background_rows": {0},
        "target_rows": None,
        "target": {
            "kind": "popcount",
            "value": 1,
            "declaration": "single-particle class: ring particle number 1",
        },
    }
    return spec


def _alternating_wall_ring() -> Dict[str, object]:
    bg = background_spec(184)
    n = int(CAPS["alternating_wall_ring_n"])
    a0, b0 = CAPS["alternating_wall_interval"]
    initial = core.background_row(str(bg["word"]), int(bg["s"]), 0, n, 0)
    for i in range(int(a0), int(b0)):
        initial ^= 1 << i
    horizon = int(CAPS["alternating_wall_horizon"])
    ref_rows = core.ring_rows(initial, 184, n, horizon)
    cycle = core.find_exact_cycle(initial, 184, n, horizon)
    spec = {
        "name": "r184_alternating_wall_ring",
        "role": "decaying_domain_wall_negative_control",
        "rule": 184,
        "geometry": "ring",
        "background": bg,
        "phi": 0,
        "t0": 0,
        "n": n,
        "defects": None,
        "walls": [[int(a0), int(b0)]],
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": n,
        "background_rows": _ring_background_rows(
            str(bg["word"]), int(bg["s"]), n
        ),
        "target_rows": None,
        "reference_cycle": {
            "kind": cycle["kind"],
            "transient": cycle.get("transient"),
            "period": cycle.get("period"),
        },
        "target": {
            "kind": "alternating_interval",
            "declaration": "relative to B_t, defect is one contiguous cyclic "
            "interval of length min(10+2t, 80) for t <= 45 (reference decays "
            "to the opposite alternating phase at t=35)",
        },
    }
    return spec


def _rule54_org_ring() -> Dict[str, object]:
    bg = background_spec(54)
    n = int(CAPS["rule54_ring_n"])
    word = str(bg["word"])
    initial = core.build_from_walls(
        RULE54_WALLS, RULE54_ANCHOR_PHASE, word, n
    )
    ref_horizon = 1000
    ref_rows = core.ring_rows(initial, 54, n, ref_horizon)
    # exact recurrence certificate rows[t+250] == shift_238(rows[t])
    period = RULE54_RECURRENCE_PERIOD
    shift = RULE54_RECURRENCE_SHIFT
    checks = int(CAPS["rule54_recurrence_checks"])
    rec_failures = 0
    for t in range(checks):
        if ref_rows[t + period] != core.shift_int(ref_rows[t], shift, n):
            rec_failures += 1
    cycle_rows = ref_rows[:period]
    target_rows = _target_rotation_set(cycle_rows, n)
    lookup = _target_lookup(cycle_rows, n)
    spec = {
        "name": "r54_interface_org_ring",
        "role": "interface_organization_witness",
        "rule": 54,
        "geometry": "ring",
        "background": bg,
        "phi": 0,
        "t0": 0,
        "n": n,
        "defects": None,
        "walls": [list(w) for w in RULE54_WALLS],
        "anchor_phase": RULE54_ANCHOR_PHASE,
        "interface_window": int(CAPS["rule54_interface_window"]),
        "wall_charges": [q for _, q in RULE54_WALLS],
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": ref_horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": n,
        "recurrence": {
            "period": period,
            "shift": shift,
            "checks": checks,
            "failures": rec_failures,
        },
        "x250_row_sha256": core.sha256_text(core.int_to_word(ref_rows[250], n)),
        "target_rows": target_rows,
        "target_lookup": lookup,
        "cycle_rows_count": len(cycle_rows),
        "background_rows": _ring_background_rows(word, int(bg["s"]), n),
        "target": {
            "kind": "rotation_cycle",
            "declaration": "spatial translation and temporal-cycle-phase gauge "
            "orbit of the 250 certified cycle rows of the 5-wall organization",
        },
    }
    return spec


def _r110_interface_pair_ring() -> Dict[str, object]:
    bg = background_spec(110)
    n = int(CAPS["interface_pair_ring_n"])
    a0, b0 = CAPS["interface_pair_interval"]
    delta = int(CAPS["interface_pair_phase_delta"])
    word = str(bg["word"])
    s = int(bg["s"])
    initial = core.background_row(word, s, 0, n, 0)
    inner = core.background_row(word, s, 0, n, delta)
    mask = 0
    for i in range(int(a0), int(b0)):
        mask |= 1 << i
    initial = (initial & ~mask) | (inner & mask)
    horizon = int(CAPS["interface_pair_horizon"])
    ref_rows = core.ring_rows(initial, 110, n, horizon)
    sample_times = [int(t) for t in CAPS["interface_pair_sample_times"]]
    diff_counts = [
        core.popcount(
            int(ref_rows[t]) ^ core.background_row(word, s, t, n, 0)
        )
        for t in sample_times
    ]
    return {
        "name": "r110_interface_pair_ring",
        "role": "separating_two_interface_composite_witness",
        "rule": 110,
        "geometry": "ring",
        "background": bg,
        "phi": 0,
        "t0": 0,
        "n": n,
        "defects": None,
        "walls": [[int(a0), int(b0)]],
        "phase_delta": delta,
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": n,
        "sample_times": sample_times,
        "diff_counts_at_sample_times": diff_counts,
        "background_rows": _ring_background_rows(word, s, n),
        "target_rows": None,
        "target": {
            "kind": "two_domain_arc",
            "phase_delta": delta,
            "declaration": "exact piecewise two-domain row: some cyclic "
            "interval carries phase phi+s*t+delta and its complement phase "
            "phi+s*t (mismatch arc test)",
        },
    }


def _r232_all_ones_ring() -> Dict[str, object]:
    bg = core.pure_shift_certificate(232, "1")
    n = int(CAPS["r232_ring_n"])
    initial = (1 << n) - 1
    horizon = int(CAPS["r232_horizon"])
    ref_rows = core.ring_rows(initial, 232, n, horizon)
    spec = {
        "name": "r232_all_ones_ring",
        "role": "homogeneous_repair_positive_control_off_panel",
        "rule": 232,
        "geometry": "ring",
        "background": bg,
        "phi": 0,
        "t0": 0,
        "n": n,
        "defects": [],
        "walls": None,
        "initial_row": initial,
        "initial_word_sha256": core.sha256_text(core.int_to_word(initial, n)),
        "reference_horizon": horizon,
        "reference_rows": ref_rows,
        "mode_width_cap": n,
        "background_rows": {(1 << n) - 1},
        "target_rows": None,
        "target": {
            "kind": "all_ones",
            "declaration": "homogeneous all-ones class (one cell per site = 1)",
        },
    }
    return spec


def build_constructs() -> Dict[str, Dict[str, object]]:
    """Build all declared constructs and verify reference target-class facts."""
    specs = {
        "r110_glider_line": _glider_line(),
        "r110_glider_ring": _glider_ring(),
        "r110_interface_pair_ring": _r110_interface_pair_ring(),
        "r184_car_line": _car_line(),
        "r184_car_ring": _car_ring(),
        "r184_alternating_wall_ring": _alternating_wall_ring(),
        "r54_interface_org_ring": _rule54_org_ring(),
        "r232_all_ones_ring": _r232_all_ones_ring(),
    }
    # Verify unperturbed reference trajectories satisfy the declared target.
    for name, spec in specs.items():
        for t, row in enumerate(spec["reference_rows"]):
            if spec["geometry"] == "line":
                ok = line_target_class(spec, row, t, row)
            else:
                ok = ring_target_class(spec, row, t, row)
            if not ok:
                raise AssertionError(
                    f"reference trajectory violates declared target class: {name} t={t}"
                )
    return specs
