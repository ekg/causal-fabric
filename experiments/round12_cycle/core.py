"""Exact periodic-collision-schedule core for Round-12 (lane ``round12-cycle``).

Rule 54, background ``00010111`` (p=8, raw shift s=5, signed s=-3, L=8),
domain-phase interface ontology with two species:

* ``I1``: charge +1, q=3, e=-1 (lab velocity -1/3), sharp domain wall;
* ``I4``: charge +4, q=2, e=+2 (lab velocity +1), sharp domain wall.

A 5-interface ring configuration (four I1 walls + one I4 wall, total charge
4*1 + 4 = 8 = 0 mod p) evolves with **four certified elastic collisions per
recurrence block of 250 steps**, returning to its initial state up to the
uniform spatial shift +238 (= -82 mod 320):

    X_{t+250} = shift_238(X_t)   for every t >= 0.

Everything in this module is exact integer/boolean arithmetic.  Bounded
searches carry explicit caps.  The prediction path uses only the certified
free-interface kinematics, the certified local pair-collision lookup trace,
and the proven recurrence; it never steps a lattice row.  Direct lattice
evolution is used solely for verification (prefix rows and spot checks).
"""

from __future__ import annotations

import hashlib
from typing import Dict, List, Sequence, Tuple

# ---------------------------------------------------------------------------
# Declared model constants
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
PATCH_RADIUS = 12
T_VERIFY = 2500
T_HORIZON = 100000
SPOT_TIMES = [25000, 50000, 75000, 100000]
KIN_CAP = 180
LINE_N = 512
PAIR_LINE_N = 256

# Interface species declarations (Rule 54, background 00010111).
SPECIES = {
    "I1": {"charge": 1, "q": 3, "e": -1, "velocity": "-1/3", "width": 0},
    "I4": {"charge": 4, "q": 2, "e": 2, "velocity": "+1", "width": 0},
}

# Initial ring interface list (id, species, cut at t=0, left-domain phase at t=0).
# Domain starting at each cut has phases [0,1,2,3,4] on [cuts[j], cuts[j+1]).
INITIAL_INTERFACES = [
    {"id": "I4", "species": "I4", "cut": 40, "left_phase": 4, "charge": 4},
    {"id": "1", "species": "I1", "cut": 96, "left_phase": 0, "charge": 1},
    {"id": "2", "species": "I1", "cut": 152, "left_phase": 1, "charge": 1},
    {"id": "3", "species": "I1", "cut": 208, "left_phase": 2, "charge": 1},
    {"id": "4", "species": "I1", "cut": 248, "left_phase": 3, "charge": 1},
]

INITIAL_PAIRS = [(40, 0), (96, 1), (152, 2), (208, 3), (248, 4)]

# Collision order in one block: event 1..4 collide I4 with I1 id "1".."4".
EVENT_ORDER = ["1", "2", "3", "4"]


# ---------------------------------------------------------------------------
# Exact ECA / bit-row primitives (fresh, stdlib only)
# ---------------------------------------------------------------------------

def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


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


def row_from_pairs(pairs: Sequence[Tuple[int, int]]) -> int:
    """Build cyclic piecewise-phase row from sorted (cut, phase_of_domain_at_cut)."""
    items = sorted(pairs)
    k = len(items)
    x = 0
    for j, (a, ph) in enumerate(items):
        b = items[(j + 1) % k][0]
        if b < a:
            b += N_RING
        for idx in range(a, b):
            i = idx % N_RING
            if pbit(ph, i):
                x |= 1 << i
    return x


def build_from_walls(walls: Sequence[Tuple[int, int]], anchor_phase: int) -> int:
    """Build row from cyclic walls (cut, charge); domain at last wall has anchor_phase."""
    ws = sorted(walls)
    k = len(ws)
    phases = {k - 1: anchor_phase % P}
    cur = anchor_phase % P
    for j in range(0, k - 1):
        cur = (cur + ws[j][1]) % P
        phases[j] = cur
    # check closure
    total = sum(q for _, q in ws) % P
    if total != 0:
        raise ValueError("wall charges do not close mod p")
    return row_from_pairs([(ws[j][0], phases[j]) for j in range(k)])


