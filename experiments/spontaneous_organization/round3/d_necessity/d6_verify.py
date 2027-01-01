#!/usr/bin/env python3
"""Validator and tamper-probe suite for Round 3 D6 exact results.

Run: python3 d6_verify.py
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import sys
from typing import List

from d6_families import formula_md, formula_sed
from d6_study import DATA, build_results, canonical_bytes

EXPECTED_SHA256 = "8f29e0b69746753c650487f2dce0fcf3d63a1b08ca64a217c0ed6c379c6deb17"


class ValidationError(AssertionError):
    pass


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise ValidationError(msg)


def validate(r: dict) -> None:
    check(r.get("meta", {}).get("round") == 3, "meta.round must be 3")
    check(r["meta"]["program"] == "D", "meta.program must be D")

    # ---- MGR exhaustive rows ------------------------------------------------
    mgr = r["mgr_exhaustive"]
    check([row["n"] for row in mgr] == [2, 3, 4], "MGR n list")
    for row in mgr:
        n = row["n"]
        total = (1 << (n - 1)) ** n
        guarded = ((1 << (n - 1)) - 1) ** n
        check(row["total_worlds"] == total, f"MGR n={n} total")
        check(row["guarded_worlds"] == guarded, f"MGR n={n} guarded count")
        check(row["unguarded_worlds"] == total - guarded, f"MGR n={n} unguarded")
        check(
            row["total_nonempty_subset_checks"] == total * (2 ** n - 1),
            f"MGR n={n} subset checks",
        )
        for field in (
            "rc_equals_predecessor_closed_mismatches",
            "minimal_cores_equal_source_sccs_mismatches",
            "full_md_equals_guard_condensation_height_mismatches",
            "md_all_rc_subsets_mismatches",
            "guarded_singleton_rc_violations",
            "guarded_worlds_with_no_rc",
        ):
            check(row[field] == 0, f"MGR n={n} {field} != 0")
        check(row["guarded_max_md"] == n - 2, f"MGR n={n} max md")
        check(row["guarded_md_max_bound_n_minus_2"] == n - 2, f"MGR n={n} bound")
        check("1" not in row["guarded_min_core_size_totals"], f"MGR n={n} singleton")
        if n <= 3:
            check(row["md_all_rc_subsets_checked"] > 0, f"MGR n={n} md all checks")
        check(
            row["unguarded_singleton_rc_worlds"] > 0,
            f"MGR n={n} positive control missing",
        )
        check(
            row["guarded_worlds_with_disjoint_minimal_cores"]
            == row["guarded_worlds_with_multiple_minimal_cores"],
            f"MGR n={n} disjoint/multi",
        )

    # ---- MGR source-seeded boundary rows ---------------------------------
    ms = r["mgr_source_seeded"]
    check([row["n"] for row in ms] == [2, 3, 4], "MGR source-seeded n list")
    for row in ms:
        n = row["n"]
        check(row["worlds"] == (1 << (n - 1)) ** n, f"mgr seed n={n} worlds")
        check(
            row["generatable_from_all_source_sccs"]
            + row["not_generatable_from_all_source_sccs"]
            == row["worlds"],
            f"mgr seed n={n} partition",
        )
        check(row["sed_md_mismatches_when_generatable"] == 0, f"mgr seed n={n} sed md")
        check(row["single_guard_sed_md_mismatches"] == 0, f"mgr seed n={n} single")
        check(row["single_guard_not_generatable"] == 0, f"mgr seed n={n} single gen")
        check(
            row["single_guard_checked"] == row["single_guard_worlds"],
            f"mgr seed n={n} single checked",
        )
        if n == 2:
            check(row["single_guard_worlds"] == 1, "mgr seed n=2 single")
        if n == 3:
            check(row["single_guard_worlds"] == 8, "mgr seed n=3 single")
        if n == 4:
            check(row["single_guard_worlds"] == 81, "mgr seed n=4 single")

    # ---- 2x2 factorial exhaustive -----------------------------------------
    fac = r["factorial_exhaustive"]
    check([row["k"] for row in fac] == [1, 2, 3], "factorial k list")
    for row in fac:
        k = row["k"]
        check(row["worlds"] == 4 ** k, f"factorial k={k} worlds")
        for field in (
            "full_rc_failures",
            "md_formula_mismatches",
            "sed_formula_mismatches",
            "unique_minimal_rc_core_pair_mismatches",
        ):
            check(row[field] == 0, f"factorial k={k} {field}")
        check(row["md_values_observed"] == list(range(1, k + 1)), f"factorial k={k} md vals")
        check(row["sed_values_observed"] == list(range(1, k + 1)), f"factorial k={k} sed vals")
        counts = row["md_sed_combination_counts"]
        check(sum(counts.values()) == 4 ** k, f"factorial k={k} comb sum")
        if k == 2:
            check(
                counts == {"1,1": 4, "1,2": 4, "2,1": 4, "2,2": 4},
                "factorial k=2 all four profiles",
            )
    check(fac[1]["md_sed_combination_counts"]["2,1"] == 4, "fac k2 2,1 count")

    # ---- 2x3 three-mode exhaustive ---------------------------------------
    tri = r["three_mode_exhaustive"]
    check([row["k"] for row in tri] == [1, 2, 3], "three-mode k list")
    for row in tri:
        k = row["k"]
        check(row["worlds"] == 6 ** k, f"three k={k} worlds")
        check(row["rc_true"] == 4 ** k, f"three k={k} rc true")
        check(row["rc_false"] == 6 ** k - 4 ** k, f"three k={k} rc false")
        for field in (
            "rc_equals_no_none_mode_mismatches",
            "md_formula_mismatches",
            "sed_formula_mismatches",
            "unique_minimal_rc_core_pair_mismatches",
        ):
            check(row[field] == 0, f"three k={k} {field}")
        check(row["sed_values_observed"] == list(range(1, k + 1)), f"three k={k} sed vals")

    # ---- corner/infinite-family rows --------------------------------------
    corners = r["corner_family_rows"]
    by_key = {(row["k"], row["family"]): row for row in corners}
    expected_profiles = {
        "CC": (lambda k: k, lambda k: k),
        "FF": (lambda k: 1, lambda k: 1),
        "CF": (lambda k: 1, lambda k: k),
        "FC": (lambda k: k, lambda k: 1),
    }
    for k in range(1, 9):
        for fam, (md_f, sed_f) in expected_profiles.items():
            row = by_key[(k, fam)]
            check(row["n"] == k + 2, f"corner {fam}{k} n")
            check(row["events"] == 2 + 2 * k, f"corner {fam}{k} events")
            check(row["damages"] == k + 2, f"corner {fam}{k} damages")
            check(row["state_space_cardinality"] == 3 ** (k + 2), f"corner {fam}{k} states")
            check(row["full_rc"] is True, f"corner {fam}{k} rc")
            check(row["md"] == md_f(k), f"corner {fam}{k} md")
            check(row["sed"] == sed_f(k), f"corner {fam}{k} sed")
            check(row["md_formula"] == md_f(k), f"corner {fam}{k} md formula")
            check(row["sed_formula"] == sed_f(k), f"corner {fam}{k} sed formula")
            check(row["shortest_generation_length"] == k, f"corner {fam}{k} gen len")
            expected_orders = math.factorial(k) if fam in ("FF", "FC") else 1
            check(row["shortest_generation_orders"] == expected_orders, f"corner {fam}{k} orders")
            check(row["single_damage_repair_lengths_unique"] == [1], f"corner {fam}{k} repair len")
            check(row["sed_with_all_active_origin"] == 0, f"corner {fam}{k} origin relativity")
            check(row["seed_a_only_rc"] is False, f"corner {fam}{k} seed A rc false")
            check(
                row["seed_a_only_sed"] == sed_f(k),
                f"corner {fam}{k} seed A sed",
            )
            if row["minimal_rc_cores_sites"] is not None:
                check(row["minimal_rc_cores_sites"] == [[0, 1]], f"corner {fam}{k} min core")
    core0 = by_key[(0, "Core0")]
    check(core0["full_rc"] is True and core0["md"] == 0 and core0["sed"] == 0, "core0")
    check(core0["minimal_rc_cores_sites"] == [[0, 1]], "core0 min core")
    check(core0["shortest_generation_length"] == 0 and core0["shortest_generation_orders"] == 1, "core0 gen")

    # ---- no-repair rows ----------------------------------------------------
    nr = r["no_repair_rows"]
    check([row["k"] for row in nr] == list(range(1, 9)), "nr k list")
    for row in nr:
        k = row["k"]
        check(row["n"] == k + 2, f"nr k={k} n")
        check(row["full_rc"] is False, f"nr k={k} rc false")
        check(row["md"] is None, f"nr k={k} md none")
        check(row["sed"] == k, f"nr k={k} sed")
        check(row["shortest_generation_length"] == k, f"nr k={k} gen len")
        if row["minimal_rc_cores_sites"] is not None:
            check(row["minimal_rc_cores_sites"] == [[0, 1]], f"nr k={k} min core")

    # ---- matched count summary --------------------------------------------
    summary = {row["k"]: row for row in r["matched_count_corner_summary"]}
    check(list(sorted(summary)) == list(range(1, 9)), "matched summary k list")
    for k, row in summary.items():
        check(row["n"] == k + 2, f"summary k={k} n")
        check(row["events"] == 2 + 2 * k, f"summary k={k} events")
        check(row["damages"] == k + 2, f"summary k={k} damages")
        check(row["state_space_cardinality"] == 3 ** (k + 2), f"summary k={k} states")
        prof = row["profiles"]
        check((prof["CC"]["md"], prof["CC"]["sed"]) == (k, k), f"summary CC k={k}")
        check((prof["FF"]["md"], prof["FF"]["sed"]) == (1, 1), f"summary FF k={k}")
        check((prof["CF"]["md"], prof["CF"]["sed"]) == (1, k), f"summary CF k={k}")
        check((prof["FC"]["md"], prof["FC"]["sed"]) == (k, 1), f"summary FC k={k}")

    # ---- directed cycles ---------------------------------------------------
    cyc = r["cycle_core_rows"]
    check([row["r"] for row in cyc] == list(range(2, 9)), "cycle r list")
    for row in cyc:
        rr = row["r"]
        check(row["n"] == rr and row["events"] == rr, f"cyc r={rr} counts")
        check(row["full_rc"] is True, f"cyc r={rr} rc")
        check(row["minimal_core_count"] == 1, f"cyc r={rr} count")
        check(row["minimal_core_size"] == rr, f"cyc r={rr} size")
        check(row["minimal_rc_cores_sites"] == [list(range(rr))], f"cyc r={rr} core")
        check(row["rc_subset_count"] == 1, f"cyc r={rr} rc subsets")
        check(row["md_full"] == 0, f"cyc r={rr} md")
        check(row["generatable_from_all_raw"] is False, f"cyc r={rr} gen")

    # ---- D3 consistency ----------------------------------------------------
    d3 = r["d3_consistency_rows"]
    check([row["k"] for row in d3] == list(range(1, 7)), "d3 k list")
    for row in d3:
        k = row["k"]
        check(row["chain_md"] == k, f"d3 chain k={k}")
        check(row["fork_md"] == 1, f"d3 fork k={k}")
        check(row["chain_rc_subset_count"] == k + 1, f"d3 chain rc count k={k}")
        check(row["fork_rc_subset_count"] == 2 ** k, f"d3 fork rc count k={k}")
        check(row["chain_minimal_rc_cores_sites"] == [[0, 1]], f"d3 chain core k={k}")
        check(row["fork_minimal_rc_cores_sites"] == [[0, 1]], f"d3 fork core k={k}")


def tamper_probes(base: dict) -> List[str]:
    mutations = []

    def add(label, fn):
        mutations.append((label, fn))

    def set_path(path, value):
        def fn(r):
            cur = r
            for key in path[:-1]:
                cur = cur[key]
            cur[path[-1]] = value
        return fn

    add("mgr_n4_total", set_path(("mgr_exhaustive", 2, "total_worlds"), 4097))
    add("mgr_n3_singleton_viol", set_path(("mgr_exhaustive", 1, "guarded_singleton_rc_violations"), 1))
    add("mgr_n4_max_md", set_path(("mgr_exhaustive", 2, "guarded_max_md"), 3))
    add("mgr_n2_md_mismatch", set_path(("mgr_exhaustive", 0, "md_all_rc_subsets_mismatches"), 1))
    add("mgr_seed_n4_notgen", set_path(("mgr_source_seeded", 2, "not_generatable_from_all_source_sccs"), 0))
    add("mgr_seed_n3_single", set_path(("mgr_source_seeded", 1, "single_guard_worlds"), 7))
    add("fac_k2_21_count", set_path(("factorial_exhaustive", 1, "md_sed_combination_counts", "2,1"), 0))
    add("fac_k3_sed_vals", set_path(("factorial_exhaustive", 2, "sed_values_observed"), [1, 2]))
    add("three_k2_rc_false", set_path(("three_mode_exhaustive", 1, "rc_false"), 0))
    add("three_k3_sed_mismatch", set_path(("three_mode_exhaustive", 2, "sed_formula_mismatches"), 1))

    def corner_mut(k, fam, field, value):
        def fn(r):
            for row in r["corner_family_rows"]:
                if row["k"] == k and row["family"] == fam:
                    row[field] = value
                    return
            raise KeyError
        return fn

    add("corner_CC2_md", corner_mut(2, "CC", "md", 1))
    add("corner_FC3_sed", corner_mut(3, "FC", "sed", 2))
    add("corner_FF2_orders", corner_mut(2, "FF", "shortest_generation_orders", 1))
    add("corner_CF2_origin_sed", corner_mut(2, "CF", "sed_with_all_active_origin", 1))
    add("corner_CF2_seed_a_rc", corner_mut(2, "CF", "seed_a_only_rc", True))
    add("corner_CC2_n", corner_mut(2, "CC", "n", 5))
    add("corner_FF2_events", corner_mut(2, "FF", "events", 7))
    add("corner_core0_md", corner_mut(0, "Core0", "md", 1))

    def nr_mut(k, field, value):
        def fn(r):
            for row in r["no_repair_rows"]:
                if row["k"] == k:
                    row[field] = value
                    return
            raise KeyError
        return fn

    add("nr2_rc_true", nr_mut(2, "full_rc", True))
    add("nr2_md", nr_mut(2, "md", 1))
    add("nr3_sed", nr_mut(3, "sed", 2))

    def cyc_mut(rr, field, value):
        def fn(r):
            for row in r["cycle_core_rows"]:
                if row["r"] == rr:
                    row[field] = value
                    return
            raise KeyError
        return fn

    add("cyc3_size", cyc_mut(3, "minimal_core_size", 2))
    add("cyc3_md", cyc_mut(3, "md_full", 1))
    add("d3_chain3_md", set_path(("d3_consistency_rows", 2, "chain_md"), 2))
    add("meta_round", set_path(("meta", "round"), 2))
    add("summary_CF2_md", set_path(("matched_count_corner_summary", 1, "profiles", "CF", "md"), 2))

    labels = []
    for label, fn in mutations:
        bad = copy.deepcopy(base)
        fn(bad)
        try:
            validate(bad)
        except ValidationError:
            labels.append(label)
        else:
            raise AssertionError(f"tamper probe not rejected: {label}")
    return labels


def main() -> int:
    if not os.path.exists(DATA):
        print("d6_verify FAIL: data missing")
        return 1
    with open(DATA, "r", encoding="utf-8") as f:
        stored = json.load(f)
    validate(stored)
    recomputed = build_results()
    if recomputed != stored:
        print("d6_verify FAIL: recomputation differs from data/d6_results.json")
        return 1
    digest = hashlib.sha256(canonical_bytes(stored)).hexdigest()
    if digest != EXPECTED_SHA256:
        print(f"d6_verify FAIL: digest {digest} != {EXPECTED_SHA256}")
        return 1
    rejected = tamper_probes(stored)
    print("d6_verify PASS")
    print(f"recompute_equals_json: true")
    print(f"sha256: {digest}")
    print(f"tamper_probes_rejected: {len(rejected)}/{len(rejected)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
