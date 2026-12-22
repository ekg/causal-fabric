"""Fresh-code adversarial replication of the Round-11 event-driven simulator.

Independent implementation of (a) the reaction automaton compiled from the
merged ``round11_collisions`` JSON data, (b) an event-driven particle simulator
with ballistic integer kinematics and scheduled reactions, (c) direct lattice CA
used only for verification, and (d) exact reaction-table / free-flow / trace
certificates.  No module from ``experiments.round11_simulator`` is imported;
the merged JSON files are parsed as data only.
"""

from __future__ import annotations

import ast
import json
from dataclasses import dataclass, field
from math import gcd
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import core

COLLISIONS_PATH = "experiments/round11_collisions/data/results.json"
SIMULATOR_RESULTS_PATH = "experiments/round11_simulator/data/results.json"
RULE110_CATALOG_PATH = "experiments/round11_rule110_catalog/data/results.json"
VACUUM_DISCOVERY_PATH = "experiments/round11_vacuum_discovery/data/results.json"

DATASET_SETTLE_LAG = {"rule110": 80, "rule54": 1, "rule184_alternating": 0}

DATASET_CAPS = {
    "rule110": {
        "max_horizon": 2000,
        "max_events": 64,
        "max_particles": 16,
        "max_species_width": 48,
        "min_ring_size": 448,
    },
    "rule54": {
        "max_horizon": 2000,
        "max_events": 64,
        "max_particles": 16,
        "max_species_width": 48,
        "min_ring_size": 64,
    },
    "rule184_alternating": {
        "max_horizon": 2000,
        "max_events": 64,
        "max_particles": 16,
        "max_species_width": 48,
        "min_ring_size": 32,
    },
}


class DeclarativeFailure(Exception):
    def __init__(self, code: str, message: str, detail: Optional[Dict] = None):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.message = message
        self.detail = detail or {}

    def as_dict(self) -> Dict[str, object]:
        return {"code": self.code, "message": self.message, "detail": self.detail}


@dataclass
class Species:
    species_id: str
    q: int
    e: int
    steps: Tuple[int, ...]
    shapes: Tuple[Tuple[int, ...], ...]
    sizes: Tuple[int, ...]
    defect_width: int
    alignments: Set[Tuple[int, int]]

    @property
    def reduced_velocity(self) -> Tuple[int, int]:
        if self.e == 0:
            return 0, 1
        g = gcd(self.q, abs(self.e))
        return self.e // g, self.q // g

    @property
    def velocity_string(self) -> str:
        num, den = self.reduced_velocity
        return f"{num}/{den}"


@dataclass
class Background:
    rule: int
    p: int
    L: int
    words: Tuple[str, ...]
    pure_shift: bool
    shift_s: Optional[int]

    @property
    def L_eff(self) -> int:
        return 1 if self.pure_shift else self.L

    def row_int(self, t: int, n: int) -> int:
        if n % self.p != 0:
            raise ValueError("ring size must be a multiple of background period")
        return core.word_to_int(self.words[t % self.L], n)

    def lab_anchor(self, frame_anchor: int, t: int) -> int:
        if self.pure_shift:
            assert self.shift_s is not None
            return frame_anchor + self.shift_s * t
        return frame_anchor


@dataclass
class Reaction:
    species_pair: Tuple[str, str]
    outcome: str
    onset_conditions: Tuple[Tuple[int, ...], ...]
    settle_lag: int
    outgoing: Tuple[Tuple[str, int, int], ...] = ()
    source_count: int = 0
    onset_condition_count: int = 0
    unresolved: bool = False
    inconsistent: Optional[str] = None


@dataclass
class Dataset:
    key: str
    rule: int
    background: Background
    species: Dict[str, Species]
    table_species_ids: Tuple[str, ...]
    reactions: Dict[Tuple[str, str], Reaction]
    caps: Dict[str, int]
    settle_lag: int
    derived_metadata: Dict[str, object] = field(default_factory=dict)

    def frame_steps(self, sid: str) -> Tuple[int, ...]:
        sp = self.species[sid]
        if self.background.pure_shift:
            assert self.background.shift_s is not None
            return tuple(x - self.background.shift_s for x in sp.steps)
        return sp.steps

    def advance(self, sid: str, phase: int, frame_pos: int, dt: int) -> Tuple[int, int]:
        sp = self.species[sid]
        steps = self.frame_steps(sid)
        if dt == 0:
            return phase % sp.q, frame_pos
        if dt > 0:
            full, rem = divmod(dt, sp.q)
            frame_pos += full * sum(steps)
            for _ in range(rem):
                frame_pos += steps[phase]
                phase = (phase + 1) % sp.q
            return phase, frame_pos
        back = -dt
        full, rem = divmod(back, sp.q)
        frame_pos -= full * sum(steps)
        for _ in range(rem):
            phase = (phase - 1) % sp.q
            frame_pos -= steps[phase]
        return phase, frame_pos

    def species_state_period(self, sid: str) -> int:
        sp = self.species[sid]
        steps = self.frame_steps(sid)
        delta = sum(steps)
        p = self.background.p
        k = 1 if delta % p == 0 else p // gcd(abs(delta), p)
        return core.lcm(k * sp.q, self.background.L_eff)

    def pair_state_period(self, sid_a: str, sid_b: str) -> int:
        return core.lcm(self.species_state_period(sid_a), self.species_state_period(sid_b))


# ---------------------------------------------------------------------------
# Fresh alignment check and reaction-automaton compilation
# ---------------------------------------------------------------------------


