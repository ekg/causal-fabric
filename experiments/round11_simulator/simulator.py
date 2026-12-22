"""Event-driven emergent-object simulator (no intervening lattice rows).

The simulator evolves only particle records ``(species_id, phase, frame_pos)``
on a declared Stage-A background.  Between events every particle follows its
exact ballistic integer schedule.  The next collision is scheduled exactly from
the compiled reaction-table onset conditions; at the scheduled onset the
incoming pair is replaced by the table's outgoing particle state(s) at a
declared reaction time ``t_react = onset + settle_lag``.  Unresolved or
uncatalogued collisions, overlapping collision windows, ring-wrap aliasing and
declared-cap violations raise :class:`DeclarativeFailure` (never a silent
fallback to lattice simulation).

This module imports no lattice stepping function.  Direct CA verification lives
in :mod:`experiments.round11_simulator.direct_ca` and
:mod:`experiments.round11_simulator.trace_checker`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from .catalog import Background, Dataset, ReactionEntry


class DeclarativeFailure(Exception):
    """Structured declarative failure raised when a reproduction hypothesis fails."""

    def __init__(self, code: str, message: str, detail: Optional[Dict] = None):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.detail = detail or {}

    def as_dict(self) -> Dict[str, object]:
        return {"code": self.code, "message": self.message, "detail": self.detail}


@dataclass(frozen=True)
class Particle:
    species_id: str
    phase: int
    frame_pos: int


@dataclass(frozen=True)
class Segment:
    """Free ballistic validity on inclusive time interval ``[t_start, t_end]``."""

    t_start: int
    t_end: int
    particles: Tuple[Particle, ...]


@dataclass
class SimulationResult:
    dataset_key: str
    rule: int
    n: int
    horizon: int
    initial_particles: Tuple[Dict[str, object], ...]
    segments: List[Segment]
    events: List[Dict[str, object]]
    windows: List[Tuple[int, int]]
    cost: Dict[str, int]
    caps: Dict[str, int]
    background: Background

    def is_in_window(self, t: int) -> bool:
        for onset, react in self.windows:
            if onset <= t < react:
                return True
        return False

    def state_at(self, t: int, dataset: Dataset) -> Tuple[Particle, ...]:
        """Particle states at integer time ``t`` (frame coordinates, mod N)."""
        if not 0 <= t <= self.horizon:
            raise DeclarativeFailure("time_out_of_range", f"t={t} not in [0, {self.horizon}]")
        if self.is_in_window(t):
            raise DeclarativeFailure(
                "time_inside_collision_window",
                f"t={t} lies inside an unresolved collision settling window",
                {"t": t, "windows": [list(w) for w in self.windows]},
            )
        for seg in self.segments:
            if seg.t_start <= t <= seg.t_end:
                out = []
                for p in seg.particles:
                    ph, pos = dataset.advance(p.species_id, p.phase, p.frame_pos, t - seg.t_start)
                    out.append(Particle(p.species_id, ph, pos % self.n))
                return tuple(out)
        raise DeclarativeFailure("time_not_covered", f"t={t} not covered by any free segment")

    def particle_list_at(self, t: int, dataset: Dataset) -> List[Dict[str, object]]:
        """Declared particle-list observable sorted by lab anchor."""
        particles = self.state_at(t, dataset)
        out = []
        n = self.n
        bg = self.background
        for p in particles:
            lab = bg.lab_anchor(p.frame_pos, t) % n
            out.append(
                {
                    "species_id": p.species_id,
                    "phase": int(p.phase),
                    "frame_pos_mod_N": int(p.frame_pos % n),
                    "lab_anchor_mod_N": int(lab),
                }
            )
        out.sort(key=lambda row: (row["lab_anchor_mod_N"], row["species_id"], row["phase"]))
        return out


@dataclass
class _Cost:
    events: int = 0
    pair_schedules: int = 0
    state_advances: int = 0
    reaction_lookups: int = 0
    segments: int = 0

    def as_dict(self) -> Dict[str, int]:
        return {
            "events": self.events,
            "pair_schedules": self.pair_schedules,
            "state_advances": self.state_advances,
            "reaction_lookups": self.reaction_lookups,
            "segments": self.segments,
        }


def _template_interval(
    dataset: Dataset, species_id: str, phase: int, frame_pos: int, n: int
) -> Tuple[int, int]:
    sp = dataset.species[species_id]
    anchor = frame_pos % n
    return anchor, anchor + max(sp.shapes[phase])


def _intervals_isolated(
    interval_a: Tuple[int, int], interval_b: Tuple[int, int], n: int
) -> bool:
    """True iff two circular intervals (inclusive, span < n) are disjoint."""
    fa, la = interval_a
    fb, lb = interval_b
    len_a = la - fa + 1
    len_b = lb - fb + 1
    if len_a >= n or len_b >= n:
        return False
    start_b = (fb - fa) % n
    end_b = start_b + len_b - 1
    return start_b >= len_a and end_b < n


def _support_overlap_pair(
    dataset: Dataset, particles: Sequence[Particle], n: int, expand: int = 0
) -> Optional[Tuple[int, int]]:
    intervals = []
    for p in particles:
        first, last = _template_interval(dataset, p.species_id, p.phase, p.frame_pos, n)
        intervals.append((first - expand, last + expand))
    for i in range(len(particles)):
        for j in range(i + 1, len(particles)):
            if not _intervals_isolated(intervals[i], intervals[j], n):
                return i, j
    return None


def _species_velocity_cmp(dataset: Dataset, a: str, b: str) -> int:
    sa, sb = dataset.species[a], dataset.species[b]
    left = sa.e * sb.q
    right = sb.e * sa.q
    return (left > right) - (left < right)


def _relative_displacement(dataset: Dataset, sid: str, phase: int, pos: int, dt: int) -> int:
    _, p2 = dataset.advance(sid, phase, pos, dt)
    return p2 - pos


def schedule_onset(
    dataset: Dataset,
    entry: ReactionEntry,
    sid_l: str,
    sid_r: str,
    t_now: int,
    ph_l: int,
    pos_l: int,
    ph_r: int,
    pos_r: int,
    n: int,
    cost: Optional[_Cost] = None,
) -> Optional[int]:
    """Exact earliest time ``t >= t_now`` at which the ordered pair reaches a
    compiled collision-onset condition and exact onset separation.

    Works in frame coordinates for pure-shift backgrounds and in lab coordinates
    (with background phase ``t mod L``) for general temporal cycles.  Returns
    ``None`` if the pair never reaches an onset condition (e.g. not approaching).
    """
    if cost is not None:
        cost.pair_schedules += 1
    d0 = (pos_r - pos_l) % n
    if d0 == 0:
        return None
    p = dataset.background.p
    pure = dataset.background.pure_shift
    P = dataset.pair_state_period(sid_l, sid_r)

    def rel_disp(dt: int) -> int:
        if cost is not None:
            cost.state_advances += 2
        return _relative_displacement(dataset, sid_r, ph_r, pos_r, dt) - _relative_displacement(
            dataset, sid_l, ph_l, pos_l, dt
        )

    dP = rel_disp(P)
    if dP >= 0:
        return None
    best: Optional[int] = None
    for dt in range(P):
        ph1, p1 = dataset.advance(sid_l, ph_l, pos_l, dt)
        ph2, p2 = dataset.advance(sid_r, ph_r, pos_r, dt)
        if cost is not None:
            cost.state_advances += 2
        d_here = d0 + rel_disp(dt)
        for cond in entry.onset_conditions:
            if pure:
                tph1, tr1, tph2, tr2, tsep = cond
            else:
                tmod, tph1, tr1, tph2, tr2, tsep = cond
                if (t_now + dt) % dataset.background.L != tmod:
                    continue
            if ph1 % dataset.species[sid_l].q != tph1:
                continue
            if p1 % p != tr1:
                continue
            if ph2 % dataset.species[sid_r].q != tph2:
                continue
            if p2 % p != tr2:
                continue
            num = tsep - d_here
            if num % dP:
                continue
            m = num // dP
            if m < 0:
                continue
            t = t_now + dt + m * P
            if best is None or t < best:
                best = t
    return best


def _check_species_caps(dataset: Dataset, particles: Sequence[Particle], caps: Dict[str, int]) -> None:
    if len(particles) > caps["max_particles"]:
        raise DeclarativeFailure(
            "cap_exceeded",
            f"particle count {len(particles)} exceeds max_particles={caps['max_particles']}",
            {"particle_count": len(particles), "cap": caps["max_particles"]},
        )
    for p in particles:
        if p.species_id not in dataset.species:
            raise DeclarativeFailure(
                "uncatalogued_species",
                f"species {p.species_id!r} is not in the compiled species catalogue",
                {"species_id": p.species_id},
            )
        sp = dataset.species[p.species_id]
        if sp.defect_width > caps["max_species_width"]:
            raise DeclarativeFailure(
                "cap_exceeded",
                f"species {p.species_id} width {sp.defect_width} exceeds "
                f"max_species_width={caps['max_species_width']}",
                {
                    "species_id": p.species_id,
                    "width": sp.defect_width,
                    "cap": caps["max_species_width"],
                },
            )


def _check_ring(dataset: Dataset, particles: Sequence[Particle], n: int, caps: Dict[str, int]) -> None:
    p = dataset.background.p
    if n <= 0 or n % p != 0:
        raise DeclarativeFailure(
            "boundary_inconsistent",
            f"ring size N={n} is not a positive multiple of background period p={p}",
            {"N": n, "p": p},
        )
    if n < caps["min_ring_size"]:
        code = "boundary_inconsistent" if n < p else "ring_wrap_aliasing"
        raise DeclarativeFailure(
            code,
            f"ring size N={n} is below declared min_ring_size={caps['min_ring_size']}",
            {"N": n, "min_ring_size": caps["min_ring_size"]},
        )
    for pcl in particles:
        sp = dataset.species[pcl.species_id]
        if sp.defect_width >= n:
            raise DeclarativeFailure(
                "ring_wrap_aliasing",
                f"species {pcl.species_id} width {sp.defect_width} >= N={n}; "
                "template aliases itself around the ring",
                {"species_id": pcl.species_id, "width": sp.defect_width, "N": n},
            )
        mask = core.template_mask(sp.shapes, pcl.phase, pcl.frame_pos % n, n)
        if mask.bit_count() != sp.sizes[pcl.phase]:
            raise DeclarativeFailure(
                "ring_wrap_aliasing",
                f"template of {pcl.species_id} phase {pcl.phase} aliases cells around N={n}",
                {
                    "species_id": pcl.species_id,
                    "phase": pcl.phase,
                    "expected_cells": sp.sizes[pcl.phase],
                    "actual_cells": mask.bit_count(),
                    "N": n,
                },
            )


def _check_initial_alignments(
    dataset: Dataset, config_particles: Sequence[Dict[str, object]], n: int
) -> List[Particle]:
    out: List[Particle] = []
    p = dataset.background.p
    for row in config_particles:
        sid = str(row["species_id"])
        if sid not in dataset.species:
            raise DeclarativeFailure(
                "uncatalogued_species",
                f"species {sid!r} is not in the compiled species catalogue",
                {"species_id": sid},
            )
        sp = dataset.species[sid]
        phase = int(row["phase"])
        lab_anchor = int(row["lab_anchor"])
        if not 0 <= phase < sp.q:
            raise DeclarativeFailure(
                "invalid_alignment",
                f"phase {phase} out of range for {sid} (q={sp.q})",
                {"species_id": sid, "phase": phase},
            )
        residue = lab_anchor % p
        if (phase, residue) not in sp.alignments:
            raise DeclarativeFailure(
                "invalid_alignment",
                f"initial (phase,anchor_residue)=({phase},{residue}) is not a valid alignment for {sid}",
                {"species_id": sid, "phase": phase, "anchor_residue": residue},
            )
        frame_pos = dataset.background.frame_anchor(lab_anchor, 0)
        out.append(Particle(sid, phase, frame_pos % n))
    return out


def _find_uncatalogued_contact(
    dataset: Dataset,
    sid_l: str,
    sid_r: str,
    t_now: int,
    ph_l: int,
    pos_l: int,
    ph_r: int,
    pos_r: int,
    n: int,
    horizon: int,
    clearance: int,
) -> Optional[int]:
    """Earliest time ``<= horizon`` at which an uncatalogued approaching pair's
    anchor gap drops to ``<= clearance`` (a conservative collision indicator)."""
    if _species_velocity_cmp(dataset, sid_l, sid_r) <= 0:
        return None
    d0 = (pos_r - pos_l) % n
    P = dataset.pair_state_period(sid_l, sid_r)

    def rel_disp(dt: int) -> int:
        return _relative_displacement(dataset, sid_r, ph_r, pos_r, dt) - _relative_displacement(
            dataset, sid_l, ph_l, pos_l, dt
        )

    dP = rel_disp(P)
    if dP >= 0:
        return None
    best: Optional[int] = None
    for dt in range(P):
        d_here = d0 + rel_disp(dt)
        if d_here <= clearance:
            m = 0
        else:
            need = d_here - clearance
            m = (need + (-dP) - 1) // (-dP)
        t = t_now + dt + m * P
        if t <= horizon and (best is None or t < best):
            best = t
    return best


def simulate(
    dataset: Dataset,
    n: int,
    horizon: int,
    initial_particles: Sequence[Dict[str, object]],
    caps: Optional[Dict[str, int]] = None,
) -> SimulationResult:
    """Run the event-driven simulator on a declared initial particle list.

    ``initial_particles`` entries are ``{"species_id", "phase", "lab_anchor"}``
    at lab time 0.  Raises :class:`DeclarativeFailure` when any reproduction
    hypothesis fails.
    """
    caps_eff = dict(dataset.caps)
    if caps is not None:
        caps_eff.update(caps)
    if horizon < 0:
        raise DeclarativeFailure("cap_exceeded", f"negative horizon {horizon}")
    if horizon > caps_eff["max_horizon"]:
        raise DeclarativeFailure(
            "cap_exceeded",
            f"horizon {horizon} exceeds max_horizon={caps_eff['max_horizon']}",
            {"horizon": horizon, "cap": caps_eff["max_horizon"]},
        )
    particles = _check_initial_alignments(dataset, initial_particles, n)
    _check_species_caps(dataset, particles, caps_eff)
    _check_ring(dataset, particles, n, caps_eff)
    overlap = _support_overlap_pair(dataset, particles, n, expand=0)
    if overlap is not None:
        i, j = overlap
        raise DeclarativeFailure(
            "initial_overlap",
            f"initial defect supports of particles {i} and {j} overlap on N={n}",
            {"pair": [i, j]},
        )

    cost = _Cost()
    segments: List[Segment] = []
    events: List[Dict[str, object]] = []
    windows: List[Tuple[int, int]] = []
    t_cur = 0
    current = tuple(particles)
    max_events = caps_eff["max_events"]
    # Conservative anchor-gap threshold for detecting an uncatalogued
    # approaching pair: 2*max_defect_width + 14 exceeds the largest possible
    # support overlap distance between any two catalogued templates.
    max_species_width = max([sp.defect_width for sp in dataset.species.values()] + [14])
    uncatalogued_clearance = 2 * max_species_width + 14

    while True:
        candidates: List[Dict[str, object]] = []
        uncat_witness: Optional[Tuple[int, int, int, Tuple[str, str]]] = None
        for i in range(len(current)):
            for j in range(len(current)):
                if i == j:
                    continue
                pi, pj = current[i], current[j]
                if _species_velocity_cmp(dataset, pi.species_id, pj.species_id) <= 0:
                    continue
                pair = (pi.species_id, pj.species_id)
                entry = dataset.reactions.get(pair)
                if entry is None:
                    t_contact = _find_uncatalogued_contact(
                        dataset,
                        pi.species_id,
                        pj.species_id,
                        t_cur,
                        pi.phase,
                        pi.frame_pos % n,
                        pj.phase,
                        pj.frame_pos % n,
                        n,
                        horizon,
                        uncatalogued_clearance,
                    )
                    if t_contact is not None and (
                        uncat_witness is None or t_contact < uncat_witness[0]
                    ):
                        uncat_witness = (t_contact, i, j, pair)
                    continue
                cost.reaction_lookups += 1
                t_on = schedule_onset(
                    dataset,
                    entry,
                    pi.species_id,
                    pj.species_id,
                    t_cur,
                    pi.phase,
                    pi.frame_pos % n,
                    pj.phase,
                    pj.frame_pos % n,
                    n,
                    cost=cost,
                )
                if t_on is None:
                    raise DeclarativeFailure(
                        "uncatalogued_collision",
                        f"approaching pair {pair} has no compiled onset solution",
                        {"pair": list(pair), "t_cur": t_cur},
                    )
                if t_on <= horizon:
                    candidates.append(
                        {"t": t_on, "i": i, "j": j, "pair": pair, "entry": entry}
                    )
        if uncat_witness is not None:
            t_c, i, j, pair = uncat_witness
            if not candidates or t_c <= min(int(c["t"]) for c in candidates):
                raise DeclarativeFailure(
                    "uncatalogued_collision",
                    f"approaching uncatalogued species pair {pair} contacts within horizon at t={t_c}",
                    {"pair": list(pair), "t_contact": t_c, "t_cur": t_cur, "particles": [i, j]},
                )
        if not candidates:
            if t_cur <= horizon:
                segments.append(Segment(t_cur, horizon, current))
                cost.segments += 1
            break
        candidates.sort(key=lambda c: (int(c["t"]), int(c["i"]), int(c["j"])))
        if cost.events >= max_events:
            raise DeclarativeFailure(
                "cap_exceeded",
                f"event count reached max_events={max_events}",
                {"max_events": max_events, "t_cur": t_cur},
            )
        ev = candidates[0]
        t_e = int(ev["t"])
        i, j = int(ev["i"]), int(ev["j"])
        pair = ev["pair"]
        entry: ReactionEntry = ev["entry"]  # type: ignore[assignment]
        if entry.unresolved:
            raise DeclarativeFailure(
                "unresolved_collision",
                f"ordered pair {pair} reaches a merged-table unresolved collision at t={t_e}",
                {"pair": list(pair), "t_onset": t_e, "reason": entry.inconsistent},
            )
        lag = entry.settle_lag
        for other in candidates[1:]:
            if int(other["t"]) < t_e + lag:
                raise DeclarativeFailure(
                    "overlapping_collisions",
                    f"collision {tuple(other['pair'])} at t={other['t']} overlaps "
                    f"collision {pair} window [{t_e}, {t_e + lag})",
                    {
                        "primary_pair": list(pair),
                        "primary_onset": t_e,
                        "other_pair": list(other["pair"]),
                        "other_onset": int(other["t"]),
                        "settle_lag": lag,
                    },
                )
        t_react = t_e + lag
        if t_react > horizon:
            raise DeclarativeFailure(
                "horizon_inside_collision_window",
                f"reaction of pair {pair} finishes at t={t_react} after horizon={horizon}",
                {"t_onset": t_e, "t_react": t_react, "horizon": horizon},
            )
        if t_e > t_cur:
            segments.append(Segment(t_cur, t_e - 1, current))
            cost.segments += 1
        onset_particles: List[Particle] = []
        for p in current:
            ph, pos = dataset.advance(p.species_id, p.phase, p.frame_pos, t_e - t_cur)
            cost.state_advances += 1
            onset_particles.append(Particle(p.species_id, ph, pos % n))
        # Causal isolation of the collision patch from all third particles over
        # the settling window.
        ci, cj = onset_particles[i], onset_particles[j]
        interval_i = _template_interval(dataset, ci.species_id, ci.phase, ci.frame_pos, n)
        interval_j = _template_interval(dataset, cj.species_id, cj.phase, cj.frame_pos, n)
        exp_i = (interval_i[0] - lag, interval_i[1] + lag)
        exp_j = (interval_j[0] - lag, interval_j[1] + lag)
        for k, pk in enumerate(onset_particles):
            if k in (i, j):
                continue
            fk, lk = _template_interval(dataset, pk.species_id, pk.phase, pk.frame_pos, n)
            exp_k = (fk - lag, lk + lag)
            if not (_intervals_isolated(exp_i, exp_k, n) and _intervals_isolated(exp_j, exp_k, n)):
                raise DeclarativeFailure(
                    "overlapping_collisions",
                    f"third particle {pk.species_id} at index {k} enters the causal cone of collision {pair}",
                    {
                        "pair": list(pair),
                        "t_onset": t_e,
                        "settle_lag": lag,
                        "third_species": pk.species_id,
                        "third_index": k,
                    },
                )
        left_on = onset_particles[i]
        if t_react > t_e:
            windows.append((t_e, t_react))
        new_particles: List[Particle] = []
        for idx, p in enumerate(current):
            if idx in (i, j):
                continue
            ph, pos = dataset.advance(p.species_id, p.phase, p.frame_pos, t_react - t_cur)
            cost.state_advances += 1
            new_particles.append(Particle(p.species_id, ph, pos % n))
        outgoing_log: List[Dict[str, object]] = []
        for sid_o, phase_o, offset in entry.outgoing:
            sp_o = dataset.species[sid_o]
            out_pos = (left_on.frame_pos + offset) % n
            out_particle = Particle(sid_o, phase_o % sp_o.q, out_pos)
            new_particles.append(out_particle)
            outgoing_log.append(
                {
                    "species_id": sid_o,
                    "phase": int(out_particle.phase),
                    "frame_pos_mod_N": int(out_pos),
                    "lab_anchor_mod_N": int(dataset.background.lab_anchor(out_pos, t_react) % n),
                }
            )
        outgoing_log.sort(key=lambda row: (row["lab_anchor_mod_N"], row["species_id"], row["phase"]))
        # Check resulting configuration for rings/caps and support overlaps.
        _check_species_caps(dataset, new_particles, caps_eff)
        _check_ring(dataset, new_particles, n, caps_eff)
        post_overlap = _support_overlap_pair(dataset, new_particles, n, expand=0)
        if post_overlap is not None:
            a, b = post_overlap
            raise DeclarativeFailure(
                "overlapping_collisions",
                f"post-reaction supports of particles {a} and {b} overlap after collision {pair}",
                {"pair": list(pair), "t_react": t_react, "overlap": [a, b]},
            )
        incoming_log = []
        for idx in (i, j):
            po = onset_particles[idx]
            incoming_log.append(
                {
                    "species_id": po.species_id,
                    "phase": int(po.phase),
                    "frame_pos_mod_N": int(po.frame_pos % n),
                    "lab_anchor_mod_N": int(dataset.background.lab_anchor(po.frame_pos, t_e) % n),
                }
            )
        events.append(
            {
                "event_index": cost.events,
                "t_onset": t_e,
                "t_react": t_react,
                "settle_lag": lag,
                "species_pair": list(pair),
                "outcome": entry.outcome,
                "incoming": incoming_log,
                "outgoing": outgoing_log,
                "source_entries": entry.source_count,
                "onset_conditions": entry.onset_condition_count,
            }
        )
        cost.events += 1
        current = tuple(new_particles)
        t_cur = t_react

    return SimulationResult(
        dataset_key=dataset.key,
        rule=dataset.rule,
        n=n,
        horizon=horizon,
        initial_particles=tuple(dict(x) for x in initial_particles),
        segments=segments,
        events=events,
        windows=windows,
        cost=cost.as_dict(),
        caps=caps_eff,
        background=dataset.background,
    )
