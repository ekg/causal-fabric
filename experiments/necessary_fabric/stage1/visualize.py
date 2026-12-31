"""Deterministic accessible SVG visualizations for Necessary Fabric Stage 1.

This module reads ``data/raw.json`` (or an explicitly supplied raw object/path),
recomputes/validates the load-bearing Lane A/B/D semantic values, and regenerates:

  * notes/necessary_fabric/stage1/visualizations/persistence_profiles.svg
  * notes/necessary_fabric/stage1/visualizations/geometry_response.svg
  * notes/necessary_fabric/stage1/visualizations/observer_access.svg
  * notes/necessary_fabric/stage1/visualizations/metadata.json

Everything is deterministic: fixed coordinates, sorted JSON keys, integer
layout values, and no timestamps or randomness.  SVG files contain XML
<title>, <desc>, role="img", aria-label and an embedded canonical-JSON
<metadata> block whose content matches metadata.json and raw.json.

Checker-facing API:
  * recompute_semantics(raw) -> canonical semantic values (with consistency checks)
  * compute_outputs(raw=None) -> dict with metadata + expected SVG texts (no writes)
  * generate(raw=None, out_dir=None) -> writes SVGs + metadata.json, returns metadata
  * check(raw=None, out_dir=None) -> verifies existing artifacts against fresh
    recomputation, returns {"ok": bool, "errors": [...], ...}

CLI:
  python visualize.py                # regenerate SVG + metadata files
  python visualize.py --check        # verify without writing (exit 0/1)
  python visualize.py --json         # regenerate and print metadata JSON
  python visualize.py --raw PATH --out-dir DIR
"""
from __future__ import annotations

import argparse
from collections import deque
import copy
from fractions import Fraction
import hashlib
import html
from itertools import product
import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple, Union
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent


def _find_root() -> Path:
    for candidate in [HERE, *HERE.parents]:
        if (candidate / "AGENTS.md").exists() and (candidate / "DIRECTION.md").exists():
            return candidate
    # Repository layout: <root>/experiments/necessary_fabric/stage1
    return HERE.parents[3]


ROOT = _find_root()
DEFAULT_RAW = HERE / "data" / "raw.json"
DEFAULT_OUT = ROOT / "notes" / "necessary_fabric" / "stage1" / "visualizations"

METADATA_SCHEMA = "necessary_fabric_stage1_visual_metadata_v1"
RAW_SCHEMA = "necessary_fabric_stage1_v1"
METADATA_FILENAME = "metadata.json"

LANE_A_ORDER = (
    "dying",
    "static",
    "noisy_non_generative",
    "repair",
    "reproductive_repair",
)

FIGURE_ORDER = (
    "persistence_profiles.svg",
    "geometry_response.svg",
    "observer_access.svg",
)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(f"raw.json semantic inconsistency: {message}")


def canonical_json(obj: Any) -> str:
    """Deterministic compact JSON used for metadata and digests."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def jval(value: Any) -> str:
    """Exact JSON rendering of a semantic value (preserves strings/bools/null)."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _esc_text(value: Any) -> str:
    # XML text needs & and < escaped; leave > literal so "->" strings remain
    # directly readable as JSON when <metadata> is parsed by simple checkers.
    return str(value).replace("&", "&amp;").replace("<", "&lt;")


def _esc_attr(value: Any) -> str:
    return html.escape(str(value), quote=True)


# ---------------------------------------------------------------------------
# Independent recomputations used to validate raw.json semantics
# ---------------------------------------------------------------------------

def _direct_relay_bisimulation() -> Dict[str, Any]:
    """Recompute Lane B direct-vs-relay observer equivalence (read sites {0,2}).

    The two three-site machines implement the witness described in raw.json:
    direct realization (inert hidden site h=0) and relay realization (pulse
    passes through hidden site h).  This is an independent product BFS.
    """
    actions = ("pulse", "reset1", "toggle")

    def d_step(state: Tuple[int, int, int], action: str) -> Tuple[int, int, int]:
        x0, h, x2 = state
        if action == "pulse":
            return (x0, h, x0)
        if action == "reset1":
            return (x0, h, 0)
        if action == "toggle":
            return (1 - x0, h, x2)
        raise KeyError(action)

    def r_step(state: Tuple[int, int, int], action: str) -> Tuple[int, int, int]:
        x0, h, x2 = state
        if action == "pulse":
            h2 = x0
            return (x0, h2, h2)
        if action == "reset1":
            return (x0, h, 0)
        if action == "toggle":
            return (1 - x0, h, x2)
        raise KeyError(action)

    start_d: Tuple[int, int, int] = (1, 0, 0)
    start_r: Tuple[int, int, int] = (1, 0, 0)
    seen = {(start_d, start_r)}
    queue = deque([(start_d, start_r)])
    while queue:
        sd, sr = queue.popleft()
        _require((sd[0], sd[2]) == (sr[0], sr[2]), "direct/relay observations diverge")
        for action in actions:
            nd = d_step(sd, action)
            nr = r_step(sr, action)
            _require((nd[0], nd[2]) == (nr[0], nr[2]), f"direct/relay observation mismatch after {action}")
            pair = (nd, nr)
            if pair not in seen:
                seen.add(pair)
                queue.append(pair)

    direct_after_pulse = d_step(start_d, "pulse")
    relay_after_pulse = r_step(start_r, "pulse")
    # Event counts of the declared pulse protocol expansions:
    # direct pulse = one local event; relay pulse = two local events.
    direct_pulse_cost = 1
    relay_pulse_cost = 2
    return {
        "relation_size": len(seen),
        "direct_after_pulse": list(direct_after_pulse),
        "relay_after_pulse": list(relay_after_pulse),
        "direct_h_after_pulse": direct_after_pulse[1],
        "relay_h_after_pulse": relay_after_pulse[1],
        "direct_pulse_cost": direct_pulse_cost,
        "relay_pulse_cost": relay_pulse_cost,
    }


def _enumerate_unary_retention() -> Dict[str, Any]:
    """Recompute Lane B's 64-case unary-bit retention enumeration."""
    maps: List[Tuple[int, int]] = list(product((0, 1), repeat=2))
    checked = 0
    universal_pairs = 0
    collapsed_universal = 0
    for damage_map in maps:
        for repair_step_1 in maps:
            for repair_step_2 in maps:
                checked += 1
                d = lambda s, m=damage_map: m[s]
                r = lambda s, e1=repair_step_1, e2=repair_step_2: e2[e1[s]]
                if r(d(0)) == 0 and r(d(1)) == 1:
                    universal_pairs += 1
                    if d(0) == d(1):
                        collapsed_universal += 1
    return {
        "checked": checked,
        "universal_restore_pairs": universal_pairs,
        "universal_restore_with_collapsed_damage": collapsed_universal,
        "implication_holds": collapsed_universal == 0,
    }


def _external_ring_bisimulation_relation_size(n: int, shortcut_to: int) -> int:
    """Recompute Lane D's fixed-external-observer ring product relation size.

    Baseline ring (persistent flag 0) is paired with the shortcut-installed
    initial world (flag 1), with signals as the only observed output and with
    ``short_forward`` excluded from the observer action interface.  Structural
    install/remove actions are included in the interface (they keep the paired
    flags synchronized).  Propagation is clockwise around the ring.
    """
    init = (1, 0, 1, 1)  # sig1, flag1, sig2, flag2
    seen = {init}
    queue = deque([init])
    while queue:
        sig1, flag1, sig2, flag2 = queue.popleft()
        _require(sig1 == sig2, "external ring observer signals diverged")
        for i in range(n):
            j = (i + 1) % n
            enabled1 = bool((sig1 >> i) & 1)
            enabled2 = bool((sig2 >> i) & 1)
            _require(enabled1 == enabled2, "external ring enabledness diverged")
            if enabled1:
                state = (sig1 | (1 << j), flag1, sig2 | (1 << j), flag2)
                if state not in seen:
                    seen.add(state)
                    queue.append(state)
        for new_flag in (1, 0):  # install_shortcut, remove_shortcut
            state = (sig1, new_flag, sig2, new_flag)
            if state not in seen:
                seen.add(state)
                queue.append(state)
    return len(seen)


def _matrix_metrics(matrix: Sequence[Sequence[Optional[int]]]) -> Dict[str, Any]:
    n = len(matrix)
    _require(n > 0 and all(len(row) == n for row in matrix), "matrix must be square and nonempty")
    vals = [
        int(matrix[i][j])
        for i in range(n)
        for j in range(n)
        if i != j and matrix[i][j] is not None
    ]
    finite_pairs = len(vals)
    total_pairs = n * (n - 1)
    return {
        "diameter": max(vals) if vals else None,
        "distinct_positive_distances": sorted({v for v in vals if v > 0}),
        "finite_pair_fraction": str(Fraction(finite_pairs, total_pairs)) if total_pairs else "0",
        "sum_ordered_distances": sum(vals),
    }


# ---------------------------------------------------------------------------
# Semantic recomputation and validation
# ---------------------------------------------------------------------------

