"""Compile Stage-A data into a particle/reaction automaton for the simulator.

The merged Stage-A lane ``round11_collisions`` publishes exact discovered
species and pairwise collision tables as JSON.  This module reads those files
as data (recording SHA-256 hashes) and compiles them into the exact event
automaton consumed by :mod:`experiments.round11_simulator.simulator`:

* background trajectory (periodic words, spatial period ``p``, temporal period
  ``L``, pure-shift integer ``s`` when present);
* species catalogue (``q``, ``e``, lab step schedule, defect shapes, valid
  alignments);
* reaction table: for every ordered approaching species pair in the merged
  table, the set of exact collision-onset conditions, the resolved outgoing
  particle state(s) at a declared reaction time, or an explicit ``unresolved``
  marker.

Compilation uses exact integer arithmetic only.  The only cell-level stepping
done here is the bounded exact alignment check for species whose alignment set
is missing from the merged data (Rule-54 collision-emergent ``R54-N01``); this
happens at table-compilation time and is recorded as derived metadata.  The
event simulator itself never steps a lattice row.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from math import gcd

from . import core

STAGE_A_FILES = {
    "collisions": "experiments/round11_collisions/data/results.json",
    "rule110_catalog": "experiments/round11_rule110_catalog/data/results.json",
    "object_discovery": "experiments/round11_object_discovery/data/results.json",
    "vacuum_discovery": "experiments/round11_vacuum_discovery/data/results.json",
}

# Declared reaction settling lags (in lab steps) for each dataset.  They are
# upper bounds on the measured ``settle_time - onset_time`` over every resolved
# entry of the merged table; ``run_all`` verifies them exactly against direct
# CA evolution.  A reaction is consumed at ``t_react = onset + settle_lag``.
DATASET_SETTLE_LAG = {
    "rule110": 80,
    "rule54": 1,
    "rule184_alternating": 0,
}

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
    reduced_velocity: Tuple[int, int]
    source: str

    @property
    def velocity_string(self) -> str:
        return f"{self.reduced_velocity[0]}/{self.reduced_velocity[1]}"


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
            raise ValueError("ring size must be a multiple of the background period")
        return core.word_to_int(self.words[t % self.L], n)

    def frame_anchor(self, lab_anchor: int, t: int) -> int:
        """Convert a lab-frame anchor at lab time ``t`` to frame coordinates."""
        if self.pure_shift:
            return lab_anchor - self.shift_s * t  # type: ignore[operator]
        return lab_anchor

    def lab_anchor(self, frame_anchor: int, t: int) -> int:
        if self.pure_shift:
            return frame_anchor + self.shift_s * t  # type: ignore[operator]
        return frame_anchor


@dataclass
class ReactionEntry:
    species_pair: Tuple[str, str]
    outcome: str  # "annihilation" | "emergent" | "unresolved" | "resolved_known"
    onset_conditions: Tuple[Tuple[int, ...], ...]
    settle_lag: int
    # Outgoing components: (species_id, phase_at_t_react, frame offset at t_react
    # relative to the incoming left anchor's frame position at collision onset).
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
    reactions: Dict[Tuple[str, str], ReactionEntry]
    caps: Dict[str, int]
    settle_lag: int
    derived_metadata: Dict[str, object] = field(default_factory=dict)

    # -- frame-aware species helpers -------------------------------------
    def frame_steps(self, species_id: str) -> Tuple[int, ...]:
        sp = self.species[species_id]
        if self.background.pure_shift:
            s = self.background.shift_s
            assert s is not None
            return tuple(step - s for step in sp.steps)
        return sp.steps

    def advance(self, species_id: str, phase: int, frame_pos: int, dt: int) -> Tuple[int, int]:
        sp = self.species[species_id]
        return core.advance_species(self.frame_steps(species_id), sp.q, phase, frame_pos, dt)

    def species_state_period(self, species_id: str) -> int:
        sp = self.species[species_id]
        return core.species_state_period(
            sp.q, self.frame_steps(species_id), self.background.p, self.background.L_eff
        )

    def pair_state_period(self, species_a: str, species_b: str) -> int:
        return core.lcm(self.species_state_period(species_a), self.species_state_period(species_b))

    def relative_velocity(self, species_a: str, species_b: str) -> Tuple[int, int]:
        """Exact lab (== frame) relative velocity ``v_a - v_b`` as a fraction."""
        ea, qa = self.species[species_a].e, self.species[species_a].q
        eb, qb = self.species[species_b].e, self.species[species_b].q
        num = ea * qb - eb * qa
        den = qa * qb
        if num == 0:
            return 0, 1
        g = gcd(abs(num), den)
        return num // g, den // g


# ---------------------------------------------------------------------------
# Stage-A data loading
# ---------------------------------------------------------------------------


def load_stage_a_data(root: Path) -> Dict[str, Dict[str, object]]:
    """Load all merged Stage-A JSON data files and record exact hashes."""
    out: Dict[str, Dict[str, object]] = {}
    for key, rel in STAGE_A_FILES.items():
        path = root / rel
        if not path.exists():
            out[key] = {"path": rel, "present": False, "sha256": None, "data": None}
            continue
        raw = path.read_bytes()
        out[key] = {
            "path": rel,
            "present": True,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "data": json.loads(raw.decode("utf-8")),
        }
    return out


# ---------------------------------------------------------------------------
# Own bounded alignment check (compile-time metadata only)
# ---------------------------------------------------------------------------


def find_alignments_exact(
    rule: int,
    background: Background,
    species: Species,
    background_phase: int = 0,
    align_horizon: Optional[int] = None,
    ring_periods: int = 24,
) -> List[Dict[str, int]]:
    """Exact finite check of every ``(phase, anchor_residue)`` placement.

    A placement is valid iff starting from the species shape at that phase and
    anchor residue on ``B_{background_phase}`` reproduces the whole species
    cycle exactly for ``align_horizon`` steps.  Finite-horizon certificate only.
    """
    p = background.p
    L = background.L
    n = max(p * ring_periods, 2 * species.defect_width + 2 * p)
    if n % p:
        n += p - (n % p)
    q = species.q
    if align_horizon is None:
        align_horizon = max(2 * q + 2 * L + 12, 32)
    center = (n // 2 // p) * p
    b0 = background_phase % L
    rows: List[int] = []
    for t in range(align_horizon + 1):
        rows.append(background.row_int(b0 + t, n))
    out: List[Dict[str, int]] = []
    for phase0 in range(q):
        for a0 in range(p):
            anchor = center + a0
            d0 = core.template_mask(species.shapes, phase0, anchor, n)
            cur = rows[0] ^ d0
            ok = True
            for t in range(align_horizon + 1):
                if (cur ^ rows[t]) != core.template_mask(
                    species.shapes,
                    (phase0 + t) % q,
                    anchor + _step_displacement(species.steps, q, phase0, t),
                    n,
                ):
                    ok = False
                    break
                if t < align_horizon:
                    cur = core.step_ring(cur, rule, n)
            if ok:
                out.append({"phase": phase0, "anchor_residue": a0})
    return out


def _step_displacement(steps: Sequence[int], q: int, phase0: int, t: int) -> int:
    _, pos = core.advance_species(steps, q, phase0, 0, t)
    return pos


# ---------------------------------------------------------------------------
# Reaction-table compilation
# ---------------------------------------------------------------------------


def _species_from_dict(raw: Dict, source: str) -> Species:
    e = int(raw["e"])
    q = int(raw["q"])
    alignments = {
        (int(a["phase"]), int(a["anchor_residue"]))
        for a in raw.get("alignments", [])
    }
    return Species(
        species_id=str(raw["species_id"]),
        q=q,
        e=e,
        steps=tuple(int(x) for x in raw["steps"]),
        shapes=tuple(tuple(int(o) for o in sh) for sh in raw["shapes"]),
        sizes=tuple(int(x) for x in raw["sizes"]),
        defect_width=int(raw["defect_width"]),
        alignments=alignments,
        reduced_velocity=core.reduced_velocity(q, e),
        source=source,
    )


def _dataset_source(data: Dict, key: str) -> Tuple[Dict, List[Dict]]:
    """Return ``(background_dict, collision_entries)`` for one dataset key."""
    if key == "rule110":
        entries = data["rule110"]["collision_table"]["entries"]
        return entries[0]["background"], entries
    if key == "rule54":
        entries = data["rule54"]["collision_table"]["entries"]
        return entries[0]["background"], entries
    if key == "rule184_alternating":
        entries = data["rule184"]["alternating_background"]["collision_table"]["entries"]
        return entries[0]["background"], entries
    raise ValueError(f"unknown dataset {key!r}")


def _species_source(data: Dict, key: str) -> Tuple[List[Dict], List[Dict]]:
    if key == "rule110":
        return (
            data["species_discovery"]["rule110"]["species"],
            data["rule110"]["collision_table"]["emergent_species"],
        )
    if key == "rule54":
        return (
            data["species_discovery"]["rule54"]["species"],
            data["rule54"]["collision_table"]["emergent_species"],
        )
    if key == "rule184_alternating":
        return (
            data["species_discovery"]["rule184_alternating"]["species"],
            data["rule184"]["alternating_background"]["collision_table"]["emergent_species"],
        )
    raise ValueError(f"unknown dataset {key!r}")


def _entry_center(entry: Dict, p: int) -> int:
    n = int(entry["ring_size"])
    if n % p:
        raise ValueError("collision ring size is not a multiple of the background period")
    return (n // 2 // p) * p


def _onset_condition(
    entry: Dict,
    left_species: Species,
    right_species: Species,
    background: Background,
    frame_steps_left: Sequence[int],
    frame_steps_right: Sequence[int],
) -> Tuple[int, ...]:
    p = background.p
    center = _entry_center(entry, p)
    a1 = center + int(entry["initial_anchors_relative_center"][0])
    a2 = center + int(entry["initial_anchors_relative_center"][1])
    al = entry["alignment_pair"]["left"]
    ar = entry["alignment_pair"]["right"]
    onset = int(entry["collision_onset_t"])
    ph1, pos1 = core.advance_species(frame_steps_left, left_species.q, int(al["phase"]), a1, onset)
    ph2, pos2 = core.advance_species(frame_steps_right, right_species.q, int(ar["phase"]), a2, onset)
    sep = pos2 - pos1
    cond = (ph1, pos1 % p, ph2, pos2 % p, sep)
    if not background.pure_shift:
        cond = (onset % background.L,) + cond
    return cond


def _reconstruct_outgoing_states(
    entry: Dict,
    species: Dict[str, Species],
    background: Background,
    dataset_key: str,
    alignment_sets: Optional[Dict[Tuple[str, int], Set[Tuple[int, int]]]] = None,
) -> Tuple[Optional[List[Tuple[str, int, int]]], Optional[str]]:
    """Reconstruct outgoing particle states at detection time ``T``.

    Returns ``(states, error)`` with ``states`` a list of
    ``(species_id, phase_at_T, absolute_lab_anchor_at_T)``.  For annihilation
    returns ``[]``.  Reconstruction uses only data fields (residual bounding
    size/span, centroid sum/count, known-outgoing fields) plus exact species
    shapes and alignment validity.  No lattice evolution happens here.
    """
    kind = entry["outcome_kind"]
    if kind == "annihilation":
        return [], None
    if kind not in ("emergent_resolved", "resolved_known"):
        return None, f"unsupported_outcome_kind:{kind}"
    p = background.p
    center = _entry_center(entry, p)
    T = int(entry["horizon"])
    out: List[Tuple[str, int, int]] = []

    final_centroid = entry["shifts"]["final_defect_centroid_relative_center"]
    residual_sum = int(final_centroid["sum"])
    residual_count = int(final_centroid["count"])

    # Known outgoing particles (none in the merged Rule-110/54/184 tables, but
    # handled generically): recorded at detection time in lab coordinates.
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
            # Known-outgoing subtraction must reproduce the residual cell count.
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
            anchor_rel = num // residual_count
            anchor_abs = center + anchor_rel
            if not _alignment_valid_at(
                sp, background, phase, anchor_abs, T, alignment_sets=alignment_sets
            ):
                continue
            candidates.append((phase, anchor_abs))
        if len(candidates) != 1:
            return candidates, f"emergent_phase_candidates:{len(candidates)}"
        phase, anchor_abs = candidates[0]
        out.append((sid, phase, anchor_abs))
    if residual_count != 0 and emergent is None:
        return None, "unexplained_residual"
    # Deterministic ordering by species_id, anchor.
    out.sort(key=lambda row: (row[0], row[2], row[1]))
    return out, None


def _alignment_valid_at(
    sp: Species,
    background: Background,
    phase: int,
    lab_anchor_abs: int,
    t: int,
    alignment_sets: Optional[Dict[Tuple[str, int], Set[Tuple[int, int]]]] = None,
) -> bool:
    aligns = sp.alignments
    if not background.pure_shift and alignment_sets is not None:
        b = t % background.L
        if (sp.species_id, b) in alignment_sets:
            aligns = alignment_sets[(sp.species_id, b)]
    if not aligns:
        return True
    if background.pure_shift:
        s = background.shift_s
        assert s is not None
        residue = (lab_anchor_abs - s * t) % background.p
    else:
        residue = lab_anchor_abs % background.p
    return (phase, residue) in aligns


def _compile_reaction_entry(
    pair: Tuple[str, str],
    entries: Sequence[Dict],
    species: Dict[str, Species],
    background: Background,
    settle_lag: int,
    dataset_key: str,
    alignment_sets: Optional[Dict[Tuple[str, int], Set[Tuple[int, int]]]] = None,
) -> ReactionEntry:
    left_id, right_id = pair
    left_sp = species[left_id]
    right_sp = species[right_id]
    if background.pure_shift:
        s = background.shift_s
        assert s is not None
        fs_l = tuple(x - s for x in left_sp.steps)
        fs_r = tuple(x - s for x in right_sp.steps)
    else:
        fs_l = left_sp.steps
        fs_r = right_sp.steps

    outcome_kinds = {e["outcome_kind"] for e in entries}
    outgoing_multisets = {tuple(e["outgoing_species_multiset"]) for e in entries}
    if len(outcome_kinds) != 1:
        return ReactionEntry(
            species_pair=pair,
            outcome="unresolved",
            onset_conditions=(),
            settle_lag=settle_lag,
            unresolved=True,
            inconsistent=f"outcome_kind_mismatch:{sorted(outcome_kinds)}",
        )
    outcome_kind = next(iter(outcome_kinds))
    conditions = {
        _onset_condition(e, left_sp, right_sp, background, fs_l, fs_r)
        for e in entries
    }
    if outcome_kind == "unresolved":
        return ReactionEntry(
            species_pair=pair,
            outcome="unresolved",
            onset_conditions=tuple(sorted(conditions)),
            settle_lag=settle_lag,
            source_count=len(entries),
            onset_condition_count=len(conditions),
            unresolved=True,
        )
    if len(outgoing_multisets) != 1:
        return ReactionEntry(
            species_pair=pair,
            outcome="unresolved",
            onset_conditions=tuple(sorted(conditions)),
            settle_lag=settle_lag,
            unresolved=True,
            inconsistent="outgoing_multiset_mismatch",
        )

    # Derive canonical outgoing state(s): phase at t_react and frame offset
    # relative to the onset-left frame position.  All entries of a pair must
    # agree on both; otherwise the pair is marked inconsistent (declarative
    # failure at simulation time, never guessed).
    states_by_component: Dict[Tuple[str, int], Set[Tuple[int, int]]] = {}
    for e in entries:
        states, err = _reconstruct_outgoing_states(
            e, species, background, dataset_key, alignment_sets=alignment_sets
        )
        if err is not None or states is None:
            return ReactionEntry(
                species_pair=pair,
                outcome="unresolved",
                onset_conditions=tuple(sorted(conditions)),
                settle_lag=settle_lag,
                source_count=len(entries),
                onset_condition_count=len(conditions),
                unresolved=True,
                inconsistent=f"outgoing_reconstruction:{err}",
            )
        onset = int(e["collision_onset_t"])
        T = int(e["horizon"])
        t_react = onset + settle_lag
        center = _entry_center(e, background.p)
        al = e["alignment_pair"]["left"]
        a1 = center + int(e["initial_anchors_relative_center"][0])
        _, left_on_frame = core.advance_species(fs_l, left_sp.q, int(al["phase"]), a1, onset)
        for comp_idx, (sid, phase_T, anchor_abs_T) in enumerate(states):
            sp_o = species[sid]
            if background.pure_shift:
                s = background.shift_s
                assert s is not None
                fs_o = tuple(x - s for x in sp_o.steps)
                frame_pos_T = anchor_abs_T - s * T
            else:
                fs_o = sp_o.steps
                frame_pos_T = anchor_abs_T
            phase_react, frame_pos_react = core.advance_species(
                fs_o, sp_o.q, phase_T, frame_pos_T, t_react - T
            )
            offset = frame_pos_react - left_on_frame
            states_by_component.setdefault((sid, comp_idx), set()).add((phase_react, offset))
    if any(len(v) != 1 for v in states_by_component.values()):
        return ReactionEntry(
            species_pair=pair,
            outcome="unresolved",
            onset_conditions=tuple(sorted(conditions)),
            settle_lag=settle_lag,
            source_count=len(entries),
            onset_condition_count=len(conditions),
            unresolved=True,
            inconsistent="outgoing_state_inconsistent",
        )
    # Order components deterministically by (species_id, component index).
    outgoing = tuple(
        (sid, next(iter(states_by_component[(sid, idx)]))[0], next(iter(states_by_component[(sid, idx)]))[1])
        for (sid, idx) in sorted(states_by_component)
    )
    outcome = "annihilation" if outcome_kind == "annihilation" else (
        "emergent" if outcome_kind == "emergent_resolved" else "resolved_known"
    )
    return ReactionEntry(
        species_pair=pair,
        outcome=outcome,
        onset_conditions=tuple(sorted(conditions)),
        settle_lag=settle_lag,
        outgoing=outgoing,
        source_count=len(entries),
        onset_condition_count=len(conditions),
    )


def compile_dataset(data_bundle: Dict[str, Dict[str, object]], dataset_key: str) -> Dataset:
    """Compile one dataset (``rule110``, ``rule54``, ``rule184_alternating``)."""
    collisions = data_bundle["collisions"]["data"]
    assert isinstance(collisions, dict)
    bg_raw, entries = _dataset_source(collisions, dataset_key)
    background = Background(
        rule=int(bg_raw.get("rule", 110 if dataset_key == "rule110" else 54 if dataset_key == "rule54" else 184)),
        p=int(bg_raw["p"]),
        L=int(bg_raw["L"]),
        words=tuple(bg_raw["words"]),
        pure_shift=bool(bg_raw["pure_shift"]),
        shift_s=None if bg_raw["shift_s"] is None else int(bg_raw["shift_s"]),
    )
    seed_raw, emergent_raw = _species_source(collisions, dataset_key)
    species: Dict[str, Species] = {}
    for raw in seed_raw:
        sp = _species_from_dict(raw, "seed")
        species[sp.species_id] = sp
    for raw in emergent_raw:
        sp = _species_from_dict(raw, "emergent")
        species[sp.species_id] = sp

    # Ensure alignments for species used by the table; compute exact finite
    # alignments only when the merged data does not carry them (or when a
    # non-pure-shift table detects an outgoing state at a nonzero background
    # phase).  Record derived metadata.
    derived: Dict[str, object] = {"alignment_checks": []}
    table_species_ids_ordered: List[str] = []
    for e in entries:
        for sid in e["species_pair"]:
            if sid not in table_species_ids_ordered:
                table_species_ids_ordered.append(sid)
    for sid in table_species_ids_ordered:
        sp = species[sid]
        if not sp.alignments:
            aligns = find_alignments_exact(background.rule, background, sp, background_phase=0)
            sp.alignments = {(a["phase"], a["anchor_residue"]) for a in aligns}
            derived["alignment_checks"].append(
                {
                    "species_id": sid,
                    "reason": "missing_in_merged_data",
                    "background_phase": 0,
                    "alignments": sorted(sp.alignments),
                    "alignment_count": len(sp.alignments),
                    "horizon": max(2 * sp.q + 2 * background.L + 12, 32),
                }
            )
    # For a general temporal background, outgoing reconstruction may need the
    # alignment set at ``T mod L``.  Compute and attach a phase-keyed cache in
    # derived metadata and in a local helper via a wrapper below.
    phase_alignment_cache: Dict[Tuple[str, int], Set[Tuple[int, int]]] = {}
    for sp in species.values():
        if sp.alignments:
            phase_alignment_cache[(sp.species_id, 0)] = set(sp.alignments)
    for e in entries:
        if e["outcome_kind"] != "emergent_resolved":
            continue
        if background.pure_shift:
            continue
        b = int(e["horizon"]) % background.L
        em = e.get("outgoing_emergent")
        if em is None:
            continue
        sid = str(em["species_id"])
        if not phase_alignment_cache.get((sid, b)):
            sp = species[sid]
            aligns = find_alignments_exact(background.rule, background, sp, background_phase=b)
            phase_alignment_cache[(sid, b)] = {(a["phase"], a["anchor_residue"]) for a in aligns}
            derived["alignment_checks"].append(
                {
                    "species_id": sid,
                    "reason": "background_phase_for_detection",
                    "background_phase": b,
                    "alignments": sorted(phase_alignment_cache[(sid, b)]),
                    "alignment_count": len(phase_alignment_cache[(sid, b)]),
                    "horizon": max(2 * sp.q + 2 * background.L + 12, 32),
                }
            )
    # Attach phase-keyed alignment validity only for the background phase used
    # by detection; for all entries in Rules 54/184 this is phase 0 (T multiple
    # of L), and pure-shift backgrounds already use phase 0.
    for sp in species.values():
        for (sid, b), aligns in phase_alignment_cache.items():
            if sid == sp.species_id and b == 0:
                sp.alignments = set(aligns)

    settle_lag = DATASET_SETTLE_LAG[dataset_key]
    grouped: Dict[Tuple[str, str], List[Dict]] = {}
    for e in entries:
        grouped.setdefault(tuple(e["species_pair"]), []).append(e)
    reactions: Dict[Tuple[str, str], ReactionEntry] = {}
    for pair in sorted(grouped):
        reactions[pair] = _compile_reaction_entry(
            pair,
            grouped[pair],
            species,
            background,
            settle_lag,
            dataset_key,
            alignment_sets=phase_alignment_cache,
        )
    caps = dict(DATASET_CAPS[dataset_key])
    return Dataset(
        key=dataset_key,
        rule=background.rule,
        background=background,
        species=species,
        table_species_ids=tuple(table_species_ids_ordered),
        reactions=reactions,
        caps=caps,
        settle_lag=settle_lag,
        derived_metadata=derived,
    )


def compile_all_datasets(root: Path) -> Tuple[Dict[str, Dict[str, object]], Dict[str, Dataset]]:
    bundle = load_stage_a_data(root)
    datasets = {
        key: compile_dataset(bundle, key)
        for key in ("rule110", "rule54", "rule184_alternating")
    }
    return bundle, datasets