# ---------------------------------------------------------------------------
# Free single-interface kinematics certification (fresh line simulations)
# ---------------------------------------------------------------------------

def derive_free_kinematics(cap: int = KIN_CAP) -> Dict:
    """Certify free interface motion on an open line with vacuum boundaries.

    For I1 (delta=1, q=3, e=-1) the exact cut set at time t contains the upper
    endpoint ``u(c0, t) = 8*k + V[r][t mod 3] - floor(t/3)`` for
    ``c0 = 8*k + r``.  For I4 (delta=4, q=2, e=2) the center 'c0 + t' is always
    an exact cut.  All valid residues are certified over ``t=0..cap``.
    """
    n = LINE_N
    mask = (1 << n) - 1
    phase_rows = [line_phase_row(ph, n) for ph in range(P)]
    out: Dict = {
        "caps": {"seed_line_n": n, "cap": cap},
        "I1": {},
        "I4": {},
        "checks": 0,
        "failures": 0,
    }
    # I1: residuum table
    V: Dict[int, Tuple[int, int, int]] = {}
    i1_checks = 0
    i1_failures = 0
    for r in range(P):
        c0 = 256 + r  # 256 = 32 * 8
        left_row = phase_rows[0]
        right_row = phase_rows[1]
        x = two_phase_line(0, 1, c0, n, left_row, right_row, mask)
        exact_sets = []
        ok_all = True
        for t in range(cap + 1):
            lrow = phase_rows[(S_RAW * t) % P]
            rrow = phase_rows[(1 + S_RAW * t) % P]
            lo = c0 - t - 8
            hi = c0 + t + 12
            exact = []
            for cut in range(max(1, lo), min(n, hi)):
                pred = two_phase_line(0, 1, cut, n, lrow, rrow, mask)
                if pred == x:
                    exact.append(cut)
            if not exact:
                ok_all = False
                exact_sets.append(None)
            else:
                exact_sets.append((min(exact), max(exact)))
            # evolve to next time
            if t < cap:
                lp = pbit((S_RAW * t) % P, -1)
                rp = pbit((1 + S_RAW * t) % P, n)
                x = line_step(x, lp, rp, RULE, n)
        if ok_all and exact_sets[0] is not None and exact_sets[1] is not None and exact_sets[2] is not None:
            V[r] = tuple(exact_sets[s][1] - 256 for s in range(3))
            # verify formula over full cap
            for t in range(cap + 1):
                i1_checks += 1
                pred_upper = 256 + V[r][t % 3] - (t // 3)
                if not (exact_sets[t] is not None and exact_sets[t][0] <= pred_upper <= exact_sets[t][1]):
                    i1_failures += 1
        else:
            # residue is not a valid sharp-interface alignment for I1
            pass

    # I4: linear center c0 + t for valid residues
    i4_valid = []
    i4_checks = 0
    i4_failures = 0
    i4_ranges_examples = {}
    for r in range(P):
        c0 = 256 + r
        left_row = phase_rows[0]
        right_row = phase_rows[4]
        x = two_phase_line(0, 4, c0, n, left_row, right_row, mask)
        ok_all = True
        exact_ranges = []
        for t in range(cap + 1):
            lrow = phase_rows[(S_RAW * t) % P]
            rrow = phase_rows[(4 + S_RAW * t) % P]
            lo = c0 + t - 6
            hi = c0 + t + 7
            exact = []
            for cut in range(max(1, lo), min(n, hi)):
                pred = two_phase_line(0, 4, cut, n, lrow, rrow, mask)
                if pred == x:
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
                i4_ranges_examples[str(r)] = {
                    "t0": list(exact_ranges[0]) if exact_ranges[0] else None,
                    "t1": list(exact_ranges[1]) if exact_ranges[1] else None,
                }

    out["I1"] = {
        "delta": 1,
        "q": 3,
        "e": -1,
        "valid_residues": sorted(V.keys()),
        "V_upper_table": {str(r): list(V[r]) for r in sorted(V)},
        "checks": i1_checks,
        "failures": i1_failures,
        "formula": "u(c0,t)=8*floor(c0/8)+V[c0 mod 8][t mod 3]-floor(t/3)",
    }
    out["I4"] = {
        "delta": 4,
        "q": 2,
        "e": 2,
        "valid_residues": sorted(i4_valid),
        "center_formula": "c(t)=c0+t (always an exact cut)",
        "checks": i4_checks,
        "failures": i4_failures,
        "ranges_examples": i4_ranges_examples,
    }
    out["checks"] = i1_checks + i4_checks
    out["failures"] = i1_failures + i4_failures
    return out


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
# Certified local pair-collision lookup trace (line simulation)
# ---------------------------------------------------------------------------

def pair_trace_for_rstar(rstar: int, window_steps: int = WINDOW_STEPS,
                         patch_radius: int = PATCH_RADIUS,
                         line_n: int = PAIR_LINE_N) -> List[List[int]]:
    """Simulate the canonical merged-jump-5 collision locally on a line.

    Returns, for d=0..window_steps-1, the bits at relative offsets
    ``-patch_radius..+patch_radius`` around the canonical cut x0 (x0 mod 8 =
    rstar) of the row with left phase 0 and right phase 5.
    """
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
    trace = pair_trace_for_rstar(4)
    # verify trace stability/outgoing free behavior at d=5..6 via line sim
    line_n = PAIR_LINE_N
    mask = (1 << line_n) - 1
    x0 = 68
    x = two_phase_line(0, 5, x0, line_n, line_phase_row(0, line_n), line_phase_row(5, line_n), mask)
    rows = [x]
    for d in range(WINDOW_STEPS + 3):
        lp = pbit((S_RAW * d) % P, -1)
        rp = pbit((5 + S_RAW * d) % P, line_n)
        x = line_step(x, lp, rp, RULE, line_n)
        rows.append(x)
    # after settle d=5, verify row matches free two-interface prediction:
    # I1 (charge1) left of I4 (charge4), with I4 center at x0 + d - 3 and
    # I1 with time offset d-4 (displacement +4/3), relative phase anchored so
    # left domain phase is 0+s*d and right is 5+s*d.
    settle_checks = 0
    settle_failures = 0
    for d in range(WINDOW_STEPS, WINDOW_STEPS + 3):
        axes = []
        # Build piecewise row with walls: I1 at position p1, I4 at p4.
        # In canonical line coordinates (left phase 0), we use ring phase rule:
        # right-of-I4 phase anchored; easier: compute left domain phase s*d,
        # walk walls left to right: wall1 I1 charge1, wall2 I4 charge4.
        # Need positions p1 and p4 from free worldlines after collision.
        # From ring formulas mapped locally: post-collision I1 position (lab)
        # = u_base(0-0, d-4)? Choose alignment matching x0 residue rstar=4.
        # We verify directly using line phase rows: find cuts enclosing.
        lrow = line_phase_row((S_RAW * d) % P, line_n)
        rrow = line_phase_row((5 + S_RAW * d) % P, line_n)
        # search exact two-segment row: phase0 on left, 1 middle, 5 right
        found = None
        for p1 in range(x0 - 10, x0 + 15):
            for p4 in range(p1, x0 + 25):
                row = lrow
                m1 = (1 << p1) - 1 if p1 > 0 else 0
                m4 = (1 << p4) - 1 if p4 > 0 else 0
                # build phases 0 (before p1), 1 (p1..p4), 5 (after p4)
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
        "patch_radius": PATCH_RADIUS,
        "line_n": line_n,
        "line_cut": 68,
        "scattering": {
            "I4_position_shift_per_collision": -3,
            "I1_time_offset_per_collision": -4,
            "I1_displacement_per_collision": "4/3",
        },
        "trace_relative_bits": ["".join(str(b) for b in row) for row in trace],
        "outgoing_free_interface_checks": settle_checks,
        "outgoing_free_interface_failures": settle_failures,
    }