def recompute_semantics(raw: Mapping[str, Any]) -> Dict[str, Any]:
    """Return canonical Lane A/B/D semantics recomputed/validated from raw.json.

    Derived quantities (profile counts, repair maxima, retention enumeration,
    observer relation sizes, distance metrics/sums/deltas) are recomputed from
    the raw structures and checked against the raw summary fields.  Any
    inconsistency raises ValueError rather than producing misleading artwork.
    """
    _require(raw.get("schema") == RAW_SCHEMA, f"unsupported raw schema {raw.get('schema')!r}")
    for lane_key in ("lane_a", "lane_b", "lane_d"):
        _require(lane_key in raw, f"missing {lane_key}")

    # ---------------- Lane A ----------------
    lane_a = raw["lane_a"]
    profiles_raw = lane_a["profiles"]
    missing_profiles = [name for name in LANE_A_ORDER if name not in profiles_raw]
    _require(not missing_profiles, f"missing Lane A profiles {missing_profiles}")
    profile_order = [name for name in LANE_A_ORDER if name in profiles_raw]
    profile_order += sorted(set(profiles_raw) - set(profile_order))

    recomputed_a: Dict[str, Dict[str, Any]] = {}
    for name in profile_order:
        p = profiles_raw[name]
        records = p["damage_records"]
        recoverable_flags = [bool(r["recoverable"]) for r in records]
        recomputed_recoverable = all(recoverable_flags)
        repair_cost_strings = [r["repair_cost"] for r in records if r["recoverable"]]
        _require(
            all(isinstance(c, str) and c.isdigit() for c in repair_cost_strings),
            f"Lane A {name} has non-integer repair cost {repair_cost_strings!r}",
        )
        recomputed_max_cost = str(max((int(c) for c in repair_cost_strings), default=0))
        expanded = p["expanded_witness"]
        recomputed_new_structure = expanded is not None
        recomputed_generative = bool(expanded is not None and expanded.get("expanded_recoverable") is True)
        recomputed_reachable_count = len(p["reachable_states"])

        _require(
            recomputed_reachable_count == p["reachable_state_count"],
            f"Lane A {name} reachable_state_count {p['reachable_state_count']} != {recomputed_reachable_count}",
        )
        _require(
            recomputed_recoverable == p["recoverable_from_each_single_damage"],
            f"Lane A {name} recoverability mismatch",
        )
        _require(recomputed_max_cost == p["max_repair_cost"], f"Lane A {name} max_repair_cost mismatch")
        _require(recomputed_new_structure == p["new_structure_reachable"], f"Lane A {name} new_structure mismatch")
        _require(recomputed_generative == p["generative"], f"Lane A {name} generative mismatch")

        record_summary = {
            "closed_internal": p["closed_internal"],
            "recoverable_from_each_single_damage": recomputed_recoverable,
            "max_repair_cost": recomputed_max_cost,
            "new_structure_reachable": recomputed_new_structure,
            "generative": recomputed_generative,
            "reachable_state_count": recomputed_reachable_count,
        }
        summary_entry = lane_a["summary"].get(name)
        _require(summary_entry is not None, f"Lane A summary missing {name}")
        for key, value in record_summary.items():
            _require(summary_entry.get(key) == value, f"Lane A summary {name}.{key} mismatch")
        expected_entry = lane_a["expected_summary"].get(name, {})
        for key, value in expected_entry.items():
            _require(record_summary.get(key) == value, f"Lane A expected_summary {name}.{key} mismatch")

        recomputed_a[name] = {
            **record_summary,
            "damage_record_count": len(records),
            "recoverable_damage_record_count": sum(1 for flag in recoverable_flags if flag),
            "expanded_new_roles": None if expanded is None else expanded["new_roles"],
            "expanded_state": None if expanded is None else expanded["expanded_state"],
            "expanded_recoverable": None if expanded is None else expanded["expanded_recoverable"],
        }

    expected_summary_matches = all(
        recomputed_a[name].get(k) == v
        for name, expected in lane_a["expected_summary"].items()
        for k, v in expected.items()
    )
    _require(expected_summary_matches, "Lane A expected_summary does not match recomputed profiles")

    semantic_lane_a = {
        "lane": lane_a["lane"],
        "lineage": lane_a["lineage"],
        "profile_order": profile_order,
        "profiles": {name: copy.deepcopy(profiles_raw[name]) for name in profile_order},
        "summary": copy.deepcopy(lane_a["summary"]),
        "expected_summary": copy.deepcopy(lane_a["expected_summary"]),
        "negative_control_lesson": lane_a["negative_control_lesson"],
        "richer_profiles": copy.deepcopy(lane_a["richer_profiles"]),
        "formalization_note": lane_a["formalization_note"],
        "recomputed": recomputed_a,
        "expected_summary_matches_recomputed": expected_summary_matches,
    }

    # ---------------- Lane B ----------------
    lane_b = raw["lane_b"]
    obs_pair = lane_b["observer_equivalence_pair"]
    bisim = obs_pair["bisimulation"]
    hidden_after = obs_pair["hidden_state_after_pulse"]
    direct_relay = _direct_relay_bisimulation()

    _require(bisim["equivalent"] is True, "Lane B observer bisimulation not equivalent")
    _require(
        bisim["relation_size"] == direct_relay["relation_size"],
        f"Lane B relation_size {bisim['relation_size']} != recomputed {direct_relay['relation_size']}",
    )
    _require(
        bisim["pulse_cost_direct"] == str(direct_relay["direct_pulse_cost"]),
        "Lane B direct realization cost mismatch",
    )
    _require(
        bisim["pulse_cost_relay"] == str(direct_relay["relay_pulse_cost"]),
        "Lane B relay realization cost mismatch",
    )
    _require(
        hidden_after["direct_h"] == direct_relay["direct_h_after_pulse"],
        "Lane B direct_h_after_pulse mismatch",
    )
    _require(
        hidden_after["relay_h"] == direct_relay["relay_h_after_pulse"],
        "Lane B relay_h_after_pulse mismatch",
    )
    recomputed_reading_h = hidden_after["direct_h"] != hidden_after["relay_h"]
    _require(obs_pair["reading_h_distinguishes"] is recomputed_reading_h, "Lane B reading_h_distinguishes mismatch")

    positive = lane_b["positive_witness"]
    positive_states = [tuple(state) for state in positive["states"]]
    _require(len(positive_states) == 2, "Lane B positive witness needs two states")
    pos_damaged_0 = positive["damaged_states"][str(positive_states[0])]
    pos_damaged_1 = positive["damaged_states"][str(positive_states[1])]
    recomputed_positive_distinct = pos_damaged_0 != pos_damaged_1
    _require(
        recomputed_positive_distinct == positive["distinct_damaged_states"],
        "Lane B positive distinct_damaged_states mismatch",
    )
    _require(positive["common_repair_word"] == ["clear1"], "Lane B common_repair_word mismatch")
    # clear1 sets site 1 to 0 on the damaged states.
    for state in positive_states:
        damaged = positive["damaged_states"][str(state)]
        repaired = positive["repaired_states"][str(state)]
        _require(repaired == [damaged[0], 0], f"Lane B repaired_state mismatch for {state}")

    boundary = lane_b["boundary_counterexample"]
    boundary_states = [tuple(state) for state in boundary["states"]]
    boundary_damaged_0 = boundary["damaged_states"][str(boundary_states[0])]
    boundary_damaged_1 = boundary["damaged_states"][str(boundary_states[1])]
    recomputed_collapsed = boundary_damaged_0 == boundary_damaged_1
    _require(recomputed_collapsed == boundary["collapsed"], "Lane B collapsed mismatch")
    _require(boundary["universal_repair_word_up_to_length_3"] is None, "Lane B collapse should have no universal word")

    enum_recomputed = _enumerate_unary_retention()
    finite_enum = lane_b["finite_enumeration"]
    for key, value in enum_recomputed.items():
        _require(finite_enum.get(key) == value, f"Lane B finite_enumeration.{key} mismatch")

    semantic_lane_b = {
        "lane": lane_b["lane"],
        "theorem_id": lane_b["theorem_id"],
        "theorem_statement": lane_b["theorem_statement"],
        "proof_lean_theorem": lane_b["proof_lean_theorem"],
        "proof_lean_exact_state_theorem": lane_b["proof_lean_exact_state_theorem"],
        "cost_model": lane_b["cost_model"],
        "positive_witness": copy.deepcopy(positive),
        "boundary_counterexample": copy.deepcopy(boundary),
        "finite_enumeration": copy.deepcopy(finite_enum),
        "observer_equivalence_pair": copy.deepcopy(obs_pair),
        "resource_lower_bound_study": copy.deepcopy(lane_b["resource_lower_bound_study"]),
        "recomputed": {
            "observer_equivalent": bisim["equivalent"],
            "observer_relation_size": bisim["relation_size"],
            "observer_relation_size_recomputed": direct_relay["relation_size"],
            "pulse_cost_direct": bisim["pulse_cost_direct"],
            "pulse_cost_relay": bisim["pulse_cost_relay"],
            "direct_pulse_cost_recomputed": direct_relay["direct_pulse_cost"],
            "relay_pulse_cost_recomputed": direct_relay["relay_pulse_cost"],
            "read_sites": obs_pair["read_sites"],
            "actions": obs_pair["actions"],
            "hidden_state_after_pulse": copy.deepcopy(hidden_after),
            "hidden_state_after_pulse_recomputed": {
                "direct_h": direct_relay["direct_h_after_pulse"],
                "relay_h": direct_relay["relay_h_after_pulse"],
            },
            "reading_h_distinguishes": recomputed_reading_h,
            "positive_distinct_damaged_states": recomputed_positive_distinct,
            "collapse_collapsed": recomputed_collapsed,
            "collapse_universal_repair_word_up_to_length_3": boundary["universal_repair_word_up_to_length_3"],
            "finite_enumeration": enum_recomputed,
        },
    }

    # ---------------- Lane D ----------------
    lane_d = raw["lane_d"]
    ring = lane_d["geometric_ring"]
    star = lane_d["low_diameter_star"]
    finding = lane_d["geometry_response_finding"]
    layer = lane_d["layer_distinction"]

    ring_n = ring["n"]
    star_n = star["n"]
    _require(ring_n == len(ring["base_matrix"]) == len(ring["shortcut_matrix"]), "ring n mismatch")
    _require(star_n == len(star["base_matrix"]) == len(star["shortcut_matrix"]), "star n mismatch")

    ring_base_metrics = _matrix_metrics(ring["base_matrix"])
    ring_short_metrics = _matrix_metrics(ring["shortcut_matrix"])
    star_base_metrics = _matrix_metrics(star["base_matrix"])
    star_short_metrics = _matrix_metrics(star["shortcut_matrix"])

    _require(ring_base_metrics == ring["base_metrics"], "ring base_metrics mismatch")
    _require(ring_short_metrics == ring["shortcut_metrics"], "ring shortcut_metrics mismatch")
    _require(star_base_metrics == star["base_metrics"], "star base_metrics mismatch")
    _require(star_short_metrics == star["shortcut_metrics"], "star shortcut_metrics mismatch")

    _require(ring["source0_base"] == ring["base_matrix"][0], "ring source0_base matrix-row mismatch")
    _require(ring["source0_shortcut"] == ring["shortcut_matrix"][0], "ring source0_shortcut matrix-row mismatch")
    ring_src_sum_base = sum(int(v) for v in ring["source0_base"])
    ring_src_sum_short = sum(int(v) for v in ring["source0_shortcut"])
    ring_src_delta = ring_src_sum_base - ring_src_sum_short
    _require(ring_src_sum_base == ring["source_sum_base"], "ring source_sum_base mismatch")
    _require(ring_src_sum_short == ring["source_sum_shortcut"], "ring source_sum_shortcut mismatch")
    _require(ring_src_delta == ring["source_sum_delta"], "ring source_sum_delta mismatch")
    ring_pair_base = int(ring["base_matrix"][0][4])
    ring_pair_short = int(ring["shortcut_matrix"][0][4])
    ring_pair_delta = ring_pair_base - ring_pair_short
    _require(ring_pair_delta == ring["pair_0_4_delta"], "ring pair_0_4_delta mismatch")
    ring_all_delta = ring_base_metrics["sum_ordered_distances"] - ring_short_metrics["sum_ordered_distances"]

    _require(star["hub_source_base"] == star["base_matrix"][0], "star hub_source_base matrix-row mismatch")
    _require(star["hub_source_shortcut"] == star["shortcut_matrix"][0], "star hub_source_shortcut matrix-row mismatch")
    _require(star["leaf1_source_base"] == star["base_matrix"][1], "star leaf1_source_base matrix-row mismatch")
    _require(star["leaf1_source_shortcut"] == star["shortcut_matrix"][1], "star leaf1_source_shortcut matrix-row mismatch")
    star_hub_sum_base = sum(int(v) for v in star["hub_source_base"])
    star_hub_sum_short = sum(int(v) for v in star["hub_source_shortcut"])
    star_leaf_sum_base = sum(int(v) for v in star["leaf1_source_base"])
    star_leaf_sum_short = sum(int(v) for v in star["leaf1_source_shortcut"])
    star_hub_delta = star_hub_sum_base - star_hub_sum_short
    star_leaf_delta = star_leaf_sum_base - star_leaf_sum_short
    _require(star_hub_delta == star["hub_source_sum_delta"], "star hub_source_sum_delta mismatch")
    _require(star_leaf_delta == star["leaf1_source_sum_delta"], "star leaf1_source_sum_delta mismatch")
    star_pair_base = int(star["base_matrix"][1][2])
    star_pair_short = int(star["shortcut_matrix"][1][2])
    star_pair_delta = star_pair_base - star_pair_short
    _require(star_pair_delta == star["pair_leaf1_leaf2_delta"], "star pair_leaf1_leaf2_delta mismatch")
    _require(star["diameter_base"] == star_base_metrics["diameter"], "star diameter_base mismatch")
    _require(star["diameter_shortcut"] == star_short_metrics["diameter"], "star diameter_shortcut mismatch")
    star_all_delta = star_base_metrics["sum_ordered_distances"] - star_short_metrics["sum_ordered_distances"]

    # Check the response-finding fields against recomputed matrix/figure values.
    _require(finding["ring_source_sum_delta"] == ring_src_delta, "finding ring_source_sum_delta mismatch")
    _require(finding["ring_all_pairs_sum_delta"] == ring_all_delta, "finding ring_all_pairs_sum_delta mismatch")
    _require(finding["star_hub_source_sum_delta"] == star_hub_delta, "finding star_hub_source_sum_delta mismatch")
    _require(finding["star_leaf_source_sum_delta"] == star_leaf_delta, "finding star_leaf_source_sum_delta mismatch")
    _require(finding["external_fixed_0_4"] == ring_pair_base, "finding external_fixed_0_4 mismatch")
    _require(finding["internal_shortcut_0_4"] == ring_pair_short, "finding internal_shortcut_0_4 mismatch")
    _require(finding["external_fixed_1_2"] == star_pair_base, "finding external_fixed_1_2 mismatch")
    _require(finding["internal_shortcut_1_2"] == star_pair_short, "finding internal_shortcut_1_2 mismatch")
    _require(finding["restricted_external_observer_bisimulation_equivalent"] is True, "external observer bisimulation not equivalent")

    # Independent recomputation of the fixed-external-observer product relation size.
    shortcut_targets = [
        j for j in range(1, ring_n)
        if int(ring["shortcut_matrix"][0][j]) < int(ring["base_matrix"][0][j])
    ]
    _require(bool(shortcut_targets), "cannot identify ring shortcut target from matrix deltas")
    shortcut_to = shortcut_targets[0]
    ext_rel_recomputed = _external_ring_bisimulation_relation_size(ring_n, shortcut_to)
    _require(
        finding["restricted_external_observer_relation_size"] == ext_rel_recomputed,
        f"external_observer_relation_size {finding['restricted_external_observer_relation_size']} != recomputed {ext_rel_recomputed}",
    )
    _require(
        layer["same_supplied_graph_two_internal_values"]["ring_flag0"] == ring["source0_base"]
        and layer["same_supplied_graph_two_internal_values"]["ring_flag1"] == ring["source0_shortcut"],
        "layer_distinction internal profiles mismatch raw ring profiles",
    )

    ring_sem = copy.deepcopy(ring)
    ring_sem.update({
        "diameter_base": ring_base_metrics["diameter"],
        "diameter_shortcut": ring_short_metrics["diameter"],
        "pair_0_4_base": ring_pair_base,
        "pair_0_4_shortcut": ring_pair_short,
        "all_pairs_sum_base": ring_base_metrics["sum_ordered_distances"],
        "all_pairs_sum_shortcut": ring_short_metrics["sum_ordered_distances"],
        "all_pairs_sum_delta": ring_all_delta,
    })
    star_sem = copy.deepcopy(star)
    star_sem.update({
        "hub_source_sum_base": star_hub_sum_base,
        "hub_source_sum_shortcut": star_hub_sum_short,
        "leaf1_source_sum_base": star_leaf_sum_base,
        "leaf1_source_sum_shortcut": star_leaf_sum_short,
        "pair_leaf1_leaf2_base": star_pair_base,
        "pair_leaf1_leaf2_shortcut": star_pair_short,
        "all_pairs_sum_base": star_base_metrics["sum_ordered_distances"],
        "all_pairs_sum_shortcut": star_short_metrics["sum_ordered_distances"],
        "all_pairs_sum_delta": star_all_delta,
    })

    semantic_lane_d = {
        "lane": lane_d["lane"],
        "worlds": copy.deepcopy(lane_d["worlds"]),
        "geometric_ring": ring_sem,
        "low_diameter_star": star_sem,
        "geometry_response_finding": copy.deepcopy(finding),
        "layer_distinction": copy.deepcopy(layer),
        "adaptive_network": copy.deepcopy(lane_d["adaptive_network"]),
        "scope_note": lane_d["scope_note"],
        "recomputed": {
            "ring_base_metrics": ring_base_metrics,
            "ring_shortcut_metrics": ring_short_metrics,
            "star_base_metrics": star_base_metrics,
            "star_shortcut_metrics": star_short_metrics,
            "ring_source_sum_base": ring_src_sum_base,
            "ring_source_sum_shortcut": ring_src_sum_short,
            "ring_source_sum_delta": ring_src_delta,
            "ring_all_pairs_sum_base": ring_base_metrics["sum_ordered_distances"],
            "ring_all_pairs_sum_shortcut": ring_short_metrics["sum_ordered_distances"],
            "ring_all_pairs_sum_delta": ring_all_delta,
            "ring_pair_0_4_base": ring_pair_base,
            "ring_pair_0_4_shortcut": ring_pair_short,
            "ring_pair_0_4_delta": ring_pair_delta,
            "star_hub_source_sum_base": star_hub_sum_base,
            "star_hub_source_sum_shortcut": star_hub_sum_short,
            "star_hub_source_sum_delta": star_hub_delta,
            "star_leaf1_source_sum_base": star_leaf_sum_base,
            "star_leaf1_source_sum_shortcut": star_leaf_sum_short,
            "star_leaf1_source_sum_delta": star_leaf_delta,
            "star_pair_leaf1_leaf2_base": star_pair_base,
            "star_pair_leaf1_leaf2_shortcut": star_pair_short,
            "star_pair_leaf1_leaf2_delta": star_pair_delta,
            "star_all_pairs_sum_base": star_base_metrics["sum_ordered_distances"],
            "star_all_pairs_sum_shortcut": star_short_metrics["sum_ordered_distances"],
            "star_all_pairs_sum_delta": star_all_delta,
            "restricted_external_observer_relation_size": ext_rel_recomputed,
            "external_observer_relation_size_raw": finding["restricted_external_observer_relation_size"],
            "restricted_external_observer_bisimulation_equivalent": finding["restricted_external_observer_bisimulation_equivalent"],
            "external_fixed_0_4": ring_pair_base,
            "internal_shortcut_0_4": ring_pair_short,
            "external_fixed_1_2": star_pair_base,
            "internal_shortcut_1_2": star_pair_short,
            "ring_shortcut_target": shortcut_to,
        },
    }

    # Flat key-values section for quick checker assertions.
    key_values = {
        "lane_a_profiles": {
            name: {
                "closed_internal": recomputed_a[name]["closed_internal"],
                "recoverable_from_each_single_damage": recomputed_a[name]["recoverable_from_each_single_damage"],
                "generative": recomputed_a[name]["generative"],
                "new_structure_reachable": recomputed_a[name]["new_structure_reachable"],
                "reachable_state_count": recomputed_a[name]["reachable_state_count"],
                "max_repair_cost": recomputed_a[name]["max_repair_cost"],
            }
            for name in profile_order
        },
        "lane_b_observer_equivalence": {
            "equivalent": bisim["equivalent"],
            "relation_size": bisim["relation_size"],
            "relation_size_recomputed": direct_relay["relation_size"],
            "pulse_cost_direct": bisim["pulse_cost_direct"],
            "pulse_cost_relay": bisim["pulse_cost_relay"],
            "read_sites": copy.deepcopy(obs_pair["read_sites"]),
            "actions": copy.deepcopy(obs_pair["actions"]),
            "hidden_state_after_pulse": copy.deepcopy(hidden_after),
            "reading_h_distinguishes": recomputed_reading_h,
        },
        "lane_b_retention": {
            "theorem_id": lane_b["theorem_id"],
            "positive_distinct_damaged_states": recomputed_positive_distinct,
            "collapse_collapsed": recomputed_collapsed,
            "collapse_universal_repair_word_up_to_length_3": boundary["universal_repair_word_up_to_length_3"],
            "finite_enumeration_checked": finite_enum["checked"],
            "finite_enumeration_universal_restore_pairs": finite_enum["universal_restore_pairs"],
            "finite_enumeration_universal_restore_with_collapsed_damage": finite_enum["universal_restore_with_collapsed_damage"],
            "finite_enumeration_implication_holds": finite_enum["implication_holds"],
        },
        "lane_d_ring": {
            "n": ring_n,
            "source0_base": copy.deepcopy(ring["source0_base"]),
            "source0_shortcut": copy.deepcopy(ring["source0_shortcut"]),
            "source_sum_base": ring_src_sum_base,
            "source_sum_shortcut": ring_src_sum_short,
            "source_sum_delta": ring_src_delta,
            "pair_0_4_base": ring_pair_base,
            "pair_0_4_shortcut": ring_pair_short,
            "pair_0_4_delta": ring_pair_delta,
            "all_pairs_sum_base": ring_base_metrics["sum_ordered_distances"],
            "all_pairs_sum_shortcut": ring_short_metrics["sum_ordered_distances"],
            "all_pairs_sum_delta": ring_all_delta,
            "diameter_base": ring_base_metrics["diameter"],
            "diameter_shortcut": ring_short_metrics["diameter"],
        },
        "lane_d_star": {
            "n": star_n,
            "hub_source_base": copy.deepcopy(star["hub_source_base"]),
            "hub_source_shortcut": copy.deepcopy(star["hub_source_shortcut"]),
            "hub_source_sum_base": star_hub_sum_base,
            "hub_source_sum_shortcut": star_hub_sum_short,
            "hub_source_sum_delta": star_hub_delta,
            "leaf1_source_base": copy.deepcopy(star["leaf1_source_base"]),
            "leaf1_source_shortcut": copy.deepcopy(star["leaf1_source_shortcut"]),
            "leaf1_source_sum_base": star_leaf_sum_base,
            "leaf1_source_sum_shortcut": star_leaf_sum_short,
            "leaf1_source_sum_delta": star_leaf_delta,
            "pair_leaf1_leaf2_base": star_pair_base,
            "pair_leaf1_leaf2_shortcut": star_pair_short,
            "pair_leaf1_leaf2_delta": star_pair_delta,
            "all_pairs_sum_base": star_base_metrics["sum_ordered_distances"],
            "all_pairs_sum_shortcut": star_short_metrics["sum_ordered_distances"],
            "all_pairs_sum_delta": star_all_delta,
            "diameter_base": star_base_metrics["diameter"],
            "diameter_shortcut": star_short_metrics["diameter"],
        },
        "lane_d_observer": {
            "restricted_external_observer_bisimulation_equivalent": finding["restricted_external_observer_bisimulation_equivalent"],
            "restricted_external_observer_relation_size": finding["restricted_external_observer_relation_size"],
            "external_observer_relation_size_recomputed": ext_rel_recomputed,
            "external_fixed_0_4": ring_pair_base,
            "internal_shortcut_0_4": ring_pair_short,
            "external_fixed_1_2": star_pair_base,
            "internal_shortcut_1_2": star_pair_short,
        },
    }

    return {
        "lane_a": semantic_lane_a,
        "lane_b": semantic_lane_b,
        "lane_d": semantic_lane_d,
        "key_values": key_values,
    }


