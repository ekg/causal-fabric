"""Exact validation certificates for compiled reaction tables and free flow.

Two finite certificates are computed with the independent direct CA module:

1. **Reaction-table certificate** (per merged collision entry):
   * the compiled onset scheduler reproduces the merged entry's recorded
     ``collision_onset_t`` exactly from the entry's time-0 configuration;
   * before onset, direct frame evolution equals the XOR of free incoming
     templates;
   * for every resolved outcome, the compiled outgoing state at
     ``t_react = onset + settle_lag`` matches direct evolution as a free
     trajectory for every time from ``t_react`` through the merged detection
     horizon ``T`` (annihilation: defect zero).
   The measured ``required_lag = max(0, match_from - onset)`` is checked
   against the declared ``settle_lag``.

2. **Free-flow one-step certificate** (per species / phase / valid alignment
   state / background phase): one exact local step maps the template to the
   next ballistic template.  By induction and translation invariance under
   shifts by ``p`` this certifies free ballistic propagation for arbitrary
   horizons within the ring caps (no lattice-row evolution is used by the
   simulator to obtain this).
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from . import catalog
from . import core
from . import direct_ca
from .catalog import Dataset, Species
from .simulator import schedule_onset


def _frame_config_from_entry(entry: Dict, dataset: Dataset, n: int) -> List[Dict[str, object]]:
    p = dataset.background.p
    center = (n // 2 // p) * p
    a1 = center + int(entry["initial_anchors_relative_center"][0])
    a2 = center + int(entry["initial_anchors_relative_center"][1])
    al = entry["alignment_pair"]["left"]
    ar = entry["alignment_pair"]["right"]
    return [
        {"species_id": entry["species_pair"][0], "phase": int(al["phase"]), "anchor": a1},
        {"species_id": entry["species_pair"][1], "phase": int(ar["phase"]), "anchor": a2},
    ]


def _predicted_outgoing_defect(
    dataset: Dataset, n: int, outgoing_particles: Sequence[Tuple[str, int, int]], t_react: int, t: int
) -> int:
    defect = 0
    for sid, phase, frame_pos in outgoing_particles:
        sp = dataset.species[sid]
        ph, pos = dataset.advance(sid, phase, frame_pos, t - t_react)
        defect ^= core.template_mask(sp.shapes, ph, pos % n, n)
    return defect


def _incoming_free_defect(
    dataset: Dataset, n: int, config: Sequence[Dict[str, object]], t: int
) -> int:
    defect = 0
    for row in config:
        sid = str(row["species_id"])
        sp = dataset.species[sid]
        ph, pos = dataset.advance(sid, int(row["phase"]), int(row["anchor"]), t)
        defect ^= core.template_mask(sp.shapes, ph, pos % n, n)
    return defect


def validate_reaction_tables(
    datasets: Dict[str, Dataset], bundle: Dict[str, Dict[str, object]]
) -> Dict[str, object]:
    """Validate scheduler, pre-onset free flow and reaction settling per entry."""
    collisions = bundle["collisions"]["data"]
    assert isinstance(collisions, dict)
    summary: Dict[str, object] = {
        "onset_checks": 0,
        "onset_matches": 0,
        "onset_failures": [],
        "pre_onset_checks": 0,
        "pre_onset_failures": [],
        "resolved_entries": 0,
        "resolved_verified": 0,
        "resolved_failures": [],
        "unresolved_entries": 0,
        "max_required_lag": {},
        "settle_lag_declared": {},
        "entries_checked": 0,
        "source_entries_skipped": 0,
    }
    for key, dataset in datasets.items():
        _, entries = catalog._dataset_source(collisions, key)
        n = int(entries[0]["ring_size"]) if entries else None
        max_req = 0
        summary["settle_lag_declared"][key] = dataset.settle_lag
        for entry in entries:
            if int(entry["ring_size"]) != n:
                raise ValueError("mixed ring sizes in one merged dataset")
            pair = tuple(entry["species_pair"])
            reaction = dataset.reactions[pair]
            cfg = _frame_config_from_entry(entry, dataset, n)
            # Scheduler onset check.
            ph1, pos1 = dataset.advance(pair[0], int(cfg[0]["phase"]), int(cfg[0]["anchor"]), 0)
            ph2, pos2 = dataset.advance(pair[1], int(cfg[1]["phase"]), int(cfg[1]["anchor"]), 0)
            t_sched = schedule_onset(
                dataset,
                reaction,
                pair[0],
                pair[1],
                0,
                ph1,
                pos1 % n,
                ph2,
                pos2 % n,
                n,
            )
            summary["onset_checks"] += 1
            recorded = int(entry["collision_onset_t"])
            if t_sched == recorded:
                summary["onset_matches"] += 1
            else:
                summary["onset_failures"].append(
                    {"dataset": key, "tag": entry["tag"], "scheduled": t_sched, "recorded": recorded}
                )
            # Direct frame evolution for this entry.
            T = int(entry["horizon"])
            direct = direct_ca.evolve_frame_direct(dataset, n, T, cfg, tag=str(entry["tag"]))
            actual_defects = direct["defects"]
            onset = recorded
            pre_bad = None
            for t in range(onset):
                pred = _incoming_free_defect(dataset, n, cfg, t)
                summary["pre_onset_checks"] += 1
                if actual_defects[t] != pred:
                    pre_bad = t
                    break
            if pre_bad is not None:
                summary["pre_onset_failures"].append(
                    {"dataset": key, "tag": entry["tag"], "t": pre_bad}
                )
            if entry["outcome_kind"] == "unresolved":
                summary["unresolved_entries"] += 1
                summary["entries_checked"] += 1
                continue
            summary["resolved_entries"] += 1
            t_react = onset + dataset.settle_lag
            # Onset-left frame position (unwrapped) and compiled outgoing particles.
            _, left_on_unwrapped = dataset.advance(
                pair[0], int(cfg[0]["phase"]), int(cfg[0]["anchor"]), onset
            )
            outgoing: List[Tuple[str, int, int]] = []
            for sid_o, phase_o, offset_o in reaction.outgoing:
                outgoing.append((sid_o, phase_o, (left_on_unwrapped + offset_o) % n))
            failure = None
            if entry["outcome_kind"] == "annihilation":
                # actual defect must be zero for all t >= t_react
                for t in range(t_react, T + 1):
                    if actual_defects[t] != 0:
                        failure = {"kind": "annihilation_residual", "t": t}
                        break
                match_from = T
                if actual_defects[T] != 0:
                    match_from = None
                else:
                    while match_from - 1 >= 0 and actual_defects[match_from - 1] == 0:
                        match_from -= 1
                required_lag = max(0, (match_from if match_from is not None else T) - onset)
            else:
                if not outgoing:
                    failure = {"kind": "missing_outgoing_state"}
                    required_lag = 0
                else:
                    # backward suffix scan from T
                    match_from = T
                    if actual_defects[T] != _predicted_outgoing_defect(
                        dataset, n, outgoing, t_react, T
                    ):
                        match_from = None
                    else:
                        while match_from - 1 >= 0 and actual_defects[match_from - 1] == (
                            _predicted_outgoing_defect(dataset, n, outgoing, t_react, match_from - 1)
                        ):
                            match_from -= 1
                    for t in range(t_react, T + 1):
                        if actual_defects[t] != _predicted_outgoing_defect(
                            dataset, n, outgoing, t_react, t
                        ):
                            failure = {"kind": "outgoing_mismatch", "t": t}
                            break
                    if match_from is None:
                        required_lag = dataset.settle_lag + 1
                    else:
                        required_lag = max(0, match_from - onset)
            if required_lag > dataset.settle_lag:
                failure = failure or {
                    "kind": "settle_lag_exceeded",
                    "required_lag": required_lag,
                    "declared_lag": dataset.settle_lag,
                }
            if failure is None:
                summary["resolved_verified"] += 1
            else:
                summary["resolved_failures"].append(
                    {"dataset": key, "tag": entry["tag"], **failure}
                )
            max_req = max(max_req, required_lag)
            summary["entries_checked"] += 1
        summary["max_required_lag"][key] = max_req
    summary["all_onset_ok"] = len(summary["onset_failures"]) == 0
    summary["all_pre_onset_ok"] = len(summary["pre_onset_failures"]) == 0
    summary["all_resolved_ok"] = len(summary["resolved_failures"]) == 0
    return summary


def validate_free_flow(datasets: Dict[str, Dataset]) -> Dict[str, object]:
    """One-step local free-flow certificate for every species/valid state."""
    out: Dict[str, object] = {}
    for key, dataset in datasets.items():
        bg = dataset.background
        p = bg.p
        rule = dataset.rule
        n = max(p * 24, 160)
        if n % p:
            n += p - (n % p)
        center = (n // 2 // p) * p
        species_report = []
        total_checks = 0
        total_failures = 0
        closure_failures = 0
        for sid in sorted(dataset.species):
            sp = dataset.species[sid]
            if bg.pure_shift:
                alignment_sets_by_phase = {0: sorted(sp.alignments)}
            else:
                alignment_sets_by_phase = {}
                for b in range(bg.L):
                    aligns = catalog.find_alignments_exact(rule, bg, sp, background_phase=b)
                    alignment_sets_by_phase[b] = sorted(
                        (int(a["phase"]), int(a["anchor_residue"])) for a in aligns
                    )
            checks = 0
            failures = 0
            closure = 0
            for b, states in alignment_sets_by_phase.items():
                for phase, residue in states:
                    anchor = center + residue
                    if bg.pure_shift:
                        base = bg.row_int(0, n)
                        cur = base ^ core.template_mask(sp.shapes, phase, anchor, n)
                        nxt = direct_ca.step_frame_row(dataset, cur, n)
                        next_base = base
                        fsteps = dataset.frame_steps(sid)
                    else:
                        base = bg.row_int(b, n)
                        cur = base ^ core.template_mask(sp.shapes, phase, anchor, n)
                        nxt = core.step_ring(cur, rule, n)
                        next_base = bg.row_int((b + 1) % bg.L, n)
                        fsteps = sp.steps
                    next_phase = (phase + 1) % sp.q
                    next_anchor = anchor + fsteps[phase]
                    expected = next_base ^ core.template_mask(
                        sp.shapes, next_phase, next_anchor, n
                    )
                    checks += 1
                    if nxt != expected:
                        failures += 1
                    # Alignment-set closure at next background phase.
                    if bg.pure_shift:
                        next_set = set(states)
                    else:
                        next_set = set(alignment_sets_by_phase[(b + 1) % bg.L])
                    if (next_phase, next_anchor % p) not in next_set:
                        closure += 1
            total_checks += checks
            total_failures += failures
            closure_failures += closure
            species_report.append(
                {
                    "species_id": sid,
                    "checks": checks,
                    "failures": failures,
                    "closure_failures": closure,
                    "alignment_counts_by_background_phase": {
                        str(b): len(states) for b, states in alignment_sets_by_phase.items()
                    },
                }
            )
        out[key] = {
            "rule": rule,
            "ring_size": n,
            "species": species_report,
            "checks": total_checks,
            "failures": total_failures,
            "closure_failures": closure_failures,
            "all_ok": total_failures == 0 and closure_failures == 0,
        }
    return out
