"""Round-14 lane B3 ``sustained-org``: sustained organization long-horizon certificate.

Universe and organization (building on, but not importing, Round-12 lane
``round12-cycle``):

* Rule 54, ring ``N = 320``, pure-shift background ``w = 00010111``
  (``p = 8``, raw shift ``s = 5``, signed ``s = -3``, temporal period ``L = 8``).
* Sharp domain-phase interface species ``I1`` (charge +1, q=3, e=-1, lab
  velocity -1/3) and ``I4`` (charge +4, q=2, e=+2, lab velocity +1).
* Five-interface cycle: four ``I1`` walls and one ``I4`` wall, total charge
  ``4*1 + 4 = 8 = 0 mod 8``, at initial cuts ``[40, 96, 152, 208, 248]`` with
  domain phases ``[0, 1, 2, 3, 4]``.  The cycle has four certified elastic
  ``I4 + I1 -> I1 + I4`` collisions per 250-step recurrence block (onsets
  ``42, 87, 132, 163``) and exact recurrence ``X_{t+250} = shift_238(X_t)``.
* Organization class ``C`` = the 80,000 shifted cycle rows
  ``{shift_s(X_u) : u in 0..249, s in 0..319}``.  The declared equivalence is
  uniform spatial translation (translation gauge) with the cycle time phase
  tracked; ``C`` includes the four collision windows.
* Repeated perturbation/maintenance protocol: in every 250-step block four
  single-cell flips are applied at block phases ``[0, 50, 100, 190]`` on cells
  ``[39, 87, 133, 217]`` (I4 alignment-slack neighbourhood), translated by the
  recurrence shift ``238`` per block.  Each perturbation takes the row out of
  ``C`` for a certified transient and heals in ``Delta <= 3`` steps to the
  exact unperturbed baseline row (same time, same shift).  All 1,600 events in
  ``[0, 100000)`` recover within ``Delta <= 3`` and the four collisions per
  block continue unchanged (1,600 collisions in ``[0, 100000)``).

The event-driven prediction path uses only the certified free-interface
kinematics, the certified 5-step/25-bit pair-collision lookup trace, the
certified local perturbation transient masks, and the proven recurrence; it
performs **0** lattice steps.  Direct microscopic evolution is used only for
verification (unperturbed base/prefix/horizon spots; perturbed prefix up to
``T_verify = 2500`` and horizon spots to ``T = 100000``; exhaustive
perturbation scans; negative controls).

All arithmetic is exact integer/Boolean plus SHA-256 over deterministic ASCII.
No floating point, randomness or wall-clock dependence.  No biological-agency,
actual-life, physical-constant or completed-theory claim is made; "organization",
"self-maintenance" and "repair" are operational terms under the declared finite
definitions and caps.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared constants and caps
# ---------------------------------------------------------------------------

RULE = 54
WORD = "00010111"
P = 8
S_RAW = 5
S_SIGNED = -3
L_TEMPORAL = 8
N_RING = 320  # 40 * p

BASE_PERIOD = 250
BASE_SHIFT = 238  # == -82 mod 320
WINDOW_STEPS = 5  # collision window [onset, onset+4]; free again at onset+5
PAIR_PATCH_RADIUS = 12
KIN_CAP = 180
LINE_N = 512
PAIR_LINE_N = 256

T_VERIFY = 2500
T_HORIZON = 100000
UNPERTURBED_SPOT_TIMES = [25000, 50000, 75000, 100000]
PERTURBATION_PHASE_SPOTS = [25000, 50000, 75000, 100000]
FREE_PHASE_SPOTS = [25010, 50010, 75010, 99960]
COLLISION_PHASE_SPOTS = [25042, 50087, 75132, 99913]

PERTURB_PATCH_RADIUS = 1
SCAN_DELTA_CAP = 8
PHASE0_SCAN_HORIZON = 2500
REGION_SCAN_HORIZON = 1000
REGION_STARTS = [38, 39, 40, 41, 42, 80, 120, 200, 300]
REGION_LENGTHS = [2, 3]
OUT_OF_BASIN_CONTROL_CELLS = [100, 40, 96, 152, 208, 248]

ROOT = Path(__file__).resolve().parents[2]

SPECIES = {
    "I1": {"charge": 1, "q": 3, "e": -1, "velocity": "-1/3", "width": 0},
    "I4": {"charge": 4, "q": 2, "e": 2, "velocity": "+1", "width": 0},
}

# Initial ring interfaces (id, species, cut at t=0, left-domain phase at t=0).
INITIAL_INTERFACES = [
    {"id": "I4", "species": "I4", "cut": 40, "left_phase": 4, "charge": 4},
    {"id": "1", "species": "I1", "cut": 96, "left_phase": 0, "charge": 1},
    {"id": "2", "species": "I1", "cut": 152, "left_phase": 1, "charge": 1},
    {"id": "3", "species": "I1", "cut": 208, "left_phase": 2, "charge": 1},
    {"id": "4", "species": "I1", "cut": 248, "left_phase": 3, "charge": 1},
]
INITIAL_PAIRS = [(40, 0), (96, 1), (152, 2), (208, 3), (248, 4)]
EVENT_ORDER = ["1", "2", "3", "4"]
EVENTS_BASE = [
    {"event": 1, "t_onset": 42, "x_star": 82, "i1_id": "1", "t_settle": 46, "free_at": 47},
    {"event": 2, "t_onset": 87, "x_star": 124, "i1_id": "2", "t_settle": 91, "free_at": 92},
    {"event": 3, "t_onset": 132, "x_star": 166, "i1_id": "3", "t_settle": 136, "free_at": 137},
    {"event": 4, "t_onset": 163, "x_star": 194, "i1_id": "4", "t_settle": 167, "free_at": 168},
]

# Declared repeated perturbation modules in the base block.  ``phase`` is the
# block phase at which the single-cell flip is applied (row at that time is the
# post-perturbation row), ``cell`` is the lab cell in block 0, and ``delay`` is
# the certified exact same-time recovery delay in steps.
BLOCK_PERTURBATIONS = [
    {"id": "P0", "phase": 0, "cell": 39, "delay": 2},
    {"id": "P50", "phase": 50, "cell": 87, "delay": 3},
    {"id": "P100", "phase": 100, "cell": 133, "delay": 2},
    {"id": "P190", "phase": 190, "cell": 217, "delay": 2},
]

PRIOR_ARTIFACTS = [
    "experiments/round12_cycle/data/results.json",
    "experiments/round12_sustained/data/results.json",
    "experiments/round14_org_formalism/data/results.json",
    "experiments/round14_org_discovery/data/results.json",
    "experiments/round14_panel_org/data/results.json",
    "experiments/round14_bench/data/results.json",
    "experiments/round14_competitive_org/data/results.json",
]


# ---------------------------------------------------------------------------
# Checks helper
# ---------------------------------------------------------------------------

class Checks:
    """Deterministic boolean check collector."""

    def __init__(self) -> None:
        self.items: List[Dict] = []

    def add(self, name: str, condition: bool, detail=None) -> None:
        self.items.append({"name": name, "passed": bool(condition), "detail": detail})

    def summary(self) -> Dict:
        failures = sum(0 if item["passed"] else 1 for item in self.items)
        return {
            "total": len(self.items),
            "failures": failures,
            "all_passed": failures == 0,
        }


# ---------------------------------------------------------------------------
# Exact ECA / bit-row primitives (fresh stdlib implementation)
# ---------------------------------------------------------------------------

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha256_rows(rows: Sequence[int], n: int, header: str) -> str:
    h = hashlib.sha256()
    h.update(header.encode("ascii"))
    h.update(b"\n")
    for row in rows:
        h.update(int_to_word(row, n).encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def _apply_rule_masks(left: int, center: int, right: int, rule: int, mask: int) -> int:
    nl = (~left) & mask
    nc = (~center) & mask
    nr = (~right) & mask
    out = 0
    for triple in range(8):
        if (rule >> triple) & 1:
            lb = (triple >> 2) & 1
            cb = (triple >> 1) & 1
            hb = triple & 1
            out |= (
                (left if lb else nl)
                & (center if cb else nc)
                & (right if hb else nr)
            )
    return out & mask


def ring_step(x: int, rule: int = RULE, n: int = N_RING) -> int:
    if x < 0 or x >> n:
        raise ValueError("row has bits outside ring")
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (x >> (n - 1))
    right = (x >> 1) | ((x & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def line_step(x: int, left_pad: int, right_pad: int, rule: int, n: int) -> int:
    mask = (1 << n) - 1
    left = ((x << 1) & mask) | (left_pad & 1)
    right = (x >> 1) | ((right_pad & 1) << (n - 1))
    return _apply_rule_masks(left, x, right, rule, mask)


def word_to_int(word: str) -> int:
    x = 0
    for i, ch in enumerate(word):
        if ch == "1":
            x |= 1 << i
    return x


def int_to_word(x: int, n: int) -> str:
    return "".join("1" if (x >> i) & 1 else "0" for i in range(n))


def rotate_int(x: int, shift: int, p: int) -> int:
    """shift_s on a p-bit word: output bit i = input bit (i-s) mod p."""
    shift %= p
    if shift == 0:
        return x
    mask = (1 << p) - 1
    return ((x << shift) | (x >> (p - shift))) & mask


WORD_INT = word_to_int(WORD)
PHASE_INTS = [rotate_int(WORD_INT, r, P) for r in range(P)]


def pbit(phase: int, i: int) -> int:
    return (PHASE_INTS[phase % P] >> (i % P)) & 1


def line_phase_row(phase: int, n: int) -> int:
    base = PHASE_INTS[phase % P]
    x = 0
    for i in range(n):
        if (base >> (i % P)) & 1:
            x |= 1 << i
    return x


def two_phase_line(ph_left: int, ph_right: int, cut: int, n: int,
                   left_row: int, right_row: int, mask: int) -> int:
    if cut <= 0:
        return right_row
    if cut >= n:
        return left_row
    low = (1 << cut) - 1
    return (left_row & low) | (right_row & (~low & mask))


def shift_row(x: int, shift: int, n: int = N_RING) -> int:
    """output bit i = input bit (i-shift) mod n."""
    shift %= n
    if shift == 0:
        return x
    mask = (1 << n) - 1
    return ((x << shift) | (x >> (n - shift))) & mask


def row_from_pairs(pairs: Sequence[Tuple[int, int]], n: int = N_RING) -> int:
    """Cyclic piecewise-phase row from sorted (cut, phase_of_domain_at_cut)."""
    items = sorted(pairs)
    k = len(items)
    x = 0
    for j, (a, ph) in enumerate(items):
        b = items[(j + 1) % k][0]
        if b < a:
            b += n
        for idx in range(a, b):
            i = idx % n
            if pbit(ph, i):
                x |= 1 << i
    return x


def build_from_walls(walls: Sequence[Tuple[int, int]], anchor_phase: int,
                     n: int = N_RING) -> int:
    """Cyclic row from sorted walls (cut, charge); wrap domain has anchor_phase."""
    ws = sorted(walls)
    k = len(ws)
    total = sum(q for _, q in ws) % P
    if total != 0:
        raise ValueError("wall charges do not close mod p")
    phases = {k - 1: anchor_phase % P}
    cur = anchor_phase % P
    for j in range(0, k - 1):
        cur = (cur + ws[j][1]) % P
        phases[j] = cur
    return row_from_pairs([(ws[j][0], phases[j]) for j in range(k)], n)


def canonical_rotation_min(x: int, n: int = N_RING) -> int:
    """Minimum integer among all n spatial rotations (translation gauge)."""
    best = x
    for s in range(1, n):
        r = shift_row(x, s, n)
        if r < best:
            best = r
    return best


# ---------------------------------------------------------------------------
# Free single-interface kinematics (certified by exact line simulation)
# ---------------------------------------------------------------------------

def derive_free_kinematics(cap: int = KIN_CAP) -> Dict:
    """Certify free interface motion on an open line with vacuum boundaries.

    I1 (delta=1, q=3, e=-1): valid residues {0,1,2,3,5,6,7}; upper endpoint
    ``u(c0,t) = 8*floor(c0/8) + V[c0 mod 8][t mod 3] - floor(t/3)``.
    I4 (delta=4, q=2, e=+2): valid residues {0,1,3,4,5,7}; center ``c0+t``.
    """
    n = LINE_N
    mask = (1 << n) - 1
    phase_rows = [line_phase_row(ph, n) for ph in range(P)]

    i1_tables: Dict[int, Tuple[int, int, int]] = {}
    i1_checks = 0
    i1_failures = 0
    for r in range(P):
        c0 = 256 + r
        x = two_phase_line(0, 1, c0, n, phase_rows[0], phase_rows[1], mask)
        exact_sets: List = []
        ok_all = True
        for t in range(cap + 1):
            lrow = phase_rows[(S_RAW * t) % P]
            rrow = phase_rows[(1 + S_RAW * t) % P]
            lo = max(1, c0 - t - 8)
            hi = min(n, c0 + t + 12)
            exact = []
            for cut in range(lo, hi):
                if two_phase_line(0, 1, cut, n, lrow, rrow, mask) == x:
                    exact.append(cut)
            if not exact:
                ok_all = False
                exact_sets.append(None)
            else:
                exact_sets.append((min(exact), max(exact)))
            if t < cap:
                lp = pbit((S_RAW * t) % P, -1)
                rp = pbit((1 + S_RAW * t) % P, n)
                x = line_step(x, lp, rp, RULE, n)
        if ok_all and all(exact_sets[s] is not None for s in range(3)):
            table = tuple(exact_sets[s][1] - 256 for s in range(3))
            i1_tables[r] = table
            for t in range(cap + 1):
                i1_checks += 1
                pred_upper = 256 + table[t % 3] - (t // 3)
                if not (exact_sets[t] is not None
                        and exact_sets[t][0] <= pred_upper <= exact_sets[t][1]):
                    i1_failures += 1

    i4_valid: List[int] = []
    i4_checks = 0
    i4_failures = 0
    i4_examples: Dict[str, Dict] = {}
    for r in range(P):
        c0 = 256 + r
        x = two_phase_line(0, 4, c0, n, phase_rows[0], phase_rows[4], mask)
        ok_all = True
        exact_ranges: List = []
        for t in range(cap + 1):
            lrow = phase_rows[(S_RAW * t) % P]
            rrow = phase_rows[(4 + S_RAW * t) % P]
            lo = max(1, c0 + t - 6)
            hi = min(n, c0 + t + 7)
            exact = []
            for cut in range(lo, hi):
                if two_phase_line(0, 4, cut, n, lrow, rrow, mask) == x:
                    exact.append(cut)
            if not exact:
                ok_all = False
                exact_ranges.append(None)
            else:
                exact_ranges.append((min(exact), max(exact)))
                if not (min(exact) <= c0 + t <= max(exact)):
                    ok_all = False
            if t < cap:
                lp = pbit((S_RAW * t) % P, -1)
                rp = pbit((4 + S_RAW * t) % P, n)
                x = line_step(x, lp, rp, RULE, n)
        if ok_all:
            i4_valid.append(r)
            for t in range(cap + 1):
                i4_checks += 1
                if not (exact_ranges[t][0] <= c0 + t <= exact_ranges[t][1]):
                    i4_failures += 1
            if r in (0, 4):
                i4_examples[str(r)] = {
                    "t0": list(exact_ranges[0]) if exact_ranges[0] else None,
                    "t1": list(exact_ranges[1]) if exact_ranges[1] else None,
                }

    return {
        "caps": {"seed_line_n": n, "cap": cap},
        "I1": {
            "delta": 1,
            "q": 3,
            "e": -1,
            "valid_residues": sorted(i1_tables.keys()),
            "V_upper_table": {str(r): list(i1_tables[r]) for r in sorted(i1_tables)},
            "checks": i1_checks,
            "failures": i1_failures,
            "formula": "u(c0,t)=8*floor(c0/8)+V[c0 mod 8][t mod 3]-floor(t/3)",
        },
        "I4": {
            "delta": 4,
            "q": 2,
            "e": 2,
            "valid_residues": sorted(i4_valid),
            "center_formula": "c(t)=c0+t (always an exact cut)",
            "checks": i4_checks,
            "failures": i4_failures,
            "ranges_examples": i4_examples,
        },
        "checks": i1_checks + i4_checks,
        "failures": i1_failures + i4_failures,
    }


_I1_V: Dict[int, Tuple[int, int, int]] = {}


def set_i1_table(table: Dict[str, Sequence[int]]) -> None:
    global _I1_V
    _I1_V = {int(k): tuple(int(x) for x in v) for k, v in table.items()}


def u_base_i1(c0: int, tau: int) -> int:
    k, r = divmod(c0, P)
    v = _I1_V[r]
    return 8 * k + v[tau % 3] - (tau // 3)


# ---------------------------------------------------------------------------
# Free worldlines of the five ring interfaces
# ---------------------------------------------------------------------------

def cut_i4(t: int, k4: int) -> int:
    return 40 + t - 3 * k4


def cut_i1(entry: Dict, t: int, k_i: int) -> int:
    c0 = entry["cut"]
    ph_l = entry["left_phase"]
    return ph_l + u_base_i1(c0 - ph_l, t - 4 * k_i)


def cuts_free(t: int, k4: int, ks: Dict[str, int]) -> Dict[str, int]:
    cuts = {"I4": cut_i4(t, k4)}
    for entry in INITIAL_INTERFACES:
        i = entry["id"]
        if i == "I4":
            continue
        cuts[i] = cut_i1(entry, t, ks.get(i, 0))
    return cuts


def free_row(t: int, k4: int, ks: Dict[str, int]) -> int:
    """Piecewise-phase row from free worldlines (no collision window)."""
    cuts = cuts_free(t, k4, ks)
    charges = {e["id"]: e["charge"] for e in INITIAL_INTERFACES}
    items = sorted((cuts[id_], 0 if id_ == "I4" else 1, id_) for id_ in cuts)
    q = len(items)
    idx = next(j for j, (_, _, id_) in enumerate(items) if id_ == "I4")
    baseph = (S_RAW * t + k4) % P
    phases = {idx: baseph}
    cur = baseph
    for step in range(1, q):
        j = (idx + step) % q
        cur = (cur + charges[items[j][2]]) % P
        phases[j] = cur
    return row_from_pairs([(items[j][0], phases[j]) for j in range(q)])


# ---------------------------------------------------------------------------
# Certified local pair-collision lookup trace (exact line simulation)
# ---------------------------------------------------------------------------

def pair_trace_for_rstar(rstar: int, window_steps: int = WINDOW_STEPS,
                         patch_radius: int = PAIR_PATCH_RADIUS,
                         line_n: int = PAIR_LINE_N) -> List[List[int]]:
    """Canonical merged-jump-5 line collision trace around cut x0 (rstar mod p)."""
    x0 = 64 + ((rstar - 64) % P)
    mask = (1 << line_n) - 1
    left0 = line_phase_row(0, line_n)
    right0 = line_phase_row(5, line_n)
    x = two_phase_line(0, 5, x0, line_n, left0, right0, mask)
    trace = []
    for d in range(window_steps):
        trace.append([(x >> (x0 + u)) & 1 for u in range(-patch_radius, patch_radius + 1)])
        if d < window_steps - 1:
            lp = pbit((S_RAW * d) % P, -1)
            rp = pbit((5 + S_RAW * d) % P, line_n)
            x = line_step(x, lp, rp, RULE, line_n)
    return trace


def build_pair_lookup() -> Dict:
    """Certify the single pair-collision lookup entry I4+I1 -> I1+I4."""
    trace = pair_trace_for_rstar(4)
    line_n = PAIR_LINE_N
    mask = (1 << line_n) - 1
    x0 = 68
    x = two_phase_line(0, 5, x0, line_n,
                       line_phase_row(0, line_n), line_phase_row(5, line_n), mask)
    rows = [x]
    for d in range(WINDOW_STEPS + 3):
        lp = pbit((S_RAW * d) % P, -1)
        rp = pbit((5 + S_RAW * d) % P, line_n)
        x = line_step(x, lp, rp, RULE, line_n)
        rows.append(x)
    settle_checks = 0
    settle_failures = 0
    for d in range(WINDOW_STEPS, WINDOW_STEPS + 3):
        found = None
        for p1 in range(x0 - 10, x0 + 15):
            for p4 in range(p1, x0 + 25):
                m1 = (1 << p1) - 1 if p1 > 0 else 0
                m4 = (1 << p4) - 1 if p4 > 0 else 0
                row1 = line_phase_row((S_RAW * d) % P, line_n)
                row2 = line_phase_row((1 + S_RAW * d) % P, line_n)
                row3 = line_phase_row((5 + S_RAW * d) % P, line_n)
                cand = (row1 & m1) | (row2 & (m4 & ~m1)) | (row3 & (~m4 & mask))
                if cand == rows[d]:
                    found = (p1, p4)
                    break
            if found:
                break
        settle_checks += 1
        if not found:
            settle_failures += 1
    return {
        "entry_id": "I4+I1->I4+I1@rstar4",
        "incoming_species": ["I4", "I1"],
        "outgoing_species": ["I1", "I4"],
        "kind": "elastic_passthrough",
        "charge_conservation": {"incoming_sum": 5, "outgoing_sum": 5, "mod_p": 5},
        "window_steps": WINDOW_STEPS,
        "settle_time_offset": WINDOW_STEPS - 1,
        "free_resumes_offset": WINDOW_STEPS,
        "rstar": 4,
        "patch_radius": PAIR_PATCH_RADIUS,
        "line_n": line_n,
        "line_cut": x0,
        "scattering": {
            "I4_position_shift_per_collision": -3,
            "I1_time_offset_per_collision": -4,
            "I1_displacement_per_collision": "4/3",
        },
        "trace_relative_bits": ["".join(str(b) for b in row) for row in trace],
        "outgoing_free_interface_checks": settle_checks,
        "outgoing_free_interface_failures": settle_failures,
    }


def traces_from_pair_lookup(pair: Dict) -> Dict[int, List[int]]:
    return {
        d: [int(ch) for ch in pair["trace_relative_bits"][d]]
        for d in range(pair["window_steps"])
    }


# ---------------------------------------------------------------------------
# Event-driven simulator (base block + recurrence + arbitrary horizon)
# ---------------------------------------------------------------------------

def solve_events(t_limit: int = BASE_PERIOD) -> List[Dict]:
    """Recompute collision events from free worldlines and completed counters."""
    events: List[Dict] = []
    k4 = 0
    ks = {i: 0 for i in EVENT_ORDER}
    t_search = 0
    idx = 0
    while True:
        ci = EVENT_ORDER[idx % len(EVENT_ORDER)]
        entry = next(e for e in INITIAL_INTERFACES if e["id"] == ci)
        found = None
        for t in range(t_search, t_search + 800):
            x4 = cut_i4(t, k4) % N_RING
            x1 = cut_i1(entry, t, ks[ci]) % N_RING
            if x4 == x1:
                found = (t, x4)
                break
        if found is None:
            raise RuntimeError("event solver did not find crossing")
        t_on, x_star = found
        if t_on >= t_limit:
            break
        events.append({
            "event": idx + 1,
            "t_onset": t_on,
            "x_star": x_star % N_RING,
            "i1_id": ci,
            "t_settle": t_on + WINDOW_STEPS - 1,
            "free_at": t_on + WINDOW_STEPS,
        })
        k4 += 1
        ks[ci] += 1
        t_search = t_on + WINDOW_STEPS
        idx += 1
        if idx >= 12:
            break
    return events


def _ks_before(k4: int) -> Dict[str, int]:
    return {i: (1 if (int(i) <= k4) else 0) for i in EVENT_ORDER}


def predict_base_row(t: int, events: Sequence[Dict], traces: Dict[int, List[int]],
                     pair_patch_radius: int = PAIR_PATCH_RADIUS) -> int:
    """Event-driven row prediction for 0 <= t < BASE_PERIOD (unperturbed cycle)."""
    if not (0 <= t < BASE_PERIOD):
        raise ValueError("base prediction requires 0 <= t < BASE_PERIOD")
    completed = sum(1 for e in events if t >= e["free_at"])
    ks = {i: (1 if (int(i) <= completed) else 0) for i in EVENT_ORDER}
    win = None
    for e in events:
        if e["t_onset"] <= t <= e["t_settle"]:
            win = e
            break
    if win is None:
        return free_row(t, completed, ks)
    ci = int(win["i1_id"])
    k4_before = ci - 1
    ks_before = _ks_before(k4_before)
    cuts = cuts_free(t, k4_before, ks_before)
    charges = {e["id"]: e["charge"] for e in INITIAL_INTERFACES}
    walls = [(cuts[id_], charges[id_]) for id_ in cuts
             if id_ not in ("I4", win["i1_id"])]
    walls.append((win["x_star"], 5))
    pred = build_from_walls(walls, (4 + S_RAW * t) % P)
    d = t - win["t_onset"]
    trace = traces[d]
    for idx, b in enumerate(trace):
        off = idx - pair_patch_radius
        pos = (win["x_star"] + off) % N_RING
        if b:
            pred |= 1 << pos
        else:
            pred &= ~(1 << pos)
    return pred


def predict_row(t: int, events: Sequence[Dict], traces: Dict[int, List[int]]) -> int:
    """Event-driven prediction at any t >= 0 using the proven recurrence."""
    if t < 0:
        raise ValueError("t must be non-negative")
    blocks, r = divmod(t, BASE_PERIOD)
    base = predict_base_row(r, events, traces)
    return shift_row(base, (BASE_SHIFT * blocks) % N_RING)


def event_schedule_upto(t_horizon: int) -> List[Dict]:
    """All collision events with onset in [0, t_horizon) via recurrence."""
    out: List[Dict] = []
    blocks = t_horizon // BASE_PERIOD + 1
    for b in range(blocks):
        shift = (BASE_SHIFT * b) % N_RING
        for e in EVENTS_BASE:
            ton = e["t_onset"] + BASE_PERIOD * b
            if ton >= t_horizon:
                continue
            out.append({
                "event_index": len(out) + 1,
                "block": b,
                "event_in_block": e["event"],
                "t_onset": ton,
                "x_star": (e["x_star"] + shift) % N_RING,
                "i1_id": e["i1_id"],
                "t_settle": ton + WINDOW_STEPS - 1,
                "free_at": ton + WINDOW_STEPS,
            })
    return out


# ---------------------------------------------------------------------------
# Direct CA verification helpers (unperturbed)
# ---------------------------------------------------------------------------

def direct_initial_row() -> int:
    return row_from_pairs(INITIAL_PAIRS)


def direct_rows(T: int) -> List[int]:
    rows = [direct_initial_row()]
    x = rows[0]
    for _ in range(T):
        x = ring_step(x)
        rows.append(x)
    return rows


def verify_unperturbed_base_block(events: Sequence[Dict], traces: Dict[int, List[int]]) -> Dict:
    rows = direct_rows(BASE_PERIOD - 1)
    mismatches = 0
    first = None
    for t, row in enumerate(rows):
        if predict_base_row(t, events, traces) != row:
            mismatches += 1
            if first is None:
                first = t
    return {
        "rows_checked": len(rows),
        "mismatches": mismatches,
        "first_mismatch": first,
        "exact": mismatches == 0,
        "initial_row_sha256": sha256_text(int_to_word(rows[0], N_RING)),
        "direct_series_sha256": sha256_rows(rows, N_RING, "sustained_unperturbed_base"),
        "predicted_series_sha256": sha256_rows(
            [predict_base_row(t, events, traces) for t in range(len(rows))],
            N_RING, "sustained_unperturbed_base",
        ),
    }


def build_cycle_state_map(base_rows: Sequence[int]) -> Dict[int, Tuple[int, int]]:
    """Map every shifted cycle row to (u, s) where row = shift_s(base_rows[u])."""
    state_map: Dict[int, Tuple[int, int]] = {}
    for u in range(len(base_rows)):
        for s in range(N_RING):
            row = shift_row(base_rows[u], s, N_RING)
            if row in state_map:
                raise ValueError("duplicate shifted cycle state")
            state_map[row] = (u, s)
    return state_map


# ---------------------------------------------------------------------------
# Certified perturbation transient lookup and repeated protocol
# ---------------------------------------------------------------------------

def apply_patch_offsets(row: int, cell: int, offsets: Sequence[int]) -> int:
    for off in offsets:
        row ^= 1 << ((cell + off) % N_RING)
    return row


def certify_perturbation_modules(modules: Sequence[Dict],
                                 base_rows: Sequence[int],
                                 state_map: Dict[int, Tuple[int, int]]) -> List[Dict]:
    """Certify each declared transient module against direct base-block rows."""
    out: List[Dict] = []
    for mod in modules:
        p = int(mod["phase"])
        c = int(mod["cell"])
        delta = int(mod["delay"])
        row = base_rows[p] ^ (1 << c)
        transient = []
        for d in range(delta):
            base_d = base_rows[p + d]
            diff = row ^ base_d
            rel_offsets = []
            outside_patch = 0
            for i in range(N_RING):
                if (diff >> i) & 1:
                    off = i - c
                    if off > N_RING // 2:
                        off -= N_RING
                    if off < -N_RING // 2:
                        off += N_RING
                    if abs(off) > PERTURB_PATCH_RADIUS:
                        outside_patch += 1
                    else:
                        rel_offsets.append(off)
            transient.append({
                "d": d,
                "diff_cell_count": int(diff.bit_count()),
                "patch_offsets": sorted(rel_offsets),
                "outside_patch_bits": outside_patch,
                "in_class": row in state_map,
                "row_sha256": sha256_text(int_to_word(row, N_RING)),
            })
            if d < delta - 1:
                row = ring_step(row)
        row = ring_step(row)  # recovery row at phase p + delta
        recovery_row = base_rows[p + delta]
        out.append({
            "id": mod["id"],
            "phase": p,
            "cell": c,
            "delay": delta,
            "patch_radius": PERTURB_PATCH_RADIUS,
            "transient": transient,
            "transient_rows_all_outside_class": all(not t["in_class"] for t in transient),
            "transient_patch_failures": sum(t["outside_patch_bits"] for t in transient),
            "recovery_phase": p + delta,
            "recovery_row_sha256": sha256_text(int_to_word(row, N_RING)),
            "baseline_recovery_row_sha256": sha256_text(int_to_word(recovery_row, N_RING)),
            "recovery_equals_baseline": row == recovery_row,
            "recovery_in_class": row in state_map,
            "minimal_exact_delay": all(not t["in_class"] for t in transient),
        })
    return out


def perturbation_lookup(modules: Sequence[Dict],
                         certified: Sequence[Dict]) -> Dict[int, Dict]:
    """Build phase-keyed transient masks from certified modules."""
    lookup: Dict[int, Dict] = {}
    for mod, cert in zip(modules, certified):
        p = int(mod["phase"])
        cell = int(mod["cell"])
        delta = int(mod["delay"])
        masks = []
        for d in range(delta):
            masks.append(list(cert["transient"][d]["patch_offsets"]))
        lookup[p] = {
            "id": mod["id"],
            "phase": p,
            "cell": cell,
            "delay": delta,
            "masks": masks,
        }
    return lookup


def transient_phase_map(lookup: Dict[int, Dict]) -> Dict[int, Tuple[Dict, int]]:
    """Map block phase r to (module, d) for r in a perturbation transient."""
    out: Dict[int, Tuple[Dict, int]] = {}
    for p, entry in lookup.items():
        for d in range(entry["delay"]):
            r = p + d
            if r in out:
                raise ValueError("overlapping perturbation transients")
            if r >= BASE_PERIOD:
                raise ValueError("perturbation transient crosses block boundary")
            out[r] = (entry, d)
    return out


def predict_perturbed_base_row(r: int, events: Sequence[Dict],
                               traces: Dict[int, List[int]],
                               lookup: Dict[int, Dict]) -> int:
    """Base-block perturbed row prediction: unperturbed prediction + mask lookup."""
    row = predict_base_row(r, events, traces)
    for p, entry in lookup.items():
        if p <= r < p + entry["delay"]:
            offsets = entry["masks"][r - p]
            row = apply_patch_offsets(row, entry["cell"], offsets)
    return row


def precompute_perturbed_base_rows(events: Sequence[Dict],
                                   traces: Dict[int, List[int]],
                                   lookup: Dict[int, Dict]) -> List[int]:
    return [predict_perturbed_base_row(r, events, traces, lookup)
            for r in range(BASE_PERIOD)]


def predict_perturbed_row(t: int, effective_base_rows: Sequence[int]) -> int:
    """Perturbed-protocol prediction at any t >= 0 using recurrence; no stepping."""
    blocks, r = divmod(t, BASE_PERIOD)
    return shift_row(effective_base_rows[r], (BASE_SHIFT * blocks) % N_RING)


def protocol_events_upto(T: int) -> List[Dict]:
    """Schedule all declared perturbation events with absolute time <= T."""
    out: List[Dict] = []
    max_block = T // BASE_PERIOD
    for b in range(max_block + 1):
        block_shift = (BASE_SHIFT * b) % N_RING
        for mod in BLOCK_PERTURBATIONS:
            t = BASE_PERIOD * b + int(mod["phase"])
            if t > T:
                continue
            out.append({
                "event_index": len(out) + 1,
                "t": t,
                "block": b,
                "module": mod["id"],
                "phase": mod["phase"],
                "cell": (int(mod["cell"]) + block_shift) % N_RING,
                "delay": mod["delay"],
            })
    return out


def direct_perturbed_rows(T: int, schedule: Sequence[Dict],
                          initial_row: int) -> List[int]:
    """Direct microscopic ring evolution with declared perturbation schedule."""
    events_by_time: Dict[int, List[int]] = {}
    for e in schedule:
        events_by_time.setdefault(int(e["t"]), []).append(int(e["cell"]))
    x = initial_row
    for cell in events_by_time.get(0, []):
        x ^= 1 << cell
    rows = [x]
    for t in range(1, T + 1):
        x = ring_step(x)
        for cell in events_by_time.get(t, []):
            x ^= 1 << cell
        rows.append(x)
    return rows


def event_transient_interval(e: Dict) -> Tuple[int, int]:
    """Inclusive [t_start, t_end] block phase interval where row is damaged."""
    return int(e["phase"]), int(e["phase"]) + int(e["delay"]) - 1


def active_transient_at(t: int, schedule: Sequence[Dict]) -> List[Dict]:
    t_block, r = divmod(t, BASE_PERIOD)
    out = []
    for e in schedule:
        if int(e["block"]) == t_block:
            p0, p1 = event_transient_interval(e)
            if p0 <= r <= p1:
                out.append(e)
    return out


# ---------------------------------------------------------------------------
# Perturbation / damage scans (bounded caps)
# ---------------------------------------------------------------------------

def scan_phase0_single_cell(base_rows: Sequence[int],
                            state_map: Dict[int, Tuple[int, int]],
                            horizon: int = PHASE0_SCAN_HORIZON) -> Dict:
    """All 320 single-cell flips at t=0, direct horizon ``horizon``."""
    x0 = base_rows[0]
    restorations = []
    non_restored = 0
    for c in range(N_RING):
        y = x0 ^ (1 << c)
        if y in state_map:
            restorations.append({
                "cell": c, "t_restore": 0, "kind": "initial_gauge",
                "baseline_cycle_time": state_map[y][0],
                "spatial_shift": state_map[y][1],
            })
            continue
        found = None
        for t in range(1, horizon + 1):
            y = ring_step(y)
            if y in state_map:
                uu, ss = state_map[y]
                blk, r = divmod(t, BASE_PERIOD)
                baseline = shift_row(base_rows[r], (BASE_SHIFT * blk) % N_RING, N_RING)
                exact = y == baseline
                raw_offset = (uu - t) % BASE_PERIOD
                signed_offset = raw_offset if raw_offset <= BASE_PERIOD // 2 else raw_offset - BASE_PERIOD
                found = {
                    "cell": c,
                    "t_restore": t,
                    "kind": "exact_same_time" if exact else "gauge",
                    "baseline_cycle_time": uu,
                    "spatial_shift": ss,
                    "time_offset": signed_offset,
                    "time_offset_mod_period": raw_offset,
                    "exact_same_time": exact,
                }
                break
        if found is None:
            non_restored += 1
        else:
            restorations.append(found)
    exact_count = sum(1 for x in restorations if x.get("exact_same_time"))
    gauge_count = sum(1 for x in restorations if x.get("kind") == "gauge")
    initial_gauge = sum(1 for x in restorations if x.get("kind") == "initial_gauge")
    dynamic = exact_count + gauge_count
    i1_wall_cuts = [96, 152, 208, 248]
    i1_adjacent = [
        x for x in restorations
        if any(min((x["cell"] - cut) % N_RING, (cut - x["cell"]) % N_RING) <= 3
               for cut in i1_wall_cuts)
    ]
    return {
        "horizon": horizon,
        "cells_scanned": N_RING,
        "restored_count": len(restorations),
        "dynamic_restored_count": dynamic,
        "exact_dynamic_restoration_count": exact_count,
        "gauge_dynamic_restoration_count": gauge_count,
        "initial_gauge_count": initial_gauge,
        "non_restored_count": non_restored,
        "restored_cells": sorted(x["cell"] for x in restorations),
        "restorations": sorted(restorations, key=lambda x: (x["cell"], x["t_restore"])),
        "i1_wall_cuts": i1_wall_cuts,
        "i1_wall_adjacent_restorations": len(i1_adjacent),
    }


def scan_phase_cell(base_rows: Sequence[int],
                    state_map: Dict[int, Tuple[int, int]],
                    delta_cap: int = SCAN_DELTA_CAP) -> Dict:
    """Exhaustive 250 x 320 single-cell perturbation scan with delay cap."""
    import collections

    counts = {"initial_gauge": 0, "exact_same_time": 0, "gauge": 0,
              "no_reentry_within_cap": 0}
    delay_hist: Dict[int, int] = collections.Counter()
    exact_phases = set()
    missing_exact = []
    digest = hashlib.sha256()
    per_phase_exact: Dict[int, int] = {}
    for u in range(BASE_PERIOD):
        x0 = base_rows[u]
        ce = 0
        for c in range(N_RING):
            y = x0 ^ (1 << c)
            if y in state_map:
                counts["initial_gauge"] += 1
                digest.update(f"{u},{c}:ig,0\n".encode("ascii"))
                continue
            outcome = None
            for d in range(1, delta_cap + 1):
                y = ring_step(y)
                if y in state_map:
                    t_abs = u + d
                    blk, r = divmod(t_abs, BASE_PERIOD)
                    baseline = shift_row(base_rows[r], (BASE_SHIFT * blk) % N_RING, N_RING)
                    if y == baseline:
                        outcome = "exact"
                        counts["exact_same_time"] += 1
                        ce += 1
                        delay_hist[d] += 1
                        digest.update(f"{u},{c}:exact,{d}\n".encode("ascii"))
                    else:
                        outcome = "gauge"
                        counts["gauge"] += 1
                        digest.update(f"{u},{c}:gauge,{d}\n".encode("ascii"))
                    break
            if outcome is None:
                counts["no_reentry_within_cap"] += 1
                digest.update(f"{u},{c}:none,{delta_cap}\n".encode("ascii"))
        per_phase_exact[u] = ce
        if ce:
            exact_phases.add(u)
        else:
            missing_exact.append(u)
    return {
        "delta_cap": delta_cap,
        "phases": BASE_PERIOD,
        "cells_per_phase": N_RING,
        "total_single_cell_perturbations": BASE_PERIOD * N_RING,
        "counts": counts,
        "count_sum": sum(counts.values()),
        "exact_delay_histogram": {str(k): delay_hist[k] for k in sorted(delay_hist)},
        "phases_with_exact_same_time": len(exact_phases),
        "missing_exact_phases": missing_exact,
        "max_exact_delay": max(delay_hist.keys()) if delay_hist else None,
        "outcome_digest_sha256": digest.hexdigest(),
    }


def scan_regions(base_rows: Sequence[int],
                 state_map: Dict[int, Tuple[int, int]],
                 horizon: int = REGION_SCAN_HORIZON) -> Dict:
    """Declared 18-case region-flip scan (starts x lengths)."""
    entries = []
    for st in REGION_STARTS:
        for ln in REGION_LENGTHS:
            y = base_rows[0]
            for i in range(st, st + ln):
                y ^= 1 << (i % N_RING)
            if y in state_map:
                entries.append({
                    "start": st, "length": ln, "t_restore": 0,
                    "kind": "initial_gauge",
                    "baseline_cycle_time": state_map[y][0],
                    "spatial_shift": state_map[y][1],
                })
                continue
            found = None
            for t in range(1, horizon + 1):
                y = ring_step(y)
                if y in state_map:
                    uu, ss = state_map[y]
                    blk, r = divmod(t, BASE_PERIOD)
                    baseline = shift_row(base_rows[r], (BASE_SHIFT * blk) % N_RING, N_RING)
                    exact = y == baseline
                    raw_offset = (uu - t) % BASE_PERIOD
                    signed_offset = raw_offset if raw_offset <= BASE_PERIOD // 2 else raw_offset - BASE_PERIOD
                    found = {
                        "start": st, "length": ln, "t_restore": t,
                        "kind": "exact_same_time" if exact else "gauge",
                        "baseline_cycle_time": uu,
                        "spatial_shift": ss,
                        "time_offset": signed_offset,
                        "time_offset_mod_period": raw_offset,
                        "exact_same_time": exact,
                    }
                    break
            if found is None:
                entries.append({"start": st, "length": ln, "t_restore": None,
                                "kind": "no_reentry_within_cap"})
            else:
                entries.append(found)
    exact_count = sum(1 for x in entries if x.get("exact_same_time"))
    gauge_count = sum(1 for x in entries if x.get("kind") == "gauge")
    initial_gauge = sum(1 for x in entries if x.get("kind") == "initial_gauge")
    restored = exact_count + gauge_count + initial_gauge
    return {
        "horizon": horizon,
        "starts": list(REGION_STARTS),
        "lengths": list(REGION_LENGTHS),
        "regions_scanned": len(REGION_STARTS) * len(REGION_LENGTHS),
        "restored_count": restored,
        "dynamic_restored_count": exact_count + gauge_count,
        "exact_dynamic_restoration_count": exact_count,
        "gauge_dynamic_restoration_count": gauge_count,
        "initial_gauge_count": initial_gauge,
        "non_restored_count": len(entries) - restored,
        "restorations": sorted(
            [x for x in entries if x.get("t_restore") is not None],
            key=lambda x: (x["start"], x["length"]),
        ),
        "entries": entries,
    }


# ---------------------------------------------------------------------------
# Provenance helpers
# ---------------------------------------------------------------------------

def load_prior_provenance() -> Dict[str, Dict]:
    out: Dict[str, Dict] = {}
    for rel in PRIOR_ARTIFACTS:
        path = ROOT / rel
        if not path.exists():
            out[rel] = {"exists": False}
            continue
        raw = path.read_bytes()
        parsed = json.loads(raw.decode("utf-8"))
        keys = sorted(parsed.keys()) if isinstance(parsed, dict) else []
        out[rel] = {
            "exists": True,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "top_level_keys": keys,
        }
    return out


# ---------------------------------------------------------------------------
# Main driver
# ---------------------------------------------------------------------------

def build_results() -> Dict:
    checks = Checks()

    # ------------------------------------------------------------------
    # 0. Provenance of prior committed artifacts (read-only data)
    # ------------------------------------------------------------------
    provenance = load_prior_provenance()
    for rel, meta in provenance.items():
        checks.add(f"provenance_exists:{rel}", meta.get("exists") is True,
                   meta.get("sha256") if meta.get("exists") else None)

    prior_round12 = json.loads(
        (ROOT / "experiments/round12_cycle/data/results.json").read_text(encoding="utf-8")
    )
    prior_competitive = json.loads(
        (ROOT / "experiments/round14_competitive_org/data/results.json").read_text(encoding="utf-8")
    )

    # ------------------------------------------------------------------
    # 1. Unperturbed cycle: kinematics, pair lookup, events, cycle class
    # ------------------------------------------------------------------
    kin = derive_free_kinematics(KIN_CAP)
    set_i1_table(kin["I1"]["V_upper_table"])
    pair = build_pair_lookup()
    traces = traces_from_pair_lookup(pair)
    events = solve_events(BASE_PERIOD)
    events_plus = solve_events(BASE_PERIOD + 100)
    next_event = next(e for e in events_plus if e["t_onset"] >= BASE_PERIOD)

    checks.add("kinematics_failures_zero", kin["failures"] == 0, kin["failures"])
    checks.add("kinematics_checks_2353", kin["checks"] == 2353, kin["checks"])
    checks.add("kinematics_i1_valid_residues",
               kin["I1"]["valid_residues"] == [0, 1, 2, 3, 5, 6, 7],
               kin["I1"]["valid_residues"])
    checks.add("kinematics_i4_valid_residues",
               kin["I4"]["valid_residues"] == [0, 1, 3, 4, 5, 7],
               kin["I4"]["valid_residues"])
    checks.add("pair_outgoing_failures_zero",
               pair["outgoing_free_interface_failures"] == 0,
               pair["outgoing_free_interface_failures"])
    checks.add("pair_outgoing_checks_3",
               pair["outgoing_free_interface_checks"] == 3,
               pair["outgoing_free_interface_checks"])
    checks.add("events_match_declared_base", events == EVENTS_BASE, events)
    checks.add("next_block_first_event",
               next_event["t_onset"] == 292 and next_event["x_star"] == 0,
               {"t_onset": next_event["t_onset"], "x_star": next_event["x_star"]})

    # Independent reproduction of committed Round-12 values.
    checks.add("prior_round12_initial_row_sha_match",
               sha256_text(int_to_word(direct_initial_row(), N_RING))
               == prior_round12["initial_configuration"]["initial_row_sha256"])
    checks.add("prior_round12_events_match",
               events == prior_round12["event_schedule_base"],
               prior_round12["event_schedule_base"])
    checks.add("prior_round12_pair_trace_match",
               pair["trace_relative_bits"]
               == prior_round12["pair_collision_lookup"]["trace_relative_bits"])
    checks.add("prior_round12_pair_scattering_match",
               pair["scattering"]
               == prior_round12["pair_collision_lookup"]["scattering"])
    checks.add("prior_round12_kinematics_i1_table_match",
               kin["I1"]["V_upper_table"]
               == prior_round12["free_kinematics"]["I1"]["V_upper_table"])
    checks.add("prior_round12_kinematics_checks_match",
               kin["checks"] == prior_round12["free_kinematics"]["checks"]
               and kin["failures"] == prior_round12["free_kinematics"]["failures"])

    unperturbed_base_block = verify_unperturbed_base_block(events, traces)
    checks.add("unperturbed_base_block_exact",
               unperturbed_base_block["exact"]
               and unperturbed_base_block["mismatches"] == 0
               and unperturbed_base_block["rows_checked"] == 250,
               unperturbed_base_block["mismatches"])
    checks.add("unperturbed_base_series_hashes_equal",
               unperturbed_base_block["direct_series_sha256"]
               == unperturbed_base_block["predicted_series_sha256"])

    base_rows = direct_rows(250)[:BASE_PERIOD]
    direct_250 = direct_rows(250)
    x0_sha = sha256_text(int_to_word(base_rows[0], N_RING))
    x250_sha = sha256_text(int_to_word(direct_250[BASE_PERIOD], N_RING))
    shifted_x0_sha = sha256_text(
        int_to_word(shift_row(base_rows[0], BASE_SHIFT, N_RING), N_RING)
    )
    checks.add("unperturbed_x0_sha_matches_prior",
               x0_sha == prior_round12["recurrence_certificate"]["initial_row_sha256"],
               x0_sha)
    checks.add("unperturbed_x250_sha_matches_prior",
               x250_sha == prior_round12["recurrence_certificate"]["shifted_x0_sha256"],
               x250_sha)
    checks.add("unperturbed_x250_equals_shift238_x0",
               direct_250[BASE_PERIOD] == shift_row(base_rows[0], BASE_SHIFT, N_RING)
               and x250_sha == shifted_x0_sha)

    state_map = build_cycle_state_map(base_rows)
    checks.add("organization_class_size_80000", len(state_map) == 80000, len(state_map))
    canonical_classes = {canonical_rotation_min(row, N_RING) for row in base_rows}
    checks.add("organization_class_250_canonical_classes",
               len(canonical_classes) == 250, len(canonical_classes))

    # Unperturbed prefix verification and recurrence.
    unperturbed_effective_base = [predict_base_row(r, events, traces)
                                  for r in range(BASE_PERIOD)]
    unperturbed_prefix_rows = direct_rows(T_VERIFY)
    up_mismatch = 0
    up_first = None
    for t, row in enumerate(unperturbed_prefix_rows):
        pred = shift_row(unperturbed_effective_base[t % BASE_PERIOD],
                         (BASE_SHIFT * (t // BASE_PERIOD)) % N_RING, N_RING)
        if pred != row:
            up_mismatch += 1
            if up_first is None:
                up_first = t
    unperturbed_prefix = {
        "t_verify": T_VERIFY,
        "rows_checked": len(unperturbed_prefix_rows),
        "mismatches": up_mismatch,
        "first_mismatch": up_first,
        "exact": up_mismatch == 0,
        "direct_series_sha256": sha256_rows(
            unperturbed_prefix_rows, N_RING, f"sustained_unperturbed_prefix_t{T_VERIFY}"
        ),
        "predicted_series_sha256": sha256_rows(
            [shift_row(unperturbed_effective_base[t % BASE_PERIOD],
                       (BASE_SHIFT * (t // BASE_PERIOD)) % N_RING, N_RING)
             for t in range(len(unperturbed_prefix_rows))],
            N_RING, f"sustained_unperturbed_prefix_t{T_VERIFY}"
        ),
    }
    checks.add("unperturbed_prefix_exact",
               unperturbed_prefix["exact"]
               and unperturbed_prefix["rows_checked"] == 2501,
               unperturbed_prefix["mismatches"])
    checks.add("unperturbed_prefix_series_hashes_equal",
               unperturbed_prefix["direct_series_sha256"]
               == unperturbed_prefix["predicted_series_sha256"])

    unperturbed_rec_checks = 0
    unperturbed_rec_failures = 0
    unperturbed_rec_first = None
    for t in range(0, T_VERIFY - BASE_PERIOD + 1):
        unperturbed_rec_checks += 1
        if unperturbed_prefix_rows[t + BASE_PERIOD] != shift_row(
                unperturbed_prefix_rows[t], BASE_SHIFT, N_RING):
            unperturbed_rec_failures += 1
            if unperturbed_rec_first is None:
                unperturbed_rec_first = t
    unperturbed_recurrence = {
        "period": BASE_PERIOD,
        "shift": BASE_SHIFT,
        "shift_signed": -82,
        "ring_n": N_RING,
        "checks": unperturbed_rec_checks,
        "failures": unperturbed_rec_failures,
        "first_failure": unperturbed_rec_first,
        "initial_row_sha256": x0_sha,
        "x250_row_sha256": x250_sha,
        "shifted_x0_sha256": shifted_x0_sha,
        "x0_equals_shift_check": direct_250[BASE_PERIOD]
        == shift_row(base_rows[0], BASE_SHIFT, N_RING),
        "statement": "X_{t+250} = shift_238(X_t) for all t>=0: direct check over "
                     "t=0..T_verify-250 plus radius-one CA shift-commutation induction",
    }
    checks.add("unperturbed_recurrence_zero_failures",
               unperturbed_rec_checks == 2251 and unperturbed_rec_failures == 0,
               unperturbed_rec_failures)

    # Unperturbed horizon spots (direct evolution used only for verification).
    unperturbed_horizon_rows = direct_rows(T_HORIZON)
    unperturbed_spots = []
    for tt in UNPERTURBED_SPOT_TIMES:
        pred = shift_row(unperturbed_effective_base[tt % BASE_PERIOD],
                         (BASE_SHIFT * (tt // BASE_PERIOD)) % N_RING, N_RING)
        row = unperturbed_horizon_rows[tt]
        unperturbed_spots.append({
            "t": tt,
            "match": pred == row,
            "row_sha256": sha256_text(int_to_word(row, N_RING)),
            "pred_sha256": sha256_text(int_to_word(pred, N_RING)),
            "matches_prior_round12_spot_sha256": sha256_text(int_to_word(row, N_RING))
            == next(s["row_sha256"] for s in prior_round12["direct_verification"]["spots"]["spot_checks"]
                    if s["t"] == tt),
        })
    checks.add("unperturbed_horizon_spots_exact",
               all(s["match"] for s in unperturbed_spots)
               and len(unperturbed_spots) == 4,
               sum(0 if s["match"] else 1 for s in unperturbed_spots))
    checks.add("unperturbed_horizon_spots_match_prior_round12_hashes",
               all(s["matches_prior_round12_spot_sha256"] for s in unperturbed_spots))

    # ------------------------------------------------------------------
    # 2. Certified perturbation transient lookup
    # ------------------------------------------------------------------
    certified_modules = certify_perturbation_modules(
        BLOCK_PERTURBATIONS, base_rows, state_map
    )
    lookup = perturbation_lookup(BLOCK_PERTURBATIONS, certified_modules)
    phase_map = transient_phase_map(lookup)

    checks.add("perturbation_module_count", len(certified_modules) == 4,
               len(certified_modules))
    for cert in certified_modules:
        checks.add(f"module_{cert['id']}_transient_outside_class",
                   cert["transient_rows_all_outside_class"] is True)
        checks.add(f"module_{cert['id']}_patch_radius_ok",
                   cert["transient_patch_failures"] == 0,
                   cert["transient_patch_failures"])
        checks.add(f"module_{cert['id']}_recovery_exact_baseline",
                   cert["recovery_equals_baseline"] is True
                   and cert["recovery_in_class"] is True
                   and cert["minimal_exact_delay"] is True)
    checks.add("perturbation_max_delay_3",
               max(m["delay"] for m in BLOCK_PERTURBATIONS) == 3,
               max(m["delay"] for m in BLOCK_PERTURBATIONS))
    checks.add("perturbation_patch_radius_1",
               all(t["outside_patch_bits"] == 0
                   for c in certified_modules for t in c["transient"]),
               PERTURB_PATCH_RADIUS)

    # Disjointness from collision windows and inter-perturbation gaps.
    transient_phases = sorted(phase_map.keys())
    collision_phases = set()
    for e in EVENTS_BASE:
        for t in range(e["t_onset"], e["t_settle"] + 1):
            collision_phases.add(t)
    overlap = sorted(set(transient_phases) & collision_phases)
    event_phases = sorted(int(m["phase"]) for m in BLOCK_PERTURBATIONS)
    gaps = [event_phases[i + 1] - event_phases[i]
            for i in range(len(event_phases) - 1)]
    gaps.append(BASE_PERIOD - event_phases[-1] + event_phases[0])
    checks.add("perturbation_transient_disjoint_from_collision_windows",
               len(overlap) == 0, overlap)
    checks.add("perturbation_min_gap_exceeds_max_delay",
               min(gaps) > max(m["delay"] for m in BLOCK_PERTURBATIONS),
               {"min_gap": min(gaps), "max_delay": max(m["delay"] for m in BLOCK_PERTURBATIONS)})

    # Recovery component witnesses (walls restored exactly at recovery phases).
    recovery_witnesses = []
    for mod, cert in zip(BLOCK_PERTURBATIONS, certified_modules):
        p = int(mod["phase"])
        completed_before = sum(1 for e in EVENTS_BASE if p >= e["free_at"])
        ks_before = {i: (1 if int(i) <= completed_before else 0) for i in EVENT_ORDER}
        cuts = cuts_free(p, completed_before, ks_before)
        i4_cut = cuts["I4"]
        cell = int(mod["cell"])
        off = cell - i4_cut
        if off > N_RING // 2:
            off -= N_RING
        if off < -N_RING // 2:
            off += N_RING
        rec_phase = int(cert["recovery_phase"])
        completed_rec = sum(1 for e in EVENTS_BASE if rec_phase >= e["free_at"])
        ks_rec = {i: (1 if int(i) <= completed_rec else 0) for i in EVENT_ORDER}
        rec_cuts = cuts_free(rec_phase, completed_rec, ks_rec)
        walls = []
        for e in INITIAL_INTERFACES:
            walls.append({
                "id": e["id"],
                "species": e["species"],
                "cut": rec_cuts[e["id"]] % N_RING,
                "charge": e["charge"],
            })
        walls.sort(key=lambda w: w["cut"])
        counts = {"I1": 0, "I4": 0}
        for w in walls:
            counts[w["species"]] += 1
        recovery_witnesses.append({
            "id": mod["id"],
            "phase": p,
            "cell": cell,
            "i4_cut_at_perturbation": i4_cut % N_RING,
            "cell_offset_from_i4_cut": off,
            "recovery_phase": rec_phase,
            "recovered_equals_free_row_prediction":
                bool(base_rows[rec_phase] == predict_base_row(rec_phase, events, traces)),
            "recovered_walls": walls,
            "recovered_component_counts": counts,
        })
    checks.add("recovery_threading_component_counts",
               all(w["recovered_component_counts"] == {"I1": 4, "I4": 1}
                   for w in recovery_witnesses))
    checks.add("recovery_rows_equal_free_row_prediction",
               all(w["recovered_equals_free_row_prediction"] for w in recovery_witnesses))
    checks.add("perturbation_cells_in_i4_alignment_slack",
               all(abs(w["cell_offset_from_i4_cut"]) <= 1
                   for w in recovery_witnesses),
               [w["cell_offset_from_i4_cut"] for w in recovery_witnesses])

    # ------------------------------------------------------------------
    # 3. Perturbed base block, prefix, recurrence, horizon spots
    # ------------------------------------------------------------------
    effective_perturbed_base = precompute_perturbed_base_rows(events, traces, lookup)

    # Base-block composition (250 rows, direct vs lookup prediction).
    block0_schedule = protocol_events_upto(BASE_PERIOD - 1)
    block0_direct = direct_perturbed_rows(BASE_PERIOD - 1, block0_schedule,
                                          base_rows[0])
    bb_mismatch = 0
    bb_first = None
    for t, row in enumerate(block0_direct):
        if effective_perturbed_base[t] != row:
            bb_mismatch += 1
            if bb_first is None:
                bb_first = t
    perturbed_base_block = {
        "rows_checked": len(block0_direct),
        "mismatches": bb_mismatch,
        "first_mismatch": bb_first,
        "exact": bb_mismatch == 0,
        "direct_series_sha256": sha256_rows(
            block0_direct, N_RING, "sustained_perturbed_base"
        ),
        "predicted_series_sha256": sha256_rows(
            effective_perturbed_base, N_RING, "sustained_perturbed_base"
        ),
    }
    checks.add("perturbed_base_block_exact",
               perturbed_base_block["exact"]
               and perturbed_base_block["rows_checked"] == 250
               and perturbed_base_block["mismatches"] == 0,
               perturbed_base_block["mismatches"])
    checks.add("perturbed_base_series_hashes_equal",
               perturbed_base_block["direct_series_sha256"]
               == perturbed_base_block["predicted_series_sha256"])

    # Perturbed prefix verification.
    prefix_schedule = protocol_events_upto(T_VERIFY)
    perturbed_prefix_rows = direct_perturbed_rows(T_VERIFY, prefix_schedule,
                                                  base_rows[0])
    pp_mismatch = 0
    pp_first = None
    transient_rows = 0
    transient_outside_class = 0
    transient_diff_from_baseline = 0
    recovered_rows = 0
    recovered_equal_baseline = 0
    recovered_in_class = 0
    for t, row in enumerate(perturbed_prefix_rows):
        pred = shift_row(effective_perturbed_base[t % BASE_PERIOD],
                         (BASE_SHIFT * (t // BASE_PERIOD)) % N_RING, N_RING)
        if pred != row:
            pp_mismatch += 1
            if pp_first is None:
                pp_first = t
        blk, r = divmod(t, BASE_PERIOD)
        baseline = shift_row(base_rows[r], (BASE_SHIFT * blk) % N_RING, N_RING)
        active = active_transient_at(t, prefix_schedule)
        if active:
            transient_rows += 1
            if row not in state_map:
                transient_outside_class += 1
            if row != baseline:
                transient_diff_from_baseline += 1
        else:
            recovered_rows += 1
            if row == baseline:
                recovered_equal_baseline += 1
            if row in state_map:
                recovered_in_class += 1
    perturbed_prefix = {
        "t_verify": T_VERIFY,
        "rows_checked": len(perturbed_prefix_rows),
        "mismatches": pp_mismatch,
        "first_mismatch": pp_first,
        "exact": pp_mismatch == 0,
        "direct_series_sha256": sha256_rows(
            perturbed_prefix_rows, N_RING, f"sustained_perturbed_prefix_t{T_VERIFY}"
        ),
        "predicted_series_sha256": sha256_rows(
            [shift_row(effective_perturbed_base[t % BASE_PERIOD],
                       (BASE_SHIFT * (t // BASE_PERIOD)) % N_RING, N_RING)
             for t in range(len(perturbed_prefix_rows))],
            N_RING, f"sustained_perturbed_prefix_t{T_VERIFY}"
        ),
        "transient_rows": transient_rows,
        "transient_rows_outside_class": transient_outside_class,
        "transient_rows_differ_from_baseline": transient_diff_from_baseline,
        "recovered_rows": recovered_rows,
        "recovered_rows_equal_baseline": recovered_equal_baseline,
        "recovered_rows_in_class": recovered_in_class,
        "events_in_prefix": len(prefix_schedule),
        "events_fully_recovered_in_prefix": sum(
            1 for e in prefix_schedule if int(e["t"]) + int(e["delay"]) <= T_VERIFY
        ),
    }
    checks.add("perturbed_prefix_exact",
               perturbed_prefix["exact"]
               and perturbed_prefix["rows_checked"] == 2501
               and perturbed_prefix["mismatches"] == 0,
               perturbed_prefix["mismatches"])
    checks.add("perturbed_prefix_series_hashes_equal",
               perturbed_prefix["direct_series_sha256"]
               == perturbed_prefix["predicted_series_sha256"])
    checks.add("perturbed_prefix_transient_rows_outside_class",
               transient_rows == transient_outside_class
               and transient_rows == transient_diff_from_baseline
               and transient_rows > 0,
               {"transient_rows": transient_rows,
                "outside_class": transient_outside_class})
    checks.add("perturbed_prefix_recovered_rows_exact_baseline",
               recovered_rows == recovered_equal_baseline
               and recovered_rows == recovered_in_class,
               {"recovered_rows": recovered_rows,
                "equal_baseline": recovered_equal_baseline,
                "in_class": recovered_in_class})

    # Perturbed recurrence certificate.
    pre_rec_checks = 0
    pre_rec_failures = 0
    pre_rec_first = None
    for t in range(0, T_VERIFY - BASE_PERIOD + 1):
        pre_rec_checks += 1
        if perturbed_prefix_rows[t + BASE_PERIOD] != shift_row(
                perturbed_prefix_rows[t], BASE_SHIFT, N_RING):
            pre_rec_failures += 1
            if pre_rec_first is None:
                pre_rec_first = t
    y0 = perturbed_prefix_rows[0]
    y250 = perturbed_prefix_rows[BASE_PERIOD]
    y0_sha = sha256_text(int_to_word(y0, N_RING))
    y250_sha = sha256_text(int_to_word(y250, N_RING))
    shifted_y0_sha = sha256_text(
        int_to_word(shift_row(y0, BASE_SHIFT, N_RING), N_RING)
    )
    tamper_diff_cells = int((y250 ^ shift_row(y0, BASE_SHIFT - 1, N_RING)).bit_count())
    perturbed_recurrence = {
        "period": BASE_PERIOD,
        "shift": BASE_SHIFT,
        "shift_signed": -82,
        "ring_n": N_RING,
        "checks": pre_rec_checks,
        "failures": pre_rec_failures,
        "first_failure": pre_rec_first,
        "y0_row_sha256": y0_sha,
        "y250_row_sha256": y250_sha,
        "shifted_y0_sha256": shifted_y0_sha,
        "y250_equals_shift238_y0": y250 == shift_row(y0, BASE_SHIFT, N_RING),
        "tampered_shift_237_diff_cells": tamper_diff_cells,
        "tampered_shift_237_rejected": tamper_diff_cells > 0,
        "statement": "Perturbed-protocol trajectory Y satisfies Y_{t+250} = "
                     "shift_238(Y_t) for all t>=0: direct check over "
                     "t=0..T_verify-250 plus radius-one CA shift-commutation "
                     "and shift-covariant 250-step block protocol induction",
    }
    checks.add("perturbed_recurrence_zero_failures",
               pre_rec_checks == 2251 and pre_rec_failures == 0,
               pre_rec_failures)
    checks.add("perturbed_y250_equals_shift238_y0",
               perturbed_recurrence["y250_equals_shift238_y0"] is True
               and y250_sha == shifted_y0_sha)
    checks.add("perturbed_shift237_tamper_rejected",
               perturbed_recurrence["tampered_shift_237_rejected"] is True,
               tamper_diff_cells)

    # Horizon protocol schedule and spots.
    horizon_schedule = protocol_events_upto(T_HORIZON)
    perturbed_horizon_rows = direct_perturbed_rows(T_HORIZON, horizon_schedule,
                                                   base_rows[0])
    events_in_horizon = [e for e in horizon_schedule if int(e["t"]) < T_HORIZON]
    events_inclusive = list(horizon_schedule)
    fully_recovered_in_horizon = [
        e for e in events_in_horizon
        if int(e["t"]) + int(e["delay"]) <= T_HORIZON
    ]

    def spot_checks(times: Sequence[int], phase_type: str) -> List[Dict]:
        out = []
        for tt in times:
            pred = shift_row(effective_perturbed_base[tt % BASE_PERIOD],
                             (BASE_SHIFT * (tt // BASE_PERIOD)) % N_RING, N_RING)
            row = perturbed_horizon_rows[tt]
            blk, r = divmod(tt, BASE_PERIOD)
            baseline = shift_row(base_rows[r], (BASE_SHIFT * blk) % N_RING, N_RING)
            out.append({
                "t": tt,
                "phase_type": phase_type,
                "match": pred == row,
                "row_sha256": sha256_text(int_to_word(row, N_RING)),
                "pred_sha256": sha256_text(int_to_word(pred, N_RING)),
                "in_class": row in state_map,
                "equals_unperturbed_baseline": row == baseline,
                "equals_unperturbed_horizon_row": row == unperturbed_horizon_rows[tt],
            })
        return out

    horizon_spots = {
        "perturbation_phase": spot_checks(PERTURBATION_PHASE_SPOTS, "perturbation_transient"),
        "free_phase": spot_checks(FREE_PHASE_SPOTS, "free_recovered"),
        "collision_phase": spot_checks(COLLISION_PHASE_SPOTS, "collision_window"),
    }
    spot_mismatches = sum(
        0 if s["match"] else 1
        for group in horizon_spots.values() for s in group
    )
    checks.add("perturbed_horizon_spots_exact",
               spot_mismatches == 0,
               {"spot_checks": sum(len(g) for g in horizon_spots.values()),
                "mismatches": spot_mismatches})
    checks.add("perturbed_horizon_free_spots_equal_unperturbed",
               all(s["equals_unperturbed_horizon_row"] and s["in_class"]
                   for s in horizon_spots["free_phase"])
               and all(s["equals_unperturbed_horizon_row"] and s["in_class"]
                       for s in horizon_spots["collision_phase"]))
    checks.add("perturbed_horizon_perturbation_spots_damaged",
               all(not s["in_class"] and not s["equals_unperturbed_horizon_row"]
                   for s in horizon_spots["perturbation_phase"]))

    # Repeated maintenance verdict under the declared operational criterion.
    maintenance_verdict = bool(
        all(c["recovery_equals_baseline"] and c["recovery_in_class"]
            and c["minimal_exact_delay"] for c in certified_modules)
        and len(overlap) == 0
        and min(gaps) > max(m["delay"] for m in BLOCK_PERTURBATIONS)
        and len(events_in_horizon) == 1600
        and len(fully_recovered_in_horizon) == 1600
        and spot_mismatches == 0
        and pre_rec_failures == 0
    )
    checks.add("repeated_maintenance_verdict", maintenance_verdict)

    # ------------------------------------------------------------------
    # 4. Perturbation / damage scans (exact, bounded)
    # ------------------------------------------------------------------
    phase0_scan = scan_phase0_single_cell(base_rows, state_map)
    prior_single = prior_competitive["perturbation_repair"]["single_cell_scan"]
    prior_restored_cells = sorted(r["cell"] for r in prior_single["restorations"])
    checks.add("phase0_scan_matches_prior_competitive_org",
               phase0_scan["restored_cells"] == prior_restored_cells
               and phase0_scan["restored_count"] == prior_single["restored_count"]
               and phase0_scan["exact_dynamic_restoration_count"]
               == prior_single["exact_dynamic_restoration_count"]
               and phase0_scan["gauge_dynamic_restoration_count"]
               == prior_single["gauge_dynamic_restoration_count"]
               and phase0_scan["initial_gauge_count"]
               == prior_single["initial_gauge_count"]
               and phase0_scan["non_restored_count"]
               == prior_single["non_restored_count"],
               {"restored_cells": phase0_scan["restored_cells"],
                "prior_restored_cells": prior_restored_cells})
    checks.add("phase0_scan_zero_i1_wall_restorations",
               phase0_scan["i1_wall_adjacent_restorations"] == 0,
               phase0_scan["i1_wall_adjacent_restorations"])
    checks.add("phase0_scan_exact_two_gauge_one",
               phase0_scan["exact_dynamic_restoration_count"] == 2
               and phase0_scan["gauge_dynamic_restoration_count"] == 1
               and phase0_scan["restored_count"] == 3)

    phase_cell_scan = scan_phase_cell(base_rows, state_map, SCAN_DELTA_CAP)
    pc_counts = phase_cell_scan["counts"]
    checks.add("phase_cell_scan_total_80000",
               phase_cell_scan["count_sum"] == 80000
               and phase_cell_scan["total_single_cell_perturbations"] == 80000,
               phase_cell_scan["count_sum"])
    checks.add("phase_cell_scan_counts",
               pc_counts["initial_gauge"] == 16
               and pc_counts["exact_same_time"] == 428
               and pc_counts["gauge"] == 222
               and pc_counts["no_reentry_within_cap"] == 79334,
               pc_counts)
    checks.add("phase_cell_scan_222_exact_phases",
               phase_cell_scan["phases_with_exact_same_time"] == 222
               and len(phase_cell_scan["missing_exact_phases"]) == 28,
               phase_cell_scan["phases_with_exact_same_time"])

    region_scan = scan_regions(base_rows, state_map)
    prior_region = prior_competitive["perturbation_repair"]["region_scan"]
    prior_region_gauge = (
        prior_region["restored_count"]
        - prior_region["exact_dynamic_restoration_count"]
        - prior_region["initial_gauge_count"]
    )
    checks.add("region_scan_matches_prior_competitive_org",
               region_scan["regions_scanned"] == prior_region["regions_scanned"]
               and region_scan["restored_count"] == prior_region["restored_count"]
               and region_scan["dynamic_restored_count"]
               == prior_region["dynamic_restored_count"]
               and region_scan["exact_dynamic_restoration_count"]
               == prior_region["exact_dynamic_restoration_count"]
               and region_scan["gauge_dynamic_restoration_count"] == prior_region_gauge
               and region_scan["initial_gauge_count"]
               == prior_region["initial_gauge_count"],
               {"restored": region_scan["restored_count"],
                "prior_restored": prior_region["restored_count"]})

    # ------------------------------------------------------------------
    # 5. Negative controls
    # ------------------------------------------------------------------
    out_of_basin_controls = []
    for c in OUT_OF_BASIN_CONTROL_CELLS:
        y = base_rows[0] ^ (1 << c)
        first_mismatch = None
        reentry_count = 0
        first_reentry = None
        for t in range(1, T_HORIZON + 1):
            y = ring_step(y)
            blk, r = divmod(t, BASE_PERIOD)
            baseline = shift_row(base_rows[r], (BASE_SHIFT * blk) % N_RING, N_RING)
            if first_mismatch is None and y != baseline:
                first_mismatch = {
                    "t": t,
                    "mismatch_cells": int((y ^ baseline).bit_count()),
                }
            if y in state_map:
                reentry_count += 1
                if first_reentry is None:
                    first_reentry = t
        out_of_basin_controls.append({
            "cell": c,
            "first_mismatch": first_mismatch,
            "reentry_count_through_horizon": reentry_count,
            "first_reentry_t": first_reentry,
            "final_row_sha256": sha256_text(int_to_word(y, N_RING)),
        })
    checks.add("out_of_basin_controls_diverge_at_t1",
               all(x["first_mismatch"] is not None
                   and x["first_mismatch"]["t"] == 1
                   and x["first_mismatch"]["mismatch_cells"] > 0
                   for x in out_of_basin_controls),
               [x["first_mismatch"] for x in out_of_basin_controls])
    checks.add("out_of_basin_controls_no_class_reentry_through_horizon",
               all(x["reentry_count_through_horizon"] == 0
                   for x in out_of_basin_controls))

    # Wrong transient cache / wrong delay controls.
    p0_entry = lookup[0]
    # (a) wrong recovery delay 1 for P0: predict baseline at t=1 vs direct 3 cells.
    wrong_delay_row_t1 = ring_step(base_rows[0] ^ (1 << 39))
    wrong_delay_diff = int((wrong_delay_row_t1 ^ base_rows[1]).bit_count())
    # (b) wrong cell 88 instead of 87 for P50 at t=50.
    wrong_cell_row_t50 = base_rows[50] ^ (1 << 88)
    correct_cell_row_t50 = base_rows[50] ^ (1 << 87)
    wrong_cell_diff = int((wrong_cell_row_t50 ^ correct_cell_row_t50).bit_count())
    # (c) gauge rejoin cell 43 at t=1: in class but != baseline (2 cells).
    gauge_row_t1 = ring_step(base_rows[0] ^ (1 << 43))
    gauge_diff = int((gauge_row_t1 ^ base_rows[1]).bit_count())
    negative_controls = {
        "out_of_basin_single_cell_damage": out_of_basin_controls,
        "wrong_transient_delay_P0_d1": {
            "mismatch_cells_at_t1": wrong_delay_diff,
            "refuted": wrong_delay_diff > 0,
        },
        "wrong_module_cell_P50_88": {
            "mismatch_cells_at_t50": wrong_cell_diff,
            "refuted": wrong_cell_diff > 0,
        },
        "gauge_rejoin_cell43_not_exact_baseline": {
            "in_class": gauge_row_t1 in state_map,
            "class_state": list(state_map[gauge_row_t1]),
            "mismatch_cells_vs_baseline_t1": gauge_diff,
            "exact_same_time": False,
        },
        "recurrence_shift_tamper_237": {
            "diff_cells": tamper_diff_cells,
            "rejected": tamper_diff_cells > 0,
        },
    }
    checks.add("wrong_delay_and_cell_controls_refuted",
               wrong_delay_diff > 0 and wrong_cell_diff > 0)
    checks.add("gauge_rejoin_is_class_but_not_exact_baseline",
               (gauge_row_t1 in state_map) and gauge_diff > 0)
    checks.add("all_negative_controls_refuted",
               all(x["reentry_count_through_horizon"] == 0
                   for x in out_of_basin_controls)
               and wrong_delay_diff > 0 and wrong_cell_diff > 0
               and gauge_diff > 0 and tamper_diff_cells > 0)

    # ------------------------------------------------------------------
    # 6. Cost accounting (separate coordinates)
    # ------------------------------------------------------------------
    collisions_in_horizon = event_schedule_upto(T_HORIZON)
    collision_lookup_rows = len(collisions_in_horizon) * WINDOW_STEPS
    perturbation_patch_rows_horizon = (
        sum(1 for t in range(T_HORIZON)
            if t % BASE_PERIOD in phase_map) + 1  # include row at t=T horizon
    )
    cost = {
        "hypothetical_direct_full_horizon_cell_steps": N_RING * T_HORIZON,
        "direct_unperturbed_base_block_cell_steps": N_RING * BASE_PERIOD,
        "direct_unperturbed_prefix_cell_steps": N_RING * (T_VERIFY + 1),
        "direct_unperturbed_horizon_spot_evolution_cell_steps": N_RING * T_HORIZON,
        "direct_perturbed_base_block_cell_steps": N_RING * BASE_PERIOD,
        "direct_perturbed_prefix_cell_steps": N_RING * (T_VERIFY + 1),
        "direct_perturbed_horizon_spot_evolution_cell_steps": N_RING * T_HORIZON,
        "direct_negative_control_cell_steps": (
            len(OUT_OF_BASIN_CONTROL_CELLS) * N_RING * T_HORIZON
        ),
        "predictor_lattice_steps": 0,
        "event_driven_collision_lookups_in_horizon": len(collisions_in_horizon),
        "event_driven_collision_lookup_rows": collision_lookup_rows,
        "event_driven_perturbation_events_in_horizon": len(events_in_horizon),
        "event_driven_perturbation_events_inclusive_T": len(events_inclusive),
        "event_driven_perturbation_patch_applications_horizon": perturbation_patch_rows_horizon,
        "event_driven_interface_block_advances": 5 * (T_HORIZON // BASE_PERIOD),
        "event_driven_recurrence_shifts": T_HORIZON // BASE_PERIOD,
        "collision_table_entries": 1,
        "perturbation_transient_modules": len(BLOCK_PERTURBATIONS),
        "note": "cell-steps (direct verification/controls) and event operations "
                "(prediction path) are separate coordinates and are not equated; "
                "no wall-clock speedup claim is made",
    }
    checks.add("cost_predictor_zero_lattice_steps",
               cost["predictor_lattice_steps"] == 0)
    checks.add("cost_horizon_counts",
               cost["event_driven_collision_lookups_in_horizon"] == 1600
               and cost["event_driven_perturbation_events_in_horizon"] == 1600
               and cost["event_driven_perturbation_events_inclusive_T"] == 1601
               and cost["event_driven_interface_block_advances"] == 2000
               and cost["event_driven_recurrence_shifts"] == 400,
               {k: cost[k] for k in (
                   "event_driven_collision_lookups_in_horizon",
                   "event_driven_perturbation_events_in_horizon",
                   "event_driven_perturbation_events_inclusive_T",
                   "event_driven_interface_block_advances",
                   "event_driven_recurrence_shifts",
               )})

    # ------------------------------------------------------------------
    # 7. Organization declaration, maintenance criterion, obstruction
    # ------------------------------------------------------------------
    organization = {
        "id": "rule54_p8_5wall_interface_cycle",
        "universe": {
            "rule": RULE,
            "background_word": WORD,
            "p": P,
            "s_raw": S_RAW,
            "s_signed": S_SIGNED,
            "temporal_period_L": L_TEMPORAL,
            "ring_n": N_RING,
        },
        "species": SPECIES,
        "initial_interfaces": INITIAL_INTERFACES,
        "initial_pairs": INITIAL_PAIRS,
        "initial_row_sha256": sha256_text(int_to_word(base_rows[0], N_RING)),
        "total_charge_mod_p": sum(e["charge"] for e in INITIAL_INTERFACES) % P,
        "initial_component_counts": {"I1": 4, "I4": 1},
        "reactions": [
            {
                "id": "I4+I1->I1+I4",
                "incoming_species": ["I4", "I1"],
                "outgoing_species": ["I1", "I4"],
                "kind": "elastic_passthrough",
                "charge_conservation_mod_p": 5,
                "events_per_recurrence_block": 4,
                "event_onsets_base_block": [42, 87, 132, 163],
                "interaction_window_steps": WINDOW_STEPS,
            }
        ],
        "algebraic_closure": {
            "species_vocabulary": ["I1", "I4"],
            "reaction_products": {"I1+I4": ["I1", "I4"]},
            "new_species_after_closure": [],
            "fixed_point": True,
            "max_rounds_declared": 8,
            "note": "species-set closure P_{n+1} = P_n union Products(P_n,P_n) "
                    "with the declared elastic 2->2 reaction and no new species",
        },
        "environment": {
            "boundary": "periodic ring N=320",
            "resources": "none declared in the baseline repeated-perturbation protocol",
            "external_perturbation_set": [
                {"id": m["id"], "block_phase": m["phase"], "cell_block0": m["cell"],
                 "delay": m["delay"]}
                for m in BLOCK_PERTURBATIONS
            ],
        },
        "observation_window": {"mode": "full_ring", "cells": N_RING},
        "equivalence": {
            "translation_gauge": "uniform spatial shift shift_s(row)",
            "time_phase_tracked": True,
            "organization_class_C": "all 250*320 = 80000 shifted cycle rows "
                                    "{shift_s(X_u): u in 0..249, s in 0..319}",
            "note": "translation gauge classes are canonical rotation classes; "
                    "C includes the four collision windows",
        },
        "organization_class": {
            "size": len(state_map),
            "canonical_translation_classes": len(canonical_classes),
            "base_period": BASE_PERIOD,
            "base_shift": BASE_SHIFT,
            "class_map_sha256": sha256_text(
                "\n".join(f"{row}:{u},{s}"
                          for row, (u, s) in sorted(state_map.items()))
            ),
        },
        "maintenance_criterion": {
            "perturbation_event": "single-cell flip applied at declared block phase p",
            "transient_definition": "row at times p..p+delay-1 is outside C and "
                                    "differs from the unperturbed baseline",
            "recovery_definition": "row at time p+delay equals the exact unperturbed "
                                   "baseline row (same-time, same-shift rejoin) and "
                                   "remains equal until the next perturbation",
            "declared_recovery_window_max_steps": 3,
            "declared_recurrence_block_steps": BASE_PERIOD,
            "declared_repeated_schedule": "4 perturbations per 250-step block at phases "
                                          "[0,50,100,190] on translated cells "
                                          "[39,87,133,217]+238*b (mod 320)",
            "declared_horizon_T": T_HORIZON,
            "declared_verify_T": T_VERIFY,
            "criteria": [
                "pre-perturbation row is in C and equals unperturbed baseline",
                "transient rows leave C (non-vacuous damage)",
                "exact same-time baseline recovery within Delta <= 3",
                "component inventory restored ({I1:4, I4:1} walls at recovery phases)",
                "recurrent 4 collisions per block continue unchanged",
                "repeated for 1600 events in [0, 100000)",
            ],
            "verdict": maintenance_verdict,
        },
    }
    obstruction = {
        "target_claim": "the Rule-54 p=8 five-interface organization is robustly "
                        "self-maintaining against arbitrary single-cell damage",
        "status": "refuted",
        "exact_witnesses": {
            "phase0_single_cell_scan": {
                "scanned": 320,
                "restored": phase0_scan["restored_count"],
                "exact_dynamic": phase0_scan["exact_dynamic_restoration_count"],
                "gauge_dynamic": phase0_scan["gauge_dynamic_restoration_count"],
                "non_restored": phase0_scan["non_restored_count"],
                "restored_cells": phase0_scan["restored_cells"],
                "i1_wall_adjacent_restorations": phase0_scan["i1_wall_adjacent_restorations"],
            },
            "out_of_basin_damage_no_reentry_through_horizon": [
                {"cell": x["cell"], "first_mismatch": x["first_mismatch"],
                 "first_reentry_t": x["first_reentry_t"]}
                for x in out_of_basin_controls
            ],
            "phase_cell_delta_cap_8": {
                "total": phase_cell_scan["total_single_cell_perturbations"],
                "counts": pc_counts,
            },
            "region_scan_horizon_1000": {
                "regions": region_scan["regions_scanned"],
                "restored": region_scan["restored_count"],
                "non_restored": region_scan["non_restored_count"],
            },
        },
        "scope": "bounded to the declared ring N=320, background, organization "
                 "class, perturbation cells/phases, delay cap 8 and horizons "
                 "2500/1000/100000; positive repeated maintenance is confined to "
                 "the declared 4-module alignment-slack perturbation schedule",
    }

    summary = {
        "rule": RULE,
        "background_word": WORD,
        "p": P,
        "s_raw": S_RAW,
        "s_signed": S_SIGNED,
        "ring_n": N_RING,
        "base_period": BASE_PERIOD,
        "base_shift": BASE_SHIFT,
        "organization_class_size": len(state_map),
        "canonical_cycle_classes": len(canonical_classes),
        "collisions_per_recurrence_block": 4,
        "collision_recurrent": True,
        "horizon": T_HORIZON,
        "t_verify": T_VERIFY,
        "collisions_in_horizon": len(collisions_in_horizon),
        "perturbation_events_per_block": len(BLOCK_PERTURBATIONS),
        "perturbation_events_in_horizon": len(events_in_horizon),
        "perturbation_events_inclusive_T": len(events_inclusive),
        "perturbation_events_fully_recovered_in_horizon": len(fully_recovered_in_horizon),
        "max_recovery_delay": max(m["delay"] for m in BLOCK_PERTURBATIONS),
        "min_inter_perturbation_gap": min(gaps),
        "unperturbed_base_block_exact": unperturbed_base_block["exact"],
        "unperturbed_prefix_exact": unperturbed_prefix["exact"],
        "unperturbed_recurrence_failures": unperturbed_rec_failures,
        "perturbed_base_block_exact": perturbed_base_block["exact"],
        "perturbed_prefix_exact": perturbed_prefix["exact"],
        "perturbed_recurrence_failures": pre_rec_failures,
        "perturbed_horizon_spots_exact": spot_mismatches == 0,
        "phase0_single_cell_restored": phase0_scan["restored_count"],
        "phase0_single_cell_non_restored": phase0_scan["non_restored_count"],
        "phase_cell_scan_exact_same_time": pc_counts["exact_same_time"],
        "phase_cell_scan_gauge": pc_counts["gauge"],
        "phase_cell_scan_no_reentry": pc_counts["no_reentry_within_cap"],
        "repeated_maintenance_verdict": maintenance_verdict,
        "robust_arbitrary_damage_claim": "refuted",
        "negative_controls_refuted": all(
            x["reentry_count_through_horizon"] == 0 for x in out_of_basin_controls
        ) and wrong_delay_diff > 0 and wrong_cell_diff > 0 and tamper_diff_cells > 0,
    }

    caps = {
        "ring_n": N_RING,
        "base_period": BASE_PERIOD,
        "base_shift": BASE_SHIFT,
        "t_verify": T_VERIFY,
        "horizon": T_HORIZON,
        "kinematics_line_n": LINE_N,
        "kinematics_cap": KIN_CAP,
        "pair_line_n": PAIR_LINE_N,
        "pair_window_steps": WINDOW_STEPS,
        "pair_patch_radius": PAIR_PATCH_RADIUS,
        "perturbation_patch_radius": PERTURB_PATCH_RADIUS,
        "perturbation_modules": [
            {"id": m["id"], "phase": m["phase"], "cell": m["cell"], "delay": m["delay"]}
            for m in BLOCK_PERTURBATIONS
        ],
        "phase0_scan_horizon": PHASE0_SCAN_HORIZON,
        "phase_cell_scan_delta_cap": SCAN_DELTA_CAP,
        "region_scan_horizon": REGION_SCAN_HORIZON,
        "region_starts": list(REGION_STARTS),
        "region_lengths": list(REGION_LENGTHS),
        "out_of_basin_control_cells": list(OUT_OF_BASIN_CONTROL_CELLS),
        "unperturbed_spot_times": list(UNPERTURBED_SPOT_TIMES),
        "perturbation_phase_spots": list(PERTURBATION_PHASE_SPOTS),
        "free_phase_spots": list(FREE_PHASE_SPOTS),
        "collision_phase_spots": list(COLLISION_PHASE_SPOTS),
    }

    checks_summary = checks.summary()
    if not checks_summary["all_passed"]:
        failed = [c for c in checks.items if not c["passed"]]
        raise AssertionError(f"internal checks failed: {failed}")

    return {
        "lane": "round14_sustained_org",
        "round": 14,
        "owner": "round14-sustained-org",
        "evidence_type": "exact integer/boolean arithmetic and SHA-256 over deterministic ASCII; no floating point; bounded caps declared",
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
        "conventions": {
            "eca_rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "ring": "cell i is bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i]=w[(i-s) mod p]; shift_sh(row)[i]=row[(i-sh) mod N]",
            "background": "phase r pattern phase_r[i]=w[(i-r) mod p], F_R(w)=shift_s(w), L=p/gcd(p,s)",
            "interface_charge": "Q = phase_right - phase_left mod p",
            "species": "sharp domain walls with |shape|=0; I1 charge 1 q=3 e=-1; I4 charge 4 q=2 e=2",
            "perturbation_convention": "row at time t is the post-perturbation row when a declared event is scheduled at t; recovery row at t_p+delay equals the unperturbed baseline row X_t exactly",
            "collision_definition": "recurrent collision = certified pair event with onset, 5-step interaction window, elastic outgoing pair and settling counters",
        },
        "caps": caps,
        "prior_provenance": provenance,
        "organization": organization,
        "unperturbed_certificate": {
            "free_kinematics": kin,
            "pair_collision_lookup": pair,
            "event_schedule_base": events,
            "event_schedule_horizon_summary": {
                "events_in_horizon": len(collisions_in_horizon),
                "first_event": collisions_in_horizon[0],
                "last_event": collisions_in_horizon[-1],
                "blocks_covered": T_HORIZON // BASE_PERIOD,
            },
            "next_block_first_event": next_event,
            "base_block": unperturbed_base_block,
            "prefix": unperturbed_prefix,
            "recurrence": unperturbed_recurrence,
            "horizon_spots": {
                "spot_times": list(UNPERTURBED_SPOT_TIMES),
                "spot_checks": unperturbed_spots,
                "mismatches": sum(0 if s["match"] else 1 for s in unperturbed_spots),
                "exact": all(s["match"] for s in unperturbed_spots),
            },
            "independent_reproduction": {
                "initial_row_sha256": x0_sha,
                "x250_row_sha256": x250_sha,
                "prior_initial_row_sha256": prior_round12["initial_configuration"]["initial_row_sha256"],
                "prior_x250_row_sha256": prior_round12["recurrence_certificate"]["shifted_x0_sha256"],
                "matches_prior": bool(
                    x0_sha == prior_round12["initial_configuration"]["initial_row_sha256"]
                    and x250_sha == prior_round12["recurrence_certificate"]["shifted_x0_sha256"]
                    and events == prior_round12["event_schedule_base"]
                    and pair["trace_relative_bits"]
                    == prior_round12["pair_collision_lookup"]["trace_relative_bits"]
                ),
            },
        },
        "perturbation_protocol": {
            "modules": certified_modules,
            "lookup_summary": {
                "phases": sorted(lookup.keys()),
                "transient_phases": transient_phases,
                "max_delay": max(m["delay"] for m in BLOCK_PERTURBATIONS),
                "min_gap": min(gaps),
                "overlap_with_collision_windows": overlap,
                "recovery_witnesses": recovery_witnesses,
            },
            "schedule_summary": {
                "events_per_block": len(BLOCK_PERTURBATIONS),
                "block_period": BASE_PERIOD,
                "spatial_shift_per_block": BASE_SHIFT,
                "events_in_horizon": len(events_in_horizon),
                "events_inclusive_T": len(events_inclusive),
                "events_fully_recovered_in_horizon": len(fully_recovered_in_horizon),
                "last_event_in_horizon": events_in_horizon[-1],
                "first_event": events_in_horizon[0],
            },
            "base_block": perturbed_base_block,
            "prefix": perturbed_prefix,
            "recurrence": perturbed_recurrence,
            "horizon_spots": {
                "spot_groups": horizon_spots,
                "total_spot_checks": sum(len(g) for g in horizon_spots.values()),
                "mismatches": spot_mismatches,
                "exact": spot_mismatches == 0,
            },
            "maintenance_verdict": maintenance_verdict,
        },
        "perturbation_scans": {
            "phase0_single_cell_horizon_2500": phase0_scan,
            "phase_cell_scan_delta_cap_8": phase_cell_scan,
            "region_scan_horizon_1000": region_scan,
        },
        "negative_controls": negative_controls,
        "obstruction": obstruction,
        "cost": cost,
        "checks": checks.summary(),
        "check_details": checks.items,
        "summary": summary,
        "limitations": [
            "All results are bounded by the declared finite caps, ring N=320, "
            "background 00010111, organization class and scan horizons/delay caps.",
            "Positive repeated maintenance is confined to the declared alignment-slack "
            "4-module perturbation schedule; the transient is defect erasure/restoration "
            "to the exact baseline row, not robust component regeneration against arbitrary damage.",
            "Gauge rejoins to a time-shifted cycle state (e.g. cell 43 at phase 0) return "
            "to class C but are excluded from the exact same-time repeated protocol.",
            "Bounded scans do not establish asymptotic or unbounded claims; no "
            "biological-agency, actual-life, physical-constant or completed-theory claim is made.",
        ],
    }