# ---------------------------------------------------------------------------
# SVG helpers and accessible document wrapper
# ---------------------------------------------------------------------------

def _text_el(
    x: int,
    y: int,
    text: str,
    size: int = 11,
    fill: str = "#111827",
    weight: Optional[str] = None,
    anchor: Optional[str] = None,
) -> str:
    attrs = [f'x="{int(x)}"', f'y="{int(y)}"', f'font-size="{int(size)}"', f'fill="{fill}"']
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    return f'<text {" ".join(attrs)}>{_esc_text(text)}</text>'


def _wrap_lines(text: str, max_chars: int) -> List[str]:
    words = str(text).split()
    if not words:
        return [""]
    lines: List[str] = []
    current = ""
    for word in words:
        candidate = word if not current else f"{current} {word}"
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _add_wrapped(
    parts: List[str],
    y: int,
    text: str,
    x: int = 32,
    size: int = 11,
    fill: str = "#111827",
    weight: Optional[str] = None,
    max_chars: int = 135,
    leading: int = 15,
) -> int:
    for line in _wrap_lines(text, max_chars=max_chars):
        parts.append(_text_el(x, y, line, size=size, fill=fill, weight=weight))
        y += leading
    return y


def _svg_document(title: str, desc: str, metadata: Dict[str, Any], body: str, width: int, height: int) -> str:
    meta_json = canonical_json(metadata)
    meta_esc = _esc_text(meta_json)
    title_esc = _esc_text(title)
    aria_esc = html.escape(title, quote=True)
    desc_esc = _esc_text(desc)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{aria_esc}" '
            'font-family="sans-serif">'
        ),
        f"<title>{title_esc}</title>",
        f"<desc>{desc_esc}</desc>",
        f"<metadata>{meta_esc}</metadata>",
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#fafafa"/>',
        f'<text x="24" y="34" font-size="20" font-weight="bold" fill="#111827">{title_esc}</text>',
        body,
        "</svg>",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Figure 1: Lane A persistence profiles
