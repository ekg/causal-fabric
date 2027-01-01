#!/usr/bin/env python3
"""Pytest exact checks for Round 3 D6."""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from d6_families import (  # noqa: E402
    cc_world,
    cf_world,
    core_pair_world,
    cycle_core_world,
    d3_binary_chain,
    d3_binary_fork,
    fc_world,
    ff_world,
    formula_md,
    formula_sed,
    no_repair_chain_world,
    ternary_mode_world,
)
from d6_model import minimal_rc_cores  # noqa: E402


def test_core_pair_minimal_and_zero_depth():
    w = core_pair_world()
    full = 3
    assert w.rc(full)
    assert w.md(full) == 0
    assert w.sed(full, w.x0) == 0
    assert minimal_rc_cores(w) == [full]
    # A singleton is not repair-closed in a guarded world.
    assert not w.rc(1)
    assert not w.rc(2)


def test_four_corner_profiles_k2():
    expected = {
        "CC": (2, 2, 1),
        "FF": (1, 1, 2),
        "CF": (1, 2, 1),
        "FC": (2, 1, 2),
    }
    worlds = {"CC": cc_world(2), "FF": ff_world(2), "CF": cf_world(2), "FC": fc_world(2)}
    for label, (md, sed, orders) in expected.items():
        w = worlds[label]
        full = (1 << w.n) - 1
        assert w.md(full) == md
        assert w.sed(full, w.x0) == sed
        assert w.shortest_generation_info(full, w.x0) == (2, orders)
        assert w.repair_lengths(full) == {i: 1 for i in range(w.n)}
        assert minimal_rc_cores(w) == [3]


def test_mixed_modes_formula_and_exact_values():
    k = 3
    gen = ["chain", "flat", "chain"]
    rep = ["flat", "chain", "flat"]
    w = ternary_mode_world(k, gen, rep)
    full = (1 << w.n) - 1
    assert w.rc(full)
    assert w.md(full) == formula_md(k, rep) == 2
    assert w.sed(full, w.x0) == formula_sed(k, gen) == 2
    assert minimal_rc_cores(w) == [3]


def test_repair_closure_independent_of_self_enabling_depth():
    k = 3
    w = no_repair_chain_world(k)
    full = (1 << w.n) - 1
    assert not w.rc(full)
    assert w.md(full) is None
    assert w.sed(full, w.x0) == 3
    assert w.shortest_generation_info(full, w.x0) == (3, 1)
    assert minimal_rc_cores(w) == [3]


def test_origin_relativity_of_sed():
    w = cc_world(3)
    full = (1 << w.n) - 1
    assert w.md(full) == 3
    assert w.sed(full, w.x0) == 3
    assert w.sed(full, (1,) * w.n) == 0


def test_non_self_maintaining_enabling_source():
    for w, k in ((cc_world(3), 3), (ff_world(3), 3), (cf_world(2), 2), (fc_world(2), 2)):
        full = (1 << w.n) - 1
        seed_a = full & ~(1 << 1)  # a plus extensions, no b
        assert not w.rc(seed_a)
        assert w.sed(seed_a, w.x0) == w.sed(full, w.x0)


def test_directed_cycle_minimal_cores():
    for r in range(2, 7):
        w = cycle_core_world(r)
        full = (1 << r) - 1
        assert w.rc(full)
        assert w.md(full) == 0
        assert minimal_rc_cores(w) == [full]
        # No proper nonempty subset is RC.
        for sub in range(1, full):
            assert not w.rc(sub)


def test_mgr_exhaustive_committed_counts():
    with open(os.path.join(HERE, "data", "d6_results.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    rows = {row["n"]: row for row in data["mgr_exhaustive"]}
    assert rows[2]["total_worlds"] == 4
    assert rows[2]["guarded_worlds"] == 1
    assert rows[3]["guarded_worlds"] == 27
    assert rows[4]["guarded_worlds"] == 2401
    assert rows[4]["total_worlds"] == 4096
    for n, row in rows.items():
        assert row["guarded_singleton_rc_violations"] == 0
        assert row["rc_equals_predecessor_closed_mismatches"] == 0
        assert row["minimal_cores_equal_source_sccs_mismatches"] == 0
        assert row["full_md_equals_guard_condensation_height_mismatches"] == 0
        assert row["guarded_max_md"] == n - 2
        assert row["guarded_worlds_with_no_rc"] == 0


def test_factorial_exhaustive_committed_all_profiles():
    with open(os.path.join(HERE, "data", "d6_results.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    by_k = {row["k"]: row for row in data["factorial_exhaustive"]}
    assert by_k[1]["worlds"] == 4
    assert by_k[2]["worlds"] == 16
    assert by_k[3]["worlds"] == 64
    assert by_k[2]["md_sed_combination_counts"] == {
        "1,1": 4,
        "1,2": 4,
        "2,1": 4,
        "2,2": 4,
    }
    for row in by_k.values():
        assert row["full_rc_failures"] == 0
        assert row["md_formula_mismatches"] == 0
        assert row["sed_formula_mismatches"] == 0


def test_three_mode_exhaustive_and_minimal_core():
    with open(os.path.join(HERE, "data", "d6_results.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    by_k = {row["k"]: row for row in data["three_mode_exhaustive"]}
    assert by_k[2]["worlds"] == 36
    assert by_k[2]["rc_true"] == 16
    assert by_k[2]["rc_false"] == 20
    assert by_k[3]["worlds"] == 216
    assert by_k[3]["rc_true"] == 64
    assert by_k[3]["rc_false"] == 152
    for row in by_k.values():
        assert row["rc_equals_no_none_mode_mismatches"] == 0


def test_d3_consistency():
    for k in range(1, 5):
        c = d3_binary_chain(k)
        f = d3_binary_fork(k)
        assert c.md((1 << c.n) - 1) == k
        assert f.md((1 << f.n) - 1) == 1
        assert sum(c.rc(m) for m in range(1, 1 << c.n)) == k + 1
        assert sum(f.rc(m) for m in range(1, 1 << f.n)) == 2 ** k


def test_study_check_command():
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "d6_study.py"), "--check"],
        cwd=HERE,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 0, proc.stderr
    assert "d6_study --check PASS" in proc.stdout


def test_validator_accepts_committed_json():
    from d6_verify import validate

    with open(os.path.join(HERE, "data", "d6_results.json"), "r", encoding="utf-8") as f:
        data = json.load(f)
    validate(data)
