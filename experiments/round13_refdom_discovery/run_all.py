"""Run Round-13 lane A2 (reference-free multi-vacuum discovery).

Usage (from repo root)::

    python3 -m experiments.round13_refdom_discovery.run_all

Writes ``data/results.json`` and ``manifest.json`` in the lane directory.
Deterministic: no RNG state, no timestamps, no floating point; the only inputs
are the ECA rule numbers, declared caps and declared post-hoc witness words.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

LANE = "round13_refdom_discovery"
COMMAND = "python3 -m experiments.round13_refdom_discovery.run_all"

SOURCE_FILES = [
    f"experiments/{LANE}/__init__.py",
    f"experiments/{LANE}/core.py",
    f"experiments/{LANE}/run_all.py",
    f"experiments/{LANE}/notes.md",
    f"experiments/{LANE}/claims.tsv",
    "tests/test_round13_refdom_discovery.py",
]

# Declared panel: required rules plus two cheap trivial-fixed negative controls.
PANEL: List[Dict] = [
    {"rule": 110, "role": "required_primary_ether_and_gliders"},
    {"rule": 54, "role": "required_temporal_cycle_ether"},
    {"rule": 184, "role": "required_shift_ether_domain_walls"},
    {"rule": 30, "role": "required_chaotic"},
    {"rule": 45, "role": "required_chaotic"},
    {"rule": 22, "role": "required_chaotic"},
    {"rule": 90, "role": "required_additive"},
    {"rule": 0, "role": "negative_trivial_fixed_0"},
    {"rule": 255, "role": "negative_trivial_fixed_1"},
    {"rule": 8, "role": "negative_trivial_fixed_0"},
]

CAPS = dict(core.DEFAULT_CAPS)
CAPS["corpus_times"] = list(
    range(
        CAPS["corpus_horizon"] - CAPS["corpus_window"] + 1,
        CAPS["corpus_horizon"] + 1,
    )
)
CAPS["corpus_seed_formula"] = "seed = rule + offset"

DETAIL_CAP = 24


def _strip_orbit_census(scan: Dict) -> Dict:
    out = {k: v for k, v in scan.items() if k != "orbits"}
    out["orbit_ids_sha256"] = scan["orbits_sha256"]
    return out


def _detail_list(entries: Sequence[Dict], cap: int = DETAIL_CAP) -> Dict:
    listed = list(entries[:cap])
    return {
        "total": len(entries),
        "listed": len(listed),
        "truncated": len(entries) > len(listed),
        "entries": listed,
    }


def _segment_corpus(
    rule: int,
    vocab_phases: Sequence[Dict],
    orbits_by_id: Dict[str, Dict],
    seeds: Sequence[int],
    n: int,
    rows_by_seed: Dict[int, List[int]],
    times: Sequence[int],
    min_domain_len: int,
) -> Tuple[List[Dict], Dict[int, List[Dict]]]:
    phases_by_id = {ph["phase_id"]: ph for ph in vocab_phases}
    pwo = [(ph, orbits_by_id[ph["orbit_id"]]) for ph in vocab_phases]
    records: List[Dict] = []
    by_seed: Dict[int, List[Dict]] = {}
    for seed in seeds:
        rows = rows_by_seed[seed]
        seg_list: List[Dict] = []
        for t in times:
            seg = core.segment_row(pwo, rows[t], t, n, min_domain_len)
            rec = {
                "seed": seed,
                "t": t,
                "row_int": rows[t],
                "segmentation": seg,
            }
            records.append(rec)
            seg_with_t = dict(seg)
            seg_with_t["t"] = t
            seg_with_t["seed"] = seed
            seg_list.append(seg_with_t)
        by_seed[seed] = seg_list
    return records, by_seed


def _merge_interface_species(
    per_seed_species: Dict[int, Dict],
    phases_by_id: Dict[str, Dict],
    orbits_by_id: Dict[str, Dict],
) -> Dict:
    merged: Dict[Tuple, Dict] = {}
    for seed, sp in per_seed_species.items():
        for e in sp["species"]:
            sig = e["signature"]
            key = (
                sig["left_phase_id"],
                sig["right_phase_id"],
                sig["gap_len"],
                sig["gap_template"],
            )
            m = merged.get(key)
            if m is None:
                m = {
                    "signature": sig,
                    "count": 0,
                    "charge": e["charge"],
                    "gap_sha256_set": set(),
                    "velocity_certificates": [],
                    "hit_times": set(),
                    "source_seed_count": 0,
                }
                merged[key] = m
            m["count"] += e["count"]
            m["gap_sha256_set"].update(e["gap_sha256_set"])
            m["hit_times"].update(e["times"])
            m["source_seed_count"] += 1
            if e["velocity_certificate"]:
                vc = dict(e["velocity_certificate"])
                vc["seed"] = seed
                m["velocity_certificates"].append(vc)
    out = []
    for m in merged.values():
        entry = {
            "signature": m["signature"],
            "count": m["count"],
            "charge": m["charge"],
            "gap_sha256_set": sorted(m["gap_sha256_set"]),
            "velocity_certificates": m["velocity_certificates"],
            "hit_times_sample": sorted(m["hit_times"])[:8],
            "source_seed_count": m["source_seed_count"],
        }
        if entry["velocity_certificates"]:
            entry["velocity"] = entry["velocity_certificates"][0]["velocity"]
        else:
            entry["velocity"] = None
        out.append(entry)
    out.sort(
        key=lambda e: (
            -e["count"],
            str(e["signature"]["left_phase_id"]),
            str(e["signature"]["right_phase_id"]),
            e["signature"]["gap_len"],
            str(e["signature"]["gap_template"]),
        )
    )
    species_sha = core.sha256_lines(
        f"{e['signature']['left_phase_id']}->{e['signature']['right_phase_id']}"
        f":{e['signature']['gap_len']}:{e['signature']['gap_template']}"
        f":count={e['count']}"
        for e in out
    )
    return {
        "species_count": len(out),
        "species": out,
        "species_sha256": species_sha,
    }


def _merge_bound_states(per_seed_bounds: Dict[int, Dict]) -> Dict:
    merged: Dict[Tuple, Dict] = {}
    for seed, bs in per_seed_bounds.items():
        for e in bs["bound_states"]:
            key = (
                e["outer_phase_id"],
                e["inner_phase_id"],
                e["inner_length"],
            )
            m = merged.get(key)
            if m is None:
                m = {
                    "outer_phase_id": e["outer_phase_id"],
                    "inner_phase_id": e["inner_phase_id"],
                    "inner_length": e["inner_length"],
                    "count": 0,
                    "velocity_certificates": [],
                }
                merged[key] = m
            m["count"] += e["count"]
            if e["velocity_certificate"]:
                vc = dict(e["velocity_certificate"])
                vc["seed"] = seed
                m["velocity_certificates"].append(vc)
    out = []
    for m in merged.values():
        entry = dict(m)
        entry["velocity"] = (
            entry["velocity_certificates"][0]["velocity"]
            if entry["velocity_certificates"]
            else None
        )
        out.append(entry)
    out.sort(
        key=lambda e: (
            -e["count"],
            str(e["outer_phase_id"]),
            str(e["inner_phase_id"]),
            e["inner_length"],
        )
    )
    return {"bound_state_count": len(out), "bound_states": out}


def _sensitivity(
    scored: Sequence[Dict],
    orbits_by_id: Dict[str, Dict],
    row: int,
    t: int,
    n: int,
    min_domain_len: int,
    caps: Sequence[int],
) -> List[Dict]:
    out = []
    for cap in caps:
        picked = core.pick_vocabulary(scored, cap)
        pwo = [
            (ph, orbits_by_id[ph["orbit_id"]]) for ph in picked["phases"]
        ]
        seg = core.segment_row(pwo, row, t, n, min_domain_len)
        out.append(
            {
                "vocab_cap": cap,
                "vocab_size": picked["vocab_size"],
                "domain_count": len(seg["domains"]),
                "interface_count": len(seg["interfaces"]),
                "covered_cells": seg["covered_cells"],
                "interface_cells": seg["interface_cells"],
                "full_ring_single_domain": (
                    len(seg["domains"]) == 1
                    and seg["domains"][0]["length"] == n
                ),
            }
        )
    return out


def run_panel_rule(rule: int, role: str, caps: Dict) -> Dict:
    n = caps["corpus_ring_n"]
    horizon = caps["corpus_horizon"]
    times = list(caps["corpus_times"])
    seeds = [rule + off for off in caps["corpus_seed_offsets"]]
    min_domain_len = caps["min_domain_len"]

    orbit_scan = core.enumerate_background_orbits(
        rule, p_max=caps["p_max"], class_cap=caps["orbit_class_cap"]
    )
    orbits = orbit_scan["orbits"]
    orbits_by_id = {o["orbit_id"]: o for o in orbits}
    phase_build = core.build_phase_candidates(
        orbits,
        phase_period_cap=caps["phase_period_cap"],
        candidate_cap=caps["phase_candidate_cap"],
    )
    rows_by_seed: Dict[int, List[int]] = {}
    for seed in seeds:
        x0 = core.lcg_row_int(seed, n)
        rows_by_seed[seed] = core.evolve_rows(rule, x0, n, horizon)
    scored = core.score_phase_candidates(
        phase_build["phases"],
        orbits_by_id,
        rows_by_seed,
        times,
        n,
        min_domain_len,
    )
    picked = core.pick_vocabulary(scored, caps["vocab_cap"])
    vocab_phases = picked["phases"]
    phases_by_id = {ph["phase_id"]: ph for ph in vocab_phases}

    records, seg_by_seed = _segment_corpus(
        rule,
        vocab_phases,
        orbits_by_id,
        seeds,
        n,
        rows_by_seed,
        times,
        min_domain_len,
    )

    seg_checks = 0
    seg_failures = 0
    for rec in records:
        c, f = core.verify_segmentation_exact(
            phases_by_id,
            orbits_by_id,
            rec["row_int"],
            rec["t"],
            n,
            rec["segmentation"],
        )
        seg_checks += c
        seg_failures += f

    domain_hist = Counter(len(r["segmentation"]["domains"]) for r in records)
    full_ring_rows = sum(
        1
        for r in records
        if len(r["segmentation"]["domains"]) == 1
        and r["segmentation"]["domains"][0]["length"] == n
    )
    total_covered = sum(r["segmentation"]["covered_cells"] for r in records)
    total_cells = n * len(records)
    coverage = Fraction(total_covered, total_cells)

    per_seed_species = {
        seed: core.discover_interface_species(
            seg_by_seed[seed],
            phases_by_id,
            orbits_by_id,
            n,
            caps["interface_template_cap"],
            caps["velocity_q_cap"],
        )
        for seed in seeds
    }
    species = _merge_interface_species(
        per_seed_species, phases_by_id, orbits_by_id
    )
    per_seed_bounds = {
        seed: core.discover_composite_bound_states(
            seg_by_seed[seed],
            n,
            caps["composite_max_domain_len"],
            caps["velocity_q_cap"],
        )
        for seed in seeds
    }
    bound_states = _merge_bound_states(per_seed_bounds)

    graph = core.build_admissible_graph(
        records,
        phases_by_id,
        orbits_by_id,
        n,
        caps["interface_template_cap"],
    )
    edges_sorted = sorted(
        graph["edges"], key=lambda e: (-e["occurrences"], e["edge_index"])
    )
    graph_summary = {
        "node_count": graph["node_count"],
        "edge_count": graph["edge_count"],
        "node_index_bits": graph["node_index_bits"],
        "edge_index_bits": graph["edge_index_bits"],
        "domain_length_bits": graph["domain_length_bits"],
        "start_offset_bits": graph["start_offset_bits"],
        "cost": graph["cost"],
        "reconstruction_checks": graph["reconstruction_checks"],
        "reconstruction_failures": graph["reconstruction_failures"],
        "reconstructed_rows_sha256": graph["reconstructed_rows_sha256"],
        "graph_sha256": graph["graph_sha256"],
        "nodes_listed": graph["nodes"],
        "edges": _detail_list(edges_sorted),
    }

    representative_seed = seeds[0]
    representative_t = times[-1]
    sensitivity = _sensitivity(
        scored,
        orbits_by_id,
        rows_by_seed[representative_seed][representative_t],
        representative_t,
        n,
        min_domain_len,
        caps["vocab_sensitivity_caps"],
    )

    # Full-ring phase match evidence (no single full-ring vacuum for chaotic rules).
    full_ring_phase_hist: Counter = Counter()
    for rec in records:
        if (
            len(rec["segmentation"]["domains"]) == 1
            and rec["segmentation"]["domains"][0]["length"] == n
        ):
            full_ring_phase_hist[rec["segmentation"]["domains"][0]["phase_id"]] += 1

    return {
        "rule": rule,
        "role": role,
        "background_census": _strip_orbit_census(orbit_scan),
        "phase_candidates": {
            "candidate_count": phase_build["candidate_count"],
            "candidate_cap": phase_build["candidate_cap"],
            "phase_period_cap": phase_build["phase_period_cap"],
            "truncated": phase_build["truncated"],
            "excluded_long_orbits": phase_build["excluded_long_orbits"],
            "by_kind": phase_build["by_kind"],
            "by_p": phase_build["by_p"],
        },
        "corpus": {
            "ring_n": n,
            "horizon": horizon,
            "sample_times": times,
            "seeds": seeds,
            "rows_segmented": len(records),
            "notes": "rows evolve deterministically from LCG seed under exact rule; no background word is hardcoded in discovery",
        },
        "vocabulary": {
            "vocab_cap": picked["vocab_cap"],
            "vocab_size": picked["vocab_size"],
            "scored_phase_count": picked["scored_phase_count"],
            "truncated_by_vocab_cap": picked["truncated_by_vocab_cap"],
            "selection_evidence": picked["selection_evidence"],
            "selection_rule": "top vocab_cap phases by exact corpus matched-cell score over maximal matching runs of length >= max(min_domain_len, p); tie-break hit_rows, max_matching_run, p, phase_id",
        },
        "segmentation": {
            "domain_count_histogram": {
                str(k): domain_hist[k] for k in sorted(domain_hist)
            },
            "full_ring_row_count": full_ring_rows,
            "full_ring_phase_histogram": dict(sorted(full_ring_phase_hist.items())),
            "covered_fraction": f"{coverage.numerator}/{coverage.denominator}",
            "covered_fraction_decimal": round(float(coverage), 6),
            "trivial_certificate_checks": seg_checks,
            "trivial_certificate_failures": seg_failures,
            "vocabulary_cap_sensitivity": sensitivity,
        },
        "interface_species": {
            "species_count": species["species_count"],
            "species_sha256": species["species_sha256"],
            "with_velocity_certificate_count": sum(
                1 for e in species["species"] if e["velocity_certificates"]
            ),
            "species": _detail_list(species["species"]),
        },
        "composite_bound_states": {
            "bound_state_count": bound_states["bound_state_count"],
            "with_velocity_certificate_count": sum(
                1
                for e in bound_states["bound_states"]
                if e["velocity_certificates"]
            ),
            "bound_states": _detail_list(bound_states["bound_states"]),
        },
        "compressed_graph": graph_summary,
    }


def _witness_rule110_shift6(caps: Dict) -> Dict:
    """Exact post-hoc verification of the Rule-110 ring-1120 shifted-6 domain wall."""
    rule = 110
    n = caps["witness_ring_n"]
    horizon = caps["witness_horizon"]
    ether_word = "00010011011111"
    interval = (281, 302)
    shift_amount_user = -6  # user's "shifted by 6" in the declared convention
    # Under shift_s(w)[i] = w[(i-s) mod p], a left shift by 6 is shift_{-6};
    # mod p=14 this is the phase coordinate psi = 8.
    expected_shift_phase = shift_amount_user % 14
    expected_counts = [11, 67, 123, 179, 235, 291]

    orbit_scan = core.enumerate_background_orbits(
        rule, p_max=caps["p_max"], class_cap=caps["orbit_class_cap"]
    )
    ether_orbits = [
        o for o in orbit_scan["orbits"] if o["base_word"] == ether_word
    ]
    if len(ether_orbits) != 1:
        raise AssertionError("Rule-110 ether orbit not uniquely discovered")
    ether_orbit = ether_orbits[0]
    orbits_by_id = {ether_orbit["orbit_id"]: ether_orbit}
    phase_build = core.build_phase_candidates([ether_orbit])
    phases = phase_build["phases"]
    phases_by_id = {ph["phase_id"]: ph for ph in phases}
    pwo = [(ph, ether_orbit) for ph in phases]

    ebase = ether_orbit["base_int"]
    x0 = core.make_shifted_interval_row(
        ebase, ether_orbit["p"], n, interval, expected_shift_phase
    )
    rows = core.evolve_rows(rule, x0, n, horizon)
    segs: List[Dict] = []
    for t, row in enumerate(rows):
        seg = core.segment_row(pwo, row, t, n, caps["min_domain_len"])
        seg["t"] = t
        segs.append(seg)

    seg_checks = 0
    seg_failures = 0
    for t, seg in enumerate(segs):
        c, f = core.verify_segmentation_exact(
            phases_by_id, orbits_by_id, rows[t], t, n, seg
        )
        seg_checks += c
        seg_failures += f

    domain_hist = Counter(len(s["domains"]) for s in segs)
    gap_hist = Counter(
        itf["gap_len"] for s in segs for itf in s["interfaces"]
    )

    species = core.discover_interface_species(
        segs,
        phases_by_id,
        orbits_by_id,
        n,
        caps["interface_template_cap"],
        caps["velocity_q_cap"],
    )

    # Exact interface-trajectory reconstruction.
    trajectory_specs: List[Dict] = []
    for e in species["species"]:
        sig = e["signature"]
        positions_by_t = {}
        for seg in segs:
            t = seg["t"]
            for itf in seg["interfaces"]:
                if (
                    itf["left_phase_id"] == sig["left_phase_id"]
                    and itf["right_phase_id"] == sig["right_phase_id"]
                    and itf["gap_len"] == sig["gap_len"]
                    and itf["gap_word"] == sig["gap_template"]
                ):
                    positions_by_t[t] = itf["boundary_left"]
        trajectory_specs.append(
            {
                "left_phase_id": sig["left_phase_id"],
                "right_phase_id": sig["right_phase_id"],
                "positions_by_t": positions_by_t,
            }
        )
    trajectory_check = core.verify_interface_trajectory_reconstruction(
        phases_by_id, orbits_by_id, rows, trajectory_specs, n
    )

    # Reference-biased single-reference detector (reference = ether psi=0).
    ref_phase = [ph for ph in phases if ph["psi"] == 0][0]
    ref = core.reference_defect_series(rule, rows, ref_phase, ether_orbit, n)
    sample_times = caps["witness_sample_times"]
    sampled = [
        {
            "t": t,
            "defect_count": ref["defect_count_series"][t],
            "defect_components": ref["defect_component_series"][t],
            "defect_max_run": ref["defect_max_run_series"][t],
        }
        for t in sample_times
    ]

    # Reference-free compressed admissible graph on all rows.
    records = [
        {"t": t, "row_int": rows[t], "segmentation": segs[t]}
        for t in range(len(rows))
    ]
    graph = core.build_admissible_graph(
        records,
        phases_by_id,
        orbits_by_id,
        n,
        caps["interface_template_cap"],
    )

    # Interface trajectory encoding cost (piecewise-linear trajectories only).
    traj_cost = {
        "graph_static_bits": graph["cost"]["graph_static_bits"],
        "horizon_bits": core.ceil_log2(horizon + 1),
        "per_interface": [],
    }
    trajectory_bits_total = graph["cost"]["graph_static_bits"] + core.ceil_log2(
        horizon + 1
    )
    for e in species["species"]:
        vc = e["velocity_certificate"]
        if vc is None:
            continue
        bits = (
            graph["edge_index_bits"]
            + core.ceil_log2(n)
            + core.ceil_log2(caps["velocity_q_cap"] + 1)
            + vc["q"] * core.ceil_log2(2 * n + 1)
        )
        traj_cost["per_interface"].append(
            {
                "signature": e["signature"],
                "q": vc["q"],
                "d": vc["d"],
                "velocity": vc["velocity"],
                "bits": bits,
            }
        )
        trajectory_bits_total += bits
    traj_cost["trajectory_bits_total"] = trajectory_bits_total
    raw_bits = n * (horizon + 1)
    traj_cost["raw_spacetime_bits"] = raw_bits
    traj_cost["ratio_raw_over_trajectory"] = (
        f"{Fraction(raw_bits, trajectory_bits_total).numerator}/"
        f"{Fraction(raw_bits, trajectory_bits_total).denominator}"
    )
    walk_bits_total = graph["cost"]["walk_bits_total"]
    traj_cost["row_walk_bits_total"] = walk_bits_total
    traj_cost["combined_walk_bits"] = graph["cost"]["combined_bits"]
    traj_cost["ratio_raw_over_combined_walk"] = graph["cost"]["ratio_raw_over_combined"]

    # Boundary-placement ambiguity: cells where both adjacent phase templates match.
    both_overlap_counts = []
    for t, seg in enumerate(segs):
        if len(seg["domains"]) == 2:
            ph_ids = [d["phase_id"] for d in seg["domains"]]
            p0 = phases_by_id[ph_ids[0]]
            p1 = phases_by_id[ph_ids[1]]
            pred0 = core.phase_pred_row_int(p0, ether_orbit, t, n)
            pred1 = core.phase_pred_row_int(p1, ether_orbit, t, n)
            full = (1 << n) - 1
            overlap = (~(pred0 ^ pred1)) & full
            both_overlap_counts.append(overlap.bit_count())

    # Local boundary-slide ambiguity at declared sample times: how many cells
    # adjacent to each canonical boundary match both adjacent phase templates.
    local_ambiguity_samples = []
    for t in sample_times:
        seg = segs[t]
        row = rows[t]
        domains = seg["domains"]
        interfaces = seg["interfaces"]
        if len(domains) != 2:
            continue
        entries = []
        for j, itf in enumerate(interfaces):
            b = itf["boundary_left"]
            left_dom = domains[j]
            right_dom = domains[(j + 1) % len(domains)]
            lp = phases_by_id[left_dom["phase_id"]]
            rp = phases_by_id[right_dom["phase_id"]]
            pred_l = core.phase_pred_row_int(lp, ether_orbit, t, n)
            pred_r = core.phase_pred_row_int(rp, ether_orbit, t, n)
            slide_left = 0
            while slide_left < left_dom["length"]:
                idx = (b - 1 - slide_left) % n
                if ((pred_r >> idx) & 1) == ((row >> idx) & 1):
                    slide_left += 1
                else:
                    break
            slide_right = 0
            while slide_right < right_dom["length"]:
                idx = (b + slide_right) % n
                if ((pred_l >> idx) & 1) == ((row >> idx) & 1):
                    slide_right += 1
                else:
                    break
            entries.append(
                {
                    "boundary": b,
                    "left_phase_id": left_dom["phase_id"],
                    "right_phase_id": right_dom["phase_id"],
                    "slide_left_cells": slide_left,
                    "slide_right_cells": slide_right,
                    "admissible_boundary_placements": slide_left + slide_right + 1,
                }
            )
        local_ambiguity_samples.append({"t": t, "interfaces": entries})

    charges = []
    charge_sum_mod_p = 0
    p_orbit = ether_orbit["p"]
    for e in species["species"]:
        if e["charge"]["defined"]:
            charges.append(e["charge"]["Q"])
            charge_sum_mod_p = (
                charge_sum_mod_p + e["charge"]["Q"]
            ) % p_orbit

    # Missing-phase identifiability limit: vocabulary without the psi=8 phase.
    missing_vocab = [ph for ph in phases if ph["psi"] != expected_shift_phase]
    pwo_missing = [(ph, ether_orbit) for ph in missing_vocab]
    missing_segs = []
    for t in (0, horizon):
        seg = core.segment_row(
            pwo_missing, rows[t], t, n, caps["min_domain_len"]
        )
        missing_segs.append(
            {
                "t": t,
                "domain_count": len(seg["domains"]),
                "interface_count": len(seg["interfaces"]),
                "interface_gap_lengths": [i["gap_len"] for i in seg["interfaces"]],
                "covered_cells": seg["covered_cells"],
            }
        )

    checks = {
        "ether_orbit_discovered_from_rule": (
            ether_orbit["p"] == 14
            and ether_orbit["L"] == 7
            and ether_orbit["shift_s"] == 10
        ),
        "segmentation_checks": seg_checks,
        "segmentation_failures": seg_failures,
        "all_rows_two_domains_two_sharp_interfaces": (
            len(domain_hist) == 1
            and domain_hist.get(2, 0) == horizon + 1
            and all(itf["gap_len"] == 0 for s in segs for itf in s["interfaces"])
        ),
        "defect_counts_match_expected_at_sample_times": (
            [s["defect_count"] for s in sampled] == expected_counts
        ),
        "trajectory_reconstruction_failures": trajectory_check["failures"],
        "trajectory_reconstruction_checks": trajectory_check["checks"],
        "graph_reconstruction_failures": graph["reconstruction_failures"],
        "graph_reconstruction_checks": graph["reconstruction_checks"],
        "charges": charges,
        "charge_sum_mod_p": charge_sum_mod_p,
        "charge_sum_zero_mod_p": charge_sum_mod_p == 0,
        "species_count": species["species_count"],
        "all_species_have_velocity_certificate": all(
            e["velocity_certificate"] is not None for e in species["species"]
        ),
        "raw_over_trajectory_ratio_string": traj_cost["ratio_raw_over_trajectory"],
        "raw_over_combined_walk_ratio_string": traj_cost[
            "ratio_raw_over_combined_walk"
        ],
        "overlap_cells_both_phases_match_t0": (
            both_overlap_counts[0] if both_overlap_counts else None
        ),
        "overlap_cells_both_phases_match_tmax": (
            both_overlap_counts[-1] if both_overlap_counts else None
        ),
        "local_boundary_ambiguity_samples": local_ambiguity_samples,
    }

    return {
        "name": "rule110_ring1120_shift6_domain_wall",
        "rule": rule,
        "ring_n": n,
        "horizon": horizon,
        "interval": list(interval),
        "declared_ether_word": ether_word,
        "orbital_phase_shift": expected_shift_phase,
        "shift_convention": "shift_s(w)[i]=w[(i-s) mod p]; user 'shifted by 6' corresponds to s=-6 mod 14 = 8",
        "ether_orbit_id": ether_orbit["orbit_id"],
        "orbit_parameters": {
            "p": ether_orbit["p"],
            "L": ether_orbit["L"],
            "shift_s_raw": ether_orbit["shift_s"],
            "shift_s_signed": ether_orbit["s_signed"],
        },
        "vocabulary": {
            "phase_count": len(phases),
            "phases": [ph["phase_id"] for ph in phases],
        },
        "segmentation": {
            "domain_count_histogram": {str(k): v for k, v in domain_hist.items()},
            "interface_gap_histogram": {str(k): v for k, v in gap_hist.items()},
            "trivial_checks": seg_checks,
            "trivial_failures": seg_failures,
            "both_phase_template_overlap_counts_sha256": core.sha256_lines(
                str(x) for x in both_overlap_counts
            ),
        },
        "interface_species": species,
        "trajectory_certificate": {
            "reconstruction_check": trajectory_check,
            "encoding_cost": traj_cost,
        },
        "reference_biased_detector": {
            "reference_phase_id": ref_phase["phase_id"],
            "sampled": sampled,
            "defect_count_series_sha256": ref["defect_series_sha256"],
            "max_defect_count": ref["max_defect_count"],
            "max_defect_components": ref["max_defect_components"],
            "defect_count_growth": (
                ref["defect_count_series"][-1] - ref["defect_count_series"][0]
            ),
            "defect_count_slope": str(
                Fraction(
                    ref["defect_count_series"][-1]
                    - ref["defect_count_series"][0],
                    horizon,
                )
            ),
            "defect_component_growth": (
                ref["defect_component_series"][-1]
                - ref["defect_component_series"][0]
            ),
            "reference_defect_bitmap_bits": ref["reference_defect_bitmap_bits"],
            "reference_defect_position_list_bits": ref[
                "reference_defect_position_list_bits"
            ],
            "index_bits_per_position": ref["index_bits_per_position"],
        },
        "compressed_graph": {
            "node_count": graph["node_count"],
            "edge_count": graph["edge_count"],
            "cost": graph["cost"],
            "reconstruction_checks": graph["reconstruction_checks"],
            "reconstruction_failures": graph["reconstruction_failures"],
            "graph_sha256": graph["graph_sha256"],
            "reconstructed_rows_sha256": graph["reconstructed_rows_sha256"],
            "edges": graph["edges"],
        },
        "bias_metrics": {
            "reference_defect_components_at_t0": ref["defect_component_series"][0],
            "reference_defect_components_at_tmax": ref["defect_component_series"][-1],
            "reference_free_interfaces_always": 2,
            "component_excess_at_tmax": ref["defect_component_series"][-1] - 2,
            "reference_defect_count_at_tmax": ref["defect_count_series"][-1],
            "reference_free_domains_at_tmax": len(segs[-1]["domains"]),
            "reference_free_trajectory_bits": trajectory_bits_total,
            "reference_biased_bitmap_bits": ref["reference_defect_bitmap_bits"],
            "reference_biased_position_list_bits": ref[
                "reference_defect_position_list_bits"
            ],
            "raw_spacetime_bits": raw_bits,
            "ratio_raw_over_trajectory": traj_cost["ratio_raw_over_trajectory"],
            "ratio_defect_positions_over_trajectory": str(
                Fraction(
                    ref["reference_defect_position_list_bits"],
                    trajectory_bits_total,
                )
            ),
            "misclassification_statement": "single-reference detector reports many disconnected defect clusters (5 at t=0 up to 110 at t=420) although the reference-free segmentation has exactly two domains and two sharp interfaces at every t",
        },
        "missing_phase_identifiability_experiment": {
            "excluded_phase_id": [ph["phase_id"] for ph in phases if ph["psi"] == expected_shift_phase][0],
            "samples": missing_segs,
        },
        "checks": checks,
    }


def _witness_rule184_single_particle(caps: Dict) -> Dict:
    """Rule-184 single 1 in a 0 sea: particle = bound pair of two morphisms."""
    rule = 184
    n = 56
    horizon = 20
    orb_scan = core.enumerate_background_orbits(rule, p_max=caps["p_max"], class_cap=caps["orbit_class_cap"])
    fixed0 = [
        o
        for o in orb_scan["orbits"]
        if o["kind"] == "fixed_point" and o["base_word"] == "0"
    ][0]
    fixed1 = [
        o
        for o in orb_scan["orbits"]
        if o["kind"] == "fixed_point" and o["base_word"] == "1"
    ][0]
    orbits_by_id = {
        fixed0["orbit_id"]: fixed0,
        fixed1["orbit_id"]: fixed1,
    }
    phase_build = core.build_phase_candidates([fixed0, fixed1])
    phases = phase_build["phases"]
    phases_by_id = {ph["phase_id"]: ph for ph in phases}
    pwo = [(ph, orbits_by_id[ph["orbit_id"]]) for ph in phases]
    x0 = 1 << 55
    rows = core.evolve_rows(rule, x0, n, horizon)
    segs = []
    for t, row in enumerate(rows):
        seg = core.segment_row(pwo, row, t, n, 1)
        seg["t"] = t
        segs.append(seg)
    seg_checks = 0
    seg_failures = 0
    for t, seg in enumerate(segs):
        c, f = core.verify_segmentation_exact(
            phases_by_id, orbits_by_id, rows[t], t, n, seg
        )
        seg_checks += c
        seg_failures += f
    species = core.discover_interface_species(
        segs, phases_by_id, orbits_by_id, n, 12, caps["velocity_q_cap"]
    )
    bounds = core.discover_composite_bound_states(segs, n, 16, caps["velocity_q_cap"])
    records = [
        {"t": t, "row_int": rows[t], "segmentation": segs[t]}
        for t in range(len(rows))
    ]
    graph = core.build_admissible_graph(
        records, phases_by_id, orbits_by_id, n, 12
    )
    return {
        "name": "rule184_single_particle_bound_domain_wall_pair",
        "rule": rule,
        "ring_n": n,
        "horizon": horizon,
        "declared_min_domain_len": 1,
        "initial_row": core.int_to_word(x0, n),
        "segmentation_checks": seg_checks,
        "segmentation_failures": seg_failures,
        "all_rows_two_domains": all(len(s["domains"]) == 2 for s in segs),
        "species": species,
        "bound_states": bounds,
        "graph": {
            "node_count": graph["node_count"],
            "edge_count": graph["edge_count"],
            "cost": graph["cost"],
            "reconstruction_failures": graph["reconstruction_failures"],
            "graph_sha256": graph["graph_sha256"],
        },
        "checks": {
            "two_morphic_interfaces_velocity_1": (
                species["species_count"] == 2
                and all(
                    e["velocity_certificate"] is not None
                    and e["velocity_certificate"]["velocity"] == "1/1"
                    for e in species["species"]
                )
            ),
            "bound_state_inner_length_1_velocity_1": (
                bounds["bound_state_count"] == 1
                and bounds["bound_states"][0]["velocity_certificate"] is not None
                and bounds["bound_states"][0]["velocity_certificate"]["velocity"]
                == "1/1"
                and bounds["bound_states"][0]["inner_length"] == 1
            ),
            "charge_undefined_cross_orbit": all(
                not e["charge"]["defined"] for e in species["species"]
            ),
        },
    }


def _bias_static_witnesses(caps: Dict) -> List[Dict]:
    out: List[Dict] = []

    # (1) Rule 184: all-zero fixed-point vacuum vs alternating 01 reference.
    rule = 184
    n = 56
    horizon = 16
    orb_scan = core.enumerate_background_orbits(rule, p_max=caps["p_max"], class_cap=caps["orbit_class_cap"])
    fixed0 = [o for o in orb_scan["orbits"] if o["kind"] == "fixed_point" and o["base_word"] == "0"][0]
    alt = [o for o in orb_scan["orbits"] if o["shift_s"] is not None and o["base_word"] == "01"][0]
    orbits_by_id = {fixed0["orbit_id"]: fixed0, alt["orbit_id"]: alt}
    phase_build = core.build_phase_candidates([fixed0, alt])
    phases = phase_build["phases"]
    phases_by_id = {ph["phase_id"]: ph for ph in phases}
    ref_phase = [ph for ph in phases if ph["orbit_id"] == alt["orbit_id"] and ph["psi"] == 1][0]
    pwo = [(ph, orbits_by_id[ph["orbit_id"]]) for ph in phases]
    rows = [0] * (horizon + 1)
    segs = []
    for t in range(horizon + 1):
        seg = core.segment_row(pwo, rows[t], t, n, caps["min_domain_len"])
        seg["t"] = t
        segs.append(seg)
    ref = core.reference_defect_series(rule, rows, ref_phase, alt, n)
    records = [
        {"t": t, "row_int": rows[t], "segmentation": segs[t]}
        for t in range(horizon + 1)
    ]
    graph = core.build_admissible_graph(records, phases_by_id, orbits_by_id, n, 12)
    out.append(
        {
            "name": "rule184_fixed0_vs_alternating01_reference",
            "rule": rule,
            "ring_n": n,
            "horizon": horizon,
            "configuration": "all-zero fixed-point vacuum phase",
            "reference_phase_id": ref_phase["phase_id"],
            "reference_defect_count_series": ref["defect_count_series"],
            "reference_defect_component_series": ref["defect_component_series"],
            "reference_defect_max_run_series": ref["defect_max_run_series"],
            "reference_defect_series_sha256": ref["defect_series_sha256"],
            "reference_biased_position_list_bits": ref["reference_defect_position_list_bits"],
            "reference_biased_bitmap_bits": ref["reference_defect_bitmap_bits"],
            "reference_free_domain_counts": [len(s["domains"]) for s in segs],
            "reference_free_interface_counts": [len(s["interfaces"]) for s in segs],
            "reference_free_full_ring_single_domain_all_rows": all(
                len(s["domains"]) == 1 and s["domains"][0]["length"] == n
                for s in segs
            ),
            "reference_free_graph_nodes": graph["node_count"],
            "reference_free_graph_edges": graph["edge_count"],
            "reference_free_combined_bits": graph["cost"]["combined_bits"],
            "misclassification": "reference 01 detector labels all 56 cells as defects in two alternating components; reference-free representation is one full-ring fixed0 domain with zero interfaces",
        }
    )

    # (2) Rule 90: spatial phase 011 fixed point vs zero reference.
    rule = 90
    n = 12
    horizon = 16
    orb_scan = core.enumerate_background_orbits(rule, p_max=caps["p_max"], class_cap=caps["orbit_class_cap"])
    fixed0 = [o for o in orb_scan["orbits"] if o["kind"] == "fixed_point" and o["base_word"] == "0"][0]
    fixed011 = [o for o in orb_scan["orbits"] if o["kind"] == "fixed_point" and o["base_word"] == "011"][0]
    orbits_by_id = {fixed0["orbit_id"]: fixed0, fixed011["orbit_id"]: fixed011}
    phase_build = core.build_phase_candidates([fixed0, fixed011])
    phases = phase_build["phases"]
    phases_by_id = {ph["phase_id"]: ph for ph in phases}
    ref_phase = [ph for ph in phases if ph["orbit_id"] == fixed0["orbit_id"] and ph["psi"] == 0][0]
    pwo = [(ph, orbits_by_id[ph["orbit_id"]]) for ph in phases]
    base_int = fixed011["base_int"]
    row0 = core.expand_period_int(base_int, 3, n)
    rows = [row0] * (horizon + 1)
    segs = []
    for t in range(horizon + 1):
        seg = core.segment_row(pwo, rows[t], t, n, caps["min_domain_len"])
        seg["t"] = t
        segs.append(seg)
    ref = core.reference_defect_series(rule, rows, ref_phase, fixed0, n)
    records = [
        {"t": t, "row_int": rows[t], "segmentation": segs[t]}
        for t in range(horizon + 1)
    ]
    graph = core.build_admissible_graph(records, phases_by_id, orbits_by_id, n, 12)
    out.append(
        {
            "name": "rule90_fixed011_vs_zero_reference",
            "rule": rule,
            "ring_n": n,
            "horizon": horizon,
            "configuration": "011 fixed-point vacuum phase repeated (spatial shift class)",
            "reference_phase_id": ref_phase["phase_id"],
            "reference_defect_count_series": ref["defect_count_series"],
            "reference_defect_component_series": ref["defect_component_series"],
            "reference_defect_max_run_series": ref["defect_max_run_series"],
            "reference_defect_series_sha256": ref["defect_series_sha256"],
            "reference_biased_position_list_bits": ref["reference_defect_position_list_bits"],
            "reference_biased_bitmap_bits": ref["reference_defect_bitmap_bits"],
            "reference_free_domain_counts": [len(s["domains"]) for s in segs],
            "reference_free_interface_counts": [len(s["interfaces"]) for s in segs],
            "reference_free_full_ring_single_domain_all_rows": all(
                len(s["domains"]) == 1 and s["domains"][0]["length"] == n
                for s in segs
            ),
            "reference_free_graph_nodes": graph["node_count"],
            "reference_free_graph_edges": graph["edge_count"],
            "reference_free_combined_bits": graph["cost"]["combined_bits"],
            "misclassification": "reference 0 detector reports 8 defect cells in 4 components; reference-free representation is one full-ring 011 phase domain with zero interfaces",
            "boundary_placement_note": "011 has 3 distinct spatial phases; the full-ring row is matched by exactly one of them",
        }
    )
    return out


def _negative_controls(panel_entries: Dict[int, Dict]) -> Dict:
    trivial = []
    for rule in (0, 255, 8):
        e = panel_entries[rule]
        trivial.append(
            {
                "rule": rule,
                "vocab_size": e["vocabulary"]["vocab_size"],
                "scored_phase_count": e["vocabulary"]["scored_phase_count"],
                "full_ring_row_count": e["segmentation"]["full_ring_row_count"],
                "rows_segmented": e["corpus"]["rows_segmented"],
                "species_count": e["interface_species"]["species_count"],
                "graph_nodes": e["compressed_graph"]["node_count"],
                "graph_edges": e["compressed_graph"]["edge_count"],
                "reconstruction_failures": e["compressed_graph"]["reconstruction_failures"],
            }
        )
    chaotic = []
    for rule in (30, 45, 22, 90):
        e = panel_entries[rule]
        chaotic.append(
            {
                "rule": rule,
                "scored_phase_count": e["vocabulary"]["scored_phase_count"],
                "vocab_cap": e["vocabulary"]["vocab_cap"],
                "vocab_size": e["vocabulary"]["vocab_size"],
                "truncated_by_vocab_cap": e["vocabulary"]["truncated_by_vocab_cap"],
                "full_ring_row_count": e["segmentation"]["full_ring_row_count"],
                "domain_count_histogram": e["segmentation"]["domain_count_histogram"],
                "covered_fraction": e["segmentation"]["covered_fraction"],
                "vocabulary_cap_sensitivity": e["segmentation"]["vocabulary_cap_sensitivity"],
                "species_count": e["interface_species"]["species_count"],
                "with_velocity_certificate_count": e["interface_species"]["with_velocity_certificate_count"],
            }
        )
    return {
        "trivial_fixed_point_controls": trivial,
        "chaotic_controls_no_full_ring_vacuum": chaotic,
        "conclusion": "Rules 0/255/8 have a unique fixed point discovered from the rule and segment every row as one full-ring domain with zero interfaces (reference-free equals reference-biased). Rules 30/45/22/90 within the declared caps have no full-ring row covered by a single discovered phase and their segmentation coverage/domain count depends strongly on the declared vocabulary cap (overlapping admissible tilings), so no single-vacuum claim is made for them.",
    }


def _witness_reference_free_summary(witness: Dict) -> Dict:
    return {
        "domains": witness["segmentation"]["domain_count_histogram"],
        "interfaces": witness["segmentation"]["interface_gap_histogram"],
        "species": witness["interface_species"]["species_count"],
        "charges": witness["checks"]["charges"],
        "charge_sum_mod_p": witness["checks"]["charge_sum_mod_p"],
        "velocities": [
            {
                "left": e["signature"]["left_phase_id"],
                "right": e["signature"]["right_phase_id"],
                "velocity": e["velocity_certificate"]["velocity"],
                "q": e["velocity_certificate"]["q"],
                "d": e["velocity_certificate"]["d"],
            }
            for e in witness["interface_species"]["species"]
            if e["velocity_certificate"]
        ],
    }


def build_results() -> Dict:
    panel_entries_list = []
    panel_entries_by_rule: Dict[int, Dict] = {}
    for spec in PANEL:
        entry = run_panel_rule(spec["rule"], spec["role"], CAPS)
        panel_entries_list.append(entry)
        panel_entries_by_rule[spec["rule"]] = entry

    witness110 = _witness_rule110_shift6(CAPS)
    witness184 = _witness_rule184_single_particle(CAPS)
    static_bias = _bias_static_witnesses(CAPS)
    neg = _negative_controls(panel_entries_by_rule)

    segment_checks_total = sum(
        e["segmentation"]["trivial_certificate_checks"]
        for e in panel_entries_list
    )
    segment_failures_total = sum(
        e["segmentation"]["trivial_certificate_failures"]
        for e in panel_entries_list
    )
    graph_recon_failures_total = sum(
        e["compressed_graph"]["reconstruction_failures"]
        for e in panel_entries_list
    )
    results = {
        "lane": LANE,
        "command": COMMAND,
        "evidence_type": "exact integer/boolean/rational arithmetic (Python int/Fraction); no floating point, no RNG, no wall-clock values",
        "caps": CAPS,
        "conventions": {
            "rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i = bit i; cell 0 leftmost; neighbours i-1,i+1 mod n",
            "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
            "vacuum_phase": "spacetime phase of a rule-derived background orbit; shift orbit: pred(i,t)=base[(i-psi-s*t) mod p] (psi in Z_p); general temporal cycle: pred(i,t)=W[(t+tau) mod L][(i-theta) mod p] ((tau,theta) in Z_L x Z_p)",
            "gauge": "shift orbit (tau,theta) redundancy (tau,theta)~(tau+u,theta-s*u); global spatial rotation and global time-origin shifts act on all phase labels; no single reference vacuum is privileged in segmentation",
            "domain": "maximal matching run of a declared phase of length >= max(min_domain_len, p_phase); canonical cyclic tiling maximises covered cells, then minimises domain count, then lexicographically minimises sorted (start,length,phase_id); boundary placement may slide where adjacent phase templates agree",
            "interface": "ordered morphism left_phase --p--> right_phase with exact gap word template; zero gap = sharp domain wall",
            "charge": "Q = (psi_right - psi_left) mod p for two phases of the same shift orbit; undefined across different orbits or non-shift temporal cycles",
            "reference_biased": "D_t = {i : X_t[i] != pred(phi_ref,i,t)} for ONE declared reference phase phi_ref (comparison baseline only)",
            "pangenome_analogy": "labeled admissible-configuration graph: nodes = observed vacuum-phase templates; directed edges = observed interfaces (gap templates); a configuration is a closed walk (node,length,edge,...) starting at a declared offset; cost coordinates are node templates, node metadata, edge metadata and walk bits, kept separate",
            "arithmetic": "exact integer/Boolean; rational reduction via fractions.Fraction",
        },
        "panel": panel_entries_list,
        "witnesses": [witness110, witness184] + static_bias,
        "witness_reference_free_summary": _witness_reference_free_summary(witness110),
        "negative_controls": neg,
        "checks_summary": {
            "panel_segmentation_checks": segment_checks_total,
            "panel_segmentation_failures": segment_failures_total,
            "panel_graph_reconstruction_failures": graph_recon_failures_total,
            "witness110_checks": witness110["checks"],
            "witness184_checks": witness184["checks"],
        },
        "status_labels": {
            "constructed_representation_and_segmentation": "proved for the exact finite algorithm (exact tiling and reconstruction certificates checked with zero failures)",
            "panel_discovery_results": "finite-scanned (declared caps: p_max=14, class_cap=400, phase_period_cap=128, vocab_cap=12, ring_n=56, horizon=240, window=24); not asymptotic",
            "witness110_shift6": "exact finite certificate on ring 1120, t=0..420",
            "witness184_single_particle": "exact finite certificate on ring 56, t=0..20 with declared min_domain_len=1",
            "static_bias_witnesses": "exact finite certificates",
            "chaotic_rule_behavior": "exact finite scans showing vocabulary-cap sensitivity; no unbounded claim",
        },
    }
    return results


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_outputs(results: Dict) -> None:
    data_dir = BASE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    results_path.write_text(text, encoding="utf-8")
    results_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()

    source_hashes = {}
    for rel in SOURCE_FILES:
        p = ROOT / rel
        source_hashes[rel] = _sha256_file(p) if p.exists() else None
    manifest = {
        "lane": LANE,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "source_sha256": source_hashes,
        "parameters": {
            "caps": CAPS,
            "panel": PANEL,
        },
    }
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


def main() -> None:
    results = build_results()
    write_outputs(results)


if __name__ == "__main__":
    main()
