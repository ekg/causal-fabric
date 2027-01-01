#!/usr/bin/env python3
"""Build and check exact Round 3 D6 results.

Run:
  python3 d6_study.py            # recompute and write data/d6_results.json
  python3 d6_study.py --check    # recompute and compare with committed JSON
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import sys
from collections import Counter
from typing import Dict, List, Optional, Sequence

from d6_model import World, all_nonempty_masks, mask_sites, minimal_rc_cores
from d6_families import (
    cc_world,
    cf_world,
    core_pair_world,
    cycle_core_world,
    d3_binary_chain,
    d3_binary_fork,
    decode_mgr_masks,
    fc_world,
    ff_world,
    formula_md,
    formula_sed,
    mgr_condensation_height,
    mgr_from_code,
    mgr_source_scc_members,
    mgr_world,
    no_repair_chain_world,
    ternary_mode_world,
)

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "d6_results.json")
CORE_MASK = (1 << 2) - 1  # sites a=0,b=1 in ternary families


def _minimal_from_rc_table(rc_table: Dict[int, bool]) -> List[int]:
    masks = [m for m, ok in rc_table.items() if ok]
    out = []
    for m in masks:
        if not any(o != m and (o & m) == o for o in masks):
            out.append(m)
    return sorted(out)


def _sites_tuple(mask: int) -> List[int]:
    return list(mask_sites(mask))


def analyze_mgr_seed_source() -> List[dict]:
    """Seed every source SCC active; compare SED(full) to MD(full).

    In arbitrary multi-guard MGR worlds an unseeded downstream AND-cycle can
    remain unreachable even when all source repair SCCs are active; in the
    single-guard (one guard per site) subclass generation succeeds and
    SED equals MD on all small worlds.
    """
    rows = []
    for n in (2, 3, 4):
        total = (1 << (n - 1)) ** n
        checked = 0
        not_generatable = 0
        sed_md_mismatches = 0
        single_worlds = 0
        single_checked = 0
        single_mismatches = 0
        single_not_generatable = 0
        for code in range(total):
            masks = decode_mgr_masks(n, code)
            w = mgr_from_code(n, code)
            srcs = mgr_source_scc_members(n, masks)
            x0 = [0] * n
            for comp in srcs:
                for v in comp:
                    x0[v] = 1
            full = (1 << n) - 1
            md = w.md(full)
            generatable = w.generatable(full, tuple(x0))
            is_single = all(m.bit_count() == 1 for m in masks)
            if is_single:
                single_worlds += 1
            if generatable:
                sed = w.sed(full, tuple(x0))
                checked += 1
                if sed != md:
                    sed_md_mismatches += 1
                if is_single:
                    single_checked += 1
                    if sed != md:
                        single_mismatches += 1
            else:
                not_generatable += 1
                if is_single:
                    single_not_generatable += 1
        rows.append(
            {
                "n": n,
                "worlds": total,
                "generatable_from_all_source_sccs": checked,
                "not_generatable_from_all_source_sccs": not_generatable,
                "sed_md_mismatches_when_generatable": sed_md_mismatches,
                "single_guard_worlds": single_worlds,
                "single_guard_checked": single_checked,
                "single_guard_not_generatable": single_not_generatable,
                "single_guard_sed_md_mismatches": single_mismatches,
            }
        )
    return rows


def analyze_mgr_exhaustive() -> List[dict]:
    rows = []
    for n in (2, 3, 4):
        options = 1 << (n - 1)
        total = options ** n
        guarded_worlds = 0
        unguarded_worlds = 0
        guarded_singleton_violations = 0
        unguarded_singleton_rc_worlds = 0
        guarded_min_core_size_totals: Counter = Counter()
        guarded_min_core_size_world_min: Counter = Counter()
        guarded_multi_core_worlds = 0
        guarded_disjoint_cores_note = 0
        guarded_max_md = 0
        guarded_md_at_bound_worlds = 0
        rc_char_mismatches = 0
        source_scc_mismatches = 0
        md_mismatches = 0
        guarded_no_rc_worlds = 0
        total_rc_subset_checks = 0
        md_all_rc_checks = 0
        md_all_rc_mismatches = 0
        full_mask = (1 << n) - 1

        for code in range(total):
            masks = decode_mgr_masks(n, code)
            world = mgr_from_code(n, code)
            is_guarded = all(g != 0 for g in masks)
            if is_guarded:
                guarded_worlds += 1
            else:
                unguarded_worlds += 1

            rc_table: Dict[int, bool] = {}
            closed_table: Dict[int, bool] = {}
            for A in all_nonempty_masks(n):
                rc_val = world.rc(A)
                closed = all(
                    (masks[v] & ~A) == 0
                    for v in range(n)
                    if (A >> v) & 1
                )
                rc_table[A] = rc_val
                closed_table[A] = closed
                total_rc_subset_checks += 1
                if rc_val != closed:
                    rc_char_mismatches += 1
                if n <= 3 and rc_val:
                    # Verify MD equals the guard-graph condensation height on
                    # every RC subset for n<=3 (n=4 full/min plus theorem).
                    if world.md(A) != mgr_condensation_height(n, masks, A):
                        md_all_rc_mismatches += 1
                    md_all_rc_checks += 1

            mins = _minimal_from_rc_table(rc_table)
            src_sccs = mgr_source_scc_members(n, masks)
            src_masks = sorted(sum(1 << v for v in c) for c in src_sccs)
            if mins != src_masks:
                source_scc_mismatches += 1

            # Full set MD equals the guard condensation height in all worlds.
            md_full = world.md(full_mask) if rc_table[full_mask] else None
            if md_full != mgr_condensation_height(n, masks, full_mask):
                md_mismatches += 1

            if is_guarded:
                if not mins:
                    guarded_no_rc_worlds += 1
                if len(mins) > 1:
                    guarded_multi_core_worlds += 1
                    guarded_disjoint_cores_note += 1
                sizes = [m.bit_count() for m in mins]
                if sizes:
                    for s in sizes:
                        guarded_min_core_size_totals[s] += 1
                    guarded_min_core_size_world_min[min(sizes)] += 1
                    if min(sizes) == 1:
                        guarded_singleton_violations += 1
                    md_full_val = md_full if md_full is not None else -1
                    guarded_max_md = max(guarded_max_md, md_full_val)
                    if md_full_val == n - 2:
                        guarded_md_at_bound_worlds += 1
            else:
                if any(m.bit_count() == 1 for m in mins):
                    unguarded_singleton_rc_worlds += 1

        rows.append(
            {
                "n": n,
                "total_worlds": total,
                "guarded_worlds": guarded_worlds,
                "unguarded_worlds": unguarded_worlds,
                "total_nonempty_subset_checks": total_rc_subset_checks,
                "rc_equals_predecessor_closed_mismatches": rc_char_mismatches,
                "minimal_cores_equal_source_sccs_mismatches": source_scc_mismatches,
                "full_md_equals_guard_condensation_height_mismatches": md_mismatches,
                "md_all_rc_subsets_checked": md_all_rc_checks,
                "md_all_rc_subsets_mismatches": md_all_rc_mismatches,
                "guarded_singleton_rc_violations": guarded_singleton_violations,
                "guarded_min_core_size_totals": {
                    str(k): guarded_min_core_size_totals[k]
                    for k in sorted(guarded_min_core_size_totals)
                },
                "guarded_world_min_core_size_histogram": {
                    str(k): guarded_min_core_size_world_min[k]
                    for k in sorted(guarded_min_core_size_world_min)
                },
                "guarded_worlds_with_multiple_minimal_cores": guarded_multi_core_worlds,
                "guarded_worlds_with_disjoint_minimal_cores": guarded_disjoint_cores_note,
                "guarded_worlds_with_no_rc": guarded_no_rc_worlds,
                "guarded_max_md": guarded_max_md,
                "guarded_md_max_bound_n_minus_2": n - 2,
                "guarded_worlds_attaining_md_bound": guarded_md_at_bound_worlds,
                "unguarded_singleton_rc_worlds": unguarded_singleton_rc_worlds,
            }
        )
    return rows


def analyze_factorial_exhaustive() -> List[dict]:
    rows = []
    for k in (1, 2, 3):
        worlds = 0
        md_mismatches = 0
        sed_mismatches = 0
        rc_failures = 0
        min_core_mismatches = 0
        combination_counts: Counter = Counter()
        md_values = set()
        sed_values = set()
        for gen_modes in itertools.product(("chain", "flat"), repeat=k):
            for rep_modes in itertools.product(("chain", "flat"), repeat=k):
                worlds += 1
                w = ternary_mode_world(k, list(gen_modes), list(rep_modes))
                full = (1 << w.n) - 1
                rc = w.rc(full)
                md = w.md(full)
                sed = w.sed(full, w.x0)
                if not rc:
                    rc_failures += 1
                exp_md = formula_md(k, list(rep_modes))
                exp_sed = formula_sed(k, list(gen_modes))
                if md != exp_md:
                    md_mismatches += 1
                if sed != exp_sed:
                    sed_mismatches += 1
                md_values.add(md)
                sed_values.add(sed)
                combination_counts[(md, sed)] += 1
                mins = minimal_rc_cores(w)
                if mins != [CORE_MASK]:
                    min_core_mismatches += 1
        rows.append(
            {
                "k": k,
                "worlds": worlds,
                "full_rc_failures": rc_failures,
                "md_formula_mismatches": md_mismatches,
                "sed_formula_mismatches": sed_mismatches,
                "unique_minimal_rc_core_pair_mismatches": min_core_mismatches,
                "md_values_observed": sorted(md_values),
                "sed_values_observed": sorted(sed_values),
                "md_sed_combination_counts": {
                    f"{md},{sed}": combination_counts[(md, sed)]
                    for md, sed in sorted(combination_counts)
                },
            }
        )
    return rows


def analyze_three_mode_exhaustive() -> List[dict]:
    rows = []
    for k in (1, 2, 3):
        worlds = 0
        rc_true = 0
        rc_false = 0
        rc_mismatches = 0
        md_mismatches = 0
        sed_mismatches = 0
        min_core_mismatches = 0
        sed_values = set()
        for gen_modes in itertools.product(("chain", "flat"), repeat=k):
            for rep_modes in itertools.product(("chain", "flat", "none"), repeat=k):
                worlds += 1
                w = ternary_mode_world(k, list(gen_modes), list(rep_modes))
                full = (1 << w.n) - 1
                rc = w.rc(full)
                expected_rc = all(m != "none" for m in rep_modes)
                if rc != expected_rc:
                    rc_mismatches += 1
                if rc:
                    rc_true += 1
                else:
                    rc_false += 1
                md = w.md(full)
                if md != formula_md(k, list(rep_modes)):
                    md_mismatches += 1
                sed = w.sed(full, w.x0)
                exp_sed = formula_sed(k, list(gen_modes))
                if sed != exp_sed:
                    sed_mismatches += 1
                sed_values.add(sed)
                mins = minimal_rc_cores(w)
                if mins != [CORE_MASK]:
                    min_core_mismatches += 1
        rows.append(
            {
                "k": k,
                "worlds": worlds,
                "rc_true": rc_true,
                "rc_false": rc_false,
                "rc_equals_no_none_mode_mismatches": rc_mismatches,
                "md_formula_mismatches": md_mismatches,
                "sed_formula_mismatches": sed_mismatches,
                "unique_minimal_rc_core_pair_mismatches": min_core_mismatches,
                "sed_values_observed": sorted(sed_values),
            }
        )
    return rows


def analyze_corner_families() -> List[dict]:
    builders = {
        "CC": (cc_world, "chain", "chain"),
        "FF": (ff_world, "flat", "flat"),
        "CF": (cf_world, "chain", "flat"),
        "FC": (fc_world, "flat", "chain"),
    }
    rows = []
    for k in range(1, 9):
        for label, (builder, gmode, rmode) in builders.items():
            w = builder(k)
            full = (1 << w.n) - 1
            md = w.md(full)
            sed = w.sed(full, w.x0)
            exp_md = formula_md(k, [rmode] * k)
            exp_sed = formula_sed(k, [gmode] * k)
            gen_len, gen_orders = w.shortest_generation_info(full, w.x0)
            lengths = w.repair_lengths(full)
            assert lengths is not None
            repair_lengths_unique = sorted(set(lengths.values()))
            # All-active origin collapses SED without changing MD.
            all_active_x0 = (1,) * w.n
            sed_all_active = w.sed(full, all_active_x0)
            # Non-self-maintaining enabling source: a plus extensions, no b.
            seed_a_mask = full & ~(1 << 1)
            rc_seed_a = w.rc(seed_a_mask)
            sed_seed_a = w.sed(seed_a_mask, w.x0)
            mins = minimal_rc_cores(w) if k <= 6 else None
            rows.append(
                {
                    "family": label,
                    "k": k,
                    "n": w.n,
                    "events": len(w.events),
                    "damages": w.n,
                    "state_space_cardinality": w.base ** w.n,
                    "full_rc": w.rc(full),
                    "md": md,
                    "sed": sed,
                    "md_formula": exp_md,
                    "sed_formula": exp_sed,
                    "shortest_generation_length": gen_len,
                    "shortest_generation_orders": gen_orders,
                    "single_damage_repair_lengths_unique": repair_lengths_unique,
                    "minimal_rc_cores_sites": (
                        None if mins is None else [_sites_tuple(m) for m in mins]
                    ),
                    "sed_with_all_active_origin": sed_all_active,
                    "seed_a_only_rc": rc_seed_a,
                    "seed_a_only_sed": sed_seed_a,
                }
            )
            assert md == exp_md and sed == exp_sed
            assert gen_len == k
            assert repair_lengths_unique == [1]

    # k=0 core-only boundary
    w = core_pair_world()
    full = (1 << w.n) - 1
    rows.append(
        {
            "family": "Core0",
            "k": 0,
            "n": w.n,
            "events": len(w.events),
            "damages": w.n,
            "state_space_cardinality": w.base ** w.n,
            "full_rc": w.rc(full),
            "md": w.md(full),
            "sed": w.sed(full, w.x0),
            "md_formula": formula_md(0, []),
            "sed_formula": formula_sed(0, []),
            "shortest_generation_length": w.shortest_generation_info(full, w.x0)[0],
            "shortest_generation_orders": w.shortest_generation_info(full, w.x0)[1],
            "single_damage_repair_lengths_unique": sorted(
                set(w.repair_lengths(full).values())
            ),
            "minimal_rc_cores_sites": [
                _sites_tuple(m) for m in minimal_rc_cores(w)
            ],
            "sed_with_all_active_origin": w.sed(full, (1,) * w.n),
            "seed_a_only_rc": None,
            "seed_a_only_sed": None,
        }
    )

    # No-extension-repair variants: positive SED with RC false.
    nr_rows = []
    for k in range(1, 9):
        w = no_repair_chain_world(k)
        full = (1 << w.n) - 1
        nr_rows.append(
            {
                "family": "NR",
                "k": k,
                "n": w.n,
                "events": len(w.events),
                "damages": w.n,
                "state_space_cardinality": w.base ** w.n,
                "full_rc": w.rc(full),
                "md": w.md(full),
                "sed": w.sed(full, w.x0),
                "sed_formula": formula_sed(k, ["chain"] * k),
                "shortest_generation_length": w.shortest_generation_info(
                    full, w.x0
                )[0],
                "minimal_rc_cores_sites": (
                    [_sites_tuple(m) for m in minimal_rc_cores(w)]
                    if k <= 6
                    else None
                ),
            }
        )
        assert not w.rc(full)
        assert w.md(full) is None
        assert w.sed(full, w.x0) == formula_sed(k, ["chain"] * k)
    return rows, nr_rows


def analyze_cycles() -> List[dict]:
    rows = []
    for r in range(2, 9):
        w = cycle_core_world(r)
        full = (1 << w.n) - 1
        mins = minimal_rc_cores(w)
        rc_subset_count = sum(w.rc(m) for m in all_nonempty_masks(w.n))
        rows.append(
            {
                "r": r,
                "n": w.n,
                "events": len(w.events),
                "full_rc": w.rc(full),
                "minimal_rc_cores_sites": [_sites_tuple(m) for m in mins],
                "minimal_core_count": len(mins),
                "minimal_core_size": mins[0].bit_count() if mins else None,
                "rc_subset_count": rc_subset_count,
                "md_full": w.md(full),
                "generatable_from_all_raw": w.generatable(full, w.x0),
            }
        )
        assert mins == [full]
        assert rc_subset_count == 1
        assert w.md(full) == 0
    return rows


def analyze_d3_consistency() -> List[dict]:
    rows = []
    for k in range(1, 7):
        c = d3_binary_chain(k)
        f = d3_binary_fork(k)
        cfull = (1 << c.n) - 1
        ffull = (1 << f.n) - 1
        c_rc_count = sum(c.rc(m) for m in all_nonempty_masks(c.n))
        f_rc_count = sum(f.rc(m) for m in all_nonempty_masks(f.n))
        c_mins = minimal_rc_cores(c)
        f_mins = minimal_rc_cores(f)
        rows.append(
            {
                "k": k,
                "chain_md": c.md(cfull),
                "fork_md": f.md(ffull),
                "chain_rc_subset_count": c_rc_count,
                "fork_rc_subset_count": f_rc_count,
                "chain_minimal_rc_cores_sites": [_sites_tuple(m) for m in c_mins],
                "fork_minimal_rc_cores_sites": [_sites_tuple(m) for m in f_mins],
            }
        )
        assert c.md(cfull) == k and f.md(ffull) == 1
        assert c_rc_count == k + 1 and f_rc_count == 2 ** k
        assert c_mins == [3] and f_mins == [3]
    return rows


def build_results() -> dict:
    mgr_rows = analyze_mgr_exhaustive()
    mgr_seed_rows = analyze_mgr_seed_source()
    for row in mgr_seed_rows:
        assert row["sed_md_mismatches_when_generatable"] == 0
        assert row["single_guard_sed_md_mismatches"] == 0
        assert row["single_guard_not_generatable"] == 0
        assert row["single_guard_checked"] == row["single_guard_worlds"]
    for row in mgr_rows:
        assert row["rc_equals_predecessor_closed_mismatches"] == 0
        assert row["minimal_cores_equal_source_sccs_mismatches"] == 0
        assert row["full_md_equals_guard_condensation_height_mismatches"] == 0
        assert row["md_all_rc_subsets_mismatches"] == 0
        assert row["guarded_singleton_rc_violations"] == 0
        assert row["guarded_worlds_with_no_rc"] == 0
        assert row["guarded_max_md"] == row["n"] - 2

    factorial_rows = analyze_factorial_exhaustive()
    for row in factorial_rows:
        assert row["full_rc_failures"] == 0
        assert row["md_formula_mismatches"] == 0
        assert row["sed_formula_mismatches"] == 0
        assert row["unique_minimal_rc_core_pair_mismatches"] == 0

    three_rows = analyze_three_mode_exhaustive()
    for row in three_rows:
        assert row["rc_equals_no_none_mode_mismatches"] == 0
        assert row["md_formula_mismatches"] == 0
        assert row["sed_formula_mismatches"] == 0
        assert row["unique_minimal_rc_core_pair_mismatches"] == 0
        assert row["rc_true"] == 4 ** row["k"]
        assert row["rc_false"] == 6 ** row["k"] - 4 ** row["k"]

    corner_rows, nr_rows = analyze_corner_families()
    cycle_rows = analyze_cycles()
    d3_rows = analyze_d3_consistency()

    # Check matched counts and the four corner profiles.
    by_k: Dict[int, Dict[str, dict]] = {}
    for row in corner_rows:
        if row["k"] >= 1:
            by_k.setdefault(row["k"], {})[row["family"]] = row
    matched_counts = []
    for k in sorted(by_k):
        group = by_k[k]
        counts = {
            (r["n"], r["events"], r["damages"], r["state_space_cardinality"])
            for r in group.values()
        }
        assert len(counts) == 1
        assert (group["CC"]["md"], group["CC"]["sed"]) == (k, k)
        assert (group["FF"]["md"], group["FF"]["sed"]) == (1, 1)
        assert (group["CF"]["md"], group["CF"]["sed"]) == (1, k)
        assert (group["FC"]["md"], group["FC"]["sed"]) == (k, 1)
        assert group["CC"]["shortest_generation_orders"] == 1
        assert group["FF"]["shortest_generation_orders"] == math.factorial(k)
        assert group["CF"]["shortest_generation_orders"] == 1
        assert group["FC"]["shortest_generation_orders"] == math.factorial(k)
        matched_counts.append(
            {
                "k": k,
                "n": group["CC"]["n"],
                "events": group["CC"]["events"],
                "damages": group["CC"]["damages"],
                "state_space_cardinality": group["CC"]["state_space_cardinality"],
                "profiles": {
                    fam: {
                        "md": group[fam]["md"],
                        "sed": group[fam]["sed"],
                        "generation_orders": group[fam]["shortest_generation_orders"],
                    }
                    for fam in ("CC", "FF", "CF", "FC")
                },
            }
        )

    return {
        "meta": {
            "round": 3,
            "program": "D",
            "task": "D6_minimal_cores_depth",
            "model": "finite deterministic one-site-write local-event worlds; base-2 MGR and base-3 two-mode family",
            "notes": "exact integer/BFS results; no floats, sampling, clock, metric, scheduler or probability",
        },
        "mgr_exhaustive": mgr_rows,
        "mgr_source_seeded": mgr_seed_rows,
        "factorial_exhaustive": factorial_rows,
        "three_mode_exhaustive": three_rows,
        "corner_family_rows": corner_rows,
        "no_repair_rows": nr_rows,
        "matched_count_corner_summary": matched_counts,
        "cycle_core_rows": cycle_rows,
        "d3_consistency_rows": d3_rows,
    }


def canonical_bytes(results: dict) -> bytes:
    return json.dumps(results, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    results = build_results()
    digest = hashlib.sha256(canonical_bytes(results)).hexdigest()
    if "--check" in argv:
        if not os.path.exists(DATA):
            print("d6_study --check FAIL: data file missing")
            return 1
        with open(DATA, "r", encoding="utf-8") as f:
            stored = json.load(f)
        if stored != results:
            print("d6_study --check FAIL: recomputation differs from data/d6_results.json")
            return 1
        print(f"d6_study --check PASS sha256={digest}")
        return 0
    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, sort_keys=True)
        f.write("\n")
    print(f"wrote {DATA}")
    print(f"sha256={digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
