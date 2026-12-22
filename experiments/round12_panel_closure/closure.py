"""Closure iteration and per-rule tables for the Round-12 panel lane (A3).

Uses the committed A1 reference implementation verbatim for the language state
``L``, synchronous update operator ``Phi`` (``language.iterate_closure``),
outcome classes, provenance DAG, exact rational conservation basis and closure
modalities.  This module adds the panel-lane bookkeeping: per-rule collision
caps (ring width rounded to a multiple of the background period), enriched
per-round history/width metrics, multiplicity-aware exact conservation
cross-checks, primitive/minimized closure variant, and compact per-rule table
hashes.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from experiments.round12_closure_model import collision as closure_collision
from experiments.round12_closure_model import core as closure_core
from experiments.round12_closure_model import language as closure_language

from . import core

RESOLVED_KINDS = closure_language.RESOLVED_KINDS


def collision_caps_for_background(
    base_caps: Dict, background: Dict
) -> Dict:
    """Copy declared collision caps and add the rule-specific ``ring_periods``.

    A1 ``collision.evaluate_collision_direct`` uses ``n = p * ring_periods``;
    we round the ring width up to the smallest multiple of the background
    spatial period ``p`` that is at least ``ring_width_min``.
    """
    caps = dict(base_caps)
    p = int(background["p"])
    ring_width_min = int(caps["ring_width_min"])
    caps["ring_periods"] = max(2, (ring_width_min + p - 1) // p)
    caps["ring_width"] = p * int(caps["ring_periods"])
    return caps


def build_language_state(
    rule: int,
    background: Dict,
    species: Dict[str, Dict],
    alignments: Dict[str, List[Dict]],
    coll_caps: Dict,
) -> closure_language.LanguageState:
    reps = {sid: species[sid]["rep"] for sid in sorted(species)}
    return closure_language.LanguageState(
        rule=int(rule),
        backgrounds=[background],
        species=reps,
        alignments={
            sid: sorted(
                [
                    {
                        "phase": int(a["phase"]),
                        "anchor_residue": int(a["anchor_residue"]),
                    }
                    for a in alignments[sid]
                ],
                key=lambda a: (a["phase"], a["anchor_residue"]),
            )
            for sid in sorted(reps)
        },
        reaction_table={},
        conservation_basis={},
        caps=dict(coll_caps),
        provenance={
            "species_origins": {
                sid: {
                    "kind": "seed_scan",
                    "first_hit": species[sid]["first_hit"],
                }
                for sid in sorted(species)
            },
            "discovery_edges": [],
            "minimization_removed": {},
        },
    )


def _species_brief(rep: Dict) -> Dict:
    return {
        "id": rep["id"],
        "q": int(rep["temporal_period_q"]),
        "d": int(rep["displacement_d"]),
        "reduced_velocity": rep["reduced_velocity"],
        "minimal_window_width": int(rep["minimal_window_width"]),
        "defect_cells_max": max(len(sh) for sh in rep["canonical_shape_cycle"]),
        "canonical_sha256": closure_core.species_sha256(rep),
    }


def _enrich_history(history: Sequence[Dict]) -> List[Dict]:
    out: List[Dict] = []
    for row in history:
        new_species = row.get("new_species", [])
        new_count = len(new_species)
        new_widths = [int(sp["width"]) for sp in new_species]
        out.append(
            {
                "round": int(row["round"]),
                "species_before": int(row["species_before"]),
                "species_after": int(row["species_after"]),
                "new_species": list(new_species),
                "new_species_count": new_count,
                "new_species_ids": [str(sp["id"]) for sp in new_species],
                "new_species_widths": new_widths,
                "new_species_max_width": max(new_widths) if new_widths else None,
                "removed_species": list(row.get("removed_species", [])),
                "removed_species_count": len(row.get("removed_species", [])),
                "outcome_counts": dict(row.get("outcome_counts", {})),
                "unresolved_count": int(row.get("unresolved_count", 0)),
                "foreign_count": int(row.get("foreign_count", 0)),
                "conservation_rank": row.get("conservation_rank"),
                "conservation_nullity": row.get("conservation_nullity"),
                "state_hash": row["state_hash"],
                "projection_hash": row["projection_hash"],
            }
        )
    return out


def _growth_metrics(history: Sequence[Dict]) -> Dict:
    growth_rounds = [
        h for h in history if int(h["new_species_count"]) > 0
    ]
    widths = [h["new_species_max_width"] for h in growth_rounds]
    strict_steps = 0
    for i in range(1, len(widths)):
        if widths[i] is not None and widths[i - 1] is not None and widths[i] > widths[i - 1]:
            strict_steps += 1
    return {
        "new_species_per_round": [int(h["new_species_count"]) for h in history],
        "unresolved_per_round": [int(h["unresolved_count"]) for h in history],
        "foreign_per_round": [int(h["foreign_count"]) for h in history],
        "max_new_width_per_round": [h["new_species_max_width"] for h in history],
        "growth_round_count": len(growth_rounds),
        "strict_new_width_growth_steps": strict_steps,
        "rounds_run": len(history),
    }


def _conservation_cross_check(
    final_state: closure_language.LanguageState, caps: Dict
) -> Dict:
    exact = core.exact_multiset_conservation(
        final_state.reaction_table, sorted(final_state.species), caps=caps
    )
    stored = final_state.conservation_basis
    mismatch = (
        int(exact["rank"]) != int(stored.get("rank", -1))
        or int(exact["nullity"]) != int(stored.get("nullity", -1))
        or list(exact["basis_vectors"]) != list(stored.get("basis_vectors", []))
    )
    check = core.basis_vector_check(
        exact["basis_vectors"],
        final_state.reaction_table,
        sorted(final_state.species),
    )
    return {
        "a1_stored_rank": stored.get("rank"),
        "a1_stored_nullity": stored.get("nullity"),
        "a1_stored_equations": stored.get("equations"),
        "a1_stored_basis_vectors": stored.get("basis_vectors"),
        "exact_multiset_rank": exact["rank"],
        "exact_multiset_nullity": exact["nullity"],
        "exact_multiset_equations": exact["equations"],
        "exact_multiset_basis_vectors": exact["basis_vectors"],
        "exact_multiset_excluded": exact["excluded"],
        "exact_multiset_basis_check": check,
        "basis_matches_a1_stored": not mismatch,
    }


def _non_colliding_residual_audit(
    reaction_table: Dict[str, Dict]
) -> Dict:
    bad = 0
    rows = 0
    for kstr in sorted(reaction_table):
        entry = reaction_table[kstr]
        if entry["outcome_kind"] != "non_colliding":
            continue
        rows += 1
        residual = entry.get("residual", {})
        if int(residual.get("cells_at_T", 0)) > 0:
            bad += 1
    return {"non_colliding_rows": rows, "non_colliding_with_nonzero_residual": bad}


def summarize_closure(
    result: Dict,
    initial_species: Dict[str, Dict],
    caps: Dict,
) -> Dict:
    final_state: closure_language.LanguageState = result["final_state"]
    history = _enrich_history(result["history"])
    status = dict(result["status"])
    dag = final_state.provenance.get("dag", {})
    conservation = _conservation_cross_check(final_state, caps)
    non_colliding_audit = _non_colliding_residual_audit(final_state.reaction_table)
    outcome_counts = dict(status.get("outcome_counts", {}))
    class_summary = {
        "annihilation": int(outcome_counts.get("annihilation", 0)),
        "emergent_resolved": int(outcome_counts.get("emergent_resolved", 0)),
        "resolved_known": int(outcome_counts.get("resolved_known", 0)),
        "non_colliding": int(outcome_counts.get("non_colliding", 0)),
        "unresolved": int(outcome_counts.get("unresolved", 0)),
        "foreign": int(outcome_counts.get("foreign", 0)),
    }
    final_species = [
        _species_brief(final_state.species[sid]) for sid in sorted(final_state.species)
    ]
    decomposable_final = closure_language.decomposable_species(final_state.species)
    decomposable_initial = closure_language.decomposable_species(
        {sid: rec["rep"] for sid, rec in sorted(initial_species.items())}
    )
    return {
        "status": status,
        "primary": status["primary"],
        "rounds_run": int(result["rounds_run"]),
        "termination": result["termination"],
        "per_round": history,
        "growth": _growth_metrics(history),
        "collision_class_summary": class_summary,
        "interaction_domain_empty": bool(
            status.get("coverage", {}).get("expected_keys") == 0
        ),
        "conservation": conservation,
        "non_colliding_residual_audit": non_colliding_audit,
        "final_species": final_species,
        "final_species_count": len(final_species),
        "final_species_ids": [sp["id"] for sp in final_species],
        "final_species_max_width": max(
            (sp["minimal_window_width"] for sp in final_species), default=0
        ),
        "decomposable_initial_ids": sorted(decomposable_initial),
        "decomposable_final_ids": sorted(decomposable_final),
        "primitive_final_ids": sorted(
            sid for sid in final_state.species if sid not in decomposable_final
        ),
        "provenance": {
            "discovery_edge_count": len(
                final_state.provenance.get("discovery_edges", [])
            ),
            "species_origin_count": len(
                final_state.provenance.get("species_origins", {})
            ),
            "dag_node_count": int(dag.get("node_count", 0)),
            "dag_edge_count": int(dag.get("edge_count", 0)),
            "dag_acyclic": bool(dag.get("acyclic", False)),
            "dag_sha256": dag.get("dag_sha256"),
        },
        "state_hash": closure_language.state_hash(final_state),
        "projection_hash": closure_language.stabilized_projection_hash(final_state),
    }


def run_panel_closure(
    rule: int,
    primary_info: Dict,
    coll_caps: Dict,
    max_rounds: int = core.MAX_ROUNDS,
    minimize: bool = core.MINIMIZE,
) -> Dict:
    """Run the A1 closure iteration on a discovered language state."""
    # Rebuild the A1 background interface from primary_background fields.
    pb = primary_info["primary_background"]
    background = {
        "rule": int(rule),
        "p": int(pb["p"]),
        "L": int(pb["L"]),
        "canonical_words": list(pb["canonical_words"]),
        "pure_shift": bool(pb["pure_shift"]),
        "shift_s": pb.get("shift_s"),
        "canonical_sha256": pb["canonical_sha256"],
    }
    caps = collision_caps_for_background(coll_caps, background)
    species = primary_info["species"]
    alignments = primary_info["alignments"]
    state = build_language_state(
        rule, background, species, alignments, caps
    )
    if not species:
        state.conservation_basis = core.exact_multiset_conservation(
            {}, [], caps=caps
        )
        status = closure_language.evaluate_closure_modalities(state)
        empty_result = {
            "final_state": state,
            "history": [],
            "rounds_run": 0,
            "termination": "vacuous_no_species",
            "status": status,
        }
        summary = summarize_closure(empty_result, species, caps)
        summary["caps"] = caps
        return summary
    result = closure_language.iterate_closure(
        state,
        closure_collision.evaluate_collision_direct,
        caps=caps,
        max_rounds=int(max_rounds),
        minimize=bool(minimize),
    )
    summary = summarize_closure(result, species, caps)
    summary["caps"] = caps
    return summary


def rule_table_hash(rule_result: Dict) -> str:
    """Compact deterministic hash of the per-rule finite closure table."""
    table = {
        "rule": int(rule_result["rule"]),
        "primary_background_sha256": rule_result["primary_background"][
            "canonical_sha256"
        ],
        "initial_species": [
            [sp["id"], sp["q"], sp["d"], sp["minimal_window_width"]]
            for sp in rule_result["discovery"]["species"]
        ],
        "closure_primary": rule_result["closure"]["primary"],
        "rounds_run": rule_result["closure"]["rounds_run"],
        "termination": rule_result["closure"]["termination"],
        "per_round": [
            [
                h["round"],
                h["new_species_ids"],
                h["outcome_counts"],
                h["conservation_rank"],
                h["conservation_nullity"],
            ]
            for h in rule_result["closure"]["per_round"]
        ],
        "final_species": [
            [sp["id"], sp["q"], sp["d"], sp["minimal_window_width"]]
            for sp in rule_result["closure"]["final_species"]
        ],
        "conservation": [
            rule_result["closure"]["conservation"]["a1_stored_rank"],
            rule_result["closure"]["conservation"]["a1_stored_nullity"],
            rule_result["closure"]["conservation"]["a1_stored_basis_vectors"],
        ],
    }
    return core.sha256_json(table)