# ---------------------------------------------------------------------------

def _render_persistence_profiles(sem: Dict[str, Any]) -> Tuple[str, str, str, Dict[str, Any], int]:
    la = sem["lane_a"]
    profiles = la["profiles"]
    recomputed = la["recomputed"]
    profile_order = la["profile_order"]

    title = "Stage-1 Lane A persistence, repair, closure and generativity profiles"
    desc = (
        "Exact finite-action Lane-A operational profiles for five controls: "
        + ", ".join(profile_order)
        + ". Displays closed_internal, recoverable_from_each_single_damage, generative, "
        "new_structure_reachable, reachable_state_count, max_repair_cost, damage-record "
        "counts, and expanded-role witness values, all recomputed/validated from data/raw.json."
    )

    embedded = {
        "figure": "persistence_profiles",
        "stage": "necessary_fabric_stage1",
        "lane": la["lane"],
        "lane_a": {
            "profile_order": profile_order,
            "profiles": {
                name: {
                    "world": profiles[name]["world"],
                    "n_sites": profiles[name]["n_sites"],
                    "initial_state": profiles[name]["initial_state"],
                    "initial_roles": profiles[name]["initial_roles"],
                    "reachable_state_count": profiles[name]["reachable_state_count"],
                    "reachable_states": profiles[name]["reachable_states"],
                    "closed_internal": profiles[name]["closed_internal"],
                    "recoverable_from_each_single_damage": profiles[name]["recoverable_from_each_single_damage"],
                    "max_repair_cost": profiles[name]["max_repair_cost"],
                    "damage_record_count": recomputed[name]["damage_record_count"],
                    "recoverable_damage_record_count": recomputed[name]["recoverable_damage_record_count"],
                    "new_structure_reachable": profiles[name]["new_structure_reachable"],
                    "generative": profiles[name]["generative"],
                    "expanded_new_roles": recomputed[name]["expanded_new_roles"],
                    "expanded_state": recomputed[name]["expanded_state"],
                    "expanded_recoverable": recomputed[name]["expanded_recoverable"],
                    "expanded_witness": profiles[name]["expanded_witness"],
                    "damage_records": profiles[name]["damage_records"],
                }
                for name in profile_order
            },
            "summary": copy.deepcopy(la["summary"]),
            "expected_summary": copy.deepcopy(la["expected_summary"]),
            "recomputed": recomputed,
            "expected_summary_matches_recomputed": la["expected_summary_matches_recomputed"],
            "negative_control_lesson": la["negative_control_lesson"],
        },
    }

    parts: List[str] = []
    y = 64
    parts.append(_text_el(24, y, f'Lane: {jval(la["lane"])}', size=12, weight="bold", fill="#1f2937"))
    y += 20
    y = _add_wrapped(
        parts, y,
        "Exact finite-action semantics: reachable states via finite event/protocol words; "
        "event count is an explicit cost, not a global clock. All values shown are "
        "recomputed/validated from data/raw.json.",
        size=10, fill="#374151", max_chars=150, leading=14,
    )
    y += 10
    parts.append(_text_el(24, y, f"Operational profiles ({len(profile_order)} Lane-A controls)", size=14, weight="bold"))
    y += 22

    max_reachable = max(int(profiles[name]["reachable_state_count"]) for name in profile_order)
    max_reachable = max(max_reachable, 1)

    for name in profile_order:
        p = profiles[name]
        rec = recomputed[name]
        flags_line = (
            f'closed_internal={jval(p["closed_internal"])}  '
            f'recoverable_from_each_single_damage={jval(p["recoverable_from_each_single_damage"])}  '
            f'generative={jval(p["generative"])}  '
            f'new_structure_reachable={jval(p["new_structure_reachable"])}'
        )
        stats_line = (
            f'n_sites={jval(p["n_sites"])}  initial_state={jval(p["initial_state"])}  '
            f'initial_roles={jval(p["initial_roles"])}  '
            f'reachable_state_count={jval(p["reachable_state_count"])}  '
            f'max_repair_cost={jval(p["max_repair_cost"])}  '
            f'damage_records={jval(rec["damage_record_count"])}'
            f' (recoverable={jval(rec["recoverable_damage_record_count"])})'
        )
        if p["expanded_witness"] is not None:
            ew = p["expanded_witness"]
            expanded_line = (
                f'expanded_witness: path={jval(ew["path"])} initial_roles={jval(ew["initial_roles"])} '
                f'expanded_roles={jval(ew["expanded_roles"])} new_roles={jval(ew["new_roles"])} '
                f'expanded_state={jval(ew["expanded_state"])} '
                f'expanded_recoverable={jval(ew["expanded_recoverable"])}'
            )
        else:
            expanded_line = "expanded_witness=null"

        header_lines = _wrap_lines(f'{name}: {p["world"]}', max_chars=120)
        flag_lines = _wrap_lines(flags_line, max_chars=135)
        stat_lines = _wrap_lines(stats_line, max_chars=135)
        expanded_lines = _wrap_lines(expanded_line, max_chars=135)
        card_height = 16 + 16 * len(header_lines) + 14 * len(flag_lines) + 14 * len(stat_lines) + 14 * len(expanded_lines) + 8

        y0 = y
        parts.append(
            f'<rect x="20" y="{y0}" width="910" height="{card_height}" rx="8" '
            'fill="#ffffff" stroke="#cbd5e1"/>'
        )
        cy = y0 + 18
        for line in header_lines:
            parts.append(_text_el(34, cy, line, size=12, weight="bold", fill="#111827"))
            cy += 16
        for line in flag_lines:
            parts.append(_text_el(34, cy, line, size=11, fill="#1f2937"))
            cy += 14
        for line in stat_lines:
            parts.append(_text_el(34, cy, line, size=10, fill="#1f2937"))
            cy += 14
        for line in expanded_lines:
            parts.append(_text_el(34, cy, line, size=10, fill="#475569"))
            cy += 14

        # Small state-count indicator (numbers are also printed in text).
        count = int(p["reachable_state_count"])
        for j in range(max_reachable):
            fill = "#16a34a" if j < count else "#e5e7eb"
            x = 846 + j * 20
            parts.append(
                f'<rect x="{x}" y="{y0 + 12}" width="14" height="14" rx="2" '
                f'fill="{fill}" stroke="#94a3b8"/>'
            )
        parts.append(_text_el(846, y0 + 40, f'states={jval(count)}', size=9, fill="#475569"))
        y = y0 + card_height + 10

    y += 4
    parts.append(_text_el(24, y, "Negative-control lesson", size=13, weight="bold"))
    y += 18
    y = _add_wrapped(
        parts, y, la["negative_control_lesson"],
        x=32, size=11, fill="#374151", max_chars=140, leading=15,
    )
    y += 6
    parts.append(
        _text_el(
            32, y,
            f'expected_summary_matches_recomputed={jval(la["expected_summary_matches_recomputed"])}',
            size=10, fill="#475569",
        )
    )
    y += 24
    height = y
    body = "\n".join(parts)
    return title, desc, body, embedded, height


