"""Independent replication + adversarial audit for Round-9 object discovery.

Builds fresh computations for
* `experiments/round9_object_rule184` (Rule-184 particle discovery/certificate),
* `experiments/round9_object_theory` (moving-frame objects, extraction,
  common-task economy comparison, natural boundaries, identifiability),
and cross-checks the values against the target lanes' committed
``data/results.json`` files when present (read as data only; no target module is
imported).  ``experiments/round9_object_rule110`` is absent in this checkout and
is recorded as not available for replication.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import boundaries as bd
from . import ca_line as cl
from . import cyber as cy
from . import frames as fr
from . import mealy as ml

ROOT = Path(__file__).resolve().parents[2]
RULE184_RESULTS = ROOT / "experiments/round9_object_rule184/data/results.json"
THEORY_RESULTS = ROOT / "experiments/round9_object_theory/data/results.json"
RULE110_DIR = ROOT / "experiments/round9_object_rule110"


# ---------------------------------------------------------------------------
# Rule-184 lane replication
# ---------------------------------------------------------------------------

RULE184_TRANSDUCER_ALTERNATIVES = [
    ("canonical_w2_v1_10", 2, 1, (1, 0), "window_word"),
    ("canonical_w2_v1_10_leading", 2, 1, (1, 0), "leading_bit"),
    ("canonical_w2_v1_10_trailing", 2, 1, (1, 0), "trailing_bit"),
    ("narrow_w1_v1_1", 1, 1, (1,), "window_word"),
    ("wide_w3_v1_100", 3, 1, (1, 0, 0), "window_word"),
    ("wide_w4_v1_1000", 4, 1, (1, 0, 0, 0), "window_word"),
    ("anchored_leading_w2_v1_01", 2, 1, (0, 1), "window_word"),
    ("static_w2_v0_10", 2, 0, (1, 0), "window_word"),
    ("wrong_speed_w2_v2_10", 2, 2, (1, 0), "window_word"),
    ("wrong_speed_w2_vm1_10", 2, -1, (1, 0), "window_word"),
]


def _control_report(sim: cl.LineSim, widths, velocities, max_period, horizon, onsets):
    disc = cl.discover_rigid_windows(
        sim, widths=widths, velocities=velocities, max_period=max_period,
        horizon=horizon, onsets=onsets,
    )
    collapsed = cl.collapse_minimal_onset(disc["records"])
    moving = [r for r in collapsed if r["moving"]]
    static = [r for r in collapsed if not r["moving"]]
    localized = []
    not_localized = []
    for rec in collapsed:
        anchor = int(rec["anchors"][0])
        loc = cl.trajectory_localization(
            sim, int(rec["onset"]), horizon, anchor, int(rec["v"]), int(rec["w"])
        )
        item = {"record": rec, "localization": loc}
        if loc["localized"]:
            localized.append(item)
        else:
            not_localized.append(item)
    return {
        "rule": sim.rule,
        "seed": list(sim.marked),
        "raw_record_count": len(disc["records"]),
        "collapsed_record_count": len(collapsed),
        "collapsed_moving_records": moving,
        "collapsed_static_records": static,
        "collapsed_moving_velocities": sorted({int(r["v"]) for r in moving}),
        "collapsed_static_velocities": sorted({int(r["v"]) for r in static}),
        "localized_record_count": len(localized),
        "localized_moving_count": sum(1 for x in localized if x["record"]["moving"]),
        "localized_static_count": sum(1 for x in localized if not x["record"]["moving"]),
        "localized_records": localized,
        "nonlocalized_record_count": len(not_localized),
        "nonlocalized_examples": not_localized[:3],
        "records": disc["records"],
        "scanned_candidates": disc["scanned_candidates"],
    }


def rule184_replication() -> Dict[str, Any]:
    rule = 184
    steps = 16
    horizon = 16
    widths = [1, 2, 3, 4]
    velocities = [-2, -1, 0, 1, 2]
    max_period = 3

    truth = cl.truth_table(rule)
    traffic_checks = [
        {
            "triple": f"{row['l']}{row['c']}{row['h']}",
            "out": row["out"],
            "formula": cl.traffic_formula(row["l"], row["c"], row["h"]),
            "match": row["out"] == cl.traffic_formula(row["l"], row["c"], row["h"]),
        }
        for row in truth
    ]
    repo_conventions = []
    for name, r, fn in [
        ("rule90_y_eq_l_xor_h", 90, lambda l, c, h: l ^ h),
        ("rule102_y_eq_c_xor_h", 102, lambda l, c, h: c ^ h),
        ("rule170_y_eq_h", 170, lambda l, c, h: h),
    ]:
        ok = all(
            cl.rule_bit(r, l, c, h) == fn(l, c, h)
            for l in (0, 1)
            for c in (0, 1)
            for h in (0, 1)
        )
        repo_conventions.append({"name": name, "rule": r, "all_triples_match": ok})

    sim = cl.LineSim(rule, [0], steps)
    positions_by_t = [sim.nonzero_positions(t) for t in range(steps + 1)]
    exact_single_one_at_t = all(p == [t] for t, p in enumerate(positions_by_t))
    induction = {
        "f_0_1_0": cl.rule_bit(rule, 0, 1, 0),
        "f_1_0_0": cl.rule_bit(rule, 1, 0, 0),
        "f_0_0_1": cl.rule_bit(rule, 0, 0, 1),
        "f_0_0_0": cl.rule_bit(rule, 0, 0, 0),
        "induction_hypotheses_hold": (
            cl.rule_bit(rule, 0, 1, 0) == 0
            and cl.rule_bit(rule, 1, 0, 0) == 1
            and cl.rule_bit(rule, 0, 0, 1) == 0
            and cl.rule_bit(rule, 0, 0, 0) == 0
        ),
    }

    disc = cl.discover_rigid_windows(
        sim, widths=widths, velocities=velocities, max_period=max_period,
        horizon=horizon, onsets=[0],
    )
    moving = [r for r in disc["records"] if r["moving"]]
    static = [r for r in disc["records"] if not r["moving"]]
    canonical_record = next(
        r for r in moving if r["w"] == 2 and r["v"] == 1 and r["pattern"] == "10"
    )
    canonical_loc = cl.trajectory_localization(sim, 0, horizon, 0, 1, 2)

    cert = cl.moving_region_certificate(sim, w=2, v=1, anchor=0, horizon=16)
    vel_ref = cl.velocity_refutation_table(sim, 0, 2, 1, velocities)

    transducers: Dict[str, Any] = {}
    for name, w, v, init_word, mode in RULE184_TRANSDUCER_ALTERNATIVES:
        t = cl.build_moore_window_transducer(rule, w, v, init_word, output_mode=mode)
        t["name"] = name
        transducers[name] = t

    # Adversarial initial-state-set and readout convention comparisons.
    all_states_variants = {}
    for w, v, mode in [
        (2, 1, "window_word"),
        (1, 1, "window_word"),
        (3, 1, "window_word"),
        (3, 1, "edge_pair"),
    ]:
        t = cl.build_moore_window_transducer(rule, w, v, "all", output_mode=mode)
        t["name"] = f"all_states_w{w}_v{v}_{mode}"
        all_states_variants[t["name"]] = t
    w3_edge_reachable = cl.build_moore_window_transducer(
        rule, 3, 1, (1, 0, 0), output_mode="edge_pair"
    )
    w3_edge_reachable["name"] = "reachable_w3_v1_edge_pair"
    all_states_variants[w3_edge_reachable["name"]] = w3_edge_reachable

    canonical_t = transducers["canonical_w2_v1_10"]
    sensors = cl.sensor_analysis(canonical_t)
    sensors_leading = cl.sensor_analysis(transducers["canonical_w2_v1_10_leading"])
    static_decay = cl.static_zero_input_decay(rule, 2, (1, 0), 4)

    # Alternative regions / frames / speeds.
    static_far = cl.moving_region_certificate(sim, w=2, v=0, anchor=12, horizon=4)
    static_behind = cl.moving_region_certificate(sim, w=2, v=0, anchor=-6, horizon=4)
    static_on_path = cl.moving_region_certificate(sim, w=2, v=0, anchor=0, horizon=6)
    wrong_v2 = cl.moving_region_certificate(sim, w=2, v=2, anchor=0, horizon=6)
    wrong_vm1 = cl.moving_region_certificate(sim, w=2, v=-1, anchor=0, horizon=6)
    wide3_records = [r for r in disc["records"] if r["w"] == 3 and r["v"] == 1 and r["p"] == 1]
    wide4_records = [r for r in disc["records"] if r["w"] == 4 and r["v"] == 1 and r["p"] == 1]
    narrow1_records = [r for r in disc["records"] if r["w"] == 1 and r["v"] == 1 and r["p"] == 1]

    # Adjacent-particle interaction bounded cases.
    interaction_cases: Dict[str, Any] = {}
    for name, seed in [
        ("adjacent_pair_11", [0, 1]),
        ("two_cars_gap_101", [0, 2]),
        ("sensor_trigger_1011", [0, 2, 3]),
    ]:
        isim = cl.LineSim(rule, seed, horizon)
        idisc = cl.discover_rigid_windows(
            isim, widths=widths, velocities=velocities, max_period=max_period,
            horizon=horizon, onsets=[0, 1, 2, 3],
        )
        interaction_cases[name] = {
            "seed": seed,
            "positions_by_t": [isim.nonzero_positions(t) for t in range(horizon + 1)],
            "scanned_candidates": idisc["scanned_candidates"],
            "raw_record_count": len(idisc["records"]),
            "records": idisc["records"],
            "records_minimal_onset": cl.collapse_minimal_onset(idisc["records"]),
            "moving_records_minimal_onset": cl.collapse_minimal_onset(
                [r for r in idisc["records"] if r["moving"]]
            ),
            "onset0_moving_records": [
                r for r in idisc["records"] if r["moving"] and r["onset"] == 0
            ],
            "onset0_moving_count": sum(
                1 for r in idisc["records"] if r["moving"] and r["onset"] == 0
            ),
            "static_record_count": sum(1 for r in idisc["records"] if not r["moving"]),
        }
    trigger_sim = cl.LineSim(rule, [0, 2, 3], 4)
    trigger_witness = {
        "word_t0_window_0_1": cl.word_str(cl.window_word(trigger_sim, 0, 0, 2)),
        "ahead_bits_t0_offsets_2_3": cl.word_str(
            tuple(trigger_sim.bit_at(0, 2 + k) for k in range(2))
        ),
        "word_t1_window_1_2": cl.word_str(cl.window_word(trigger_sim, 1, 1, 2)),
        "matches_transition": (
            cl.word_str(cl.window_word(trigger_sim, 0, 0, 2)) == "10"
            and cl.word_str(tuple(trigger_sim.bit_at(0, 2 + k) for k in range(2))) == "11"
            and cl.word_str(cl.window_word(trigger_sim, 1, 1, 2)) == "11"
        ),
    }

    # Negative and sign controls.
    controls: Dict[str, Any] = {}
    empty_sim = cl.LineSim(rule, [], horizon)
    empty_disc = cl.discover_rigid_windows(
        empty_sim, widths=widths, velocities=velocities, max_period=max_period,
        horizon=horizon, onsets=[0, 1],
    )
    controls["rule184_empty_seed"] = {
        "rule": 184,
        "seed": [],
        "record_count": len(empty_disc["records"]),
        "records": empty_disc["records"],
        "scanned_candidates": empty_disc["scanned_candidates"],
    }
    for cname, crule in [
        ("rule0_single_car_seed", 0),
        ("rule204_single_car_seed", 204),
        ("rule90_single_car_seed", 90),
        ("rule170_single_car_seed", 170),
    ]:
        csim = cl.LineSim(crule, [0], horizon)
        ctrl = _control_report(
            csim, widths, velocities, max_period, horizon, onsets=[0, 1]
        )
        if crule == 90:
            ctrl["interpretation"] = (
                "light-cone edge cells at +t and -t stay 1; rigidity scan admits them "
                "as constant '1' windows at speeds +/-1; the support-containment "
                "localization filter rejects every one of them."
            )
        controls[cname] = ctrl

    holes_sim = cl.LineSim(rule, [0], 8, background=1)
    holes_disc = cl.discover_rigid_windows(
        holes_sim, widths=[1, 2], velocities=velocities, max_period=2,
        horizon=8, onsets=[0],
    )
    hole_positions = [holes_sim.defect_positions(t) for t in range(9)]
    controls["rule184_all_ones_bg_single_hole"] = {
        "rule": 184,
        "background": 1,
        "marked_hole": 0,
        "hole_positions_by_t": hole_positions,
        "hole_velocity": -1 if all(pos == [-t] for t, pos in enumerate(hole_positions)) else None,
        "record_count": len(holes_disc["records"]),
        "moving_records": [r for r in holes_disc["records"] if r["moving"]],
        "static_records": [r for r in holes_disc["records"] if not r["moving"]],
        "moving_velocities": sorted(
            {int(r["v"]) for r in holes_disc["records"] if r["moving"]}
        ),
        "records": holes_disc["records"],
        "scanned_candidates": holes_disc["scanned_candidates"],
    }

    cost_table = [
        {
            "name": name,
            "w": t["w"],
            "v": t["v"],
            "initial_spec": t["initial_spec"],
            "output_mode": t["output_mode"],
            "input_offsets": t["input_offsets"],
            "reachable_state_count": t["reachable_state_count"],
            "minimal_states": t["minimal_states"],
            "cost": t["cost"],
        }
        for name, t in transducers.items()
    ]

    return {
        "rule": rule,
        "caps": {
            "steps": steps,
            "horizon": horizon,
            "widths": widths,
            "velocities": velocities,
            "max_period": max_period,
            "single_car_onsets": [0],
            "interaction_onsets": [0, 1, 2, 3],
            "control_onsets": [0, 1],
            "anchor_scan": (
                "all anchors with the t=0 window inside the declared finite scan "
                "range [seed_lo-(steps+2), seed_hi+(steps+2)]"
            ),
        },
        "model": {
            "rule_convention": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "traffic_semantics_checks": traffic_checks,
            "repo_rule_convention_checks": repo_conventions,
            "line_representation": "exact defect-position sets; no finite padding needed",
        },
        "single_car": {
            "seed": [0],
            "positions_by_t": positions_by_t,
            "exact_single_one_at_t": exact_single_one_at_t,
            "induction_checks": induction,
            "discovery_scanned_candidates": disc["scanned_candidates"],
            "discovery_record_count": len(disc["records"]),
            "discovery_records": disc["records"],
            "discovery_moving_records": moving,
            "discovery_static_records": static,
            "moving_record_count": len(moving),
            "static_record_count": len(static),
            "distinct_moving_velocities": sorted({r["v"] for r in moving}),
            "distinct_moving_periods": sorted({r["p"] for r in moving}),
            "distinct_moving_widths": sorted({r["w"] for r in moving}),
            "canonical_w2_v1_record": canonical_record,
            "canonical_w2_v1_localization": canonical_loc,
        },
        "certificate": {
            "region": cert,
            "velocity_refutation_table": vel_ref,
            "long_horizon_word_constant": all(wd == "10" for wd in cert["window_words"]),
            "long_horizon_input_constant": all(s == "00" for s in cert["boundary_input_stream"]),
            "long_horizon_output_constant": all(s == "10" for s in cert["boundary_output_stream"]),
        },
        "transducers": transducers,
        "all_states_variants": all_states_variants,
        "sensors": {
            "full_word_readout": sensors,
            "leading_bit_readout": sensors_leading,
        },
        "static_decay": static_decay,
        "adversarial": {
            "static_far_ahead_zero_signal": {
                "certificate": static_far,
                "all_window_words_zero": all(wd == "00" for wd in static_far["window_words"]),
            },
            "static_behind_zero_signal": {
                "certificate": static_behind,
                "all_window_words_zero": all(wd == "00" for wd in static_behind["window_words"]),
            },
            "static_on_path_transient": {
                "certificate": static_on_path,
                "words": static_on_path["window_words"],
                "periodic_from_t0": len(set(static_on_path["window_words"])) == 1,
            },
            "wrong_speed_v2": {
                "certificate": wrong_v2,
                "words": wrong_v2["window_words"],
                "periodic_from_t0": len(set(wrong_v2["window_words"])) == 1,
                "has_10_in_discovery": any(r["v"] == 2 for r in moving),
            },
            "wrong_speed_vm1": {
                "certificate": wrong_vm1,
                "words": wrong_vm1["window_words"],
                "periodic_from_t0": len(set(wrong_vm1["window_words"])) == 1,
                "has_10_in_discovery": any(r["v"] == -1 for r in moving),
            },
            "wider_windows": {
                "w3_records": wide3_records,
                "w4_records": wide4_records,
                "w3_transducer_cost": transducers["wide_w3_v1_100"]["cost"],
                "w4_transducer_cost": transducers["wide_w4_v1_1000"]["cost"],
            },
            "narrower_window": {
                "w1_records": narrow1_records,
                "w1_transducer_cost": transducers["narrow_w1_v1_1"]["cost"],
            },
            "leading_anchor_w2_01": {
                "transducer_cost": transducers["anchored_leading_w2_v1_01"]["cost"],
                "reachable_states": transducers["anchored_leading_w2_v1_01"]["reachable_states"],
            },
            "cost_table": cost_table,
            "interaction_cases": interaction_cases,
            "sensor_trigger_witness": trigger_witness,
        },
        "controls": controls,
    }


# ---------------------------------------------------------------------------
# Object-theory lane replication
# ---------------------------------------------------------------------------

def object_theory_replication() -> Dict[str, Any]:
    closed = fr.rule184_width2_closed_form_check()

    portraits = []
    for width in (1, 2, 3, 4):
        for speed in (-1, 0, 1):
            T = fr.moving_region_transducer(184, width, speed)
            part, rounds = ml.eventual_partition(T)
            portraits.append(
                {
                    "rule": 184,
                    "width": width,
                    "speed": speed,
                    "input_ports": list(T.input_ports),
                    "output_ports": list(T.output_ports),
                    "profile": ml.cost_profile(T),
                    "eventual_partition": list(part),
                    "refinement_rounds": rounds,
                    "persistent": ml.persistent_report(T, background_input=0, zero_output=0),
                }
            )

    fps = fr.frame_persistence_summary()
    frames = fr.frame_family(N=6, max_width=4, speeds=(-1, 0, 1))
    economy = fr.economy_comparison(184, 6, 3, [[0], [1], [2]], frames)
    gauge = fr.translation_gauge_check()

    ca_objects = {
        "rule184_w1_v1": cy.ca_object_report(184, 1, 1, accepting_state=1),
        "rule184_w2_v1": cy.ca_object_report(184, 2, 1, accepting_state=1),
        "rule184_w3_v1": cy.ca_object_report(184, 3, 1, accepting_state=1),
        "rule204_w1_v0": cy.ca_object_report(204, 1, 0, accepting_state=1),
    }
    toy = cy.toy_extraction_report()
    w3_witness = cy.width3_edge_memory_witness()
    natural = bd.all_rules_boundary_scan(N=5, horizon=3)
    ident = cy.identifiability_report()
    collisions = cy.profile_collision_scan()
    trivial = ident["trivial_vs_object_identical_cost"]

    return {
        "moving_frame": {
            "rule184_width2_closed_form": closed,
            "rule184_portraits": portraits,
            "frame_persistence_summary": fps,
            "translation_gauge_check": gauge,
        },
        "sensor_actuator_memory_environment": {
            "toy_machines": toy,
            "ca_objects": ca_objects,
            "width3_edge_memory_witness": w3_witness,
        },
        "economy_comparison": {"rule184_ring6_h3_worldline": economy},
        "natural_boundaries": natural,
        "identifiability_and_controls": {
            "identifiability": ident,
            "profile_collision_scan": collisions,
            "trivial_vs_object_identical_cost": trivial,
        },
    }


# ---------------------------------------------------------------------------
# Extra adversarial tests (beyond direct replication)
# ---------------------------------------------------------------------------

def adversarial_tests(rule184_rep: Dict[str, Any], theory_rep: Dict[str, Any]) -> List[Dict[str, Any]]:
    tests: List[Dict[str, Any]] = []
    rule = 184
    steps = horizon = 16
    widths = [1, 2, 3, 4]
    velocities = [-2, -1, 0, 1, 2]

    # ADV-01 mirror-rule sign symmetry: rule 226 (left-right mirror of 184)
    sim226 = cl.LineSim(226, [0], steps)
    pos226 = [sim226.nonzero_positions(t) for t in range(steps + 1)]
    disc226 = cl.discover_rigid_windows(
        sim226, widths=widths, velocities=velocities, max_period=3,
        horizon=horizon, onsets=[0],
    )
    moving226 = [r for r in disc226["records"] if r["moving"]]
    tests.append(
        {
            "id": "ADV-01-mirror-rule-sign-symmetry",
            "description": (
                "rule 226 is the left-right mirror of rule 184; a single car must "
                "move left (v=-1). Discovery must derive the velocity from the data, "
                "not from a hardcoded right-moving template."
            ),
            "observed": {
                "positions_by_t": pos226,
                "positions_are_minus_t": all(p == [-t] for t, p in enumerate(pos226)),
                "moving_record_count": len(moving226),
                "moving_velocities": sorted({r["v"] for r in moving226}),
                "static_record_count": sum(1 for r in disc226["records"] if not r["moving"]),
                "patterns_w2": sorted(r["pattern"] for r in moving226 if r["w"] == 2),
            },
            "passed": (
                all(p == [-t] for t, p in enumerate(pos226))
                and len(moving226) == 10
                and sorted({r["v"] for r in moving226}) == [-1]
                and sum(1 for r in disc226["records"] if not r["moving"]) == 0
            ),
        }
    )

    # ADV-02 shifted seed: discovery is translational, anchors follow the seed.
    sim5 = cl.LineSim(rule, [5], steps)
    disc5 = cl.discover_rigid_windows(
        sim5, widths=widths, velocities=velocities, max_period=3,
        horizon=horizon, onsets=[0],
    )
    expected_anchors = {
        (r["w"], r["pattern"]): [a + 5 for a in r["anchors"]]
        for r in rule184_rep["single_car"]["discovery_moving_records"]
    }
    got_anchors = {
        (r["w"], r["pattern"]): r["anchors"] for r in disc5["records"]
    }
    cert5 = cl.moving_region_certificate(sim5, w=2, v=1, anchor=5, horizon=16)
    tests.append(
        {
            "id": "ADV-02-shifted-seed-translational-covariance",
            "description": "seed {5} should yield the same rigid family with anchors shifted by +5.",
            "observed": {
                "record_count": len(disc5["records"]),
                "anchors_shift_match": got_anchors == expected_anchors,
                "certificate_spacetime_sha256": cert5["spacetime_sha256"],
                "certificate_words": cert5["window_words"][:3],
                "words_constant_10": all(w == "10" for w in cert5["window_words"]),
            },
            "passed": (
                len(disc5["records"]) == 10
                and got_anchors == expected_anchors
                and all(w == "10" for w in cert5["window_words"])
                and cert5["spacetime_sha256"]
                != rule184_rep["certificate"]["region"]["spacetime_sha256"]
            ),
        }
    )

    # ADV-03 declared scan caps: widening widths/velocities/period adds only cap artefacts.
    sim = cl.LineSim(rule, [0], steps)
    disc_w5 = cl.discover_rigid_windows(
        sim, widths=[1, 2, 3, 4, 5], velocities=velocities, max_period=3,
        horizon=horizon, onsets=[0],
    )
    w5 = [r for r in disc_w5["records"] if r["w"] == 5]
    disc_v7 = cl.discover_rigid_windows(
        sim, widths=widths, velocities=[-3, -2, -1, 0, 1, 2, 3], max_period=3,
        horizon=horizon, onsets=[0],
    )
    disc_p5 = cl.discover_rigid_windows(
        sim, widths=widths, velocities=velocities, max_period=5,
        horizon=horizon, onsets=[0],
    )
    tests.append(
        {
            "id": "ADV-03-scan-caps-are-declared-and-derived",
            "description": (
                "the bounded search caps must be explicit and must not hide candidate "
                "velocities; widening widths adds only wider copies, widening "
                "velocities to +/-3 adds no new velocity, widening max_period keeps p=1."
            ),
            "observed": {
                "single_car_scanned_candidates": rule184_rep["single_car"]["discovery_scanned_candidates"],
                "w5_record_count": len(w5),
                "w5_velocities": sorted({r["v"] for r in w5}),
                "w5_present": len(w5) == 5,
                "v7_scanned_candidates": disc_v7["scanned_candidates"],
                "v7_record_count": len(disc_v7["records"]),
                "v7_velocities": sorted({r["v"] for r in disc_v7["records"]}),
                "p5_record_count": len(disc_p5["records"]),
                "p5_periods": sorted({r["p"] for r in disc_p5["records"]}),
            },
            "passed": (
                len(w5) == 5
                and sorted({r["v"] for r in w5}) == [1]
                and sorted({r["v"] for r in disc_v7["records"]}) == [1]
                and sorted({r["p"] for r in disc_p5["records"]}) == [1]
            ),
        }
    )

    # ADV-04 chaotic / additive negatives rejected by localization.
    sim90 = cl.LineSim(90, [0], horizon)
    disc90 = cl.discover_rigid_windows(
        sim90, widths=widths, velocities=velocities, max_period=3,
        horizon=horizon, onsets=[0, 1],
    )
    collapse90 = cl.collapse_minimal_onset(disc90["records"])
    localized90 = 0
    for rec in collapse90:
        loc = cl.trajectory_localization(
            sim90, int(rec["onset"]), horizon, int(rec["anchors"][0]),
            int(rec["v"]), int(rec["w"]),
        )
        localized90 += int(loc["localized"])

    sim30 = cl.LineSim(30, [0], horizon)
    disc30 = cl.discover_rigid_windows(
        sim30, widths=widths, velocities=velocities, max_period=3,
        horizon=horizon, onsets=[0, 1],
    )
    collapse30 = cl.collapse_minimal_onset(disc30["records"])
    localized30 = 0
    for rec in collapse30:
        loc = cl.trajectory_localization(
            sim30, int(rec["onset"]), horizon, int(rec["anchors"][0]),
            int(rec["v"]), int(rec["w"]),
        )
        localized30 += int(loc["localized"])

    dense_seed = [-5, -3, -2, 0, 1, 3, 4, 6]
    sim_dense = cl.LineSim(rule, dense_seed, 12)
    disc_dense = cl.discover_rigid_windows(
        sim_dense, widths=[1, 2, 3], velocities=[-2, -1, 0, 1, 2], max_period=2,
        horizon=12, onsets=[0, 1],
    )
    collapse_dense = cl.collapse_minimal_onset(disc_dense["records"])
    localized_dense = 0
    for rec in collapse_dense:
        loc = cl.trajectory_localization(
            sim_dense, int(rec["onset"]), 12, int(rec["anchors"][0]),
            int(rec["v"]), int(rec["w"]),
        )
        localized_dense += int(loc["localized"])
    tests.append(
        {
            "id": "ADV-04-chaotic-and-dense-negatives",
            "description": (
                "additive (rule 90), chaotic (rule 30) and multiple-interacting (dense "
                "rule 184) controls must not yield localized single-object records."
            ),
            "observed": {
                "rule90_raw_records": len(disc90["records"]),
                "rule90_collapsed_records": len(collapse90),
                "rule90_localized_records": localized90,
                "rule30_raw_records": len(disc30["records"]),
                "rule30_collapsed_records": len(collapse30),
                "rule30_localized_records": localized30,
                "rule30_velocities": sorted({r["v"] for r in collapse30}),
                "dense_rule184_raw_records": len(disc_dense["records"]),
                "dense_rule184_collapsed_records": len(collapse_dense),
                "dense_rule184_localized_records": localized_dense,
            },
            "passed": (
                localized90 == 0
                and localized30 == 0
                and localized_dense == 0
                and len(disc90["records"]) == 48
                and len(collapse90) == 34
            ),
        }
    )

    # ADV-05 direct persistence + independent hash recomputation.
    direct = rule184_rep["certificate"]["region"]
    tests.append(
        {
            "id": "ADV-05-direct-persistence-and-hash",
            "description": (
                "the claimed object must persist under direct simulation for the "
                "declared window and the SHA-256 certificate must reproduce exactly."
            ),
            "observed": {
                "exact_single_one_at_t": rule184_rep["single_car"]["exact_single_one_at_t"],
                "induction_hypotheses_hold": rule184_rep["single_car"]["induction_checks"][
                    "induction_hypotheses_hold"
                ],
                "window_words_constant": rule184_rep["certificate"]["long_horizon_word_constant"],
                "input_constant": rule184_rep["certificate"]["long_horizon_input_constant"],
                "spacetime_sha256": direct["spacetime_sha256"],
                "window_word_sha256": direct["window_word_sha256"],
                "boundary_input_sha256": direct["boundary_input_sha256"],
                "boundary_output_sha256": direct["boundary_output_sha256"],
                "canonical_localized": rule184_rep["single_car"][
                    "canonical_w2_v1_localization"
                ]["localized"],
            },
            "passed": (
                rule184_rep["single_car"]["exact_single_one_at_t"]
                and rule184_rep["single_car"]["induction_checks"]["induction_hypotheses_hold"]
                and rule184_rep["certificate"]["long_horizon_word_constant"]
                and rule184_rep["certificate"]["long_horizon_input_constant"]
                and rule184_rep["single_car"]["canonical_w2_v1_localization"]["localized"]
            ),
        }
    )

    # ADV-06 initial-state-set and readout convention sensitivity.
    canon = rule184_rep["transducers"]["canonical_w2_v1_10"]
    all2 = rule184_rep["all_states_variants"]["all_states_w2_v1_window_word"]
    w1 = rule184_rep["transducers"]["narrow_w1_v1_1"]
    all1 = rule184_rep["all_states_variants"]["all_states_w1_v1_window_word"]
    w3 = rule184_rep["transducers"]["wide_w3_v1_100"]
    all3_wp = rule184_rep["all_states_variants"]["all_states_w3_v1_window_word"]
    all3_ep = rule184_rep["all_states_variants"]["all_states_w3_v1_edge_pair"]
    reach3_ep = rule184_rep["all_states_variants"]["reachable_w3_v1_edge_pair"]
    object_theory_w3_q = next(
        p["profile"]["q"]
        for p in theory_rep["moving_frame"]["rule184_portraits"]
        if p["width"] == 3 and p["speed"] == 1
    )
    restricted_consistent = all(
        all2["reachable_transition_table"].get(state, {}).get(inp) == out
        for state, row in canon["reachable_transition_table"].items()
        for inp, out in row.items()
    )
    tests.append(
        {
            "id": "ADV-06-initial-state-set-and-readout-convention",
            "description": (
                "quotient size depends on both the declared initial-state set and the "
                "declared readout: w2 v1 full-word gives 3 (reachable from '10') vs 4 "
                "(all 4 states); w3 v1 edge-pair readout gives 7 over all 8 states "
                "(matching the object-theory lane) vs 5 restricted to the 6 states "
                "reachable from '100'; full-word readout gives 6 (reachable) / 8 (all). "
                "Transitions agree on the common reachable subset."
            ),
            "observed": {
                "w2_reachable_window_word_q": canon["minimal_states"],
                "w2_all_states_window_word_q": all2["minimal_states"],
                "w1_reachable_q": w1["minimal_states"],
                "w1_all_states_q": all1["minimal_states"],
                "w3_reachable_window_word_q": w3["minimal_states"],
                "w3_all_states_window_word_q": all3_wp["minimal_states"],
                "w3_all_states_edge_pair_q": all3_ep["minimal_states"],
                "w3_reachable_edge_pair_q": reach3_ep["minimal_states"],
                "object_theory_w3_portrait_q": object_theory_w3_q,
                "w2_all_states_reachable_subset_transitions_match": restricted_consistent,
                "w2_all_states_contains_unreachable_00": "00" in all2["reachable_states"],
            },
            "passed": (
                canon["minimal_states"] == 3
                and all2["minimal_states"] == 4
                and w1["minimal_states"] == 2
                and all1["minimal_states"] == 2
                and w3["minimal_states"] == 6
                and all3_wp["minimal_states"] == 8
                and all3_ep["minimal_states"] == 7
                and all3_ep["minimal_states"] == object_theory_w3_q
                and reach3_ep["minimal_states"] == 5
                and restricted_consistent
                and "00" in all2["reachable_states"]
            ),
        }
    )

    # ADV-07 readout convention sensitivity: full word vs edge pair (width 3).
    w3_ca = theory_rep["sensor_actuator_memory_environment"]["ca_objects"]["rule184_w3_v1"]
    w3_wit = theory_rep["sensor_actuator_memory_environment"]["width3_edge_memory_witness"]
    tests.append(
        {
            "id": "ADV-07-readout-convention-sensitivity",
            "description": (
                "hidden-memory verdict is readout-relative: edge-pair readout reports "
                "q_io=4, q_eventual=7 for rule184 w3 v1, while the full-word readout "
                "used by the rule-184 lane identifies the state (no hidden memory)."
            ),
            "observed": {
                "edge_pair_q_io": w3_ca["memory"]["q_io_signature_classes"],
                "edge_pair_q_eventual": w3_ca["memory"]["q_eventual"],
                "edge_pair_memory_beyond_io": w3_ca["memory"]["memory_beyond_io"],
                "full_word_reachable_states": w3["reachable_state_count"],
                "full_word_q_io": w3["q_io_signature_classes"],
                "full_word_q_inf": w3["minimal_states"],
                "full_word_memory_beyond_io": w3["minimal_states"] > w3["q_io_signature_classes"],
                "witness_same_current_edges": w3_wit["same_current_edges"],
                "witness_distinguishing_word": w3_wit["distinguishing"]["word"],
                "witness_outputs_a": w3_wit["distinguishing"]["outputs_a"],
                "witness_outputs_b": w3_wit["distinguishing"]["outputs_b"],
            },
            "passed": (
                w3_ca["memory"]["q_io_signature_classes"] == 4
                and w3_ca["memory"]["q_eventual"] == 7
                and w3_ca["memory"]["memory_beyond_io"] is True
                and w3["q_io_signature_classes"] == w3["minimal_states"]
                and w3_wit["same_current_edges"] is True
                and w3_wit["distinguishing"]["word"] == [0, 0]
                and w3_wit["distinguishing"]["outputs_a"] == [1, 1]
                and w3_wit["distinguishing"]["outputs_b"] == [1, 0]
            ),
        }
    )

    # ADV-08 identical-cost trivial region / no agency from profile.
    trivial = theory_rep["identifiability_and_controls"]["trivial_vs_object_identical_cost"]
    ident = theory_rep["identifiability_and_controls"]["identifiability"]
    tests.append(
        {
            "id": "ADV-08-identifiability-no-agency-from-profile",
            "description": (
                "a trivial transient region and a persistent particle frame share an "
                "identical economy profile; behavior-equivalent feedthrough/tracker "
                "machines share all extraction verdicts while raw state differs."
            ),
            "observed": {
                "profiles_equal": trivial["profiles_equal"],
                "persistence_status_differs": trivial["persistence_status_differs"],
                "object_persistent": trivial["object"]["persistent"]["nontrivial_persistent_mode"],
                "trivial_persistent": trivial["trivial"]["persistent"]["nontrivial_persistent_mode"],
                "agency_behavioral_equal": ident["agency_limit"][
                    "behavioral_equal_feedthrough_vs_hidden_tracker"
                ],
                "agency_verdicts_equal": ident["agency_limit"]["behavioral_verdicts_equal"],
                "feedthrough_reachable_raw_states": ident["agency_limit"][
                    "feedthrough_reachable_raw_states"
                ],
                "hidden_tracker_reachable_raw_states": ident["agency_limit"][
                    "hidden_tracker_reachable_raw_states"
                ],
                "gauge_minimal_profiles_equal": ident["gauge"]["minimal_profiles_all_equal"],
                "gauge_raw_states": [
                    ident["gauge"]["latch_raw_states"],
                    ident["gauge"]["gauge_expansion_raw_states"],
                ],
            },
            "passed": (
                trivial["profiles_equal"] is True
                and trivial["persistence_status_differs"] is True
                and ident["agency_limit"]["behavioral_equal_feedthrough_vs_hidden_tracker"]
                and ident["agency_limit"]["behavioral_verdicts_equal"]
                and ident["gauge"]["minimal_profiles_all_equal"]
            ),
        }
    )

    # ADV-09 economy-profile collisions across dynamics.
    coll = theory_rep["identifiability_and_controls"]["profile_collision_scan"]
    tests.append(
        {
            "id": "ADV-09-economy-profile-collisions",
            "description": (
                "the declared economy profile alone does not identify dynamics or "
                "persistence: many rule/width/speed transducers share a profile with "
                "both persistent and non-persistent members."
            ),
            "observed": {
                "transducers_scanned": coll["transducers_scanned"],
                "distinct_profiles": coll["distinct_profiles"],
                "equal_profile_unordered_pairs": coll["equal_profile_unordered_pairs"],
                "equal_profile_pairs_differing_persistence": coll[
                    "equal_profile_pairs_differing_persistence"
                ],
                "profile_groups_with_differing_persistence": coll[
                    "profile_groups_with_differing_persistence"
                ],
            },
            "passed": (
                coll["transducers_scanned"] == 2304
                and coll["distinct_profiles"] == 6
                and coll["equal_profile_unordered_pairs"] == 726148
                and coll["equal_profile_pairs_differing_persistence"] == 254000
            ),
        }
    )

    # ADV-10 alternative-boundary economy comparison.
    econ = theory_rep["economy_comparison"]["rule184_ring6_h3_worldline"]
    micro_prof = econ["microscopic_row"]["profile"]
    w1_candidates = [
        c for c in econ["candidates"]
        if c["frame"] == {"a": 0, "width": 1, "speed": 1}
    ]
    tests.append(
        {
            "id": "ADV-10-alternative-boundaries-common-task",
            "description": (
                "72 frames, 13 admissible, 59 rejected; all admissible and the "
                "microscopic row realize the same 8 output streams; Pareto-minimal set "
                "is exactly {microscopic_row, a=0,w=1,v=1}."
            ),
            "observed": {
                "obs_stream_count": econ["obs_stream_count"],
                "candidate_count": len(econ["candidates"]),
                "rejected_count": econ["rejected_count"],
                "pareto_labels": econ["pareto_labels"],
                "all_observable_streams_match": econ["all_observable_streams_match"],
                "microscopic_profile": micro_prof,
                "w1_candidate_profile": w1_candidates[0]["profile"] if w1_candidates else None,
                "dominance_count": len(econ["dominance"]),
            },
            "passed": (
                econ["obs_stream_count"] == 8
                and len(econ["candidates"]) == 13
                and econ["rejected_count"] == 59
                and econ["pareto_labels"] == ["microscopic_row", "a=0,w=1,v=1"]
                and econ["all_observable_streams_match"] is True
                and micro_prof["q"] == 8
                and micro_prof["program_bits"] == 56
            ),
        }
    )

    # ADV-11 natural-boundary collapse + objective sensitivity.
    nb = theory_rep["natural_boundaries"]
    sens = nb["sensitivity_checks"]
    tests.append(
        {
            "id": "ADV-11-natural-boundary-collapse-and-sensitivity",
            "description": (
                "exact N=5 h=3 all-rule scan: the undivided region minimizes the "
                "declared additive objective for 256/256 rules and P5's hypothesis "
                "sum_block_state_bits >= single_block_state_bits holds on all 4096 "
                "profiles.  Sensitivity: check whether other declared cost components "
                "would also collapse."
            ),
            "observed": {
                "rules_scanned": nb["rules_scanned"],
                "rules_nontrivial_beats_no_boundary": nb["rules_nontrivial_beats_no_boundary"],
                "rules_nontrivial_sum_state_bits_below_no_boundary": nb[
                    "rules_nontrivial_sum_state_bits_below_no_boundary"
                ],
                "rules_multi_cut_beats_best_single_cut": nb[
                    "rules_multi_cut_beats_best_single_cut"
                ],
                "best_single_cut_position_distribution": nb[
                    "best_single_cut_position_distribution"
                ],
                "rules_cut3_only": nb["rules_cut3_only"],
                "sensitivity_checks": sens,
                "program_bits_split_preference_rule_count": len(
                    sens["rules_with_program_bits_split_preference"]
                ),
                "first_program_bits_split_witness": sens[
                    "first_program_bits_split_witness"
                ],
                "rule184_program_bits_split_witness": sens[
                    "first_program_bits_split_witness_rule184"
                ],
            },
            "passed": (
                nb["rules_scanned"] == 256
                and nb["rules_nontrivial_beats_no_boundary"] == 0
                and nb["rules_nontrivial_sum_state_bits_below_no_boundary"] == 0
                and nb["rules_multi_cut_beats_best_single_cut"] == 0
                and nb["best_single_cut_position_distribution"] == {"0": 249, "3": 7}
                and nb["rules_cut3_only"] == [3, 16, 64, 136, 140, 191, 239]
                and sens["profiles_checked"] == 4096
                and sens["p5_hypothesis_violations"] == 0
            ),
        }
    )

    return tests


# ---------------------------------------------------------------------------
# Cross-checks against committed target-lane data/results.json
# ---------------------------------------------------------------------------

def _get(obj: Any, path: Sequence[Any]) -> Any:
    cur = obj
    for key in path:
        cur = cur[key]
    return cur


def _check(checks: List[Dict[str, Any]], cid: str, mine: Any, target: Any) -> None:
    checks.append({"id": cid, "mine": mine, "target": target, "match": mine == target})


def _cross_check_rule184(
    mine: Dict[str, Any], target: Dict[str, Any], checks: List[Dict[str, Any]]
) -> None:
    sc = mine["single_car"]
    tsc = target["single_car"]
    for key in [
        "discovery_scanned_candidates",
        "moving_record_count",
        "static_record_count",
        "distinct_moving_velocities",
        "distinct_moving_periods",
        "distinct_moving_widths",
        "exact_single_one_at_t",
        "canonical_w2_v1_record",
        "discovery_moving_records",
        "canonical_w2_v1_localization",
    ]:
        _check(checks, f"rule184.single_car.{key}", sc[key], tsc[key])

    for field in [
        "spacetime_sha256",
        "window_word_sha256",
        "boundary_input_sha256",
        "boundary_output_sha256",
        "spacetime_cell_count",
        "window_words",
        "boundary_input_stream",
        "boundary_output_stream",
        "input_offsets",
    ]:
        _check(
            checks,
            f"rule184.certificate.region.{field}",
            mine["certificate"]["region"][field],
            target["certificate"]["region"][field],
        )
    _check(
        checks,
        "rule184.certificate.velocity_refutation_table",
        mine["certificate"]["velocity_refutation_table"],
        target["certificate"]["velocity_refutation_table"],
    )

    common_t_fields = [
        "reachable_states",
        "reachable_state_count",
        "minimal_states",
        "input_offsets",
        "alphabet",
        "reachable_transition_table",
        "minimal_class_members",
        "minimal_outputs",
        "minimal_transition_table",
        "cost",
        "input_bits_per_step",
    ]
    for name, t in mine["transducers"].items():
        tt = target["transducers"][name]
        for field in common_t_fields:
            _check(checks, f"rule184.transducers.{name}.{field}", t[field], tt[field])

    for mode in ["full_word_readout", "leading_bit_readout"]:
        for field in [
            "max_distinct_next_states",
            "min_input_symbols_needed",
            "min_input_bits_needed",
            "interface_is_minimal",
            "per_state",
        ]:
            _check(
                checks,
                f"rule184.sensors.{mode}.{field}",
                mine["sensors"][mode][field],
                target["sensors"][mode][field],
            )

    _check(
        checks,
        "rule184.static_decay.zero_input_sequence",
        mine["static_decay"]["zero_input_sequence"],
        target["static_decay"]["zero_input_sequence"],
    )
    canon_t = mine["transducers"]["canonical_w2_v1_10"]
    tam = target["actuators_memory"]
    for field in [
        "reachable_readout_values",
        "output_change_inputs_from_state",
        "minimal_outputs",
        "residual_memory_bits",
    ]:
        _check(checks, f"rule184.actuators_memory.{field}", canon_t[field], tam[field])
    _check(
        checks,
        "rule184.actuators_memory.minimal_state_count",
        canon_t["minimal_states"],
        tam["minimal_state_count"],
    )
    _check(
        checks,
        "rule184.actuators_memory.minimal_class_members",
        canon_t["minimal_class_members"],
        tam["minimal_class_members"],
    )
    _check(
        checks,
        "rule184.actuators_memory.output_channel_controlled_by_state",
        canon_t["state_controlled_output"],
        tam["output_channel_controlled_by_state"],
    )

    adv_pairs = [
        ("static_far_ahead_zero_signal", ["all_window_words_zero"]),
        ("static_behind_zero_signal", ["all_window_words_zero"]),
        ("static_on_path_transient", ["words", "periodic_from_t0"]),
        ("wrong_speed_v2", ["words", "periodic_from_t0", "has_10_in_discovery"]),
        ("wrong_speed_vm1", ["words", "periodic_from_t0", "has_10_in_discovery"]),
    ]
    for section, fields in adv_pairs:
        for field in fields:
            _check(
                checks,
                f"rule184.adversarial.{section}.{field}",
                mine["adversarial"][section][field],
                target["adversarial"][section][field],
            )
    for section in ["static_on_path_transient", "wrong_speed_v2", "wrong_speed_vm1"]:
        _check(
            checks,
            f"rule184.adversarial.{section}.certificate.window_words",
            mine["adversarial"][section]["certificate"]["window_words"],
            target["adversarial"][section]["certificate"]["window_words"],
        )
        _check(
            checks,
            f"rule184.adversarial.{section}.certificate.spacetime_sha256",
            mine["adversarial"][section]["certificate"]["spacetime_sha256"],
            target["adversarial"][section]["certificate"]["spacetime_sha256"],
        )
    _check(
        checks,
        "rule184.adversarial.wider_windows.w3_records",
        mine["adversarial"]["wider_windows"]["w3_records"],
        target["adversarial"]["wider_windows"]["w3_records"],
    )
    _check(
        checks,
        "rule184.adversarial.wider_windows.w3_transducer_cost",
        mine["adversarial"]["wider_windows"]["w3_transducer_cost"],
        target["adversarial"]["wider_windows"]["w3_transducer_cost"],
    )
    _check(
        checks,
        "rule184.adversarial.wider_windows.w4_transducer_cost",
        mine["adversarial"]["wider_windows"]["w4_transducer_cost"],
        target["adversarial"]["wider_windows"]["w4_transducer_cost"],
    )
    _check(
        checks,
        "rule184.adversarial.narrower_window.w1_transducer_cost",
        mine["adversarial"]["narrower_window"]["w1_transducer_cost"],
        target["adversarial"]["narrower_window"]["w1_transducer_cost"],
    )
    _check(
        checks,
        "rule184.adversarial.leading_anchor_w2_01.transducer_cost",
        mine["adversarial"]["leading_anchor_w2_01"]["transducer_cost"],
        target["adversarial"]["leading_anchor_w2_01"]["transducer_cost"],
    )
    _check(
        checks,
        "rule184.adversarial.sensor_trigger_witness",
        mine["adversarial"]["sensor_trigger_witness"],
        target["adversarial"]["sensor_trigger_witness"],
    )
    for name, inter in mine["adversarial"]["interaction_cases"].items():
        tinter = target["adversarial"]["interaction_cases"][name]
        for field in [
            "positions_by_t",
            "scanned_candidates",
            "raw_record_count",
            "records",
            "onset0_moving_count",
            "static_record_count",
        ]:
            _check(checks, f"rule184.interaction.{name}.{field}", inter[field], tinter[field])
        _check(
            checks,
            f"rule184.interaction.{name}.records_minimal_onset",
            inter["records_minimal_onset"],
            tinter["records_minimal_onset"],
        )

    tcontrols = target["controls"]
    _check(
        checks,
        "rule184.controls.rule184_empty_seed.record_count",
        mine["controls"]["rule184_empty_seed"]["record_count"],
        tcontrols["rule184_empty_seed"]["record_count"],
    )
    for cname in [
        "rule0_single_car_seed",
        "rule204_single_car_seed",
        "rule90_single_car_seed",
        "rule170_single_car_seed",
    ]:
        for field in [
            "raw_record_count",
            "collapsed_record_count",
            "localized_record_count",
            "localized_moving_count",
            "localized_static_count",
            "collapsed_moving_velocities",
            "collapsed_static_velocities",
            "nonlocalized_record_count",
            "records",
        ]:
            _check(
                checks,
                f"rule184.controls.{cname}.{field}",
                mine["controls"][cname][field],
                tcontrols[cname][field],
            )
    hole = mine["controls"]["rule184_all_ones_bg_single_hole"]
    thole = tcontrols["rule184_all_ones_bg_single_hole"]
    for field in [
        "hole_positions_by_t",
        "hole_velocity",
        "record_count",
        "moving_velocities",
        "static_records",
        "records",
    ]:
        _check(checks, f"rule184.controls.hole.{field}", hole[field], thole[field])
    _check(
        checks,
        "rule184.model.traffic_semantics_checks",
        mine["model"]["traffic_semantics_checks"],
        target["model"]["traffic_semantics_checks"],
    )


def _cross_check_theory(
    mine: Dict[str, Any], target: Dict[str, Any], checks: List[Dict[str, Any]]
) -> None:
    _check(
        checks,
        "theory.moving_frame.rule184_width2_closed_form",
        mine["moving_frame"]["rule184_width2_closed_form"],
        target["moving_frame"]["rule184_width2_closed_form"],
    )
    tmap = {(p["width"], p["speed"]): p for p in target["moving_frame"]["rule184_portraits"]}
    for p in mine["moving_frame"]["rule184_portraits"]:
        key = (p["width"], p["speed"])
        tp = tmap[key]
        for field in [
            "input_ports",
            "output_ports",
            "profile",
            "eventual_partition",
            "refinement_rounds",
            "persistent",
        ]:
            _check(checks, f"theory.moving_frame.portrait.{key}.{field}", p[field], tp[field])

    mfps = mine["moving_frame"]["frame_persistence_summary"]
    tfps = target["moving_frame"]["frame_persistence_summary"]
    for field in [
        "triples_scanned",
        "nontrivial_persistent_counts_by_frame",
        "rules_x_widths",
        "rule184_width1_speeds",
    ]:
        _check(checks, f"theory.frame_persistence_summary.{field}", mfps[field], tfps[field])

    mg = mine["moving_frame"]["translation_gauge_check"]
    tg = target["moving_frame"]["translation_gauge_check"]
    for field in ["base_profile", "all_shifted_profiles_equal"]:
        _check(checks, f"theory.translation_gauge.{field}", mg[field], tg[field])
    _check(
        checks,
        "theory.translation_gauge.shift_profiles",
        [c["profile"] for c in mg["shift_checks"]],
        [c["profile"] for c in tg["shift_checks"]],
    )

    me = mine["economy_comparison"]["rule184_ring6_h3_worldline"]
    te = target["economy_comparison"]["rule184_ring6_h3_worldline"]
    for field in [
        "obs_stream_count",
        "rejected_count",
        "rejected_sample",
        "pareto_labels",
        "all_observable_streams_match",
    ]:
        _check(checks, f"theory.economy.{field}", me[field], te[field])
    _check(
        checks,
        "theory.economy.microscopic_row",
        me["microscopic_row"],
        te["microscopic_row"],
    )
    tm = {tuple(sorted(c["frame"].items())): c for c in te["candidates"]}
    for c in me["candidates"]:
        key = tuple(sorted(c["frame"].items()))
        tc = tm[key]
        _check(checks, f"theory.economy.candidate.{c['frame']}.profile", c["profile"], tc["profile"])
        _check(
            checks,
            f"theory.economy.candidate.{c['frame']}.q_by_layer",
            c["q_by_layer"],
            tc["q_by_layer"],
        )
        _check(
            checks,
            f"theory.economy.candidate.{c['frame']}.cost_detail",
            c["cost_detail"],
            tc["cost_detail"],
        )

    msa = mine["sensor_actuator_memory_environment"]
    tsa = target["sensor_actuator_memory_environment"]
    _check(checks, "theory.width3_edge_memory_witness", msa["width3_edge_memory_witness"], tsa["width3_edge_memory_witness"])
    for name in ["rule184_w1_v1", "rule184_w2_v1", "rule184_w3_v1", "rule204_w1_v0"]:
        m = msa["ca_objects"][name]
        t = tsa["ca_objects"][name]
        _check(checks, f"theory.ca_objects.{name}.profile", m["profile"], t["profile"])
        for field in [
            "input_ports",
            "output_ports",
            "eventual_partition",
            "accepting_classes",
            "persistent",
            "environment",
            "memory",
            "actuators",
            "sensors",
        ]:
            _check(checks, f"theory.ca_objects.{name}.{field}", m[field], t[field])
    for name in ["feedthrough", "hidden_tracker", "latch_accumulator", "delay2_memory"]:
        m = msa["toy_machines"][name]
        t = tsa["toy_machines"][name]
        for field in ["summary", "sensors", "actuators", "memory", "persistent"]:
            _check(checks, f"theory.toy.{name}.{field}", m[field], t[field])

    mnb = mine["natural_boundaries"]
    tnb = target["natural_boundaries"]
    for field in [
        "N",
        "horizon",
        "clock_bits_global",
        "rules_scanned",
        "rules_nontrivial_strict_improvement",
        "rules_single_block_optimal",
        "rules_nontrivial_beats_no_boundary",
        "rules_nontrivial_sum_state_bits_below_no_boundary",
        "rules_multi_cut_beats_best_single_cut",
        "best_single_cut_position_distribution",
        "rules_coarsest_finest_fixed_points_differ",
        "rules_coarsest_fixed_point_not_global",
        "rules_finest_fixed_point_not_global",
        "rules_boundary_fixed_points_differ",
        "rules_boundary_best_single_fixed_point_not_global",
        "rules_boundary_finest_fixed_point_not_global",
    ]:
        _check(checks, f"theory.natural_boundaries.{field}", mnb[field], tnb[field])
    _check(
        checks,
        "theory.natural_boundaries.per_rule_summary",
        mnb["per_rule_summary"],
        tnb["per_rule_summary"],
    )
    for rule_key in ["184", "204", "110"]:
        ms = mnb["sample_rules"][rule_key]
        ts = tnb["sample_rules"][rule_key]
        for field in ["global_min_combined", "single_block_combined", "minimizer_cuts"]:
            _check(checks, f"theory.natural_boundaries.sample.{rule_key}.{field}", ms[field], ts[field])
        for field in [
            "best_single_cut_combined",
            "best_single_cut_cuts",
            "best_nonempty_boundary_combined",
            "best_nonempty_boundary_cuts",
            "no_boundary_state_bits",
            "min_nontrivial_sum_block_state_bits",
        ]:
            _check(
                checks,
                f"theory.natural_boundaries.sample.{rule_key}.boundary_search.{field}",
                ms[field],
                ts["boundary_search"][field],
            )
        _check(
            checks,
            f"theory.natural_boundaries.sample.{rule_key}.stabilize_from_finest_path",
            ms["stabilize_from_finest_path"],
            ts["stabilize_from_finest"]["path"],
        )
        _check(
            checks,
            f"theory.natural_boundaries.sample.{rule_key}.stabilize_from_coarsest_path",
            ms["stabilize_from_coarsest_path"],
            ts["stabilize_from_coarsest"]["path"],
        )
        _check(
            checks,
            f"theory.natural_boundaries.sample.{rule_key}.boundary_stabilize_from_finest",
            ms["boundary_stabilize_from_finest"],
            ts["boundary_stabilize_from_finest"],
        )
        _check(
            checks,
            f"theory.natural_boundaries.sample.{rule_key}.boundary_stabilize_from_best_single_cut",
            ms["boundary_stabilize_from_best_single_cut"],
            ts["boundary_stabilize_from_best_single_cut"],
        )

    mi = mine["identifiability_and_controls"]
    ti = target["identifiability_and_controls"]
    mgauge = mi["identifiability"]["gauge"]
    tgauge = ti["identifiability"]["gauge"]
    for field in [
        "latch_raw_states",
        "gauge_expansion_raw_states",
        "relabel_raw_states",
        "behavioral_equal_set_latch_vs_expansion",
        "behavioral_equal_indexed_latch_vs_relabel",
        "minimal_profile_latch",
        "minimal_profile_expansion",
        "minimal_profile_relabel",
        "minimal_profiles_all_equal",
    ]:
        _check(checks, f"theory.identifiability.gauge.{field}", mgauge[field], tgauge[field])
    magency = mi["identifiability"]["agency_limit"]
    tagency = ti["identifiability"]["agency_limit"]
    for field in [
        "behavioral_equal_feedthrough_vs_hidden_tracker",
        "behavioral_verdicts_equal",
        "feedthrough_raw_states",
        "hidden_tracker_raw_states",
        "feedthrough_reachable_raw_states",
        "hidden_tracker_reachable_raw_states",
        "structural_property_raw_state_tracks_input",
    ]:
        _check(checks, f"theory.identifiability.agency_limit.{field}", magency[field], tagency[field])
    _check(
        checks,
        "theory.hidden_memory_positive_control",
        mi["identifiability"]["hidden_memory_positive_control"],
        ti["identifiability"]["hidden_memory_positive_control"],
    )
    mtp = mi["trivial_vs_object_identical_cost"]
    ttp = ti["trivial_vs_object_identical_cost"]
    for field in ["profiles_equal", "persistence_status_differs"]:
        _check(checks, f"theory.trivial_vs_object.{field}", mtp[field], ttp[field])
    mcol = mi["profile_collision_scan"]
    tcol = ti["profile_collision_scan"]
    for field in [
        "transducers_scanned",
        "distinct_profiles",
        "profile_groups_with_multiple_members",
        "equal_profile_unordered_pairs",
        "profile_groups_with_differing_persistence",
        "equal_profile_pairs_differing_persistence",
        "differing_groups_summary",
        "rule184_pair_members",
    ]:
        _check(checks, f"theory.profile_collision_scan.{field}", mcol[field], tcol[field])


def cross_lane_reconciliation(rule184_rep: Dict[str, Any], theory_rep: Dict[str, Any]) -> Dict[str, Any]:
    """Reconcile declared-convention differences between the two target lanes."""
    canon = rule184_rep["transducers"]["canonical_w2_v1_10"]
    all2 = rule184_rep["all_states_variants"]["all_states_w2_v1_window_word"]
    # Map rule-184 lane word/bits to object-theory state int bit i = word[i].
    def word_to_int(word: str) -> int:
        val = 0
        for i, ch in enumerate(word):
            val |= (1 if ch == "1" else 0) << i
        return val

    def int_to_word(q: int, w: int) -> str:
        return "".join("1" if ((q >> i) & 1) else "0" for i in range(w))

    # object-theory table: state q, input u (bit i = port i, ports ext_1,ext_2,...)
    T2 = fr.moving_region_transducer(184, 2, 1)
    consistent_on_reachable = True
    for state_word, row in canon["reachable_transition_table"].items():
        q = word_to_int(state_word)
        for inp_word, next_word in row.items():
            u = word_to_int(inp_word)
            if int_to_word(T2.delta[q][u], 2) != next_word:
                consistent_on_reachable = False
    portrait_w2_v1 = next(
        p for p in theory_rep["moving_frame"]["rule184_portraits"]
        if p["width"] == 2 and p["speed"] == 1
    )
    w3_line = rule184_rep["transducers"]["wide_w3_v1_100"]
    T3 = fr.moving_region_transducer(184, 3, 1)
    w3_consistent = True
    for state_word, row in w3_line["reachable_transition_table"].items():
        q = word_to_int(state_word)
        for inp_word, next_word in row.items():
            u = word_to_int(inp_word)
            if int_to_word(T3.delta[q][u], 3) != next_word:
                w3_consistent = False
    feasible_w3_reachable = set()
    queue = [word_to_int("100")]
    while queue:
        q = queue.pop(0)
        if q in feasible_w3_reachable:
            continue
        feasible_w3_reachable.add(q)
        for u in range(T3.n_inputs):
            nq = T3.delta[q][u]
            if nq not in feasible_w3_reachable:
                queue.append(nq)
    return {
        "w2_v1_rule184": {
            "rule184_lane_reachable_quotient": canon["minimal_states"],
            "object_theory_lane_all_states_quotient": all2["minimal_states"],
            "object_theory_lane_declared_q": portrait_w2_v1["profile"]["q"],
            "difference_explained_by_declared_initial_state_set": (
                canon["minimal_states"] == 3
                and all2["minimal_states"] == 4
                and "00" not in canon["reachable_states"]
                and "00" in all2["reachable_states"]
                and consistent_on_reachable
            ),
            "transitions_agree_on_reachable_subset": consistent_on_reachable,
            "unreachable_word_in_reachable_model": "00" not in canon["reachable_states"],
            "unreachable_word_in_all_states_model": "00" in all2["reachable_states"],
        },
        "w3_v1_rule184": {
            "rule184_lane_reachable_states": w3_line["reachable_state_count"],
            "rule184_lane_quotient": w3_line["minimal_states"],
            "object_theory_lane_all_states_quotient": next(
                p["profile"]["q"] for p in theory_rep["moving_frame"]["rule184_portraits"]
                if p["width"] == 3 and p["speed"] == 1
            ),
            "object_theory_machine_reachable_from_100": len(feasible_w3_reachable),
            "transitions_agree_on_reachable_subset": w3_consistent,
        },
        "interface_offsets": {
            "w2_v1_rule184_lane": canon["input_offsets"],
            "w2_v1_object_theory_lane": list(fr.external_relative_positions(2, 1)),
            "match": canon["input_offsets"] == list(fr.external_relative_positions(2, 1)),
        },
        "readout_convention": {
            "rule184_lane_default_readout": "full window word (window_word)",
            "object_theory_lane_readout": "core edge pair (edge for w=1, edge_L/edge_R for w>=2)",
            "difference_relevant_for_width_ge_3": True,
        },
    }


def cross_check_targets(
    rule184_rep: Dict[str, Any], theory_rep: Dict[str, Any]
) -> Dict[str, Any]:
    checks: List[Dict[str, Any]] = []
    target_files = {
        "round9_object_rule184": str(RULE184_RESULTS.relative_to(ROOT)),
        "round9_object_theory": str(THEORY_RESULTS.relative_to(ROOT)),
        "round9_object_rule110": (
            "absent" if not RULE110_DIR.exists() else str(RULE110_DIR.relative_to(ROOT))
        ),
    }
    target_rule184_present = RULE184_RESULTS.exists()
    target_theory_present = THEORY_RESULTS.exists()
    if target_rule184_present:
        _cross_check_rule184(
            rule184_rep,
            json.loads(RULE184_RESULTS.read_text(encoding="utf-8")),
            checks,
        )
    if target_theory_present:
        _cross_check_theory(
            theory_rep,
            json.loads(THEORY_RESULTS.read_text(encoding="utf-8")),
            checks,
        )
    mismatches = [c for c in checks if not c["match"]]
    return {
        "target_files": target_files,
        "target_rule184_results_present": target_rule184_present,
        "target_theory_results_present": target_theory_present,
        "checked_count": len(checks),
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "all_match": len(mismatches) == 0,
        "checks": checks,
    }
