#!/usr/bin/env python3
"""D7 exact study: predicate tautology audit, fake cores, and reading comparisons.

Run:
    PYTHONDONTWRITEBYTECODE=1 python3 .../d7_study.py
    PYTHONDONTWRITEBYTECODE=1 python3 .../d7_study.py --check

The script writes no files; it prints deterministic JSON or a check summary.
All worlds are finite binary local-event systems with one-site writes.  The
exhaustive monotonicity check is a restricted finite verification scaffold for
the general existential-order lemma proved in the D7 note.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import d7_core as C  # noqa: E402
from d7_core import Contract, Event, State, Task, World, contract  # noqa: E402


# ---------------------------------------------------------------------------
# World definitions
# ---------------------------------------------------------------------------

def build_worlds() -> Dict[str, World]:
    worlds: Dict[str, World] = {}

    worlds["W_core"] = World(
        name="W_core",
        sites=("res", "n", "p", "o"),
        initial=(1, 0, 0, 0),
        events=(
            Event("build_n", contract(res=1, n=0), "n", 1, 1),
            Event("emit_p", contract(n=1, p=0), "p", 1, 1),
            Event("produce_o", contract(p=1, o=0), "o", 1, 1),
            Event("tick", contract(res=1, n=1), "res", 1, 1),
        ),
    )

    worlds["W_definitional"] = World(
        name="W_definitional",
        sites=("c", "d"),
        initial=(0, 0),
        events=(
            Event("e_c", contract(c=0), "c", 1, 1),
            Event("e_d", contract(d=0), "d", 1, 1),
        ),
    )

    worlds["W_decoy"] = World(
        name="W_decoy",
        sites=("res", "n", "p", "o", "d"),
        initial=(1, 0, 0, 0, 0),
        events=(
            Event("build_n", contract(res=1, n=0), "n", 1, 1),
            Event("emit_p", contract(n=1, p=0), "p", 1, 1),
            Event("produce_o", contract(p=1, o=0), "o", 1, 1),
            Event("make_d", contract(d=0), "d", 1, 1),
            Event("tick", contract(res=1, n=1), "res", 1, 1),
        ),
    )

    worlds["W_repair"] = World(
        name="W_repair",
        sites=("y1", "y2", "t"),
        initial=(1, 1, 1),
        events=(
            Event("rep1", contract(y1=1, t=0), "t", 1, 1),
            Event("rep2", contract(y2=1, t=0), "t", 1, 2),
            Event("hold1", contract(y1=1, t=1), "t", 1, 1),
            Event("hold2", contract(y2=1, t=1), "t", 1, 1),
        ),
    )

    worlds["W_backup"] = World(
        name="W_backup",
        sites=("res", "n", "p", "o"),
        initial=(1, 0, 0, 0),
        events=(
            Event("build_n", contract(res=1, n=0), "n", 1, 1),
            Event("emit_p", contract(n=1, p=0), "p", 1, 1),
            Event("primary", contract(n=1, o=0), "o", 1, 1),
            Event("backup", contract(n=0, p=1, o=0), "o", 1, 1),
            Event("tick", contract(res=1, n=1), "res", 1, 1),
        ),
    )

    worlds["W_regen"] = World(
        name="W_regen",
        sites=("res", "n", "p", "o"),
        initial=(1, 0, 0, 0),
        events=(
            Event("build_n", contract(res=1, n=0), "n", 1, 1),
            Event("emit_p", contract(n=1, p=0), "p", 1, 1),
            Event("produce_o", contract(n=1, p=1, o=0), "o", 1, 1),
            Event("regrow_n", contract(p=1, n=0), "n", 1, 1),
            Event("tick", contract(res=1, n=1), "res", 1, 1),
        ),
    )

    worlds["W_safety"] = World(
        name="W_safety",
        sites=("n", "o", "tick"),
        initial=(1, 1, 0),
        events=(
            Event("corrupt", contract(n=0, o=1), "o", 0, 1),
            Event("tick", contract(tick=0), "tick", 1, 1),
            Event("untick", contract(tick=1), "tick", 0, 1),
            Event("hold_n", contract(n=1), "n", 1, 1),
            Event("build_n", contract(o=1, n=0), "n", 1, 1),
        ),
    )

    worlds["W_named"] = World(
        name="W_named",
        sites=("a", "b"),
        initial=(0, 0),
        events=(
            Event("set_a", contract(a=0), "a", 1, 1),
            Event("set_b", contract(b=0), "b", 1, 1),
        ),
        label_swaps=(("a", "b"),),
    )

    worlds["W_vacuous"] = World(
        name="W_vacuous",
        sites=("x", "y"),
        initial=(0, 0),
        events=(),
    )

    worlds["W_single_module"] = World(
        name="W_single_module",
        sites=("res", "n", "sig", "o"),
        initial=(1, 0, 0, 0),
        events=(
            Event("b1", contract(res=1, n=0), "n", 1, 2),
            Event("publish", contract(n=1, sig=0), "sig", 1, 1),
            Event("produce", contract(sig=1, o=0), "o", 1, 1),
            Event("tick", contract(sig=1), "res", 1, 1),
        ),
    )

    worlds["W_double_module"] = World(
        name="W_double_module",
        sites=("res", "m1", "m2", "sig", "o"),
        initial=(1, 0, 0, 0, 0),
        events=(
            Event("c1", contract(res=1, m1=0), "m1", 1, 1),
            Event("c2", contract(m1=1, m2=0), "m2", 1, 1),
            Event("publish2", contract(m2=1, sig=0), "sig", 1, 1),
            Event("produce", contract(sig=1, o=0), "o", 1, 1),
            Event("tick2", contract(sig=1), "res", 1, 1),
        ),
    )

    worlds["W_good"] = World(
        name="W_good",
        sites=("n1", "n2", "o"),
        initial=(1, 1, 1),
        events=(
            Event("damage_o", contract(o=1), "o", 0, 1),
            Event("repair_o", contract(n1=1, n2=1, o=0), "o", 1, 1),
            Event("renew1", contract(n2=1, n1=0), "n1", 1, 1),
            Event("renew2", contract(n1=1, n2=0), "n2", 1, 1),
        ),
    )

    worlds["W_bad"] = World(
        name="W_bad",
        sites=("m", "o"),
        initial=(1, 1),
        events=(
            Event("damage_o", contract(o=1), "o", 0, 1),
            Event("repair_o", contract(m=1, o=0), "o", 1, 1),
        ),
    )

    worlds["W_copy"] = World(
        name="W_copy",
        sites=("u1", "u2", "o"),
        initial=(1, 1, 1),
        events=(
            Event("damage_o", contract(o=1), "o", 0, 1),
            Event("repair_o", contract(u1=1, u2=1, o=0), "o", 1, 1),
            Event("renew1", contract(u2=1, u1=0), "u1", 1, 1),
            Event("renew2", contract(u1=1, u2=0), "u2", 1, 1),
        ),
    )

    return worlds


# ---------------------------------------------------------------------------
# Tasks
# ---------------------------------------------------------------------------

def build_tasks(worlds: Dict[str, World]) -> Dict[str, Task]:
    o_index = lambda w: w.site_index("o")
    t_index = lambda w: w.site_index("t")

    def O_o(world: World) -> Callable[[State], bool]:
        idx = o_index(world)
        return lambda s: s[idx] == 1

    def O_t(world: World) -> Callable[[State], bool]:
        idx = t_index(world)
        return lambda s: s[idx] == 1

    Wk = worlds

    tasks: Dict[str, Task] = {}

    tasks["core_generation"] = Task(
        name="core_generation",
        world=Wk["W_core"],
        O=O_o(Wk["W_core"]),
        readout=("o",),
        candidate_name="n",
        candidate_support=("n",),
        N=lambda s: s[Wk["W_core"].site_index("n")] == 1,
        initial=(1, 0, 0, 0),
        mode="reach",
        claim_scope="generation",
        budget=3,
        raw_initial=(1, 0, 0, 0),
    )

    tasks["definitional_core"] = Task(
        name="definitional_core",
        world=Wk["W_definitional"],
        O=lambda s: s[Wk["W_definitional"].site_index("c")] == 1,
        readout=("c",),
        candidate_name="c",
        candidate_support=("c",),
        N=lambda s: s[Wk["W_definitional"].site_index("c")] == 1,
        initial=(0, 0),
        mode="reach",
        claim_scope="generation",
        budget=1,
        raw_initial=(0, 0),
    )

    tasks["decoy_passenger"] = Task(
        name="decoy_passenger",
        world=Wk["W_decoy"],
        O=O_o(Wk["W_decoy"]),
        readout=("o",),
        candidate_name="d",
        candidate_support=("d",),
        N=lambda s: s[Wk["W_decoy"].site_index("d")] == 1,
        initial=(1, 0, 0, 0, 0),
        mode="reach",
        claim_scope="generation",
        budget=3,
        raw_initial=(1, 0, 0, 0, 0),
    )

    Wr = Wk["W_repair"]
    tasks["repair_y1_b1"] = Task(
        name="repair_y1_b1",
        world=Wr,
        O=O_t(Wr),
        readout=("t",),
        candidate_name="y1",
        candidate_support=("y1",),
        N=lambda s: s[Wr.site_index("y1")] == 1,
        initial=(1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=1,
        raw_initial=(1, 1, 1),
        disturbances=(("damage_t", contract(t=0)),),
    )
    tasks["repair_y1_b2"] = Task(
        name="repair_y1_b2",
        world=Wr,
        O=O_t(Wr),
        readout=("t",),
        candidate_name="y1",
        candidate_support=("y1",),
        N=lambda s: s[Wr.site_index("y1")] == 1,
        initial=(1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=2,
        raw_initial=(1, 1, 1),
        disturbances=(("damage_t", contract(t=0)),),
    )
    tasks["repair_y2_b2"] = Task(
        name="repair_y2_b2",
        world=Wr,
        O=O_t(Wr),
        readout=("t",),
        candidate_name="y2",
        candidate_support=("y2",),
        N=lambda s: s[Wr.site_index("y2")] == 1,
        initial=(1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=2,
        raw_initial=(1, 1, 1),
        disturbances=(("damage_t", contract(t=0)),),
    )

    # Predicate ladder audits on the same world/start.  O_conj and O_exact read
    # hidden or exact state and are expected to fail the predicate audit.
    tasks["repair_conj_y1"] = Task(
        name="repair_conj_y1",
        world=Wr,
        O=lambda s: s[Wr.site_index("t")] == 1 and s[Wr.site_index("y1")] == 1,
        readout=("t",),
        candidate_name="y1",
        candidate_support=("y1",),
        N=lambda s: s[Wr.site_index("y1")] == 1,
        initial=(1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=2,
        raw_initial=(1, 1, 1),
        disturbances=(("damage_t", contract(t=0)),),
    )
    tasks["repair_exact_state"] = Task(
        name="repair_exact_state",
        world=Wr,
        O=lambda s: s == (1, 1, 1),
        readout=("t",),
        candidate_name="y1",
        candidate_support=("y1",),
        N=lambda s: s[Wr.site_index("y1")] == 1,
        initial=(1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=2,
        raw_initial=(1, 1, 1),
        disturbances=(("damage_t", contract(t=0)),),
    )

    Wb = Wk["W_backup"]
    tasks["backup_maintenance"] = Task(
        name="backup_maintenance",
        world=Wb,
        O=O_o(Wb),
        readout=("o",),
        candidate_name="n",
        candidate_support=("n",),
        N=lambda s: s[Wb.site_index("n")] == 1,
        initial=(1, 1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=1,
        raw_initial=(1, 0, 0, 0),
        disturbances=(("damage_o", contract(o=0)),),
    )

    Wg = Wk["W_regen"]
    tasks["regen_maintenance_b1"] = Task(
        name="regen_maintenance_b1",
        world=Wg,
        O=O_o(Wg),
        readout=("o",),
        candidate_name="n",
        candidate_support=("n",),
        N=lambda s: s[Wg.site_index("n")] == 1,
        initial=(1, 1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=1,
        raw_initial=(1, 0, 0, 0),
        disturbances=(("damage_o", contract(o=0)),),
    )
    tasks["regen_maintenance_b2"] = Task(
        name="regen_maintenance_b2",
        world=Wg,
        O=O_o(Wg),
        readout=("o",),
        candidate_name="n",
        candidate_support=("n",),
        N=lambda s: s[Wg.site_index("n")] == 1,
        initial=(1, 1, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=2,
        raw_initial=(1, 0, 0, 0),
        disturbances=(("damage_o", contract(o=0)),),
    )

    Ws = Wk["W_safety"]
    tasks["safety_inhibitor"] = Task(
        name="safety_inhibitor",
        world=Ws,
        O=O_o(Ws),
        readout=("o",),
        candidate_name="n",
        candidate_support=("n",),
        N=lambda s: s[Ws.site_index("n")] == 1,
        initial=(1, 1, 0),
        mode="safety",
        claim_scope="maintenance",
        horizon=2,
        raw_initial=(0, 1, 0),
    )

    Wn = Wk["W_named"]
    tasks["named_predicate"] = Task(
        name="named_predicate",
        world=Wn,
        O=lambda s: s[Wn.site_index("a")] == 1 and s[Wn.site_index("b")] == 0,
        readout=("a", "b"),
        candidate_name="a",
        candidate_support=("a",),
        N=lambda s: s[Wn.site_index("a")] == 1,
        initial=(0, 0),
        mode="reach",
        claim_scope="generation",
        budget=1,
        raw_initial=(0, 0),
    )

    Wv = Wk["W_vacuous"]
    tasks["vacuous_predicate"] = Task(
        name="vacuous_predicate",
        world=Wv,
        O=lambda s: True,
        readout=("y",),
        candidate_name="x",
        candidate_support=("x",),
        N=lambda s: s[Wv.site_index("x")] == 1,
        initial=(0, 0),
        mode="reach",
        claim_scope="generation",
        budget=1,
        raw_initial=(0, 0),
    )

    Wsm = Wk["W_single_module"]
    tasks["single_module_generation"] = Task(
        name="single_module_generation",
        world=Wsm,
        O=O_o(Wsm),
        readout=("o",),
        candidate_name="n",
        candidate_support=("n",),
        N=lambda s: s[Wsm.site_index("n")] == 1,
        initial=(1, 0, 0, 0),
        mode="reach",
        claim_scope="generation",
        budget=4,
        raw_initial=(1, 0, 0, 0),
    )

    Wgood = Wk["W_good"]
    tasks["good_damage_repair"] = Task(
        name="good_damage_repair",
        world=Wgood,
        O=O_o(Wgood),
        readout=("o",),
        candidate_name="module_pair",
        candidate_support=("n1", "n2"),
        N=lambda s: s[Wgood.site_index("n1")] == 1 and s[Wgood.site_index("n2")] == 1,
        initial=(0, 1, 0),
        mode="reach",
        claim_scope="maintenance",
        budget=2,
        raw_initial=(1, 1, 1),
        disturbances=(("one_unit_and_output_damage", contract(n1=0, o=0)),),
    )

    return tasks


# ---------------------------------------------------------------------------
# Study builder
# ---------------------------------------------------------------------------

def build_results() -> Dict[str, object]:
    worlds = build_worlds()
    tasks = build_tasks(worlds)

    audits = {name: C.audit_task(t) for name, t in tasks.items()}

    verdicts: Dict[str, object] = {}
    for name, t in tasks.items():
        if t.mode == "reach":
            assert t.budget is not None
            verdicts[name] = C.reach_reading_verdicts(
                t.world, t.initial, t.O, t.candidate_support, t.budget
            )
        elif t.mode == "safety":
            assert t.horizon is not None
            verdicts[name] = C.safety_reading_verdicts(
                t.world, t.initial, t.O, t.candidate_support, t.horizon
            )
        else:
            raise ValueError(t.mode)

    # Duality M/V_min for the redundant repair pair.
    Wr = worlds["W_repair"]
    O_t = lambda s: s[Wr.site_index("t")] == 1
    outcome_family = {
        "B1": C.minimal_supports_and_cuts(Wr, (1, 1, 0), O_t, ("y1", "y2"), 1),
        "B2": C.minimal_supports_and_cuts(Wr, (1, 1, 0), O_t, ("y1", "y2"), 2),
    }

    # Exact-state ladder verdicts at B=2: incident ablation leaves y1's frozen
    # value visible to the exact predicate; hard clamp erases it.
    exact_verdict = C.reach_reading_verdicts(
        Wr, (1, 1, 0), lambda s: s == (1, 1, 1), ("y1",), 2
    )

    # Schedule-selected correlation for the inert decoy.
    Wd = worlds["W_decoy"]
    emap = {e.name: e for e in Wd.events}
    def run_word(world: World, start: State, word: List[str]) -> State:
        s = start
        for name in word:
            assert C.event_enabled(world, s, emap[name]), (name, s)
            s = C.apply_event(world, s, emap[name])
        return s
    raw_decoy = (1, 0, 0, 0, 0)
    decoy_schedule = ["build_n", "emit_p", "produce_o", "make_d"]
    decoy_short = ["build_n", "emit_p", "produce_o"]
    end_schedule = run_word(Wd, raw_decoy, decoy_schedule)
    end_short = run_word(Wd, raw_decoy, decoy_short)
    o_idx = Wd.site_index("o")
    d_idx = Wd.site_index("d")
    decoy_schedule_report = {
        "chosen_schedule": decoy_schedule,
        "chosen_terminal_state": list(end_schedule),
        "chosen_terminal_O": bool(end_schedule[o_idx] == 1),
        "chosen_terminal_D": bool(end_schedule[d_idx] == 1),
        "short_schedule": decoy_short,
        "short_terminal_state": list(end_short),
        "short_terminal_O": bool(end_short[o_idx] == 1),
        "short_terminal_D": bool(end_short[d_idx] == 1),
        "chosen_minus_short_cost": 1,
    }

    # Replacement 1: single-site vs two-site module with equal boundary cost.
    W1 = worlds["W_single_module"]
    W2 = worlds["W_double_module"]
    sig1 = W1.site_index("sig")
    sig2 = W2.site_index("sig")
    o1 = W1.site_index("o")
    o2 = W2.site_index("o")
    b_sig1, w_sig1 = C.shortest_path(W1, W1.initial, lambda s: s[sig1] == 1)
    b_sig2, w_sig2 = C.shortest_path(W2, W2.initial, lambda s: s[sig2] == 1)
    o_cost1, w_o1 = C.shortest_path(W1, W1.initial, lambda s: s[o1] == 1)
    o_cost2, w_o2 = C.shortest_path(W2, W2.initial, lambda s: s[o2] == 1)
    replacement_rescue = {
        "original_world": W1.name,
        "replacement_world": W2.name,
        "declared_boundary": "sig (module output), same reachable boolean profile and min cost 3; O=o at min cost 4",
        "original_min_cost_to_sig": b_sig1,
        "original_word_to_sig": list(w_sig1) if w_sig1 else None,
        "replacement_min_cost_to_sig": b_sig2,
        "replacement_word_to_sig": list(w_sig2) if w_sig2 else None,
        "original_min_cost_to_O": o_cost1,
        "original_word_to_O": list(w_o1) if w_o1 else None,
        "replacement_min_cost_to_O": o_cost2,
        "replacement_word_to_O": list(w_o2) if w_o2 else None,
        "boundary_cost_matched": b_sig1 == b_sig2 == 3,
        "replacement_rescues_O_within_B4": o_cost2 is not None and o_cost2 <= 4,
        "original_incident_ablation_necessary": verdicts["single_module_generation"]["necessary"]["ablate_incident"],
        "original_do0_necessary": verdicts["single_module_generation"]["necessary"]["do_support_0"],
    }

    # Replacement 2: passive-interface equivalence with different fault profile.
    Wgood = worlds["W_good"]
    Wbad = worlds["W_bad"]
    Wcopy = worlds["W_copy"]
    trace_equiv = C.public_trace_equivalent(
        Wgood, Wgood.initial,
        Wbad, Wbad.initial,
        readout=("o",),
        public_actions=("damage_o", "repair_o"),
        horizon=4,
    )
    good_start_damaged = (0, 1, 0)
    good_cost, good_word = C.shortest_path(Wgood, good_start_damaged, lambda s: s[Wgood.site_index("o")] == 1)
    bad_start_damaged = (0, 0)
    bad_cost, bad_word = C.shortest_path(Wbad, bad_start_damaged, lambda s: s[Wbad.site_index("o")] == 1)
    copy_start_damaged = (0, 1, 0)
    copy_cost, copy_word = C.shortest_path(Wcopy, copy_start_damaged, lambda s: s[Wcopy.site_index("o")] == 1)
    replacement_fragility = {
        "good_world": Wgood.name,
        "bad_world": Wbad.name,
        "copy_world": Wcopy.name,
        "declared_disturbance_map": "one module unit + output: good (n1=0,o=0), bad (m=0,o=0), copy (u1=0,o=0)",
        "passive_public_trace_equivalence_good_vs_bad": trace_equiv,
        "good_damage_repair_cost": good_cost,
        "good_damage_repair_word": list(good_word) if good_word else None,
        "bad_damage_repair_cost": bad_cost,
        "bad_damage_repair_word": list(bad_word) if bad_word else None,
        "copy_damage_repair_cost": copy_cost,
        "copy_damage_repair_word": list(copy_word) if copy_word else None,
        "passive_equivalence_does_not_preserve_fault_profile": (
            trace_equiv["equivalent"] and good_cost is not None and bad_cost is None
        ),
    }

    monotonicity = C.exhaustive_monotonicity_check()

    # Compact verdict summary table for the comparison across readings.
    summary_rows = []
    for name in [
        "core_generation",
        "backup_maintenance",
        "regen_maintenance_b1",
        "regen_maintenance_b2",
        "safety_inhibitor",
        "repair_y1_b1",
        "repair_y1_b2",
        "decoy_passenger",
        "single_module_generation",
        "good_damage_repair",
    ]:
        v = verdicts[name]
        summary_rows.append({
            "task": name,
            "mode": v["mode"],
            "necessary": v["necessary"],
            "intact": v["readings"]["intact"],
        })

    return {
        "scope": {
            "worlds": 14,
            "tasks": len(tasks),
            "semantics": "finite binary deterministic one-site-write local events; nonnegative integer costs",
            "no_claims": "no clock, probability, scheduler, metric, lattice, asymptotics, physical/quantum/gravity lift",
        },
        "audits": audits,
        "verdicts": verdicts,
        "minimal_support_duality": outcome_family,
        "exact_state_predicate_verdict_B2": exact_verdict,
        "decoy_schedule_correlation": decoy_schedule_report,
        "replacement_rescue": replacement_rescue,
        "replacement_fragility": replacement_fragility,
        "exhaustive_monotonicity": monotonicity,
        "summary_verdict_rows": summary_rows,
    }


# ---------------------------------------------------------------------------
# Expected-value check
# ---------------------------------------------------------------------------

def verify_expected(r: Dict[str, object]) -> None:
    a = r["audits"]
    v = r["verdicts"]
    assert r["scope"]["worlds"] == 14
    assert r["scope"]["tasks"] == 16
    assert len(a) == 16 and len(v) == 16

    # Audits
    assert a["core_generation"]["predicate_tautology_free"] is True
    assert a["core_generation"]["spontaneous_generation_eligible"] is True
    assert a["decoy_passenger"]["predicate_tautology_free"] is True
    assert a["backup_maintenance"]["predicate_tautology_free"] is True
    assert a["regen_maintenance_b2"]["predicate_tautology_free"] is True
    assert a["safety_inhibitor"]["predicate_tautology_free"] is True
    assert a["good_damage_repair"]["predicate_tautology_free"] is True
    assert a["single_module_generation"]["predicate_tautology_free"] is True

    assert a["definitional_core"]["predicate_tautology_free"] is False
    assert set(a["definitional_core"]["predicate_violations"]) == {
        "candidate_support_overlaps_readout",
        "predicate_entails_candidate_on_full_state_space",
        "predicate_coextensive_with_candidate",
    }
    assert a["repair_conj_y1"]["O_implies_N_full_space"] is True
    assert a["repair_conj_y1"]["predicate_tautology_free"] is False
    assert "predicate_not_readout_measurable" in a["repair_conj_y1"]["predicate_violations"]
    assert a["repair_exact_state"]["predicate_tautology_free"] is False
    assert a["named_predicate"]["label_swap_invariant"] is False
    assert a["named_predicate"]["predicate_tautology_free"] is False
    assert a["vacuous_predicate"]["O_universal_full_space"] is True
    assert a["vacuous_predicate"]["predicate_tautology_free"] is False
    assert "predicate_vacuous_on_full_state_space" in a["vacuous_predicate"]["predicate_violations"]
    assert a["vacuous_predicate"]["reaction_dead_in_reachable_O"] is True

    # Reading verdicts
    cg = v["core_generation"]
    assert cg["readings"]["intact"]["cost"] == 3
    assert cg["readings"]["ablate_incident"]["cost"] is None
    assert cg["readings"]["do_support_0"]["cost"] is None
    assert cg["readings"]["transient_reset_0"]["cost"] == 3
    assert cg["readings"]["do_support_1"]["cost"] == 2
    assert cg["necessary"]["ablate_incident"] is True
    assert cg["necessary"]["do_support_0"] is True
    assert cg["necessary"]["transient_reset_0"] is False  # transient reset is identity on N-free raw start

    bm = v["backup_maintenance"]
    assert bm["readings"]["intact"]["cost"] == 1
    assert bm["readings"]["ablate_incident"]["cost"] is None
    assert bm["readings"]["ablate_write"]["cost"] == 1
    assert bm["readings"]["do_support_0"]["cost"] == 1
    assert bm["readings"]["transient_reset_0"]["cost"] == 1
    assert bm["readings"]["do_support_0"]["word"] == ["backup"]
    assert bm["necessary"]["ablate_incident"] is True
    assert bm["necessary"]["do_support_0"] is False
    assert bm["necessary"]["transient_reset_0"] is False
    assert bm["necessary"]["ablate_write"] is False

    rg2 = v["regen_maintenance_b2"]
    assert rg2["readings"]["intact"]["cost"] == 1
    assert rg2["readings"]["ablate_incident"]["cost"] is None
    assert rg2["readings"]["do_support_0"]["cost"] is None
    assert rg2["readings"]["transient_reset_0"]["cost"] == 2
    assert rg2["necessary"]["ablate_incident"] is True
    assert rg2["necessary"]["do_support_0"] is True
    assert rg2["necessary"]["transient_reset_0"] is False
    assert v["regen_maintenance_b1"]["necessary"]["transient_reset_0"] is True

    si = v["safety_inhibitor"]
    assert si["readings"]["intact"]["safe"] is True
    assert si["readings"]["ablate_incident"]["safe"] is True
    assert si["readings"]["do_support_0"]["safe"] is False
    assert si["readings"]["do_support_0"]["violation_word"] == ["corrupt"]
    assert si["readings"]["transient_reset_0"]["safe"] is False
    assert si["necessary"]["ablate_incident"] is False
    assert si["necessary"]["do_support_0"] is True
    assert si["necessary"]["transient_reset_0"] is True

    rb1 = v["repair_y1_b1"]
    rb2 = v["repair_y1_b2"]
    assert rb1["readings"]["intact"]["cost"] == 1
    assert rb1["readings"]["ablate_incident"]["cost"] == 2
    assert rb1["necessary"]["ablate_incident"] is True
    assert rb2["necessary"]["ablate_incident"] is False
    assert rb2["necessary"]["do_support_0"] is False
    assert rb2["necessary"]["ablate_write"] is False

    msd = r["minimal_support_duality"]
    assert msd["B1"]["M_minimal_supports"] == [["y1"]]
    assert msd["B1"]["V_min_minimal_cuts"] == [["y1"]]
    assert msd["B1"]["support_intersection"] == ["y1"]
    assert msd["B2"]["M_minimal_supports"] == [["y1"], ["y2"]]
    assert msd["B2"]["V_min_minimal_cuts"] == [["y1", "y2"]]
    assert msd["B2"]["support_intersection"] == []
    assert msd["B2"]["duality_holds"] is True

    ex = r["exact_state_predicate_verdict_B2"]
    assert ex["readings"]["ablate_incident"]["cost"] == 2
    assert ex["readings"]["do_support_0"]["cost"] is None
    assert ex["necessary"]["ablate_incident"] is False
    assert ex["necessary"]["do_support_0"] is True

    dc = r["decoy_schedule_correlation"]
    assert dc["chosen_terminal_O"] is True
    assert dc["chosen_terminal_D"] is True
    assert dc["short_terminal_O"] is True
    assert dc["short_terminal_D"] is False

    rr = r["replacement_rescue"]
    assert rr["boundary_cost_matched"] is True
    assert rr["original_incident_ablation_necessary"] is True
    assert rr["original_do0_necessary"] is True
    assert rr["replacement_rescues_O_within_B4"] is True

    rf = r["replacement_fragility"]
    assert rf["passive_public_trace_equivalence_good_vs_bad"]["equivalent"] is True
    assert rf["good_damage_repair_cost"] == 2
    assert rf["bad_damage_repair_cost"] is None
    assert rf["copy_damage_repair_cost"] == 2

    mono = r["exhaustive_monotonicity"]
    assert mono["violations_of_order"] == 0
    assert mono["strict_counts"]["reset_lt_do0"] > 0
    assert mono["strict_counts"]["do0_lt_incident"] > 0
    assert mono["strict_counts"]["write_lt_incident"] > 0
    assert mono["strict_counts"]["write_lt_do0"] > 0
    assert mono["strict_counts"]["do0_lt_write"] > 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="assert exact expected results")
    args = parser.parse_args()
    results = build_results()
    if args.check:
        verify_expected(results)
        canonical = json.dumps(results, sort_keys=True, separators=(",", ":")).encode()
        digest = hashlib.sha256(canonical).hexdigest()
        print("D7 CHECK PASS")
        print(f"canonical_json_sha256 {digest}")
        print(f"worlds {results['scope']['worlds']} tasks {results['scope']['tasks']}")
        mono = results["exhaustive_monotonicity"]
        print(
            "monotonicity_pairs "
            f"{mono['world_start_pairs']} violations {mono['violations_of_order']} "
            f"strict {mono['strict_counts']}"
        )
        return 0
    print(json.dumps(results, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
