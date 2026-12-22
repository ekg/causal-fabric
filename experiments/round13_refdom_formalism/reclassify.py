"""Exact re-classification of Round-11's 210 unresolved Rule-110 collisions.

This module parses the committed Round-11 collision data as data only (no
Round-11 code is imported), records its SHA-256, reconstructs every unresolved
collision entry exactly from the committed species shapes and alignment data,
authenticates the reconstruction against the committed entry hashes, and
analyses the final residual configuration (time ``T=220``) with the reference-
free phase-domain / interface / morphism formalism.

Declared caps and criteria are recorded in ``RECLASSIFY_CAPS``; no asymptotic
claim is made.  The minimal piecewise-vacuum-phase wall count is an exact
finite-ring optimum under the declared phase orbit, not an asymptotic
classification.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from . import formalism as fm
from . import witness as witness_mod


RECLASSIFY_CAPS = {
    "round11_results_path": "experiments/round11_collisions/data/results.json",
    "reclassification_time": 220,
    "phase_window_radius": 7,
    "wall_cap_simple": 4,
    "wall_cap_bounded": 8,
    "phase_core_min_primary": 1,
    "core_min_robustness_thresholds": [1, 4, 7, 14],
}

CAUSE_LABELS = [
    "bare_shifted_phase_domain",
    "single_shifted_domain_particle_pair",
    "multi_domain_chain_bounded",
    "complex_beyond_wall_cap",
    "no_shifted_domain_core",
]

CAUSE_DESCRIPTIONS = {
    "bare_shifted_phase_domain": (
        "witness-type pure coexisting shifted phase domain(s) bounded only by "
        "bare/simple domain walls (W_min<=2 and all window interface gaps simple)"
    ),
    "single_shifted_domain_particle_pair": (
        "one shifted-phase domain core bounded by two interface bands "
        "(two-interface / particle-pair architecture; interfaces may carry "
        "structured particle content)"
    ),
    "multi_domain_chain_bounded": (
        "two or three shifted-phase domain cores forming a bounded multi-vacuum "
        "phase-interface chain with <= wall_cap_bounded phase walls"
    ),
    "complex_beyond_wall_cap": (
        "residual requires 9-14 phase walls, beyond the declared bounded "
        "morphism/domain-wall cap; composite-like multi-layer interface content "
        "classified as beyond the declared reference-free morphism model"
    ),
    "no_shifted_domain_core": (
        "localized residual with no window-identified shifted-phase domain core "
        "at T (four short phase segments); requires more than the coarse "
        "phase-core/morphism description"
    ),
}


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_round11_results() -> Tuple[Dict, str]:
    """Load committed Round-11 collision data and its SHA-256."""
    path = repo_root() / RECLASSIFY_CAPS["round11_results_path"]
    raw = path.read_bytes()
    return json.loads(raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()


def _template_mask(shapes: Sequence[Sequence[int]], phase: int, anchor: int, n: int) -> int:
    mask = 0
    for off in shapes[phase]:
        mask |= 1 << ((anchor + off) % n)
    return mask


def _placement_anchors(entry: Dict, species: Dict[str, Dict]) -> Tuple[int, int, int]:
    sp_left = species[entry["species_pair"][0]]
    sp_right = species[entry["species_pair"][1]]
    p = entry["background"]["p"]
    n = entry["ring_size"]
    center = (n // 2 // p) * p
    al = entry["alignment_pair"]["left"]
    ar = entry["alignment_pair"]["right"]
    delta0 = (ar["anchor_residue"] - al["anchor_residue"]) % p
    clearance = sp_left["defect_width"] + 14
    delta = delta0
    while delta < clearance:
        delta += p
    delta += entry["separation_scale"] * p
    a1 = center - delta // 2
    a1 += (al["anchor_residue"] - a1) % p
    a2 = a1 + delta
    return a1, a2, delta


def reconstruct_entry(
    entry: Dict,
    species: Dict[str, Dict],
    orbit: core.BackgroundOrbit,
) -> Dict[str, object]:
    """Reconstruct one Round-11 collision entry and verify all four hashes."""
    sp_left = species[entry["species_pair"][0]]
    sp_right = species[entry["species_pair"][1]]
    al = entry["alignment_pair"]["left"]
    ar = entry["alignment_pair"]["right"]
    p = orbit.p
    n = entry["ring_size"]
    T = entry["horizon"]
    a1, a2, delta = _placement_anchors(entry, species)
    if delta != entry["separation_actual"]:
        raise RuntimeError(f"separation mismatch for {entry['tag']}")
    d1 = _template_mask(sp_left["shapes"], al["phase"], a1, n)
    d2 = _template_mask(sp_right["shapes"], ar["phase"], a2, n)
    if d1 & d2:
        raise RuntimeError(f"initial support overlap for {entry['tag']}")
    b0 = orbit.phase_background_row(n, 0, 0)
    x = b0 ^ d1 ^ d2
    rows: List[int] = [x]
    cur = x
    rule = entry["rule"]
    for _ in range(T):
        cur = core.step_row(cur, n, rule)
        rows.append(cur)
    background_rows = [orbit.phase_background_row(n, t, 0) for t in range(T + 1)]
    defect_rows = [rows[t] ^ background_rows[t] for t in range(T + 1)]
    # Round-11 data-compatible hash serialization (exact format reproduction).
    bg_words = ",".join(entry["background"]["words"])
    base_header = (
        f"round11_collisions;rule={entry['rule']};p={p};"
        f"L={entry['background']['L']};N={n};T={T};bg={bg_words};tag={entry['tag']}"
    )
    hashes = entry["hashes"]
    checks = {
        "initial_row_sha256": core.sha256_text(core.word_from_int(rows[0], n))
        == hashes["initial_row_sha256"],
        "final_row_sha256": core.sha256_text(core.word_from_int(rows[-1], n))
        == hashes["final_row_sha256"],
        "spacetime_sha256": core.hash_rows(rows, n, base_header)
        == hashes["spacetime_sha256"],
        "defect_spacetime_sha256": core.hash_rows(
            defect_rows, n, base_header + ";defect"
        )
        == hashes["defect_spacetime_sha256"],
    }
    return {
        "rows": rows,
        "defect_rows": defect_rows,
        "background_rows": background_rows,
        "hash_checks": checks,
    }


def _interpret_entry(
    entry: Dict,
    reconstruction: Dict[str, object],
    orbit: core.BackgroundOrbit,
    caps: Dict,
) -> Dict[str, object]:
    n = entry["ring_size"]
    T = caps["reclassification_time"]
    rows = reconstruction["rows"]
    defect_rows = reconstruction["defect_rows"]
    x_t = rows[T]
    seg = fm.phase_core_segmentation(
        orbit, x_t, n, T, radius=caps["phase_window_radius"]
    )
    seg_summary = fm.summarize_segmentation(seg, orbit.p)
    chain = fm.minimal_phase_chain_segmentation(orbit, x_t, n, T)
    nonzero_cores = [c for c in seg.cores if c.phase != 0]
    nzc = len(nonzero_cores)
    core_lengths = [c.length for c in nonzero_cores]
    W = chain.wall_count
    simple_all = bool(seg.interfaces) and all(i.kind == "simple" for i in seg.interfaces)
    if W <= 2 and simple_all:
        cause = "bare_shifted_phase_domain"
    elif nzc == 0:
        cause = "no_shifted_domain_core"
    elif W > caps["wall_cap_bounded"]:
        cause = "complex_beyond_wall_cap"
    elif nzc == 1:
        cause = "single_shifted_domain_particle_pair"
    else:
        cause = "multi_domain_chain_bounded"
    explained = (
        cause in ("bare_shifted_phase_domain", "single_shifted_domain_particle_pair", "multi_domain_chain_bounded")
    )
    # exact reference-biased defect statistics at T (D_T has sparse components)
    d_t = defect_rows[T]
    offs = [i for i in range(n) if (d_t >> i) & 1]
    diff_cells = len(offs)
    span = (offs[-1] - offs[0] + 1) if offs else 0
    nonzero_segments = [s for s in chain.segments if s[3] != 0]
    internal_zero_segments = [
        s for s in chain.segments[1:] if s[3] == 0
    ] if len(chain.segments) > 1 else []
    charges = chain.charges
    return {
        "tag": entry["tag"],
        "rule": entry["rule"],
        "species_pair": entry["species_pair"],
        "separation_scale": entry["separation_scale"],
        "collision_onset_t": entry["collision_onset_t"],
        "horizon": T,
        "hash_checks": reconstruction["hash_checks"],
        "cause": cause,
        "explained_by_coexisting_phase_domains": explained,
        "wall_count": W,
        "segments": [
            {"start": s[0], "end": s[1], "length": s[2], "phase": s[3]}
            for s in chain.segments
        ],
        "phase_sequence": chain.phase_sequence,
        "nonzero_segment_count": len(nonzero_segments),
        "nonzero_segment_lengths": [s[2] for s in nonzero_segments],
        "max_nonzero_segment_length": max((s[2] for s in nonzero_segments), default=0),
        "distinct_nonzero_phases": sorted({s[3] for s in nonzero_segments}),
        "internal_phase0_segment_count": len(internal_zero_segments),
        "charge_interfaces": charges["interfaces"],
        "charge_sum_mod_p": charges["charge_sum_mod_p"],
        "lift_sum": charges["lift_sum"],
        "winding": charges["winding"],
        "charge_balance_mod_p": charges["charge_balance_mod_p"],
        "segmentation": {
            "nonzero_core_count": nzc,
            "nonzero_core_phases": [c.phase for c in nonzero_cores],
            "nonzero_core_lengths": core_lengths,
            "core_count": len(seg.cores),
            "interface_count": len(seg.interfaces),
            "interface_kinds": [i.kind for i in seg.interfaces],
            "interface_kind_counts": seg_summary["interface_kind_counts"],
            "all_interfaces_simple": simple_all,
            "unmatched_cells": seg.unmatched_cells,
            "all_cells_window_identified": seg.all_cells_window_identified,
        },
        "reference_biased_defect": {
            "diff_cells_at_T": diff_cells,
            "span_at_T": span,
            "components_at_T": witness_mod.component_count(d_t, n),
        },
    }


def reclassify_unresolved_entries(
    round11_path: Optional[Path] = None,
    orbit: Optional[core.BackgroundOrbit] = None,
) -> Dict[str, object]:
    """Re-classify the 210 unresolved Round-11 Rule-110 entries exactly."""
    if orbit is None:
        orbit = witness_mod.rule110_ether_orbit()
    if round11_path is None:
        round11_path = repo_root() / RECLASSIFY_CAPS["round11_results_path"]
    raw = round11_path.read_bytes()
    source_sha = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw.decode("utf-8"))
    species = {
        sp["species_id"]: sp
        for sp in data["species_discovery"]["rule110"]["species"]
    }
    entries = data["rule110"]["collision_table"]["entries"]
    unresolved = [e for e in entries if e["outcome_kind"] == "unresolved"]
    caps = dict(RECLASSIFY_CAPS)
    records = []
    hash_totals = {
        "initial_row_sha256": 0,
        "final_row_sha256": 0,
        "spacetime_sha256": 0,
        "defect_spacetime_sha256": 0,
    }
    data_consistency_failures = 0
    for entry in unresolved:
        # data-only consistency check against the derived orbit
        if (
            entry["background"]["words"][0] != orbit.word
            or entry["background"]["p"] != orbit.p
            or entry["background"]["L"] != orbit.L
            or entry["background"]["shift_s"] != orbit.s_raw
        ):
            data_consistency_failures += 1
        recon = reconstruct_entry(entry, species, orbit)
        for k, ok in recon["hash_checks"].items():
            if ok:
                hash_totals[k] += 1
        rec = _interpret_entry(entry, recon, orbit, caps)
        records.append(rec)
    # aggregates
    cause_counts = {label: 0 for label in CAUSE_LABELS}
    pair_cause: Dict[str, Dict[str, int]] = {}
    wall_dist: Dict[str, int] = {}
    nzc_dist: Dict[str, int] = {}
    phase_sequence_counts: Dict[str, int] = {}
    winding_dist: Dict[str, int] = {}
    interface_kind_totals: Dict[str, int] = {}
    simple_interface_entry_dist: Dict[str, int] = {}
    winding_total = 0
    charge_balance_failures = 0
    internal_zero_dist: Dict[str, int] = {}
    nz_segment_count_dist: Dict[str, int] = {}
    distinct_phase_dist: Dict[str, int] = {}
    core_min_robustness: Dict[str, Dict[str, int]] = {
        str(th): {} for th in caps["core_min_robustness_thresholds"]
    }
    for rec in records:
        cause_counts[rec["cause"]] += 1
        pair = "+".join(rec["species_pair"])
        pair_cause.setdefault(pair, {})
        pair_cause[pair][rec["cause"]] = pair_cause[pair].get(rec["cause"], 0) + 1
        wall_dist[str(rec["wall_count"])] = wall_dist.get(str(rec["wall_count"]), 0) + 1
        nzc = rec["segmentation"]["nonzero_core_count"]
        nzc_dist[str(nzc)] = nzc_dist.get(str(nzc), 0) + 1
        seq = tuple(rec["segmentation"]["nonzero_core_phases"])
        phase_sequence_counts[str(seq)] = phase_sequence_counts.get(str(seq), 0) + 1
        w = rec["winding"]
        winding_dist[str(w)] = winding_dist.get(str(w), 0) + 1
        winding_total += w
        if not rec["charge_balance_mod_p"]:
            charge_balance_failures += 1
        for kind, count in rec["segmentation"]["interface_kind_counts"].items():
            interface_kind_totals[kind] = interface_kind_totals.get(kind, 0) + count
        n_simple = rec["segmentation"]["interface_kind_counts"].get("simple", 0)
        simple_interface_entry_dist[str(n_simple)] = (
            simple_interface_entry_dist.get(str(n_simple), 0) + 1
        )
        internal_zero_dist[str(rec["internal_phase0_segment_count"])] = (
            internal_zero_dist.get(str(rec["internal_phase0_segment_count"]), 0) + 1
        )
        nz_segment_count_dist[str(rec["nonzero_segment_count"])] = (
            nz_segment_count_dist.get(str(rec["nonzero_segment_count"]), 0) + 1
        )
        distinct_phase_dist[str(len(rec["distinct_nonzero_phases"]))] = (
            distinct_phase_dist.get(str(len(rec["distinct_nonzero_phases"])), 0) + 1
        )
        for th in caps["core_min_robustness_thresholds"]:
            count = sum(
                1
                for length in rec["segmentation"]["nonzero_core_lengths"]
                if length >= th
            )
            key = str(th)
            core_min_robustness[key][str(count)] = (
                core_min_robustness[key].get(str(count), 0) + 1
            )
    explained_count = sum(
        1 for r in records if r["explained_by_coexisting_phase_domains"]
    )
    explained_pair_counts: Dict[str, int] = {}
    for rec in records:
        if rec["explained_by_coexisting_phase_domains"]:
            key = "+".join(rec["species_pair"])
            explained_pair_counts[key] = explained_pair_counts.get(key, 0) + 1
    wall_le4 = sum(1 for r in records if r["wall_count"] <= 4)
    wall_le8 = sum(1 for r in records if r["wall_count"] <= 8)
    wall_le8_with_core = sum(
        1
        for r in records
        if r["wall_count"] <= 8 and r["segmentation"]["nonzero_core_count"] >= 1
    )
    # deterministic witnesses: first tag in each cause by original order
    witnesses: Dict[str, Dict[str, object]] = {}
    for cause in CAUSE_LABELS:
        matches = [r for r in records if r["cause"] == cause]
        if matches:
            witnesses[cause] = matches[0]
    return {
        "source": {
            "path": RECLASSIFY_CAPS["round11_results_path"],
            "sha256": source_sha,
            "total_rule110_collision_entries": len(entries),
            "unresolved_entries": len(unresolved),
            "data_consistency_failures_vs_derived_ether": data_consistency_failures,
        },
        "caps": caps,
        "hash_authentication": {
            "entries_checked": len(records),
            "hash_matches": hash_totals,
            "all_four_hashes_match_all_entries": all(
                v == len(records) for v in hash_totals.values()
            ),
        },
        "cause_counts": cause_counts,
        "cause_descriptions": CAUSE_DESCRIPTIONS,
        "cause_pair_counts": pair_cause,
        "explained_by_coexisting_phase_domains": {
            "criteria": (
                "final row at T=220 admits an exact cyclic piecewise-vacuum-phase "
                "chain with <= wall_cap_bounded=8 phase transitions (outer ether "
                "phase 0 forced outside the bounding hull of D_T) AND window phase segmentation "
                "(radius 7) shows >= 1 nonzero shifted-phase domain core"
            ),
            "count": explained_count,
            "fraction": f"{explained_count}/{len(records)}",
            "by_species_pair": dict(sorted(explained_pair_counts.items())),
            "nested_counts": {
                "wall_count_le_4": wall_le4,
                "wall_count_le_8": wall_le8,
                "wall_count_le_8_with_nonzero_core": wall_le8_with_core,
                "without_wall_cap_all_entries_exact_piecewise": len(records),
            },
        },
        "distributions": {
            "wall_count": dict(sorted(wall_dist.items(), key=lambda kv: int(kv[0]))),
            "nonzero_core_count": dict(sorted(nzc_dist.items(), key=lambda kv: int(kv[0]))),
            "phase_sequence_of_nonzero_cores": phase_sequence_counts,
            "principal_lift_winding": winding_dist,
            "interface_kind_totals": interface_kind_totals,
            "simple_interface_count_per_entry": simple_interface_entry_dist,
            "internal_phase0_segment_count": internal_zero_dist,
            "nonzero_segment_count": nz_segment_count_dist,
            "distinct_nonzero_phase_count": distinct_phase_dist,
            "core_min_robustness": core_min_robustness,
        },
        "exact_checks": {
            "charge_balance_mod_p_failures": charge_balance_failures,
            "all_entries_charge_balanced_mod_p": charge_balance_failures == 0,
            "principal_lift_winding_total": winding_total,
            "all_entries_hash_authenticated": all(
                v == len(records) for v in hash_totals.values()
            ),
        },
        "witnesses": witnesses,
        "entries": records,
    }
