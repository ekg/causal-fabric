"""Tests for Round-20 lane ``round20_graph_theory``."""

from __future__ import annotations

import ast
import hashlib
import json
from itertools import combinations
from pathlib import Path

import pytest

from experiments.round20_graph_theory import core, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_graph_theory"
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
    assert res["lane"] == "round20_graph_theory"
    assert res["owner"] == "round20-graph-theory"
    assert res["round"] == 20
    assert res["prefix"] == "R20GT-"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 11
    assert res["summary"]["claim_count"] == man["claim_count"] == 15
    assert man["lane"] == "round20_graph_theory"
    assert man["round"] == 20
    assert man["prefix"] == "R20GT-"
    assert man["claim_count"] == len(man["claim_ids"]) == 15
    assert man["claim_ids"] == ["R20GT-%02d" % i for i in range(1, 16)]
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == man["claim_count"]
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == len(header) == 9
        assert cols[0].startswith("R20GT-")
        assert cols[2].strip() != ""
        assert cols[7] == "round20-graph-theory"
        assert cols[8] == "20"
    statuses = {ln.split("\t")[2] for ln in lines[1:]}
    assert "proved" in statuses
    assert "refuted" in statuses
    assert "conjectural" in statuses


def test_manifest_hashes_match_sources_and_results():
    man = _manifest()
    results_bytes = RESULTS_PATH.read_bytes()
    assert man["results_sha256"] == hashlib.sha256(results_bytes).hexdigest()
    assert man["results_bytes"] == len(results_bytes)
    for rel, digest in man["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == digest, rel
    for name in ("__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"):
        assert (LANE_DIR / name).exists(), name
    assert str(TEST_PATH.relative_to(ROOT)) in man["source_sha256"]


def test_runner_command_and_test_command_declared():
    res = _load()
    man = _manifest()
    assert res["command"] == "python3 -m experiments.round20_graph_theory.run_all"
    assert man["command"] == res["command"]
    assert man["test_command"] == "python3 -m pytest -q tests/test_round20_graph_theory.py"


def test_check_names_present():
    names = [c["name"] for c in _load()["checks"]]
    assert names == [
        "partition_collision_catalogue",
        "weighted_inequality_and_alpha_bound",
        "collision_budget_relaxation",
        "exact_cost_theorems",
        "exhaustive_small_graph_atlas",
        "binary_cap_three_coloring_equivalence",
        "homomorphism_and_covering_array",
        "dual_algorithmic_solvers",
        "adversarial_edge_cases",
        "groetzsch_mycielski_local_global",
        "contract_caps_and_scope",
    ]
    for c in _load()["checks"]:
        assert c["passed"] is True
        assert c["error"] is None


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
                    if nm == "experiments":
                        mod = node.module or ""
                        assert "round20_graph_theory" in mod, (path.name, mod)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {"float", "round"}, (path.name, node.func.id)
        text = path.read_text(encoding="utf-8")
        assert "float(" not in text
        assert "import numpy" not in text and "import scipy" not in text
        for other in ("round19_", "round18_", "round17_"):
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


def test_exact_arithmetic_contract_and_provenance():
    res = _load()
    assert res["parameters"]["no_floating_point"] is True
    assert res["parameters"]["no_randomness"] is True
    assert res["parameters"]["no_sibling_imports"] is True
    assert res["provenance"]["starting_snapshot"] == "2fa96cc"
    assert "No external" in res["provenance"]["external_retrieval"]
    assert res["definitions"]["exact_arithmetic"].find("No floats") >= 0
    assert len(res["theorems"]) == 16
    statuses = {t["status"] for t in res["theorems"]}
    assert {"proved", "partially refuted", "open", "conjectural"} <= statuses


# ---------------------------------------------------------------------------
# exact core recomputation (independent of stored results values)
# ---------------------------------------------------------------------------


def test_partition_collision_catalogue_exact():
    assert len(core.STATES) == 15
    counts = {}
    for st in core.STATES:
        counts[st["type"]] = counts.get(st["type"], 0) + 1
    assert counts == {
        "constant": 1,
        "unbalanced_binary": 4,
        "balanced_binary": 3,
        "ternary": 6,
        "discrete": 1,
    }
    assert len(core.ALL_PAIRS) == 6
    covered = {p for m in core.MATCHINGS for p in m}
    assert covered == set(core.ALL_PAIRS)
    balanced = {core.STATES[i]["collisions"] for i in core.TYPE_INDICES["balanced_binary"]}
    assert balanced == {tuple(tuple(p) for p in m) for m in core.MATCHINGS}
    # pointwise inequality and equality types
    eq_types = []
    for st in core.STATES:
        lhs = st["q"] * st["q"] * (1 << st["a"])
        assert lhs >= 16
        if lhs == 16:
            eq_types.append(st["type"])
    assert eq_types.count("balanced_binary") == 3
    assert eq_types.count("discrete") == 1
    assert set(eq_types) == {"balanced_binary", "discrete"}
    # compatibility degrees and unique K6 clique
    cliques = core.non_discrete_cliques()
    assert len(cliques) == 157
    assert max(len(c) for c in cliques) == 6
    assert [c for c in cliques if len(c) == 6] == [core.TYPE_INDICES["ternary"]]
    # q <= 2 target is K3 + 5 isolates
    q2 = [s for s in range(15) if core.STATES[s]["q"] <= 2]
    assert len(q2) == 8
    balanced_idx = set(core.TYPE_INDICES["balanced_binary"])
    for a, b in combinations(balanced_idx, 2):
        assert core.COMPAT[a][b]
    for s in q2:
        if s not in balanced_idx:
            for t in q2:
                assert not core.COMPAT[s][t]


def test_weighted_alpha_bound_and_equality():
    k4 = core.complete_graph(4)
    assert core.branch_and_bound_solve(4, k4)["min_product"] == 32
    assert core.alpha_bound_bits(4, core.independence_number(4, k4)) == 5
    cond, witness = core.equality_condition_three_disjoint_max_independent_sets(4, k4)
    assert cond is True and witness is not None
    c4 = core.cycle_graph(4)
    assert core.branch_and_bound_solve(4, c4)["min_product"] == 16
    assert core.alpha_bound_bits(4, core.independence_number(4, c4)) == 2
    cond_c4, witness_c4 = core.equality_condition_three_disjoint_max_independent_sets(4, c4)
    assert cond_c4 is False and witness_c4 is None
    # K3 + K3 attains equality (m=6, alpha=2, bits 6, product 64)
    m, edges = core.disjoint_union([(3, core.complete_graph(3)), (3, core.complete_graph(3))])
    assert core.independence_number(m, edges) == 2
    assert core.branch_and_bound_solve(m, edges)["min_product"] == 64
    assert core.alpha_bound_bits(m, 2) == 6
    assert core.equality_condition_three_disjoint_max_independent_sets(m, edges)[0] is True
    # minimum compatible pair product is 4
    vals = [
        core.STATES[i]["q"] * core.STATES[j]["q"]
        for i in range(15)
        for j in range(15)
        if core.COMPAT[i][j]
    ]
    assert min(vals) == 4


def test_collision_budget_formula_and_c4_refutation():
    for m in range(1, 13):
        for alpha in range(1, m + 1):
            dp_best, argmins, _ = core.collision_budget_dp(m, alpha)
            assert dp_best == core.lb_collision_product_formula(m, alpha)
            bits = core.lb_collision_bits_formula(m, alpha)
            assert dp_best == 1 << bits
            assert bits >= core.alpha_bound_bits(m, alpha)
            assert all(prof[2] == 0 for prof in argmins)
    assert core.lb_collision_bits_formula(4, 2) == 3
    assert core.lb_collision_bits_formula(5, 2) == 5
    assert core.lb_collision_bits_formula(5, 3) == 3
    # C4 refutation
    c4 = core.cycle_graph(4)
    budget, argmins, _ = core.collision_budget_dp(4, 2)
    assert budget == 8 and argmins[0] == (1, 3, 0, 0)
    brute = core.bruteforce_realizable(4, c4, cap=60000)
    assert brute["min_product"] == 16
    # P5 also separates
    assert core.tree_dp_solve(5, core.path_graph(5))["min_product"] == 16
    assert core.collision_budget_dp(5, core.independence_number(5, core.path_graph(5)))[0] == 8


def test_exact_cost_formulas():
    # complete graphs
    assert core.optimal_complete_graph_product(1)["min_product"] == 1
    assert core.optimal_complete_graph_product(2)["min_product"] == 4
    for m in range(3, 10):
        assert core.optimal_complete_graph_product(m)["min_product"] == 1 << (2 * m - 3)
    assert core.optimal_complete_graph_product(7)["min_product"] == 2048
    # bipartite
    assert core.branch_and_bound_solve(5, core.complete_bipartite(2, 3))["min_product"] == 16
    assert core.branch_and_bound_solve(6, core.complete_bipartite(3, 3))["min_product"] == 64
    # cycles
    for m in range(3, 11):
        assert core.cycle_dp_solve(m)["min_product"] == 1 << m
    # paths
    for m in range(1, 9):
        alpha = core.independence_number(m, core.path_graph(m))
        assert core.tree_dp_solve(m, core.path_graph(m))["min_product"] == 4 ** (m - alpha)
        assert 4 ** (m - alpha) == 4 ** (m // 2)
    # factorization
    m, edges = core.disjoint_union([(3, core.complete_graph(3)), (2, core.complete_graph(2))])
    assert core.branch_and_bound_solve(m, edges)["min_product"] == 8 * 4
    # atlas counts
    assert [len(core.all_unlabeled_graphs(m)) for m in range(1, 6)] == [1, 2, 4, 11, 34]


def test_binary_cap_three_colorability_and_costs():
    c5 = core.cycle_graph(5)
    assert core.k_colorable(5, c5, 3)["colorable"] is True
    frag = core.binary_cap_feasible(5, c5)
    assert frag["feasible"] is True
    assert core.product_for_assignment(frag["assignment"]) == 32
    k4 = core.complete_graph(4)
    assert core.k_colorable(4, k4, 3)["colorable"] is False
    assert core.binary_cap_feasible(4, k4)["feasible"] is False
    k23 = core.complete_bipartite(2, 3)
    assert core.k_colorable(5, k23, 3)["colorable"] is True
    frag_k23 = core.binary_cap_feasible(5, k23)
    assert frag_k23["feasible"] is True
    assert core.product_for_assignment(frag_k23["assignment"]) == 32
    assert core.branch_and_bound_solve(5, k23)["min_product"] == 16
    assert core.binary_cap_feasible(5, k23, allow_constant=False)["feasible"] is True
    # exhaustive small agreement m <= 3
    for m in range(1, 4):
        for edges in core.all_unlabeled_graphs(m):
            assert (
                core.k_colorable(m, edges, 3)["colorable"]
                == core.binary_cap_feasible(m, edges)["feasible"]
            )


def test_homomorphism_and_covering_array_basics():
    assert _checks()["homomorphism_and_covering_array"]["data"]["non_discrete_clique_count"] == 157
    balanced = core.TYPE_INDICES["balanced_binary"]
    rows = core.row_code(balanced, balanced)
    for i, j in combinations(range(3), 2):
        assert {(row[i], row[j]) for row in rows} == {(0, 0), (0, 1), (1, 0), (1, 1)}
    for r1, r2 in combinations(range(4), 2):
        assert sum(1 for c in range(3) if rows[r1][c] == rows[r2][c]) <= 1
    discrete = core.DISCRETE_INDEX
    k7 = (balanced[0], balanced[1], balanced[2], discrete, discrete, discrete, discrete)
    rows7 = core.row_code(k7, k7)
    for i, j in combinations(range(7), 2):
        assert len({(row[i], row[j]) for row in rows7}) == 4
    # hom count equals feasible count for a nontrivial graph
    edges = core.cycle_graph(4)
    brute = core.bruteforce_realizable(4, edges, cap=60000)
    assert brute["min_product"] == 16


def test_adversarial_edge_cases_recompute():
    # P3 unique constant-discrete-constant
    p3 = core.bruteforce_realizable(3, core.path_graph(3), cap=60000)
    assert p3["min_product"] == 4 and p3["optimal_count"] == 1
    profile = [core.STATES[s]["type"] for s in p3["optimal_assignments"][0]]
    assert profile == ["constant", "discrete", "constant"]
    # stars optimum 4; no-constant raises P3/star4/K23
    for leaves in range(1, 5):
        assert core.branch_and_bound_solve(leaves + 1, core.star_graph(leaves))["min_product"] == 4
    allowed = [s for s in range(15) if core.STATES[s]["type"] != "constant"]
    assert core.branch_and_bound_solve(3, core.path_graph(3), allowed_states=allowed)["min_product"] == 8
    assert (
        core.branch_and_bound_solve(5, core.complete_bipartite(2, 3), allowed_states=allowed)["min_product"]
        == 32
    )
    # isolates preserve P* and weaken alpha bound
    for t in range(5):
        parts = [(3, core.complete_graph(3))] + [(1, ()) for _ in range(t)]
        m, edges = core.disjoint_union(parts)
        assert core.branch_and_bound_solve(m, edges)["min_product"] == 8
        alpha = core.independence_number(m, edges)
        assert alpha == 1 + t
        assert core.alpha_bound_bits(m, alpha) == 3 - t
    # empty graphs
    for m in range(1, 6):
        res = core.branch_and_bound_solve(m, ())
        assert res["min_product"] == 1
        assert all(core.STATES[s]["type"] == "constant" for s in res["assignment"])
    # unbalanced: no q<=2 partner; feasible non-optimal K2 witness product 6
    unb = core.TYPE_INDICES["unbalanced_binary"][0]
    for s in range(15):
        if core.STATES[s]["q"] <= 2:
            assert not core.COMPAT[unb][s]
    tern = next(s for s in core.TYPE_INDICES["ternary"] if core.COMPAT[unb][s])
    assert core.product_for_assignment((unb, tern)) == 6
    assert core.edge_constraints_satisfied(core.complete_graph(2), (unb, tern))
    assert core.branch_and_bound_solve(2, core.complete_graph(2))["min_product"] == 4
    # relabel invariance
    base = core.path_graph(4)
    relabeled = core.permutation_relabel(4, base, (2, 0, 3, 1))
    assert (
        core.branch_and_bound_solve(4, base)["min_product"]
        == core.branch_and_bound_solve(4, relabeled)["min_product"]
    )


def test_groetzsch_and_mycielski_certificates():
    c5 = core.cycle_graph(5)
    assert core.girth_exact(5, c5) == 5
    m1, e1 = core.mycielski(5, c5)
    assert (m1, len(e1)) == (11, 20)
    assert core.is_connected(m1, e1)
    assert core.triangle_count(m1, e1) == 0
    assert core.girth_exact(m1, e1) == 4
    assert core.independence_number(m1, e1) == 5
    assert core.k_colorable(m1, e1, 3)["colorable"] is False
    assert core.k_colorable(m1, e1, 4)["colorable"] is True
    assert core.binary_cap_feasible(m1, e1)["feasible"] is False
    bb = core.branch_and_bound_solve(m1, e1, node_cap=2000000)
    assert bb["min_product"] == 4096 and bb["cap_hit"] is False
    assert core.alpha_bound_bits(11, 5) == 7
    assert core.lb_collision_bits_formula(11, 5) == 9
    assert all(core.induced_ball_is_tree(m1, e1, v, 1) for v in range(11))
    # at least one vertex-deleted subgraph and mu^2 cardinality checks
    kept = [u for u in range(11) if u != 0]
    remap = {u: i for i, u in enumerate(kept)}
    sub_edges = core.normalize_edges(10, [(remap[a], remap[b]) for a, b in e1 if a != 0 and b != 0])
    assert core.k_colorable(10, sub_edges, 3)["colorable"] is True
    m2, e2 = core.mycielski(m1, e1)
    assert (m2, len(e2)) == (23, 71)
    assert core.triangle_count(m2, e2) == 0
    assert core.k_colorable(m2, e2, 3)["colorable"] is False
    assert core.k_colorable(m2, e2, 4)["colorable"] is False
    assert core.k_colorable(m2, e2, 5)["colorable"] is True
    # girth-ball theorem on cycles
    for m in range(3, 8):
        edges = core.cycle_graph(m)
        g = core.girth_exact(m, edges)
        for r in range(1, 4):
            if 2 * r + 1 < g:
                assert all(core.induced_ball_is_tree(m, edges, v, r) for v in range(m))


def test_stored_check_values_spotcheck():
    checks = _checks()
    atlas = checks["exhaustive_small_graph_atlas"]["data"]
    assert atlas["total_rows"] == 52
    assert atlas["tight_alpha_count"] == 3
    assert atlas["unbalanced_free_differences"] == []
    assert atlas["equality_characterization_matches"] is True
    assert atlas["component_factorization_ok"] is True
    budget = checks["collision_budget_relaxation"]["data"]
    assert budget["C4_counterexample"]["budget_product"] == 8
    assert budget["C4_counterexample"]["exact_product"] == 16
    gro = checks["groetzsch_mycielski_local_global"]["data"]["mu1"]
    assert gro["exact_product"] == 4096
    assert gro["alpha_bound_bits"] == 7
    assert gro["collision_budget_bits"] == 9
    assert gro["vertex_deleted_all_3_colorable"] is True
