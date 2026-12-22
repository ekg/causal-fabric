"""Domain configuration, exact row reconstruction and the event-driven simulator.

State of the domain-aware simulator
----------------------------------
A **configuration** is a cyclic list of interface cuts ``(a -> b)`` at integer
cell positions ``pos`` with alignments ``y = (pos - s*t) mod p``, stored in
cyclic order.  The cuts divide the ring into **phase domains**: the domain
following cut ``i`` has phase ``cut_i.b`` and occupies ``[pos_i, pos_{i+1})``
(cyclically).  Consistency requires ``cut_i.b == cut_{i+1}.a``.  A configuration
with no cuts is a single uniform vacuum phase.

Prediction path
---------------
The simulator never calls the lattice update.  Each cut advances by the
certified canonical displacement of its alignment (``walls.WallCatalog``), an
exact integer schedule of period ``q``.  A **collision event** is the earliest
time at which a domain between two adjacent cuts shrinks to the declared
``contact_cap``; the event is handled by an exactly certified rewrite entry
(``RewriteEntry``), and the simulator makes **no** exact-row claim inside the
collision window ``[t_onset, t_react)``.  Every configuration not covered by a
certified entry raises a declarative failure instead of falling back to lattice
simulation.

Declared failure codes
----------------------
``uncatalogued_interface`` (cut alignment absent from the certified catalogue),
``uncertified_transition`` (the kinematic trajectory meets an uncertified
alignment), ``uncatalogued_collision`` (no certified rewrite entry for the
onset state), ``overlapping_collisions`` (a second onset inside a collision
window), ``domain_too_small`` (an initial domain is shorter than the declared
separation cap, so local certificates do not compose), ``phase_mismatch``
(inconsistent cuts), ``ring_alias`` (ring size not a multiple of ``p``),
``cap_exceeded`` (declared caps), ``time_inside_collision_window`` (row query
inside a collision window).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from .walls import WallCatalog

# Declared caps of the simulator.
SIM_CAPS = {
    "contact_cap": 14,        # cells: onset when an enclosed domain length <= this
    "min_domain_len": 42,     # cells: declared separation cap for local composition
    "max_cuts": 8,
    "max_events": 64,
    "max_period_scan": 64,
}


class SimulationFailure(Exception):
    """Declarative failure: the simulator declines rather than guessing."""

    def __init__(self, code: str, detail: str) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


@dataclass(frozen=True)
class Cut:
    """One interface instance: type ``(a, b)``, alignment ``y``, position ``pos``."""

    a: int
    b: int
    y: int
    pos: int

    def spec(self) -> Tuple[int, int]:
        return (self.a, self.b)


@dataclass(frozen=True)
class DomainConfiguration:
    """Cyclic configuration: cuts in cyclic order, or a uniform phase."""

    cuts: Tuple[Cut, ...]
    uniform_phase: Optional[int]
    ring_n: int

    def total_charge(self, p: int) -> int:
        return sum((c.b - c.a) % p for c in self.cuts) % p

    def domain_lengths(self) -> List[int]:
        k = len(self.cuts)
        return [
            (self.cuts[(i + 1) % k].pos - self.cuts[i].pos) % self.ring_n
            for i in range(k)
        ]


@dataclass(frozen=True)
class RewriteEntry:
    """A certified rewrite of a colliding pair of adjacent interfaces.

    ``key = (left_type, right_type, left_y, right_y, domain_length)``.  The
    declared outcome is applied at ``t_onset + lag``: ``("merge", phase)``
    collapses the vanishing domain and the two surviving outer domains into the
    single phase ``phase`` (requires the outer phases to agree, i.e. pure
    annihilation).
    """

    key: Tuple[Tuple[int, int], Tuple[int, int], int, int, int]
    lag: int
    outcome: Tuple[str, int]
    certificate: Dict[str, object]

    def describe(self) -> Dict[str, object]:
        return {
            "left_type": list(self.key[0]),
            "right_type": list(self.key[1]),
            "left_y": self.key[2],
            "right_y": self.key[3],
            "domain_length_at_onset": self.key[4],
            "lag": self.lag,
            "outcome_kind": self.outcome[0],
            "outcome_value": self.outcome[1],
            "certificate": self.certificate,
        }


class RewriteTable:
    """Table of exactly certified collision rewrites keyed by onset state."""

    def __init__(self) -> None:
        self.entries: Dict[Tuple, RewriteEntry] = {}

    def add(self, entry: RewriteEntry) -> None:
        if entry.key in self.entries:
            raise ValueError(f"duplicate rewrite entry key: {entry.key}")
        self.entries[entry.key] = entry

    def lookup(
        self,
        left_type: Tuple[int, int],
        right_type: Tuple[int, int],
        left_y: int,
        right_y: int,
        domain_length: int,
    ) -> Optional[RewriteEntry]:
        return self.entries.get(
            (left_type, right_type, left_y, right_y, domain_length)
        )


# ---------------------------------------------------------------------------
# Row reconstruction and canonical cut extraction
# ---------------------------------------------------------------------------


def row_from_configuration(
    orbit: core.VacuumOrbit, config: DomainConfiguration, t: int
) -> int:
    """Exact full-row reconstruction from a domain configuration at time ``t``."""
    n = config.ring_n
    if not config.cuts:
        if config.uniform_phase is None:
            raise SimulationFailure("phase_mismatch", "empty configuration")
        return orbit.phase_row(n, t, config.uniform_phase)
    cuts = sorted(config.cuts, key=lambda c: c.pos)
    k = len(cuts)
    row = 0
    for idx in range(k):
        cur = cuts[idx]
        nxt = cuts[(idx + 1) % k]
        start = cur.pos % n
        end = nxt.pos % n
        length = (end - start) % n
        pattern = orbit.phase_pattern(t, cur.b)
        for off in range(length):
            i = (start + off) % n
            if (pattern >> (i % orbit.p)) & 1:
                row |= 1 << i
    return row


def canonical_two_phase_cuts(
    orbit: core.VacuumOrbit, row: int, t: int, a: int, b: int, n: int
) -> Optional[Tuple[int, int]]:
    """Exact canonical cuts of a two-domain row (phase ``a`` block inside ``b``).

    Returns ``(c1, c2)`` with phase ``a`` on ``[c1, c2)`` and phase ``b``
    elsewhere, choosing the smallest admissible cut of each boundary.  Returns
    ``None`` when the row is not an exact two-phase piecewise row.
    """
    bg_a = orbit.phase_row(n, t, a)
    bg_b = orbit.phase_row(n, t, b)
    only_a: List[int] = []
    only_b: List[int] = []
    for i in range(n):
        bit = (row >> i) & 1
        match_a = bit == ((bg_a >> i) & 1)
        match_b = bit == ((bg_b >> i) & 1)
        if match_a and not match_b:
            only_a.append(i)
        elif match_b and not match_a:
            only_b.append(i)
        elif not match_a and not match_b:
            return None
    if not only_a or not only_b:
        return None
    # Filtered cyclic order: deleting cells that match both backgrounds (which
    # may belong to either side), the remaining cells must be one contiguous
    # run of only-a cells followed by one contiguous run of only-b cells.
    seq: List[Tuple[int, str]] = []
    for i in range(n):
        bit = (row >> i) & 1
        match_a = bit == ((bg_a >> i) & 1)
        match_b = bit == ((bg_b >> i) & 1)
        if match_a and not match_b:
            seq.append((i, "A"))
        elif match_b and not match_a:
            seq.append((i, "B"))
        elif not match_a and not match_b:
            return None
    if not seq:
        return None
    k = len(seq)
    starts = [
        t for t in range(k) if seq[t][1] == "A" and seq[t - 1][1] == "B"
    ]
    if len(starts) != 1:
        return None
    s = starts[0]
    rot = seq[s:] + seq[:s]
    count_a = sum(1 for _, cls in rot if cls == "A")
    if count_a == 0 or count_a == k:
        return None
    if any(cls != "A" for _, cls in rot[:count_a]):
        return None
    if any(cls != "B" for _, cls in rot[count_a:]):
        return None
    a_end = rot[count_a - 1][0]
    b_end = rot[-1][0]
    c1 = (b_end + 1) % n
    c2 = (a_end + 1) % n
    return (c1, c2)


# ---------------------------------------------------------------------------
# Exact collision-time search
# ---------------------------------------------------------------------------


def pair_collision_time(
    catalog: WallCatalog,
    left: Cut,
    right: Cut,
    domain_length: int,
    contact_cap: int,
    scan_cap: int = SIM_CAPS["max_period_scan"],
) -> Optional[int]:
    """Earliest offset ``k >= 0`` with enclosed domain length ``<= contact_cap``.

    The alignment pair ``(y_left, y_right)`` evolves deterministically and
    periodically, so exact cycle detection decides the question.  Returns
    ``None`` when no such time exists.  Trajectories that meet an uncertified
    alignment also return ``None``; the caller reports that separately.
    """
    if domain_length <= contact_cap:
        return 0
    cur_l, cur_r = left.y, right.y
    length = domain_length
    seen: Dict[Tuple[int, int], Tuple[int, int]] = {}
    history: List[int] = []
    t = 0
    steps = 0
    while True:
        key = (cur_l, cur_r)
        if key in seen:
            t0, len0 = seen[key]
            period = t - t0
            drift = length - len0
            if drift >= 0:
                return None  # the minimum length was already visited
            cycle_lengths = history[t0:t]
            min_delta = min(v - len0 for v in cycle_lengths)
            need = (len0 + min_delta) - contact_cap
            k = 0 if need <= 0 else (need + (-drift) - 1) // (-drift)
            length = len0 + k * drift
            t = t0 + k * period
            cur_l, cur_r = key
            seen = {}
            history = []
            continue
        if length <= contact_cap:
            return t
        seen[key] = (t, length)
        history.append(length)
        step_l = catalog.step(left.a, left.b, cur_l)
        step_r = catalog.step(right.a, right.b, cur_r)
        if step_l is None or step_r is None:
            return None
        length += step_r[0] - step_l[0]
        cur_l, cur_r = step_l[1], step_r[1]
        t += 1
        steps += 1
        if steps > scan_cap * (catalog.orbit.p * catalog.orbit.p):
            raise SimulationFailure(
                "cap_exceeded", "collision search exceeded the declared scan cap"
            )


# ---------------------------------------------------------------------------
# Simulator
# ---------------------------------------------------------------------------


@dataclass
class FreeSegment:
    t_start: int
    t_end: int  # exclusive
    config: DomainConfiguration


@dataclass
class CollisionEvent:
    t_onset: int
    t_react: int
    left_type: Tuple[int, int]
    right_type: Tuple[int, int]
    left_y: int
    right_y: int
    domain_length_at_onset: int
    domain_phase: int
    outcome: Tuple[str, int]
    lag: int


@dataclass
class SimulationResult:
    ring_n: int
    horizon: int
    t0: int
    free_segments: List[FreeSegment] = field(default_factory=list)
    collision_events: List[CollisionEvent] = field(default_factory=list)
    windows: List[Tuple[int, int]] = field(default_factory=list)
    counters: Dict[str, int] = field(default_factory=dict)
    final_config: Optional[DomainConfiguration] = None
    final_time: Optional[int] = None

    def window_at(self, t: int) -> Optional[Tuple[int, int]]:
        for a, b in self.windows:
            if a <= t < b:
                return (a, b)
        return None

    def segment_at(self, t: int) -> Optional[FreeSegment]:
        for seg in self.free_segments:
            if seg.t_start <= t < seg.t_end:
                return seg
        return None


class DomainSimulator:
    """Event-driven domain/interface simulator using certified kinematics only."""

    def __init__(
        self,
        catalog: WallCatalog,
        rewrite_table: RewriteTable,
        caps: Optional[Dict[str, int]] = None,
    ) -> None:
        self.catalog = catalog
        self.orbit = catalog.orbit
        self.rewrites = rewrite_table
        self.caps = dict(SIM_CAPS)
        if caps:
            self.caps.update(caps)
        self.counters = core.Counters()

    # -- state utilities ---------------------------------------------------

    def validate_configuration(self, config: DomainConfiguration) -> None:
        p = self.orbit.p
        if config.ring_n % p != 0:
            raise SimulationFailure(
                "ring_alias", f"ring size {config.ring_n} is not a multiple of p={p}"
            )
        if len(config.cuts) > self.caps["max_cuts"]:
            raise SimulationFailure(
                "cap_exceeded", f"{len(config.cuts)} cuts exceed max_cuts"
            )
        if not config.cuts:
            if config.uniform_phase is None:
                raise SimulationFailure("phase_mismatch", "no cuts and no phase")
            return
        k = len(config.cuts)
        lengths = config.domain_lengths()
        for idx in range(k):
            cur = config.cuts[idx]
            nxt = config.cuts[(idx + 1) % k]
            if cur.b != nxt.a:
                raise SimulationFailure(
                    "phase_mismatch",
                    f"cut {cur.spec()} does not connect to {nxt.spec()}",
                )
            if self.catalog.certificate(cur.a, cur.b, cur.y) is None:
                raise SimulationFailure(
                    "uncatalogued_interface",
                    f"cut type {cur.spec()} alignment y={cur.y} is not certified",
                )
            if lengths[idx] < self.caps["min_domain_len"]:
                raise SimulationFailure(
                    "domain_too_small",
                    f"domain after {cur.spec()} has length {lengths[idx]} < "
                    f"min_domain_len={self.caps['min_domain_len']}",
                )

    def advance_configuration(
        self, config: DomainConfiguration, steps: int
    ) -> DomainConfiguration:
        """Advance every cut by its certified schedule ``steps`` time steps."""
        if not config.cuts or steps == 0:
            return config
        self.counters.add("cut_advances", len(config.cuts) * steps)
        cuts: List[Cut] = []
        for cut in config.cuts:
            adv = self.catalog.advance(cut.a, cut.b, cut.y, steps)
            if adv is None:
                raise SimulationFailure(
                    "uncertified_transition",
                    f"cut {cut.spec()} from y={cut.y} meets an uncertified "
                    f"alignment within {steps} steps",
                )
            disp, y_after = adv
            cuts.append(
                Cut(
                    a=cut.a,
                    b=cut.b,
                    y=y_after,
                    pos=(cut.pos + disp) % config.ring_n,
                )
            )
        return DomainConfiguration(
            cuts=tuple(cuts), uniform_phase=None, ring_n=config.ring_n
        )

    # -- event search ------------------------------------------------------

    def _earliest_onset(
        self,
        config: DomainConfiguration,
        t_now: int,
        horizon: int,
        exclude: Sequence[int] = (),
    ) -> Optional[Tuple[int, int]]:
        """Earliest onset ``(t_onset, pair_index)`` with ``t_onset <= horizon``.

        Pair indices in ``exclude`` are ignored (used for the isolation check of
        the pair that is already reacting).
        """
        if not config.cuts:
            return None
        k = len(config.cuts)
        lengths = config.domain_lengths()
        best: Optional[Tuple[int, int]] = None
        for idx in range(k):
            if idx in exclude:
                continue
            left = config.cuts[idx]
            right = config.cuts[(idx + 1) % k]
            self.counters.add("pair_schedules", 1)
            off = pair_collision_time(
                self.catalog,
                left,
                right,
                lengths[idx],
                self.caps["contact_cap"],
                self.caps["max_period_scan"],
            )
            if off is None:
                continue
            t_onset = t_now + off
            if t_onset > horizon:
                continue
            if best is None or t_onset < best[0]:
                best = (t_onset, idx)
        return best

    # -- main loop ---------------------------------------------------------

    def run(
        self, config: DomainConfiguration, t0: int, horizon: int
    ) -> SimulationResult:
        """Event-driven simulation on ``[t0, horizon]`` with no lattice steps."""
        self.validate_configuration(config)
        result = SimulationResult(ring_n=config.ring_n, horizon=horizon, t0=t0)
        t = t0
        cur = config
        events = 0
        while True:
            onset = self._earliest_onset(cur, t, horizon)
            if onset is None:
                result.free_segments.append(
                    FreeSegment(t_start=t, t_end=horizon + 1, config=cur)
                )
                break
            t_onset, idx = onset
            if t_onset > t:
                result.free_segments.append(
                    FreeSegment(t_start=t, t_end=t_onset, config=cur)
                )
            onset_config = self.advance_configuration(cur, t_onset - t)
            k = len(onset_config.cuts)
            left = onset_config.cuts[idx % k]
            right = onset_config.cuts[(idx % k + 1) % k]
            length_now = (right.pos - left.pos) % onset_config.ring_n
            entry = self.rewrites.lookup(
                left.spec(), right.spec(), left.y, right.y, length_now
            )
            self.counters.add("rewrite_lookups", 1)
            if entry is None:
                raise SimulationFailure(
                    "uncatalogued_collision",
                    f"no certified rewrite for onset at t={t_onset}: "
                    f"{left.spec()} y={left.y} then {right.spec()} y={right.y} "
                    f"with domain length {length_now}",
                )
            if events + 1 > self.caps["max_events"]:
                raise SimulationFailure("cap_exceeded", "event count exceeds cap")
            t_react = t_onset + entry.lag
            if t_react > horizon:
                result.windows.append((t_onset, horizon + 1))
                break
            # isolation: no other onset inside [t_onset+1, t_react)
            if t_react - 1 >= t_onset + 1:
                other = self._earliest_onset(
                    onset_config, t_onset + 1, t_react - 1, exclude=(idx % k,)
                )
                if other is not None:
                    raise SimulationFailure(
                        "overlapping_collisions",
                        f"second onset at t={other[0]} inside window "
                        f"[{t_onset},{t_react})",
                    )
            result.windows.append((t_onset, t_react))
            result.collision_events.append(
                CollisionEvent(
                    t_onset=t_onset,
                    t_react=t_react,
                    left_type=left.spec(),
                    right_type=right.spec(),
                    left_y=left.y,
                    right_y=right.y,
                    domain_length_at_onset=length_now,
                    domain_phase=left.b,
                    outcome=entry.outcome,
                    lag=entry.lag,
                )
            )
            self.counters.add("events", 1)
            events += 1
            advanced = self.advance_configuration(onset_config, entry.lag)
            remaining = tuple(
                advanced.cuts[i]
                for i in range(len(advanced.cuts))
                if i not in (idx % k, (idx % k + 1) % k)
            )
            if entry.outcome[0] != "merge":
                raise SimulationFailure(
                    "uncatalogued_collision", f"unknown outcome {entry.outcome}"
                )
            if remaining:
                cur = DomainConfiguration(
                    cuts=remaining, uniform_phase=None, ring_n=onset_config.ring_n
                )
            else:
                cur = DomainConfiguration(
                    cuts=(),
                    uniform_phase=entry.outcome[1],
                    ring_n=onset_config.ring_n,
                )
            self.validate_configuration(cur)
            t = t_react
            if t > horizon:
                break
        result.final_config = cur
        result.final_time = t
        result.counters = self.counters.snapshot()
        return result

    # -- queries -----------------------------------------------------------

    def row_at(self, result: SimulationResult, t: int) -> int:
        """Exact predicted row at time ``t`` (declared free segments only)."""
        window = result.window_at(t)
        if window is not None:
            raise SimulationFailure(
                "time_inside_collision_window",
                f"t={t} lies inside the collision window {window}",
            )
        seg = result.segment_at(t)
        if seg is None:
            raise SimulationFailure(
                "cap_exceeded", f"t={t} is outside the simulated horizon"
            )
        config = self.advance_configuration(seg.config, t - seg.t_start)
        self.counters.add("row_reconstructions", 1)
        return row_from_configuration(self.orbit, config, t)