# ---------------------------------------------------------------------------
# Event-driven simulator (base block + recurrence + arbitrary horizon)
# ---------------------------------------------------------------------------

EVENTS_BASE = [
    {"event": 1, "t_onset": 42, "x_star": 82, "i1_id": "1", "t_settle": 46, "free_at": 47},
    {"event": 2, "t_onset": 87, "x_star": 124, "i1_id": "2", "t_settle": 91, "free_at": 92},
    {"event": 3, "t_onset": 132, "x_star": 166, "i1_id": "3", "t_settle": 136, "free_at": 137},
    {"event": 4, "t_onset": 163, "x_star": 194, "i1_id": "4", "t_settle": 167, "free_at": 168},
]


def solve_events(t_limit: int = BASE_PERIOD) -> List[Dict]:
    """Recompute base-block collision events from free worldlines + counters.

    Event onset is the first integer t at/after the previous settle where the
    pre-collision free cuts of I4 and the next I1 coincide.  Arithmetic only
    (no lattice stepping).
    """
    events: List[Dict] = []
    k4 = 0
    ks = {i: 0 for i in EVENT_ORDER}
    t_search = 0
    idx = 0
    while True:
        ci = EVENT_ORDER[idx % len(EVENT_ORDER)]
        found = None
        entry = next(e for e in INITIAL_INTERFACES if e["id"] == ci)
        for t in range(t_search, t_search + 800):
            x4 = cut_i4(t, k4) % N_RING
            x1 = cut_i1(entry, t, ks[ci]) % N_RING
            if x4 == x1:
                found = (t, x4, x1)
                break
        if found is None:
            raise RuntimeError("event solver did not find crossing")
        t_on, x4, x1 = found
        if t_on >= t_limit:
            break
        events.append({
            "event": idx + 1,
            "t_onset": t_on,
            "x_star": x4 % N_RING,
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
                     pair_patch_radius: int = PATCH_RADIUS) -> int:
    """Event-driven row prediction for 0 <= t < BASE_PERIOD."""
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
    # During a collision window: remove the colliding pair, place one merged
    # charge-5 wall at x_star, anchor wrap domain phase, then overwrite the
    # local patch with the certified pair-collision trace bits.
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
    # trace is stored relative to -patch_radius..+patch_radius
    for idx, b in enumerate(trace):
        off = idx - pair_patch_radius
        pos = (win["x_star"] + off) % N_RING
        if b:
            pred |= 1 << pos
        else:
            pred &= ~(1 << pos)
    return pred


def predict_row(t: int, events: Sequence[Dict], traces: Dict[int, List[int]]) -> int:
    """Event-driven prediction at any 0 <= t <= T_HORIZON using recurrence."""
    if t < 0:
        raise ValueError("t must be non-negative")
    blocks, r = divmod(t, BASE_PERIOD)
    base = predict_base_row(r, events, traces)
    return shift_row(base, (BASE_SHIFT * blocks) % N_RING)


def event_schedule_upto(t_horizon: int) -> List[Dict]:
    """Generate all collision events in [0, t_horizon) via recurrence."""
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


def predict_row_default(t: int, traces: Dict[int, List[int]]) -> int:
    return predict_row(t, EVENTS_BASE, traces)


# ---------------------------------------------------------------------------
# Direct CA verification helpers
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


def verify_base_block(events: Sequence[Dict], traces: Dict[int, List[int]]) -> Dict:
    rows = direct_rows(BASE_PERIOD - 1)
    mismatches = 0
    first = None
    for t, row in enumerate(rows):
        pred = predict_base_row(t, events, traces)
        if pred != row:
            mismatches += 1
            if first is None:
                first = t
    return {
        "rows_checked": len(rows),
        "mismatches": mismatches,
        "first_mismatch": first,
        "exact": mismatches == 0,
        "initial_row_sha256": sha256_text(int_to_word(rows[0], N_RING)),
        "direct_series_sha256": sha256_rows(rows, N_RING, "cycle_base_direct"),
        "predicted_series_sha256": sha256_rows(
            [predict_base_row(t, events, traces) for t in range(len(rows))],
            N_RING, "cycle_base_pred",
        ),
    }


def verify_prefix(T_verify: int, events: Sequence[Dict], traces: Dict[int, List[int]]) -> Dict:
    rows = direct_rows(T_verify)
    mismatches = 0
    first = None
    for t, row in enumerate(rows):
        if predict_row(t, events, traces) != row:
            mismatches += 1
            if first is None:
                first = t
    return {
        "t_verify": T_verify,
        "rows_checked": len(rows),
        "mismatches": mismatches,
        "first_mismatch": first,
        "exact": mismatches == 0,
        "direct_series_sha256": sha256_rows(rows, N_RING, f"cycle_prefix_t{T_verify}"),
        "predicted_series_sha256": sha256_rows(
            [predict_row(t, events, traces) for t in range(len(rows))],
            N_RING, f"cycle_prefix_t{T_verify}",
        ),
    }


def verify_spots(times: Sequence[int], events: Sequence[Dict], traces: Dict[int, List[int]]) -> Dict:
    max_t = max(times)
    rows = direct_rows(max_t)
    spots = []
    for tt in times:
        row = rows[tt]
        pred = predict_row(tt, events, traces)
        spots.append({
            "t": tt,
            "match": pred == row,
            "row_sha256": sha256_text(int_to_word(row, N_RING)),
            "pred_sha256": sha256_text(int_to_word(pred, N_RING)),
        })
    return {
        "spot_times": list(times),
        "spot_checks": spots,
        "mismatches": sum(0 if s["match"] else 1 for s in spots),
        "exact": all(s["match"] for s in spots),
    }


def verify_recurrence(T_verify: int, events: Sequence[Dict], traces: Dict[int, List[int]]) -> Dict:
    rows = direct_rows(T_verify)
    # shift-commutation is a property of radius-one CA on a ring; verify row recurrence
    checks = 0
    failures = 0
    first = None
    for t in range(0, T_verify - BASE_PERIOD + 1):
        checks += 1
        if rows[t + BASE_PERIOD] != shift_row(rows[t], BASE_SHIFT):
            failures += 1
            if first is None:
                first = t
    x0 = rows[0]
    x250 = rows[BASE_PERIOD]
    return {
        "period": BASE_PERIOD,
        "shift": BASE_SHIFT,
        "shift_signed": -82,
        "ring_n": N_RING,
        "checks": checks,
        "failures": failures,
        "first_failure": first,
        "x0_equals_shift_check": x250 == shift_row(x0, BASE_SHIFT),
        "initial_row_sha256": sha256_text(int_to_word(x0, N_RING)),
        "x250_row_sha256": sha256_text(int_to_word(x250, N_RING)),
        "shifted_x0_sha256": sha256_text(int_to_word(shift_row(x0, BASE_SHIFT), N_RING)),
        "statement": "X_{t+250} = shift_238(X_t) for all t>=0: direct check over t=0..T_verify-250 plus radius-one CA shift-commutation induction",
    }


def negative_controls(events: Sequence[Dict], traces: Dict[int, List[int]]) -> Dict:
    rows = direct_rows(300)
    x0 = rows[0]

    # 1) single-cell flip far from collisions (cell 100)
    x_flip = x0 ^ (1 << 100)
    x = x_flip
    first_flip = None
    for t in range(1, 20):
        x = ring_step(x)
        if x != predict_row(t, events, traces):
            first_flip = {
                "t": t,
                "mismatch_cells": (x ^ predict_row(t, events, traces)).bit_count(),
            }
            break

    # 2) wrong scattering shift: I4 -2 instead of -3 at first post-collision row t=47
    wrong = free_row(47, 0, {i: 0 for i in EVENT_ORDER})  # before-collision counters
    wrong_shift_cells = (rows[47] ^ wrong).bit_count()

    # 3) wrong pair trace: use rstar=5 trace in the first collision window
    trace5 = pair_trace_for_rstar(5)
    win = EVENTS_BASE[0]
    cuts = cuts_free(42, 0, {i: 0 for i in EVENT_ORDER})
    charges = {e["id"]: e["charge"] for e in INITIAL_INTERFACES}
    walls = [(cuts[id_], charges[id_]) for id_ in cuts if id_ not in ("I4", "1")]
    walls.append((win["x_star"], 5))
    pred5 = build_from_walls(walls, (4 + S_RAW * 42) % P)
    for idx, b in enumerate(trace5[0]):
        pos = (win["x_star"] + idx - PATCH_RADIUS) % N_RING
        if b:
            pred5 |= 1 << pos
        else:
            pred5 &= ~(1 << pos)
    wrong_patch_cells = (rows[42] ^ pred5).bit_count()

    # 4) wrong temporal shift on I1#1 (k=0 instead of k=1) at t=60
    ks_wrong = {"1": 0, "2": 0, "3": 0, "4": 0}
    wrong_i1 = free_row(60, 1, ks_wrong)
    wrong_i1_cells = (rows[60] ^ wrong_i1).bit_count()

    # 5) recurrence shift tamper: X_250 != shift_237(X_0)
    shift_tamper = rows[250] != shift_row(x0, BASE_SHIFT - 1)

    return {
        "single_cell_flip_100": first_flip,
        "pre_collision_counters_at_t47": {
            "mismatch_cells": wrong_shift_cells,
            "refuted": wrong_shift_cells > 0,
        },
        "wrong_pair_trace_rstar5_at_t42": {
            "mismatch_cells": wrong_patch_cells,
            "refuted": wrong_patch_cells > 0,
        },
        "wrong_i1_counter_at_t60": {
            "mismatch_cells": wrong_i1_cells,
            "refuted": wrong_i1_cells > 0,
        },
        "shift_237_recurrence_tamper_rejected": shift_tamper,
        "all_negative_controls_refuted": bool(
            first_flip is not None
            and wrong_shift_cells > 0
            and wrong_patch_cells > 0
            and wrong_i1_cells > 0
            and shift_tamper
        ),
    }


def build_results() -> Dict:
    kin = derive_free_kinematics(KIN_CAP)
    set_i1_table(kin["I1"]["V_upper_table"])
    pair = build_pair_lookup()
    traces = {
        d: [int(ch) for ch in pair["trace_relative_bits"][d]]
        for d in range(WINDOW_STEPS)
    }
    events = solve_events(BASE_PERIOD)
    assert events == EVENTS_BASE, (events, EVENTS_BASE)
    # verify event recurrence beyond first block: next onset at 42+250, x_star shifted
    events_plus = solve_events(BASE_PERIOD + 100)
    next_event = next(e for e in events_plus if e["t_onset"] >= BASE_PERIOD)
    base_block = verify_base_block(events, traces)
    prefix = verify_prefix(T_VERIFY, events, traces)
    recurrence = verify_recurrence(T_VERIFY, events, traces)
    spots = verify_spots(SPOT_TIMES, events, traces)
    neg = negative_controls(events, traces)
    schedule = event_schedule_upto(T_HORIZON)
    base_events_horizon = event_schedule_upto(BASE_PERIOD)
    cost = {
        "hypothetical_direct_full_horizon_cell_steps": N_RING * T_HORIZON,
        "direct_base_block_cell_steps": N_RING * BASE_PERIOD,
        "direct_prefix_verification_cell_steps": N_RING * (T_VERIFY + 1),
        "direct_spot_evolution_to_horizon_cell_steps": N_RING * T_HORIZON,
        "direct_horizon_cell_steps_used": N_RING * T_HORIZON,
        "predictor_lattice_steps": 0,
        "event_driven_collision_lookups": len(schedule),
        "event_driven_interface_block_advances": 5 * (T_HORIZON // BASE_PERIOD),
        "event_driven_recurrence_shifts": T_HORIZON // BASE_PERIOD,
        "collision_table_entries": 1,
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
        "collisions_per_recurrence_block": len(EVENTS_BASE),
        "collision_windows_per_block": len(EVENTS_BASE),
        "window_steps": WINDOW_STEPS,
        "collision_recurrent": True,
        "periodic_collision_schedule": True,
        "meets_ge2_collisions_per_block": len(EVENTS_BASE) >= 2,
        "horizon": T_HORIZON,
        "t_verify": T_VERIFY,
        "events_up_to_horizon": len(schedule),
        "base_block_exact": base_block["exact"],
        "prefix_exact": prefix["exact"],
        "spots_exact": spots["exact"],
        "recurrence_failures": recurrence["failures"],
        "negative_controls_refuted": neg["all_negative_controls_refuted"],
        "base_events": [e["t_onset"] for e in EVENTS_BASE],
        "next_block_first_event": next_event,
    }
    return {
        "lane": "round12-cycle",
        "round": 12,
        "evidence_type": "exact integer/boolean arithmetic and SHA-256 over deterministic ASCII; no floating point; bounded caps declared",
        "conventions": {
            "eca_rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "ring": "cell i is bit i, cell 0 leftmost, neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i]=w[(i-s) mod p]; shift_sh(row)[i]=row[(i-sh) mod N]",
            "background": "phase r pattern phase_r[i]=w[(i-r) mod p], F_R(w)=shift_s(w), L=p/gcd(p,s)",
            "interface_charge": "Q = phase_right - phase_left mod p",
            "species": "sharp domain walls with |shape|=0; I1 charge 1 q=3 e=-1; I4 charge 4 q=2 e=2",
            "collision_definition": "recurrent collision = certified pair event with onset (pre-collision free cuts coincide), 5-step interaction window, elastic outgoing pair and settling counters",
        },
        "caps": {
            "ring_n": N_RING,
            "base_period": BASE_PERIOD,
            "t_verify": T_VERIFY,
            "horizon": T_HORIZON,
            "kinematics_line_n": LINE_N,
            "kinematics_cap": KIN_CAP,
            "pair_line_n": PAIR_LINE_N,
            "window_steps": WINDOW_STEPS,
            "patch_radius": PATCH_RADIUS,
        },
        "initial_configuration": {
            "interfaces": INITIAL_INTERFACES,
            "initial_pairs": INITIAL_PAIRS,
            "total_charge_mod_p": sum(e["charge"] for e in INITIAL_INTERFACES) % P,
            "initial_row_sha256": sha256_text(int_to_word(direct_initial_row(), N_RING)),
        },
        "free_kinematics": kin,
        "pair_collision_lookup": pair,
        "event_schedule_base": events,
        "event_schedule_horizon_summary": {
            "events_in_horizon": len(schedule),
            "first_event": schedule[0],
            "last_event": schedule[-1],
            "events_in_first_block": len(base_events_horizon),
            "blocks_covered": T_HORIZON // BASE_PERIOD,
        },
        "base_block_trajectory": base_block,
        "recurrence_certificate": recurrence,
        "direct_verification": {
            "base_block": base_block,
            "prefix": prefix,
            "spots": spots,
        },
        "negative_controls": neg,
        "cost": cost,
        "summary": summary,
        "status_labels": ["proved", "independently reproduced", "numerically supported", "conjectural", "refuted"],
    }
