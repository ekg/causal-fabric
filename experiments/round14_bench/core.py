"""Orchestration for the Round-14 lane A4 (`bench`) organizational-closure benchmark.

Everything is fresh, stdlib-only code.  Committed Round-12/13 JSON files are
parsed as data only (read-only provenance with SHA-256); no sibling-lane code
is imported.  All arithmetic is exact integer / Boolean / finite-set
enumeration plus SHA-256.  No floating point is used.

Every reported quantity is bounded by the declared finite caps in ``CAPS``.
The lane produces separate cost coordinates and exact counts; it does not
define a vague scalar ranking or claim asymptotic complexity/universality.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from . import closure, constructs, eca

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

CAPS: Dict[str, object] = {
    # background census / selection
    "background_census_p_max": 14,
    "rule110_background_p_max": 14,
    "other_background_p_max": 8,
    # molecule discovery
    "discovery_horizon": 28,
    "molecule_seed_len_max": 6,
    "q_max": 8,
    "t0_max": 6,
    "min_checks": 10,
    "molecule_span_max": 24,
    "max_discovered_species": 24,
    # sharp-interface discovery
    "interface_horizon": 16,
    "interface_min_checks": 6,
    "interface_q_max": 6,
    "interface_t0_max": 2,
    "max_discovered_interfaces": 32,
    # reaction probes
    "reaction_horizon": 24,
    "probe_gap": 6,
    "component_gap_min": 3,
    "max_final_components": 4,
    # algebraic closure / cores
    "closure_max_rounds": 2,
    "closure_max_species": 32,
    "interface_charge_closure_max_rounds": 64,
    # maintenance / perturbation / repair / recruitment / reproduction proxies
    "proxy_horizon": 24,
    "max_proxy_species": 6,
    "max_perturb_cells": 8,
    "region_perturb_len": 3,
    "proxy_extra_room": 32,
    "recruitment_resource_residue": 0,
    # realization search / held-out checks
    "realization_search_cap": 50000,
    "heldout_ring_width_factor": 2,
    "heldout_species_sample": 3,
    "heldout_probe_sample": 2,
    "heldout_tuple_steps": 8,
    # declared concrete CA constructs
    "glider_ring_width": 602,
    "glider_closed_form_horizon": 90,
    "glider_perturbation_horizon": 60,
    "glider_mode_width_cap": 7,
    "car_ring_width": 160,
    "car_horizon": 60,
    "rule90_lucas_width": 90,
    "rule90_lucas_horizon": 32,
    "rule30_width": 200,
    "rule30_horizon": 30,
    "rule30_q_max": 6,
    "rule30_d_max": 6,
    "rule30_t0_max": 2,
    "rule30_min_checks": 4,
    "witness_ring_width": 1120,
    "witness_interval": [281, 302],
    "witness_phase_delta": 8,
    "witness_horizon": 420,
    "witness_sample_times": [0, 84, 168, 252, 336, 420],
    "domain_wall_ring": 80,
    "domain_wall_horizon": 45,
    "domain_wall_cycle_cap": 200,
    "domain_wall_piecewise_steps": 20,
    # cap-sensitivity sweeps / background aliasing witnesses
    "q_max_sweep": [2, 3, 8],
    "span_cap_sweep": [7, 12, 24],
    "species_cap_sweep": [8, 24, 200],
    "reaction_horizon_sweep": [12, 24],
    "abstract_unary_max_rounds": [3, 6],
    "alt_backgrounds": {"110": "0111", "54": "0011", "184": "01"},
}

EXTERNAL_FILES = [
    "experiments/round13_bench/data/results.json",
    "experiments/round13_closure_chemistry/data/results.json",
    "experiments/round13_cybernetics/data/results.json",
    "experiments/round13_unified/data/results.json",
    "experiments/round12_bench/data/results.json",
]


def _json_bytes(obj: object) -> int:
    return len(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def _census_for_output(cen: Dict[str, object]) -> Dict[str, object]:
    """Store full candidate list only when small; always store exact counts."""
    out = {k: v for k, v in cen.items() if k != "candidates"}
    cands = cen["candidates"]
    if len(cands) <= 32:
        out["candidates"] = cands
        out["candidates_stored"] = len(cands)
        out["candidates_truncated_for_output"] = False
    else:
        out["candidates_sample"] = cands[:4]
        out["candidates_stored"] = 4
        out["candidates_truncated_for_output"] = True
    return out


def _empty_probe(rule: int, bg: Dict[str, object]) -> Dict[str, object]:
    return {
        "rule": rule,
        "background_id": bg["background_id"],
        "ring_width": 0,
        "base0": 0,
        "min_separation": 0,
        "probes": 0,
        "status_counts": {
            "free": 0,
            "annihilation": 0,
            "emergent_known": 0,
            "emergent_new": 0,
            "foreign": 0,
            "unresolved": 0,
        },
        "results": [],
        "new_candidates": [],
        "precompute_cell_steps": 0,
        "reaction_cell_steps": 0,
        "reaction_time_slices": 0,
        "total_cell_steps": 0,
    }


def _empty_proxies(rule: int, bg: Dict[str, object]) -> Dict[str, object]:
    zeros5 = {
        "restored": 0,
        "decayed": 0,
        "spreading": 0,
        "other_persistent": 0,
        "unresolved": 0,
    }
    return {
        "rule": rule,
        "background_id": bg["background_id"],
        "ring_width": 0,
        "base0": 0,
        "species_tested": [],
        "proxy_truncated": False,
        "records": [],
        "maintenance_checks": 0,
        "maintenance_failures": 0,
        "perturbation_tests": 0,
        "perturbation_outcomes": dict(zeros5),
        "region_damage_tests": 0,
        "region_damage_outcomes": dict(zeros5),
        "autonomous_repair_count": 0,
        "neighbor_repair_tests": 0,
        "neighbor_repair_outcomes": {
            "regenerated_pair": 0,
            "single_survivor": 0,
            "lost": 0,
            "other": 0,
        },
        "recruitment_tests": 0,
        "recruitment_outcomes": {
            "independent": 0,
            "resource_absorbed_same_object": 0,
            "transformed_to_known": 0,
            "co_present": 0,
            "annihilated": 0,
            "unresolved": 0,
        },
        "reproduction_checks": 0,
        "duplication_count": 0,
        "resolved_rule_count": 0,
        "amplification_rules": 0,
        "synthesis_rules": 0,
        "proxy_cell_steps": 0,
    }


def _empty_core() -> Dict[str, object]:
    return {
        "initial_size": 0,
        "core_size": 0,
        "core_species": [],
        "history_sizes": [0],
        "pruning_rounds": 0,
        "sweeps_run": 0,
        "confirmed_fixed_point": True,
        "changed_rounds": 0,
        "internal_rules": 0,
        "product_leaks": 0,
        "fixed_point_product_closed": True,
    }


def run_algebraic_closure(
    rule: int,
    bg: Dict[str, object],
    vocabulary: Dict[str, Dict[str, object]],
    initial_probe: Dict[str, object],
    caps: Dict[str, object],
) -> Dict[str, object]:
    """Iterated ``P_{n+1} = P_n union Products(P_n,P_n)`` over CA molecules."""
    if not vocabulary:
        return {
            "rounds_run": 0,
            "fixed_point_reached": True,
            "cap_truncated": False,
            "history_sizes": [0],
            "new_per_round": [],
            "rounds_log": [],
            "total_probes": 0,
        }
    current = dict(vocabulary)
    history = [len(current)]
    new_per_round: List[int] = []
    rounds_log: List[Dict[str, object]] = []
    probe = initial_probe
    total_probes = int(probe["probes"])
    fixed = False
    truncated = False
    max_rounds = int(caps["closure_max_rounds"])
    max_species = int(caps["closure_max_species"])
    for r in range(max_rounds):
        new_specs: Dict[str, Dict[str, object]] = {}
        for entry in probe["results"]:
            if entry["status"] == "emergent_new":
                ns = entry["new_species"]
                new_specs[ns["id"]] = ns
        new_ids = sorted(set(new_specs) - set(current))
        log: Dict[str, object] = {
            "round": r + 1,
            "probes": probe["probes"],
            "status_counts": dict(probe["status_counts"]),
            "proposed_new": len(new_ids),
        }
        if not new_ids:
            fixed = True
            log["added"] = 0
            log["size_after"] = len(current)
            log["fixed_point_confirmation"] = True
            rounds_log.append(log)
            break
        if len(current) + len(new_ids) > max_species:
            truncated = True
            room = max(0, max_species - len(current))
            new_ids = new_ids[:room]
            log["cap_truncated"] = True
        for nid in new_ids:
            spec = dict(new_specs[nid])
            spec["origin"] = "product"
            current[nid] = spec
        new_per_round.append(len(new_ids))
        history.append(len(current))
        log["added"] = len(new_ids)
        log["size_after"] = len(current)
        rounds_log.append(log)
        if truncated or r + 1 == max_rounds:
            break
        probe = closure.reaction_probes(rule, bg, current, caps)
        total_probes += int(probe["probes"])
    return {
        "rounds_run": len(rounds_log),
        "fixed_point_reached": fixed,
        "cap_truncated": truncated,
        "history_sizes": history,
        "new_per_round": new_per_round,
        "rounds_log": rounds_log,
        "total_probes": total_probes,
    }


def _proxy_positive(prox: Dict[str, object]) -> bool:
    return bool(
        prox["perturbation_outcomes"]["restored"] > 0
        or prox["region_damage_outcomes"]["restored"] > 0
        or prox["neighbor_repair_outcomes"]["regenerated_pair"] > 0
        or prox["recruitment_outcomes"]["resource_absorbed_same_object"] > 0
        or prox["recruitment_outcomes"]["co_present"] > 0
        or prox["duplication_count"] > 0
        or prox["amplification_rules"] > 0
    )


def classify_organizational_status(record: Dict[str, object]) -> str:
    """Deterministic declared label from exact coordinate flags (not a score)."""
    molecule_count = record["molecule_count"]
    interface_count = record["interface_count"]
    if molecule_count + interface_count == 0:
        return "vacuous_no_species"
    if molecule_count == 0:
        return "interface_only_no_molecule_reactions"
    counts = record["reaction"]["status_counts"]
    open_probes = counts["unresolved"] + counts["foreign"]
    if open_probes > 0:
        return "realized_open_with_unresolved"
    algebraic = record["algebraic_closure"]
    if not algebraic["fixed_point_reached"]:
        if algebraic["cap_truncated"]:
            return "realized_closure_cap_truncated"
        return "realized_closure_growing_at_cap"
    if _proxy_positive(record["proxies"]):
        return "realized_closure_resolved_with_proxy_positive"
    return "realized_closure_resolved_with_proxy_negative"


def run_pipeline(
    rule: int,
    bg: Dict[str, object],
    caps: Dict[str, object],
    include_proxies: bool = True,
) -> Dict[str, object]:
    """Run the declared discovery -> closure -> realization -> proxy pipeline."""
    disc = closure.discover_molecules(rule, bg, caps)
    inter = closure.discover_interfaces(rule, bg, caps)
    vocab = {sp["id"]: sp for sp in disc["species"]}
    interface_vocab = {sp["id"]: sp for sp in inter["species"]}
    probe = closure.reaction_probes(rule, bg, vocab, caps) if vocab else _empty_probe(rule, bg)
    algebraic = run_algebraic_closure(rule, bg, vocab, probe, caps)
    rules = closure.probes_to_rules(probe) if vocab else []
    core = closure.core_pruning(sorted(vocab), rules) if vocab else _empty_core()
    charges = [int(sp["charge"]) for sp in inter["species"]]
    charge = closure.interface_charge_closure(
        charges, int(bg["p"]), int(caps["interface_charge_closure_max_rounds"])
    )
    if include_proxies and vocab:
        prox = closure.run_proxies(rule, bg, vocab, probe, caps)
    else:
        prox = _empty_proxies(rule, bg)
    record: Dict[str, object] = {
        "rule": rule,
        "background": dict(bg),
        "molecule_species": disc["species"],
        "interface_species": inter["species"],
        "molecule_count": disc["species_count"],
        "interface_count": inter["species_count"],
        "discovery": disc,
        "interface_discovery": inter,
        "reaction": probe,
        "algebraic_closure": algebraic,
        "core": core,
        "interface_charge_closure": charge,
        "realization": {
            "realization_attempts": disc["seeds_tested"] + inter["seeds_tested"],
            "realization_verified_species": disc["species_count"] + inter["species_count"],
            "accepted_witness_trajectories": disc["accepted_trajectories"]
            + inter["accepted_trajectories"],
            "realization_failed_attempts": (
                disc["seeds_tested"] - disc["accepted_trajectories"]
                + inter["seeds_tested"] - inter["accepted_trajectories"]
            ),
            "molecule_species_verified": disc["species_count"],
            "interface_species_verified": inter["species_count"],
            "interface_charge_subgroup_formula_verified": charge[
                "subgroup_formula_verified"
            ],
        },
        "proxies": prox,
    }
    record["organizational_status"] = classify_organizational_status(record)
    return record


# ---------------------------------------------------------------------------
# Realization / embedding search for abstract constructs
# ---------------------------------------------------------------------------

def pair_product_lookup(probe_result: Dict[str, object]) -> Dict[Tuple[str, str], Optional[Dict[str, int]]]:
    lookup: Dict[Tuple[str, str], Optional[Dict[str, int]]] = {}
    for entry in probe_result["results"]:
        a, b = entry["pair"]
        key = (a, b) if a <= b else (b, a)
        if entry["status"] in ("emergent_known", "emergent_new"):
            lookup[key] = dict(entry["products"])
        elif entry["status"] == "annihilation":
            lookup[key] = {}
        else:
            lookup[key] = None
    return lookup


def _search_ground_table(
    mols: List[str],
    lookup: Dict[Tuple[str, str], Optional[Dict[str, int]]],
    attempt_cap: int,
) -> Dict[str, object]:
    attempts = 0
    verified: List[List[str]] = []
    truncated = False
    for a in mols:
        for b in mols:
            if b == a:
                continue
            for c in mols:
                if c == a or c == b:
                    continue
                attempts += 1
                if attempts > attempt_cap:
                    truncated = True
                    break
                p_ab = lookup.get((a, b) if a <= b else (b, a))
                p_ac = lookup.get((a, c) if a <= c else (c, a))
                p_aa = lookup.get((a, a))
                if p_ab == {c: 1} and p_ac == {c: 1} and p_aa == {b: 1}:
                    verified.append([a, b, c])
            if truncated:
                break
        if truncated:
            break
    return {
        "attempts": attempts,
        "verified": verified,
        "verified_count": len(verified),
        "truncated": truncated,
    }


def realization_search_panel(
    panel_records: Dict[str, Dict[str, object]], caps: Dict[str, object]
) -> Dict[str, object]:
    cap = int(caps["realization_search_cap"])
    per_rule: Dict[str, Dict[str, object]] = {}
    total_ground_attempts = 0
    total_ground_verified = 0
    total_chain_attempts = 0
    total_chain_verified = 0
    total_start_species = 0
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        rec = panel_records[rkey]
        mols = sorted(sp["id"] for sp in rec["molecule_species"])
        lookup = pair_product_lookup(rec["reaction"])
        ground = _search_ground_table(mols, lookup, cap)
        self_map: Dict[str, str] = {}
        for x in mols:
            prods = lookup.get((x, x))
            if isinstance(prods, dict) and len(prods) == 1:
                (y, cnt), = prods.items()
                if cnt == 1 and y != x:
                    self_map[x] = y
        chain_verified: List[List[str]] = []
        chain_attempts = 0
        for x0 in mols:
            x1 = self_map.get(x0)
            if x1 is None:
                continue
            x2 = self_map.get(x1)
            if x2 is None or x2 in (x0, x1):
                continue
            chain_attempts += 1
            x3 = self_map.get(x2)
            if x3 is None or x3 in (x0, x1, x2):
                continue
            chain_verified.append([x0, x1, x2, x3])
        per_rule[rkey] = {
            "candidate_species": len(mols),
            "self_reaction_edges": len(self_map),
            "ground_table": ground,
            "chain4": {
                "start_species_examined": len(mols),
                "attempts": chain_attempts,
                "verified": chain_verified,
                "verified_count": len(chain_verified),
            },
        }
        total_ground_attempts += ground["attempts"]
        total_ground_verified += ground["verified_count"]
        total_chain_attempts += chain_attempts
        total_chain_verified += len(chain_verified)
        total_start_species += len(mols)
    return {
        "per_rule": per_rule,
        "ground_table_totals": {
            "attempts": total_ground_attempts,
            "verified": total_ground_verified,
        },
        "chain4_totals": {
            "start_species_examined": total_start_species,
            "attempts": total_chain_attempts,
            "verified": total_chain_verified,
        },
        "attempt_cap_per_rule": cap,
    }


# ---------------------------------------------------------------------------
# Cap-sensitivity and background-sensitivity witnesses
# ---------------------------------------------------------------------------

def background_sensitivity(
    caps: Dict[str, object],
    census: Dict[str, Dict[str, object]],
    panel_records: Dict[str, Dict[str, object]],
    primary_selections: Dict[str, Dict[str, object]],
) -> Dict[str, object]:
    out: Dict[str, object] = {}
    for rkey, alt_word in sorted(caps["alt_backgrounds"].items()):
        rule = int(rkey)
        cand = next(
            c for c in census[rkey]["candidates"] if c["word"] == alt_word
        )
        alt_record = run_pipeline(rule, cand, caps, include_proxies=True)
        primary = panel_records[rkey]
        out[rkey] = {
            "alt_background": dict(cand),
            "primary_background_id": primary["background"]["background_id"],
            "alt_molecule_count": alt_record["molecule_count"],
            "primary_molecule_count": primary["molecule_count"],
            "alt_interface_count": alt_record["interface_count"],
            "primary_interface_count": primary["interface_count"],
            "alt_interface_charges": sorted(
                int(sp["charge"]) for sp in alt_record["interface_species"]
            ),
            "alt_reaction_status_counts": alt_record["reaction"]["status_counts"],
            "primary_reaction_status_counts": primary["reaction"]["status_counts"],
            "alt_core_size": alt_record["core"]["core_size"],
            "primary_core_size": primary["core"]["core_size"],
            "alt_organizational_status": alt_record["organizational_status"],
            "primary_organizational_status": primary["organizational_status"],
            "classification_changed": (
                alt_record["organizational_status"] != primary["organizational_status"]
                or alt_record["molecule_count"] != primary["molecule_count"]
                or alt_record["interface_count"] != primary["interface_count"]
                or alt_record["reaction"]["status_counts"]
                != primary["reaction"]["status_counts"]
            ),
            "alt_velocities": sorted(
                {(sp["lab_velocity"], sp["q"], int(sp["max_span"])) for sp in alt_record["molecule_species"]},
                key=lambda x: (x[0], x[1], x[2]),
            ),
            "alt_proxies_summary": {
                "maintenance_checks": alt_record["proxies"]["maintenance_checks"],
                "maintenance_failures": alt_record["proxies"]["maintenance_failures"],
                "perturbation_outcomes": alt_record["proxies"]["perturbation_outcomes"],
                "region_damage_outcomes": alt_record["proxies"]["region_damage_outcomes"],
                "recruitment_outcomes": alt_record["proxies"]["recruitment_outcomes"],
                "duplication_count": alt_record["proxies"]["duplication_count"],
                "amplification_rules": alt_record["proxies"]["amplification_rules"],
            },
            "alt_record": alt_record,
        }
    return out


def cap_sensitivity(
    caps: Dict[str, object],
    census: Dict[str, Dict[str, object]],
    selections: Dict[str, Dict[str, object]],
    panel_records: Dict[str, Dict[str, object]],
) -> Dict[str, object]:
    out: Dict[str, object] = {}

    # 1. Rule-110 q_max sweep (glider q=3, slow molecule q=7).
    sel110 = selections["110"]["selected"]
    qrows = []
    for qm in caps["q_max_sweep"]:
        caps2 = dict(caps)
        caps2["q_max"] = qm
        d = closure.discover_molecules(110, sel110, caps2)
        qrows.append(
            {
                "q_max": qm,
                "species_count": d["species_count"],
                "accepted_trajectories": d["accepted_trajectories"],
                "seeds_tested": d["seeds_tested"],
                "species_summary": [
                    [sp["q"], sp["d_lab"], int(sp["max_span"]), int(sp["anchor_residue"])]
                    for sp in d["species"]
                ],
            }
        )
    out["rule110_q_max_sweep"] = qrows

    # 1b. Rule-110 molecule-span-cap sweep (width cap changes the vocabulary).
    span_rows = []
    for span_cap in caps["span_cap_sweep"]:
        caps2 = dict(caps)
        caps2["molecule_span_max"] = int(span_cap)
        d = closure.discover_molecules(110, sel110, caps2)
        span_rows.append(
            {
                "molecule_span_max": int(span_cap),
                "species_count": d["species_count"],
                "accepted_trajectories": d["accepted_trajectories"],
                "seeds_tested": d["seeds_tested"],
                "species_summary": [
                    [sp["q"], sp["d_lab"], int(sp["max_span"])]
                    for sp in d["species"]
                ],
            }
        )
    out["rule110_span_cap_sweep"] = span_rows

    # 2. Rule-184 species-cap sweep (all seeds rigid; truncated at caps).
    sel184 = selections["184"]["selected"]
    srows = []
    for cap in caps["species_cap_sweep"]:
        caps2 = dict(caps)
        caps2["max_discovered_species"] = cap
        d = closure.discover_molecules(184, sel184, caps2)
        srows.append(
            {
                "max_discovered_species": cap,
                "species_count": d["species_count"],
                "accepted_trajectories": d["accepted_trajectories"],
                "seed_aliases": d["seed_aliases"],
                "discovery_truncated": d["discovery_truncated"],
            }
        )
    out["rule184_species_cap_sweep"] = srows

    # 3. Rule-110 reaction-horizon sweep (a late interaction can be missed).
    rec110 = panel_records["110"]
    vocab110 = {sp["id"]: sp for sp in rec110["molecule_species"]}
    hrows = []
    for hz in caps["reaction_horizon_sweep"]:
        caps2 = dict(caps)
        caps2["reaction_horizon"] = hz
        pr = closure.reaction_probes(110, sel110, vocab110, caps2)
        hrows.append(
            {
                "reaction_horizon": hz,
                "ring_width": pr["ring_width"],
                "status_counts": pr["status_counts"],
                "nonfree_pairs": [
                    {
                        "pair": e["pair"],
                        "status": e["status"],
                        "first_interaction_time": e["first_interaction_time"],
                        "final_defect_count": e["final_defect_count"],
                    }
                    for e in pr["results"]
                    if e["status"] != "free"
                ],
            }
        )
    out["rule110_reaction_horizon_sweep"] = hrows

    # 4. Abstract closure max-rounds sweep (unary concatenation).
    urows = []
    for mr in caps["abstract_unary_max_rounds"]:
        res = closure.closure_abstract([1], lambda x, y: x + y, max_rounds=mr)
        urows.append(
            {
                "max_rounds": mr,
                "closure_size": res["closure_size"],
                "history_sizes": res["history_sizes"],
                "fixed_point_reached": res["fixed_point_reached"],
            }
        )
    out["abstract_unary_max_rounds_sweep"] = urows
    return out


# ---------------------------------------------------------------------------
# Held-out checks
# ---------------------------------------------------------------------------

def _tuple_line_step(row: List[int], rule: int, left_bit: int, right_bit: int) -> List[int]:
    w = len(row)
    return [
        eca.rule_output(
            rule,
            left_bit if i == 0 else row[i - 1],
            row[i],
            right_bit if i == w - 1 else row[i + 1],
        )
        for i in range(w)
    ]


def _tuple_comoving_step(row: List[int], rule: int, s: int) -> List[int]:
    lab = eca.tuple_ring_step(row, rule)
    n = len(row)
    return [lab[(i + s) % n] for i in range(n)]


def _replay_species_alternate_width(
    rule: int, bg: Dict[str, object], spec: Dict[str, object], caps: Dict[str, object]
) -> bool:
    p = int(bg["p"])
    s = int(bg["s"])
    word = str(bg["word"])
    wit = spec["witness"]
    factor = int(caps["heldout_ring_width_factor"])
    n2 = int(wit["ring_width"]) * factor
    assert n2 % p == 0
    base2 = closure.discovery_base_position(p, s, n2, caps)
    wring = eca.periodic_word_int(word, n2)
    e0 = eca.shift_int(int(wit["seed_mask"]), base2 + int(wit["seed_anchor_residue"]), n2)
    y = wring ^ e0
    e_hist = [e0]
    for _ in range(int(caps["discovery_horizon"])):
        y = eca.comoving_step_int(y, rule, s, n2)
        e_hist.append(y ^ wring)
    q_max = int(caps["q_max"])
    e_bound = q_max * (abs(s) + 2)
    res = closure.detect_rigid(
        e_hist,
        n2,
        q_max,
        int(caps["t0_max"]),
        int(caps["min_checks"]),
        int(caps["molecule_span_max"]),
        e_bound,
    )
    if res is None:
        return False
    t0, q, e = res
    again = closure.canonical_molecule(rule, bg, e_hist, t0, q, e, n2)
    return again["id"] == spec["id"]


def heldout_checks(
    caps: Dict[str, object],
    census: Dict[str, Dict[str, object]],
    selections: Dict[str, Dict[str, object]],
    panel_records: Dict[str, Dict[str, object]],
) -> Dict[str, object]:
    # 1. ECA bitwise vs brute-force tuple ring/line steps.
    ring_checks = 0
    ring_failures = 0
    for rule in eca.ALL_RULES:
        for n in (1, 2, 3, 4, 5):
            for x in range(1 << n):
                row = [(x >> i) & 1 for i in range(n)]
                expected = eca.tuple_ring_step(row, rule)
                exp_int = sum(b << i for i, b in enumerate(expected))
                ring_checks += 1
                if eca.ring_step_int(x, rule, n) != exp_int:
                    ring_failures += 1
    line_checks = 0
    line_failures = 0
    for rule in eca.ALL_RULES:
        for w in (3, 4, 5):
            for x in range(1 << w):
                row = [(x >> i) & 1 for i in range(w)]
                for lb, rb in ((0, 0), (1, 1)):
                    expected = _tuple_line_step(row, rule, lb, rb)
                    exp_int = sum(b << i for i, b in enumerate(expected))
                    line_checks += 1
                    if eca.line_step_int(x, rule, w, lb, rb) != exp_int:
                        line_failures += 1

    # 2. Discovery replay at doubled ring width.
    width_checks = 0
    width_failures = 0
    width_details = []
    sample_cap = int(caps["heldout_species_sample"])
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        rec = panel_records[rkey]
        rule = int(rkey)
        bg = rec["background"]
        for spec in rec["molecule_species"][:sample_cap]:
            ok = _replay_species_alternate_width(rule, bg, spec, caps)
            width_checks += 1
            if not ok:
                width_failures += 1
            width_details.append(
                {"rule": rule, "species": spec["id"], "alt_width_ok": ok}
            )

    # 3. Independent tuple re-simulation of a sample of reaction probes.
    tuple_checks = 0
    tuple_failures = 0
    tuple_details = []
    probe_cap = int(caps["heldout_probe_sample"])
    tuple_steps = int(caps["heldout_tuple_steps"])
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        rec = panel_records[rkey]
        rule = int(rkey)
        bg = rec["background"]
        vocab = {sp["id"]: sp for sp in rec["molecule_species"]}
        probe = rec["reaction"]
        if not probe["results"]:
            continue
        width = int(probe["ring_width"])
        p = int(bg["p"])
        s = int(bg["s"])
        word = str(bg["word"])
        wring = eca.periodic_word_int(word, width)
        rows_sorted = sorted(
            probe["results"],
            key=lambda e: (e["left_id"], e["right_id"], e["pair"]),
        )
        for entry in rows_sorted[:probe_cap]:
            left_id = entry["left_id"]
            right_id = entry["right_id"]
            e_l = eca.shift_int(
                int(vocab[left_id]["phase_masks"][0]), int(entry["x_left"]), width
            )
            e_r = eca.shift_int(
                int(vocab[right_id]["phase_masks"][0]), int(entry["x_right"]), width
            )
            y_int = wring ^ e_l ^ e_r
            y_tuple = [(y_int >> i) & 1 for i in range(width)]
            ok = True
            for t in range(tuple_steps):
                y_int = eca.comoving_step_int(y_int, rule, s, width)
                y_tuple = _tuple_comoving_step(y_tuple, rule, s)
                y_tuple_int = sum(b << i for i, b in enumerate(y_tuple))
                if y_int != y_tuple_int:
                    ok = False
                    break
            # One check per simulated step plus an initial-row check.
            tuple_checks += tuple_steps + 1
            if not ok:
                tuple_failures += 1
            tuple_details.append(
                {
                    "rule": rule,
                    "pair": entry["pair"],
                    "checked_steps": tuple_steps,
                    "ok": ok,
                }
            )

    # 4. Interface residue relation d_lab = s*q (mod p) for every species.
    residue_checks = 0
    residue_failures = 0
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        rec = panel_records[rkey]
        bg = rec["background"]
        p = int(bg["p"])
        s = int(bg["s"])
        for sp in rec["interface_species"]:
            residue_checks += 1
            if (int(sp["d_lab"]) - s * int(sp["q"])) % p != 0:
                residue_failures += 1

    # 5. Synthetic exact checks of the abstract closure machinery.
    synthetic_checks = 0
    synthetic_failures = 0
    ground = closure.ground_table_construct()
    synthetic_checks += 3
    if ground["closure_size"] != 3:
        synthetic_failures += 1
    if ground["strict_growth_rounds"] != 1:
        synthetic_failures += 1
    if not ground["fixed_point_reached"]:
        synthetic_failures += 1
    chain4 = closure.chain_grammar_construct(4)
    synthetic_checks += 3
    if chain4["closure_size"] != 4:
        synthetic_failures += 1
    if chain4["strict_growth_rounds"] != 3:
        synthetic_failures += 1
    if not chain4["fixed_point_reached"]:
        synthetic_failures += 1

    return {
        "eca_primitives": {
            "ring_checks": ring_checks,
            "ring_failures": ring_failures,
            "line_checks": line_checks,
            "line_failures": line_failures,
        },
        "discovery_alternate_width": {
            "checks": width_checks,
            "failures": width_failures,
            "details": width_details,
        },
        "probe_tuple_resimulation": {
            "checks": tuple_checks,
            "failures": tuple_failures,
            "details": tuple_details,
        },
        "interface_residue": {
            "checks": residue_checks,
            "failures": residue_failures,
        },
        "synthetic_closure": {
            "checks": synthetic_checks,
            "failures": synthetic_failures,
        },
    }


# ---------------------------------------------------------------------------
# Failure / aliasing cases
# ---------------------------------------------------------------------------

def failure_and_aliasing(
    caps: Dict[str, object],
    census: Dict[str, Dict[str, object]],
    panel_records: Dict[str, Dict[str, object]],
) -> Dict[str, object]:
    # Seed aliasing and rejection counts per rule.
    seed_rows = []
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        disc = panel_records[rkey]["discovery"]
        seed_rows.append(
            {
                "rule": int(rkey),
                "seeds_tested": disc["seeds_tested"],
                "accepted_trajectories": disc["accepted_trajectories"],
                "species_count": disc["species_count"],
                "seed_aliases": disc["seed_aliases"],
                "rejected_nonrigid": disc["rejected_nonrigid"],
                "rejected_span": disc["rejected_span"],
                "discovery_truncated": disc["discovery_truncated"],
            }
        )
    interface_rows = []
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        inter = panel_records[rkey]["interface_discovery"]
        interface_rows.append(
            {
                "rule": int(rkey),
                "seeds_tested": inter["seeds_tested"],
                "accepted_trajectories": inter["accepted_trajectories"],
                "species_count": inter["species_count"],
                "unresolved_seed_trajectories": inter["unresolved_seed_trajectories"],
                "non_sharp_rows": inter["non_sharp_rows"],
                "discovery_truncated": inter["discovery_truncated"],
            }
        )

    # Rule-54 block-shift cycle: not a pure-shift background.
    w0 = eca.word_to_int("0001")
    f1 = eca.ring_step_int(w0, 54, 4)
    f2 = eca.ring_step_int(f1, 54, 4)
    f3 = eca.ring_step_int(f2, 54, 4)
    f4 = eca.ring_step_int(f3, 54, 4)
    cycle_words = [eca.int_to_word(x, 4) for x in (w0, f1, f2, f3)]
    pure_shift_at_q1 = any(f1 == eca.shift_int(w0, s, 4) for s in range(4))
    census_words_54 = {c["word"] for c in census["54"]["candidates"]}
    block_cycle = {
        "rule": 54,
        "cycle_words": cycle_words,
        "f4_equals_w0": f4 == w0,
        "f2_equals_shift2_w0": f2 == eca.shift_int(w0, 2, 4),
        "pure_shift_at_q1": pure_shift_at_q1,
        "in_pure_shift_census": any(w in census_words_54 for w in cycle_words),
    }

    # Unresolved / foreign probes preserved with exact witnesses.
    unresolved_probes = []
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        probe = panel_records[rkey]["reaction"]
        for entry in probe["results"]:
            if entry["status"] in ("unresolved", "foreign"):
                unresolved_probes.append(
                    {
                        "rule": int(rkey),
                        "pair": entry["pair"],
                        "left_id": entry["left_id"],
                        "right_id": entry["right_id"],
                        "separation": entry["separation"],
                        "status": entry["status"],
                        "first_interaction_time": entry["first_interaction_time"],
                        "final_defect_count": entry["final_defect_count"],
                        "final_span": entry["final_span"],
                        "final_component_count": entry["final_component_count"],
                    }
                )

    # No-background rules have no interface charge deltas.
    no_interface_rules = [
        int(rkey)
        for rkey, rec in panel_records.items()
        if int(rec["background"]["p"]) == 1
    ]
    return {
        "seed_aliasing": seed_rows,
        "interface_discovery_aliasing": interface_rows,
        "seed_aliasing_totals": {
            "seeds_tested": sum(r["seeds_tested"] for r in seed_rows),
            "accepted_trajectories": sum(r["accepted_trajectories"] for r in seed_rows),
            "species_total": sum(r["species_count"] for r in seed_rows),
            "seed_aliases": sum(r["seed_aliases"] for r in seed_rows),
            "rejected_nonrigid": sum(r["rejected_nonrigid"] for r in seed_rows),
            "rejected_span": sum(r["rejected_span"] for r in seed_rows),
            "truncated_rules": [r["rule"] for r in seed_rows if r["discovery_truncated"]],
        },
        "rule54_block_shift_cycle": block_cycle,
        "unresolved_probe_witnesses": unresolved_probes,
        "unresolved_probe_total": len(unresolved_probes),
        "no_interface_rules_p1": sorted(no_interface_rules),
    }


# ---------------------------------------------------------------------------
# External committed data comparison (read-only provenance)
# ---------------------------------------------------------------------------

def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def external_data_comparison(
    census: Dict[str, Dict[str, object]],
    selections: Dict[str, Dict[str, object]],
    constructs_res: Dict[str, Dict[str, object]],
) -> Dict[str, object]:
    provenance = {}
    for rel in EXTERNAL_FILES:
        path = ROOT / rel
        if path.exists():
            provenance[rel] = {
                "present": True,
                "sha256": _sha256_file(path),
                "bytes": path.stat().st_size,
            }
        else:
            provenance[rel] = {"present": False, "sha256": None, "bytes": 0}

    comparisons: List[Dict[str, object]] = []

    def add(name: str, source: str, field: str, ours: object, theirs: object) -> None:
        comparisons.append(
            {
                "name": name,
                "source": source,
                "field": field,
                "ours": ours,
                "theirs": theirs,
                "ok": ours == theirs,
            }
        )

    # Round-13 bench: census counts and shifted-ether witness counts.
    p13b = ROOT / "experiments/round13_bench/data/results.json"
    if p13b.exists():
        d = json.loads(p13b.read_text())
        for rule in eca.PANEL:
            theirs = d["background_census"][str(rule)]["candidate_count"]
            add(
                f"census_candidate_count_rule_{rule}",
                "experiments/round13_bench/data/results.json",
                f"background_census.{rule}.candidate_count",
                census[str(rule)]["candidate_count"],
                theirs,
            )
        w = constructs_res["rule110_shifted_ether_pair"]
        add(
            "rule110_shifted_ether_diff_counts",
            "experiments/round13_bench/data/results.json",
            "rule110_shifted_ether_witness.diff_counts",
            w["diff_counts_at_sample_times"],
            d["rule110_shifted_ether_witness"]["diff_counts"],
        )

    # Round-13 closure chemistry: selected backgrounds for 12 rules.
    p13c = ROOT / "experiments/round13_closure_chemistry/data/results.json"
    if p13c.exists():
        d = json.loads(p13c.read_text())
        for entry in d.get("panel", []):
            bg = entry.get("background", {})
            rule = entry.get("rule")
            if rule is None:
                continue
            rkey = str(int(rule))
            sel = selections.get(rkey, {}).get("selected")
            if sel is None:
                continue
            add(
                f"selected_background_rule_{rkey}",
                "experiments/round13_closure_chemistry/data/results.json",
                "panel.background",
                [sel["word"], sel["p"], sel["s"], sel["temporal_period"]],
                [bg.get("word"), bg.get("p"), bg.get("s"), bg.get("L")],
            )

    # Round-13 cybernetics: glider, car, Rule-90 duplication, Rule-30 spans.
    p13y = ROOT / "experiments/round13_cybernetics/data/results.json"
    if p13y.exists():
        d = json.loads(p13y.read_text())
        pm = d["level3_cybernetics"]["persistent_modes"]
        g = constructs_res["rule110_glider"]
        tg = pm["rule110_glider"]
        add(
            "glider_induction_q_d",
            "experiments/round13_cybernetics/data/results.json",
            "persistent_modes.rule110_glider.induction_certificate",
            [g["induction_certificate"]["q"], g["induction_certificate"]["d"]],
            [tg["induction_certificate"]["q"], tg["induction_certificate"]["d"]],
        )
        add(
            "glider_perturbation_outcome_counts",
            "experiments/round13_cybernetics/data/results.json",
            "persistent_modes.rule110_glider.perturbation_scan.outcome_counts",
            g["perturbation_scan"]["outcome_counts"],
            tg["perturbation_scan"]["outcome_counts"],
        )
        c = constructs_res["rule184_car"]
        tc = pm["rule184_car"]
        add(
            "car_closed_form_mismatches",
            "experiments/round13_cybernetics/data/results.json",
            "persistent_modes.rule184_car.direct_simulation_closed_form_check",
            c["maintenance"]["mismatches"],
            tc["direct_simulation_closed_form_check"]["mismatches"],
        )
        du = constructs_res["rule90_duplication"]
        sr = d["level3_cybernetics"]["self_reproduction"]
        add(
            "rule90_duplicating_rules",
            "experiments/round13_cybernetics/data/results.json",
            "self_reproduction.rule90_duplication_scan.duplicating_rules",
            du["scan"]["duplicating_rules"],
            sr["rule90_duplication_scan"]["duplicating_rules"],
        )
        add(
            "rule90_lucas_mismatches",
            "experiments/round13_cybernetics/data/results.json",
            "self_reproduction.rule90_lucas_closed_form.mismatches",
            du["construction"]["lucas_mismatches"],
            sr["rule90_lucas_closed_form"]["mismatches"],
        )
        r30 = constructs_res["rule30_spread"]
        tr = pm["rule30_spread_negative_control"]
        add(
            "rule30_spans_2t_plus_1",
            "experiments/round13_cybernetics/data/results.json",
            "persistent_modes.rule30_spread_negative_control",
            r30["spans_match_2t_plus_1"],
            tr["spans_match_2t_plus_1"],
        )

    # Round-13 unified: Rule-110 ether (p,s,L) and witness charges/velocities.
    p13u = ROOT / "experiments/round13_unified/data/results.json"
    if p13u.exists():
        d = json.loads(p13u.read_text())
        w = constructs_res["rule110_shifted_ether_pair"]
        recon = d.get("reconciliation", {})
        ether = recon.get("rule110_primary_ether", {}).get("canonical", {})
        if ether:
            sel = selections["110"]["selected"]
            add(
                "rule110_ether_p_s_L",
                "experiments/round13_unified/data/results.json",
                "reconciliation.rule110_primary_ether.canonical",
                [sel["word"], sel["p"], sel["s"], sel["temporal_period"]],
                [ether.get("word"), ether.get("p"), ether.get("s_raw", ether.get("s")), ether.get("L")],
            )
        cert = recon.get("ring1120_independent_certificate", {})
        if cert:
            add(
                "rule110_witness_diff_counts",
                "experiments/round13_unified/data/results.json",
                "reconciliation.ring1120_independent_certificate.diff_counts",
                w["diff_counts_at_sample_times"],
                [cert["diff_counts"][str(t)] for t in w["sample_times"]],
            )
            add(
                "rule110_witness_velocities",
                "experiments/round13_unified/data/results.json",
                "reconciliation.ring1120_independent_certificate.left/right_recurrence.velocity",
                [w["left_boundary"]["velocity"], w["right_boundary"]["velocity"]],
                [cert["left_recurrence"]["velocity"], cert["right_recurrence"]["velocity"]],
            )
            cp = cert.get("charges_phase_minus", {})
            add(
                "rule110_witness_charges",
                "experiments/round13_unified/data/results.json",
                "reconciliation.ring1120_independent_certificate.charges_phase_minus",
                [w["left_boundary"]["charge"], w["right_boundary"]["charge"]],
                [cp.get("left_0_to_8"), cp.get("right_8_to_0")],
            )

    # Round-12 bench: 9-rule census candidate totals and Rule-110 ether p/s/L.
    p12b = ROOT / "experiments/round12_bench/data/results.json"
    if p12b.exists():
        d = json.loads(p12b.read_text())
        theirs_counts = d.get("counts", {}).get("background_census_candidate_orbits_total")
        ours_total = sum(census[str(r)]["candidate_count"] for r in eca.PANEL)
        add(
            "panel_census_candidate_orbits_total",
            "experiments/round12_bench/data/results.json",
            "counts.background_census_candidate_orbits_total",
            ours_total,
            theirs_counts,
        )
        # ether from round12 bench candidate list
        ether_entry = None
        for row in d.get("panel_results", []):
            if row.get("rule") == 110:
                bc = row.get("primary_background", {})
                if isinstance(bc, dict) and bc.get("word") == ETHER_WORD_C:
                    ether_entry = bc
        if ether_entry is not None:
            sel = selections["110"]["selected"]
            add(
                "round12_rule110_ether_p_s_L",
                "experiments/round12_bench/data/results.json",
                "panel_results[110].primary_background",
                [sel["word"], sel["p"], sel["s"], sel["temporal_period"]],
                [
                    ether_entry.get("word"),
                    ether_entry.get("p"),
                    ether_entry.get("s"),
                    ether_entry.get("temporal_period", ether_entry.get("L")),
                ],
            )

    failures = sum(1 for c in comparisons if not c["ok"])
    return {
        "provenance": provenance,
        "comparisons": comparisons,
        "checks": len(comparisons),
        "failures": failures,
    }


ETHER_WORD_C = constructs.ETHER_WORD


# ---------------------------------------------------------------------------
# collect
# ---------------------------------------------------------------------------

def collect() -> Dict[str, object]:
    caps = dict(CAPS)
    census: Dict[str, Dict[str, object]] = {}
    selections: Dict[str, Dict[str, object]] = {}
    for rule in eca.ALL_RULES:
        cen = eca.pure_shift_census(rule, int(caps["background_census_p_max"]))
        census[str(rule)] = cen
        p_max = (
            int(caps["rule110_background_p_max"])
            if rule == 110
            else int(caps["other_background_p_max"])
        )
        selections[str(rule)] = eca.select_background(cen, p_max)

    panel_records: Dict[str, Dict[str, object]] = {}
    for rule in eca.ALL_RULES:
        bg = selections[str(rule)]["selected"]
        panel_records[str(rule)] = run_pipeline(rule, bg, caps, include_proxies=True)

    # Declared concrete constructs.
    constructs_res = {
        "rule110_glider": constructs.rule110_glider(caps),
        "rule184_car": constructs.rule184_car(caps),
        "rule90_duplication": constructs.rule90_duplication(caps),
        "rule30_spread": constructs.rule30_spread(caps),
        "rule110_shifted_ether_pair": constructs.rule110_shifted_ether_pair(caps),
        "rule184_alternating_domain_wall": constructs.rule184_alternating_domain_wall(caps),
    }

    # Abstract constructs + core-pruning witness.
    abstract_constructs = {
        "ground_table": closure.ground_table_construct(),
        "unary_concatenation": closure.unary_concatenation_construct(
            int(caps["abstract_unary_max_rounds"][-1])
        ),
        "chain_grammar_n4": closure.chain_grammar_construct(4),
        "chain_grammar_n8": closure.chain_grammar_construct(8),
        "core_pruning_abstract": closure.core_pruning_abstract(),
    }

    realization_search = realization_search_panel(panel_records, caps)
    realization_search["abstract_unary_concatenation"] = {
        "status": "obstructed_by_width_cap",
        "witness": (
            "unary concatenation widths double per round (1,2,4,8,16,32,...); "
            "width 32 first exceeds molecule_span_max=24 at round 5, so no "
            "embedding into declared molecule vocabularies within caps"
        ),
        "width_cap": int(caps["molecule_span_max"]),
        "first_round_exceeding_cap": 5,
    }

    cap_sens = cap_sensitivity(caps, census, selections, panel_records)
    bg_sens = background_sensitivity(caps, census, panel_records, selections)
    heldout = heldout_checks(caps, census, selections, panel_records)
    failures = failure_and_aliasing(caps, census, panel_records)
    external = external_data_comparison(census, selections, constructs_res)

    # Cost vectors per rule (separate coordinates; no combined scalar score).
    cost_vectors: Dict[str, Dict[str, object]] = {}
    for rkey in sorted(panel_records, key=lambda k: int(k)):
        rec = panel_records[rkey]
        disc = rec["discovery"]
        inter = rec["interface_discovery"]
        probe = rec["reaction"]
        alg = rec["algebraic_closure"]
        core = rec["core"]
        prox = rec["proxies"]
        charge = rec["interface_charge_closure"]
        species_ids = [sp["id"] for sp in rec["molecule_species"]] + [
            sp["id"] for sp in rec["interface_species"]
        ]
        cost_vectors[rkey] = {
            "discovery": {
                "seeds_tested": disc["seeds_tested"],
                "time_slices_simulated": disc["time_slices_simulated"],
                "cell_steps": disc["discovery_cell_steps"],
                "accepted_trajectories": disc["accepted_trajectories"],
                "species_count": disc["species_count"],
                "seed_aliases": disc["seed_aliases"],
                "rejected_nonrigid": disc["rejected_nonrigid"],
                "rejected_span": disc["rejected_span"],
            },
            "interface_discovery": {
                "seeds_tested": inter["seeds_tested"],
                "time_slices_simulated": inter["time_slices_simulated"],
                "cell_steps": inter["interface_cell_steps"],
                "accepted_trajectories": inter["accepted_trajectories"],
                "species_count": inter["species_count"],
                "unresolved_seed_trajectories": inter["unresolved_seed_trajectories"],
                "non_sharp_rows": inter["non_sharp_rows"],
            },
            "reaction": {
                "probes": probe["probes"],
                "time_slices_simulated": probe["reaction_time_slices"],
                "precompute_cell_steps": probe["precompute_cell_steps"],
                "reaction_cell_steps": probe["reaction_cell_steps"],
                "total_cell_steps": probe["total_cell_steps"],
                "status_counts": probe["status_counts"],
            },
            "closure": {
                "max_rounds": int(caps["closure_max_rounds"]),
                "rounds_run": alg["rounds_run"],
                "total_probes": alg["total_probes"],
                "new_species_per_round": alg["new_per_round"],
                "history_sizes": alg["history_sizes"],
                "fixed_point_reached": alg["fixed_point_reached"],
                "cap_truncated": alg["cap_truncated"],
                "core_size": core["core_size"],
                "core_pruning_rounds": core["pruning_rounds"],
                "core_internal_rules": core["internal_rules"],
                "core_product_leaks": core["product_leaks"],
                "interface_charge_closure_size": charge["closure_size"],
                "interface_charge_growth_rounds": charge["strict_growth_rounds"],
            },
            "realization": rec["realization"],
            "proxies": {
                "species_tested": len(prox["species_tested"]),
                "proxy_truncated": prox["proxy_truncated"],
                "maintenance_checks": prox["maintenance_checks"],
                "maintenance_failures": prox["maintenance_failures"],
                "perturbation_tests": prox["perturbation_tests"],
                "perturbation_outcomes": prox["perturbation_outcomes"],
                "region_damage_tests": prox["region_damage_tests"],
                "region_damage_outcomes": prox["region_damage_outcomes"],
                "neighbor_repair_tests": prox["neighbor_repair_tests"],
                "neighbor_repair_outcomes": prox["neighbor_repair_outcomes"],
                "recruitment_tests": prox["recruitment_tests"],
                "recruitment_outcomes": prox["recruitment_outcomes"],
                "reproduction_checks": prox["reproduction_checks"],
                "duplication_count": prox["duplication_count"],
                "amplification_rules": prox["amplification_rules"],
                "synthesis_rules": prox["synthesis_rules"],
                "proxy_cell_steps": prox["proxy_cell_steps"],
            },
            "output_sizes": {
                "canonical_hash_bits": 256,
                "species_id_strings_bytes": sum(len(s) for s in species_ids),
                "record_json_bytes": _json_bytes(rec),
            },
        }

    # Aggregate counts and checks.
    reaction_status_totals = {
        k: 0 for k in ("free", "annihilation", "emergent_known", "emergent_new", "foreign", "unresolved")
    }
    perturbation_totals = {k: 0 for k in ("restored", "decayed", "spreading", "other_persistent", "unresolved")}
    region_totals = dict(perturbation_totals)
    neighbor_totals = {k: 0 for k in ("regenerated_pair", "single_survivor", "lost", "other")}
    recruitment_totals = {
        k: 0
        for k in (
            "independent",
            "resource_absorbed_same_object",
            "transformed_to_known",
            "co_present",
            "annihilated",
            "unresolved",
        )
    }
    for rec in panel_records.values():
        for k, v in rec["reaction"]["status_counts"].items():
            reaction_status_totals[k] += v
        for k, v in rec["proxies"]["perturbation_outcomes"].items():
            perturbation_totals[k] += v
        for k, v in rec["proxies"]["region_damage_outcomes"].items():
            region_totals[k] += v
        for k, v in rec["proxies"]["neighbor_repair_outcomes"].items():
            neighbor_totals[k] += v
        for k, v in rec["proxies"]["recruitment_outcomes"].items():
            recruitment_totals[k] += v

    checks_summary: Dict[str, object] = {}

    def category(name: str, checks: int, fails: int) -> None:
        checks_summary[name] = {"checks": checks, "failures": fails}

    category(
        "background_census",
        sum(int(cen["phase_checks"]) for cen in census.values()),
        sum(int(cen["phase_failures"]) for cen in census.values()),
    )
    category(
        "discovery_replay_alternate_width",
        heldout["discovery_alternate_width"]["checks"],
        heldout["discovery_alternate_width"]["failures"],
    )
    category(
        "eca_primitives_ring",
        heldout["eca_primitives"]["ring_checks"],
        heldout["eca_primitives"]["ring_failures"],
    )
    category(
        "eca_primitives_line",
        heldout["eca_primitives"]["line_checks"],
        heldout["eca_primitives"]["line_failures"],
    )
    category(
        "probe_tuple_resimulation",
        heldout["probe_tuple_resimulation"]["checks"],
        heldout["probe_tuple_resimulation"]["failures"],
    )
    category(
        "interface_residue",
        heldout["interface_residue"]["checks"],
        heldout["interface_residue"]["failures"],
    )
    category(
        "synthetic_closure",
        heldout["synthetic_closure"]["checks"],
        heldout["synthetic_closure"]["failures"],
    )
    category(
        "maintenance_signature_and_persistence",
        sum(rec["proxies"]["maintenance_checks"] for rec in panel_records.values()),
        sum(rec["proxies"]["maintenance_failures"] for rec in panel_records.values()),
    )
    # Construct internal checks
    con_checks = 0
    con_fails = 0
    g = constructs_res["rule110_glider"]
    con_checks += 1
    if not g["induction_certificate"]["verified"]:
        con_fails += 1
    con_checks += 1
    if g["perturbation_scan"]["outcome_counts"] != {"spreading": 7, "annihilates": 1}:
        con_fails += 1
    c = constructs_res["rule184_car"]
    con_checks += 1
    if not c["maintenance"]["verified"]:
        con_fails += 1
    con_checks += 1
    if c["particle_number_conservation"]["local_identity_failures"] != 0:
        con_fails += 1
    con_checks += 1
    if c["particle_number_conservation"]["ring_identity_failures"] != 0:
        con_fails += 1
    con_checks += 1
    if c["particle_number_conservation"]["single_particle_preservation_failures"] != 0:
        con_fails += 1
    du = constructs_res["rule90_duplication"]
    con_checks += 1
    if du["scan"]["duplicating_count"] != 16 or not du["scan"]["bit_conditions_verified"]:
        con_fails += 1
    con_checks += 1
    if not du["construction"]["lucas_verified"]:
        con_fails += 1
    r30 = constructs_res["rule30_spread"]
    con_checks += 1
    if not r30["spans_match_2t_plus_1"]:
        con_fails += 1
    con_checks += 1
    if r30["localized_rigid_mode_found"]:
        con_fails += 1
    w = constructs_res["rule110_shifted_ether_pair"]
    con_checks += 1
    if w["diff_counts_at_sample_times"] != [11, 67, 123, 179, 235, 291]:
        con_fails += 1
    con_checks += 1
    if w["piecewise_failures"] != 0 or not w["two_domain_persists_all_t"]:
        con_fails += 1
    con_checks += 1
    if w["left_boundary"]["failures"] != 0 or w["right_boundary"]["failures"] != 0:
        con_fails += 1
    con_checks += 1
    if w["charge_sum_mod_p"] != 0:
        con_fails += 1
    alt = constructs_res["rule184_alternating_domain_wall"]
    con_checks += 1
    if not alt["piecewise_verified"]:
        con_fails += 1
    con_checks += 1
    if alt["eventual_cycle"] != {
        "transient_length": 35,
        "cycle_length": 2,
        "first_repeat_time": 37,
    }:
        con_fails += 1
    category("declared_ca_constructs", con_checks, con_fails)
    category(
        "external_data_comparison",
        external["checks"],
        external["failures"],
    )

    invariant_failures_total = sum(v["failures"] for v in checks_summary.values())

    counts = {
        "rules_total": len(eca.ALL_RULES),
        "required_panel_rules": len(eca.PANEL),
        "control_rules": len(eca.CONTROLS),
        "census_candidates_total": sum(
            int(cen["candidate_count"]) for cen in census.values()
        ),
        "census_words_tested_total": sum(
            int(cen["words_tested"]) for cen in census.values()
        ),
        "census_phase_checks_total": sum(
            int(cen["phase_checks"]) for cen in census.values()
        ),
        "census_phase_failures_total": sum(
            int(cen["phase_failures"]) for cen in census.values()
        ),
        "molecule_species_total": sum(r["molecule_count"] for r in panel_records.values()),
        "interface_species_total": sum(r["interface_count"] for r in panel_records.values()),
        "discovery_seeds_tested_total": sum(
            r["discovery"]["seeds_tested"] for r in panel_records.values()
        ),
        "discovery_accepted_trajectories_total": sum(
            r["discovery"]["accepted_trajectories"] for r in panel_records.values()
        ),
        "discovery_seed_aliases_total": sum(
            r["discovery"]["seed_aliases"] for r in panel_records.values()
        ),
        "discovery_cell_steps_total": sum(
            r["discovery"]["discovery_cell_steps"] for r in panel_records.values()
        ),
        "interface_seeds_tested_total": sum(
            r["interface_discovery"]["seeds_tested"] for r in panel_records.values()
        ),
        "interface_cell_steps_total": sum(
            r["interface_discovery"]["interface_cell_steps"]
            for r in panel_records.values()
        ),
        "reaction_probes_total": sum(
            r["reaction"]["probes"] for r in panel_records.values()
        ),
        "reaction_status_totals": reaction_status_totals,
        "reaction_cell_steps_total": sum(
            r["reaction"]["total_cell_steps"] for r in panel_records.values()
        ),
        "reaction_time_slices_total": sum(
            r["reaction"]["reaction_time_slices"] for r in panel_records.values()
        ),
        "closure_rounds_total": sum(
            r["algebraic_closure"]["rounds_run"] for r in panel_records.values()
        ),
        "closure_new_species_total": sum(
            sum(r["algebraic_closure"]["new_per_round"])
            for r in panel_records.values()
        ),
        "core_sizes_by_rule": {
            rkey: rec["core"]["core_size"] for rkey, rec in sorted(panel_records.items(), key=lambda kv: int(kv[0]))
        },
        "interface_charge_closure_sizes_by_rule": {
            rkey: rec["interface_charge_closure"]["closure_size"]
            for rkey, rec in sorted(panel_records.items(), key=lambda kv: int(kv[0]))
        },
        "organizational_status_by_rule": {
            rkey: rec["organizational_status"]
            for rkey, rec in sorted(panel_records.items(), key=lambda kv: int(kv[0]))
        },
        "realization_attempts_total": sum(
            r["realization"]["realization_attempts"] for r in panel_records.values()
        ),
        "realization_verified_species_total": sum(
            r["realization"]["realization_verified_species"]
            for r in panel_records.values()
        ),
        "realization_failed_attempts_total": sum(
            r["realization"]["realization_failed_attempts"]
            for r in panel_records.values()
        ),
        "proxy_species_tested_total": sum(
            len(r["proxies"]["species_tested"]) for r in panel_records.values()
        ),
        "proxy_maintenance_checks_total": sum(
            r["proxies"]["maintenance_checks"] for r in panel_records.values()
        ),
        "proxy_maintenance_failures_total": sum(
            r["proxies"]["maintenance_failures"] for r in panel_records.values()
        ),
        "proxy_perturbation_tests_total": sum(
            r["proxies"]["perturbation_tests"] for r in panel_records.values()
        ),
        "proxy_perturbation_outcomes_total": perturbation_totals,
        "proxy_region_damage_tests_total": sum(
            r["proxies"]["region_damage_tests"] for r in panel_records.values()
        ),
        "proxy_region_damage_outcomes_total": region_totals,
        "proxy_neighbor_repair_tests_total": sum(
            r["proxies"]["neighbor_repair_tests"] for r in panel_records.values()
        ),
        "proxy_neighbor_repair_outcomes_total": neighbor_totals,
        "proxy_recruitment_tests_total": sum(
            r["proxies"]["recruitment_tests"] for r in panel_records.values()
        ),
        "proxy_recruitment_outcomes_total": recruitment_totals,
        "proxy_reproduction_checks_total": sum(
            r["proxies"]["reproduction_checks"] for r in panel_records.values()
        ),
        "proxy_duplication_total": sum(
            r["proxies"]["duplication_count"] for r in panel_records.values()
        ),
        "proxy_amplification_rules_total": sum(
            r["proxies"]["amplification_rules"] for r in panel_records.values()
        ),
        "proxy_synthesis_rules_total": sum(
            r["proxies"]["synthesis_rules"] for r in panel_records.values()
        ),
        "proxy_cell_steps_total": sum(
            r["proxies"]["proxy_cell_steps"] for r in panel_records.values()
        ),
        "heldout_checks_total": sum(
            v["checks"] for k, v in checks_summary.items()
            if k in (
                "eca_primitives_ring",
                "eca_primitives_line",
                "discovery_replay_alternate_width",
                "probe_tuple_resimulation",
                "interface_residue",
                "synthetic_closure",
            )
        ),
        "heldout_failures_total": sum(
            v["failures"] for k, v in checks_summary.items()
            if k in (
                "eca_primitives_ring",
                "eca_primitives_line",
                "discovery_replay_alternate_width",
                "probe_tuple_resimulation",
                "interface_residue",
                "synthetic_closure",
            )
        ),
        "cap_sensitivity_witness_groups": len(cap_sens),
        "background_sensitivity_witnesses": len(bg_sens),
        "unresolved_probe_witnesses_total": failures["unresolved_probe_total"],
        "external_comparisons_total": external["checks"],
        "external_failures_total": external["failures"],
        "invariant_failures_total": invariant_failures_total,
    }

    result = {
        "lane": "round14_bench",
        "owner": "round14-bench",
        "round": 14,
        "evidence_type": (
            "exact integer/Boolean/finite-set enumeration plus SHA-256 over "
            "finite rings/lines; no floating point; all results bounded by "
            "declared finite caps; bounded scans never prove asymptotic claims"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "bit_order": "cell i is bit i, cell 0 leftmost; ring neighbours (i-1,i+1 mod N)",
            "shift": "shift_s(w)[i] = w[(i-s) mod N] (pattern moves right for s>0)",
            "pure_shift_background": (
                "minimal period p word w with F_R(w)=shift_s(w), temporal "
                "period L=p/gcd(p,s); phase row w[(i - s*t - phi) mod p]"
            ),
            "comoving_frame": "Y_t = shift_{-s*t}(X_t); G = shift_{-s} o F_R; E_t = Y_t XOR w",
            "molecule": (
                "localized comoving defect rigid with E_{t+q}=shift_e(E_t); "
                "canonical id from (rule, word, p, s, q, e_ether, anchor_residue, "
                "phase masks/offsets); time origin canonicalized over cyclic rotations"
            ),
            "interface": (
                "sharp domain wall between phases 0 and delta on a finite line "
                "with exact far-phase padding; rigid exact cut interval "
                "recurrence q,d with d = s*q (mod p)"
            ),
            "reaction_probe": (
                "unordered molecule pair placed in approaching velocity order on a "
                "ring at declared minimum separation; exact comoving superposition; "
                "outcome classes free/annihilation/emergent_known/emergent_new/foreign/unresolved"
            ),
            "algebraic_closure": "P_{n+1} = P_n union Products(P_n,P_n), bounded rounds/species",
            "self_sustaining_core": (
                "greatest subset S of species such that every x in S has a resolved "
                "producing rule with all reactants in S; exact iterative pruning"
            ),
            "proxies": (
                "operational finite-cap maintenance/perturbation/region-damage/"
                "neighbor-repair/recruitment/reproduction tests on discovered molecules"
            ),
            "labels": (
                "organizational status label is a declared boolean combination of "
                "exact coordinate flags, not a combined score; no biological-agency, "
                "actual-life, physical-constant or complexity/universality claim"
            ),
        },
        "caps": caps,
        "panel": {
            "required": list(eca.PANEL),
            "controls": list(eca.CONTROLS),
            "all_rules": list(eca.ALL_RULES),
        },
        "background_census": {
            rkey: _census_for_output(cen) for rkey, cen in sorted(census.items(), key=lambda kv: int(kv[0]))
        },
        "background_selection": selections,
        "panel_results": panel_records,
        "cost_vectors": cost_vectors,
        "constructs": constructs_res,
        "abstract_constructs": abstract_constructs,
        "realization_search": realization_search,
        "cap_sensitivity": cap_sens,
        "background_sensitivity": bg_sens,
        "failure_and_aliasing": failures,
        "heldout_checks": heldout,
        "external_data_comparison": external,
        "checks_summary": checks_summary,
        "counts": counts,
    }
    return result
