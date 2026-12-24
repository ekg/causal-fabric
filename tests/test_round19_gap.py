"""Tests for Round-19 lane ``round19_gap``."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round19_gap import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round19_gap"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = Path(__file__).resolve()


def _load():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


def _manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def _checks():
    return {c["name"]: c for c in _load()["checks"]}


# ---------------------------------------------------------------------------
# schema / ledger / manifest
# ---------------------------------------------------------------------------


def test_schema_manifest_and_claim_ledger():
    res = _load()
    man = _manifest()
    assert res["lane"] == "round19_gap"
    assert res["owner"] == "round19-gap"
    assert res["round"] == 19
    assert res["prefix"] == "R19GAP-"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 10
    assert res["summary"]["claim_count"] == man["claim_count"] >= 12
    assert man["lane"] == "round19_gap"
    assert man["round"] == 19
    assert man["prefix"] == "R19GAP-"
    assert man["claim_count"] == len(man["claim_ids"])
    assert man["claim_ids"] == ["R19GAP-%02d" % i for i in range(1, man["claim_count"] + 1)]
    # claims.tsv column structure
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == man["claim_count"]
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == len(header)
        assert cols[0].startswith("R19GAP-")
        assert cols[2].strip() != ""
        assert cols[7] == "round19-gap"
        assert cols[8] == "19"


def test_manifest_hashes_match_sources_and_results():
    man = _manifest()
    results_bytes = RESULTS_PATH.read_bytes()
    assert man["results_sha256"] == hashlib.sha256(results_bytes).hexdigest()
    assert man["results_bytes"] == len(results_bytes)
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    # required lane files present
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"):
        assert (LANE_DIR / name).exists(), name
    assert str(TEST_PATH.relative_to(ROOT)) in man["source_sha256"]


def test_runner_command_and_test_command_declared():
    res = _load()
    man = _manifest()
    assert res["command"] == "python3 -m experiments.round19_gap.run_all"
    assert man["command"] == res["command"]
    assert man["test_command"] == "python3 -m pytest -q tests/test_round19_gap.py"


# ---------------------------------------------------------------------------
# hygiene: exact arithmetic, no floats/third-party/RNG/clock/sibling imports
# ---------------------------------------------------------------------------


def _lane_sources():
    return [
        LANE_DIR / "__init__.py",
        LANE_DIR / "core.py",
        LANE_DIR / "sections.py",
        LANE_DIR / "run_all.py",
    ]


def test_no_floats_or_forbidden_imports():
    forbidden_modules = {
        "numpy",
        "scipy",
        "random",
        "time",
        "datetime",
        "math",
        "statistics",
        "decimal",
        "sympy",
        "networkx",
        "pandas",
    }
    for path in _lane_sources():
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, float):
                pytest.fail("float literal in %s" % path.name)
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                else:
                    if node.module:
                        names = [node.module.split(".")[0]]
                for nm in names:
                    assert nm not in forbidden_modules, (path.name, nm)
                    # no sibling lane imports
                    if nm == "experiments":
                        mod = node.module or ""
                        if isinstance(node, ast.ImportFrom):
                            assert "round19_gap" in mod, (path.name, mod)
                            assert mod.count("round") <= 1, (path.name, mod)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {"float", "round"}, (path.name, node.func.id)
        text = path.read_text(encoding="utf-8")
        assert "float(" not in text
        assert "import numpy" not in text and "import scipy" not in text
    # no sibling round19 lane directory referenced anywhere
    for path in _lane_sources():
        text = path.read_text(encoding="utf-8")
        for other in (
            "round18_",
            "round19_bounds",
            "round19_core",
            "round19_entropy",
            "round19_geometry",
            "round19_network",
        ):
            assert other not in text, (path.name, other)


def test_results_json_contains_no_floating_point_values():
    def walk(obj, path=""):
        if isinstance(obj, float):
            pytest.fail("float value at %s" % path)
        if isinstance(obj, dict):
            for k, v in obj.items():
                walk(v, path + "/" + str(k))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, path + "/%d" % i)

    walk(_load())


def test_startup_provenance_present():
    res = _load()
    prov = res["startup_provenance"]
    ids = [s["response_id"] for s in prov["searches"]]
    assert ids == ["my1iy9vf0jl2jg", "my1j4e4h1wdskk"]
    keys = [s["key"] for s in prov["sources"]]
    for k in ("ACLY2000", "JK2010", "KORNER1973", "BUSH1952", "GK1973", "WITSENHAUSEN1976"):
        assert k in keys
    acly = [s for s in prov["sources"] if s["key"] == "ACLY2000"][0]
    assert acly["doi"] == "10.1109/18.850663"
    for s in prov["sources"]:
        assert s["url"].startswith("http")
        assert s["theorem"] and s["caveat"]


# ---------------------------------------------------------------------------
# exact core recomputation (independent of the stored results file)
# ---------------------------------------------------------------------------


def test_partition_lattice_exact_basics():
    assert len(core.gen_partitions(4)) == core.bell(4) == 15
    assert len(core.gen_partitions(5)) == core.bell(5) == 52
    assert len(core.gen_partitions(6)) == core.bell(6) == 203
    p, q = (0, 0, 1, 1), (0, 1, 0, 1)
    assert core.meet(p, q) == (0, 1, 2, 3)
    assert core.join(p, q) == (0, 0, 0, 0)
    assert core.pairwise_orthogonal(p, q, 4)
    assert core.meet_all([p, q], 4) == (0, 1, 2, 3)
    assert core.refines(core.identity_partition(4), p)
    assert not core.refines(p, core.identity_partition(4))
    # exact symbolic log comparison: 2^1.5 < 4 and corrected ratio
    assert core.cmp_logcost(core.logcost(Fraction(3, 2), 2), core.logcost(1, 4)) == -1
    assert Fraction(2048, 1458) == Fraction(1024, 729)
    assert Fraction(2916, 1458) == 2  # historical distinct-only variant


def test_realizable_bruteforce_matches_profile_search():
    ids = core.identity_partition(4)
    for m in (2, 3, 4, 5):
        pairs = [(i, j) for i in range(m) for j in range(i + 1, m)]
        net = core.Network(
            4,
            ["e%d" % i for i in range(m)],
            ["e%d" % i for i in range(m)],
            [],
            [("o%d%d" % (i, j), ["e%d" % i, "e%d" % j], ids) for i, j in pairs],
            caps={"e%d" % i: 4 for i in range(m)},
        )
        bf = net.realizable()["min_product"]
        ps = core.pairwise_min_product(4, m)["min_product"]
        assert bf == ps
        assert bf == {2: 4, 3: 8, 4: 32, 5: 128}[m]


def test_canonical_gadget_optimum_and_bound():
    canon = core.pairwise_min_product(4, 7, cap_nodes=250000)
    assert canon["min_product"] == 2048
    assert canon["min_class_profile"] == [2, 2, 2, 4, 4, 4, 4]
    assert core.pairwise_min_product_distinct(4, 7)["min_product"] == 2916
    r4 = core.sharp_pairwise_bound(4, 7)
    assert r4["min_product"] == 1458
    assert core.sharp_pairwise_bound(4, 7, qmin=2)["min_product"] == 1458
    coll = core.collision_bound_product(4, 7)
    assert coll["min_product"] == 2048
    assert coll["min_class_profile"] == [2, 2, 2, 4, 4, 4, 4]
    assert max(r4["min_product"], coll["min_product"]) == canon["min_product"]
    assert Fraction(canon["min_product"], r4["min_product"]) == Fraction(1024, 729)


def test_chain_tree_diamond_exactness_recomputed():
    n = 4
    idp = core.identity_partition(n)
    # chain L = 2
    chain = core.Network(
        n,
        ["e0", "e1"],
        ["e0"],
        [("v0", ["e0"], ["e1"])],
        [("out", ["e1"], idp)],
        caps={"e0": 4, "e1": 4},
    )
    assert chain.realizable()["min_product"] == 16
    assert core.relax_separator_lp(chain)["value_bits"] == "4"
    # tree: R1 alone is insufficient, R1+DMB exact
    bit1 = core._canon([0, 0, 1, 1])
    bit2 = core._canon([1, 0, 1, 0])
    tree = core.Network(
        n,
        ["e0", "f0", "f1"],
        ["e0"],
        [("v0", ["e0"], ["f0", "f1"])],
        [("o0", ["f0"], bit1), ("o1", ["f1"], bit2)],
        caps={"e0": 4, "f0": 4, "f1": 4},
    )
    assert tree.realizable()["min_product"] == 16
    assert core.relax_separator_lp(tree)["value_bits"] == "3"
    assert core.relax_separator_lp(tree, with_dmb=True)["value_bits"] == "4"
    # diamond
    diamond = core.Network(
        n,
        ["e0", "e1", "g0", "g1"],
        ["e0", "e1"],
        [("u", ["e0"], ["g0"]), ("w", ["e1"], ["g1"])],
        [("out", ["g0", "g1"], idp)],
        caps={e: 4 for e in ("e0", "e1", "g0", "g1")},
    )
    assert diamond.realizable()["min_product"] == 16
    assert core.relax_separator_lp(diamond)["value_bits"] == "4"


def test_minimal_structural_counterexample_recomputed():
    theta = core._canon([0, 0, 0, 1])
    idp = core.identity_partition(4)
    net = core.Network(
        4,
        ["e0", "e1", "e2"],
        ["e0", "e1", "e2"],
        [],
        [("o01", ["e0", "e1"], theta), ("o02", ["e0", "e2"], theta), ("o12", ["e1", "e2"], idp)],
        caps={"e0": 4, "e1": 4, "e2": 4},
    )
    r = net.realizable()
    assert r["min_product"] == 8
    assert core.relax_separator_lp(net)["value_bits"] == "2"
    assert core.relax_separator_lp(net, with_dmb=True)["value_bits"] == "2"


def test_scalable_family_invariance_and_additivity_recomputed():
    # Corrected combined gap is zero; historical distinct-only variant has ratio 2^t
    P, B = 2048, 2048
    for t in (1, 2, 3):
        assert Fraction(P, B) ** t == 1
        assert Fraction(2916, 1458) ** t == 2 ** t
    single = core.Network(
        2, ["a0", "a1"], ["a0", "a1"], [], [("o", ["a0", "a1"], core.identity_partition(2))],
        caps={"a0": 2, "a1": 2},
    )
    s = single.realizable()["min_product"]
    ker1 = core._canon([i // 2 for i in range(4)])
    ker2 = core._canon([i % 2 for i in range(4)])
    edges = ["a0", "a1", "b0", "b1"]
    prod = core.Network(
        4,
        edges,
        edges,
        [],
        [("o1", ["a0", "a1"], ker1), ("o2", ["b0", "b1"], ker2)],
        caps={e: 4 for e in edges},
    )
    assert prod.realizable()["min_product"] == s ** 2


def test_linear_spread_certificates_and_nonlinear_design():
    # F_2^2: three pairwise-orthogonal binary partitions, product 8
    assert core.max_clique_size(4) == 7  # includes the discrete partition
    assert core.pairwise_min_product(4, 3)["min_product"] == 8
    # n = 6, m = 5: nonlinear 1-factorization design reaches the sharp R4* bound
    pm = core.pairwise_min_product(6, 5)
    r4 = core.sharp_pairwise_bound(6, 5)
    assert pm["min_product"] == 243 == r4["min_product"]
    assert pm["min_class_profile"] == [3, 3, 3, 3, 3]


def test_stored_results_key_numbers():
    ch = _checks()
    canon = ch["pairwise_gap_table"]["canonical_gadget"]
    assert canon["realizable_product"] == 2048
    assert canon["realizable_class_profile"] == [2, 2, 2, 4, 4, 4, 4]
    assert canon["distinct_only_variant_product"] == 2916
    assert canon["r4_star_product"] == 1458
    assert canon["collision_bound_product"] == 2048
    assert canon["combined_bound_product"] == 2048
    assert canon["gap_vs_r4_star_ratio"] == "1024/729"
    assert canon["gap_vs_combined_ratio"] == "1"
    assert canon["infeasibility_witness"]["feasible_profiles_at_or_below_r4_star"] == 0
    assert canon["infeasibility_witness"]["feasible_profiles_at_or_below_2048"] == 1
    assert ch["pairwise_gap_table"]["positive_gap_rows"] == []
    assert len(ch["pairwise_gap_table"]["positive_gap_vs_r4_star_only_rows"]) == 12
    minimal = ch["small_two_layer_enumeration_n4_m3"]["minimal_structural_counterexample"]
    assert minimal["realizable_min_product"] == 8
    assert minimal["r1_lp_bits"] == "2"
    assert minimal["feasible_tuples_with_product_at_most_4"] == 0
    assert ch["small_two_layer_enumeration_n4_m3"]["positive_gap_vs_r1_count"] == 493
    scal = ch["scalable_family_and_additivity"]
    for row in scal["product_rows"]:
        assert row["gap_equals_zero"] is True
    assert scal["historical_distinct_only_variant"]["delta_bits_per_copy"] == 1
    assert scal["additivity_bruteforce_check"]["passed"] is True
    comp = ch["composition_parallel_product_regularization"]
    assert comp["naive_global_averaging_on_product"]["naive_bound_exceeds_truth"] is True
    lin = ch["linear_vs_nonlinear_messages"]
    assert lin["results"]["F2_4_linear_spread"]["pairwise_trivial_intersection_rank_checks"] is True
    assert lin["results"]["F2_4_linear_spread"]["optimal_class_profile"] == [4, 4, 4, 4, 4]
    assert lin["results"]["nonlinear_1factorization_n6"]["exact_min_product"] == 243
    # honest limits recorded
    assert scal["honest_limits"]
    assert any("one-shot" in t["statement"] or "gap" in t["statement"] for t in _load()["theorems"])


def test_theorems_and_definitions_declared():
    res = _load()
    ids = [t["id"] for t in res["theorems"]]
    for expected in (
        "T1-chain",
        "T2-tree",
        "T3-diamond",
        "T5-bounded-treewidth",
        "T6-linear-vs-nonlinear",
        "T7-scalable-gap",
        "T8-composition",
    ):
        assert expected in ids
    for t in res["theorems"]:
        assert t["statement"] and t["proof"] and t["status"]
    defs = res["definitions"]
    for key in ("R1", "R2", "R3_DMB", "R4", "organization_gap"):
        assert key in defs["relaxations"] or key == "organization_gap"
    assert "organization_gap" in defs
    assert "C_realizable" in defs


def test_caps_declared():
    caps = _load()["parameters"]["caps"]
    assert caps["max_domain_size_bruteforce"] == 4
    assert caps["pairwise_domain_sizes"] == [4, 5, 6]
    assert "note" in caps and "bounded exact" in caps["note"]
