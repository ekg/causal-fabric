"""Generate ``data/results.json`` and ``manifest.json`` for lane round11_simulator."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import catalog
from . import core
from . import simulator
from . import trace_checker
from . import validation

LANE = "round11_simulator"
COMMAND = "python3 -m experiments.round11_simulator.run_all"
BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

SOURCE_FILES = [
    "experiments/round11_simulator/__init__.py",
    "experiments/round11_simulator/core.py",
    "experiments/round11_simulator/catalog.py",
    "experiments/round11_simulator/simulator.py",
    "experiments/round11_simulator/direct_ca.py",
    "experiments/round11_simulator/trace_checker.py",
    "experiments/round11_simulator/validation.py",
    "experiments/round11_simulator/run_all.py",
    "experiments/round11_simulator/notes.md",
    "experiments/round11_simulator/claims.tsv",
    "tests/test_round11_simulator.py",
]

CONVENTIONS = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i of an integer; x'[i]=f(x[i-1],x[i],x[i+1]) mod N",
    "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
    "background": "B_t = B_{t mod L}; pure-shift backgrounds additionally satisfy F(B_0)=shift_s(B_0), L=p/gcd(p,s)",
    "defect": "D_t = X_t XOR B_t",
    "frame": "pure-shift: frame anchor = lab_anchor - s*t (epoch-0 aligned, time-independent G=shift_{-s} F); general temporal cycle: lab coordinates with background phase t mod L",
    "reaction_time": "t_react = collision_onset_t + settle_lag (settle_lag declared per dataset and verified by exact direct CA)",
    "collision_onset": "compiled from merged collision-table entries: onset state (phases, frame residues, exact separation; plus t mod L for non-pure-shift backgrounds)",
    "cost_coordinates": "direct = N*T cell-rule evaluations; event-driven = counted particle-level state advances, pair schedules, reaction lookups, events, segments",
}


def _dataset_reaction_summary(dataset: catalog.Dataset) -> Dict[str, object]:
    reactions = []
    for pair in sorted(dataset.reactions):
        re = dataset.reactions[pair]
        reactions.append(
            {
                "species_pair": list(pair),
                "outcome": re.outcome,
                "unresolved": re.unresolved,
                "inconsistent": re.inconsistent,
                "settle_lag": re.settle_lag,
                "onset_conditions": [list(c) for c in re.onset_conditions],
                "outgoing": [
                    {"species_id": sid, "phase_at_t_react": ph, "frame_offset": off}
                    for sid, ph, off in re.outgoing
                ],
                "source_entry_count": re.source_count,
                "onset_condition_count": re.onset_condition_count,
            }
        )
    return {
        "rule": dataset.rule,
        "background": {
            "p": dataset.background.p,
            "L": dataset.background.L,
            "words": list(dataset.background.words),
            "pure_shift": dataset.background.pure_shift,
            "shift_s": dataset.background.shift_s,
        },
        "species_count": len(dataset.species),
        "species": [
            {
                "species_id": sid,
                "q": dataset.species[sid].q,
                "e": dataset.species[sid].e,
                "reduced_velocity": dataset.species[sid].velocity_string,
                "defect_width": dataset.species[sid].defect_width,
                "steps": list(dataset.species[sid].steps),
                "alignments": [
                    [int(a), int(b)] for a, b in sorted(dataset.species[sid].alignments)
                ],
                "source": dataset.species[sid].source,
            }
            for sid in sorted(dataset.species)
        ],
        "table_species_ids": list(dataset.table_species_ids),
        "reactions": reactions,
        "settle_lag": dataset.settle_lag,
        "derived_metadata": dataset.derived_metadata,
    }


def _reconcile_backgrounds(bundle: Dict[str, Dict[str, object]], datasets: Dict[str, catalog.Dataset]) -> Dict[str, object]:
    out: Dict[str, object] = {}
    collisions = bundle["collisions"]["data"]
    cat = bundle.get("rule110_catalog", {}).get("data")
    vac = bundle.get("vacuum_discovery", {}).get("data")
    r110_bg = datasets["rule110"].background
    out["rule110"] = {
        "collisions_background": {
            "word": r110_bg.words[0],
            "p": r110_bg.p,
            "s": r110_bg.shift_s,
            "L": r110_bg.L,
        }
    }
    if isinstance(cat, dict):
        ce = cat.get("ether", {}).get("background", {})
        out["rule110"]["rule110_catalog_ether"] = {
            "word": ce.get("word"),
            "p": ce.get("p"),
            "s": ce.get("s"),
            "L": ce.get("temporal_period"),
        }
        out["rule110"]["matches_rule110_catalog"] = (
            ce.get("word") == r110_bg.words[0]
            and ce.get("p") == r110_bg.p
            and ce.get("s") == r110_bg.shift_s
            and ce.get("temporal_period") == r110_bg.L
        )
    if isinstance(vac, dict):
        witnesses = vac.get("witness_recovery", {}).get("witnesses", [])
        w110 = next((w for w in witnesses if w.get("name") == "rule110_ether"), None)
        if w110 is not None:
            out["rule110"]["vacuum_discovery_rule110_ether"] = {
                "witness_word": w110.get("witness_word"),
                "discovered_p": w110.get("discovered_p"),
                "discovered_s_raw": w110.get("discovered_s_raw"),
                "discovered_L": w110.get("discovered_L"),
            }
            out["rule110"]["matches_vacuum_discovery"] = (
                w110.get("witness_word") == r110_bg.words[0]
                and w110.get("discovered_p") == r110_bg.p
                and w110.get("discovered_s_raw") == r110_bg.shift_s
                and w110.get("discovered_L") == r110_bg.L
            )
    # Secondary background reconciliation against collisions data itself only.
    out["rule54_background"] = {
        "words": list(datasets["rule54"].background.words),
        "p": datasets["rule54"].background.p,
        "L": datasets["rule54"].background.L,
        "pure_shift": datasets["rule54"].background.pure_shift,
    }
    out["rule184_alternating_background"] = {
        "words": list(datasets["rule184_alternating"].background.words),
        "p": datasets["rule184_alternating"].background.p,
        "L": datasets["rule184_alternating"].background.L,
        "shift_s": datasets["rule184_alternating"].background.shift_s,
    }
    return out


def declared_configs() -> List[Dict[str, object]]:
    """Declared successful configurations (Rule 110 primary; 54/184 secondary)."""
    return [
        {
            "name": "r110_free_equal_velocity",
            "description": "two same-velocity Rule-110 species on a large ring; no collision within horizon",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 1000,
            "initial_particles": [
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
                {"species_id": "R110-S06", "phase": 0, "lab_anchor": 1390},
            ],
        },
        {
            "name": "r110_annihilation_pair",
            "description": "S05 (v=2/3) behind S01 (v=-1/2); catalogued annihilation",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 400,
            "initial_particles": [
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 614},
            ],
        },
        {
            "name": "r110_emergent_pair",
            "description": "S03 (v=0) behind S01 (v=-1/2); catalogued emergent R110-N01",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 400,
            "initial_particles": [
                {"species_id": "R110-S03", "phase": 0, "lab_anchor": 499},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 600},
            ],
        },
        {
            "name": "r110_two_annihilation_pairs",
            "description": "two staggered independent annihilation pairs",
            "dataset": "rule110",
            "N": 14 * 200,
            "horizon": 600,
            "initial_particles": [
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 586},
                {"species_id": "R110-S06", "phase": 0, "lab_anchor": 1684},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 2084},
            ],
        },
        {
            "name": "r110_emergent_plus_spectator",
            "description": "S03+S01 emergent pair plus far S06 spectator",
            "dataset": "rule110",
            "N": 14 * 200,
            "horizon": 500,
            "initial_particles": [
                {"species_id": "R110-S03", "phase": 0, "lab_anchor": 905},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 1006},
                {"species_id": "R110-S06", "phase": 0, "lab_anchor": 1992},
            ],
        },
        {
            "name": "r110_sequence_s05_s06_s01",
            "description": "S06+S01 annihilate first, leaving spectator S05",
            "dataset": "rule110",
            "N": 14 * 200,
            "horizon": 500,
            "initial_particles": [
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 298},
                {"species_id": "R110-S06", "phase": 0, "lab_anchor": 998},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 1090},
            ],
        },
        {
            "name": "r54_annihilation_pair",
            "description": "Rule-54 right-mover S03 behind left-mover S01; annihilation",
            "dataset": "rule54",
            "N": 4 * 80,
            "horizon": 60,
            "initial_particles": [
                {"species_id": "R54-S03", "phase": 0, "lab_anchor": 101},
                {"species_id": "R54-S01", "phase": 0, "lab_anchor": 124},
            ],
        },
        {
            "name": "r54_emergent_pair",
            "description": "Rule-54 stationary S02 behind left-mover S01; emergent R54-N01",
            "dataset": "rule54",
            "N": 4 * 80,
            "horizon": 80,
            "initial_particles": [
                {"species_id": "R54-S02", "phase": 1, "lab_anchor": 101},
                {"species_id": "R54-S01", "phase": 0, "lab_anchor": 128},
            ],
        },
        {
            "name": "r54_free_stationary_pair",
            "description": "two equal-velocity Rule-54 stationary particles; free ballistic evolution",
            "dataset": "rule54",
            "N": 4 * 80,
            "horizon": 120,
            "initial_particles": [
                {"species_id": "R54-S02", "phase": 1, "lab_anchor": 101},
                {"species_id": "R54-S02", "phase": 3, "lab_anchor": 163},
            ],
        },
        {
            "name": "r184_annihilation_pair",
            "description": "Rule-184 alternating-background particle/hole annihilation",
            "dataset": "rule184_alternating",
            "N": 2 * 40,
            "horizon": 80,
            "initial_particles": [
                {"species_id": "R184-S02", "phase": 0, "lab_anchor": 41},
                {"species_id": "R184-S01", "phase": 0, "lab_anchor": 70},
            ],
        },
    ]


def _failure_witness_specs() -> List[Dict[str, object]]:
    return [
        {
            "name": "w_uncatalogued_species",
            "description": "excitation from the Stage-A rule110_catalog lane (id S10) absent from the compiled collision automaton",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 100,
            "initial_particles": [{"species_id": "S10", "phase": 0, "lab_anchor": 494}],
            "caps": None,
            "expected_code": "uncatalogued_species",
        },
        {
            "name": "w_uncatalogued_collision",
            "description": "approaching pair (R110-S02, R110-S01) absent from the merged reaction table",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 200,
            "initial_particles": [
                {"species_id": "R110-S02", "phase": 0, "lab_anchor": 489},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 544},
            ],
            "caps": None,
            "expected_code": "uncatalogued_collision",
        },
        {
            "name": "w_unresolved_collision",
            "description": "ordered pair (R110-S05, R110-S03) whose merged table outcome is unresolved growth",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 300,
            "initial_particles": [
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
                {"species_id": "R110-S03", "phase": 0, "lab_anchor": 569},
            ],
            "caps": None,
            "expected_code": "unresolved_collision",
        },
        {
            "name": "w_overlapping_collisions",
            "description": "S05 and S06 both approach the same S01 with onsets 76 steps apart inside settle_lag=80",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 300,
            "initial_particles": [
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
                {"species_id": "R110-S06", "phase": 0, "lab_anchor": 578},
                {"species_id": "R110-S01", "phase": 0, "lab_anchor": 670},
            ],
            "caps": None,
            "expected_code": "overlapping_collisions",
        },
        {
            "name": "w_ring_wrap_aliasing",
            "description": "species R110-N01 width 38 on N=28 ring: template wraps onto itself",
            "dataset": "rule110",
            "N": 28,
            "horizon": 100,
            "initial_particles": [{"species_id": "R110-N01", "phase": 0, "lab_anchor": 13}],
            "caps": {"min_ring_size": 14},
            "expected_code": "ring_wrap_aliasing",
        },
        {
            "name": "w_cap_species_width",
            "description": "particle species width 38 exceeds a declared max_species_width cap of 30",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 100,
            "initial_particles": [{"species_id": "R110-N01", "phase": 0, "lab_anchor": 489}],
            "caps": {"max_species_width": 30},
            "expected_code": "cap_exceeded",
        },
        {
            "name": "w_cap_horizon",
            "description": "declared horizon 5000 exceeds max_horizon=2000",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 5000,
            "initial_particles": [{"species_id": "R110-S05", "phase": 0, "lab_anchor": 494}],
            "caps": None,
            "expected_code": "cap_exceeded",
        },
        {
            "name": "w_boundary_inconsistent",
            "description": "ring size not a multiple of background period p=14",
            "dataset": "rule110",
            "N": 14 * 140 + 1,
            "horizon": 100,
            "initial_particles": [{"species_id": "R110-S05", "phase": 0, "lab_anchor": 494}],
            "caps": None,
            "expected_code": "boundary_inconsistent",
        },
        {
            "name": "w_initial_overlap",
            "description": "two coincident initial excitations with overlapping defect supports",
            "dataset": "rule110",
            "N": 14 * 140,
            "horizon": 100,
            "initial_particles": [
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
                {"species_id": "R110-S05", "phase": 0, "lab_anchor": 494},
            ],
            "caps": None,
            "expected_code": "initial_overlap",
        },
    ]


def _run_config(
    dataset: catalog.Dataset, spec: Dict[str, object]
) -> Dict[str, object]:
    N = int(spec["N"])
    horizon = int(spec["horizon"])
    config = list(spec["initial_particles"])
    result = simulator.simulate(dataset, N, horizon, config)
    trace = trace_checker.check_trace(dataset, result, config, tag=str(spec["name"]))
    return {
        "name": spec["name"],
        "description": spec["description"],
        "dataset": spec["dataset"],
        "N": N,
        "horizon": horizon,
        "initial_particles": config,
        "simulator": {
            "events": result.events,
            "collision_windows": [list(w) for w in result.windows],
            "segments": [
                {"t_start": s.t_start, "t_end": s.t_end, "particle_count": len(s.particles)}
                for s in result.segments
            ],
            "cost": result.cost,
            "caps": result.caps,
        },
        "trace_check": trace,
    }


def _cost_scaling(dataset: catalog.Dataset) -> List[Dict[str, object]]:
    """Same free configuration at increasing horizons: event cost constant, direct linear."""
    spec = next(s for s in declared_configs() if s["name"] == "r110_free_equal_velocity")
    out = []
    for horizon in (250, 500, 1000, 2000):
        res = simulator.simulate(dataset, int(spec["N"]), horizon, spec["initial_particles"])
        trace = trace_checker.check_trace(
            dataset, res, spec["initial_particles"], tag=f"cost_scale_T{horizon}"
        )
        out.append(
            {
                "horizon": horizon,
                "exact_full_row_agreement": trace["exact_full_row_agreement"],
                "checked_free_times": trace["checked_free_times"],
                "direct_cell_updates": trace["cost_accounting"]["direct"]["cell_updates"],
                "event_operation_count": trace["cost_accounting"]["event_operation_count"],
                "event_cost": res.cost,
            }
        )
    return out


def _run_failure_witnesses(
    datasets: Dict[str, catalog.Dataset], bundle: Dict[str, Dict[str, object]]
) -> List[Dict[str, object]]:
    out = []
    cat_species_ids = []
    cat = bundle.get("rule110_catalog", {}).get("data")
    if isinstance(cat, dict):
        cat_species_ids = [c.get("id") for c in cat.get("catalogue", [])]
    for spec in _failure_witness_specs():
        dataset = datasets[str(spec["dataset"])]
        observed = None
        detail = None
        passed = False
        try:
            simulator.simulate(
                dataset,
                int(spec["N"]),
                int(spec["horizon"]),
                spec["initial_particles"],
                caps=spec.get("caps"),
            )
        except simulator.DeclarativeFailure as exc:
            observed = exc.code
            detail = exc.as_dict()
            passed = observed == spec["expected_code"]
        row: Dict[str, object] = {
            "name": spec["name"],
            "description": spec["description"],
            "dataset": spec["dataset"],
            "N": spec["N"],
            "horizon": spec["horizon"],
            "initial_particles": spec["initial_particles"],
            "caps": spec["caps"],
            "expected_code": spec["expected_code"],
            "observed_code": observed,
            "passed": passed,
            "failure": detail,
        }
        if spec["name"] == "w_uncatalogued_species":
            row["evidence"] = {
                "species_in_rule110_catalog_lane": "S10" in cat_species_ids,
                "species_in_compiled_collision_catalogue": "S10" in dataset.species,
                "rule110_catalog_species_count": len(cat_species_ids),
            }
        if spec["name"] == "w_ring_wrap_aliasing":
            sp = dataset.species["R110-N01"]
            n = int(spec["N"])
            row["evidence"] = {
                "species_defect_width": sp.defect_width,
                "ring_size": n,
                "phase0_expected_cells": sp.sizes[0],
                "phase0_template_popcount_on_small_ring": core.template_mask(
                    sp.shapes, 0, 13, n
                ).bit_count(),
                "phase1_expected_cells": sp.sizes[1],
                "phase1_template_popcount_on_small_ring": core.template_mask(
                    sp.shapes, 1, 13, n
                ).bit_count(),
            }
        out.append(row)
    return out


def main() -> Dict[str, object]:
    bundle, datasets = catalog.compile_all_datasets(ROOT)
    free_flow = validation.validate_free_flow(datasets)
    reaction_validation = validation.validate_reaction_tables(datasets, bundle)

    sims = []
    for spec in declared_configs():
        sims.append(_run_config(datasets[spec["dataset"]], spec))
    cost_scaling = _cost_scaling(datasets["rule110"])
    witnesses = _run_failure_witnesses(datasets, bundle)

    reaction_summaries = {
        key: _dataset_reaction_summary(dataset) for key, dataset in datasets.items()
    }
    caps = {
        "dataset_caps": {key: dataset.caps for key, dataset in datasets.items()},
        "settle_lag": {key: dataset.settle_lag for key, dataset in datasets.items()},
        "uncatalogued_contact_clearance": {
            key: 2
            * max([sp.defect_width for sp in dataset.species.values()] + [14])
            + 14
            for key, dataset in datasets.items()
        },
        "declared_configs": [
            {"name": s["name"], "N": s["N"], "horizon": s["horizon"]}
            for s in declared_configs()
        ],
        "cost_scaling_horizons": [250, 500, 1000, 2000],
        "failure_witnesses": [
            {"name": s["name"], "N": s["N"], "horizon": s["horizon"], "caps": s["caps"]}
            for s in _failure_witness_specs()
        ],
    }

    all_traces_ok = all(
        s["trace_check"]["exact_full_row_agreement"] and s["trace_check"]["sample_checks_all_pass"]
        for s in sims
    )
    summary = {
        "datasets": sorted(datasets),
        "reaction_table_entries_validated": reaction_validation["entries_checked"],
        "reaction_onset_matches": reaction_validation["onset_matches"],
        "resolved_entries_verified": reaction_validation["resolved_verified"],
        "unresolved_entries": reaction_validation["unresolved_entries"],
        "free_flow_checks": {
            key: free_flow[key]["checks"] for key in sorted(free_flow)
        },
        "free_flow_failures": {
            key: free_flow[key]["failures"] for key in sorted(free_flow)
        },
        "declared_configs": len(sims),
        "declared_configs_all_exact": all_traces_ok,
        "declared_config_events": sum(len(s["simulator"]["events"]) for s in sims),
        "failure_witnesses": len(witnesses),
        "failure_witnesses_all_expected": all(w["passed"] for w in witnesses),
        "cost_scaling_all_exact": all(
            row["exact_full_row_agreement"] for row in cost_scaling
        ),
    }

    results = {
        "lane": LANE,
        "round": 11,
        "command": COMMAND,
        "evidence_type": (
            "exact integer/boolean/rational arithmetic on finite rings plus SHA-256 "
            "over deterministic serializations; no floating point"
        ),
        "conventions": CONVENTIONS,
        "stage_a_sources": {
            key: {"path": v["path"], "present": v["present"], "sha256": v["sha256"]}
            for key, v in bundle.items()
        },
        "background_reconciliation": _reconcile_backgrounds(bundle, datasets),
        "caps": caps,
        "reaction_tables": reaction_summaries,
        "free_flow_validation": free_flow,
        "reaction_table_validation": reaction_validation,
        "config_simulations": sims,
        "cost_scaling": cost_scaling,
        "failure_witnesses": witnesses,
        "summary": summary,
    }
    out_path = BASE / "data" / "results.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    results_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
    source_sha = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        if p.exists():
            source_sha[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
        else:
            source_sha[rel] = None
    manifest = {
        "lane": LANE,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "parameters": caps,
        "source_sha256": source_sha,
        "summary": summary,
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    print(f"results_sha256={results_sha}")
    return results


if __name__ == "__main__":
    main()
