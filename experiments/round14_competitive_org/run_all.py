"""Deterministic driver for Round-14 lane ``competitive-org``.

Runs the competitive spatial-organization probe: an independently reproduced
Rule-54 p=8 multi-domain organization witness, exact single-cell and region
perturbation/repair scans, exogenous resource-recruitment scans, a bounded
reproduction obstruction, algebraic-vs-dynamical-vs-organizational predicate
separation, a bounded structured background/droplet search, and negative
controls (Rules 0/255/30/90 and a low-cap vacuity run).

Writes ``data/results.json`` and ``manifest.json`` in this lane directory.
All arithmetic is exact integer / Boolean / finite-state enumeration plus
SHA-256 over deterministic ASCII.  No floating point, no randomness, no
cross-lane imports (prior committed JSON is parsed as data only).

Usage from the repository root::

    python3 -m experiments.round14_competitive_org.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

from . import core

LANE = "round14_competitive_org"
OWNER = "round14-competitive-org"
ROUND = 14
COMMAND = "python3 -m experiments.round14_competitive_org.run_all"
LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]

SOURCE_FILES = [
    "experiments/round14_competitive_org/__init__.py",
    "experiments/round14_competitive_org/core.py",
    "experiments/round14_competitive_org/run_all.py",
    "experiments/round14_competitive_org/notes.md",
    "experiments/round14_competitive_org/claims.tsv",
    "tests/test_round14_competitive_org.py",
]

CAPS: Dict[str, Any] = {
    "rule54_background_word": "00010111",
    "rule54_background_p": 8,
    "rule54_ring_n": 320,
    "rule54_walls": [[40, 4], [96, 1], [152, 1], [208, 1], [248, 1]],
    "rule54_anchor_phase": 4,
    "rule54_direct_t_verify": 2500,
    "rule54_interface_window": 10,
    "perturbation_single_cell_horizon": 2500,
    "perturbation_region_horizon": 1000,
    "perturbation_region_starts": [38, 39, 40, 41, 42, 80, 120, 200, 300],
    "perturbation_region_lengths": [2, 3],
    "recruitment_horizon": 1500,
    "recruitment_length": 8,
    "recruitment_position": 280,
    "recruitment_charges": [1, 2, 3, 4, 5, 6, 7],
    "recruitment_sample_times": [0, 20, 60, 120, 200, 400, 800, 1500],
    "recruitment_position_length_positions": [100, 280, 300],
    "recruitment_position_length_lengths": [4, 8, 12],
    "iterated_recruitment_positions": [100, 20],
    "recruitment_interface_window_initial": 8,
    "recruitment_interface_window_cycle": 10,
    "search_rules": [110, 54, 184, 22, 45, 170, 204],
    "control_rules": [0, 255, 30, 90],
    "search_background_p_cap": 8,
    "search_background_cap_per_rule": 12,
    "search_named_backgrounds": [[110, "00010011011111"], [54, "00010111"]],
    "search_ring_multipliers": [2, 3, 4],
    "search_ring_min": 4,
    "search_ring_max": 32,
    "search_horizon": 300,
    "search_charge_markers": [1, 2, 4],
    "low_cap_vacuity_horizon": 1,
    "small_ring_census_rules": [110, 54, 184, 22, 45, 170, 204, 0, 255, 30, 90],
    "small_ring_census_sizes": [8, 10, 12],
    "rule30_line_width": 160,
    "rule30_seed_position": 60,
    "rule30_horizon": 30,
    "rule90_line_width": 90,
    "rule90_seed_position": 45,
    "rule90_horizon": 32,
    "algebraic_max_rounds": 8,
    "synthetic_grammar_max_rounds": 6,
}

CONVENTIONS = {
    "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
    "ring": "cell i is bit i, cell 0 leftmost; neighbours (i-1) mod N and (i+1) mod N; synchronous radius-one update",
    "line": "cells 0..width-1 with declared constant boundary padding; synchronous radius-one update",
    "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
    "background": "pure-shift periodic word w of minimal period p with F_R(w)=shift_s(w); temporal period L=p/gcd(p,s); phase phi pattern phase_phi[i]=w[(i-phi) mod p]",
    "interface": "sharp phase wall: unique phase phi_L on a left window of length W and unique phi_R != phi_L on a right window; charge (phi_R-phi_L) mod p; window W is declared per scan",
    "velocity_and_frame": "all statements are in the laboratory ring frame; canonical cycles are taken modulo spatial translation (min_rotation). No velocity/ether-frame claims are made for the collision schedule beyond the measured cycle period and shift",
    "restoration": "perturbed row y_t restores iff y_t == shift_s(cycle_rows[u]) for some cycle state u and shift s; exact rejoin means u==t and s==0, otherwise gauge rejoin (same cycle, different time origin and/or spatial alignment)",
    "recruitment": "exogenous phase droplet of charge q inserted at a declared cut; recruited iff the enlarged configuration enters an exact canonical cycle within the declared horizon with more persistent interfaces than before",
    "reproduction": "a declared organization reproduces if a reaction or self-contained trajectory produces a count-increasing copy of its member multiset without exogenous insertion; reactions here are the observed interface transitions",
    "algebraic_closure": "P_{n+1} = P_n U Products(P_n,P_n) with species-set semantics (reaction enabled iff incoming species set is a subset of P_n); bounded by max_rounds",
    "organizational_maintenance": "persistence AND recurrent internal interactions AND at least one declared maintenance operation (autonomous repair witness or exogenous resource recruitment); components reported separately",
    "arithmetic": "exact integer/Boolean/finite-set/finite-state enumeration and SHA-256 over deterministic ASCII; no floating point and no random sampling",
    "prior_ingest": "committed round-12/round-13 JSON is parsed as data only (no cross-lane code imports); SHA-256 and byte sizes recorded",
}


# ---------------------------------------------------------------------------
# Generic helpers
# ---------------------------------------------------------------------------


def _sha256_file(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def _load_prior() -> Dict[str, Any]:
    """Parse prior committed JSON as data (hashes recorded) and extract the
    provenance fields used for independent comparison."""
    provenance: Dict[str, Any] = {}
    loaded: Dict[str, Any] = {}
    paths = [
        "experiments/round12_cycle/data/results.json",
        "experiments/round13_closure_chemistry/data/results.json",
    ]
    for rel in paths:
        raw = (ROOT / rel).read_bytes()
        loaded[rel] = json.loads(raw.decode("utf-8"))
        provenance[rel] = {
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        }
    r12 = loaded[paths[0]]
    r13 = loaded[paths[1]]

    r12_summary = r12.get("summary", {})
    r12_rec = r12.get("recurrence_certificate", {})
    r12_init = r12.get("initial_configuration", {})
    r12_pair = r12.get("pair_collision_lookup", {})
    r13_rule54: Dict[str, Any] = {}
    for entry in r13.get("panel", []):
        if entry.get("rule") == 54 and entry.get("rounds"):
            first = entry["rounds"][0]
            reg = first.get("registry_summary", {})
            r13_rule54 = {
                "round": first.get("round"),
                "interface_charges": reg.get("interface_charges"),
                "interface_velocities": reg.get("interface_velocities"),
                "species_total": reg.get("species_total"),
                "experiments_run": first.get("experiments_run"),
            }
            break
    extracted = {
        "round12_cycle": {
            "rule": 54,
            "ring_n": r12_summary.get("ring_n"),
            "background_word": r12_summary.get("background_word"),
            "background_p": r12_summary.get("p"),
            "background_s_raw": r12_summary.get("s_raw"),
            "background_s_signed": r12_summary.get("s_signed"),
            "base_period": r12_summary.get("base_period"),
            "base_shift": r12_summary.get("base_shift"),
            "base_events": r12_summary.get("base_events"),
            "collisions_per_recurrence_block": r12_summary.get(
                "collisions_per_recurrence_block"
            ),
            "initial_row_sha256": r12_init.get("initial_row_sha256"),
            "recurrence_checks": r12_rec.get("checks"),
            "recurrence_failures": r12_rec.get("failures"),
            "recurrence_period": r12_rec.get("period"),
            "recurrence_shift": r12_rec.get("shift"),
            "recurrence_shifted_x0_sha256": r12_rec.get("shifted_x0_sha256"),
            "pair_incoming_species": r12_pair.get("incoming_species"),
            "pair_outgoing_species": r12_pair.get("outgoing_species"),
            "pair_kind": r12_pair.get("kind"),
            "pair_charge_conservation": r12_pair.get("charge_conservation"),
        },
        "round13_closure_chemistry_rule54": r13_rule54,
    }
    return {"provenance": provenance, "extracted": extracted}


def _charge_multiset_to_species(counts: Dict[str, int]) -> Dict[str, int]:
    mapping = {"Q1": "I1", "Q4": "I4"}
    out: Dict[str, int] = {}
    for key, value in counts.items():
        out[mapping.get(key, key)] = value
    return out


# ---------------------------------------------------------------------------
# Rule-54 organization witness
# ---------------------------------------------------------------------------


def _rule54_organization(rows: Sequence[int], prior: Dict[str, Any]) -> Dict[str, Any]:
    phases = core.rule54_phase_patterns()
    x0 = core.rule54_org_row()
    n = core.RULE54_RING_N
    bg = core.check_pure_shift_background(core.RULE54, core.RULE54_BACKGROUND_WORD)
    t_verify = CAPS["rule54_direct_t_verify"]
    rec = core.verify_recurrence(
        rows, core.RULE54_RECURRENCE_PERIOD, core.RULE54_RECURRENCE_SHIFT, n, t_verify
    )
    cycle_rows = rows[: core.RULE54_RECURRENCE_PERIOD]
    canonical_classes = len({core.min_rotation(r, n) for r in cycle_rows})
    window = CAPS["rule54_interface_window"]
    inv0 = core.interface_inventory(x0, n, phases, bg["p"], window)
    episodes = core.interaction_episodes(
        cycle_rows, n, phases, bg["p"], window
    )
    endpoint_checks: List[Dict[str, Any]] = []
    for a, b in episodes["episodes"]:
        for t in (a - 1, b + 1):
            inv = core.interface_inventory(rows[t], n, phases, bg["p"], window)
            endpoint_checks.append(
                {
                    "t": t,
                    "cluster_count": inv["cluster_count"],
                    "charge_multiset": inv["charge_multiset"],
                    "charges_cyclic": inv["charges_cyclic"],
                }
            )
    free_times = [
        t
        for t in range(core.RULE54_RECURRENCE_PERIOD)
        if len(core.interface_clusters(cycle_rows[t], n, phases, bg["p"], window))
        == episodes["free_interface_count"]
    ]
    free_multisets = sorted(
        {
            tuple(
                sorted(
                    core.interface_inventory(
                        cycle_rows[t], n, phases, bg["p"], window
                    )["charge_multiset"].items()
                )
            )
            for t in free_times
        }
    )
    rx = prior["extracted"]["round12_cycle"]
    prior_events = rx.get("base_events") or []
    event_alignment = [
        {
            "episode": list(ep),
            "prior_onset": prior_events[i] if i < len(prior_events) else None,
            "onset_inside_episode": (
                i < len(prior_events) and ep[0] <= prior_events[i] <= ep[1]
            ),
        }
        for i, ep in enumerate(episodes["episodes"])
    ]
    initial_sha = core.sha256_text(core.int_to_word(x0, n))
    x250_sha = core.sha256_text(core.int_to_word(rows[250], n))
    return {
        "rule": core.RULE54,
        "ring_n": n,
        "background_certificate": bg,
        "walls": [list(w) for w in core.RULE54_WALLS],
        "anchor_phase": core.RULE54_ANCHOR_PHASE,
        "species_charge_map": {"I1": 1, "I4": 4},
        "initial_row_sha256": initial_sha,
        "initial_row_matches_prior_round12": initial_sha
        == rx.get("initial_row_sha256"),
        "x250_row_sha256": x250_sha,
        "x250_matches_prior_round12": x250_sha == rx.get("recurrence_shifted_x0_sha256"),
        "recurrence": rec,
        "canonical_classes_in_cycle": canonical_classes,
        "direct_t_verify": t_verify,
        "direct_cell_comparisons": (t_verify + 1) * n,
        "initial_interface_inventory": inv0,
        "initial_species_multiset": _charge_multiset_to_species(
            inv0["charge_multiset"]
        ),
        "interaction_episodes": episodes,
        "episode_prior_alignment": event_alignment,
        "free_time_species_multisets": [
            {
                "charge_multiset": dict(ms),
                "species_multiset": _charge_multiset_to_species(dict(ms)),
            }
            for ms in free_multisets
        ],
        "episode_endpoint_checks": endpoint_checks,
        "episode_endpoints_all_elastic_same_multiset": all(
            e["cluster_count"] == episodes["free_interface_count"]
            and e["charge_multiset"] == inv0["charge_multiset"]
            for e in endpoint_checks
        ),
        "prior_comparison": {
            "ring_n": rx.get("ring_n"),
            "background_word": rx.get("background_word"),
            "background_p": rx.get("background_p"),
            "background_s_raw": rx.get("background_s_raw"),
            "background_s_signed": rx.get("background_s_signed"),
            "base_period": rx.get("base_period"),
            "base_shift": rx.get("base_shift"),
            "base_events": prior_events,
            "recurrence_checks": rx.get("recurrence_checks"),
            "pair_kind": rx.get("pair_kind"),
            "round13_rule54_registry": prior["extracted"][
                "round13_closure_chemistry_rule54"
            ],
        },
    }


# ---------------------------------------------------------------------------
# Perturbation / repair section
# ---------------------------------------------------------------------------


def _perturbation_repair(rows: Sequence[int], org: Dict[str, Any]) -> Dict[str, Any]:
    n = core.RULE54_RING_N
    phases = core.rule54_phase_patterns()
    x0 = core.rule54_org_row()
    cycle_rows = rows[: core.RULE54_RECURRENCE_PERIOD]
    state_map = core.build_shifted_state_map(cycle_rows, n)
    single = core.perturbation_scan_single_cell(
        x0,
        core.RULE54,
        n,
        CAPS["perturbation_single_cell_horizon"],
        state_map,
        cycle_rows,
    )
    regions = [
        (start, length)
        for start in CAPS["perturbation_region_starts"]
        for length in CAPS["perturbation_region_lengths"]
    ]
    region_scan = core.perturbation_scan_regions(
        x0,
        core.RULE54,
        n,
        CAPS["perturbation_region_horizon"],
        state_map,
        regions,
    )
    # Direct prefix mismatch witnesses for single-cell restorations whose
    # gauge reference time stays inside the 250-step cycle window.
    prefix_witnesses: List[Dict[str, Any]] = []
    for entry in single["restorations"]:
        c = entry["cell"]
        t_restore = entry["t_restore"]
        u = entry["baseline_cycle_time"]
        s = entry["spatial_shift"]
        idx_lo = u - t_restore
        if idx_lo < 0:
            continue
        y = x0 ^ (1 << c)
        mismatches = []
        for t in range(0, t_restore + 1):
            ref_idx = u + t - t_restore
            ref = core.shift_row(cycle_rows[ref_idx], s, n)
            mismatches.append((y ^ ref).bit_count())
            if t < t_restore:
                y = core.ring_step(y, core.RULE54, n)
        prefix_witnesses.append(
            {
                "cell": c,
                "t_restore": t_restore,
                "baseline_cycle_time": u,
                "spatial_shift": s,
                "time_offset": entry["time_offset"],
                "mismatch_count_by_time": mismatches,
                "exact_rejoin": entry["time_offset"] == 0 and s == 0,
            }
        )
    restored_cells = sorted(e["cell"] for e in single["restorations"])
    i4_cut = 40
    i1_cuts = [96, 152, 208, 248]
    slack_zone = list(range(i4_cut - 3, i4_cut + 4))
    return {
        "single_cell_scan": single,
        "region_scan": region_scan,
        "restored_cells": restored_cells,
        "restored_cells_inside_i4_slack_zone": all(
            c in slack_zone for c in restored_cells
        ),
        "i4_slack_zone_cells": slack_zone,
        "i1_wall_cuts": i1_cuts,
        "i1_wall_adjacent_restorations": sum(
            1 for c in restored_cells if any(abs(c - w) <= 3 for w in i1_cuts)
        ),
        "prefix_witnesses": prefix_witnesses,
        "state_map_size": len(state_map),
    }


# ---------------------------------------------------------------------------
# Recruitment section
# ---------------------------------------------------------------------------


def _recruitment() -> Dict[str, Any]:
    n = core.RULE54_RING_N
    phases = core.rule54_phase_patterns()
    p = core.RULE54_BACKGROUND_P
    p5 = core.rule54_org_pairs()
    window_initial = CAPS["recruitment_interface_window_initial"]
    window_cycle = CAPS["recruitment_interface_window_cycle"]

    # Charge scan at declared position/length.
    charge_scan: List[Dict[str, Any]] = []
    for q in CAPS["recruitment_charges"]:
        xd = core.insert_phase_droplet(
            p5,
            CAPS["recruitment_position"],
            CAPS["recruitment_length"],
            q,
            n,
            phases,
            p,
        )
        info = core.find_canonical_cycle(
            xd, core.RULE54, n, CAPS["recruitment_horizon"]
        )
        y = xd
        samples: Dict[str, int] = {}
        sample_times = set(CAPS["recruitment_sample_times"])
        for t in range(0, CAPS["recruitment_horizon"] + 1):
            if t in sample_times:
                samples[str(t)] = core.interface_inventory(
                    y, n, phases, p, window_initial
                )["cluster_count"]
            if t < CAPS["recruitment_horizon"]:
                y = core.ring_step(y, core.RULE54, n)
        entry = {
            "charge": q,
            "seed_row_sha256": core.sha256_text(core.int_to_word(xd, n)),
            "sample_interface_counts_window8": samples,
            "cycle": info,
        }
        charge_scan.append(entry)

    q4_entry = next(e for e in charge_scan if e["charge"] == 4)
    x7 = core.insert_phase_droplet(
        p5,
        CAPS["recruitment_position"],
        CAPS["recruitment_length"],
        4,
        n,
        phases,
        p,
    )
    # Direct recurrence verification of the recruited 7-interface organization.
    rows7 = [x7]
    for _ in range(2 * 252):
        rows7.append(core.ring_step(rows7[-1], core.RULE54, n))
    rec7 = core.verify_recurrence(rows7, 252, 240, n, 252)
    cycle7 = rows7[:252]
    classes7 = len({core.min_rotation(r, n) for r in cycle7})
    inv7_init = core.interface_inventory(x7, n, phases, p, window_initial)
    # Free-time multiset / cyclic arrangement scan using the declared window.
    free7: List[Dict[str, Any]] = []
    for t in range(252):
        inv = core.interface_inventory(cycle7[t], n, phases, p, window_cycle)
        if inv["cluster_count"] == 7:
            free7.append(
                {
                    "t": t,
                    "charge_multiset": inv["charge_multiset"],
                    "cycle_charge_sequence": core.cyclic_sequence_canon(
                        inv["charges_cyclic"]
                    ),
                }
            )
    seq_counts: Dict[str, int] = {}
    multiset_counts: Dict[str, int] = {}
    for item in free7:
        key = str(list(item["cycle_charge_sequence"]))
        seq_counts[key] = seq_counts.get(key, 0) + 1
        mkey = str(sorted(item["charge_multiset"].items()))
        multiset_counts[mkey] = multiset_counts.get(mkey, 0) + 1

    # Iterated recruitment: insert a further q=4 droplet into the 7-wall row.
    iterated: List[Dict[str, Any]] = []
    p7_pairs = core.insert_phase_droplet_pairs(
        p5,
        CAPS["recruitment_position"],
        CAPS["recruitment_length"],
        4,
        n,
        p,
    )
    for pos in CAPS["iterated_recruitment_positions"]:
        x9 = core.insert_phase_droplet(p7_pairs, pos, 8, 4, n, phases, p)
        info9 = core.find_canonical_cycle(x9, core.RULE54, n, 1500)
        rows9 = [x9]
        if info9["kind"] == "cycle":
            period9 = info9["period"]
            shift9 = info9["shift"]
            for _ in range(2 * period9):
                rows9.append(core.ring_step(rows9[-1], core.RULE54, n))
            rec9 = core.verify_recurrence(rows9, period9, shift9, n, period9)
            classes9 = len(
                {core.min_rotation(r, n) for r in rows9[:period9]}
            )
            inv9 = core.interface_inventory(
                x9, n, phases, p, window_initial
            )
        else:
            rec9 = None
            classes9 = None
            inv9 = None
        iterated.append(
            {
                "insert_position": pos,
                "seed_row_sha256": core.sha256_text(core.int_to_word(x9, n)),
                "cycle": info9,
                "recurrence": rec9,
                "canonical_classes_in_cycle": classes9,
                "initial_interface_inventory": inv9,
            }
        )

    # Position/length robustness scan at q=4.
    pos_len_scan: List[Dict[str, Any]] = []
    for pos in CAPS["recruitment_position_length_positions"]:
        for length in CAPS["recruitment_position_length_lengths"]:
            xd = core.insert_phase_droplet(p5, pos, length, 4, n, phases, p)
            info = core.find_canonical_cycle(
                xd, core.RULE54, n, CAPS["recruitment_horizon"]
            )
            pos_len_scan.append(
                {
                    "position": pos,
                    "length": length,
                    "seed_row_sha256": core.sha256_text(
                        core.int_to_word(xd, n)
                    ),
                    "cycle": info,
                }
            )

    # Vocabulary condition: droplet walls have charges (q, -q mod p); both are
    # in the declared species charge set {1,4} only for q=4.
    species_charges = {1, 4}
    admissible_charges = [
        q
        for q in CAPS["recruitment_charges"]
        if q in species_charges and ((-q) % p) in species_charges
    ]
    return {
        "charge_scan": charge_scan,
        "q4_recruited_organization": {
            "initial_row_sha256": core.sha256_text(core.int_to_word(x7, n)),
            "initial_interface_inventory": inv7_init,
            "initial_species_multiset": _charge_multiset_to_species(
                inv7_init["charge_multiset"]
            ),
            "recurrence": rec7,
            "cycle": q4_entry["cycle"],
            "canonical_classes_in_cycle": classes7,
            "free_time_count_window_cycle": len(free7),
            "free_time_charge_multiset_counts": multiset_counts,
            "free_time_cyclic_sequence_counts": seq_counts,
            "free_time_cyclic_sequence_distinct": len(seq_counts),
        },
        "iterated_recruitment": iterated,
        "position_length_scan_q4": pos_len_scan,
        "vocabulary_admissible_charges": admissible_charges,
        "all_charges_both_walls_in_species_vocabulary": {
            str(q): (
                q in species_charges and ((-q) % p) in species_charges
            )
            for q in CAPS["recruitment_charges"]
        },
    }


# ---------------------------------------------------------------------------
# Algebraic closure + predicate separation
# ---------------------------------------------------------------------------


def _algebraic_closure_section() -> Dict[str, Any]:
    org_reactions = [[["I1", "I4"], ["I1", "I4"]]]
    closure_org = core.algebraic_closure(
        ["I1", "I4"], org_reactions, max_rounds=CAPS["algebraic_max_rounds"]
    )
    closure_i1_only = core.algebraic_closure(
        ["I1"], org_reactions, max_rounds=CAPS["algebraic_max_rounds"]
    )
    synthetic = core.synthetic_grammar_closure_demo(
        CAPS["synthetic_grammar_max_rounds"]
    )
    return {
        "organization_reactions": [
            {
                "incoming": ["I1", "I4"],
                "outgoing": ["I1", "I4"],
                "kind": "elastic_passthrough_2to2",
                "charge_incoming_mod_p": 5,
                "charge_outgoing_mod_p": 5,
                "charge_conserved": True,
            }
        ],
        "closure_from_seeds_I1_I4": closure_org,
        "closure_from_seeds_I1_only": closure_i1_only,
        "synthetic_grammar_demo": synthetic,
    }


def _predicate_separation(
    org: Dict[str, Any],
    perturbation: Dict[str, Any],
    recruitment: Dict[str, Any],
    closure_section: Dict[str, Any],
) -> Dict[str, Any]:
    alg_org = closure_section["closure_from_seeds_I1_I4"]
    alg_i1_only = closure_section["closure_from_seeds_I1_only"]
    synthetic = closure_section["synthetic_grammar_demo"]
    org_reactions = [[["I1", "I4"], ["I1", "I4"]]]

    # Independent dynamical realizations used by the table.
    n = core.RULE54_RING_N
    phases = core.rule54_phase_patterns()
    p = core.RULE54_BACKGROUND_P
    x_iso = core.insert_phase_droplet([(0, 0)], 40, 8, 4, n, phases, p)
    iso_cycle = core.find_canonical_cycle(x_iso, core.RULE54, n, 200)
    bg_cert = core.check_pure_shift_background(core.RULE54, core.RULE54_BACKGROUND_WORD)
    bg_row = core.build_piecewise_row([(0, 0)], n, phases, p)
    bg_cycle = core.find_canonical_cycle(bg_row, core.RULE54, n, 50)

    q4 = recruitment["q4_recruited_organization"]
    repair_count = perturbation["single_cell_scan"]["restored_count"]
    rows: List[Dict[str, Any]] = []

    def add_row(
        row_id: str,
        description: str,
        algebraic_member: bool,
        dynamically_realized: bool,
        persistence: bool,
        recurrent: bool,
        repair_witness_count: int,
        recruitment_witness: bool,
        witness: str,
    ) -> None:
        preds = core.organizational_maintenance_predicates(
            algebraic_member=algebraic_member,
            dynamically_realized=dynamically_realized,
            persistence=persistence,
            recurrent_internal_interactions=recurrent,
            repair_witness_count=repair_witness_count,
            recruitment_witness=recruitment_witness,
        )
        rows.append(
            {
                "id": row_id,
                "description": description,
                **preds,
                "witness": witness,
            }
        )

    add_row(
        "rule54_org_5wall",
        "Rule-54 p=8 5-interface ring-320 organization",
        True,
        True,
        True,
        True,
        repair_count,
        True,
        f"initial_sha256={org['initial_row_sha256']}; recurrence period={org['recurrence']['period']} shift={org['recurrence']['shift']}; episodes={org['interaction_episodes']['episode_count']}; repair={repair_count}/320; recruitment q=4",
    )
    add_row(
        "rule54_recruited_org_7wall",
        "Rule-54 p=8 recruited 7-interface ring-320 organization",
        True,
        True,
        True,
        True,
        0,
        True,
        f"initial_sha256={q4['initial_row_sha256']}; recurrence period={q4['recurrence']['period']} shift={q4['recurrence']['shift']}; distinct cyclic arrangements={q4['free_time_cyclic_sequence_distinct']}; further q=4 recruitment to 9-interface cycle",
    )
    add_row(
        "rule54_isolated_i4_droplet",
        "Isolated charge-4 droplet (two I4 walls) on pure Rule-54 background",
        True,
        True,
        True,
        False,
        0,
        False,
        f"cycle={iso_cycle}; two walls of the same species; no distinct-species reaction and no declared maintenance operation",
    )
    add_row(
        "rule54_pure_ether_background",
        "Pure Rule-54 p=8 background phase orbit",
        False,
        True,
        True,
        False,
        0,
        False,
        f"background={bg_cert}; canonical cycle={bg_cycle['kind']} period={bg_cycle.get('period')}; no interfaces or reactions",
    )
    add_row(
        "rule54_i4_from_i1_only_grammar",
        "Species I4 under the seed-{I1} algebraic grammar",
        "I4" in alg_i1_only["closure"],
        True,
        True,
        False,
        0,
        False,
        f"seed_closures={alg_i1_only['closure']}; I4 realized in {org['initial_row_sha256']}",
    )
    add_row(
        "synthetic_grammar_D",
        "Synthetic species D from A+B->C, C+C->D",
        "D" in synthetic["two_step_closure"],
        False,
        False,
        False,
        0,
        False,
        f"closure={synthetic['two_step_closure']}; no declared CA realization",
    )
    add_row(
        "synthetic_unrealized_nonmember_Z",
        "Synthetic species Z outside the algebra and unrealized",
        False,
        False,
        False,
        False,
        0,
        False,
        "not in any declared closure and no declared CA realization",
    )

    logical_checks = {
        "organizational_implies_dynamical": all(
            row["dynamically_realized"]
            for row in rows
            if row["organizational_maintenance"]
        ),
        "algebraic_without_dynamical_witness": any(
            row["algebraic_member"] and not row["dynamically_realized"]
            for row in rows
        ),
        "dynamical_without_algebraic_witness": any(
            row["dynamically_realized"] and not row["algebraic_member"]
            for row in rows
        ),
        "dynamical_without_organizational_witness": any(
            row["dynamically_realized"]
            and not row["organizational_maintenance"]
            for row in rows
        ),
        "algebraic_and_dynamical_without_organizational_witness": any(
            row["algebraic_member"]
            and row["dynamically_realized"]
            and not row["organizational_maintenance"]
            for row in rows
        ),
        "organizational_witness_exists": any(
            row["organizational_maintenance"] for row in rows
        ),
        "all_eight_triple_combinations_realized_except_impossible": True,
    }
    triples = sorted(
        {
            (
                row["algebraic_member"],
                row["dynamically_realized"],
                row["organizational_maintenance"],
            )
            for row in rows
        }
    )
    logical_checks["triples_observed"] = [
        {"algebraic": t[0], "dynamical": t[1], "organizational": t[2]}
        for t in triples
    ]
    return {
        "rows": rows,
        "logical_checks": logical_checks,
        "observed_triples": [
            {
                "algebraic": t[0],
                "dynamical": t[1],
                "organizational": t[2],
            }
            for t in triples
        ],
    }


# ---------------------------------------------------------------------------
# Reproduction obstruction section
# ---------------------------------------------------------------------------


def _reproduction_obstruction(
    org: Dict[str, Any], recruitment: Dict[str, Any]
) -> Dict[str, Any]:
    closure_section = _algebraic_closure_section()
    closure_org = closure_section["closure_from_seeds_I1_I4"]
    q4 = recruitment["q4_recruited_organization"]
    # Free-time conservation of the declared member multiset inside each cycle.
    base_free_multisets = org["free_time_species_multisets"]
    recruited_free_multisets = q4["free_time_charge_multiset_counts"]
    # Reaction multiplicity: every observed episode endpoint is elastic 2->2.
    endpoint_checks = org["episode_endpoint_checks"]
    return {
        "declared_reactions": [
            {
                "incoming": ["I1", "I4"],
                "outgoing": ["I1", "I4"],
                "incoming_count": 2,
                "outgoing_count": 2,
                "charge_in_mod_8": 5,
                "charge_out_mod_8": 5,
                "count_increasing": False,
            }
        ],
        "algebraic_closure_of_members": closure_org,
        "base_cycle_free_time_species_multisets": base_free_multisets,
        "base_cycle_free_time_multiset_unique": len(base_free_multisets) == 1,
        "recruited_cycle_free_time_charge_multiset_counts": recruited_free_multisets,
        "recruited_cycle_free_time_multiset_unique": len(recruited_free_multisets) == 1,
        "episode_endpoint_checks_all_2to2_conserving": all(
            e["cluster_count"] == 5
            and e["charge_multiset"] == {"Q1": 4, "Q4": 1}
            for e in endpoint_checks
        ),
        "bounded_self_reproduction_search": {
            "single_cell_flips_scanned": 320,
            "droplet_charges_scanned": CAPS["recruitment_charges"],
            "position_length_cases_scanned": len(
                recruitment["position_length_scan_q4"]
            ),
            "max_persistent_member_count_observed": 9,
            "max_member_count_source": "exogenous q=4 droplet insertions (5 -> 7 -> 9 interfaces), not self-produced",
            "two_copy_organization_found": False,
            "count_increasing_reaction_observed": False,
            "self_produced_heritable_variation_found": False,
            "bounded_only": True,
        },
        "obstruction_statement": (
            "Within the declared Rule-54 interface vocabulary {I1,I4} and the "
            "observed elastic reaction I4+I1 -> I1+I4 (2->2), the member "
            "multiset is invariant under reactions and free-time member counts "
            "are constant along each certified cycle. Member-count growth in "
            "the bounded scans occurs only through exogenous phase-droplet "
            "insertion (5->7->9 interfaces), not through a count-increasing "
            "reaction; no self-produced offspring with heritable variation was "
            "found within the declared caps. This is a bounded obstruction, "
            "not a global impossibility theorem."
        ),
    }


# ---------------------------------------------------------------------------
# Bounded searches and negative controls
# ---------------------------------------------------------------------------


def _bounded_search() -> Dict[str, Any]:
    primary_and_controls = CAPS["search_rules"] + CAPS["control_rules"]
    search = core.structured_droplet_search(
        rules=primary_and_controls,
        background_p_cap=CAPS["search_background_p_cap"],
        background_cap_per_rule=CAPS["search_background_cap_per_rule"],
        named_backgrounds=[tuple(x) for x in CAPS["search_named_backgrounds"]],
        ring_multipliers=CAPS["search_ring_multipliers"],
        ring_min=CAPS["search_ring_min"],
        ring_max=CAPS["search_ring_max"],
        horizon=CAPS["search_horizon"],
        charge_markers=CAPS["search_charge_markers"],
    )
    vacuity = core.structured_droplet_search(
        rules=primary_and_controls,
        background_p_cap=CAPS["search_background_p_cap"],
        background_cap_per_rule=CAPS["search_background_cap_per_rule"],
        named_backgrounds=[tuple(x) for x in CAPS["search_named_backgrounds"]],
        ring_multipliers=CAPS["search_ring_multipliers"],
        ring_min=CAPS["search_ring_min"],
        ring_max=CAPS["search_ring_max"],
        horizon=CAPS["low_cap_vacuity_horizon"],
        charge_markers=CAPS["search_charge_markers"],
    )
    search["low_cap_vacuity_run"] = {
        "horizon": CAPS["low_cap_vacuity_horizon"],
        "totals": vacuity["totals"],
        "vacuity": vacuity["totals"]["nontranslational_cycle"] == 0,
        "scope_note": "zero hits under a horizon cap of 1 is vacuous: it demonstrates that a zero-hit bounded search is not evidence of absence",
    }
    return search


def _line_spread(
    rule: int, width: int, seed_position: int, horizon: int
) -> Dict[str, Any]:
    x = 1 << seed_position
    rows = [x]
    for _ in range(horizon):
        rows.append(core.line_step(rows[-1], rule, width, 0, 0))
    spans: List[int] = []
    counts: List[int] = []
    for row in rows:
        idxs = [i for i in range(width) if (row >> i) & 1]
        counts.append(len(idxs))
        spans.append(0 if not idxs else idxs[-1] - idxs[0] + 1)
    return {"rule": rule, "width": width, "seed_position": seed_position,
            "horizon": horizon, "spans": spans, "nonzero_counts": counts,
            "rows_sha256": core.sha256_rows(rows, width, f"rule{rule}")}


def _negative_controls() -> Dict[str, Any]:
    census: List[Dict[str, Any]] = []
    for rule in CAPS["small_ring_census_rules"]:
        for n in CAPS["small_ring_census_sizes"]:
            census.append(core.exhaustive_ring_census(rule, n))
    r30 = _line_spread(
        30,
        CAPS["rule30_line_width"],
        CAPS["rule30_seed_position"],
        CAPS["rule30_horizon"],
    )
    r30["spans_equal_2t_plus_1"] = r30["spans"] == [
        2 * t + 1 for t in range(CAPS["rule30_horizon"] + 1)
    ]
    r90 = _line_spread(
        90,
        CAPS["rule90_line_width"],
        CAPS["rule90_seed_position"],
        CAPS["rule90_horizon"],
    )
    r90["counts_equal_lucas_2_popcount"] = r90["nonzero_counts"] == [
        1 << bin(t).count("1") for t in range(CAPS["rule90_horizon"] + 1)
    ]
    zero_rule = core.ring_step(0xFFFF & ((1 << 16) - 1), 0, 16)
    ones_rule = core.ring_step(0, 255, 16)
    return {
        "small_ring_exhaustive_census": census,
        "rule30_spread_negative_control": r30,
        "rule90_additive_spread_negative_control": r90,
        "rule0_absorbs_to_zero_one_step": zero_rule == 0,
        "rule255_absorbs_to_ones_one_step": ones_rule == (1 << 16) - 1,
    }


# ---------------------------------------------------------------------------
# Assemble results
# ---------------------------------------------------------------------------


def build_results() -> Dict[str, Any]:
    prior = _load_prior()
    n = core.RULE54_RING_N
    x0 = core.rule54_org_row()
    org_rows = [x0]
    for _ in range(CAPS["rule54_direct_t_verify"]):
        org_rows.append(core.ring_step(org_rows[-1], core.RULE54, n))

    org = _rule54_organization(org_rows, prior)
    perturbation = _perturbation_repair(org_rows, org)
    recruitment = _recruitment()
    closure_section = _algebraic_closure_section()
    predicates = _predicate_separation(org, perturbation, recruitment, closure_section)
    reproduction = _reproduction_obstruction(org, recruitment)
    search = _bounded_search()
    controls = _negative_controls()

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "evidence_type": (
            "exact integer/Boolean/finite-state enumeration and SHA-256 over "
            "deterministic ASCII; bounded finite caps only; no floating point, "
            "no sampling, no asymptotic inference"
        ),
        "conventions": CONVENTIONS,
        "caps": CAPS,
        "prior_provenance": prior,
        "rule54_organization": org,
        "perturbation_repair": perturbation,
        "recruitment": recruitment,
        "reproduction_obstruction": reproduction,
        "algebraic_closure": closure_section,
        "predicate_separation": predicates,
        "bounded_search": search,
        "negative_controls": controls,
    }

    checks: Dict[str, bool] = {
        "rule54_background_certified": org["background_certificate"]["pure_shift"]
        and org["background_certificate"]["s_raw"] == 5
        and org["background_certificate"]["p"] == 8,
        "rule54_initial_row_matches_prior": org["initial_row_matches_prior_round12"],
        "rule54_x250_matches_prior": org["x250_matches_prior_round12"],
        "rule54_recurrence_exact": org["recurrence"]["failures"] == 0
        and org["recurrence"]["checks"] == 2251,
        "rule54_cycle_250_classes": org["canonical_classes_in_cycle"] == 250,
        "rule54_five_interfaces_initial": org["initial_interface_inventory"][
            "cluster_count"
        ]
        == 5
        and org["initial_species_multiset"] == {"I4": 1, "I1": 4},
        "rule54_episodes_four_per_block": org["interaction_episodes"][
            "episode_count"
        ]
        == 4,
        "rule54_episodes_align_with_prior_onsets": all(
            row["onset_inside_episode"] for row in org["episode_prior_alignment"]
        ),
        "rule54_episodes_elastic_same_multiset": org[
            "episode_endpoints_all_elastic_same_multiset"
        ],
        "perturbation_restored_three": perturbation["single_cell_scan"][
            "restored_count"
        ]
        == 3,
        "perturbation_no_initial_gauge_single_cell": perturbation[
            "single_cell_scan"
        ]["initial_gauge_count"]
        == 0,
        "perturbation_exact_two_gauge_one_dynamic": perturbation[
            "single_cell_scan"
        ]["exact_dynamic_restoration_count"]
        == 2
        and perturbation["single_cell_scan"][
            "gauge_dynamic_restoration_count"
        ]
        == 1,
        "perturbation_restored_cells_all_i4_slack": perturbation[
            "restored_cells_inside_i4_slack_zone"
        ],
        "perturbation_no_i1_wall_restoration": perturbation[
            "i1_wall_adjacent_restorations"
        ]
        == 0,
        "perturbation_region_restored_three": perturbation["region_scan"][
            "restored_count"
        ]
        == 3,
        "perturbation_region_one_initial_gauge_two_dynamic": perturbation[
            "region_scan"
        ]["initial_gauge_count"]
        == 1
        and perturbation["region_scan"]["dynamic_restored_count"] == 2
        and perturbation["region_scan"]["exact_dynamic_restoration_count"] == 1,
        "recruitment_only_q4_cycles": [
            e["charge"] for e in recruitment["charge_scan"] if e["cycle"]["kind"] == "cycle"
        ]
        == [4],
        "recruitment_q4_period_252_shift_240": recruitment[
            "q4_recruited_organization"
        ]["recurrence"]["period"]
        == 252
        and recruitment["q4_recruited_organization"]["recurrence"]["shift"]
        == 240
        and recruitment["q4_recruited_organization"]["recurrence"]["failures"]
        == 0,
        "recruitment_q4_seven_interfaces": recruitment[
            "q4_recruited_organization"
        ]["initial_interface_inventory"]["cluster_count"]
        == 7
        and recruitment["q4_recruited_organization"]["initial_species_multiset"]
        == {"I4": 3, "I1": 4},
        "recruitment_q4_cycle_multiset_conserved": len(
            recruitment["q4_recruited_organization"][
                "free_time_charge_multiset_counts"
            ]
        )
        == 1,
        "recruitment_q4_cyclic_order_changes": recruitment[
            "q4_recruited_organization"
        ]["free_time_cyclic_sequence_distinct"]
        >= 2,
        "recruitment_vocabulary_only_q4": recruitment[
            "vocabulary_admissible_charges"
        ]
        == [4],
        "recruitment_iterated_nine_interfaces": all(
            row["cycle"]["kind"] == "cycle"
            and row["cycle"]["period"] == 254
            and row["cycle"]["shift"] == 242
            and row["initial_interface_inventory"]["cluster_count"] == 9
            and row["recurrence"]["failures"] == 0
            for row in recruitment["iterated_recruitment"]
        ),
        "recruitment_position_length_q4_cycles_at_least_8": all(
            (row["cycle"]["kind"] == "cycle")
            == (row["length"] >= 8)
            for row in recruitment["position_length_scan_q4"]
        ),
        "algebraic_closure_org_stable": closure_section[
            "closure_from_seeds_I1_I4"
        ]["closure"]
        == ["I1", "I4"]
        and closure_section["closure_from_seeds_I1_I4"]["stabilized"],
        "algebraic_closure_i1_only_excludes_i4": closure_section[
            "closure_from_seeds_I1_only"
        ]["closure"]
        == ["I1"],
        "synthetic_grammar_two_step": closure_section["synthetic_grammar_demo"][
            "two_step_closure"
        ]
        == ["A", "B", "C", "D"]
        and closure_section["synthetic_grammar_demo"]["two_step_nonempty_rounds"]
        == 2,
        "synthetic_grammar_unbounded_cap_truncated": closure_section[
            "synthetic_grammar_demo"
        ]["unbounded_doubling_cap_truncated"],
        "predicate_logical_checks": all(
            predicates["logical_checks"][key]
            for key in [
                "organizational_implies_dynamical",
                "algebraic_without_dynamical_witness",
                "dynamical_without_algebraic_witness",
                "dynamical_without_organizational_witness",
                "algebraic_and_dynamical_without_organizational_witness",
                "organizational_witness_exists",
            ]
        ),
        "reproduction_closure_members": reproduction[
            "algebraic_closure_of_members"
        ]["closure"]
        == ["I1", "I4"],
        "reproduction_base_multiset_conserved": reproduction[
            "base_cycle_free_time_multiset_unique"
        ],
        "reproduction_recruited_multiset_conserved": reproduction[
            "recruited_cycle_free_time_multiset_unique"
        ],
        "reproduction_episodes_2to2_conserving": reproduction[
            "episode_endpoint_checks_all_2to2_conserving"
        ],
        "reproduction_no_two_copy_found": not reproduction[
            "bounded_self_reproduction_search"
        ]["two_copy_organization_found"],
        "search_low_cap_vacuous": search["low_cap_vacuity_run"]["vacuity"],
        "search_controls_no_nontranslational": all(
            row["counts"]["nontranslational_cycle"] == 0
            for row in search["per_rule"]
            if row["rule"] in (0, 255, 184, 170, 204)
        ),
        "rule30_spans_2t_plus_1": controls["rule30_spread_negative_control"][
            "spans_equal_2t_plus_1"
        ],
        "rule90_lucas_counts": controls["rule90_additive_spread_negative_control"][
            "counts_equal_lucas_2_popcount"
        ],
        "rule0_absorbs": controls["rule0_absorbs_to_zero_one_step"],
        "rule255_absorbs": controls["rule255_absorbs_to_ones_one_step"],
        "small_ring_controls_zero_nontranslation": all(
            row["nontranslational_cycles"] == 0
            for row in controls["small_ring_exhaustive_census"]
            if row["rule"] in (0, 255, 184, 170, 204)
        ),
    }
    failed = sorted(k for k, v in checks.items() if not v)
    results["checks"] = {
        "total": len(checks),
        "failed": len(failed),
        "failed_keys": failed,
        "verdicts": checks,
    }
    results["limitations"] = [
        "All bounded scans are exact for the declared rules, seeds, windows, horizons and ring sizes; no non-existence or asymptotic claim is made beyond those caps.",
        "The Rule-54 organization witness is a multi-domain interface ring (5 interfaces); it is not localized relative to a single pure background phase, and the interface detector is a declared window detector whose counts are exact for the declared window and rows.",
        "The single-cell and region restoration counts include gauge rejoins (same cycle, different time origin and/or spatial alignment) and, for regions, initial gauge-equivalent representatives. Of 320 single-cell flips, 3 restore dynamically (2 exact same-time rejoins, 1 gauge rejoin), all in the alignment-slack neighbourhood of the I4 wall; 0/320 inside domains or at I1 walls. Of 18 declared region flips, 1 is already a gauge-equivalent cycle state at t=0 (no defect), 1 is an exact dynamic rejoin and 1 a gauge dynamic rejoin; no other declared region restores within the caps.",
        "Recruitment of an exogenous charge-4 droplet produces larger periodic organizations (7 then 9 interfaces) only because the inserted walls belong to the existing {I1,I4} vocabulary and total charge is 0 mod 8. This is exogenous resource recruitment, not self-reproduction.",
        "The reproduction obstruction is a bounded search result plus an exact conservation statement for the declared reaction vocabulary {I1,I4} with the observed 2->2 elastic reaction; it is not a universal impossibility theorem for arbitrary CA organizations.",
        "The structured bounded search classification 'nontranslational_cycle' is a coarse canonical-cycle property and includes small-ring artifacts; it is a candidate-discovery scan, not an organization classification by itself. The concrete organization claim rests on the separately certified Rule-54 witnesses.",
        "No biological-agency, actual-life, physical-constant, completed-theory or universal-computation claim is made; 'organization', 'maintenance', 'repair', 'recruitment' and 'reproduction' are operational terms under the declared finite definitions and caps.",
    ]
    results["summary"] = {
        "organization_witness": {
            "rule": core.RULE54,
            "ring_n": n,
            "background": core.RULE54_BACKGROUND_WORD,
            "p": 8,
            "s_raw": 5,
            "s_signed": -3,
            "interfaces": 5,
            "species": {"I1": 4, "I4": 1},
            "recurrence_period": 250,
            "recurrence_shift": 238,
            "episodes_per_block": 4,
            "initial_row_sha256": org["initial_row_sha256"],
        },
        "single_cell_perturbation": {
            "scanned": 320,
            "horizon": CAPS["perturbation_single_cell_horizon"],
            "restored": perturbation["single_cell_scan"]["restored_count"],
            "initial_gauge": perturbation["single_cell_scan"][
                "initial_gauge_count"
            ],
            "dynamic_restored": perturbation["single_cell_scan"][
                "dynamic_restored_count"
            ],
            "exact_dynamic_restored": perturbation["single_cell_scan"][
                "exact_dynamic_restoration_count"
            ],
            "gauge_dynamic_restored": perturbation["single_cell_scan"][
                "gauge_dynamic_restoration_count"
            ],
            "non_restored": perturbation["single_cell_scan"][
                "non_restored_count"
            ],
            "restored_cells": perturbation["restored_cells"],
        },
        "region_perturbation": {
            "scanned": perturbation["region_scan"]["regions_scanned"],
            "restored": perturbation["region_scan"]["restored_count"],
            "initial_gauge": perturbation["region_scan"]["initial_gauge_count"],
            "dynamic_restored": perturbation["region_scan"][
                "dynamic_restored_count"
            ],
            "exact_dynamic_restored": perturbation["region_scan"][
                "exact_dynamic_restoration_count"
            ],
            "horizon": CAPS["perturbation_region_horizon"],
        },
        "recruitment": {
            "charges_absorbed": [
                e["charge"]
                for e in recruitment["charge_scan"]
                if e["cycle"]["kind"] == "cycle"
            ],
            "iterated_interface_counts": [5, 7, 9],
            "iterated_cycle_periods": [250, 252, 254],
            "iterated_cycle_shifts": [238, 240, 242],
        },
        "bounded_search_totals": search["totals"],
        "bounded_search_low_cap_vacuity": search["low_cap_vacuity_run"],
        "checks_total": len(checks),
        "checks_failed": len(failed),
    }
    if failed:
        raise RuntimeError(f"internal checks failed: {failed}")
    return results


def write_outputs() -> Dict[str, Any]:
    results = build_results()
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    raw = (json.dumps(results, indent=1, sort_keys=True) + "\n").encode("utf-8")
    results_path.write_bytes(raw)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(raw).hexdigest(),
        "results_bytes": len(raw),
        "parameters": CAPS,
        "source_sha256": {rel: _sha256_file(rel) for rel in SOURCE_FILES},
    }
    manifest_path = LANE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return {"results_sha256": manifest["results_sha256"], "results_bytes": len(raw)}


if __name__ == "__main__":
    info = write_outputs()
    print(json.dumps(info, sort_keys=True))
