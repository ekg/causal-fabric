#!/usr/bin/env python3
"""Independent manual-expectation verifier and tamper probes for D2 results.

Run:
    python3 experiments/spontaneous_organization/round2/d_organizational_necessity/d2_verify.py

The verifier (i) checks a hard-coded table of exact expectations derived from
hand analysis of the tiny witness worlds (not just from build_results()),
(ii) recomputes ``build_results()`` and requires exact equality with
``data/d2_results.json``, and (iii) runs tamper probes against the manual
validator.  No audit loop, no float, no probabilistic or physical claim.
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import d2_study as S  # noqa: E402

DATA_PATH = HERE / "data" / "d2_results.json"


class ValidationError(AssertionError):
    pass


def _eq(actual: Any, expected: Any, label: str) -> None:
    if actual != expected:
        raise ValidationError(f"{label}: expected {expected!r}, got {actual!r}")


def _cores(rec: Dict[str, Any], key: str) -> Any:
    return rec[key]["cores"]


def _subset(rec: Dict[str, Any], key: str) -> Dict[str, Any]:
    return rec["subset_table"][key]


def _target(rec: Dict[str, Any], name: str) -> Dict[str, Any]:
    for t in rec["targets"]:
        if t["name"] == name:
            return t
    raise ValidationError(f"missing target {name}")


def _cut_map(target: Dict[str, Any]) -> Dict[str, Any]:
    return {
        str(tuple(r["reference_state"])): r["minimal_state_ablation_cuts"]
        for r in target["state_ablation_by_reference"]
    }


def validate_against_manual(r: Dict[str, Any]) -> None:
    worlds = r["worlds"]
    expected_min_regen = {
        "mutual_two_role": [["A", "B"]],
        "same_type_three_tokens": [["R0", "R1"], ["R0", "R2"], ["R1", "R2"]],
        "bootstrap_marker": [["A", "B"]],
        "two_independent_cycles": [["A", "B"], ["C", "D"]],
        "selfguard_refresh_only": [["A", "B"]],
        "unguarded_setter": [["A"], ["B"]],
        "static_identity": [],
        "mutual_two_role_extension": [["A", "B"]],
        "extension_only": [],
        "toggle_noise": [["N0"], ["N1"]],
    }
    expected_type = {
        "mutual_two_role": [["A", "B"]],
        "same_type_three_tokens": [["R0", "R1"], ["R0", "R2"], ["R1", "R2"]],
        "bootstrap_marker": [["A", "B"]],
        "two_independent_cycles": [["A", "B"], ["C", "D"]],
        "selfguard_refresh_only": [["A", "B"]],
        "unguarded_setter": [["A"], ["B"]],
        "static_identity": [["A"]],
        "mutual_two_role_extension": [["A", "B"]],
        "extension_only": [],
        "toggle_noise": [["N0"], ["N1"]],
    }
    expected_regen_guard = {
        "mutual_two_role": [["A", "B"]],
        "same_type_three_tokens": [["R0", "R1"], ["R0", "R2"], ["R1", "R2"]],
        "bootstrap_marker": [["A", "B"]],
        "two_independent_cycles": [["A", "B"], ["C", "D"]],
        "selfguard_refresh_only": [["A", "B"]],
        "unguarded_setter": [],
        "static_identity": [],
        "mutual_two_role_extension": [["A", "B"]],
        "extension_only": [],
        "toggle_noise": [],
    }
    for w, exp in expected_min_regen.items():
        _eq(_cores(worlds[w], "minimal_regenerative_closure"), exp, f"{w} min regen")
    for w, exp in expected_type.items():
        _eq(_cores(worlds[w], "minimal_type_closure"), exp, f"{w} min type")
    for w, exp in expected_regen_guard.items():
        _eq(
            _cores(worlds[w], "minimal_regenerative_and_guarded_local"),
            exp,
            f"{w} min regen+guard",
        )
    # Repair-core minima coincide with regenerative minima in these worlds.
    for w, exp in expected_min_regen.items():
        _eq(_cores(worlds[w], "minimal_repair_core"), exp, f"{w} min repair")

    # Exact subset flags
    _eq(_subset(worlds["mutual_two_role"], "A,B")["guarded_local"], True, "mut AB guard_local")
    _eq(_subset(worlds["mutual_two_role"], "A,B")["guarded_global"], True, "mut AB guard_global")
    _eq(_subset(worlds["mutual_two_role"], "A,B")["d_closure_closed"], False, "mut AB dclose")
    _eq(_subset(worlds["mutual_two_role"], "A")["regenerative_closure"], False, "mut A regen")
    _eq(_subset(worlds["same_type_three_tokens"], "R0,R1")["regenerative_closure"], True, "copy pair regen")
    _eq(_subset(worlds["same_type_three_tokens"], "R0,R1")["leak_free"], False, "copy pair leak_free")
    _eq(_subset(worlds["same_type_three_tokens"], "R0,R1,R2")["leak_free"], True, "copy all leak_free")
    _eq(_subset(worlds["same_type_three_tokens"], "R0,R1")["guarded_global"], False, "copy pair guard_global")
    _eq(_subset(worlds["bootstrap_marker"], "A,B")["guarded_local"], True, "boot AB guard_local")
    _eq(_subset(worlds["bootstrap_marker"], "A,B")["guarded_global"], False, "boot AB guard_global")
    _eq(_subset(worlds["bootstrap_marker"], "M")["type_closure"], False, "boot M type")
    _eq(_subset(worlds["bootstrap_marker"], "M,A,B")["regenerative_closure"], False, "boot MAB regen")
    _eq(_subset(worlds["selfguard_refresh_only"], "C")["type_closure"], False, "self C type")
    _eq(_subset(worlds["selfguard_refresh_only"], "A,B,C")["type_closure"], True, "self ABC type")
    _eq(_subset(worlds["selfguard_refresh_only"], "A,B,C")["regenerative_closure"], False, "self ABC regen")
    _eq(_subset(worlds["selfguard_refresh_only"], "A,B,C")["repair_core_ok"], False, "self ABC repair")
    _eq(_subset(worlds["unguarded_setter"], "A")["guarded_local"], False, "ung A guard_local")
    _eq(_subset(worlds["unguarded_setter"], "A")["d_closure_closed"], True, "ung A dclose")
    _eq(_subset(worlds["unguarded_setter"], "A,B")["leak_free"], True, "ung AB leak_free")
    _eq(_subset(worlds["toggle_noise"], "N0")["guarded_local"], False, "toggle N0 guard_local")
    _eq(_subset(worlds["toggle_noise"], "N0")["d_closure_closed"], True, "toggle N0 dclose")
    _eq(_subset(worlds["static_identity"], "A")["type_closure"], True, "static A type")
    _eq(_subset(worlds["static_identity"], "A")["regenerative_closure"], False, "static A regen")
    _eq(_subset(worlds["mutual_two_role_extension"], "A,B")["leak_free"], False, "ext AB leak_free")

    # Repair/D-closure detail on minimal cores
    for w, exp in {
        "mutual_two_role": [False],
        "same_type_three_tokens": [False, False, False],
        "bootstrap_marker": [False],
        "two_independent_cycles": [False, False],
        "selfguard_refresh_only": [False],
        "unguarded_setter": [True, True],
        "mutual_two_role_extension": [False],
        "toggle_noise": [True, True],
    }.items():
        _eq(
            [d["d_closure"]["closed"] for d in worlds[w]["core_details"]],
            exp,
            f"{w} core dclosure",
        )
    for w, exp_cost in {
        "mutual_two_role": [1],
        "same_type_three_tokens": [1, 1, 1],
        "bootstrap_marker": [1],
        "two_independent_cycles": [1, 1],
        "selfguard_refresh_only": [1],
        "unguarded_setter": [1, 1],
        "mutual_two_role_extension": [1],
        "toggle_noise": [1, 1],
    }.items():
        _eq(
            [d["one_shot_repair_core"]["worst_cost"] for d in worlds[w]["core_details"]],
            exp_cost,
            f"{w} core repair cost",
        )

    # Rule-ablation core cuts
    expected_rule_cuts = {
        "mutual_two_role": [["A"], ["B"]],
        "same_type_three_tokens": [["R0", "R1"], ["R0", "R2"], ["R1", "R2"]],
        "bootstrap_marker": [["A"], ["B"]],
        "two_independent_cycles": [["A", "C"], ["A", "D"], ["B", "C"], ["B", "D"]],
        "selfguard_refresh_only": [["A"], ["B"]],
        "unguarded_setter": [["A", "B"]],
        "mutual_two_role_extension": [["A"], ["B"]],
        "toggle_noise": [["N0", "N1"]],
    }
    for w, exp in expected_rule_cuts.items():
        _eq(
            worlds[w]["rule_ablation_core_cuts"]["minimal_cuts"],
            exp,
            f"{w} rule cuts",
        )
    for w in ("static_identity", "extension_only"):
        _eq(worlds[w]["rule_ablation_core_cuts"]["applicable"], False, f"{w} rule n/a")
    _eq(
        worlds["bootstrap_marker"]["rule_ablation_core_cuts"]["single_site_kills_all_cores"],
        {"A": True, "B": True, "M": False},
        "boot single kills",
    )
    _eq(
        worlds["selfguard_refresh_only"]["rule_ablation_core_cuts"]["single_site_kills_all_cores"],
        {"A": True, "B": True, "C": False},
        "self single kills",
    )

    # Target state-ablation cuts and predicate repair
    expected_target_repair = {
        ("mutual_two_role", "both_active"): True,
        ("same_type_three_tokens", "at_least_two_active"): True,
        ("same_type_three_tokens", "at_least_one_active"): False,
        ("bootstrap_marker", "AB"): True,
        ("bootstrap_marker", "ABM"): False,
        ("two_independent_cycles", "cycle_disjunction"): True,
        ("selfguard_refresh_only", "ABC"): False,
        ("unguarded_setter", "AB"): True,
        ("static_identity", "A"): False,
        ("mutual_two_role_extension", "AB"): True,
        ("extension_only", "R"): False,
        ("toggle_noise", "both_active"): True,
    }
    for (w, name), exp in expected_target_repair.items():
        _eq(
            _target(worlds[w], name)["one_shot_repair_all_sites"]["ok"],
            exp,
            f"{w}/{name} target repair",
        )

    expected_cuts = {
        ("mutual_two_role", "both_active"): {"(1, 1)": [["A", "B"]]},
        ("same_type_three_tokens", "at_least_two_active"): {
            "(1, 1, 1)": [["R0", "R1", "R2"]]
        },
        ("same_type_three_tokens", "at_least_one_active"): {
            "(1, 1, 1)": [["R0", "R1", "R2"]]
        },
        ("bootstrap_marker", "AB"): {
            "(1, 1, 1)": [["M", "A", "B"]],
            "(0, 1, 1)": [["A", "B"]],
        },
        ("bootstrap_marker", "ABM"): {"(1, 1, 1)": [["M"]]},
        ("two_independent_cycles", "cycle_disjunction"): {
            "(1, 1, 1, 1)": [["A", "B", "C", "D"]]
        },
        ("selfguard_refresh_only", "ABC"): {
            "(1, 1, 1)": [["C"], ["A", "B"]]
        },
        ("unguarded_setter", "AB"): {"(1, 1)": []},
        ("static_identity", "A"): {"(1,)": [["A"]]},
        ("mutual_two_role_extension", "AB"): {
            "(1, 1, 0)": [["A", "B"]],
            "(1, 1, 1)": [["A", "B"]],
        },
        ("extension_only", "R"): {"(1, 0)": [["R"]]},
        ("toggle_noise", "both_active"): {"(1, 1)": []},
    }
    for (w, name), exp in expected_cuts.items():
        _eq(_cut_map(_target(worlds[w], name)), exp, f"{w}/{name} state cuts")
        for ref in _target(worlds[w], name)["state_ablation_by_reference"]:
            _eq(ref["reachable_from_x0"], True, f"{w}/{name} ref reachable")

    # Gateway and formation checks
    gws = {g["label"]: g for g in r["gateway_tests"]}
    _eq(gws["AB enables derivative C"]["gateway"], True, "gateway ext")
    _eq(gws["R enables C (while R itself is not repairable)"]["gateway"], True, "gateway R->C")
    _eq(gws["M enables first A formation"]["gateway"], True, "gateway M->A")
    _eq(gws["negative control: N0 does not gate N1"]["gateway"], False, "gateway negative")
    fc = {f["label"]: f for f in r["formation_checks"]}
    _eq(fc["M forced raw in x0 disables AB formation"]["target_reachable"], False, "formation M off")
    _eq(fc["M present in x0 reaches AB (formation possible)"]["target_reachable"], True, "formation M on")
    _eq(fc["R forced raw in x0 disables C capability"]["target_reachable"], False, "formation R off")

    # Special checks
    sc = r["special_checks"]
    _eq(sc["all_events_one_site_write"], True, "one-site writes")
    _eq(sc["mutual_two_role"]["all_inactive_enabled_events"], [], "mut total loss dead")
    _eq(sc["mutual_two_role"]["both_active_reachable_from_all_inactive"], False, "mut no resurrection")
    _eq(sc["unguarded_setter"]["AB_reachable_from_all_inactive"], True, "ung total reset recoverable")
    _eq(sc["static_identity"]["x0_enabled_events"], ["renew_A"], "static enabled")
    _eq(sc["static_identity"]["x0_non_identity_successors"], [], "static no successor")
    _eq(sc["toggle_noise"]["all_events_enabled_at_every_state"], True, "toggle enabled all")
    _eq(
        sc["bootstrap_marker"]["all_pre_first_AB_states_have_M_active"],
        True,
        "bootstrap pre-first-AB M",
    )
    _eq(
        sc["bootstrap_marker"]["pre_first_AB_states"],
        [[1, 0, 0], [1, 1, 0]],
        "bootstrap pre-first-AB states",
    )

    # Exhaustive family exact counts
    ex = r["exhaustive_family"]
    _eq(ex["2"]["worlds"], 64, "ex n2 worlds")
    _eq(ex["3"]["worlds"], 4096, "ex n3 worlds")
    _eq(ex["2"]["guarded_empty_worlds"], 16, "ex n2 guarded")
    _eq(ex["3"]["guarded_empty_worlds"], 512, "ex n3 guarded")
    for n in ("2", "3"):
        _eq(ex[n]["P1_violations"], 0, f"ex n{n} P1")
        _eq(ex[n]["P2_violations"], 0, f"ex n{n} P2")
        _eq(ex[n]["P3_guarded_violations"], 0, f"ex n{n} P3 guarded")
        _eq(ex[n]["P3_guarded_dclosure_closed"], 0, f"ex n{n} P3 guarded closed")
        _eq(ex[n]["guarded_all_inactive_in_attr"], 0, f"ex n{n} empty in attr")
    _eq(ex["2"]["P3_guarded_attr_cases"], 48, "ex n2 P3 cases")
    _eq(ex["3"]["P3_guarded_attr_cases"], 3584, "ex n3 P3 cases")
    _eq(ex["2"]["P3_unguarded_dclosure_closed_cases"], 104, "ex n2 unguarded positive")
    _eq(ex["3"]["P3_unguarded_dclosure_closed_cases"], 17216, "ex n3 unguarded positive")


def tamper_probes(base: Dict[str, Any]) -> List[str]:
    """Mutate one field per probe; the manual validator must reject each."""
    probes: List[Dict[str, Any]] = []

    def add(name: str, fn) -> None:
        probes.append({"name": name, "fn": fn})

    add("mutual_regen_core", lambda r: r["worlds"]["mutual_two_role"]["minimal_regenerative_closure"].__setitem__("cores", [["A"]]))
    add("mutual_dclosure_flag", lambda r: r["worlds"]["mutual_two_role"]["subset_table"]["A,B"].__setitem__("d_closure_closed", True))
    add("mutual_guard_flag", lambda r: r["worlds"]["mutual_two_role"]["subset_table"]["A,B"].__setitem__("guarded_local", False))
    add("copy_pair_regen", lambda r: r["worlds"]["same_type_three_tokens"]["subset_table"]["R0,R1"].__setitem__("regenerative_closure", False))
    add("bootstrap_core", lambda r: r["worlds"]["bootstrap_marker"]["minimal_regenerative_closure"].__setitem__("cores", [["M", "A", "B"]]))
    add("bootstrap_AB_cut", lambda r: r["worlds"]["bootstrap_marker"]["targets"][0]["state_ablation_by_reference"][0].__setitem__("minimal_state_ablation_cuts", [["A", "B"]]))
    add("bootstrap_ABM_cut", lambda r: r["worlds"]["bootstrap_marker"]["targets"][1]["state_ablation_by_reference"][0].__setitem__("minimal_state_ablation_cuts", [["A", "B", "M"]]))
    add("bootstrap_ABM_repair", lambda r: r["worlds"]["bootstrap_marker"]["targets"][1]["one_shot_repair_all_sites"].__setitem__("ok", True))
    add("selfguard_ABC_type", lambda r: r["worlds"]["selfguard_refresh_only"]["subset_table"]["A,B,C"].__setitem__("type_closure", False))
    add("selfguard_C_type", lambda r: r["worlds"]["selfguard_refresh_only"]["subset_table"]["C"].__setitem__("type_closure", True))
    add("unguarded_guard_core", lambda r: r["worlds"]["unguarded_setter"]["minimal_regenerative_and_guarded_local"].__setitem__("cores", [["A"]]))
    add("toggle_dclosure", lambda r: r["worlds"]["toggle_noise"]["subset_table"]["N0"].__setitem__("d_closure_closed", False))
    add("gateway_negative", lambda r: r["gateway_tests"][3].__setitem__("gateway", True))
    add("formation_M_off", lambda r: r["formation_checks"][0].__setitem__("target_reachable", True))
    add("rule_cut_two_cycles", lambda r: r["worlds"]["two_independent_cycles"]["rule_ablation_core_cuts"].__setitem__("minimal_cuts", [["A", "B"]]))
    add("state_cut_toggle", lambda r: r["worlds"]["toggle_noise"]["targets"][0]["state_ablation_by_reference"][0].__setitem__("minimal_state_ablation_cuts", [["N0", "N1"]]))
    add("bootstrap_pre_first_M", lambda r: r["special_checks"]["bootstrap_marker"].__setitem__("all_pre_first_AB_states_have_M_active", False))
    add("exhaustive_guarded_n3", lambda r: r["exhaustive_family"]["3"].__setitem__("guarded_empty_worlds", 511))
    add("exhaustive_P3_n2", lambda r: r["exhaustive_family"]["2"].__setitem__("P3_guarded_dclosure_closed", 1))

    passed = []
    for p in probes:
        r = copy.deepcopy(base)
        p["fn"](r)
        try:
            validate_against_manual(r)
        except ValidationError:
            passed.append(p["name"])
        else:
            raise ValidationError(f"tamper probe not detected: {p['name']}")
    return passed


def main() -> None:
    if not DATA_PATH.exists():
        raise SystemExit("run d2_study.py first")
    payload = DATA_PATH.read_text(encoding="utf-8")
    loaded = json.loads(payload)
    validate_against_manual(loaded)
    rebuilt = json.loads(json.dumps(S.build_results(), sort_keys=True))
    if loaded != rebuilt:
        raise SystemExit("data/d2_results.json differs from fresh build_results()")
    probes = tamper_probes(loaded)
    sha = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    print("d2_verify PASS")
    print("manual_checks: passed")
    print("recompute_equals_json: true")
    print(f"tamper_probes: {len(probes)}/{len(probes)} rejected")
    print("sha256:", sha)


if __name__ == "__main__":
    main()
