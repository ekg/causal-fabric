"""Event-interface core for Round 7B lane 2 (observation/control interfaces).

Every object here is a finite deterministic event machine with no global
layer/time index in its transition function.  A synchronous CA block update
is triggered by an explicit ``TICK(b)`` input event (the boundary symbol ``b``
travels on the interface); sensors are ``READ(i)`` request events with
``VALUE(i,v)`` response events; actuators are ``WRITE(i,v)`` events that
override the next block state; feedback is the composition of a region output
event ``END(e)`` with an environment transducer that emits the next ``TICK``
event.  An explicit ``PHASE(t)`` input event is the optional clock port.

Horizon is the number of ``TICK`` events (event count), never a wall-clock
duration.  The physical event trace, the observed event trace after an
observation restriction, and the separate read/write/tick/clock counts are
recorded explicitly.  No wall-clock field enters the transition semantics.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import product
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

ALPHABET: Tuple[int, ...] = (0, 1, 2, 3)
BLOCK_ALPHABET = ALPHABET


class ProtocolError(ValueError):
    """Raised when a declared interface restriction is violated."""


# ---------------------------------------------------------------------------
# Exact block and ring CA conventions
# ---------------------------------------------------------------------------


def rule_bit(rule: int, left: int, center: int, right: int) -> int:
    """``f_r(l,c,h) = (r >> (4*l + 2*c + h)) & 1``."""
    return (int(rule) >> (4 * int(left) + 2 * int(center) + int(right))) & 1


def normalize_rules(rules, w: int) -> Tuple[int, ...]:
    if isinstance(rules, int):
        return (int(rules),) * w
    rules_t = tuple(int(r) for r in rules)
    if len(rules_t) != w:
        raise ValueError(f"expected {w} cell rules, got {len(rules_t)}")
    for r in rules_t:
        if not 0 <= r <= 255:
            raise ValueError(f"rule out of range 0..255: {r}")
    return rules_t


def block_step(rules, w: int, x: int, b: int) -> int:
    """One synchronous block update under boundary pair ``b = 2*L + R``."""
    rules_t = normalize_rules(rules, w)
    if not 0 <= b <= 3:
        raise ValueError(f"boundary pair must be in 0..3: {b}")
    left_boundary = (b >> 1) & 1
    right_boundary = b & 1
    out = 0
    for i in range(w):
        left = left_boundary if i == 0 else ((x >> (i - 1)) & 1)
        center = (x >> i) & 1
        right = right_boundary if i == w - 1 else ((x >> (i + 1)) & 1)
        out |= rule_bit(rules_t[i], left, center, right) << i
    return out


def endpoints_code(x: int, w: int) -> int:
    """Endpoint pair encoded as ``2*x_0 + x_{w-1}``."""
    return ((x & 1) << 1) | ((x >> (w - 1)) & 1)


def project_cells(x: int, mask: int) -> int:
    """Packed bits of ``x`` on the cells selected by ``mask`` in increasing order."""
    out = 0
    pos = 0
    i = 0
    m = int(mask)
    while m:
        if m & 1:
            if (x >> i) & 1:
                out |= 1 << pos
            pos += 1
        i += 1
        m >>= 1
    return out


def expand_override(mask: int, pattern: int) -> int:
    """Expand a compact control pattern on the cells of ``mask`` into a block mask."""
    out = 0
    pos = 0
    i = 0
    m = int(mask)
    while m:
        if m & 1:
            if (pattern >> pos) & 1:
                out |= 1 << i
            pos += 1
        i += 1
        m >>= 1
    return out


def pin_step(rules, w: int, x: int, b: int, actuator_mask: int, override_pattern: int) -> int:
    """Local block update followed by next-state override on actuator pins."""
    y = block_step(rules, w, x, b)
    if actuator_mask == 0:
        return y
    override = expand_override(actuator_mask, override_pattern)
    return (y & ~actuator_mask) | (override & actuator_mask)


def ceil_log2(n: int) -> int:
    if n < 1:
        raise ValueError("ceil_log2 expects n >= 1")
    return 0 if n == 1 else (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Ring feedback environment expressed with endpoint events only
# ---------------------------------------------------------------------------


def ring_step(cell_rules: Sequence[int], g: int) -> int:
    """One synchronous step of an N-cell periodic ring, bit i = cell i."""
    rules_t = tuple(int(r) for r in cell_rules)
    N = len(rules_t)
    out = 0
    for i, r in enumerate(rules_t):
        left = (g >> ((i - 1) % N)) & 1
        center = (g >> i) & 1
        right = (g >> ((i + 1) % N)) & 1
        out |= rule_bit(r, left, center, right) << i
    return out


def ring_boundary_pair(q: int, m: int) -> int:
    """Boundary pair of a block at positions 0..w-1 adjacent to exterior state q.

    Exterior cells are positions ``w..N-1`` ordered increasingly, so bit ``m-1``
    of q is cell ``N-1`` (left neighbour of cell 0) and bit 0 is cell ``w``
    (right neighbour of cell ``w-1``).  For m = 1 both bits coincide, giving
    the classical ``{0, 3}`` pair alphabet.
    """
    if m < 1:
        raise ValueError("ring exterior must contain at least one cell")
    left = (q >> (m - 1)) & 1
    right = q & 1
    return (left << 1) | right


def ring_exterior_update(cell_rules: Sequence[int], w: int, e: int, q: int) -> int:
    """Update exterior cells using only the region endpoint event ``e`` and q.

    ``e = 2*x_0 + x_{w-1}``.  Exterior cells adjacent to the block read the two
    endpoint bits; all other exterior neighbours are read from ``q``.  This is
    exactly the exterior part of the global ring update, expressed without
    access to the block interior or to a layer index.
    """
    rules_t = tuple(int(r) for r in cell_rules)
    N = len(rules_t)
    m = N - w
    if m < 1 or w < 2:
        raise ValueError("need w >= 2 and m >= 1")
    x0 = (e >> 1) & 1
    xw1 = e & 1

    def bit_at(pos: int) -> int:
        if pos < w:
            if pos == 0:
                return x0
            if pos == w - 1:
                return xw1
            raise ValueError("endpoint event does not determine interior block cells")
        return (q >> (pos - w)) & 1

    out = 0
    for j in range(w, N):
        left = bit_at((j - 1) % N)
        center = (q >> (j - w)) & 1
        right = bit_at((j + 1) % N)
        out |= rule_bit(rules_t[j], left, center, right) << (j - w)
    return out


def ring_event_step(
    cell_rules: Sequence[int], w: int, x: int, q: int
) -> Tuple[int, int, int, int]:
    """One event round of the coupled ring feedback interface.

    Inputs are the block state x and exterior state q.  The region emits the
    endpoint event e(x); the environment emits the boundary TICK(b) event
    determined by q and updates q from (q, e(x)); the region updates x under b.
    Returns ``(x_next, q_next, b_emitted, e_emitted)``.
    """
    rules_t = tuple(int(r) for r in cell_rules)
    N = len(rules_t)
    m = N - w
    e = endpoints_code(x, w)
    b = ring_boundary_pair(q, m)
    x_next = block_step(rules_t[:w], w, x, b)
    q_next = ring_exterior_update(rules_t, w, e, q)
    return x_next, q_next, b, e


def verify_ring_event_protocol(
    cell_rules: Sequence[int], w: int, h: int,
    init_global: Optional[Iterable[int]] = None,
) -> dict:
    """Verify the event feedback environment equals the global periodic ring.

    Checks every declared global initial state for ``h`` rounds: boundary event,
    block state and exterior update must all equal the global ring evolution.
    """
    rules_t = tuple(int(r) for r in cell_rules)
    N = len(rules_t)
    if w < 2 or w >= N:
        raise ValueError("need 2 <= w < N")
    g0s = range(1 << N) if init_global is None else sorted(int(g) for g in init_global)
    checks = 0
    mismatches = 0
    for g0 in g0s:
        g = g0
        x = g0 & ((1 << w) - 1)
        q = g0 >> w
        for _ in range(h):
            e = endpoints_code(x, w)
            b_global = ((g >> (N - 1)) & 1) << 1 | ((g >> w) & 1)
            g_next = ring_step(rules_t, g)
            x_global_next = g_next & ((1 << w) - 1)
            q_global_next = g_next >> w
            x_next, q_next, b_event, e_event = ring_event_step(rules_t, w, x, q)
            checks += 1
            if (b_event != b_global or e_event != e or
                    x_next != x_global_next or q_next != q_global_next):
                mismatches += 1
            g = g_next
            x, q = x_next, q_next
    return {
        "ring_size": N,
        "block_width": w,
        "horizon": h,
        "initial_global_states": len(g0s),
        "checks": checks,
        "mismatches": mismatches,
    }


# ---------------------------------------------------------------------------
# Observation restriction and event recording
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ObservationRestriction:
    """Time-invariant observation restriction on interface output events.

    - ``visible_end``: whether the region's ``END(e)`` event reaches the observer.
    - ``end_map``: coarsening of endpoint event labels 0..3 to observable labels.
    - ``allowed_channels``: sensor READ channels allowed (None means all cells).
    - ``read_quota_per_epoch``: max READ events between two TICK events
      (None means unrestricted).  This is an event-count restriction, not a
      wall-clock rate.
    """

    visible_end: bool = True
    end_map: Tuple[int, int, int, int] = (0, 1, 2, 3)
    allowed_channels: Optional[Tuple[int, ...]] = None
    read_quota_per_epoch: Optional[int] = None

    def __post_init__(self) -> None:
        if len(self.end_map) != 4:
            raise ValueError("end_map must have 4 entries")
        if self.read_quota_per_epoch is not None and self.read_quota_per_epoch < 0:
            raise ValueError("read_quota_per_epoch must be nonnegative or None")

    def allows_channel(self, cell: int, w: int) -> bool:
        if not 0 <= cell < w:
            return False
        if self.allowed_channels is None:
            return True
        return cell in self.allowed_channels

    def end_label(self, endpoint_code: int) -> Optional[int]:
        if not self.visible_end:
            return None
        return int(self.end_map[endpoint_code])


DEFAULT_RESTRICTION = ObservationRestriction()
HIDDEN_END_RESTRICTION = ObservationRestriction(visible_end=False)


def filter_output_event(event: Tuple, restriction: ObservationRestriction) -> Optional[Tuple]:
    """Return the observer-visible output label, or None if the event is hidden."""
    kind = event[0]
    if kind == "END":
        label = restriction.end_label(int(event[1]))
        if label is None:
            return None
        return ("END", label)
    if kind == "VALUE":
        return event
    raise ValueError(f"unexpected output event {event!r}")


def read_event(cell: int) -> Tuple:
    return ("READ", int(cell))


def write_event(cell: int, value: int) -> Tuple:
    return ("WRITE", int(cell), int(value))


def ready_event() -> Tuple:
    return ("READY",)


def tick_event(b: int) -> Tuple:
    return ("TICK", int(b))


def phase_event(t: int) -> Tuple:
    return ("PHASE", int(t))


def end_event(e: int) -> Tuple:
    return ("END", int(e))


def value_event(cell: int, value: int) -> Tuple:
    return ("VALUE", int(cell), int(value))


@dataclass(frozen=True)
class EventRunRecord:
    x0: int
    horizon_ticks: int
    states: Tuple[int, ...]
    endpoint_events: Tuple[int, ...]
    physical_input_events: Tuple[Tuple, ...]
    physical_output_events: Tuple[Tuple, ...]
    observed_output_events: Tuple[Tuple, ...]
    reads: int
    writes: int
    ready_events: int
    clock_events: int
    physical_event_count: int
    observed_event_count: int
    sensor_channels: Tuple[int, ...]
    actuator_channels: Tuple[int, ...]
    wallclock_modeled: bool = False

    def as_dict(self) -> dict:
        return {
            "x0": self.x0,
            "horizon_ticks": self.horizon_ticks,
            "states": list(self.states),
            "endpoint_events": list(self.endpoint_events),
            "physical_event_count": self.physical_event_count,
            "observed_event_count": self.observed_event_count,
            "reads": self.reads,
            "writes": self.writes,
            "ready_events": self.ready_events,
            "clock_events": self.clock_events,
            "sensor_channels": list(self.sensor_channels),
            "actuator_channels": list(self.actuator_channels),
            "observed_output_events": [list(e) for e in self.observed_output_events],
            "wallclock_modeled": self.wallclock_modeled,
        }


def simulate_event_protocol(
    rules,
    w: int,
    x0: int,
    h: int,
    epoch_actions: Sequence[Sequence[Tuple]],
    boundary_word: Sequence[int],
    actuator_mask: int = 0,
    restriction: ObservationRestriction = DEFAULT_RESTRICTION,
    actuator_channels_declared: Optional[Tuple[int, ...]] = None,
) -> EventRunRecord:
    """Run the declared event protocol for ``h`` TICK events.

    ``epoch_actions`` has length ``h + 1`` (or ``h`` meaning empty terminal
    actions).  Actions at epoch ``t < h`` are READ/WRITE events before the
    READY/TICK pair; actions at epoch ``h`` may only be READ events.  A write
    to a cell outside ``actuator_mask`` or a read outside the restriction is a
    protocol error.  Pending writes override the next block state and are
    cleared by TICK.
    """
    rules_t = normalize_rules(rules, w)
    if not 0 <= x0 < (1 << w):
        raise ValueError("x0 out of block state range")
    if len(boundary_word) != h:
        raise ValueError("boundary_word length must equal horizon")
    if len(epoch_actions) == h:
        epoch_actions = list(epoch_actions) + [[]]
    if len(epoch_actions) != h + 1:
        raise ValueError("epoch_actions must have length h or h+1")
    if actuator_channels_declared is None:
        actuator_channels_declared = tuple(i for i in range(w) if (actuator_mask >> i) & 1)

    x = int(x0)
    pending_mask = 0
    pending_value = 0
    physical_inputs: List[Tuple] = []
    physical_outputs: List[Tuple] = []
    observed_outputs: List[Tuple] = []
    states = [x]
    endpoint_events = [endpoints_code(x, w)]

    def emit_output(event: Tuple) -> None:
        physical_outputs.append(event)
        observed = filter_output_event(event, restriction)
        if observed is not None:
            observed_outputs.append(observed)

    emit_output(end_event(endpoint_events[-1]))

    reads = 0
    writes = 0
    ready_count = 0
    clock_events = 0
    sensor_channels = set()
    actuator_channels = set()

    for t in range(h):
        reads_this_epoch = 0
        for ev in epoch_actions[t]:
            if not ev:
                continue
            kind = ev[0]
            if kind == "READ":
                cell = int(ev[1])
                if not restriction.allows_channel(cell, w):
                    raise ProtocolError(f"READ on disallowed channel {cell} at epoch {t}")
                if restriction.read_quota_per_epoch is not None:
                    if reads_this_epoch >= restriction.read_quota_per_epoch:
                        raise ProtocolError(f"READ quota exceeded at epoch {t}")
                reads_this_epoch += 1
                physical_inputs.append(read_event(cell))
                reads += 1
                sensor_channels.add(cell)
                v = (x >> cell) & 1
                emit_output(value_event(cell, v))
            elif kind == "WRITE":
                cell, value = int(ev[1]), int(ev[2])
                if not ((actuator_mask >> cell) & 1):
                    raise ProtocolError(f"WRITE on non-actuator channel {cell}")
                if not 0 <= value <= 1:
                    raise ProtocolError("WRITE value must be 0 or 1")
                physical_inputs.append(write_event(cell, value))
                writes += 1
                actuator_channels.add(cell)
                pending_mask |= 1 << cell
                if value:
                    pending_value |= 1 << cell
                else:
                    pending_value &= ~(1 << cell)
            elif kind == "PHASE":
                physical_inputs.append(phase_event(int(ev[1])))
                clock_events += 1
            else:
                raise ProtocolError(f"unexpected action event at epoch {t}: {ev!r}")
        # Handshake and explicit tick event.
        physical_inputs.append(ready_event())
        ready_count += 1
        b = int(boundary_word[t])
        if b not in ALPHABET:
            raise ProtocolError(f"boundary event out of alphabet: {b}")
        physical_inputs.append(tick_event(b))
        y = block_step(rules_t, w, x, b)
        if pending_mask:
            y = (y & ~pending_mask) | (pending_value & pending_mask)
        pending_mask = 0
        pending_value = 0
        x = y
        states.append(x)
        e = endpoints_code(x, w)
        endpoint_events.append(e)
        emit_output(end_event(e))

    # Terminal epoch: READ events only, no TICK/READY.
    reads_this_epoch = 0
    for ev in epoch_actions[h]:
        if not ev:
            continue
        if ev[0] != "READ":
            raise ProtocolError(f"terminal epoch only accepts READ events: {ev!r}")
        cell = int(ev[1])
        if not restriction.allows_channel(cell, w):
            raise ProtocolError(f"READ on disallowed channel {cell} at terminal epoch")
        if restriction.read_quota_per_epoch is not None:
            if reads_this_epoch >= restriction.read_quota_per_epoch:
                raise ProtocolError("READ quota exceeded at terminal epoch")
        reads_this_epoch += 1
        physical_inputs.append(read_event(cell))
        reads += 1
        sensor_channels.add(cell)
        v = (x >> cell) & 1
        emit_output(value_event(cell, v))

    return EventRunRecord(
        x0=int(x0),
        horizon_ticks=h,
        states=tuple(states),
        endpoint_events=tuple(endpoint_events),
        physical_input_events=tuple(physical_inputs),
        physical_output_events=tuple(physical_outputs),
        observed_output_events=tuple(observed_outputs),
        reads=reads,
        writes=writes,
        ready_events=ready_count,
        clock_events=clock_events,
        physical_event_count=len(physical_inputs) + len(physical_outputs),
        observed_event_count=len(observed_outputs),
        sensor_channels=tuple(sorted(sensor_channels)),
        actuator_channels=tuple(sorted(actuator_channels)),
    )


def assign_wallclock_durations(record: EventRunRecord, durations: Sequence[int]) -> dict:
    """Attach arbitrary positive per-event durations without changing behavior.

    The event interface has no duration semantics: for any duration assignment
    of the physical event trace (positive integers), the observed output event
    sequence and the tick horizon are unchanged.  Two traces with different
    total duration are behaviorally identical, separating wall-clock time from
    event count/horizon.
    """
    if len(durations) != record.physical_event_count:
        raise ValueError("need one duration per physical event")
    if any(int(d) <= 0 for d in durations):
        raise ValueError("durations must be positive")
    return {
        "total_wallclock": sum(int(d) for d in durations),
        "horizon_ticks": record.horizon_ticks,
        "physical_event_count": record.physical_event_count,
        "observed_output_events": [list(e) for e in record.observed_output_events],
        "behavior_depends_on_durations": False,
    }


# ---------------------------------------------------------------------------
# Deterministic trajectory pools for observation/query tasks
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Trajectory:
    x0: int
    states: Tuple[int, ...]
    endpoints: Tuple[int, ...]
    boundary_word: Optional[Tuple[int, ...]] = None
    global0: Optional[int] = None


def _make_trajectory(
    rules, w: int, x0: int, h: int, boundary_word: Tuple[int, ...],
    global0: Optional[int] = None,
) -> Trajectory:
    rules_t = normalize_rules(rules, w)
    x = int(x0)
    xs = [x]
    for b in boundary_word:
        x = block_step(rules_t, w, x, b)
        xs.append(x)
    return Trajectory(
        x0=int(x0),
        states=tuple(xs),
        endpoints=tuple(endpoints_code(v, w) for v in xs),
        boundary_word=boundary_word,
        global0=global0,
    )


def free_trajectories(
    rules, w: int, h: int, init_states: Optional[Iterable[int]] = None
) -> List[Trajectory]:
    """All block trajectories over X0 and every length-h boundary word."""
    rules_t = normalize_rules(rules, w)
    xs0 = range(1 << w) if init_states is None else sorted(int(x) for x in init_states)
    out: List[Trajectory] = []
    for x0 in xs0:
        for word in product(ALPHABET, repeat=h):
            out.append(_make_trajectory(rules_t, w, x0, h, tuple(word)))
    return out


def fixed_trajectories(
    rules, w: int, h: int, b: int,
    init_states: Optional[Iterable[int]] = None,
) -> List[Trajectory]:
    b = int(b)
    if b not in ALPHABET:
        raise ValueError("fixed boundary must be in 0..3")
    rules_t = normalize_rules(rules, w)
    xs0 = range(1 << w) if init_states is None else sorted(int(x) for x in init_states)
    return [
        _make_trajectory(rules_t, w, x0, h, (b,) * h)
        for x0 in xs0
    ]


def ring_trajectories(
    cell_rules: Sequence[int], w: int, h: int,
    init_global: Optional[Iterable[int]] = None,
) -> List[Trajectory]:
    """All coupled ring block trajectories from declared global initial states."""
    rules_t = tuple(int(r) for r in cell_rules)
    N = len(rules_t)
    if w < 2 or w >= N:
        raise ValueError("need 2 <= w < N")
    g0s = range(1 << N) if init_global is None else sorted(int(g) for g in init_global)
    out: List[Trajectory] = []
    for g0 in g0s:
        g = g0
        xs = []
        bs = []
        for t in range(h + 1):
            xs.append(g & ((1 << w) - 1))
            if t < h:
                bs.append(ring_boundary_pair(g >> w, N - w))
                g = ring_step(rules_t, g)
        out.append(Trajectory(
            x0=xs[0],
            states=tuple(xs),
            endpoints=tuple(endpoints_code(v, w) for v in xs),
            boundary_word=tuple(bs),
            global0=g0,
        ))
    return out


def trajectory_labels(
    trajectories: Sequence[Trajectory], task: str = "identify_initial",
    target_fn: Optional[Callable[[Trajectory], int]] = None,
) -> Tuple[int, ...]:
    if target_fn is not None:
        return tuple(int(target_fn(tr)) for tr in trajectories)
    if task == "identify_initial":
        return tuple(tr.x0 for tr in trajectories)
    if task == "identify_final":
        return tuple(tr.states[-1] for tr in trajectories)
    raise ValueError(f"unknown task {task!r}")