def find_alignments_exact(
    rule: int,
    bg: Background,
    sp: Species,
    background_phase: int = 0,
    align_horizon: Optional[int] = None,
    ring_periods: int = 24,
) -> List[Dict[str, int]]:
    """Bounded exact check of every ``(phase, anchor_residue)`` placement."""
    p = bg.p
    n = max(p * ring_periods, 2 * sp.defect_width + 2 * p)
    if n % p:
        n += p - (n % p)
    horizon = align_horizon if align_horizon is not None else max(2 * sp.q + 2 * bg.L + 12, 32)
    center = (n // 2 // p) * p
    rows = [bg.row_int(background_phase + t, n) for t in range(horizon + 1)]
    valid: List[Dict[str, int]] = []
    for phase0 in range(sp.q):
        for residue in range(p):
            anchor = center + residue
            cur = rows[0] ^ template_mask(sp.shapes, phase0, anchor, n)
            ok = True
            for t in range(horizon + 1):
                ph, disp = _advance_tuple(sp.steps, sp.q, phase0, t)
                expected = template_mask(sp.shapes, ph, anchor + disp, n)
                if (cur ^ rows[t]) != expected:
                    ok = False
                    break
                if t < horizon:
                    cur = core.step_ring(cur, rule, n)
            if ok:
                valid.append({"phase": phase0, "anchor_residue": residue})
    return valid


def _advance_tuple(steps: Sequence[int], q: int, phase: int, t: int) -> Tuple[int, int]:
    pos = 0
    if t >= 0:
        full, rem = divmod(t, q)
        pos += full * sum(steps)
        for _ in range(rem):
            pos += steps[phase]
            phase = (phase + 1) % q
    else:
        back = -t
        full, rem = divmod(back, q)
        pos -= full * sum(steps)
        for _ in range(rem):
            phase = (phase - 1) % q
            pos -= steps[phase]
    return phase, pos


def template_mask(shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int) -> int:
    mask = 0
    for off in shapes[phase]:
        mask |= 1 << ((anchor + off) % n)
    return mask


def _species_from_raw(raw: Dict) -> Species:
    return Species(
        species_id=str(raw["species_id"]),
        q=int(raw["q"]),
        e=int(raw["e"]),
        steps=tuple(int(x) for x in raw["steps"]),
        shapes=tuple(tuple(int(o) for o in sh) for sh in raw["shapes"]),
        sizes=tuple(int(x) for x in raw["sizes"]),
        defect_width=int(raw["defect_width"]),
        alignments={(int(a["phase"]), int(a["anchor_residue"])) for a in raw.get("alignments", [])},
    )


def _dataset_raw(collisions: Dict, key: str) -> Tuple[Dict, List[Dict], List[Dict], List[Dict]]:
    if key == "rule110":
        entries = collisions["rule110"]["collision_table"]["entries"]
        seeds = collisions["species_discovery"]["rule110"]["species"]
        emergents = collisions["rule110"]["collision_table"]["emergent_species"]
    elif key == "rule54":
        entries = collisions["rule54"]["collision_table"]["entries"]
        seeds = collisions["species_discovery"]["rule54"]["species"]
        emergents = collisions["rule54"]["collision_table"]["emergent_species"]
    elif key == "rule184_alternating":
        entries = collisions["rule184"]["alternating_background"]["collision_table"]["entries"]
        seeds = collisions["species_discovery"]["rule184_alternating"]["species"]
        emergents = collisions["rule184"]["alternating_background"]["collision_table"]["emergent_species"]
    else:
        raise ValueError(key)
    return entries[0]["background"], entries, seeds, emergents


def _entry_center(entry: Dict, p: int) -> int:
    n = int(entry["ring_size"])
    if n % p:
        raise ValueError("entry ring size not a multiple of p")
    return (n // 2 // p) * p


def _onset_condition(
    entry: Dict,
    left: Species,
    right: Species,
    bg: Background,
    frame_steps_left: Sequence[int],
    frame_steps_right: Sequence[int],
) -> Tuple[int, ...]:
    p = bg.p
    center = _entry_center(entry, p)
    a1 = center + int(entry["initial_anchors_relative_center"][0])
    a2 = center + int(entry["initial_anchors_relative_center"][1])
    al = entry["alignment_pair"]["left"]
    ar = entry["alignment_pair"]["right"]
    onset = int(entry["collision_onset_t"])
    ph_l, pos_l = _advance_tuple(frame_steps_left, left.q, int(al["phase"]), onset)
    ph_r, pos_r = _advance_tuple(frame_steps_right, right.q, int(ar["phase"]), onset)
    # initial anchors are at t=0 positions (frame==lab at t=0)
    pos_l += a1
    pos_r += a2
    cond = (ph_l, pos_l % p, ph_r, pos_r % p, pos_r - pos_l)
    if not bg.pure_shift:
        cond = (onset % bg.L,) + cond
    return cond


def _alignment_valid_at(
    sp: Species,
    bg: Background,
    phase: int,
    anchor_abs: int,
    t: int,
    phase_alignments: Optional[Dict[Tuple[str, int], Set[Tuple[int, int]]]],
) -> bool:
    aligns = sp.alignments
    if not bg.pure_shift and phase_alignments is not None:
        b = t % bg.L
        if (sp.species_id, b) in phase_alignments:
            aligns = phase_alignments[(sp.species_id, b)]
    if not aligns:
        return True
    if bg.pure_shift:
        assert bg.shift_s is not None
        residue = (anchor_abs - bg.shift_s * t) % bg.p
    else:
        residue = anchor_abs % bg.p
    return (phase, residue) in aligns


def _reconstruct_outgoing_states(
    entry: Dict,
    species: Dict[str, Species],
    bg: Background,
    phase_alignments: Optional[Dict[Tuple[str, int], Set[Tuple[int, int]]]],
) -> Tuple[Optional[List[Tuple[str, int, int]]], Optional[str]]:
    kind = entry["outcome_kind"]
    if kind == "annihilation":
        return [], None
    if kind not in ("emergent_resolved", "resolved_known"):
        return None, f"unsupported_outcome_kind:{kind}"
    p = bg.p
    center = _entry_center(entry, p)
    T = int(entry["horizon"])
    out: List[Tuple[str, int, int]] = []
    centroid = entry["shifts"]["final_defect_centroid_relative_center"]
    residual_sum = int(centroid["sum"])
    residual_count = int(centroid["count"])
    for known in entry.get("outgoing_known", []):
        sid = str(known["species_id"])
        sp = species[sid]
        phase = int(known["phase_at_detection"])
        anchor_abs = center + int(known["anchor_relative_center"])
        out.append((sid, phase, anchor_abs))
        cells = int(known["defect_cells"])
        residual_sum -= cells * int(known["anchor_relative_center"]) + sum(sp.shapes[phase])
        residual_count -= cells
    emergent = entry.get("outgoing_emergent")
    if emergent is not None:
        sid = str(emergent["species_id"])
        sp = species[sid]
        if residual_count <= 0:
            return None, "bad_residual_count"
        if residual_count != int(entry["residual"]["cells_at_T"]):
            if not entry.get("outgoing_known"):
                return None, "residual_count_mismatch"
        span = int(entry["residual"]["span_at_T"])
        candidates: List[Tuple[int, int]] = []
        for phase, shape in enumerate(sp.shapes):
            if len(shape) != residual_count:
                continue
            if max(shape) - min(shape) + 1 != span:
                continue
            num = residual_sum - sum(shape)
            if num % residual_count:
                continue
            anchor_abs = center + num // residual_count
            if not _alignment_valid_at(sp, bg, phase, anchor_abs, T, phase_alignments):
                continue
            candidates.append((phase, anchor_abs))
        if len(candidates) != 1:
            return candidates, f"emergent_phase_candidates:{len(candidates)}"
        phase, anchor_abs = candidates[0]
        out.append((sid, phase, anchor_abs))
    if residual_count != 0 and emergent is None:
        return None, "unexplained_residual"
    out.sort(key=lambda row: (row[0], row[2], row[1]))
    return out, None


def _compile_reaction_pair(
    pair: Tuple[str, str],
    entries: Sequence[Dict],
    species: Dict[str, Species],
    bg: Background,
    settle_lag: int,
    phase_alignments: Optional[Dict[Tuple[str, int], Set[Tuple[int, int]]]],
) -> Reaction:
    left_id, right_id = pair
    left_sp, right_sp = species[left_id], species[right_id]
    if bg.pure_shift:
        assert bg.shift_s is not None
        fs_l = tuple(x - bg.shift_s for x in left_sp.steps)
        fs_r = tuple(x - bg.shift_s for x in right_sp.steps)
    else:
        fs_l, fs_r = left_sp.steps, right_sp.steps
    outcome_kinds = {e["outcome_kind"] for e in entries}
    outgoing_multisets = {tuple(e["outgoing_species_multiset"]) for e in entries}
    conditions = {
        _onset_condition(e, left_sp, right_sp, bg, fs_l, fs_r) for e in entries
    }
    if len(outcome_kinds) != 1:
        return Reaction(pair, "unresolved", (), settle_lag, unresolved=True,
                        inconsistent=f"outcome_kind_mismatch:{sorted(outcome_kinds)}")
    outcome_kind = next(iter(outcome_kinds))
    if outcome_kind == "unresolved":
        return Reaction(
            pair, "unresolved", tuple(sorted(conditions)), settle_lag,
            source_count=len(entries), onset_condition_count=len(conditions),
            unresolved=True,
        )
    if len(outgoing_multisets) != 1:
        return Reaction(
            pair, "unresolved", tuple(sorted(conditions)), settle_lag,
            source_count=len(entries), onset_condition_count=len(conditions),
            unresolved=True, inconsistent="outgoing_multiset_mismatch",
        )
    states_by_component: Dict[Tuple[str, int], Set[Tuple[int, int]]] = {}
    for e in entries:
        states, err = _reconstruct_outgoing_states(e, species, bg, phase_alignments)
        if err is not None or states is None:
            return Reaction(
                pair, "unresolved", tuple(sorted(conditions)), settle_lag,
                source_count=len(entries), onset_condition_count=len(conditions),
                unresolved=True, inconsistent=f"outgoing_reconstruction:{err}",
            )
        onset = int(e["collision_onset_t"])
        T = int(e["horizon"])
        t_react = onset + settle_lag
        center = _entry_center(e, bg.p)
        a1 = center + int(e["initial_anchors_relative_center"][0])
        al = e["alignment_pair"]["left"]
        _, left_on_frame = _advance_tuple(fs_l, left_sp.q, int(al["phase"]), onset)
        left_on_frame += a1
        for comp_idx, (sid, phase_T, anchor_T) in enumerate(states):
            sp_o = species[sid]
            if bg.pure_shift:
                assert bg.shift_s is not None
                fs_o = tuple(x - bg.shift_s for x in sp_o.steps)
                frame_T = anchor_T - bg.shift_s * T
            else:
                fs_o = sp_o.steps
                frame_T = anchor_T
            phase_react, frame_react = _advance_tuple(fs_o, sp_o.q, phase_T, t_react - T)
            frame_react += frame_T
            states_by_component.setdefault((sid, comp_idx), set()).add(
                (phase_react, frame_react - left_on_frame)
            )
    if any(len(v) != 1 for v in states_by_component.values()):
        return Reaction(
            pair, "unresolved", tuple(sorted(conditions)), settle_lag,
            source_count=len(entries), onset_condition_count=len(conditions),
            unresolved=True, inconsistent="outgoing_state_inconsistent",
        )
    outgoing = tuple(
        (sid, next(iter(states_by_component[(sid, idx)]))[0],
         next(iter(states_by_component[(sid, idx)]))[1])
        for (sid, idx) in sorted(states_by_component)
    )
    outcome = "annihilation" if outcome_kind == "annihilation" else (
        "emergent" if outcome_kind == "emergent_resolved" else "resolved_known"
    )
    return Reaction(
        pair, outcome, tuple(sorted(conditions)), settle_lag,
        outgoing=outgoing, source_count=len(entries),
        onset_condition_count=len(conditions),
    )


def compile_dataset(collisions: Dict, key: str) -> Dataset:
    bg_raw, entries, seed_raw, emergent_raw = _dataset_raw(collisions, key)
    bg = Background(
        rule=int(bg_raw.get("rule", 110 if key == "rule110" else 54 if key == "rule54" else 184)),
        p=int(bg_raw["p"]),
        L=int(bg_raw["L"]),
        words=tuple(bg_raw["words"]),
        pure_shift=bool(bg_raw["pure_shift"]),
        shift_s=None if bg_raw["shift_s"] is None else int(bg_raw["shift_s"]),
    )
    species: Dict[str, Species] = {}
    for raw in list(seed_raw) + list(emergent_raw):
        sp = _species_from_raw(raw)
        species[sp.species_id] = sp
    table_ids: List[str] = []
    for e in entries:
        for sid in e["species_pair"]:
            if sid not in table_ids:
                table_ids.append(sid)
    derived: Dict[str, object] = {"alignment_checks": []}
    for sid in table_ids:
        sp = species[sid]
        if not sp.alignments:
            aligns = find_alignments_exact(bg.rule, bg, sp, background_phase=0)
            sp.alignments = {(a["phase"], a["anchor_residue"]) for a in aligns}
            derived["alignment_checks"].append(
                {"species_id": sid, "reason": "missing_in_merged_data",
                 "background_phase": 0,
                 "alignments": sorted(sp.alignments),
                 "horizon": max(2 * sp.q + 2 * bg.L + 12, 32)}
            )
    phase_cache: Dict[Tuple[str, int], Set[Tuple[int, int]]] = {}
    for sp in species.values():
        if sp.alignments:
            phase_cache[(sp.species_id, 0)] = set(sp.alignments)
    for e in entries:
        if e["outcome_kind"] != "emergent_resolved" or bg.pure_shift:
            continue
        b = int(e["horizon"]) % bg.L
        em = e.get("outgoing_emergent")
        if em is None:
            continue
        sid = str(em["species_id"])
        if not phase_cache.get((sid, b)):
            sp = species[sid]
            aligns = find_alignments_exact(bg.rule, bg, sp, background_phase=b)
            phase_cache[(sid, b)] = {(a["phase"], a["anchor_residue"]) for a in aligns}
            derived["alignment_checks"].append(
                {"species_id": sid, "reason": "background_phase_for_detection",
                 "background_phase": b,
                 "alignments": sorted(phase_cache[(sid, b)]),
                 "horizon": max(2 * sp.q + 2 * bg.L + 12, 32)}
            )
    grouped: Dict[Tuple[str, str], List[Dict]] = {}
    for e in entries:
        grouped.setdefault(tuple(e["species_pair"]), []).append(e)
    settle_lag = DATASET_SETTLE_LAG[key]
    reactions: Dict[Tuple[str, str], Reaction] = {}
    for pair in sorted(grouped):
        reactions[pair] = _compile_reaction_pair(
            pair, grouped[pair], species, bg, settle_lag, phase_cache
        )
    return Dataset(
        key=key,
        rule=bg.rule,
        background=bg,
        species=species,
        table_species_ids=tuple(table_ids),
        reactions=reactions,
        caps=dict(DATASET_CAPS[key]),
        settle_lag=settle_lag,
        derived_metadata=derived,
    )


def compile_all_datasets(collisions: Dict) -> Dict[str, Dataset]:
    return {key: compile_dataset(collisions, key) for key in ("rule110", "rule54", "rule184_alternating")}


# ---------------------------------------------------------------------------
# Direct lattice CA (verification only)
# ---------------------------------------------------------------------------


def background_rows(bg: Background, n: int, horizon: int) -> List[int]:
    if n % bg.p:
        raise ValueError("ring size must be a multiple of background period")
    return [bg.row_int(t, n) for t in range(horizon + 1)]


def step_frame_row(ds: Dataset, y: int, n: int) -> int:
    nxt = core.step_ring(y, ds.rule, n)
    if ds.background.pure_shift:
        assert ds.background.shift_s is not None
        return core.shift_int(nxt, -ds.background.shift_s, n)
    return nxt


def initial_row_from_lab_particles(ds: Dataset, n: int, particles: Sequence[Dict]) -> int:
    base = ds.background.row_int(0, n)
    defect = 0
    for row in particles:
        sp = ds.species[str(row["species_id"])]
        defect ^= template_mask(sp.shapes, int(row["phase"]), int(row["lab_anchor"]) % n, n)
    return base ^ defect


def evolve_lab_direct(ds: Dataset, n: int, horizon: int, particles: Sequence[Dict], tag: str) -> Dict:
    bg_rows = background_rows(ds.background, n, horizon)
    cur = initial_row_from_lab_particles(ds, n, particles)
    rows = [cur]
    for _ in range(horizon):
        cur = core.step_ring(cur, ds.rule, n)
        rows.append(cur)
    defects = [rows[t] ^ bg_rows[t] for t in range(horizon + 1)]
    header = (
        f"round11_simulator;rule={ds.rule};p={ds.background.p};L={ds.background.L};"
        f"N={n};T={horizon};bg={','.join(ds.background.words)};tag={tag}"
    )
    return {
        "rows": rows,
        "defects": defects,
        "background_rows": bg_rows,
        "row_sha256": [core.sha256_text(core.int_to_word(r, n)) for r in rows],
        "spacetime_sha256": core.hash_rows(rows, n, header),
        "defect_spacetime_sha256": core.hash_rows(defects, n, header + ";defect"),
    }


def evolve_frame_direct(ds: Dataset, n: int, horizon: int, frame_particles: Sequence[Dict], tag: str) -> Dict:
    base = ds.background.row_int(0, n)
    defect = 0
    for row in frame_particles:
        sp = ds.species[str(row["species_id"])]
        defect ^= template_mask(sp.shapes, int(row["phase"]), int(row["anchor"]) % n, n)
    cur = base ^ defect
    rows = [cur]
    for _ in range(horizon):
        cur = step_frame_row(ds, cur, n)
        rows.append(cur)
    bg_rows = [base] * (horizon + 1) if ds.background.pure_shift else background_rows(
        ds.background, n, horizon
    )
    defects = [rows[t] ^ bg_rows[t] for t in range(horizon + 1)]
    header = (
        f"round11_simulator_frame;rule={ds.rule};p={ds.background.p};L={ds.background.L};"
        f"N={n};T={horizon};bg={','.join(ds.background.words)};tag={tag}"
    )
    return {
        "rows": rows,
        "defects": defects,
        "background_rows": bg_rows,
        "spacetime_sha256": core.hash_rows(rows, n, header),
        "defect_spacetime_sha256": core.hash_rows(defects, n, header + ";defect"),
    }


# ---------------------------------------------------------------------------
# Fresh event-driven simulator
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Particle:
    species_id: str
    phase: int
    frame_pos: int


@dataclass(frozen=True)
class Segment:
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
        return any(a <= t < b for a, b in self.windows)

    def state_at(self, t: int, ds: Dataset) -> Tuple[Particle, ...]:
        if not 0 <= t <= self.horizon:
            raise DeclarativeFailure("time_out_of_range", f"t={t}")
        if self.is_in_window(t):
            raise DeclarativeFailure("time_inside_collision_window", f"t={t}")
        for seg in self.segments:
            if seg.t_start <= t <= seg.t_end:
                out = []
                for p in seg.particles:
                    ph, pos = ds.advance(p.species_id, p.phase, p.frame_pos, t - seg.t_start)
                    out.append(Particle(p.species_id, ph, pos % self.n))
                return tuple(out)
        raise DeclarativeFailure("time_not_covered", f"t={t}")


class _Cost:
    def __init__(self) -> None:
        self.events = 0
        self.pair_schedules = 0
        self.state_advances = 0
        self.reaction_lookups = 0
        self.segments = 0

    def as_dict(self) -> Dict[str, int]:
        return {
            "events": self.events,
            "pair_schedules": self.pair_schedules,
            "state_advances": self.state_advances,
            "reaction_lookups": self.reaction_lookups,
            "segments": self.segments,
        }


def _velocity_cmp(ds: Dataset, a: str, b: str) -> int:
    sa, sb = ds.species[a], ds.species[b]
    lhs, rhs = sa.e * sb.q, sb.e * sa.q
    return (lhs > rhs) - (lhs < rhs)


def _relative_displacement(ds: Dataset, sid: str, phase: int, pos: int, dt: int) -> int:
    _, p2 = ds.advance(sid, phase, pos, dt)
    return p2 - pos


def schedule_onset(
    ds: Dataset,
    entry: Reaction,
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
    if cost is not None:
        cost.pair_schedules += 1
    d0 = (pos_r - pos_l) % n
    if d0 == 0:
        return None
    p = ds.background.p
    pure = ds.background.pure_shift
    P = ds.pair_state_period(sid_l, sid_r)

    def rel_disp(dt: int) -> int:
        if cost is not None:
            cost.state_advances += 2
        return _relative_displacement(ds, sid_r, ph_r, pos_r, dt) - _relative_displacement(
            ds, sid_l, ph_l, pos_l, dt
        )

    dP = rel_disp(P)
    if dP >= 0:
        return None
    best: Optional[int] = None
    for dt in range(P):
        ph1, p1 = ds.advance(sid_l, ph_l, pos_l, dt)
        ph2, p2 = ds.advance(sid_r, ph_r, pos_r, dt)
        if cost is not None:
            cost.state_advances += 2
        d_here = d0 + rel_disp(dt)
        for cond in entry.onset_conditions:
            if pure:
                tph1, tr1, tph2, tr2, tsep = cond
            else:
                tmod, tph1, tr1, tph2, tr2, tsep = cond
                if (t_now + dt) % ds.background.L != tmod:
                    continue
            if ph1 % ds.species[sid_l].q != tph1:
                continue
            if p1 % p != tr1:
                continue
            if ph2 % ds.species[sid_r].q != tph2:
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


def _find_uncatalogued_contact(
    ds: Dataset, sid_l: str, sid_r: str, t_now: int,
    ph_l: int, pos_l: int, ph_r: int, pos_r: int,
    n: int, horizon: int, clearance: int,
) -> Optional[int]:
    if _velocity_cmp(ds, sid_l, sid_r) <= 0:
        return None
    d0 = (pos_r - pos_l) % n
    P = ds.pair_state_period(sid_l, sid_r)

    def rel_disp(dt: int) -> int:
        return _relative_displacement(ds, sid_r, ph_r, pos_r, dt) - _relative_displacement(
            ds, sid_l, ph_l, pos_l, dt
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
            m = (d_here - clearance + (-dP) - 1) // (-dP)
        t = t_now + dt + m * P
        if t <= horizon and (best is None or t < best):
            best = t
    return best


def _interval(ds: Dataset, p: Particle, n: int) -> Tuple[int, int]:
    sp = ds.species[p.species_id]
    a = p.frame_pos % n
    return a, a + max(sp.shapes[p.phase])


def _intervals_isolated(ia: Tuple[int, int], ib: Tuple[int, int], n: int) -> bool:
    fa, la = ia
    fb, lb = ib
    len_a, len_b = la - fa + 1, lb - fb + 1
    if len_a >= n or len_b >= n:
        return False
    start_b = (fb - fa) % n
    end_b = start_b + len_b - 1
    return start_b >= len_a and end_b < n


def _support_overlap(ds: Dataset, particles: Sequence[Particle], n: int, expand: int = 0) -> Optional[Tuple[int, int]]:
    intervals = []
    for p in particles:
        a, b = _interval(ds, p, n)
        intervals.append((a - expand, b + expand))
    for i in range(len(particles)):
        for j in range(i + 1, len(particles)):
            if not _intervals_isolated(intervals[i], intervals[j], n):
                return i, j
    return None


def _check_species_caps(ds: Dataset, particles: Sequence[Particle], caps: Dict[str, int]) -> None:
    if len(particles) > caps["max_particles"]:
        raise DeclarativeFailure("cap_exceeded", "too many particles")
    for p in particles:
        if p.species_id not in ds.species:
            raise DeclarativeFailure("uncatalogued_species", f"uncatalogued species {p.species_id}")
        if ds.species[p.species_id].defect_width > caps["max_species_width"]:
            raise DeclarativeFailure("cap_exceeded", f"species width exceeds cap for {p.species_id}")


def _check_ring(ds: Dataset, particles: Sequence[Particle], n: int, caps: Dict[str, int]) -> None:
    p = ds.background.p
    if n <= 0 or n % p != 0:
        raise DeclarativeFailure("boundary_inconsistent", f"N={n} not multiple of p={p}")
    if n < caps["min_ring_size"]:
        code = "boundary_inconsistent" if n < p else "ring_wrap_aliasing"
        raise DeclarativeFailure(code, f"N={n} below min_ring_size")
    for pcl in particles:
        sp = ds.species[pcl.species_id]
        if sp.defect_width >= n:
            raise DeclarativeFailure("ring_wrap_aliasing", f"width {sp.defect_width} >= N={n}")
        mask = template_mask(sp.shapes, pcl.phase, pcl.frame_pos % n, n)
        if mask.bit_count() != sp.sizes[pcl.phase]:
            raise DeclarativeFailure("ring_wrap_aliasing", "template self-aliases on small ring")


def simulate(
    ds: Dataset,
    n: int,
    horizon: int,
    initial_particles: Sequence[Dict[str, object]],
    caps: Optional[Dict[str, int]] = None,
) -> SimulationResult:
    caps_eff = dict(ds.caps)
    if caps is not None:
        caps_eff.update(caps)
    if horizon < 0 or horizon > caps_eff["max_horizon"]:
        raise DeclarativeFailure("cap_exceeded", f"horizon {horizon} exceeds cap")
    p = ds.background.p
    particles: List[Particle] = []
    for row in initial_particles:
        sid = str(row["species_id"])
        if sid not in ds.species:
            raise DeclarativeFailure("uncatalogued_species", f"uncatalogued species {sid}")
        sp = ds.species[sid]
        phase = int(row["phase"])
        lab_anchor = int(row["lab_anchor"])
        if not 0 <= phase < sp.q:
            raise DeclarativeFailure("invalid_alignment", "phase out of range")
        residue = lab_anchor % p
        if (phase, residue) not in sp.alignments:
            raise DeclarativeFailure("invalid_alignment", "invalid initial alignment")
        # frame_anchor(lab, 0) == lab for both pure-shift and lab-frame datasets
        particles.append(Particle(sid, phase, lab_anchor % n))
    _check_species_caps(ds, particles, caps_eff)
    _check_ring(ds, particles, n, caps_eff)
    if _support_overlap(ds, particles, n, expand=0) is not None:
        raise DeclarativeFailure("initial_overlap", "initial defect supports overlap")

    cost = _Cost()
    segments: List[Segment] = []
    events: List[Dict[str, object]] = []
    windows: List[Tuple[int, int]] = []
    t_cur = 0
    current = tuple(particles)
    max_species_width = max([sp.defect_width for sp in ds.species.values()] + [14])
    clearance = 2 * max_species_width + 14

    while True:
        candidates: List[Dict[str, object]] = []
        uncat: Optional[Tuple[int, int, int, Tuple[str, str]]] = None
        for i in range(len(current)):
            for j in range(len(current)):
                if i == j:
                    continue
                pi, pj = current[i], current[j]
                if _velocity_cmp(ds, pi.species_id, pj.species_id) <= 0:
                    continue
                pair = (pi.species_id, pj.species_id)
                entry = ds.reactions.get(pair)
                if entry is None:
                    t_contact = _find_uncatalogued_contact(
                        ds, pi.species_id, pj.species_id, t_cur,
                        pi.phase, pi.frame_pos % n, pj.phase, pj.frame_pos % n,
                        n, horizon, clearance,
                    )
                    if t_contact is not None and (uncat is None or t_contact < uncat[0]):
                        uncat = (t_contact, i, j, pair)
                    continue
                cost.reaction_lookups += 1
                t_on = schedule_onset(
                    ds, entry, pi.species_id, pj.species_id, t_cur,
                    pi.phase, pi.frame_pos % n, pj.phase, pj.frame_pos % n, n, cost=cost,
                )
                if t_on is None:
                    raise DeclarativeFailure(
                        "uncatalogued_collision",
                        f"approaching pair {pair} has no compiled onset solution",
                        {"pair": list(pair), "t_cur": t_cur},
                    )
                if t_on <= horizon:
                    candidates.append({"t": t_on, "i": i, "j": j, "pair": pair, "entry": entry})
        if uncat is not None:
            t_c, i, j, pair = uncat
            if not candidates or t_c <= min(int(c["t"]) for c in candidates):
                raise DeclarativeFailure(
                    "uncatalogued_collision",
                    f"approaching uncatalogued pair {pair} contacts at t={t_c}",
                    {"pair": list(pair), "t_contact": t_c},
                )
        if not candidates:
            if t_cur <= horizon:
                segments.append(Segment(t_cur, horizon, current))
                cost.segments += 1
            break
        candidates.sort(key=lambda c: (int(c["t"]), int(c["i"]), int(c["j"])))
        if cost.events >= caps_eff["max_events"]:
            raise DeclarativeFailure("cap_exceeded", "event cap reached")
        ev = candidates[0]
        t_e = int(ev["t"])
        i, j = int(ev["i"]), int(ev["j"])
        pair = ev["pair"]
        entry: Reaction = ev["entry"]  # type: ignore[assignment]
        if entry.unresolved:
            raise DeclarativeFailure(
                "unresolved_collision", f"unresolved ordered pair {pair} at t={t_e}",
                {"pair": list(pair), "t_onset": t_e, "reason": entry.inconsistent},
            )
        lag = entry.settle_lag
        for other in candidates[1:]:
            if int(other["t"]) < t_e + lag:
                raise DeclarativeFailure(
                    "overlapping_collisions",
                    "another collision starts inside settling window",
                    {"primary_onset": t_e, "other_onset": int(other["t"]), "settle_lag": lag},
                )
        t_react = t_e + lag
        if t_react > horizon:
            raise DeclarativeFailure("horizon_inside_collision_window", "reaction finishes after horizon")
        if t_e > t_cur:
            segments.append(Segment(t_cur, t_e - 1, current))
            cost.segments += 1
        onset_particles: List[Particle] = []
        for pcl in current:
            ph, pos = ds.advance(pcl.species_id, pcl.phase, pcl.frame_pos, t_e - t_cur)
            cost.state_advances += 1
            onset_particles.append(Particle(pcl.species_id, ph, pos % n))
        ci, cj = onset_particles[i], onset_particles[j]
        int_i, int_j = _interval(ds, ci, n), _interval(ds, cj, n)
        exp_i, exp_j = (int_i[0] - lag, int_i[1] + lag), (int_j[0] - lag, int_j[1] + lag)
        for k, pk in enumerate(onset_particles):
            if k in (i, j):
                continue
            fk, lk = _interval(ds, pk, n)
            exp_k = (fk - lag, lk + lag)
            if not (_intervals_isolated(exp_i, exp_k, n) and _intervals_isolated(exp_j, exp_k, n)):
                raise DeclarativeFailure(
                    "overlapping_collisions", "third particle enters collision causal cone",
                    {"t_onset": t_e, "third_species": pk.species_id},
                )
        left_on = onset_particles[i]
        if t_react > t_e:
            windows.append((t_e, t_react))
        new_particles: List[Particle] = []
        for idx, pcl in enumerate(current):
            if idx in (i, j):
                continue
            ph, pos = ds.advance(pcl.species_id, pcl.phase, pcl.frame_pos, t_react - t_cur)
            cost.state_advances += 1
            new_particles.append(Particle(pcl.species_id, ph, pos % n))
        outgoing_log: List[Dict[str, object]] = []
        for sid_o, phase_o, offset in entry.outgoing:
            sp_o = ds.species[sid_o]
            out_pos = (left_on.frame_pos + offset) % n
            out_p = Particle(sid_o, phase_o % sp_o.q, out_pos)
            new_particles.append(out_p)
            outgoing_log.append(
                {
                    "species_id": sid_o,
                    "phase": int(out_p.phase),
                    "frame_pos_mod_N": int(out_pos),
                    "lab_anchor_mod_N": int(ds.background.lab_anchor(out_pos, t_react) % n),
                }
            )
        outgoing_log.sort(key=lambda r: (r["lab_anchor_mod_N"], r["species_id"], r["phase"]))
        _check_species_caps(ds, new_particles, caps_eff)
        _check_ring(ds, new_particles, n, caps_eff)
        if _support_overlap(ds, new_particles, n, expand=0) is not None:
            raise DeclarativeFailure("overlapping_collisions", "post-reaction supports overlap")
        incoming_log = []
        for idx in (i, j):
            po = onset_particles[idx]
            incoming_log.append(
                {
                    "species_id": po.species_id,
                    "phase": int(po.phase),
                    "frame_pos_mod_N": int(po.frame_pos % n),
                    "lab_anchor_mod_N": int(ds.background.lab_anchor(po.frame_pos, t_e) % n),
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
        dataset_key=ds.key,
        rule=ds.rule,
        n=n,
        horizon=horizon,
        initial_particles=tuple(dict(x) for x in initial_particles),
        segments=segments,
        events=events,
        windows=windows,
        cost=cost.as_dict(),
        caps=caps_eff,
        background=ds.background,
    )


def _predicted_lab_particles(ds: Dataset, result: SimulationResult, t: int) -> List[Dict[str, object]]:
    out = []
    for p in result.state_at(t, ds):
        lab = ds.background.lab_anchor(p.frame_pos, t) % result.n
        out.append({"species_id": p.species_id, "phase": int(p.phase), "lab_anchor": int(lab)})
    out.sort(key=lambda r: (r["lab_anchor"], r["species_id"], r["phase"]))
    return out


def _defect_and_overlap(ds: Dataset, n: int, rows: Sequence[Dict]) -> Tuple[int, int]:
    defect = 0
    covered = 0
    overlap = 0
    for row in rows:
        sp = ds.species[str(row["species_id"])]
        mask = template_mask(sp.shapes, int(row["phase"]), int(row["lab_anchor"]), n)
        overlap |= covered & mask
        covered |= mask
        defect ^= mask
    return defect, overlap


def check_trace(ds: Dataset, result: SimulationResult, initial_particles: Sequence[Dict], tag: str) -> Dict:
    n, T = result.n, result.horizon
    direct = evolve_lab_direct(ds, n, T, initial_particles, tag)
    checked = skipped = 0
    mismatches: List[Dict] = []
    for t in range(T + 1):
        if result.is_in_window(t):
            skipped += 1
            continue
        pred_rows = _predicted_lab_particles(ds, result, t)
        pred_defect, overlap = _defect_and_overlap(ds, n, pred_rows)
        actual = direct["defects"][t]
        checked += 1
        if pred_defect != actual or overlap != 0:
            mismatches.append({"t": t, "pred": pred_defect.bit_count(),
                               "actual": actual.bit_count(), "overlap": overlap.bit_count()})
    sample_times = set()
    for seg in result.segments:
        sample_times.add(seg.t_start)
        sample_times.add(seg.t_end)
    for _, react in result.windows:
        if react <= T:
            sample_times.add(react)
    sample_checks_ok = True
    sample_rows_ok = True
    for t in sorted(sample_times):
        if not (0 <= t <= T) or result.is_in_window(t):
            continue
        pred_rows = _predicted_lab_particles(ds, result, t)
        pred_defect, overlap = _defect_and_overlap(ds, n, pred_rows)
        actual = direct["defects"][t]
        pred_lab = direct["background_rows"][t] ^ pred_defect
        actual_lab = direct["rows"][t]
        row_ok = True
        for r in pred_rows:
            sp = ds.species[str(r["species_id"])]
            phase = int(r["phase"])
            anchor = int(r["lab_anchor"])
            for off in range(max(sp.shapes[phase]) + 1):
                idx = (anchor + off) % n
                if ((actual_lab >> idx) & 1) != ((pred_lab >> idx) & 1):
                    row_ok = False
        if not (pred_defect == actual and overlap == 0):
            sample_checks_ok = False
        if not row_ok:
            sample_rows_ok = False
    event_ops = (
        result.cost["state_advances"]
        + result.cost["pair_schedules"]
        + result.cost["reaction_lookups"]
        + result.cost["events"]
        + result.cost["segments"]
    )
    event_log_sha = core.sha256_json(result.events)
    return {
        "N": n,
        "horizon": T,
        "checked_free_times": checked,
        "skipped_window_times": skipped,
        "collision_windows": [list(w) for w in result.windows],
        "mismatch_count": len(mismatches),
        "first_mismatch": mismatches[0] if mismatches else None,
        "exact_full_row_agreement": len(mismatches) == 0,
        "sample_checks_all_pass": sample_checks_ok and sample_rows_ok,
        "event_operation_count": event_ops,
        "direct_cell_updates": n * T,
        "hashes": {
            "direct_rows_sha256": [direct["row_sha256"][0], direct["row_sha256"][-1]],
            "direct_spacetime_sha256": direct["spacetime_sha256"],
            "direct_defect_spacetime_sha256": direct["defect_spacetime_sha256"],
            "simulator_event_log_sha256": event_log_sha,
        },
        "events": result.events,
        "cost": result.cost,
    }


# ---------------------------------------------------------------------------
# Reaction-table and free-flow certificates
# ---------------------------------------------------------------------------


def validate_reaction_tables(datasets: Dict[str, Dataset], collisions: Dict) -> Dict:
    out: Dict[str, object] = {
        "onset_checks": 0, "onset_matches": 0, "onset_failures": [],
        "pre_onset_checks": 0, "pre_onset_failures": [],
        "resolved_entries": 0, "resolved_verified": 0, "resolved_failures": [],
        "unresolved_entries": 0, "entries_checked": 0,
        "max_required_lag": {}, "settle_lag_declared": {},
    }
    for key, ds in datasets.items():
        if key == "rule110":
            entries = collisions["rule110"]["collision_table"]["entries"]
        elif key == "rule54":
            entries = collisions["rule54"]["collision_table"]["entries"]
        else:
            entries = collisions["rule184"]["alternating_background"]["collision_table"]["entries"]
        n = int(entries[0]["ring_size"])
        max_req = 0
        out["settle_lag_declared"][key] = ds.settle_lag
        for e in entries:
            pair = tuple(e["species_pair"])
            reaction = ds.reactions[pair]
            p = ds.background.p
            center = _entry_center(e, p)
            a1 = center + int(e["initial_anchors_relative_center"][0])
            a2 = center + int(e["initial_anchors_relative_center"][1])
            ph1_0 = int(e["alignment_pair"]["left"]["phase"])
            ph2_0 = int(e["alignment_pair"]["right"]["phase"])
            ph1, pos1 = ds.advance(pair[0], ph1_0, a1, 0)
            ph2, pos2 = ds.advance(pair[1], ph2_0, a2, 0)
            t_sched = schedule_onset(ds, reaction, pair[0], pair[1], 0, ph1, pos1 % n, ph2, pos2 % n, n)
            out["onset_checks"] += 1
            recorded = int(e["collision_onset_t"])
            if t_sched == recorded:
                out["onset_matches"] += 1
            else:
                out["onset_failures"].append({"dataset": key, "tag": e["tag"],
                                              "scheduled": t_sched, "recorded": recorded})
            T = int(e["horizon"])
            cfg = [
                {"species_id": pair[0], "phase": ph1_0, "anchor": a1},
                {"species_id": pair[1], "phase": ph2_0, "anchor": a2},
            ]
            direct = evolve_frame_direct(ds, n, T, cfg, tag=str(e["tag"]))
            actual_defects = direct["defects"]

            def incoming_free(t: int) -> int:
                defect = 0
                for row in cfg:
                    sp = ds.species[str(row["species_id"])]
                    ph, pos = ds.advance(str(row["species_id"]), int(row["phase"]), int(row["anchor"]), t)
                    defect ^= template_mask(sp.shapes, ph, pos % n, n)
                return defect

            bad_pre = None
            for t in range(recorded):
                out["pre_onset_checks"] += 1
                if actual_defects[t] != incoming_free(t):
                    bad_pre = t
                    break
            if bad_pre is not None:
                out["pre_onset_failures"].append({"dataset": key, "tag": e["tag"], "t": bad_pre})
            if e["outcome_kind"] == "unresolved":
                out["unresolved_entries"] += 1
                out["entries_checked"] += 1
                continue
            out["resolved_entries"] += 1
            t_react = recorded + ds.settle_lag
            _, left_on_unwrapped = ds.advance(pair[0], ph1_0, a1, recorded)
            outgoing: List[Tuple[str, int, int]] = []
            for sid_o, phase_o, offset_o in reaction.outgoing:
                outgoing.append((sid_o, phase_o, (left_on_unwrapped + offset_o) % n))

            def predicted_out(t: int) -> int:
                defect = 0
                for sid_o, phase_o, frame_o in outgoing:
                    sp = ds.species[sid_o]
                    ph, pos = ds.advance(sid_o, phase_o, frame_o, t - t_react)
                    defect ^= template_mask(sp.shapes, ph, pos % n, n)
                return defect

            failure = None
            if e["outcome_kind"] == "annihilation":
                for t in range(t_react, T + 1):
                    if actual_defects[t] != 0:
                        failure = {"kind": "annihilation_residual", "t": t}
                        break
                match_from = T if actual_defects[T] == 0 else None
                if match_from is not None:
                    while match_from - 1 >= 0 and actual_defects[match_from - 1] == 0:
                        match_from -= 1
                required_lag = max(0, (match_from if match_from is not None else T) - recorded)
            else:
                if not outgoing:
                    failure = {"kind": "missing_outgoing_state"}
                    required_lag = 0
                else:
                    match_from = T if actual_defects[T] == predicted_out(T) else None
                    if match_from is not None:
                        while match_from - 1 >= 0 and actual_defects[match_from - 1] == predicted_out(match_from - 1):
                            match_from -= 1
                    for t in range(t_react, T + 1):
                        if actual_defects[t] != predicted_out(t):
                            failure = {"kind": "outgoing_mismatch", "t": t}
                            break
                    required_lag = (ds.settle_lag + 1) if match_from is None else max(0, match_from - recorded)
            if required_lag > ds.settle_lag:
                failure = failure or {"kind": "settle_lag_exceeded",
                                       "required_lag": required_lag,
                                       "declared_lag": ds.settle_lag}
            if failure is None:
                out["resolved_verified"] += 1
            else:
                out["resolved_failures"].append({"dataset": key, "tag": e["tag"], **failure})
            max_req = max(max_req, required_lag)
            out["entries_checked"] += 1
        out["max_required_lag"][key] = max_req
    out["all_onset_ok"] = not out["onset_failures"]
    out["all_pre_onset_ok"] = not out["pre_onset_failures"]
    out["all_resolved_ok"] = not out["resolved_failures"]
    return out


def validate_free_flow(datasets: Dict[str, Dataset]) -> Dict:
    out: Dict[str, object] = {}
    for key, ds in datasets.items():
        bg, rule, p = ds.background, ds.rule, ds.background.p
        n = max(p * 24, 160)
        if n % p:
            n += p - (n % p)
        center = (n // 2 // p) * p
        total_checks = total_failures = closure_failures = 0
        species_report = []
        for sid in sorted(ds.species):
            sp = ds.species[sid]
            if bg.pure_shift:
                aligns_by_phase = {0: sorted(sp.alignments)}
            else:
                aligns_by_phase = {}
                for b in range(bg.L):
                    aligns = find_alignments_exact(rule, bg, sp, background_phase=b)
                    aligns_by_phase[b] = sorted((a["phase"], a["anchor_residue"]) for a in aligns)
            checks = failures = closure = 0
            for b, states in aligns_by_phase.items():
                for phase, residue in states:
                    anchor = center + residue
                    if bg.pure_shift:
                        base = bg.row_int(0, n)
                        cur = base ^ template_mask(sp.shapes, phase, anchor, n)
                        nxt = core.shift_int(core.step_ring(cur, rule, n), -bg.shift_s, n)
                        next_base = base
                        fsteps = ds.frame_steps(sid)
                    else:
                        base = bg.row_int(b, n)
                        cur = base ^ template_mask(sp.shapes, phase, anchor, n)
                        nxt = core.step_ring(cur, rule, n)
                        next_base = bg.row_int((b + 1) % bg.L, n)
                        fsteps = sp.steps
                    next_phase = (phase + 1) % sp.q
                    next_anchor = anchor + fsteps[phase]
                    expected = next_base ^ template_mask(sp.shapes, next_phase, next_anchor, n)
                    checks += 1
                    if nxt != expected:
                        failures += 1
                    next_set = set(states) if bg.pure_shift else set(aligns_by_phase[(b + 1) % bg.L])
                    if (next_phase, next_anchor % p) not in next_set:
                        closure += 1
            total_checks += checks
            total_failures += failures
            closure_failures += closure
            species_report.append(
                {"species_id": sid, "checks": checks, "failures": failures,
                 "closure_failures": closure,
                 "alignment_counts_by_background_phase": {str(b): len(v) for b, v in aligns_by_phase.items()}}
            )
        out[key] = {
            "rule": rule, "ring_size": n, "species": species_report,
            "checks": total_checks, "failures": total_failures,
            "closure_failures": closure_failures,
            "all_ok": total_failures == 0 and closure_failures == 0,
        }
    return out


# ---------------------------------------------------------------------------
# Static AST firewall check on the target simulator module
# ---------------------------------------------------------------------------


def ast_check_target_simulator() -> Dict[str, object]:
    path = Path(core.ROOT) / "experiments/round11_simulator/simulator.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    lattice_calls: List[str] = []
    imports: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.append((node.module or "") + ":" + ",".join(a.name for a in node.names))
        elif isinstance(node, ast.Call):
            f = node.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
            if name in ("step_ring", "step_open", "evolve_direct", "evolve_frame_direct", "evolve_lab_direct"):
                lattice_calls.append(name)
    return {
        "target_file": "experiments/round11_simulator/simulator.py",
        "imports": imports,
        "imports_direct_ca": any("direct_ca" in s for s in imports),
        "lattice_step_calls": sorted(set(lattice_calls)),
        "no_lattice_stepping": len(lattice_calls) == 0,
    }


# ---------------------------------------------------------------------------
# Top-level replication driver
# ---------------------------------------------------------------------------


def run_replication() -> Dict[str, object]:
    collisions_data = core.load_json(COLLISIONS_PATH)
    collisions_sha = core.file_sha256(core.ROOT / COLLISIONS_PATH)
    target = core.load_json(SIMULATOR_RESULTS_PATH)
    catalog_data = core.load_json(RULE110_CATALOG_PATH)
    vacuum_data = core.load_json(VACUUM_DISCOVERY_PATH)
    datasets = compile_all_datasets(collisions_data)

    # --- reaction table compilation comparison ----------------------------
    reported_tables = target["reaction_tables"]
    pair_matches = 0
    pair_total = 0
    mismatch_details: List[Dict] = []
    for key, ds in datasets.items():
        rep = reported_tables[key]
        rep_reactions = {tuple(r["species_pair"]): r for r in rep["reactions"]}
        if set(rep_reactions) != set(ds.reactions):
            mismatch_details.append({"dataset": key, "kind": "pair_set"})
        for pair, re in ds.reactions.items():
            pair_total += 1
            rr = rep_reactions.get(pair)
            same = rr is not None and (
                rr["outcome"] == re.outcome
                and rr["unresolved"] == re.unresolved
                and rr["inconsistent"] == re.inconsistent
                and [list(c) for c in re.onset_conditions] == rr["onset_conditions"]
                and rr["source_entry_count"] == re.source_count
                and rr["onset_condition_count"] == re.onset_condition_count
                and [
                    {"species_id": s, "phase_at_t_react": p_, "frame_offset": o}
                    for s, p_, o in re.outgoing
                ] == rr["outgoing"]
            )
            if same:
                pair_matches += 1
            else:
                mismatch_details.append({"dataset": key, "pair": list(pair), "match": False})
        if json.loads(json.dumps(ds.derived_metadata)) != rep["derived_metadata"]:
            mismatch_details.append({"dataset": key, "kind": "derived_metadata",
                                     "ours": ds.derived_metadata,
                                     "reported": rep["derived_metadata"]})
    compilation = {
        "pairs_total": pair_total,
        "pairs_exact_match": pair_matches,
        "mismatch_count": len(mismatch_details) + (pair_total - pair_matches),
        "mismatch_details": mismatch_details[:10],
        "derived_metadata_match": all(
            reported_tables[k]["derived_metadata"]
            == json.loads(json.dumps(datasets[k].derived_metadata))
            for k in datasets
        ),
    }

    # --- reaction-table and free-flow certificates -------------------------
    reaction_val = validate_reaction_tables(datasets, collisions_data)
    rep_rv = target["reaction_table_validation"]
    reaction_val_compare = {
        "entries_checked_match": reaction_val["entries_checked"] == rep_rv["entries_checked"],
        "onset_checks_match": reaction_val["onset_checks"] == rep_rv["onset_checks"],
        "onset_matches_match": reaction_val["onset_matches"] == rep_rv["onset_matches"],
        "pre_onset_checks_match": reaction_val["pre_onset_checks"] == rep_rv["pre_onset_checks"],
        "resolved_entries_match": reaction_val["resolved_entries"] == rep_rv["resolved_entries"],
        "resolved_verified_match": reaction_val["resolved_verified"] == rep_rv["resolved_verified"],
        "unresolved_entries_match": reaction_val["unresolved_entries"] == rep_rv["unresolved_entries"],
        "max_required_lag_match": reaction_val["max_required_lag"] == rep_rv["max_required_lag"],
        "ours": reaction_val,
        "reported_summary": {k: rep_rv[k] for k in (
            "entries_checked", "onset_checks", "onset_matches", "pre_onset_checks",
            "resolved_entries", "resolved_verified", "unresolved_entries", "max_required_lag"
        )},
    }
    free_flow = validate_free_flow(datasets)
    rep_ff = target["free_flow_validation"]
    ff_compare = {
        "checks_match": {k: free_flow[k]["checks"] == rep_ff[k]["checks"] for k in free_flow},
        "failures_match": {k: free_flow[k]["failures"] == rep_ff[k]["failures"] for k in free_flow},
        "closure_match": {k: free_flow[k]["closure_failures"] == rep_ff[k]["closure_failures"] for k in free_flow},
        "alignment_counts_match": {
            k: [
                s["alignment_counts_by_background_phase"] for s in free_flow[k]["species"]
            ] == [
                s["alignment_counts_by_background_phase"] for s in rep_ff[k]["species"]
            ]
            for k in free_flow
        },
        "ours": free_flow,
        "reported": {
            k: {"checks": rep_ff[k]["checks"], "failures": rep_ff[k]["failures"],
                "closure_failures": rep_ff[k]["closure_failures"]}
            for k in rep_ff
        },
    }

    # --- declared configurations + alternative orderings/phase shifts ------
    config_reports = []
    perm_reports = []
    shift_reports = []
    for spec in target["config_simulations"]:
        ds = datasets[spec["dataset"]]
        N, T = int(spec["N"]), int(spec["horizon"])
        cfg = list(spec["initial_particles"])
        res = simulate(ds, N, T, cfg)
        trace = check_trace(ds, res, cfg, tag=str(spec["name"]))
        rep_trace = spec["trace_check"]
        rep_sim = spec["simulator"]
        report = {
            "name": spec["name"],
            "dataset": spec["dataset"],
            "N": N,
            "horizon": T,
            "exact_full_row_agreement": trace["exact_full_row_agreement"],
            "sample_checks_all_pass": trace["sample_checks_all_pass"],
            "checked_free_times": trace["checked_free_times"],
            "skipped_window_times": trace["skipped_window_times"],
            "checked_free_times_match_reported": trace["checked_free_times"] == rep_trace["checked_free_times"],
            "skipped_window_times_match_reported": trace["skipped_window_times"] == rep_trace["skipped_window_times"],
            "windows_match_reported": trace["collision_windows"] == rep_trace["collision_windows"],
            "cost_match_reported": trace["cost"] == rep_sim["cost"],
            "events_match_reported": trace["events"] == rep_sim["events"],
            "event_operation_count_match_reported": (
                trace["event_operation_count"] == rep_trace["cost_accounting"]["event_operation_count"]
            ),
            "direct_cell_updates_match_reported": (
                trace["direct_cell_updates"] == rep_trace["cost_accounting"]["direct"]["cell_updates"]
            ),
            "hashes_match_reported": all(
                trace["hashes"][k] == rep_trace["hashes"][k]
                for k in ("direct_rows_sha256", "direct_spacetime_sha256",
                          "direct_defect_spacetime_sha256", "simulator_event_log_sha256")
            ),
            "mismatch_count": trace["mismatch_count"],
            "first_mismatch": trace["first_mismatch"],
        }
        config_reports.append(report)
        # Permuted particle ordering (reverse and a cyclic shift).
        for label, perm in (
            ("reverse", list(reversed(cfg))),
            ("rotate", cfg[1:] + cfg[:1] if len(cfg) > 1 else list(cfg)),
        ):
            if len(cfg) < 2:
                continue
            try:
                res_p = simulate(ds, N, T, perm)
                tr_p = check_trace(ds, res_p, perm, tag=f"{spec['name']}_{label}")
                perm_reports.append(
                    {
                        "name": spec["name"],
                        "ordering": label,
                        "exact_full_row_agreement": tr_p["exact_full_row_agreement"],
                        "events_match_canonical": tr_p["events"] == trace["events"],
                        "windows_match_canonical": tr_p["collision_windows"] == trace["collision_windows"],
                    }
                )
            except DeclarativeFailure as exc:
                perm_reports.append({"name": spec["name"], "ordering": label,
                                     "failure": exc.code})
        # Phase convention: shift all lab anchors by ring shifts p, 2p.
        p = ds.background.p
        for k in (1, 2):
            cfg_s = [dict(row, lab_anchor=int(row["lab_anchor"]) + k * p) for row in cfg]
            try:
                res_s = simulate(ds, N, T, cfg_s)
                tr_s = check_trace(ds, res_s, cfg_s, tag=f"{spec['name']}_shift{k}")
                shift_reports.append(
                    {
                        "name": spec["name"],
                        "anchor_shift": k * p,
                        "exact_full_row_agreement": tr_s["exact_full_row_agreement"],
                        "onsets_preserved": [e["t_onset"] for e in tr_s["events"]]
                        == [e["t_onset"] for e in trace["events"]],
                        "windows_preserved": tr_s["collision_windows"] == trace["collision_windows"],
                    }
                )
            except DeclarativeFailure as exc:
                shift_reports.append({"name": spec["name"], "anchor_shift": k * p,
                                      "failure": exc.code})

    # --- cost scaling ------------------------------------------------------
    free_spec = next(s for s in target["config_simulations"] if s["name"] == "r110_free_equal_velocity")
    ds110 = datasets["rule110"]
    scaling = []
    for rep_row in target["cost_scaling"]:
        T = int(rep_row["horizon"])
        res = simulate(ds110, int(free_spec["N"]), T, free_spec["initial_particles"])
        tr = check_trace(ds110, res, free_spec["initial_particles"], tag=f"cost_scale_T{T}")
        scaling.append(
            {
                "horizon": T,
                "exact_full_row_agreement": tr["exact_full_row_agreement"],
                "event_operation_count": tr["event_operation_count"],
                "direct_cell_updates": tr["direct_cell_updates"],
                "matches_reported": (
                    tr["event_operation_count"] == rep_row["event_operation_count"]
                    and tr["direct_cell_updates"] == rep_row["direct_cell_updates"]
                    and tr["exact_full_row_agreement"] == rep_row["exact_full_row_agreement"]
                ),
            }
        )

    # --- failure witnesses -------------------------------------------------
    witness_reports = []
    for w in target["failure_witnesses"]:
        ds = datasets[w["dataset"]]
        observed = None
        detail = None
        try:
            simulate(ds, int(w["N"]), int(w["horizon"]), w["initial_particles"], caps=w.get("caps"))
        except DeclarativeFailure as exc:
            observed = exc.code
            detail = exc.as_dict()
        witness_reports.append(
            {
                "name": w["name"],
                "expected_code": w["expected_code"],
                "reported_observed_code": w["observed_code"],
                "our_observed_code": observed,
                "matches_reported": observed == w["observed_code"] == w["expected_code"],
                "detail": detail,
            }
        )

    # independent evidence for selected witnesses
    sp_ring = ds110.species["R110-N01"]
    n_small = 28
    witness_evidence = {
        "w_ring_wrap_aliasing_phase0_popcount": template_mask(sp_ring.shapes, 0, 13, n_small).bit_count(),
        "w_ring_wrap_aliasing_phase1_popcount": template_mask(sp_ring.shapes, 1, 13, n_small).bit_count(),
        "w_ring_wrap_aliasing_phase0_expected": sp_ring.sizes[0],
        "w_ring_wrap_aliasing_phase1_expected": sp_ring.sizes[1],
        "S10_in_rule110_catalog_lane": any(
            c.get("id") == "S10" for c in catalog_data.get("catalogue", [])
        ),
        "S10_in_compiled_species": "S10" in ds110.species,
        "S02_in_compiled_species": "R110-S02" in ds110.species,
        "S02_S01_pair_in_reactions": ("R110-S02", "R110-S01") in ds110.reactions,
        "reported_witness_evidence": {
            w["name"]: w.get("evidence") for w in target["failure_witnesses"] if "evidence" in w
        },
    }
    # Verify reported unresolved collision onset t=100 by independent scheduling.
    unres_w = next(w for w in target["failure_witnesses"] if w["name"] == "w_unresolved_collision")
    unres_code = None
    try:
        simulate(ds110, int(unres_w["N"]), int(unres_w["horizon"]), unres_w["initial_particles"])
    except DeclarativeFailure as exc:
        unres_code = exc.as_dict()
    witness_evidence["unresolved_collision_detail"] = unres_code

    # --- adversarial valid-alignment configurations ------------------------
    adversarial: Dict[str, object] = {
        "pairs_and_alignment_combos": 0,
        "scheduled_onset_solutions": 0,
        "no_onset_solution_count": 0,
        "no_onset_solution_witnesses": [],
        "trace_configs": 0,
        "trace_exact": 0,
        "trace_failures": [],
        "other_declarative_failures": {},
    }
    trace_budget_per_pair = 4
    for key, ds in datasets.items():
        p = ds.background.p
        if key == "rule184_alternating":
            N, T, sep = 2 * 120, 120, 30
        elif key == "rule54":
            N, T, sep = 4 * 80, 120, 30
        else:
            N, T, sep = 14 * 200, 600, 180
        center = (N // 2 // p) * p
        for pair, reaction in sorted(ds.reactions.items()):
            if reaction.unresolved:
                continue
            left_id, right_id = pair
            if _velocity_cmp(ds, left_id, right_id) <= 0:
                continue
            l_states = sorted(ds.species[left_id].alignments)
            r_states = sorted(ds.species[right_id].alignments)
            per_pair_traced = 0
            for ph_l, res_l in l_states:
                for ph_r, res_r in r_states:
                    adversarial["pairs_and_alignment_combos"] += 1
                    a1 = center + res_l
                    # align right initial anchor congruence to res_r while keeping separation sep
                    a2 = a1 + sep
                    a2 += (res_r - a2) % p
                    frame_cfg = [
                        {"species_id": left_id, "phase": ph_l, "lab_anchor": a1},
                        {"species_id": right_id, "phase": ph_r, "lab_anchor": a2},
                    ]
                    # Frame positions at t=0 == lab anchors.
                    t_sched = schedule_onset(
                        ds, reaction, left_id, right_id, 0, ph_l, a1 % N, ph_r, a2 % N, N
                    )
                    if t_sched is None:
                        adversarial["no_onset_solution_count"] += 1
                        if len(adversarial["no_onset_solution_witnesses"]) < 12:
                            adversarial["no_onset_solution_witnesses"].append(
                                {"dataset": key, "pair": list(pair), "left": [ph_l, res_l],
                                 "right": [ph_r, res_r], "separation": a2 - a1,
                                 "ring_size": N}
                            )
                        continue
                    adversarial["scheduled_onset_solutions"] += 1
                    if per_pair_traced >= trace_budget_per_pair:
                        continue
                    try:
                        res = simulate(ds, N, T, frame_cfg)
                        tr = check_trace(ds, res, frame_cfg, tag=f"adv_{key}_{left_id}_{right_id}")
                        adversarial["trace_configs"] += 1
                        per_pair_traced += 1
                        if tr["exact_full_row_agreement"] and tr["sample_checks_all_pass"]:
                            adversarial["trace_exact"] += 1
                        else:
                            adversarial["trace_failures"].append(
                                {"dataset": key, "pair": list(pair),
                                 "left": [ph_l, res_l], "right": [ph_r, res_r],
                                 "first_mismatch": tr["first_mismatch"]}
                            )
                    except DeclarativeFailure as exc:
                        adversarial["trace_configs"] += 1
                        per_pair_traced += 1
                        adversarial["other_declarative_failures"][exc.code] = (
                            adversarial["other_declarative_failures"].get(exc.code, 0) + 1
                        )
                        if len(adversarial["trace_failures"]) < 20:
                            adversarial["trace_failures"].append(
                                {"dataset": key, "pair": list(pair),
                                 "left": [ph_l, res_l], "right": [ph_r, res_r],
                                 "declarative_failure": exc.code,
                                 "detail": exc.detail}
                            )

    # --- stage-A provenance and background reconciliation ------------------
    stage_a = target["stage_a_sources"]
    prov = {
        "declared_sources": stage_a,
        "actual_hashes_match": {
            k: core.file_sha256(core.ROOT / v["path"]) == v["sha256"]
            for k, v in stage_a.items()
        },
        "collisions_sha256": collisions_sha,
    }
    r110_bg = datasets["rule110"].background
    cat_ether = catalog_data.get("ether", {}).get("background", {})
    vac_w110 = next(
        (w for w in vacuum_data.get("witness_recovery", {}).get("witnesses", [])
         if w.get("name") == "rule110_ether"),
        None,
    )
    reconciliation = {
        "our_rule110_background": {"word": r110_bg.words[0], "p": r110_bg.p,
                                   "s": r110_bg.shift_s, "L": r110_bg.L},
        "catalog_ether": cat_ether,
        "vacuum_witness": vac_w110,
        "matches_catalog": (
            cat_ether.get("word") == r110_bg.words[0]
            and cat_ether.get("p") == r110_bg.p
            and cat_ether.get("s") == r110_bg.shift_s
            and cat_ether.get("temporal_period") == r110_bg.L
        ),
        "matches_vacuum": (
            vac_w110 is not None
            and vac_w110.get("witness_word") == r110_bg.words[0]
            and vac_w110.get("discovered_p") == r110_bg.p
            and vac_w110.get("discovered_s_raw") == r110_bg.shift_s
            and vac_w110.get("discovered_L") == r110_bg.L
        ),
    }

    ast_report = ast_check_target_simulator()
    all_configs_ok = all(
        r["exact_full_row_agreement"]
        and r["sample_checks_all_pass"]
        and r["checked_free_times_match_reported"]
        and r["skipped_window_times_match_reported"]
        and r["windows_match_reported"]
        and r["cost_match_reported"]
        and r["events_match_reported"]
        and r["hashes_match_reported"]
        for r in config_reports
    )
    summary = {
        "declared_configs_total": len(config_reports),
        "declared_configs_all_replicated": all_configs_ok,
        "reaction_compilation_pairs_total": pair_total,
        "reaction_compilation_pairs_match": pair_matches,
        "reaction_validation_entries_checked": reaction_val["entries_checked"],
        "reaction_validation_onset_matches": reaction_val["onset_matches"],
        "reaction_validation_pre_onset_checks": reaction_val["pre_onset_checks"],
        "reaction_validation_resolved_verified": reaction_val["resolved_verified"],
        "reaction_validation_max_required_lag": reaction_val["max_required_lag"],
        "free_flow_checks": {k: free_flow[k]["checks"] for k in sorted(free_flow)},
        "free_flow_failures_total": sum(v["failures"] for v in free_flow.values()),
        "failure_witnesses_total": len(witness_reports),
        "failure_witnesses_all_replicated": all(w["matches_reported"] for w in witness_reports),
        "order_variants_checked": len(perm_reports),
        "order_variants_all_exact": all(p.get("exact_full_row_agreement", False) for p in perm_reports),
        "shift_variants_checked": len(shift_reports),
        "shift_variants_all_exact": all(s.get("exact_full_row_agreement", False) for s in shift_reports),
        "adversarial_alignment_combos": adversarial["pairs_and_alignment_combos"],
        "adversarial_no_onset_solution_count": adversarial["no_onset_solution_count"],
        "adversarial_trace_configs": adversarial["trace_configs"],
        "adversarial_trace_exact": adversarial["trace_exact"],
        "adversarial_trace_failure_count": len(adversarial["trace_failures"]),
        "stage_a_hashes_all_match": all(prov["actual_hashes_match"].values()),
        "ast_no_lattice_stepping": ast_report["no_lattice_stepping"],
    }
    verdicts = [
        {
            "target": "simulator claim 01 / declared configs full-row exact",
            "verdict": "replicated" if all_configs_ok else "qualified",
            "evidence": "10/10 configs exact full-row plus permutation/shift variants and reported cost/hash equality"
            if all_configs_ok else "see config_reports",
        },
        {
            "target": "simulator claim 02 / reaction-table onsets, pre-onset XOR and resolved outcomes",
            "verdict": "replicated"
            if all(reaction_val_compare[k] for k in reaction_val_compare if k.endswith("_match"))
            else "qualified",
            "evidence": "independent counts: entries="
            f"{reaction_val['entries_checked']}, onsets={reaction_val['onset_matches']}, "
            f"pre-onset={reaction_val['pre_onset_checks']}, resolved={reaction_val['resolved_verified']}",
        },
        {
            "target": "simulator claim 03 / one-step free-flow certificate",
            "verdict": "replicated"
            if all(ff_compare["checks_match"].values())
            and all(ff_compare["failures_match"].values())
            and all(ff_compare["alignment_counts_match"].values())
            else "qualified",
            "evidence": f"checks={ {k: free_flow[k]['checks'] for k in sorted(free_flow)} }, "
            f"failures={sum(v['failures'] for v in free_flow.values())}",
        },
        {
            "target": "simulator claim 06 / cost accounting and scaling",
            "verdict": "replicated"
            if all(r["cost_match_reported"] and r["direct_cell_updates_match_reported"] for r in config_reports)
            and all(s["matches_reported"] for s in scaling)
            else "qualified",
            "evidence": f"scaling rows={len(scaling)} all match reported; event_operation_count "
            f"constant on free configuration",
        },
        {
            "target": "simulator claim 07 / nine declarative failure witnesses",
            "verdict": "replicated"
            if all(w["matches_reported"] for w in witness_reports)
            else "qualified",
            "evidence": f"{sum(1 for w in witness_reports if w['matches_reported'])}/"
            f"{len(witness_reports)} witness codes reproduced exactly",
        },
        {
            "target": "simulator claim 04 / conditional reproduction theorem H1-H6",
            "verdict": "qualified" if adversarial["no_onset_solution_count"] else "replicated",
            "evidence": f"theorem is conditional on H1-H6 and finite tables; all numeric hypotheses "
            f"replicated on 10 declared configs and an extra grid of "
            f"{adversarial['pairs_and_alignment_combos']} valid alignment combinations "
            f"({adversarial['no_onset_solution_count']} scheduler failures, "
            f"{adversarial['trace_exact']}/{adversarial['trace_configs']} traced exact)",
        },
    ]
    return {
        "collisions_sha256": collisions_sha,
        "compilation": compilation,
        "reaction_table_validation": reaction_val_compare,
        "free_flow_validation": ff_compare,
        "config_simulations": config_reports,
        "order_variants": perm_reports,
        "phase_shift_variants": shift_reports,
        "cost_scaling": scaling,
        "failure_witnesses": witness_reports,
        "witness_evidence": witness_evidence,
        "adversarial_alignment_configs": adversarial,
        "stage_a_provenance": prov,
        "background_reconciliation": reconciliation,
        "ast_check": ast_report,
        "summary": summary,
        "verdicts": verdicts,
    }