# ---------------------------------------------------------------------------
# Figure 2: Lane D geometry response
# ---------------------------------------------------------------------------

_DIST_FILLS = {
    0: "#f1f5f9",
    1: "#dbeafe",
    2: "#bfdbfe",
    3: "#93c5fd",
    4: "#60a5fa",
    5: "#3b82f6",
    6: "#2563eb",
    7: "#1e3a8a",
}


def _matrix_elements(
    parts: List[str],
    mx: int,
    my: int,
    matrix: Sequence[Sequence[Optional[int]]],
    cell: int = 25,
) -> None:
    n = len(matrix)
    # Column (target) labels.
    for j in range(n):
        cx = mx + j * cell + cell // 2
        parts.append(_text_el(cx, my - 6, str(j), size=9, fill="#475569", anchor="middle"))
    # Row (source) labels.
    for i in range(n):
        cy = my + i * cell + 17
        parts.append(_text_el(mx - 12, cy, str(i), size=9, fill="#475569", anchor="end"))
    # Cells.
    for i in range(n):
        for j in range(n):
            value = matrix[i][j]
            x = mx + j * cell
            y = my + i * cell
            if value is None:
                fill = "#fee2e2"
                label = "null"
                text_fill = "#991b1b"
            else:
                iv = int(value)
                fill = _DIST_FILLS.get(iv, "#e5e7eb")
                label = str(iv)
                text_fill = "#ffffff" if iv >= 5 else "#111827"
            parts.append(
                f'<rect x="{x}" y="{y}" width="{cell - 1}" height="{cell - 1}" '
                f'fill="{fill}" stroke="#ffffff"/>'
            )
            parts.append(
                _text_el(x + (cell - 1) // 2, y + 17, label, size=10, fill=text_fill, anchor="middle")
            )


def _render_geometry_response(sem: Dict[str, Any]) -> Tuple[str, str, str, Dict[str, Any], int]:
    ld = sem["lane_d"]
    ring = ld["geometric_ring"]
    star = ld["low_diameter_star"]
    finding = ld["geometry_response_finding"]
    layer = ld["layer_distinction"]

    title = "Stage-1 Lane D ring/star operational distances and persistent-shortcut deltas"
    desc = (
        f"Exact {ring['n']}-signal-site (+1 flag site) operational-distance matrices and source profiles for the geometric "
        "directed ring and low-diameter star fabrics before and after installing a persistent "
        "internal shortcut, including all-pairs sums, source sums, pair deltas, and the fixed "
        "external observer versus internal organization-relative geometry comparison."
    )

    embedded = {
        "figure": "geometry_response",
        "stage": "necessary_fabric_stage1",
        "lane": ld["lane"],
        "worlds": copy.deepcopy(ld["worlds"]),
        "geometric_ring": copy.deepcopy(ring),
        "low_diameter_star": copy.deepcopy(star),
        "geometry_response_finding": copy.deepcopy(finding),
        "layer_distinction": copy.deepcopy(layer),
        "adaptive_network": copy.deepcopy(ld["adaptive_network"]),
        "scope_note": ld["scope_note"],
        "recomputed": copy.deepcopy(ld["recomputed"]),
    }

    parts: List[str] = []
    y = 64
    parts.append(_text_el(24, y, f'Lane: {jval(ld["lane"])}', size=12, weight="bold", fill="#1f2937"))
    y += 19
    y = _add_wrapped(
        parts, y,
        "Rows = source site; columns = target site; each cell is the exact minimum "
        "local-event propagation cost. Values are recomputed/validated from data/raw.json. "
        "This is a finite operational-distance response experiment, not physical curvature, "
        "Lorentzian dimension, or a claim that low diameter is spatial geometry.",
        x=24, size=10, fill="#374151", max_chars=150, leading=14,
    )
    y += 8

    cell = 25
    matrix_span = 8 * cell
    mx_left = 185
    mx_right = 565

    def draw_fabric(heading: str, matrix_base: Sequence[Sequence[Optional[int]]],
                    matrix_short: Sequence[Sequence[Optional[int]]], summary_lines: List[str]) -> None:
        nonlocal y, parts
        parts.append(_text_el(24, y, heading, size=13, weight="bold"))
        y += 18
        parts.append(_text_el(mx_left, y, "base_matrix (flag=0)", size=10, weight="bold", fill="#334155"))
        parts.append(_text_el(mx_right, y, "shortcut_matrix (flag=1)", size=10, weight="bold", fill="#334155"))
        my = y + 20
        _matrix_elements(parts, mx_left, my, matrix_base, cell)
        _matrix_elements(parts, mx_right, my, matrix_short, cell)
        y = my + matrix_span + 20
        for line in summary_lines:
            y = _add_wrapped(parts, y, line, x=32, size=10, fill="#1f2937", max_chars=150, leading=14)
        y += 12

    draw_fabric(
        f"Geometric directed ring (n={ring['n']}): base and shortcut matrices",
        ring["base_matrix"], ring["shortcut_matrix"],
        [
            f'source0_base={jval(ring["source0_base"])}  source_sum_base={jval(ring["source_sum_base"])}  '
            f'diameter_base={jval(ring["diameter_base"])}',
            f'source0_shortcut={jval(ring["source0_shortcut"])}  '
            f'source_sum_shortcut={jval(ring["source_sum_shortcut"])}  '
            f'diameter_shortcut={jval(ring["diameter_shortcut"])}',
            f'source_sum_delta={jval(ring["source_sum_delta"])}  '
            f'pair_0_4_base={jval(ring["pair_0_4_base"])}  '
            f'pair_0_4_shortcut={jval(ring["pair_0_4_shortcut"])}  '
            f'pair_0_4_delta={jval(ring["pair_0_4_delta"])}',
            f'all_pairs_sum_base={jval(ring["all_pairs_sum_base"])}  '
            f'all_pairs_sum_shortcut={jval(ring["all_pairs_sum_shortcut"])}  '
            f'all_pairs_sum_delta={jval(ring["all_pairs_sum_delta"])}',
            f'persistent_install_preserves_signals={jval(ring["persistent_install_preserves_signals"])}  '
            f'remove_restores_base_source0={jval(ring["remove_restores_base_source0"])}',
        ],
    )

    draw_fabric(
        f"Low-diameter star (n={star['n']}): base and shortcut matrices",
        star["base_matrix"], star["shortcut_matrix"],
        [
            f'hub_source_base={jval(star["hub_source_base"])}  '
            f'hub_source_sum_base={jval(star["hub_source_sum_base"])}',
            f'hub_source_shortcut={jval(star["hub_source_shortcut"])}  '
            f'hub_source_sum_shortcut={jval(star["hub_source_sum_shortcut"])}  '
            f'hub_source_sum_delta={jval(star["hub_source_sum_delta"])}',
            f'leaf1_source_base={jval(star["leaf1_source_base"])}  '
            f'leaf1_source_sum_base={jval(star["leaf1_source_sum_base"])}',
            f'leaf1_source_shortcut={jval(star["leaf1_source_shortcut"])}  '
            f'leaf1_source_sum_shortcut={jval(star["leaf1_source_sum_shortcut"])}  '
            f'leaf1_source_sum_delta={jval(star["leaf1_source_sum_delta"])}',
            f'pair_leaf1_leaf2_base={jval(star["pair_leaf1_leaf2_base"])}  '
            f'pair_leaf1_leaf2_shortcut={jval(star["pair_leaf1_leaf2_shortcut"])}  '
            f'pair_leaf1_leaf2_delta={jval(star["pair_leaf1_leaf2_delta"])}',
            f'all_pairs_sum_base={jval(star["all_pairs_sum_base"])}  '
            f'all_pairs_sum_shortcut={jval(star["all_pairs_sum_shortcut"])}  '
            f'all_pairs_sum_delta={jval(star["all_pairs_sum_delta"])}  '
            f'diameter_base={jval(star["diameter_base"])}  '
            f'diameter_shortcut={jval(star["diameter_shortcut"])}',
        ],
    )

    parts.append(_text_el(24, y, "Layer distinction: fixed external observer vs internal organization-relative geometry", size=13, weight="bold"))
    y += 18
    layer_lines = [
        f'external_observer_bisimulation_equivalent={jval(finding["restricted_external_observer_bisimulation_equivalent"])}  '
        f'external_observer_relation_size={jval(finding["restricted_external_observer_relation_size"])}',
        f'ring 0->4: external_fixed_0_4={jval(finding["external_fixed_0_4"])}  '
        f'internal_shortcut_0_4={jval(finding["internal_shortcut_0_4"])}',
        f'star 1->2: external_fixed_1_2={jval(finding["external_fixed_1_2"])}  '
        f'internal_shortcut_1_2={jval(finding["internal_shortcut_1_2"])}',
        f'ring_source_sum_delta={jval(finding["ring_source_sum_delta"])}  '
        f'ring_all_pairs_sum_delta={jval(finding["ring_all_pairs_sum_delta"])}  '
        f'star_hub_source_sum_delta={jval(finding["star_hub_source_sum_delta"])}  '
        f'star_leaf_source_sum_delta={jval(finding["star_leaf_source_sum_delta"])}',
        f'same_supplied_graph_two_internal_values: '
        f'ring_flag0={jval(layer["same_supplied_graph_two_internal_values"]["ring_flag0"])}  '
        f'ring_flag1={jval(layer["same_supplied_graph_two_internal_values"]["ring_flag1"])}',
    ]
    for line in layer_lines:
        y = _add_wrapped(parts, y, line, x=32, size=10, fill="#1f2937", max_chars=150, leading=14)
    y += 4
    y = _add_wrapped(parts, y, "Layer lesson: " + layer["lesson"], x=32, size=10, fill="#374151", max_chars=140, leading=14)
    y += 2
    y = _add_wrapped(parts, y, "Scope: " + ld["scope_note"], x=32, size=10, fill="#475569", max_chars=140, leading=14)
    y += 14
    height = y
    body = "\n".join(parts)
    return title, desc, body, embedded, height


# ---------------------------------------------------------------------------
# Figure 3: Lane B observer access + Lane D external observer
# ---------------------------------------------------------------------------

def _render_observer_access(sem: Dict[str, Any]) -> Tuple[str, str, str, Dict[str, Any], int]:
    lb = sem["lane_b"]
    ld = sem["lane_d"]
    obs = lb["observer_equivalence_pair"]
    bisim = obs["bisimulation"]
    hidden = obs["hidden_state_after_pulse"]
    recomputed_b = lb["recomputed"]
    finding = ld["geometry_response_finding"]
    layer = ld["layer_distinction"]
    ring = ld["geometric_ring"]

    title = "Stage-1 Lane B observer equivalence and Lane D external observer access"
    desc = (
        f"Exact observer-interface certificates: Lane B direct versus hidden-relay realization "
        f"(bisimulation relation size {bisim['relation_size']}, realization costs "
        f"{bisim['pulse_cost_direct']} versus {bisim['pulse_cost_relay']}, "
        f"hidden site differs after pulse) and Lane D fixed external ring observer "
        f"(bisimulation relation size {finding['restricted_external_observer_relation_size']}) versus "
        f"internal organization-relative 0->4 distance {finding['external_fixed_0_4']} versus "
        f"{finding['internal_shortcut_0_4']}."
    )

    embedded = {
        "figure": "observer_access",
        "stage": "necessary_fabric_stage1",
        "lane_b": {
            "lane": lb["lane"],
            "theorem_id": lb["theorem_id"],
            "theorem_statement": lb["theorem_statement"],
            "proof_lean_theorem": lb["proof_lean_theorem"],
            "proof_lean_exact_state_theorem": lb["proof_lean_exact_state_theorem"],
            "cost_model": lb["cost_model"],
            "positive_witness": copy.deepcopy(lb["positive_witness"]),
            "boundary_counterexample": copy.deepcopy(lb["boundary_counterexample"]),
            "finite_enumeration": copy.deepcopy(lb["finite_enumeration"]),
            "observer_equivalence_pair": copy.deepcopy(obs),
            "resource_lower_bound_study": copy.deepcopy(lb["resource_lower_bound_study"]),
            "recomputed": copy.deepcopy(recomputed_b),
        },
        "lane_d_external_observer": {
            "restricted_external_observer_bisimulation_equivalent": finding["restricted_external_observer_bisimulation_equivalent"],
            "restricted_external_observer_relation_size": finding["restricted_external_observer_relation_size"],
            "external_observer_relation_size_recomputed": ld["recomputed"]["restricted_external_observer_relation_size"],
            "external_fixed_0_4": finding["external_fixed_0_4"],
            "internal_shortcut_0_4": finding["internal_shortcut_0_4"],
            "external_fixed_1_2": finding["external_fixed_1_2"],
            "internal_shortcut_1_2": finding["internal_shortcut_1_2"],
            "ring_flag0": copy.deepcopy(layer["same_supplied_graph_two_internal_values"]["ring_flag0"]),
            "ring_flag1": copy.deepcopy(layer["same_supplied_graph_two_internal_values"]["ring_flag1"]),
            "layer_lesson": layer["lesson"],
            "scope_note": ld["scope_note"],
        },
    }

    parts: List[str] = []
    y = 64
    parts.append(_text_el(24, y, "Observer equivalence, realization cost and access (Lane B + Lane D)", size=14, weight="bold"))
    y += 18
    y = _add_wrapped(
        parts, y,
        "Lane B compares direct vs hidden-relay realizations under read sites "
        f"{jval(obs['read_sites'])} and actions {jval(obs['actions'])}; Lane D compares a fixed external ring observer "
        "with internal organization-relative geometry. Values are recomputed/validated "
        "from data/raw.json.",
        x=24, size=10, fill="#374151", max_chars=150, leading=14,
    )
    y += 10

    # Lane B observer pair boxes.
    parts.append(_text_el(24, y, "Lane B observer equivalence pair: same observable behavior, different realization cost", size=13, weight="bold"))
    y += 18
    box_y = y
    box_w = 440
    box_h = 104
    direct_x = 24
    relay_x = 486
    parts.append(f'<rect x="{direct_x}" y="{box_y}" width="{box_w}" height="{box_h}" rx="8" fill="#eff6ff" stroke="#93c5fd"/>')
    parts.append(f'<rect x="{relay_x}" y="{box_y}" width="{box_w}" height="{box_h}" rx="8" fill="#fef3c7" stroke="#fcd34d"/>')

    parts.append(_text_el(direct_x + 12, box_y + 20, "Direct realization", size=12, weight="bold", fill="#1e3a8a"))
    parts.append(_text_el(relay_x + 12, box_y + 20, "Relay realization (hidden site h)", size=12, weight="bold", fill="#78350f"))

    # Wrapped descriptions inside each box (max ~62 chars at 10px).
    dy = box_y + 38
    for line in _wrap_lines(obs["direct_world"], max_chars=66):
        parts.append(_text_el(direct_x + 12, dy, line, size=10, fill="#1f2937"))
        dy += 14
    dy = max(dy, box_y + 54)
    parts.append(_text_el(direct_x + 12, dy, f'pulse_cost_direct={jval(bisim["pulse_cost_direct"])} (pulse = {jval(recomputed_b["direct_pulse_cost_recomputed"])} local events)', size=10, fill="#1f2937"))
    dy += 14
    parts.append(_text_el(direct_x + 12, dy, f'hidden h after pulse: direct_h={jval(hidden["direct_h"])}', size=10, fill="#1f2937"))

    ry = box_y + 38
    for line in _wrap_lines(obs["relay_world"], max_chars=66):
        parts.append(_text_el(relay_x + 12, ry, line, size=10, fill="#1f2937"))
        ry += 14
    ry = max(ry, box_y + 54)
    parts.append(_text_el(relay_x + 12, ry, f'pulse_cost_relay={jval(bisim["pulse_cost_relay"])} (pulse = {jval(recomputed_b["relay_pulse_cost_recomputed"])} local events)', size=10, fill="#1f2937"))
    ry += 14
    parts.append(_text_el(relay_x + 12, ry, f'hidden h after pulse: relay_h={jval(hidden["relay_h"])}', size=10, fill="#1f2937"))
    y = box_y + box_h + 16

    observer_lines = [
        f'bisimulation: equivalent={jval(bisim["equivalent"])}  '
        f'relation_size={jval(bisim["relation_size"])}  '
        f'pulse_cost_direct={jval(bisim["pulse_cost_direct"])}  '
        f'pulse_cost_relay={jval(bisim["pulse_cost_relay"])}',
        f'read_sites={jval(obs["read_sites"])}  actions={jval(obs["actions"])}  '
        f'relation_size_recomputed={jval(recomputed_b["observer_relation_size_recomputed"])}',
        f'hidden_state_after_pulse: direct_h={jval(hidden["direct_h"])}  relay_h={jval(hidden["relay_h"])}  '
        f'reading_h_distinguishes={jval(obs["reading_h_distinguishes"])}',
        f'causal_path_difference={jval(obs["causal_path_difference"])}',
    ]
    for line in observer_lines:
        y = _add_wrapped(parts, y, line, x=32, size=10, fill="#1f2937", max_chars=150, leading=14)
    y += 4
    y = _add_wrapped(parts, y, "Observer lesson: " + obs["lesson"], x=32, size=10, fill="#374151", max_chars=140, leading=14)
    y += 10

    # Lane B retention theorem / boundary context.
    parts.append(_text_el(24, y, f'Lane B conditional retention theorem ({lb["theorem_id"]}) and collapse boundary', size=13, weight="bold"))
    y += 18
    pw = lb["positive_witness"]
    bc = lb["boundary_counterexample"]
    fe = lb["finite_enumeration"]
    retention_lines = [
        f'theorem_id={jval(lb["theorem_id"])}  cost_model={jval(lb["cost_model"])}',
        f'finite_enumeration: checked={jval(fe["checked"])}  '
        f'universal_restore_pairs={jval(fe["universal_restore_pairs"])}  '
        f'universal_restore_with_collapsed_damage={jval(fe["universal_restore_with_collapsed_damage"])}  '
        f'implication_holds={jval(fe["implication_holds"])}',
        f'positive_witness: states={jval(pw["states"])}  damage_event={jval(pw["damage_event"])}  '
        f'damaged_states={jval(pw["damaged_states"])}  '
        f'distinct_damaged_states={jval(pw["distinct_damaged_states"])}',
        f'positive_witness repair: common_repair_word={jval(pw["common_repair_word"])}  '
        f'repaired_states={jval(pw["repaired_states"])}',
        f'boundary_counterexample: states={jval(bc["states"])}  damage_event={jval(bc["damage_event"])}  '
        f'damaged_states={jval(bc["damaged_states"])}  collapsed={jval(bc["collapsed"])}  '
        f'universal_repair_word_up_to_length_3={jval(bc["universal_repair_word_up_to_length_3"])}',
    ]
    for line in retention_lines:
        y = _add_wrapped(parts, y, line, x=32, size=10, fill="#1f2937", max_chars=150, leading=14)
    y += 2
    y = _add_wrapped(parts, y, "Theorem statement: " + lb["theorem_statement"], x=32, size=10, fill="#374151", max_chars=140, leading=14)
    y = _add_wrapped(parts, y, "Boundary lesson: " + bc["lesson"], x=32, size=10, fill="#374151", max_chars=140, leading=14)
    y += 10

    # Lane D external observer vs internal geometry.
    parts.append(_text_el(24, y, "Lane D fixed external observer access vs internal organization-relative geometry", size=13, weight="bold"))
    y += 18
    ext_lines = [
        f'external_observer_bisimulation_equivalent={jval(finding["restricted_external_observer_bisimulation_equivalent"])}  '
        f'external_observer_relation_size={jval(finding["restricted_external_observer_relation_size"])}  '
        f'external_observer_relation_size_recomputed='
        f'{jval(ld["recomputed"]["restricted_external_observer_relation_size"])}',
        f'ring 0->4: external_fixed_0_4={jval(finding["external_fixed_0_4"])}  '
        f'internal_shortcut_0_4={jval(finding["internal_shortcut_0_4"])}  '
        f'delta={jval(finding["external_fixed_0_4"] - finding["internal_shortcut_0_4"])}',
        f'star 1->2: external_fixed_1_2={jval(finding["external_fixed_1_2"])}  '
        f'internal_shortcut_1_2={jval(finding["internal_shortcut_1_2"])}  '
        f'delta={jval(finding["external_fixed_1_2"] - finding["internal_shortcut_1_2"])}',
        f'ring_flag0={jval(layer["same_supplied_graph_two_internal_values"]["ring_flag0"])}  '
        f'ring_flag1={jval(layer["same_supplied_graph_two_internal_values"]["ring_flag1"])}',
        f'relation sizes: Lane B observer relation_size={jval(bisim["relation_size"])} / '
        f'Lane D external observer relation_size={jval(finding["restricted_external_observer_relation_size"])}',
    ]
    for line in ext_lines:
        y = _add_wrapped(parts, y, line, x=32, size=10, fill="#1f2937", max_chars=150, leading=14)
    y += 2
    y = _add_wrapped(parts, y, "Layer lesson: " + layer["lesson"], x=32, size=10, fill="#374151", max_chars=140, leading=14)
    y = _add_wrapped(parts, y, "Scope: " + ld["scope_note"], x=32, size=10, fill="#475569", max_chars=140, leading=14)
    y += 14
    height = y
    body = "\n".join(parts)
    return title, desc, body, embedded, height


# ---------------------------------------------------------------------------
# Assembly, hashing, writing, checking
# ---------------------------------------------------------------------------

def _resolve_raw(raw: Optional[Union[Mapping[str, Any], str, Path]]) -> Tuple[Dict[str, Any], str, str]:
    """Return (raw_object, raw_sha256, source_path_label)."""
    if isinstance(raw, Mapping):
        raw_obj = copy.deepcopy(dict(raw))
        # If the supplied object is exactly the on-disk raw.json content, use the
        # canonical file provenance and checksum so programmatic generation from
        # a parsed dict is byte-identical to regeneration from disk.
        if DEFAULT_RAW.is_file():
            try:
                disk_obj = json.loads(DEFAULT_RAW.read_bytes().decode("utf-8"))
            except (OSError, ValueError):
                disk_obj = None
            if disk_obj == raw_obj:
                data = DEFAULT_RAW.read_bytes()
                try:
                    label = DEFAULT_RAW.resolve().relative_to(ROOT.resolve()).as_posix()
                except ValueError:
                    label = str(DEFAULT_RAW.resolve())
                return raw_obj, sha256_bytes(data), label
        raw_sha = sha256_text(canonical_json(raw_obj))
        return raw_obj, raw_sha, "<in-memory>"
    if raw is None:
        path = DEFAULT_RAW
    else:
        path = Path(raw)
        if not path.is_absolute() and not path.exists():
            candidate = ROOT / path
            if candidate.exists():
                path = candidate
    path = path.resolve()
    if not path.is_file():
        raise FileNotFoundError(f"raw.json not found: {path}")
    data = path.read_bytes()
    raw_obj = json.loads(data.decode("utf-8"))
    try:
        label = path.relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        label = str(path)
    return raw_obj, sha256_bytes(data), label


def _resolve_out_dir(out_dir: Optional[Union[str, Path]]) -> Path:
    if out_dir is None:
        return DEFAULT_OUT
    return Path(out_dir)


def _build_outputs(
    raw: Mapping[str, Any],
    raw_sha256: str,
    raw_path_label: str,
) -> Tuple[Dict[str, str], Dict[str, Any], str]:
    semantics = recompute_semantics(raw)
    fig1 = _render_persistence_profiles(semantics)
    fig2 = _render_geometry_response(semantics)
    fig3 = _render_observer_access(semantics)

    rendered = {
        "persistence_profiles.svg": fig1,
        "geometry_response.svg": fig2,
        "observer_access.svg": fig3,
    }

    svg_texts: Dict[str, str] = {}
    figures_meta: Dict[str, Dict[str, Any]] = {}
    for name in FIGURE_ORDER:
        title, desc, body, embedded, height = rendered[name]
        svg_text = _svg_document(title, desc, embedded, body, width=950, height=height)
        svg_texts[name] = svg_text
        svg_bytes = svg_text.encode("utf-8")
        embedded_canonical = canonical_json(embedded)
        figures_meta[name] = {
            "path": f"notes/necessary_fabric/stage1/visualizations/{name}",
            "title": title,
            "desc": desc,
            "aria_label": title,
            "viewBox": [950, height],
            "bytes": len(svg_bytes),
            "sha256": sha256_bytes(svg_bytes),
            "embedded_metadata": embedded,
            "embedded_metadata_sha256": sha256_bytes(embedded_canonical.encode("utf-8")),
        }

    semantics_sha = sha256_text(canonical_json(semantics))
    checksums: Dict[str, str] = {
        "raw.json": raw_sha256,
        "semantics": semantics_sha,
    }
    for name in FIGURE_ORDER:
        checksums[name] = figures_meta[name]["sha256"]
        checksums[f"embedded_metadata/{name}"] = figures_meta[name]["embedded_metadata_sha256"]

    metadata_doc: Dict[str, Any] = {
        "schema": METADATA_SCHEMA,
        "stage": "necessary_fabric_stage1",
        "visualizer": "experiments/necessary_fabric/stage1/visualize.py",
        "source": {
            "path": raw_path_label,
            "sha256": raw_sha256,
            "schema": raw.get("schema"),
        },
        "figure_order": list(FIGURE_ORDER),
        "svg_count": len(FIGURE_ORDER),
        "figures": figures_meta,
        "semantic_values": semantics,
        "semantic_values_sha256": semantics_sha,
        "key_values": semantics["key_values"],
        "checksums": checksums,
        "svg_accessibility_required": [
            "XML <title>",
            "XML <desc>",
            'role="img"',
            "aria-label",
        ],
    }
    metadata_text = json.dumps(metadata_doc, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    return svg_texts, metadata_doc, metadata_text


def compute_outputs(raw: Optional[Union[Mapping[str, Any], str, Path]] = None) -> Dict[str, Any]:
    """Compute metadata and SVG text without writing any files."""
    raw_obj, raw_sha, raw_label = _resolve_raw(raw)
    svg_texts, metadata_doc, metadata_text = _build_outputs(raw_obj, raw_sha, raw_label)
    return {
        "metadata": metadata_doc,
        "metadata_text": metadata_text,
        "svg_texts": svg_texts,
    }


def generate(
    raw: Optional[Union[Mapping[str, Any], str, Path]] = None,
    out_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Regenerate all SVGs and metadata.json deterministically; return metadata."""
    raw_obj, raw_sha, raw_label = _resolve_raw(raw)
    svg_texts, metadata_doc, metadata_text = _build_outputs(raw_obj, raw_sha, raw_label)
    out = _resolve_out_dir(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name in FIGURE_ORDER:
        (out / name).write_bytes(svg_texts[name].encode("utf-8"))
    (out / METADATA_FILENAME).write_bytes(metadata_text.encode("utf-8"))
    return metadata_doc


def _validate_svg_text(name: str, text: str, expected_embedded: Mapping[str, Any]) -> List[str]:
    errors: List[str] = []
    try:
        root = ET.fromstring(text.encode("utf-8"))
    except ET.ParseError as exc:
        return [f"svg_xml_error:{name}:{exc}"]
    # Local names work with or without an XML namespace prefix.
    tag = root.tag.rsplit("}", 1)[-1]
    if tag != "svg":
        errors.append(f"svg_root:{name}:{tag}")
    if root.attrib.get("role") != "img":
        errors.append(f"svg_role_img:{name}")
    if not root.attrib.get("aria-label", "").strip():
        errors.append(f"svg_aria_label:{name}")
    titles = [el for el in root if el.tag.rsplit("}", 1)[-1] == "title"]
    descs = [el for el in root if el.tag.rsplit("}", 1)[-1] == "desc"]
    metas = [el for el in root if el.tag.rsplit("}", 1)[-1] == "metadata"]
    if not titles or not "".join(titles[0].itertext()).strip():
        errors.append(f"svg_title:{name}")
    if not descs or not "".join(descs[0].itertext()).strip():
        errors.append(f"svg_desc:{name}")
    if not metas or not "".join(metas[0].itertext()).strip():
        errors.append(f"svg_metadata:{name}")
    else:
        try:
            parsed = json.loads("".join(metas[0].itertext()))
        except json.JSONDecodeError as exc:
            errors.append(f"svg_metadata_json:{name}:{exc}")
        else:
            if parsed != expected_embedded:
                errors.append(f"svg_embedded_metadata_mismatch:{name}")
    # Content must be nonempty beyond the frame/title/metadata.
    if not any(el.tag.rsplit("}", 1)[-1] in ("rect", "text") for el in root.iter()):
        errors.append(f"svg_empty:{name}")
    return errors


def check(
    raw: Optional[Union[Mapping[str, Any], str, Path]] = None,
    out_dir: Optional[Union[str, Path]] = None,
) -> Dict[str, Any]:
    """Verify generated SVG/metadata files against fresh deterministic recomputation."""
    out = _resolve_out_dir(out_dir)
    errors: List[str] = []
    try:
        raw_obj, raw_sha, raw_label = _resolve_raw(raw)
        expected_svgs, expected_meta, expected_meta_text = _build_outputs(raw_obj, raw_sha, raw_label)
    except Exception as exc:  # report recomputation/input failures without traceback
        return {
            "ok": False,
            "errors": [f"input_error:{type(exc).__name__}:{exc}"],
            "checked_svg_count": len(FIGURE_ORDER),
            "out_dir": str(out),
            "raw_path": None,
            "raw_sha256": None,
            "semantics_sha256": None,
            "svg_sha256": {},
            "metadata_sha256": None,
        }

    present_svgs = sorted(p.name for p in out.glob("*.svg")) if out.is_dir() else []
    if present_svgs != sorted(FIGURE_ORDER):
        errors.append(f"svg_set_mismatch:expected={list(FIGURE_ORDER)}:actual={present_svgs}")

    for name in FIGURE_ORDER:
        path = out / name
        expected_text = expected_svgs[name]
        if not path.exists():
            errors.append(f"missing_file:{name}")
            continue
        actual_bytes = path.read_bytes()
        actual_text = actual_bytes.decode("utf-8", errors="replace")
        expected_bytes = expected_text.encode("utf-8")
        if actual_bytes != expected_bytes:
            errors.append(f"content_mismatch:{name}")
        errors.extend(_validate_svg_text(name, actual_text, expected_meta["figures"][name]["embedded_metadata"]))
        if sha256_bytes(actual_bytes) != expected_meta["figures"][name]["sha256"]:
            errors.append(f"svg_sha_mismatch:{name}")

    meta_path = out / METADATA_FILENAME
    if not meta_path.exists():
        errors.append(f"missing_file:{METADATA_FILENAME}")
    else:
        actual_meta_bytes = meta_path.read_bytes()
        if actual_meta_bytes != expected_meta_text.encode("utf-8"):
            errors.append(f"content_mismatch:{METADATA_FILENAME}")
        try:
            actual_meta = json.loads(actual_meta_bytes.decode("utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"metadata_json_error:{exc}")
        else:
            if actual_meta != expected_meta:
                errors.append("metadata_semantics_mismatch")
            raw_checksum = actual_meta.get("source", {}).get("sha256")
            if raw_checksum != raw_sha:
                errors.append("metadata_raw_checksum_mismatch")
            checksums = actual_meta.get("checksums", {})
            if checksums.get("raw.json") != raw_sha:
                errors.append("checksums_raw_mismatch")
            for name in FIGURE_ORDER:
                p = out / name
                if p.exists():
                    actual_sha = sha256_bytes(p.read_bytes())
                    if checksums.get(name) != actual_sha:
                        errors.append(f"checksums_svg_mismatch:{name}")
                    fig = actual_meta.get("figures", {}).get(name, {})
                    if fig.get("sha256") != actual_sha:
                        errors.append(f"figures_sha_mismatch:{name}")
            if checksums.get("semantics") != actual_meta.get("semantic_values_sha256"):
                errors.append("checksums_semantics_mismatch")

    return {
        "ok": not errors,
        "errors": errors,
        "checked_svg_count": len(FIGURE_ORDER),
        "out_dir": str(out),
        "raw_path": raw_label,
        "raw_sha256": raw_sha,
        "semantics_sha256": expected_meta["semantic_values_sha256"],
        "svg_sha256": {name: expected_meta["figures"][name]["sha256"] for name in FIGURE_ORDER},
        "metadata_sha256": sha256_text(expected_meta_text),
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--raw", default=None, help="Path to raw.json (default: data/raw.json)")
    parser.add_argument("--out-dir", default=None, help="Output directory (default: notes/necessary_fabric/stage1/visualizations)")
    parser.add_argument("--check", action="store_true", help="Verify existing files against fresh recomputation without writing")
    parser.add_argument("--json", action="store_true", help="Print full metadata JSON after generation")
    args = parser.parse_args(argv)

    if args.check:
        report = check(args.raw, args.out_dir)
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0 if report["ok"] else 1

    metadata = generate(args.raw, args.out_dir)
    if args.json:
        print(json.dumps(metadata, indent=2, sort_keys=True))
    else:
        out = _resolve_out_dir(args.out_dir)
        print(json.dumps({
            "ok": True,
            "out_dir": str(out),
            "svg_count": metadata["svg_count"],
            "raw_sha256": metadata["source"]["sha256"],
            "semantics_sha256": metadata["semantic_values_sha256"],
            "figures": {
                name: {
                    "bytes": metadata["figures"][name]["bytes"],
                    "sha256": metadata["figures"][name]["sha256"],
                }
                for name in FIGURE_ORDER
            },
        }, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
