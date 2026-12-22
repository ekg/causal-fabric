"""Bounded exact closure-round drivers for Rules 110, 54 and 184.

The drivers reuse lane A1's exact primitives (canonical species, reaction-key
schema, conservation nullspace, direct collision evaluator) and add the
round-by-round bookkeeping required by lane B4: provenance producer pairs,
cap classification, decomposable-removal records, growth metrics and witness
replays.  Every search declares explicit finite caps; results are exact finite
evidence only.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from experiments.round12_closure_model import (
    collision as cm_collision,
    core as cm_core,
    language as cm_language,
    reconcile as cm_reconcile,
)

from . import core as hcore

# Declared caps for the Rule-110 second closure round (A1 real-data caps plus a
# raised key cap because the full round-2 domain has 3,492 keys).
RULE110_ROUND2_CAPS = dict(cm_reconcile.REAL_CAPS)
RULE110_ROUND2_CAPS["max_keys"] = 4000

# Declared caps for the self-contained Rule-54 / Rule-184 bounded iterations.
INTERACTION_CAPS = {
    "pair_domain": "approaching_only",
    "separation_scales": [0, 1],
    "horizon": 220,
    "max_keys": 50000,
    "q_max": 32,
    "width_max": 40,
    "arity3_probes": [],
    "ring_periods": 70,
    "initial_margin": 14,
    "verification_margin": 14,
    "backward_verify_steps": 6,
    "residual_window": 90,
    "residual_q_max": 30,
    "residual_min_checks": 15,
    "residual_span_max": 80,
}

RULE54_MAX_ROUNDS = 4
RULE54_UNMINIMIZED_BRANCH_ROUNDS = 2
RULE184_MAX_ROUNDS = 2


def build_context() -> Dict:
    recon = cm_reconcile.reconcile_round11()
    table_bundle = cm_reconcile.build_table_evaluator(recon)
    states = cm_reconcile.build_real_language_states(recon)
    return {
        "recon": recon,
        "table_bundle": table_bundle,
        "states": states,
    }


def _key_participants(key: Dict) -> List[str]:
    return cm_language.key_participants(key)


def _entry_from_raw(
    key: Dict,
    raw: Dict,
    caps: Dict,
    species_before: Sequence[str],
) -> Tuple[Dict, Optional[Dict]]:
    """Convert a raw direct-evaluator outcome into the closure schema entry.

    Returns ``(entry, escape_witness_or_None)``.  An emergent product outside
    ``q_max`` or ``width_max`` is converted to ``foreign`` with an exact
    cap-escape witness, matching the A1 ``Phi`` operator.
    """
    kind = raw["outcome_kind"]
    incoming = _key_participants(key)
    outgoing_known = sorted(str(s) for s in raw.get("outgoing_known", []))
    emergent = raw.get("emergent")
    escape = raw.get("escape_witness")
    emergent_id: Optional[str] = None
    subkind: Optional[str] = None
    if kind == "emergent_resolved" and emergent is not None:
        emergent_id = emergent["id"]
        q_prod = int(emergent["temporal_period_q"])
        w_prod = int(emergent["minimal_window_width"])
        q_cap = caps.get("q_max")
        w_cap = caps.get("width_max")
        if (q_cap is not None and q_prod > int(q_cap)) or (
            w_cap is not None and w_prod > int(w_cap)
        ):
            kind = "foreign"
            subkind = "foreign"
            escape = {
                "type": "persistent_product_exceeds_declared_caps",
                "emergent_id": emergent_id,
                "q": q_prod,
                "d": int(emergent["displacement_d"]),
                "width": w_prod,
                "q_cap": q_cap,
                "width_cap": w_cap,
                "producer_key": cm_language.reaction_key_token(key),
            }
        else:
            subkind = "known" if emergent_id in set(species_before) else "new"
    outgoing_species = sorted(
        set(outgoing_known)
        | ({emergent_id} if kind == "emergent_resolved" and emergent_id else set())
    )
    entry = {
        "key": cm_language.normalize_reaction_key(key),
        "arity": int(key.get("arity", 2)),
        "outcome_kind": kind,
        "outcome_subkind": subkind,
        "incoming": incoming,
        "outgoing_known": outgoing_known,
        "emergent_id": emergent_id,
        "outgoing_species": outgoing_species,
        "residual": raw.get("residual", {}),
        "certificate": raw.get("certificate"),
        "escape_witness": escape,
    }
    return entry, escape


def _summarize_outcomes(entries: Dict[str, Dict]) -> Dict:
    counts: Counter = Counter()
    for entry in entries.values():
        counts[entry["outcome_kind"]] += 1
    return {k: counts[k] for k in sorted(counts)}


def _evaluate_keys(
    state: cm_language.LanguageState,
    keys: Sequence[Dict],
    caps: Dict,
) -> Dict:
    """Evaluate every declared reaction key exactly and aggregate outcomes."""
    species_before = sorted(state.species)
    entries: Dict[str, Dict] = {}
    outcome_counts: Counter = Counter()
    found: Dict[str, Dict] = {}
    found_key_counts: Counter = Counter()
    producer_pairs: Dict[str, Counter] = defaultdict(Counter)
    cap_exceeded: Dict[str, Dict] = {}
    cap_exceeded_key_counts: Counter = Counter()
    cap_exceeded_producer_pairs: Dict[str, Counter] = defaultdict(Counter)
    first_raw_by_species: Dict[str, Dict] = {}
    first_raw_any_species: Dict[str, Dict] = {}
    first_key_by_species: Dict[str, Dict] = {}
    escape_entries: List[Dict] = []
    for key in keys:
        raw = cm_collision.evaluate_collision_direct(state, key, caps)
        outcome_counts[raw["outcome_kind"]] += 1
        kstr = cm_language.reaction_key_string(key)
        entry, escape = _entry_from_raw(key, raw, caps, species_before)
        entries[kstr] = entry
        emergent_raw = raw.get("emergent")
        if emergent_raw is not None and emergent_raw["id"] not in first_raw_any_species:
            eid_raw = emergent_raw["id"]
            first_raw_any_species[eid_raw] = {
                "species_id": eid_raw,
                "key": cm_language.normalize_reaction_key(key),
                "outcome_kind": raw["outcome_kind"],
                "residual": raw.get("residual", {}),
                "certificate": raw.get("certificate"),
                "collision_detected": raw.get("collision_detected"),
                "collision_onset_t": raw.get("collision_onset_t"),
                "separation_actual": raw.get("separation_actual"),
                "ring_size": raw.get("ring_size"),
                "horizon": raw.get("horizon"),
                "initial_anchors_relative_center": raw.get(
                    "initial_anchors_relative_center"
                ),
                "hashes": raw.get("hashes", {}),
            }
        if escape is not None:
            escape_entries.append(
                {
                    "key": cm_language.normalize_reaction_key(key),
                    "emergent_id": escape.get("emergent_id"),
                    "q": escape.get("q"),
                    "d": escape.get("d"),
                    "width": escape.get("width"),
                    "certificate": raw.get("certificate"),
                }
            )
        emergent = raw.get("emergent")
        if emergent is not None and entry["outcome_kind"] == "foreign":
            eid = emergent["id"]
            cap_exceeded[eid] = emergent
            cap_exceeded_key_counts[eid] += 1
            pair = tuple(sorted(_key_participants(key)))
            cap_exceeded_producer_pairs[eid][pair] += 1
        if emergent is not None and entry["outcome_kind"] == "emergent_resolved":
            eid = emergent["id"]
            found[eid] = emergent
            found_key_counts[eid] += 1
            pair = tuple(sorted(_key_participants(key)))
            producer_pairs[eid][pair] += 1
            if eid not in first_raw_by_species:
                first_raw_by_species[eid] = {
                    "key": cm_language.normalize_reaction_key(key),
                    "outcome_kind": raw["outcome_kind"],
                    "incoming": raw.get("incoming", []),
                    "outgoing_known": sorted(raw.get("outgoing_known", [])),
                    "emergent_id": eid,
                    "residual": raw.get("residual", {}),
                    "certificate": raw.get("certificate"),
                    "collision_detected": raw.get("collision_detected"),
                    "collision_onset_t": raw.get("collision_onset_t"),
                    "separation_actual": raw.get("separation_actual"),
                    "ring_size": raw.get("ring_size"),
                    "horizon": raw.get("horizon"),
                    "initial_anchors_relative_center": raw.get(
                        "initial_anchors_relative_center"
                    ),
                    "hashes": raw.get("hashes", {}),
                }
                first_key_by_species[eid] = cm_language.normalize_reaction_key(key)
    return {
        "entries": entries,
        "raw_outcome_counts": {k: outcome_counts[k] for k in sorted(outcome_counts)},
        "found": found,
        "found_key_counts": {k: int(v) for k, v in sorted(found_key_counts.items())},
        "cap_exceeded": cap_exceeded,
        "cap_exceeded_key_counts": {
            k: int(v) for k, v in sorted(cap_exceeded_key_counts.items())
        },
        "cap_exceeded_producer_pairs": {
            eid: {f"{a}+{b}": int(c) for (a, b), c in sorted(cnt.items())}
            for eid, cnt in sorted(cap_exceeded_producer_pairs.items())
        },
        "producer_pairs": {
            eid: {f"{a}+{b}": int(c) for (a, b), c in sorted(cnt.items())}
            for eid, cnt in sorted(producer_pairs.items())
        },
        "first_raw_by_species": first_raw_by_species,
        "first_raw_any_species": first_raw_any_species,
        "first_key_by_species": first_key_by_species,
        "escape_entries": sorted(
            escape_entries, key=lambda e: cm_language.reaction_key_string(e["key"])
        ),
    }


def _minimize_pairwise_own(species: Dict[str, Dict]) -> Tuple[Dict[str, Dict], Dict[str, Dict]]:
    """Iteratively remove pairwise same-kinematics shifted-union composites."""
    kept = dict(species)
    removed: Dict[str, Dict] = {}
    while True:
        rem = hcore.decomposable_scan(kept)
        if not rem:
            break
        removed.update(rem)
        for sid in rem:
            kept.pop(sid, None)
    return kept, removed


def _full_placements(species: Dict[str, Dict], p: int) -> Dict[str, List[Dict]]:
    return {
        sid: [
            {"phase": ph, "anchor_residue": ar}
            for ph in range(int(rep["temporal_period_q"]))
            for ar in range(p)
        ]
        for sid, rep in species.items()
    }


def _state_round_hash(species: Dict[str, Dict], entries: Dict[str, Dict]) -> str:
    payload = {
        "species": {
            sid: cm_core.species_sha256(species[sid]) for sid in sorted(species)
        },
        "reaction_table": {
            k: {
                "outcome_kind": entries[k]["outcome_kind"],
                "outgoing_species": entries[k]["outgoing_species"],
            }
            for k in sorted(entries)
        },
    }
    return hcore.sha256_json(payload)



def _sample_resolved_rows(
    entries: Dict[str, Dict], basis: Dict, limit: int = 8
) -> List[Dict]:
    """Deterministic sample of resolved rows for independent basis checks."""
    variables = set(basis.get("variables", []))
    rows: List[Dict] = []
    resolved = (
        "annihilation",
        "resolved_known",
        "non_colliding",
        "emergent_resolved",
    )
    for kstr in sorted(entries):
        entry = entries[kstr]
        if entry["outcome_kind"] not in resolved:
            continue
        if any(sid not in variables for sid in entry.get("incoming", [])):
            continue
        if any(sid not in variables for sid in entry.get("outgoing_species", [])):
            continue
        rows.append(
            {
                "key": kstr,
                "outcome_kind": entry["outcome_kind"],
                "incoming": list(entry["incoming"]),
                "outgoing_species": list(entry["outgoing_species"]),
            }
        )
        if len(rows) >= limit:
            break
    return rows


def _conservation_for(
    entries: Dict[str, Dict],
    species_ids: Sequence[str],
    caps: Dict,
) -> Dict:
    basis = cm_language.compute_conservation_basis(entries, sorted(species_ids), caps=caps)
    basis["species_count"] = len(species_ids)
    return basis


def _metrics_map(species: Dict[str, Dict], transducers: Optional[Dict] = None) -> Dict:
    transducers = transducers or {}
    return {
        sid: hcore.species_metrics(rep, transducer=transducers.get(sid))
        for sid, rep in sorted(species.items())
    }


def _width_summary(metrics: Dict[str, Dict], ids: Sequence[str]) -> Dict:
    ids = sorted(ids)
    if not ids:
        return {"count": 0, "min": None, "max": None, "widths": {}}
    widths = {sid: int(metrics[sid]["minimal_window_width"]) for sid in ids}
    return {
        "count": len(ids),
        "min": min(widths.values()),
        "max": max(widths.values()),
        "widths": widths,
    }


def _depth_summary(dag: Dict, ids: Sequence[str]) -> Dict:
    ids = sorted(ids)
    if not ids:
        return {"max": 0, "by_species": {}}
    depths = {sid: int(dag["depth_by_species"].get(sid, 0)) for sid in ids}
    return {"max": max(depths.values()), "by_species": depths}


# ---------------------------------------------------------------------------
# Rule 110: committed round 1 + exact round 2 domain
# ---------------------------------------------------------------------------


def rule110_rounds(ctx: Optional[Dict] = None) -> Dict:
    """Round-0 table roots, committed round-1 Phi and exact round-2 domain.

    Round 2 evaluates every declared key of the full approaching domain of the
    10-species round-1 state (7 table roots + 3 round-1 emergent species):
    544 root-root keys are reused exactly from the committed Round-11 table
    (verified key-for-key equal), and 2,948 keys involving at least one
    round-1 emergent species are evaluated directly with the exact evaluator.
    """
    if ctx is None:
        ctx = build_context()
    recon = ctx["recon"]
    states = ctx["states"]
    table_bundle = ctx["table_bundle"]
    caps = dict(RULE110_ROUND2_CAPS)
    input_state = states["input_state"]
    phi = cm_language.phi(
        input_state, table_bundle["evaluator"], caps=dict(cm_reconcile.REAL_CAPS)
    )

    all_keys = cm_language.declared_collision_keys(phi, caps)
    new_species_round1 = sorted(set(phi.species) - set(input_state.species))
    new_set = set(new_species_round1)
    round2_keys = [
        k for k in all_keys if set(_key_participants(k)) & new_set
    ]
    root_root_keys = [
        k for k in all_keys if not (set(_key_participants(k)) & new_set)
    ]
    root_root_key_strings = {cm_language.reaction_key_string(k) for k in root_root_keys}
    root_root_matches_committed = root_root_key_strings == set(phi.reaction_table)

    direct = _evaluate_keys(phi, round2_keys, caps)

    # Combined reaction table (committed root-root + direct new-involving).
    combined_entries = dict(phi.reaction_table)
    overlap = set(combined_entries) & set(direct["entries"])
    combined_entries.update(direct["entries"])

    # Cap classification under declared caps vs relaxed width cap.
    # direct["found"] holds only in-cap emergent species; direct["cap_exceeded"]
    # holds canonical representatives of cap-escaping persistent products.
    foreign_reps = direct["cap_exceeded"]
    foreign_by_species: Dict[str, Dict] = {}
    for eid in sorted(foreign_reps):
        rep = foreign_reps[eid]
        foreign_by_species[eid] = {
            "q": int(rep["temporal_period_q"]),
            "d": int(rep["displacement_d"]),
            "width": int(rep["minimal_window_width"]),
            "key_count": int(direct["cap_exceeded_key_counts"][eid]),
            "reduced_velocity": hcore.refined_velocity(rep),
        }

    species_round0 = dict(input_state.species)
    species_round1 = dict(phi.species)
    species_round2_accepted = dict(phi.species)
    species_round2_accepted.update(direct["found"])
    species_round2_relaxed = dict(species_round2_accepted)
    species_round2_relaxed.update(foreign_reps)

    # Conservation bases: declared-cap species set and relaxed species set.
    kept_ids_declared = sorted(species_round2_accepted)
    kept_ids_relaxed = sorted(species_round2_relaxed)
    conservation_declared = _conservation_for(combined_entries, kept_ids_declared, caps)
    # For the relaxed basis, convert cap-foreign entries back to resolved.
    relaxed_entries = {}
    for kstr, entry in combined_entries.items():
        if entry["outcome_kind"] == "foreign":
            w = entry["escape_witness"] or {}
            relaxed_entries[kstr] = {
                **entry,
                "outcome_kind": "emergent_resolved",
                "outcome_subkind": "relaxed_cap_new",
                "emergent_id": w.get("emergent_id"),
                "outgoing_species": sorted(
                    set(entry.get("outgoing_known", []))
                    | ({w.get("emergent_id")} if w.get("emergent_id") else set())
                ),
            }
        else:
            relaxed_entries[kstr] = entry
    conservation_relaxed = _conservation_for(relaxed_entries, kept_ids_relaxed, caps)

    # Composition DAG for Rule 110 under both round-0 conventions.
    # Convention A (closure-model): roots = 7 table species; round1 new = 3;
    # round2 new = accepted in-cap emergent species (11) + foreign (3).
    round11_label = recon["public"]["canonical_to_round11"]
    species_round = {sid: 0 for sid in sorted(species_round0)}
    for sid in sorted(species_round1):
        species_round.setdefault(sid, 1)
    events: List[Dict] = []
    # Round-1 producer edges from the committed reaction table.
    prod_round1: Dict[str, set] = defaultdict(set)
    for entry in phi.reaction_table.values():
        if entry["outcome_kind"] == "emergent_resolved" and entry.get("emergent_id"):
            prod_round1[entry["emergent_id"]].add(tuple(sorted(entry["incoming"])))
    for eid in sorted(prod_round1):
        for pair in sorted(prod_round1[eid]):
            events.append(
                {
                    "event_id": f"r1:{eid}:{pair[0]}+{pair[1]}",
                    "kind": "pair_collision",
                    "round": 1,
                    "participants": list(pair),
                    "product": eid,
                }
            )
    for eid in sorted(direct["producer_pairs"]):
        species_round.setdefault(eid, 2)
    for eid in sorted(foreign_by_species):
        species_round.setdefault(eid, 2)
    for eid, pairs in sorted(direct["producer_pairs"].items()):
        for pair_str in sorted(pairs):
            a, b = pair_str.split("+")
            events.append(
                {
                    "event_id": f"r2:{eid}:{pair_str}",
                    "kind": "pair_collision",
                    "round": 2,
                    "participants": [a, b],
                    "product": eid,
                }
            )
    for eid, pairs in sorted(direct["cap_exceeded_producer_pairs"].items()):
        for pair_str in sorted(pairs):
            a, b = pair_str.split("+")
            events.append(
                {
                    "event_id": f"r2:{eid}:{pair_str}",
                    "kind": "pair_collision",
                    "round": 2,
                    "participants": [a, b],
                    "product": eid,
                }
            )
    dag_closure_round0 = hcore.build_composition_dag(species_round, events)

    # Convention B (Round-11 initial discovery): roots = catalog 12 union
    # collision-scan 8 (= 14 canonical species); R110-S02 is a root, not a
    # round-2 discovery.
    full_initial_roots = sorted(
        set(recon["public"]["catalog_to_canonical"].values())
        | {
            cid
            for rid, cid in recon["public"]["collision_to_canonical"].items()
            if rid.startswith("R110-")
            and not rid.startswith("R110-N")
        }
    )
    species_round_b = {sid: 0 for sid in sorted(full_initial_roots)}
    for sid in sorted(direct["found"]):
        species_round_b.setdefault(sid, 2)
    for sid in sorted(foreign_by_species):
        species_round_b.setdefault(sid, 2)
    # First-discovery provenance under convention B: species that are roots of
    # the wider initial-scan convention keep depth 0 even when later collisions
    # re-form them (e.g. R110-S02 is re-formed in round 2).
    root_b_set = set(full_initial_roots)
    events_b = [
        ev
        for ev in events
        if ev["kind"] == "pair_collision" and ev.get("product") not in root_b_set
    ]
    for sid in sorted(prod_round1):
        species_round_b.setdefault(sid, 1)
    dag_initial_scan_round0 = hcore.build_composition_dag(species_round_b, events_b)

    # Round-by-round metrics.
    transducers = _rule110_catalog_transducers(recon)
    metrics_r0 = _metrics_map(species_round0, transducers)
    metrics_r1 = _metrics_map(species_round1, transducers)
    metrics_r2_declared = _metrics_map(species_round2_accepted, transducers)
    metrics_r2_relaxed = _metrics_map(species_round2_relaxed, transducers)

    all_metrics = {}
    for m in (metrics_r0, metrics_r1, metrics_r2_declared, metrics_r2_relaxed):
        all_metrics.update(m)

    new_r1 = sorted(set(species_round1) - set(species_round0))
    new_r2_declared = sorted(set(species_round2_accepted) - set(species_round1))
    new_r2_all = sorted(set(species_round2_relaxed) - set(species_round1))

    def growth_row(
        rnd: int,
        species: Dict[str, Dict],
        metrics_view: Dict[str, Dict],
        new_ids: Sequence[str],
        entries: Dict[str, Dict],
        conservation: Optional[Dict],
        dag_view: Dict,
        extra: Optional[Dict] = None,
    ) -> Dict:
        outcome_counts = _summarize_outcomes(entries)
        total = sum(outcome_counts.values())
        unresolved = outcome_counts.get("unresolved", 0)
        foreign = outcome_counts.get("foreign", 0)
        row = {
            "round": rnd,
            "species_count": len(species),
            "new_species_count": len(new_ids),
            "new_species_ids": sorted(new_ids),
            "new_width_summary": _width_summary(metrics_view, new_ids),
            "all_width_summary": _width_summary(metrics_view, sorted(species)),
            "period_q_values": sorted(
                {int(rep["temporal_period_q"]) for rep in species.values()}
            ),
            "defect_cell_max_by_species": {
                sid: int(metrics_view[sid]["defect_cells_max"]) for sid in sorted(species)
            },
            "window_state_counts": {
                sid: int(metrics_view[sid]["window_word_states"])
                for sid in sorted(species)
            },
            "transducer_sizes_present": sorted(
                sid for sid in species if metrics_view[sid].get("boundary_transducer")
            ),
            "outcome_counts": outcome_counts,
            "reaction_keys": total,
            "unresolved_count": unresolved,
            "unresolved_fraction": (
                f"{unresolved}/{total}" if total else None
            ),
            "unresolved_fraction_reduced": (
                str(Fraction(unresolved, total)) if total else None
            ),
            "foreign_count": foreign,
            "hierarchical_depth": _depth_summary(dag_view, sorted(species)),
            "new_hierarchical_depth": _depth_summary(dag_view, sorted(new_ids)),
            "conservation": (
                {
                    "variables": conservation.get("species_count"),
                    "equations": conservation.get("equations"),
                    "rank": conservation.get("rank"),
                    "nullity": conservation.get("nullity"),
                    "excluded": conservation.get("excluded"),
                    "verification": conservation.get("verification"),
                }
                if conservation
                else None
            ),
        }
        if extra:
            row.update(extra)
        return row

    row0 = growth_row(
        0,
        species_round0,
        metrics_r0,
        [],
        {},
        None,
        dag_closure_round0,
        extra={"scope": "closure-model round-0 input S0 = 7 committed table species"},
    )
    phi_conservation = {
        "species_count": len(phi.species),
        "equations": phi.conservation_basis.get("equations"),
        "rank": phi.conservation_basis.get("rank"),
        "nullity": phi.conservation_basis.get("nullity"),
        "excluded": phi.conservation_basis.get("excluded"),
        "verification": phi.conservation_basis.get("verification"),
    }
    row1 = growth_row(
        1,
        species_round1,
        metrics_r1,
        new_r1,
        phi.reaction_table,
        phi_conservation,
        dag_closure_round0,
        extra={
            "state_hash": cm_language.state_hash(phi),
            "scope": "committed Round-11 Rule-110 collision table (544 keys)",
        },
    )
    row2_declared = growth_row(
        2,
        species_round2_accepted,
        metrics_r2_declared,
        new_r2_declared,
        combined_entries,
        conservation_declared,
        dag_closure_round0,
        extra={
            "state_hash": _state_round_hash(species_round2_accepted, combined_entries),
            "scope": (
                "full declared approaching domain of the 10-species round-1 state: "
                "544 committed root-root keys + 2948 directly evaluated "
                "new-involving keys; products outside q_max/width_max -> foreign"
            ),
            "foreign_species": {
                eid: foreign_by_species[eid] for eid in sorted(foreign_by_species)
            },
        },
    )
    row2_relaxed = growth_row(
        2,
        species_round2_relaxed,
        metrics_r2_relaxed,
        new_r2_all,
        relaxed_entries,
        conservation_relaxed,
        dag_closure_round0,
        extra={
            "scope": "same 3492 keys with width cap relaxed to include all products",
            "width_cap_relaxed": True,
        },
    )

    # Width/q cap threshold maps.
    width_cap_map = {}
    width_cap_map["round1"] = _cap_threshold_map(
        {
            "found_key_counts": {
                sid: int(
                    sum(
                        1
                        for entry in phi.reaction_table.values()
                        if entry["outcome_kind"] == "emergent_resolved"
                        and entry.get("emergent_id") == sid
                    )
                )
                for sid in new_r1
            },
            "widths": {sid: int(metrics_r1[sid]["minimal_window_width"]) for sid in new_r1},
            "qs": {sid: int(metrics_r1[sid]["temporal_period_q"]) for sid in new_r1},
        },
        extra_width_caps=[int(caps["width_max"]), 45],
        extra_q_caps=[int(caps["q_max"])],
    )
    direct_found_counts_all = dict(direct["found_key_counts"])
    direct_widths_all = {
        eid: int(direct["found"][eid]["minimal_window_width"])
        for eid in direct["found"]
    }
    direct_widths_all.update(
        {eid: int(foreign_by_species[eid]["width"]) for eid in foreign_by_species}
    )
    direct_found_counts_all = dict(direct_found_counts_all)
    for eid in foreign_by_species:
        direct_found_counts_all[eid] = int(foreign_by_species[eid]["key_count"])
    direct_qs_all = {
        eid: int(direct["found"][eid]["temporal_period_q"]) for eid in direct["found"]
    }
    direct_qs_all.update(
        {eid: int(foreign_by_species[eid]["q"]) for eid in foreign_by_species}
    )
    width_cap_map["round2"] = _cap_threshold_map(
        {
            "found_key_counts": direct_found_counts_all,
            "widths": direct_widths_all,
            "qs": direct_qs_all,
        },
        extra_width_caps=[int(caps["width_max"]), 45],
        extra_q_caps=[int(caps["q_max"])],
    )

    # Selected witnesses for independent replay and certificate inspection.
    def pick_witness(eid: str) -> Optional[Dict]:
        raw = direct["first_raw_any_species"].get(eid)
        if raw is None:
            return None
        return dict(raw)

    witness_ids = []
    # max-width species, min-width species, S02 (root in wider convention),
    # and one width-41 cap-escaping species.
    by_width = sorted(
        direct_widths_all, key=lambda s: (direct_widths_all[s], s)
    )
    if by_width:
        witness_ids.extend([by_width[-1], by_width[0]])
    if "R110-3b48b3036369" in direct["found"]:
        witness_ids.append("R110-3b48b3036369")
    for eid in sorted(foreign_by_species):
        if len(witness_ids) >= 5:
            break
        witness_ids.append(eid)
    witness_ids = [eid for eid in dict.fromkeys(witness_ids)]
    witness_replays = [pick_witness(eid) for eid in witness_ids]
    witness_replays = [w for w in witness_replays if w is not None]

    return {
        "caps": caps,
        "domain": {
            "full_round2_keys": len(all_keys),
            "root_root_committed_keys": len(root_root_keys),
            "new_involving_direct_keys": len(round2_keys),
            "root_root_matches_committed": root_root_matches_committed,
            "overlap_with_committed_entries": len(overlap),
            "round1_new_species": new_r1,
        },
        "direct_round2": {
            "raw_outcome_counts": direct["raw_outcome_counts"],
            "accepted_new_species_count": len(new_r2_declared),
            "accepted_new_species_ids": new_r2_declared,
            "relaxed_new_species_count": len(new_r2_all),
            "relaxed_new_species_ids": new_r2_all,
            "cap_exceeding_species": {
                eid: foreign_by_species[eid] for eid in sorted(foreign_by_species)
            },
            "producer_pairs": direct["producer_pairs"],
            "found_key_counts": direct["found_key_counts"],
        },
        "combined_declared_outcomes": _summarize_outcomes(combined_entries),
        "combined_relaxed_outcomes": _summarize_outcomes(relaxed_entries),
        "conservation_declared": conservation_declared,
        "conservation_relaxed": conservation_relaxed,
        "conservation_sample_rows_declared": _sample_resolved_rows(
            combined_entries, conservation_declared, limit=10
        ),
        "conservation_sample_rows_relaxed": _sample_resolved_rows(
            relaxed_entries, conservation_relaxed, limit=10
        ),
        "species": {
            "round0": species_round0,
            "round1": species_round1,
            "round2_accepted": species_round2_accepted,
            "round2_relaxed": species_round2_relaxed,
            "foreign_reps": foreign_reps,
        },
        "metrics": all_metrics,
        "rounds": {
            "round0": row0,
            "round1": row1,
            "round2_declared_caps": row2_declared,
            "round2_relaxed_width_cap": row2_relaxed,
        },
        "dag_closure_round0": dag_closure_round0,
        "dag_initial_scan_round0": dag_initial_scan_round0,
        "width_cap_thresholds": width_cap_map,
        "witness_replays": witness_replays,
        "round11_labels_by_id": round11_label,
    }


def _cap_threshold_map(
    data: Dict,
    extra_width_caps: Sequence[int] = (),
    extra_q_caps: Sequence[int] = (),
) -> Dict:
    """Exact mapping from a width/q cap to accepted-species and key counts."""
    widths = data["widths"]
    qs = data["qs"]
    key_counts = data["found_key_counts"]
    total_keys = sum(int(v) for v in key_counts.values())
    out_width: Dict[str, Dict] = {}
    width_caps = set(int(w) for w in widths.values())
    width_caps.add(max(int(w) for w in widths.values()) - 1)
    width_caps.update(int(c) for c in extra_width_caps)
    for cap in sorted(width_caps):
        if cap < 0:
            continue
        accepted = sorted(sid for sid, w in widths.items() if int(w) <= cap)
        foreign = sorted(sid for sid, w in widths.items() if int(w) > cap)
        foreign_keys = sum(int(key_counts[sid]) for sid in foreign)
        out_width[str(cap)] = {
            "width_cap": cap,
            "accepted_species_count": len(accepted),
            "accepted_species_ids": accepted,
            "foreign_species_count": len(foreign),
            "foreign_species_ids": foreign,
            "accepted_keys": total_keys - foreign_keys,
            "foreign_keys": foreign_keys,
            "total_emergent_keys": total_keys,
        }
    out_q: Dict[str, Dict] = {}
    q_caps = set(int(q) for q in qs.values())
    q_caps.update(int(c) for c in extra_q_caps)
    for cap in sorted(q_caps):
        accepted = sorted(sid for sid, q in qs.items() if int(q) <= cap)
        foreign = sorted(sid for sid, q in qs.items() if int(q) > cap)
        foreign_keys = sum(int(key_counts[sid]) for sid in foreign)
        out_q[str(cap)] = {
            "q_cap": cap,
            "accepted_species_count": len(accepted),
            "accepted_species_ids": accepted,
            "foreign_species_count": len(foreign),
            "foreign_species_ids": foreign,
            "accepted_keys": total_keys - foreign_keys,
            "foreign_keys": foreign_keys,
            "total_emergent_keys": total_keys,
        }
    return {"by_width_cap": out_width, "by_q_cap": out_q}


def _rule110_catalog_transducers(recon: Dict) -> Dict:
    """Committed Round-11 boundary-transducer sizes mapped to canonical IDs."""
    catalog = recon["internal"]["catalog_data"]
    cat_to_canon = recon["public"]["catalog_to_canonical"]
    out: Dict[str, Dict] = {}
    for entry in catalog["catalogue"]:
        sid = entry["id"]
        cid = cat_to_canon.get(sid)
        if cid is None:
            continue
        iface = catalog["interfaces"].get(sid, {})
        frame = iface.get("frame", {})
        memory = iface.get("memory", {})
        out[cid] = {
            "source": "experiments/round11_rule110_catalog/data/results.json",
            "catalog_id": sid,
            "window_width": frame.get("window_width"),
            "q": frame.get("q"),
            "input_bits_per_step": frame.get("input_bits_per_step"),
            "output_readouts": frame.get("output_readouts"),
            "state_space_total": iface.get("state_space_total"),
            "reachable_states_from_object_orbit": iface.get(
                "reachable_states_from_object_orbit"
            ),
            "quotient_states_window_readout": memory.get(
                "quotient_states_window_readout"
            ),
            "quotient_states_edge_readout": memory.get("quotient_states_edge_readout"),
            "state_bits_window_readout": memory.get("state_bits_window_readout"),
            "state_bits_edge_readout": memory.get("state_bits_edge_readout"),
            "window_words_cycle_committed": entry.get("window_words_cycle"),
        }
    return out


# ---------------------------------------------------------------------------
# Rule 54 / Rule 184 self-contained bounded iterations
# ---------------------------------------------------------------------------


def _iterate_rule(
    rule: int,
    background: Dict,
    root_species: Dict[str, Dict],
    caps: Dict,
    max_rounds: int,
    minimize: bool,
) -> Dict:
    """Self-contained bounded closure iteration with full placement domain."""
    p = int(background["p"])
    species = dict(root_species)
    species_round: Dict[str, int] = {sid: 0 for sid in sorted(species)}
    events: List[Dict] = []
    history: List[Dict] = []
    all_species_reps: Dict[str, Dict] = dict(species)
    removal_records: List[Dict] = []
    final_entries: Dict[str, Dict] = {}
    round_results: List[Dict] = []
    for rnd in range(1, int(max_rounds) + 1):
        alignments = _full_placements(species, p)
        state = cm_language.LanguageState(
            rule=rule,
            backgrounds=[background],
            species=species,
            alignments=alignments,
            reaction_table={},
            conservation_basis={},
            caps=caps,
            provenance={},
        )
        keys = cm_language.declared_collision_keys(state, caps)
        res = _evaluate_keys(state, keys, caps)
        merged = dict(species)
        merged.update(res["found"])
        if minimize:
            kept, removed = _minimize_pairwise_own(merged)
        else:
            kept, removed = merged, {}
        accepted = sorted(set(kept) - set(species))
        removed_new = sorted(
            set(removed) & (set(res["found"]) - set(species))
        )
        for sid in sorted(res["found"]):
            all_species_reps.setdefault(sid, res["found"][sid])
            species_round.setdefault(sid, rnd)
        for sid in sorted(removed):
            ev = removed[sid]
            removal_records.append(
                {
                    "round": rnd,
                    "species_id": sid,
                    "component_a": ev["component_a"],
                    "component_b": ev["component_b"],
                    "offset_a": ev["offset_a"],
                    "offset_b": ev["offset_b"],
                    "q": res["found"].get(sid, all_species_reps.get(sid, {})).get(
                        "temporal_period_q"
                    ),
                    "width": res["found"].get(sid, all_species_reps.get(sid, {})).get(
                        "minimal_window_width"
                    ),
                }
            )
            events.append(
                {
                    "event_id": f"r{rnd}:decomp:{sid}",
                    "kind": "decomposable_removed",
                    "round": rnd,
                    "participants": sorted({ev["component_a"], ev["component_b"]}),
                    "product": sid,
                }
            )
        for sid in accepted:
            pairs = res["producer_pairs"].get(sid, {})
            for pair_str in sorted(pairs):
                a, b = pair_str.split("+")
                events.append(
                    {
                        "event_id": f"r{rnd}:{sid}:{pair_str}",
                        "kind": "pair_collision",
                        "round": rnd,
                        "participants": [a, b],
                        "product": sid,
                    }
                )
        # Conservation on the kept species set and on all found species.
        cons_kept = _conservation_for(res["entries"], sorted(kept), caps)
        cons_all = _conservation_for(res["entries"], sorted(merged), caps)
        new_metrics = _metrics_map(kept)
        all_metrics = _metrics_map(merged)
        unresolved_frac = (
            f"{res['raw_outcome_counts'].get('unresolved', 0)}/{len(keys)}"
            if keys
            else None
        )
        finite_state = {
            sid: cm_core.species_sha256(kept[sid]) for sid in sorted(kept)
        }
        row = {
            "round": rnd,
            "species_before": len(species),
            "species_after": len(kept),
            "reaction_keys": len(keys),
            "raw_outcome_counts": res["raw_outcome_counts"],
            "closure_schema_outcome_counts": _summarize_outcomes(res["entries"]),
            "emergent_found_count": len(res["found"]),
            "new_species_count": len(accepted),
            "new_species_ids": accepted,
            "removed_decomposable_count": len(removed),
            "removed_decomposable_ids": sorted(removed),
            "removed_decomposable_new_species_ids": removed_new,
            "new_width_summary": _width_summary(new_metrics, accepted),
            "emergent_found_width_summary": _width_summary(
                all_metrics, sorted(res["found"])
            ),
            "all_width_summary": _width_summary(all_metrics, sorted(merged)),
            "period_q_values": sorted(
                {int(rep["temporal_period_q"]) for rep in kept.values()}
            ),
            "unresolved_fraction": unresolved_frac,
            "unresolved_fraction_reduced": (
                str(Fraction(res["raw_outcome_counts"].get("unresolved", 0), len(keys)))
                if keys
                else None
            ),
            "cap_escape_entries": res["escape_entries"],
            "conservation_kept": {
                "species_count": cons_kept.get("species_count"),
                "variables": cons_kept.get("variables"),
                "basis_vectors": cons_kept.get("basis_vectors"),
                "equations": cons_kept.get("equations"),
                "rank": cons_kept.get("rank"),
                "nullity": cons_kept.get("nullity"),
                "excluded": cons_kept.get("excluded"),
                "verification": cons_kept.get("verification"),
            },
            "conservation_all_found": {
                "species_count": cons_all.get("species_count"),
                "variables": cons_all.get("variables"),
                "basis_vectors": cons_all.get("basis_vectors"),
                "equations": cons_all.get("equations"),
                "rank": cons_all.get("rank"),
                "nullity": cons_all.get("nullity"),
                "excluded": cons_all.get("excluded"),
                "verification": cons_all.get("verification"),
            },
            "conservation_sample_rows_kept": _sample_resolved_rows(
                res["entries"], cons_kept, limit=6
            ),
            "conservation_sample_rows_all_found": _sample_resolved_rows(
                res["entries"], cons_all, limit=6
            ),
            "state_sha256": hcore.sha256_json(finite_state),
        }
        history.append(row)
        round_results.append(
            {
                "round": rnd,
                "keys": len(keys),
                "entries": res["entries"],
                "found": res["found"],
                "removed": removed,
                "kept": kept,
                "accepted": accepted,
                "result": res,
            }
        )
        species = kept
        final_entries = res["entries"]
        if not accepted:
            # No new species enter the language: fixed point reached.
            break

    metrics = _metrics_map(species)
    # Also retain metrics for all encountered (incl. removed) species.
    all_metrics = _metrics_map(all_species_reps)
    dag = hcore.build_composition_dag(species_round, events)
    # Depth metrics per round for accepted species only (from DAG).
    for row in history:
        rnd = row["round"]
        accepted_round = row["new_species_ids"]
        row["new_hierarchical_depth"] = _depth_summary(dag, accepted_round)
        kept_round = round_results[rnd - 1]["kept"]
        row["species_hierarchical_depth"] = _depth_summary(dag, sorted(kept_round))

    last = round_results[-1] if round_results else None
    return {
        "rule": rule,
        "background": {
            "p": int(background["p"]),
            "L": int(background["L"]),
            "canonical_words": list(background["canonical_words"]),
            "canonical_sha256": background["canonical_sha256"],
            "pure_shift": bool(background["pure_shift"]),
            "shift_s": background.get("shift_s"),
        },
        "caps": caps,
        "minimize": bool(minimize),
        "max_rounds": int(max_rounds),
        "rounds": history,
        "final_species_ids": sorted(species),
        "final_species": species,
        "all_species_reps": all_species_reps,
        "metrics_final": metrics,
        "metrics_all": all_metrics,
        "removal_records": removal_records,
        "dag": dag,
        "round_results": round_results,
        "last_entries": final_entries,
        "termination": "round_fixed_point" if history and history[-1]["new_species_count"] == 0 else "max_rounds_cap",
    }


def rule54_iterations(ctx: Optional[Dict] = None) -> Dict:
    if ctx is None:
        ctx = build_context()
    recon = ctx["recon"]
    sp = recon["internal"]["species_by_canonical_id"]
    bg54 = recon["internal"]["bg54"]
    roots = {sid: sp[sid] for sid in sorted(sp) if sid.startswith("R54-")}
    caps = dict(INTERACTION_CAPS)
    minimized = _iterate_rule(
        54, bg54, roots, caps, max_rounds=RULE54_MAX_ROUNDS, minimize=True
    )
    unminimized = _iterate_rule(
        54,
        bg54,
        roots,
        caps,
        max_rounds=RULE54_UNMINIMIZED_BRANCH_ROUNDS,
        minimize=False,
    )
    # Multi-component decomposition classification.  At round 3 the retained
    # set still contains width-26 movers that need >2 shifted components and
    # are therefore invisible to a pairwise scan; at round 4 additional
    # intermediate clusters enter the found set, enabling pairwise removal.
    final_species = minimized["final_species"]
    if len(minimized["round_results"]) >= 3:
        round3_kept = minimized["round_results"][2]["kept"]
    else:
        round3_kept = final_species
    mc_round3 = {
        sid: hcore.multi_component_decomposition(round3_kept, sid)
        for sid in sorted(round3_kept)
    }
    mc_final = {
        sid: hcore.multi_component_decomposition(final_species, sid)
        for sid in sorted(final_species)
    }
    pairwise_round3 = hcore.decomposable_scan(round3_kept)
    pairwise_final = hcore.decomposable_scan(final_species)
    return {
        "minimized": minimized,
        "unminimized": unminimized,
        "multi_component_round3_kept": mc_round3,
        "pairwise_scan_round3_kept": pairwise_round3,
        "multi_component_final": mc_final,
        "pairwise_scan_final": pairwise_final,
    }


def rule184_iterations(ctx: Optional[Dict] = None) -> Dict:
    if ctx is None:
        ctx = build_context()
    recon = ctx["recon"]
    sp = recon["internal"]["species_by_canonical_id"]
    bg_alt = recon["internal"]["bg184_alt"]
    bg_zero = recon["internal"]["bg184_zero"]
    alt_roots = {
        sid: sp[sid]
        for sid in sorted(sp)
        if sid.startswith("R184-") and sid != "R184-9df527b92e6d"
    }
    zero_roots = {
        sid: sp[sid] for sid in sorted(sp) if sid == "R184-9df527b92e6d"
    }
    caps = dict(INTERACTION_CAPS)
    alt = _iterate_rule(
        184, bg_alt, alt_roots, caps, max_rounds=RULE184_MAX_ROUNDS, minimize=True
    )
    zero = _iterate_rule(
        184, bg_zero, zero_roots, caps, max_rounds=RULE184_MAX_ROUNDS, minimize=True
    )
    # Committed Round-11 decomposable removals for Rule 184.
    collisions = recon["internal"]["collisions_data"]
    decomposable_committed = {}
    for key in ("rule54", "rule184_alternating", "rule184_zero"):
        recs = collisions["species_discovery"][key].get(
            "decomposable_species_removed", []
        )
        decomposable_committed[key] = recs
    return {
        "alternating": alt,
        "zero_background": zero,
        "committed_decomposable_removed": decomposable_committed,
    }
