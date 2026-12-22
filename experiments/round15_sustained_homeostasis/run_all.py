"""Deterministic driver for Round-15 lane ``sustained-homeostasis``.

Writes ``data/results.json`` and ``manifest.json``.  Run from repo root:

    python3 -m experiments.round15_sustained_homeostasis.run_all
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from experiments.round15_sustained_homeostasis import core

COMMAND = "python3 -m experiments.round15_sustained_homeostasis.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round15_sustained_homeostasis.py"
LANE = "round15_sustained_homeostasis"
OWNER = "round15-sustained-homeostasis"
ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = ROOT / "experiments" / "round15_sustained_homeostasis"

SOURCE_FILES = [
    "experiments/round15_sustained_homeostasis/__init__.py",
    "experiments/round15_sustained_homeostasis/core.py",
    "experiments/round15_sustained_homeostasis/run_all.py",
    "experiments/round15_sustained_homeostasis/notes.md",
    "experiments/round15_sustained_homeostasis/claims.tsv",
    "tests/test_round15_sustained_homeostasis.py",
]

PRIOR_FILES = [
    "experiments/round15_rule54_thermostat/data/results.json",
    "experiments/round15_rule54_thermostat/manifest.json",
    "experiments/round15_competitive_thermostat/data/results.json",
    "experiments/round15_competitive_thermostat/manifest.json",
    "experiments/round14_competitive_hunt/data/results.json",
]

CAPS: Dict[str, Any] = {
    "construct": {
        "states": 4,
        "radius": 3,
        "window_cells": 7,
        "setpoint_length": 3,
        "background": "all-zero; spatial period p=1; raw/signed s=0; temporal L=1",
        "primary_ring_n": 24,
        "ring_scaling": [16, 24, 32, 40],
        "block_start_rule": "n//3",
        "schedule_period": core.SCHEDULE_PERIOD,
        "event_patch_range": list(core.EVENT_PATCH_RANGE),
        "horizon": 100000,
        "t_verify": 2500,
        "excess_control_horizon": 100000,
        "out_of_target_horizon": 100,
        "spot_times": [
            25000, 25002, 25005, 25010, 25014, 25018, 25028,
            25040, 25045, 25049, 50000, 75000, 99999, 100000,
        ],
    },
    "rule54": {
        "rule": 54,
        "ring_n": 80,
        "background_words": list(core.BACKGROUND_WORDS),
        "background_spatial_period": core.BACKGROUND_P,
        "background_temporal_period": core.BACKGROUND_L,
        "pure_shift_applicable": False,
        "safe_anchor_margin": core.SAFE_MARGIN,
        "cycle_cap": core.DEFAULT_CYCLE_CAP,
        "region_horizon": 300,
        "region_lengths": [1, 2, 3, 4, 5, 6, 7, 8],
        "region_phase": 0,
        "repeated_supply_sequences": [["M"], ["P"], ["M", "P"]],
        "component_deletion_horizon": 300,
        "stepper_rules": [54, 110, 184, 30, 90, 0, 255],
        "stepper_widths": [1, 2, 3, 4, 5],
    },
}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_json(rel: str) -> Dict[str, Any]:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Prior Stage-A provenance and read-only extracts
# ---------------------------------------------------------------------------

def prior_provenance() -> Dict[str, Any]:
    files = {}
    for rel in PRIOR_FILES:
        p = ROOT / rel
        files[rel] = {
            "sha256": _sha256_file(p),
            "bytes": p.stat().st_size,
        }
    rule54 = _load_json(PRIOR_FILES[0])
    comp = _load_json(PRIOR_FILES[2])
    r14 = _load_json(PRIOR_FILES[4])
    sp = rule54["sustained_fluctuations"]["scheduled_protocols"]
    scheduled = {}
    for name, rec in sp.items():
        scheduled[name] = {
            k: rec[k]
            for k in (
                "rounds_requested",
                "rounds",
                "all_rounds_raw_ok",
                "all_rounds_framed_ok",
                "externally_imposed_schedule",
                "endogenous_feedback",
                "total_recovery_steps",
                "trajectory_sha256",
            )
            if k in rec
        }
    extract = {
        "rule54_thermostat": {
            "lane": rule54["lane"],
            "background": {
                k: rule54["background"][k]
                for k in (
                    "background_checks",
                    "period_checks",
                    "background_failures",
                    "minimal_spatial_period_4",
                    "F_of_1000",
                    "pure_shift_applicable",
                    "pure_shift_s",
                )
            },
            "A4_witness": rule54["baseline_reproduction"]["A4_witness"],
            "stepper_verification": rule54["stepper_verification"],
            "catalog_orders_reproduced": rule54["baseline_reproduction"][
                "catalog_orders_reproduced"
            ],
            "uptake_safe_totals": rule54["uptake_safe_anchors_by_phase"][
                "totals"
            ],
            "uptake_A4_rows": {
                str(r["phase"]): {
                    "M": r["species"]["M"]["n_safe_anchors"],
                    "P": r["species"]["P"]["n_safe_anchors"],
                }
                for r in rule54["uptake_safe_anchors_by_phase"]["rows"]
                if r["order"] == 4
            },
            "overgrowth_repeated_safe_supply": [
                {
                    k: rec[k]
                    for k in (
                        "species_sequence",
                        "rounds_completed",
                        "final_order",
                        "total_evolution_steps",
                        "cell_step_cost",
                        "resource_uptake_events",
                        "trajectory_sha256",
                    )
                }
                for rec in rule54["overgrowth"]["repeated_safe_supply"]
            ],
            "component_deletion_totals": rule54["autonomous_restoration"][
                "component_deletion_totals"
            ],
            "component_deletion_A5_rows": [
                {
                    "phase": r["phase"],
                    "raw_orbit_restored_count": r["raw_orbit_restored_count"],
                    "framed_aligned_restored_count": r[
                        "framed_aligned_restored_count"
                    ],
                    "restored_component_indices": r[
                        "restored_component_indices"
                    ],
                    "raw_restored_steps": r["raw_restored_steps"],
                }
                for r in rule54["autonomous_restoration"][
                    "component_deletion_table"
                ]
                if r["order"] == 5
            ],
            "region_scan_A4_phase0": {
                str(r["length"]): r["raw_orbit_restored_count"]
                for r in rule54["autonomous_restoration"]["region_scan"]
                if r["order"] == 4 and r["phase"] == 0
            },
            "sustained_protocols": scheduled,
            "no_resource_persistence": rule54["sustained_fluctuations"][
                "no_resource_persistence"
            ],
            "verdict_note": rule54["sustained_fluctuations"]["note"],
        },
        "competitive_thermostat": {
            "lane": comp["lane"],
            "background": {
                k: comp["rule54"]["background"][k]
                for k in (
                    "background_checks",
                    "period_checks",
                    "F_of_1000",
                    "pure_shift_applicable",
                    "pure_shift_s",
                )
            },
            "stepper_verification": comp["rule54"]["stepper_verification"],
            "unconditioned_uptake_totals": comp["rule54"][
                "unconditioned_uptake_phase_scan"
            ]["totals"],
            "fixed_channel_supply": {
                sp: {
                    "outcome_labels": comp["rule54"]["fixed_channel_supply"][sp][
                        "outcome_labels"
                    ],
                    "order_sequence": comp["rule54"]["fixed_channel_supply"][sp][
                        "order_sequence"
                    ],
                    "strictly_increasing_order": comp["rule54"][
                        "fixed_channel_supply"
                    ][sp]["strictly_increasing_order"],
                    "refusal_or_same_order_events": comp["rule54"][
                        "fixed_channel_supply"
                    ][sp]["refusal_or_same_order_events"],
                }
                for sp in ("M", "P")
            },
            "localized_refusal_scan_totals": comp["rule54"][
                "localized_refusal_scan"
            ]["totals"],
            "component_damage_phase0_totals": comp["rule54"][
                "component_damage"
            ]["phase0_totals"],
            "construct_primitive": comp["construct"]["primitive_checks"],
            "construct_property1_summary": comp["construct"][
                "property_1_state_conditioned_uptake"
            ]["summary"],
            "construct_property4": comp["construct"][
                "property_4_fluctuation_persistence"
            ],
        },
        "round14_competitive_hunt": {
            "lane": r14["lane"],
            "organization_witness_A4": {
                k: r14["organization_witness_A4"][k]
                for k in (
                    "cycle_rows_sha256",
                    "cycle_key_sha256",
                    "component_counts",
                    "defect_counts",
                    "period",
                    "cycle_start_t",
                )
            },
        },
    }
    return {"files": files, "extracted_read_only": extract}


# ---------------------------------------------------------------------------
# Rule-54 independent reproduction and obstruction
# ---------------------------------------------------------------------------

def _repeat_safe_supply(step, n: int, seq: List[str], max_rounds: int = 40):
    order = 4
    cyc, _ = core.build_domain_cycle(n, order)[:2]
    state = cyc[0]
    t = 0
    rounds = 0
    total_steps = 0
    traj = [state]
    rec = []
    while rounds < max_rounds:
        sp = seq[rounds % len(seq)]
        anchors = core.safe_anchors(state, n, t, sp, core.SAFE_MARGIN)
        if not anchors:
            break
        m = anchors[0]
        y = core.inject(state, n, t, sp, m)
        cyy, sty, _ = core.cycle_of(step, y, core.DEFAULT_CYCLE_CAP)
        if cyy is None:
            break
        dcyc, _, _ = core.build_domain_cycle(n, order + 1)
        if core.cycle_key(cyy, n) != core.cycle_key(dcyc, n):
            break
        dt = sty
        cur = y
        for _ in range(dt):
            traj.append(cur)
            cur = step(cur)
        traj.append(cur)
        total_steps += dt
        rec.append(
            {
                "to_order": order + 1,
                "species": sp,
                "safe_anchor": m,
                "hit_steps": dt,
            }
        )
        order += 1
        rounds += 1
        cc, _ = core.build_domain_cycle(n, order)[:2]
        state = cc[0]
        t = 0
        traj.append(state)
    traj_sha = hashlib.sha256(
        "\n".join(core.int_to_word(x, n) for x in traj).encode("ascii")
    ).hexdigest()
    return {
        "species_sequence": seq,
        "rounds_completed": rounds,
        "final_order": order,
        "total_evolution_steps": total_steps,
        "cell_step_cost": total_steps * n,
        "trajectory_sha256": traj_sha,
        "rounds_sample": rec[:5],
    }


def rule54_independent(prior: Dict[str, Any]) -> Dict[str, Any]:
    n = core.PRIMARY_N
    step = core.make_stepper(core.RULE54, n)
    bg = core.background_verification(n)
    stepper = core.verify_eca_stepper(CAPS["rule54"]["stepper_rules"], CAPS["rule54"]["stepper_widths"])

    cy4, st4, p4 = core.build_domain_cycle(n, 4)
    cy5, st5, p5 = core.build_domain_cycle(n, 5)
    a4 = {
        "cycle_rows_sha256": core.rows_sha256(cy4, n),
        "cycle_key_sha256": core.cycle_key_sha256(core.cycle_key(cy4, n), n),
        "component_counts": [
            len(core.defect_components(r, n, st4 + j))
            for j, r in enumerate(cy4)
        ],
        "defect_counts": [
            len(core.defect_cells(r, n, st4 + j)) for j, r in enumerate(cy4)
        ],
        "period": len(cy4),
        "cycle_start_t": st4,
    }
    a5_key = core.cycle_key(cy5, n)

    # Safe-anchor uptake on A4, all phases and species.
    uptake = {}
    total_trials = 0
    total_hits = 0
    for phase in range(4):
        x = cy4[phase]
        t = st4 + phase
        row = {}
        for sp in ("M", "P"):
            anchors = core.safe_anchors(x, n, t, sp, core.SAFE_MARGIN)
            hits = 0
            for m in anchors:
                y = core.inject(x, n, t, sp, m)
                cyy, _, _ = core.cycle_of(step, y, core.DEFAULT_CYCLE_CAP)
                if cyy is not None and core.cycle_key(cyy, n) == a5_key:
                    hits += 1
            row[sp] = {"n_safe_anchors": len(anchors), "hits_A5": hits}
            total_trials += len(anchors)
            total_hits += hits
        uptake[str(phase)] = row

    # Repeated safe supply reproduction (externally imposed).
    repeated = [
        _repeat_safe_supply(step, n, seq) for seq in CAPS["rule54"]["repeated_supply_sequences"]
    ]

    # A4 phase-0 region flip restoration counts.
    orb4 = core.orbit_rotations(cy4, n)
    region = {}
    for length in CAPS["rule54"]["region_lengths"]:
        count = 0
        for start in range(n):
            mask = 0
            for j in range(length):
                mask ^= 1 << ((start + j) % n)
            if core.first_orbit_hit(step, cy4[0] ^ mask, orb4, CAPS["rule54"]["region_horizon"]) is not None:
                count += 1
        region[str(length)] = count

    # A5 component deletion per-phase restoration.
    orb5 = core.orbit_rotations(cy5, n)
    a5_del = []
    for j in range(4):
        x = cy5[j]
        t = st5 + j
        cl = core.defect_components(x, n, t)
        restored = []
        for idx, comp in enumerate(cl):
            y = x
            for c in comp:
                y ^= 1 << c
            hit = core.first_orbit_hit(step, y, orb5, CAPS["rule54"]["component_deletion_horizon"])
            if hit is not None:
                restored.append([idx, hit])
        a5_del.append(
            {
                "phase": j,
                "raw_orbit_restored_count": len(restored),
                "framed_aligned_restored_count": len(restored),
                "restored_component_indices": [r[0] for r in restored],
                "raw_restored_steps": [r[1] for r in restored],
                "n_components": len(cl),
            }
        )

    prior_r54 = prior["extracted_read_only"]["rule54_thermostat"]
    prior_comp = prior["extracted_read_only"]["competitive_thermostat"]
    prior_r14 = prior["extracted_read_only"]["round14_competitive_hunt"]

    comparisons = {
        "background_matches_committed": bool(
            bg["background_checks"] == prior_r54["background"]["background_checks"] == 4
            and bg["period_checks"] == prior_r54["background"]["period_checks"] == 4
            and bg["background_failures"] == []
            and bg["minimal_spatial_period_4"] is True
            and bg["F_of_1000"] == prior_r54["background"]["F_of_1000"] == "1101"
            and bg["pure_shift_applicable"] is False
            and bg["pure_shift_s"] is None
        ),
        "stepper_matches_committed": bool(
            stepper["failures"] == []
            and stepper["checks"] == 434
            and stepper["checks"] == prior_r54["stepper_verification"]["checks"]
        ),
        "A4_identity_matches_committed": bool(
            a4["cycle_rows_sha256"] == prior_r54["A4_witness"]["cycle_rows_sha256"]
            == prior_r14["organization_witness_A4"]["cycle_rows_sha256"]
            and a4["cycle_key_sha256"] == prior_r54["A4_witness"]["cycle_key_sha256"]
            == prior_r14["organization_witness_A4"]["cycle_key_sha256"]
            and a4["component_counts"] == prior_r54["A4_witness"]["component_counts"]
            == prior_r14["organization_witness_A4"]["component_counts"]
            and a4["defect_counts"] == prior_r54["A4_witness"]["defect_counts"]
            == prior_r14["organization_witness_A4"]["defect_counts"]
            and a4["period"] == prior_r14["organization_witness_A4"]["period"]
            == 4
        ),
        "A4_uptake_matches_committed": bool(
            total_hits == total_trials == 114
            and all(
                uptake[str(p)][sp]["n_safe_anchors"]
                == prior_r54["uptake_A4_rows"][str(p)][sp]
                for p in range(4)
                for sp in ("M", "P")
            )
        ),
        "repeated_supply_matches_committed": bool(
            [
                {
                    "species_sequence": r["species_sequence"],
                    "rounds_completed": r["rounds_completed"],
                    "final_order": r["final_order"],
                    "total_evolution_steps": r["total_evolution_steps"],
                    "cell_step_cost": r["cell_step_cost"],
                    "trajectory_sha256": r["trajectory_sha256"],
                }
                for r in repeated
            ]
            == [
                {
                    "species_sequence": r["species_sequence"],
                    "rounds_completed": r["rounds_completed"],
                    "final_order": r["final_order"],
                    "total_evolution_steps": r["total_evolution_steps"],
                    "cell_step_cost": r["cell_step_cost"],
                    "trajectory_sha256": r["trajectory_sha256"],
                }
                for r in prior_r54["overgrowth_repeated_safe_supply"]
            ]
        ),
        "region_scan_matches_committed": bool(
            region == prior_r54["region_scan_A4_phase0"]
        ),
        "A5_component_deletion_matches_committed": bool(
            [
                {
                    k: r[k]
                    for k in (
                        "phase",
                        "raw_orbit_restored_count",
                        "framed_aligned_restored_count",
                        "restored_component_indices",
                        "raw_restored_steps",
                    )
                }
                for r in a5_del
            ]
            == prior_r54["component_deletion_A5_rows"]
        ),
        "competitive_obstruction_extracts": bool(
            prior_comp["unconditioned_uptake_totals"]["checks"] == 1122
            and prior_comp["unconditioned_uptake_totals"]["success_to_next_order"] == 1122
            and prior_comp["unconditioned_uptake_totals"]["refusal_same_order"] == 0
            and prior_comp["localized_refusal_scan_totals"]["REFUSAL_SAME"] == 0
            and prior_comp["localized_refusal_scan_totals"]["safe_injections"] == 2541
            and prior_comp["fixed_channel_supply"]["M"]["outcome_labels"]
            == ["A%d" % k for k in range(5, 15)]
            and prior_comp["fixed_channel_supply"]["P"]["outcome_labels"]
            == ["A%d" % k for k in range(5, 15)]
        ),
        "sustained_protocols_external_only": bool(
            all(
                rec["externally_imposed_schedule"] is True
                and rec["endogenous_feedback"] is False
                for rec in prior_r54["sustained_protocols"].values()
            )
            and prior_r54["sustained_protocols"]["all_M_safe_damage_each_round"][
                "all_rounds_framed_ok"
            ]
            is True
            and prior_r54["sustained_protocols"][
                "no_resource_damage_each_round"
            ]["all_rounds_raw_ok"]
            is False
            and prior_r54["sustained_protocols"]["resource_without_damage"][
                "all_rounds_raw_ok"
            ]
            is False
            and prior_r54["sustained_protocols"]["on_off_M_alternating_rounds"][
                "all_rounds_raw_ok"
            ]
            is False
        ),
    }
    return {
        "background": bg,
        "stepper_verification": stepper,
        "A4": a4,
        "A4_uptake_by_phase_species": uptake,
        "A4_uptake_totals": {
            "trials": total_trials,
            "hits_A5_raw_orbit": total_hits,
            "refusal_same_order": total_trials - total_hits,
        },
        "repeated_safe_supply": repeated,
        "region_scan_A4_phase0": region,
        "A5_component_deletion": a5_del,
        "comparisons": comparisons,
        "bounded_rule54_verdict": {
            "status": "refuted",
            "claim": (
                "the Rule-54 A_n general-cycle baseline implements sustained "
                "endogenous homeostasis (state-conditioned safe uptake/refusal, "
                "overgrowth resistance, autonomous sustained restoration) "
                "within the declared Stage-A caps"
            ),
            "obstructions": [
                "safe resource uptake is unconditional growth (114/114 on A4); "
                "committed cap-wide 1040/1040 and 1122/1122 with 0 refusals",
                "repeated safe supply grows monotonically to A32/A33 with no "
                "set-point; exact trajectory SHAs reproduced for M/P/MP",
                "A4 phase-0 region damage restores 0/80 for even lengths "
                "2,4,6,7,8; A5 component deletion restores only interior "
                "indices (phase counts 1,1,1,0)",
                "committed sustained fluctuation protocols require externally "
                "imposed schedules (endogenous_feedback=false) and fail under "
                "no-resource, on/off and always-on supply controls",
            ],
        },
    }


# ---------------------------------------------------------------------------
# Construct independent primitive checks and certified local lookup
# ---------------------------------------------------------------------------

def _shift_state(x: int, k: int, n: int) -> int:
    y = 0
    for i in range(n):
        v = core.construct_get(x, (i - k) % n)
        y |= v << (2 * i)
    return y


def construct_independent(prior: Dict[str, Any]) -> Dict[str, Any]:
    n = 24
    table = core.construct_rule_table()
    prior_prim = prior["extracted_read_only"]["competitive_thermostat"][
        "construct_primitive"
    ]
    # Background trivial checks.
    all_zero_fixed = 0
    target_stable = 0
    target_words = {}
    for rn in (16, 24, 32, 40):
        if core.construct_step(0, rn) == 0:
            all_zero_fixed += 1
        tgt, b0 = core.target_state(rn)
        target_words[str(rn)] = core.construct_word(tgt, rn)
        if core.is_target(core.construct_step(tgt, rn), rn):
            target_stable += 1
    # Free resource motion on N=24: all sites, M/P, 12 steps -> 576 checks.
    free_checks = 0
    free_failures = []
    for site in range(n):
        for sp, val, vel in (("M", core.C_M, -1), ("P", core.C_P, 1)):
            x = val << (2 * site)
            for t in range(12):
                expected = [(site + vel * t) % n]
                got = core.resource_cells(x, n)
                free_checks += 1
                if got != expected or core.max_s_run(x, n) != 0:
                    free_failures.append([site, sp, t])
                x = core.construct_step(x, n)
    # Translation covariance: 5 sample states x 5 shifts = 25 checks.
    tgt, b0 = core.target_state(n)
    samples = [
        tgt,
        core.construct_set(tgt, b0 + 1, core.C_BG),
        core.construct_set(tgt, b0 - 1, core.C_S),
        core.construct_set(tgt, b0 - 2, core.C_P),
        core.construct_set(core.construct_set(tgt, b0 + 4, core.C_M), b0 + 5, core.C_P),
    ]
    shifts = [0, 1, 2, 5, 11]
    cov_checks = 0
    cov_failures = []
    for x in samples:
        for k in shifts:
            cov_checks += 1
            if core.construct_step(_shift_state(x, k, n), n) != _shift_state(
                core.construct_step(x, n), k, n
            ):
                cov_failures.append(k)

    # Certified free kinematics on all declared rings (extra ring scaling).
    kinematics_checks = 0
    kinematics_failures = []
    for rn in CAPS["construct"]["ring_scaling"]:
        for site in range(rn):
            for sp, val, vel in (("M", core.C_M, -1), ("P", core.C_P, 1)):
                x = val << (2 * site)
                for t in range(12):
                    kinematics_checks += 1
                    if core.resource_cells(x, rn) != [(site + vel * t) % rn]:
                        kinematics_failures.append([rn, site, sp, t])
                    x = core.construct_step(x, rn)

    # Certified local interaction lookup (refusal for run >=3, repair for run 2).
    interaction = {}
    interaction_checks = 0
    interaction_failures = []
    for sp, val in (("P", core.C_P), ("M", core.C_M)):
        for run_len in (1, 2, 3, 4):
            # Local 7-cell window centred on the resource adjacent to an S run.
            if sp == "P":
                # resource at offset 0 immediately left of an S run at +1..+run_len
                cells = [0, 0, 0, val] + [1] * min(run_len, 3) + [0] * (3 - min(run_len, 3))
                center = cells[3]
            else:
                # resource at offset 0 immediately right of an S run at -1..-run_len
                left = [0] * (3 - min(run_len, 3)) + [1] * min(run_len, 3)
                cells = left + [val, 0, 0, 0]
                center = cells[3]
            out = core.construct_decide(
                center, cells[0], cells[1], cells[2], cells[4], cells[5], cells[6]
            )
            expected = core.C_BG if run_len >= 3 else core.C_S
            interaction[f"{sp}_run{run_len}"] = {
                "window": cells,
                "center": center,
                "out": out,
                "expected": expected,
                "refuse": run_len >= 3,
                "repair": run_len < 3,
            }
            interaction_checks += 1
            if out != expected:
                interaction_failures.append([sp, run_len])

    # Event patch lookup certification vs direct ring CA on all declared rings.
    lookup = core.event_patch_lookup()
    patch_match = {}
    for rn in CAPS["construct"]["ring_scaling"]:
        b = core.block_start(rn)
        tgt_row, _ = core.target_state(rn)
        x = tgt_row
        ring_rows = []
        for t in range(core.SCHEDULE_PERIOD + 1):
            ev = core.event_at_phase(t % core.SCHEDULE_PERIOD)
            if ev is not None:
                for off, val in ev["damage"]:
                    x = core.construct_set(x, (b + int(off)) % rn, int(val))
                for off, val in ev["resources"]:
                    x = core.construct_set(x, (b + int(off)) % rn, int(val))
            ring_rows.append(x)
            if t < core.SCHEDULE_PERIOD:
                x = core.construct_step(x, rn)
        mismatches = 0
        for t in range(core.SCHEDULE_PERIOD + 1):
            if core.predict_row(t, rn, lookup) != ring_rows[t]:
                mismatches += 1
        patch_match[str(rn)] = {
            "rows_checked": core.SCHEDULE_PERIOD + 1,
            "mismatches": mismatches,
        }

    comparisons = {
        "rule_table_matches_committed": bool(
            table["rule_table_sha256"] == prior_prim["rule_table"]["rule_table_sha256"]
            and table["output_counts"] == prior_prim["rule_table"]["output_counts"]
            and table["neighborhood_entries"] == 16384
        ),
        "background_trivial_matches_committed": bool(
            prior_prim["background"]["spatial_period_p"] == 1
            and prior_prim["background"]["pure_shift_s"] == 0
            and prior_prim["background"]["signed_s"] == 0
            and prior_prim["background"]["temporal_period_L"] == 1
            and all_zero_fixed == 4
        ),
        "free_motion_matches_committed": bool(
            free_checks == prior_prim["free_particle_motion"]["checks"] == 576
            and free_failures == []
            and prior_prim["free_particle_motion"]["failures"] == []
        ),
        "target_stability_matches_committed": bool(
            target_stable == prior_prim["checks"]["target_stable_rings"] == 4
        ),
        "translation_covariance_matches_committed": bool(
            cov_checks == prior_prim["translation_covariance"]["checks"] == 25
            and cov_failures == []
            and prior_prim["translation_covariance"]["failures"] == []
        ),
    }
    return {
        "rule_table": table,
        "background": {
            "state": "all-zero",
            "spatial_period_p": 1,
            "pure_shift_s": 0,
            "signed_s": 0,
            "temporal_period_L": 1,
            "all_zero_fixed_rings": all_zero_fixed,
            "background_phase_note": (
                "declared construct background is the single all-zero phase "
                "(trivial); non-trivial background-phase fluctuation is vacuous"
            ),
        },
        "target_words": target_words,
        "target_stability_rings": target_stable,
        "free_particle_motion": {"checks": free_checks, "failures": free_failures},
        "translation_covariance": {"checks": cov_checks, "failures": cov_failures},
        "free_kinematics_scaling": {
            "checks": kinematics_checks,
            "failures": kinematics_failures,
        },
        "interaction_lookup": {
            "checks": interaction_checks,
            "failures": interaction_failures,
            "table": interaction,
        },
        "event_patch_lookup": {
            event_id: [dict(p) for p in patches]
            for event_id, patches in lookup.items()
        },
        "event_patch_lookup_certification": patch_match,
        "comparisons": comparisons,
    }


# ---------------------------------------------------------------------------
# Sustained long-horizon certificate and negative controls
# ---------------------------------------------------------------------------

def _target_row_flags(rows: List[int], n: int) -> Dict[str, int]:
    target_rows = 0
    intact_rows = 0
    max_run = 0
    for x in rows:
        is_t, intact, mr, _, _, _ = core.row_summary(x, n)
        target_rows += int(is_t)
        intact_rows += int(intact)
        if mr > max_run:
            max_run = mr
    return {
        "rows": len(rows),
        "target_rows": target_rows,
        "organization_intact_rows": intact_rows,
        "max_s_run_over_rows": max_run,
    }


def _boundary_left_damage_probe() -> Dict[str, Any]:
    n = 24
    b = core.block_start(n)
    tgt, _ = core.target_state(n)
    intact = core.construct_set(tgt, (b - 2) % n, core.C_P)
    damaged = core.construct_set(
        core.construct_set(tgt, b, core.C_BG), (b - 2) % n, core.C_P
    )
    out = {}
    for name, start in (("intact_P_refusal", intact), ("left_boundary_damage_P_repair", damaged)):
        x = start
        rows = [x]
        for _ in range(6):
            x = core.construct_step(x, n)
            rows.append(x)
        steps_to_target = next(
            (t for t, r in enumerate(rows) if core.is_target(r, n)), None
        )
        out[name] = {
            "initial_internal_state": core.internal_state_readout(start, n),
            "initial_target": core.is_target(start, n),
            "steps_to_target": steps_to_target,
            "final_target": core.is_target(rows[-1], n),
            "max_resource_count": max(len(core.resource_cells(r, n)) for r in rows),
            "final_s_count": core.internal_state_readout(rows[-1], n)["s_count"],
            "resource_consumed": len(core.resource_cells(rows[-1], n)) == 0,
            "trajectory_words": [core.construct_word(r, n) for r in rows],
            "trajectory_sha256": core.construct_rows_sha256(rows, n),
        }
    # M variant: intact + M at offset +4 refused; right-boundary damage + M at +3 repaired.
    intact_m = core.construct_set(tgt, (b + 4) % n, core.C_M)
    damaged_m = core.construct_set(
        core.construct_set(tgt, (b + 2) % n, core.C_BG), (b + 3) % n, core.C_M
    )
    for name, start in (
        ("intact_M_refusal", intact_m),
        ("right_boundary_damage_M_repair", damaged_m),
    ):
        x = start
        rows = [x]
        for _ in range(6):
            x = core.construct_step(x, n)
            rows.append(x)
        steps_to_target = next(
            (t for t, r in enumerate(rows) if core.is_target(r, n)), None
        )
        out[name] = {
            "initial_internal_state": core.internal_state_readout(start, n),
            "initial_target": core.is_target(start, n),
            "steps_to_target": steps_to_target,
            "final_target": core.is_target(rows[-1], n),
            "max_resource_count": max(len(core.resource_cells(r, n)) for r in rows),
            "final_s_count": core.internal_state_readout(rows[-1], n)["s_count"],
            "resource_consumed": len(core.resource_cells(rows[-1], n)) == 0,
            "trajectory_words": [core.construct_word(r, n) for r in rows],
            "trajectory_sha256": core.construct_rows_sha256(rows, n),
        }
    out["internal_state_conditioned"] = bool(
        out["intact_P_refusal"]["initial_internal_state"]["max_s_run"] == 3
        and out["left_boundary_damage_P_repair"]["initial_internal_state"]["max_s_run"] == 2
        and out["intact_P_refusal"]["final_target"] is True
        and out["left_boundary_damage_P_repair"]["final_target"] is True
        and out["intact_M_refusal"]["final_target"] is True
        and out["right_boundary_damage_M_repair"]["final_target"] is True
    )
    return out


def long_horizon_certificate() -> Dict[str, Any]:
    n = CAPS["construct"]["primary_ring_n"]
    T = 100000
    T_verify = 2500
    lookup = core.event_patch_lookup()
    schedule = core.schedule_summary()

    # Main direct evolution through the full horizon (for prefix, spots, recurrence).
    main_rows, main_counts = core.run_direct(n, T)
    predicted = core.predict_trajectory(T, n, lookup)
    full_mismatches = sum(1 for a, b in zip(main_rows, predicted) if a != b)
    prefix_mismatches = sum(
        1 for a, b in zip(main_rows[: T_verify + 1], predicted[: T_verify + 1]) if a != b
    )
    recurrence_checks = T - core.SCHEDULE_PERIOD + 1
    recurrence_failures = sum(
        1 for t in range(T - core.SCHEDULE_PERIOD + 1) if main_rows[t + core.SCHEDULE_PERIOD] != main_rows[t]
    )
    # Base block direct check and pre-event base-state check.
    base_rows = main_rows[: core.SCHEDULE_PERIOD + 1]
    pre_event_ok = 0
    event_recovery_ok = 0
    event_recovery_records = []
    for ev in core.SCHEDULE_EVENTS:
        p = int(ev["phase"])
        d = int(ev["duration"])
        pre = core.target_state(n)[0] if p == 0 else core.construct_step(
            base_rows[p - 1], n
        )
        pre_target = pre == core.target_state(n)[0]
        pre_event_ok += int(pre_target)
        rec_row = base_rows[p + d] if p + d <= core.SCHEDULE_PERIOD else None
        recovery_target = rec_row is not None and core.is_target(rec_row, n)
        event_recovery_ok += int(recovery_target)
        event_recovery_records.append(
            {
                "id": ev["id"],
                "phase": p,
                "duration": d,
                "pre_event_state_is_target": bool(pre_target),
                "recovery_row_is_target": bool(recovery_target),
            }
        )
    base_return_exact = base_rows[core.SCHEDULE_PERIOD] == base_rows[0]

    # Spot checks at horizon.
    spots = []
    for t in CAPS["construct"]["spot_times"]:
        direct = main_rows[t]
        pred = predicted[t]
        ev = core.event_at_phase(t % core.SCHEDULE_PERIOD)
        spots.append(
            {
                "t": t,
                "phase": t % core.SCHEDULE_PERIOD,
                "active_event": ev["id"] if ev is not None else None,
                "direct_matches_prediction": direct == pred,
                "row_word": core.construct_word(direct, n),
                "row_sha256": hashlib.sha256(
                    core.construct_word(direct, n).encode("ascii")
                ).hexdigest(),
                "is_target_class": core.is_target(direct, n),
                "organization_intact": core.organization_intact(direct, n),
            }
        )
    spot_mismatches = sum(1 for s in spots if not s["direct_matches_prediction"])

    # Ring scaling: block + 5-block prefix direct vs prediction.
    scaling = []
    for rn in CAPS["construct"]["ring_scaling"]:
        rows, counts = core.run_direct(rn, 250)
        mism = sum(
            1 for t, r in enumerate(rows) if core.predict_row(t, rn, lookup) != r
        )
        block_mism = sum(
            1 for t in range(core.SCHEDULE_PERIOD + 1)
            if core.predict_row(t, rn, lookup) != rows[t]
        )
        scaling.append(
            {
                "ring_n": rn,
                "rows_checked": len(rows),
                "prefix_mismatches": mism,
                "block_mismatches": block_mism,
                "period_50_return": bool(rows[core.SCHEDULE_PERIOD] == rows[0]),
                "direct_cell_steps": counts["cell_steps"],
            }
        )

    # Base-block trajectory hashes.
    base_block_direct_sha = core.construct_rows_sha256(base_rows, n)
    base_block_pred_sha = core.construct_rows_sha256(
        predicted[: core.SCHEDULE_PERIOD + 1], n
    )
    full_horizon_direct_sha = core.construct_rows_sha256(main_rows, n)

    # Maintenance verdict.
    block_boundary_rows = [
        main_rows[49 + 50 * b] for b in range(T // 50)
    ]
    block_boundary_target_all = all(core.is_target(x, n) for x in block_boundary_rows)
    main_flags = _target_row_flags(main_rows, n)
    ops = core.prediction_operation_counts(T)
    maintenance = {
        "criterion": (
            "base/pre-event target at each event; non-vacuous transient; exact "
            "return to declared target class within duration before next event; "
            "internal-state-conditioned refusal/repair; excess overgrowth "
            "resisted; exact period-50 recurrence to T=100000"
        ),
        "T": T,
        "T_verify": T_verify,
        "period": core.SCHEDULE_PERIOD,
        "blocks": T // core.SCHEDULE_PERIOD,
        "block_boundary_rows_target_all": bool(block_boundary_target_all),
        "block_boundaries_checked": len(block_boundary_rows),
        "pre_event_target_checks": pre_event_ok,
        "pre_event_target_expected": len(core.SCHEDULE_EVENTS),
        "event_recovery_checks": event_recovery_ok,
        "event_recovery_expected": len(core.SCHEDULE_EVENTS),
        "base_block_return_X50_eq_X0": bool(base_return_exact),
        "base_block_direct_sha256": base_block_direct_sha,
        "base_block_prediction_sha256": base_block_pred_sha,
        "full_horizon_direct_sha256": full_horizon_direct_sha,
        "full_direct_vs_prediction_rows": len(main_rows),
        "full_direct_vs_prediction_mismatches": full_mismatches,
        "prefix_rows_checked": T_verify + 1,
        "prefix_mismatches": prefix_mismatches,
        "recurrence_checks": recurrence_checks,
        "recurrence_failures": recurrence_failures,
        "spot_checks": len(spots),
        "spot_mismatches": spot_mismatches,
        "main_direct_flags": main_flags,
        "direct_counts": main_counts,
        "prediction_operations": ops,
        "maintenance_verdict": bool(
            block_boundary_target_all
            and pre_event_ok == len(core.SCHEDULE_EVENTS)
            and event_recovery_ok == len(core.SCHEDULE_EVENTS)
            and base_return_exact
            and full_mismatches == 0
            and prefix_mismatches == 0
            and recurrence_failures == 0
            and spot_mismatches == 0
        ),
        "induction_certificate": {
            "type": "exact_base_block_recurrence_plus_deterministic_induction",
            "statement": (
                "The external schedule is periodic with period 50, the local "
                "rule is deterministic radius-3 and time-independent, and the "
                "direct base block satisfies X_50 = X_0 with every pre-event "
                "base state equal to the target. Hence X_{t+50} = X_t for all "
                "t >= 0."
            ),
            "period": core.SCHEDULE_PERIOD,
            "base_block_return_exact": bool(base_return_exact),
            "pre_event_base_states_target": pre_event_ok,
            "status": "proved",
        },
    }

    # Internal-state-conditioned probe witness.
    probes = _boundary_left_damage_probe()

    # Overgrowth resistance under excess resources.
    excess_rows, excess_counts = core.run_direct(
        n, T, apply_events=False, resources=False,
        extra=core.make_excess_channel(n),
    )
    excess_flags = _target_row_flags(excess_rows, n)
    excess_control = {
        "description": (
            "continuous deterministic 4-channel resource supply at offsets "
            "-4(P), +5(M), -8(P), +9(M) into background cells, no structure "
            "perturbations, horizon 100000"
        ),
        "horizon": T,
        "counts": excess_counts,
        "flags": excess_flags,
        "max_s_run": excess_flags["max_s_run_over_rows"],
        "organization_intact_all_rows": bool(
            excess_flags["organization_intact_rows"] == len(excess_rows)
        ),
        "overgrowth_resisted": bool(
            excess_flags["max_s_run_over_rows"] == 3
            and excess_flags["organization_intact_rows"] == len(excess_rows)
        ),
        "final_row_word": core.construct_word(excess_rows[-1], n),
        "final_resource_count": len(core.resource_cells(excess_rows[-1], n)),
        "trajectory_sha256": core.construct_rows_sha256(excess_rows, n),
    }
    # Excess batches within the main schedule (resource-only events) rows.
    excess_batch_event_rows = []
    for t in range(300):
        ev = core.event_at_phase(t % core.SCHEDULE_PERIOD)
        if ev is not None and ev["kind"] == "excess_resource_batch":
            p = int(ev["phase"])
            r = t % core.SCHEDULE_PERIOD
            if p <= r < p + int(ev["duration"]):
                x = main_rows[t]
                excess_batch_event_rows.append(
                    {
                        "t": t,
                        "event": ev["id"],
                        "row_word": core.construct_word(x, n),
                        "max_s_run": core.max_s_run(x, n),
                        "s_count": core.internal_state_readout(x, n)["s_count"],
                    }
                )
    excess_batch_max_run = max(
        (r["max_s_run"] for r in excess_batch_event_rows), default=0
    )

    # Negative control 1: no resources.
    nores_rows, nores_counts = core.run_direct(
        n, T, apply_events=True, resources=False
    )
    nores_flags = _target_row_flags(nores_rows, n)
    nores_boundary_target = sum(
        1 for b in range(T // 50) if core.is_target(nores_rows[49 + 50 * b], n)
    )
    no_resources_control = {
        "description": (
            "same period-50 structure perturbation schedule with all resource "
            "injections disabled"
        ),
        "horizon": T,
        "counts": nores_counts,
        "flags": nores_flags,
        "block_boundary_target_hits": nores_boundary_target,
        "final_row_word": core.construct_word(nores_rows[-1], n),
        "final_s_count": core.internal_state_readout(nores_rows[-1], n)["s_count"],
        "maintenance_fails": bool(nores_flags["target_rows"] < 5),
        "trajectory_sha256": core.construct_rows_sha256(nores_rows, n),
    }

    # Negative control 2: externally forced actuator restoration (exogenous).
    forced_rows, forced_counts = core.run_direct(
        n, T, apply_events=True, resources=False, actuator=True
    )
    forced_flags = _target_row_flags(forced_rows, n)
    free_phases = set(range(50)) - {0, 2, 4, 17}
    forced_free_all = all(
        core.is_target(forced_rows[t], n)
        for t in range(T + 1)
        if t % 50 in free_phases
    )
    external_forced_control = {
        "description": (
            "boundary damage restored by declared external actuator writes of "
            "the missing S cell at phases 5 and 18 (no resources, no endogenous "
            "repair mechanism used for boundary damage)"
        ),
        "horizon": T,
        "counts": forced_counts,
        "flags": forced_flags,
        "free_phase_rows_all_target": bool(forced_free_all),
        "external_repair_writes": forced_counts["actuator_repair_writes"],
        "endogenous_mechanism": False,
        "forced_schedule_restores_target": bool(forced_free_all),
        "trajectory_sha256": core.construct_rows_sha256(forced_rows, n),
    }
    # Compare main schedule external restoration writes: zero actuator writes.
    main_endogenous_control = {
        "main_external_actuator_repair_writes": main_counts[
            "actuator_repair_writes"
        ],
        "main_endogenous_mechanism": True,
        "note": (
            "external writes in the main protocol are a declared periodic "
            "environment schedule (damage perturbations + resource species "
            "cells); no external write ever restores a missing S cell"
        ),
    }

    # Negative control 3: out-of-target perturbations (repair-basin obstruction).
    n24 = 24
    b = core.block_start(n24)
    tgt, _ = core.target_state(n24)
    out_of_target_horizon = CAPS["construct"]["out_of_target_horizon"]
    oot = []
    for delete_offsets in ((0, 1), (1, 2), (0, 1, 2)):
        for supply_name, supply in (
            ("none", None),
            ("ambient_P_at_-2", (core.C_P, -2)),
            ("ambient_P_at_-1", (core.C_P, -1)),
            ("ambient_M_at_+3", (core.C_M, 3)),
            ("ambient_M_at_+4", (core.C_M, 4)),
        ):
            x = tgt
            for o in delete_offsets:
                x = core.construct_set(x, (b + o) % n24, core.C_BG)
            if supply is not None:
                val, off = supply
                x = core.construct_set(x, (b + off) % n24, val)
            rows = [x]
            for _ in range(out_of_target_horizon):
                x = core.construct_step(x, n24)
                rows.append(x)
            s_counts = [
                core.internal_state_readout(r, n24)["s_count"] for r in rows
            ]
            target_hits = sum(1 for r in rows if core.is_target(r, n24))
            oot.append(
                {
                    "delete_offsets": list(delete_offsets),
                    "supply": supply_name,
                    "horizon": out_of_target_horizon,
                    "target_hits": target_hits,
                    "max_s_count": max(s_counts),
                    "s_count_from_t1_max": max(s_counts[1:]),
                    "final_s_count": s_counts[-1],
                    "final_row_word": core.construct_word(rows[-1], n24),
                }
            )
    out_of_target_control = {
        "description": (
            "out-of-target structure deletions leaving <=1 S cell, under no "
            "supply and ambient resource supplies; horizon 100"
        ),
        "cases": oot,
        "all_not_restored": bool(
            all(
                c["target_hits"] == 0
                and c["max_s_count"] <= 1
                and c["final_s_count"] == 0
                for c in oot
            )
        ),
        "max_s_count_over_all_cases": max(c["max_s_count"] for c in oot),
        "obstruction": (
            "any deletion leaving fewer than two S cells within distance 2 is "
            "not restored: a remaining single S dies in at most one CA step "
            "(S count never exceeds 1, target requires 3) and the declared rule "
            "can create S only adjacent to an existing S run or by filling a "
            "hole between two S cells"
        ),
    }

    # Background/translation gauge control record.
    gauge_control = {
        "background_spatial_period_p": 1,
        "background_pure_shift_s": 0,
        "background_signed_s": 0,
        "background_temporal_period_L": 1,
        "background_phase_changes": "vacuous (single declared all-zero phase)",
        "translation_covariance_checks": 25,
        "translation_covariance_failures": 0,
        "gauge_note": (
            "target set-point is declared at block start b=n//3 in the fixed "
            "laboratory frame; the radius-3 construct rule is translation-"
            "covariant, so a translated target/schedule has the same dynamics"
        ),
    }

    return {
        "T": T,
        "T_verify": T_verify,
        "schedule": schedule,
        "maintenance": maintenance,
        "internal_state_conditioned_probes": probes,
        "overgrowth_resistance": {
            "excess_continuous_control": excess_control,
            "main_schedule_excess_batch_max_s_run": excess_batch_max_run,
            "main_schedule_excess_batch_rows_checked": len(excess_batch_event_rows),
            "main_schedule_full_max_s_run": main_flags["max_s_run_over_rows"],
            "note": (
                "excess-resource batches alone keep max S-run 3; the only "
                "max-run-4 rows in the main schedule are the declared "
                "overgrowth_add perturbation rows, shed back in one step"
            ),
        },
        "negative_controls": {
            "no_resources": no_resources_control,
            "external_forced_actuator": external_forced_control,
            "main_endogenous_vs_forced": main_endogenous_control,
            "out_of_target_obstruction": out_of_target_control,
            "background_and_gauge": gauge_control,
        },
        "spots": spots,
        "ring_scaling": scaling,
    }


# ---------------------------------------------------------------------------
# Cost accounting and scope
# ---------------------------------------------------------------------------

def cost_accounting(cert: Dict[str, Any], construct: Dict[str, Any]) -> Dict[str, Any]:
    T = cert["T"]
    n = core.PRIMARY_N
    maint = cert["maintenance"]
    ops = maint["prediction_operations"]
    neg = cert["negative_controls"]
    direct_cell_steps = {
        "main_full_horizon_direct": maint["direct_counts"]["cell_steps"],
        "main_full_horizon_steps": maint["direct_counts"]["lattice_steps"],
        "main_prefix_direct_rows_only": (cert["T_verify"] + 1),
        "no_resources_full_horizon_direct": neg["no_resources"]["counts"][
            "cell_steps"
        ],
        "external_forced_full_horizon_direct": neg["external_forced_actuator"][
            "counts"
        ]["cell_steps"],
        "excess_continuous_full_horizon_direct": cert[
            "overgrowth_resistance"
        ]["excess_continuous_control"]["counts"]["cell_steps"],
        "ring_scaling_direct_cell_steps": sum(
            r["direct_cell_steps"] for r in cert["ring_scaling"]
        ),
    }
    event_ops = {
        "prediction_lattice_steps": ops["prediction_lattice_steps"],
        "prediction_event_patch_lookups": ops[
            "prediction_event_patch_lookups"
        ],
        "prediction_baseline_rows": ops["prediction_baseline_rows"],
        "prediction_period_reductions": ops["prediction_period_reductions"],
        "event_starts_inclusive_T": ops["event_starts_inclusive"],
        "resources_injected_exclusive_T": ops["resources_injected_exclusive"],
        "damage_writes_exclusive_T": ops["damage_writes_exclusive"],
        "damage_writes_inclusive_T": ops["damage_writes_inclusive"],
        "recurrence_blocks": ops["recurrence_blocks"],
        "main_external_actuator_repair_writes": neg[
            "main_endogenous_vs_forced"
        ]["main_external_actuator_repair_writes"],
        "forced_external_actuator_repair_writes": neg[
            "external_forced_actuator"
        ]["external_repair_writes"],
    }
    return {
        "coordinates_separate": True,
        "note": (
            "cell-steps count direct microscopic verification runs only; "
            "event operations count the event-driven prediction path / "
            "certificate and are not equated to cell-steps"
        ),
        "direct_cell_steps": direct_cell_steps,
        "event_and_prediction_operations": event_ops,
    }


def scope_record(cert: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "positive_witness_class": (
            "declared 4-state radius-3 non-ECA 1D CA construct; not an "
            "Elementary Cellular Automaton and not Rule 54"
        ),
        "rule54_status": (
            "bounded refutation of sustained endogenous homeostasis for the "
            "declared Rule-54 A_n general-cycle baseline within Stage-A caps"
        ),
        "background_scope": (
            "construct background is the declared all-zero trivial phase "
            "(p=1, s=0, L=1); background-phase fluctuations are vacuous there. "
            "The Rule-54 background is the declared general temporal 4-cycle."
        ),
        "resource_scope": (
            "declared resource alphabet is {M,P}; no other resource species "
            "exists in the construct"
        ),
        "external_environment_vs_endogenous": (
            "resource supply and structure perturbation timing are a declared "
            "external periodic environment schedule; the endogenous claim is "
            "the internal-state-conditioned refusal/repair/shedding response "
            "implemented by the local CA rule with no external structural "
            "repair writes"
        ),
        "repair_basin_scope": (
            "repair basin is bounded to single-boundary deletion, interior "
            "hole, and left overgrowth pulses; out-of-target deletions leaving "
            "<2 S cells are explicitly not restored"
        ),
        "bounded_caps": True,
        "forbidden_overclaims": (
            "no biological-agency, actual-life, physical-thermostat/hardware, "
            "physical-constant, completed-theory-of-regulation, or absolute "
            "'first thermostat in the universe' claim is made"
        ),
    }


# ---------------------------------------------------------------------------
# Assemble results and checks
# ---------------------------------------------------------------------------

def compute() -> Dict[str, Any]:
    prior = prior_provenance()
    r54 = rule54_independent(prior)
    construct = construct_independent(prior)
    cert = long_horizon_certificate()
    costs = cost_accounting(cert, construct)
    scope = scope_record(cert)

    checks: List[Dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str = "") -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    # --- prior provenance ---
    add(
        "prior_files_hashed",
        all(
            rec["sha256"] == _sha256_file(ROOT / rel) and rec["bytes"] == (ROOT / rel).stat().st_size
            for rel, rec in prior["files"].items()
        ),
        f"{len(prior['files'])} files",
    )

    # --- Rule-54 independent reproduction ---
    cmp54 = r54["comparisons"]
    add("rule54_background", cmp54["background_matches_committed"])
    add("rule54_stepper_434", cmp54["stepper_matches_committed"], f"checks={r54['stepper_verification']['checks']}")
    add("rule54_A4_identity", cmp54["A4_identity_matches_committed"])
    add("rule54_A4_uptake_unconditional", cmp54["A4_uptake_matches_committed"], f"trials={r54['A4_uptake_totals']['trials']}")
    add("rule54_overgrowth_repeated_supply", cmp54["repeated_supply_matches_committed"])
    add("rule54_region_scan_obstruction", cmp54["region_scan_matches_committed"], str(r54["region_scan_A4_phase0"]))
    add("rule54_A5_component_deletion_interior_only", cmp54["A5_component_deletion_matches_committed"])
    add("rule54_competitive_obstruction_extracts", cmp54["competitive_obstruction_extracts"])
    add("rule54_sustained_protocols_external_only", cmp54["sustained_protocols_external_only"])

    # --- construct independent reproduction ---
    cmpc = construct["comparisons"]
    add("construct_rule_table_sha", cmpc["rule_table_matches_committed"], construct["rule_table"]["rule_table_sha256"])
    add("construct_background_trivial", cmpc["background_trivial_matches_committed"])
    add("construct_free_particle_motion_576", cmpc["free_motion_matches_committed"], f"checks={construct['free_particle_motion']['checks']}")
    add("construct_target_stability_rings", cmpc["target_stability_matches_committed"])
    add("construct_translation_covariance_25", cmpc["translation_covariance_matches_committed"])

    # --- schedule and organization definitions ---
    sched = cert["schedule"]
    add(
        "schedule_period_events_disjoint",
        sched["period"] == 50
        and sched["events_per_block"] == 9
        and sched["active_transient_rows_per_block"] == 33
        and sched["event_windows_disjoint"] is True
        and sched["resources_per_block"] == 11
        and sched["P_resources_per_block"] == 6
        and sched["M_resources_per_block"] == 5
        and sched["damage_writes_per_block"] == 4,
        f"resources_per_block={sched['resources_per_block']}",
    )
    tgt_probe, b_probe = core.target_state(24)
    org_probe = {
        "target": core.internal_state_readout(tgt_probe, 24),
        "left_damage": core.internal_state_readout(
            core.construct_set(tgt_probe, b_probe, core.C_BG), 24
        ),
        "hole": core.internal_state_readout(
            core.construct_set(tgt_probe, b_probe + 1, core.C_BG), 24
        ),
        "overgrown": core.internal_state_readout(
            core.construct_set(tgt_probe, b_probe - 1, core.C_S), 24
        ),
    }
    add(
        "organization_readout_definitions",
        core.is_target(tgt_probe, 24)
        and org_probe["target"]["max_s_run"] == 3
        and org_probe["left_damage"]["max_s_run"] == 2
        and org_probe["hole"]["n_runs"] == 2
        and org_probe["overgrown"]["max_s_run"] == 4,
        str(org_probe),
    )

    # --- certified local lookups ---
    add(
        "event_patch_lookup_local_matches_rings",
        all(
            rec["mismatches"] == 0
            for rec in construct["event_patch_lookup_certification"].values()
        )
        and len(construct["event_patch_lookup_certification"]) == 4,
        str(construct["event_patch_lookup_certification"]),
    )
    add(
        "free_kinematics_and_interaction_certificates",
        construct["free_kinematics_scaling"]["failures"] == []
        and construct["interaction_lookup"]["failures"] == []
        and construct["free_kinematics_scaling"]["checks"] > 0
        and construct["interaction_lookup"]["checks"] == 8,
        f"kinematics_checks={construct['free_kinematics_scaling']['checks']}",
    )

    # --- long-horizon certificate ---
    maint = cert["maintenance"]
    add(
        "base_block_recurrence_and_pre_events",
        maint["base_block_return_X50_eq_X0"] is True
        and maint["pre_event_target_checks"] == 9
        and maint["event_recovery_checks"] == 9,
    )
    add(
        "long_horizon_T_100000_prefix",
        maint["T"] == 100000
        and maint["prefix_rows_checked"] == 2501
        and maint["prefix_mismatches"] == 0,
        f"prefix_mismatches={maint['prefix_mismatches']}",
    )
    add(
        "long_horizon_full_direct_and_recurrence",
        maint["full_direct_vs_prediction_mismatches"] == 0
        and maint["recurrence_checks"] == 99951
        and maint["recurrence_failures"] == 0,
        f"recurrence_checks={maint['recurrence_checks']}",
    )
    add(
        "long_horizon_spot_checks",
        maint["spot_checks"] == 14 and maint["spot_mismatches"] == 0,
    )
    add(
        "maintenance_verdict",
        maint["maintenance_verdict"] is True
        and maint["block_boundary_rows_target_all"] is True
        and maint["block_boundaries_checked"] == 2000
        and maint["main_direct_flags"]["target_rows"] == 34000
        and maint["main_direct_flags"]["max_s_run_over_rows"] == 4,
        f"target_rows={maint['main_direct_flags']['target_rows']}",
    )
    add(
        "induction_certificate_fields",
        maint["induction_certificate"]["base_block_return_exact"] is True
        and maint["induction_certificate"]["period"] == 50
        and maint["induction_certificate"]["status"] == "proved",
    )
    add(
        "ring_scaling_predictor_matches",
        all(
            r["prefix_mismatches"] == 0
            and r["block_mismatches"] == 0
            and r["period_50_return"] is True
            for r in cert["ring_scaling"]
        ),
        str([(r["ring_n"], r["prefix_mismatches"]) for r in cert["ring_scaling"]]),
    )

    # --- internal-state-conditioned probes ---
    probes = cert["internal_state_conditioned_probes"]
    add(
        "internal_state_conditioned_uptake_repair",
        probes["internal_state_conditioned"] is True
        and probes["intact_P_refusal"]["final_target"] is True
        and probes["intact_P_refusal"]["steps_to_target"] is not None
        and probes["left_boundary_damage_P_repair"]["final_target"] is True
        and probes["left_boundary_damage_P_repair"]["steps_to_target"] is not None
        and probes["intact_M_refusal"]["final_target"] is True
        and probes["right_boundary_damage_M_repair"]["final_target"] is True,
        f"P_refusal_steps={probes['intact_P_refusal']['steps_to_target']}, "
        f"P_repair_steps={probes['left_boundary_damage_P_repair']['steps_to_target']}",
    )

    # --- overgrowth ---
    over = cert["overgrowth_resistance"]
    add(
        "overgrowth_resistance_excess",
        over["excess_continuous_control"]["overgrowth_resisted"] is True
        and over["excess_continuous_control"]["flags"]["organization_intact_rows"] == 100001
        and over["excess_continuous_control"]["max_s_run"] == 3
        and over["main_schedule_excess_batch_max_s_run"] == 3,
        f"main_excess_batch_max_run={over['main_schedule_excess_batch_max_s_run']}",
    )

    # --- negative controls ---
    neg = cert["negative_controls"]
    add(
        "negative_control_no_resources_fails",
        neg["no_resources"]["maintenance_fails"] is True
        and neg["no_resources"]["flags"]["target_rows"] == 2
        and neg["no_resources"]["block_boundary_target_hits"] == 0,
        f"target_rows={neg['no_resources']['flags']['target_rows']}",
    )
    add(
        "negative_control_forced_actuator_exogenous",
        neg["external_forced_actuator"]["forced_schedule_restores_target"] is True
        and neg["external_forced_actuator"]["endogenous_mechanism"] is False
        and neg["external_forced_actuator"]["external_repair_writes"] == 4000
        and neg["main_endogenous_vs_forced"]["main_external_actuator_repair_writes"] == 0,
        f"forced_writes={neg['external_forced_actuator']['external_repair_writes']}",
    )
    add(
        "negative_control_out_of_target_obstruction",
        neg["out_of_target_obstruction"]["all_not_restored"] is True
        and len(neg["out_of_target_obstruction"]["cases"]) == 15,
    )
    add(
        "background_and_gauge_control",
        neg["background_and_gauge"]["background_spatial_period_p"] == 1
        and neg["background_and_gauge"]["background_pure_shift_s"] == 0
        and neg["background_and_gauge"]["translation_covariance_checks"] == 25
        and neg["background_and_gauge"]["translation_covariance_failures"] == 0,
    )

    # --- cost accounting ---
    eops = costs["event_and_prediction_operations"]
    add(
        "cost_accounting_separate_coordinates",
        eops["prediction_lattice_steps"] == 0
        and eops["prediction_event_patch_lookups"] == 66001
        and eops["prediction_baseline_rows"] == 34000
        and eops["event_starts_inclusive_T"] == 18001
        and eops["resources_injected_exclusive_T"] == 22000
        and eops["damage_writes_exclusive_T"] == 8000
        and eops["damage_writes_inclusive_T"] == 8001
        and eops["main_external_actuator_repair_writes"] == 0
        and eops["forced_external_actuator_repair_writes"] == 4000
        and costs["direct_cell_steps"]["main_full_horizon_direct"] == 2400000,
        f"lookups={eops['prediction_event_patch_lookups']} cell_steps={costs['direct_cell_steps']['main_full_horizon_direct']}",
    )

    failed = sum(1 for c in checks if not c["passed"])
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": 15,
        "command": COMMAND,
        "evidence_type": (
            "exact integer/Boolean/finite-set arithmetic and SHA-256 over "
            "deterministic ASCII; no floating point, RNG or sibling-lane code "
            "imports; prior committed JSON read as data only with SHA-256"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "rule54_ring": "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N",
            "construct_ring": "cell i is base-4 digit i; cell 0 leftmost; radius 3",
            "rule54_background": (
                "general temporal 4-cycle B0=1000 -> B1=1101 -> B2=0010 -> "
                "B3=0111; p=4, L=4; not pure-shift, raw/signed s null"
            ),
            "construct_background": "declared all-zero; p=1, raw/signed s=0, L=1",
            "defect": "Rule-54 D_t = X_t XOR B_t; components maximal cyclic runs",
            "construct_states": "0 background, S=1 structure, M=2 left resource, P=3 right resource",
            "gauge": (
                "Rule-54 translation + temporal-origin/cycle phase (reflection "
                "not quotiented); construct translation covariance, fixed "
                "laboratory frame with set-point at block start b=n//3"
            ),
        },
        "caps": CAPS,
        "prior_provenance": prior,
        "rule54_independent": r54,
        "construct_independent": construct,
        "long_horizon_certificate": cert,
        "cost_accounting": costs,
        "scope": scope,
        "witness_summary": {
            "construct_rule_table_sha256": construct["rule_table"][
                "rule_table_sha256"
            ],
            "construct_base_block_direct_sha256": cert["maintenance"][
                "base_block_direct_sha256"
            ],
            "construct_base_block_prediction_sha256": cert["maintenance"][
                "base_block_prediction_sha256"
            ],
            "construct_full_horizon_direct_sha256": cert["maintenance"][
                "full_horizon_direct_sha256"
            ],
            "rule54_A4_cycle_rows_sha256": r54["A4"]["cycle_rows_sha256"],
            "rule54_A4_cycle_key_sha256": r54["A4"]["cycle_key_sha256"],
            "rule54_repeated_M_trajectory_sha256": r54[
                "repeated_safe_supply"
            ][0]["trajectory_sha256"],
            "prediction_lattice_steps": cert["maintenance"][
                "prediction_operations"
            ]["prediction_lattice_steps"],
        },
        "checks": {
            "total": len(checks),
            "failed": failed,
            "items": checks,
        },
    }


def write_manifest(results_path: Path, results_bytes: bytes) -> None:
    source_sha = {
        rel: _sha256_file(ROOT / rel) for rel in SOURCE_FILES
    }
    manifest = {
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "lane": LANE,
        "owner": OWNER,
        "round": 15,
        "results_file": "data/results.json",
        "results_sha256": hashlib.sha256(results_bytes).hexdigest(),
        "results_bytes": len(results_bytes),
        "parameters": CAPS,
        "source_sha256": source_sha,
    }
    (LANE_DIR / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def main() -> None:
    results = compute()
    results_path = LANE_DIR / "data" / "results.json"
    results_bytes = (
        json.dumps(results, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    results_path.write_bytes(results_bytes)
    write_manifest(results_path, results_bytes)
    print(
        "wrote %s (%d bytes, sha256=%s); checks %d/%d passed"
        % (
            results_path,
            len(results_bytes),
            hashlib.sha256(results_bytes).hexdigest(),
            results["checks"]["total"] - results["checks"]["failed"],
            results["checks"]["total"],
        )
    )


if __name__ == "__main__":
    main()
