"""Tests for Round-20 lane ``round20_graph`` (four-state graph-partition model)."""

from __future__ import annotations

import ast
import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest

from experiments.round20_graph import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_graph"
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
    assert res["lane"] == "round20_graph"
    assert res["owner"] == "round20-graph"
    assert res["round"] == 20
    assert res["prefix"] == "R20GRAPH-"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 12
    assert res["summary"]["claim_count"] == man["claim_count"] == 16
    assert man["lane"] == "round20_graph"
    assert man["round"] == 20
    assert man["prefix"] == "R20GRAPH-"
    assert man["claim_count"] == len(man["claim_ids"])
    assert man["claim_ids"] == ["R20GRAPH-%02d" % i for i in range(1, 17)]
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == man["claim_count"]
    allowed_status = {
        "proved", "independently reproduced", "numerically supported",
        "conjectural", "refuted",
    }
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == len(header)
        assert cols[0].startswith("R20GRAPH-")
        status = cols[2].strip()
        assert status.split(" ")[0] in allowed_status or status.startswith("proved"), cols[0]
        assert cols[7] == "round20-graph"
        assert cols[8] == "20"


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
    assert res["command"] == "python3 -m experiments.round20_graph.run_all"
    assert man["command"] == res["command"]
    assert man["test_command"] == "python3 -m pytest -q tests/test_round20_graph.py"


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
        "numpy", "scipy", "random", "time", "datetime", "math",
        "statistics", "decimal", "sympy", "networkx", "pandas",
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
                        if isinstance(node, ast.ImportFrom):
                            assert "round20_graph" in mod, (path.name, mod)
                            assert mod.count("round") <= 1, (path.name, mod)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {"float", "round"}, (path.name, node.func.id)
        text = path.read_text(encoding="utf-8")
        assert "float(" not in text
        assert "import numpy" not in text and "import scipy" not in text
    # no sibling lane directory referenced anywhere in the lane sources
    for path in _lane_sources():
        text = path.read_text(encoding="utf-8")
        for other in ("round19_", "round18_", "round17_", "experiments.round19"):
            assert other not in text, (path.name, other)


def test_results_json_contains_no_floating_point_values():
    def walk(obj):
        if isinstance(obj, float):
            pytest.fail("float value in results.json")
        if isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)

    walk(_load())


def test_startup_provenance_present():
    res = _load()
    prov = res["startup_provenance"]
    assert prov["searches"] == []
    assert "no live web-search tool" in prov["method"]
    keys = [s["key"] for s in prov["sources"]]
    for k in ("LPS1988", "HOFFMAN1970", "FRIEDMAN2008", "ERDOS1959", "BUSH1952"):
        assert k in keys
    for s in prov["sources"]:
        assert s["authors"] and s["title"] and s["venue"]
        assert s["theorem"] and s["caveat"]


# ---------------------------------------------------------------------------
# exact core recomputation
# ---------------------------------------------------------------------------

def test_collision_catalog_exact():
    assert len(core.MASK_LIST) == 15
    assert len(core.BALANCED_BINARY_MASKS) == 3
    assert len(core.UNBALANCED_BINARY_MASKS) == 4
    assert len(core.SINGLETON_MASKS) == 6
    # three matchings partition the six pairs
    union = 0
    for m in core.BALANCED_BINARY_MASKS:
        union |= m
    assert union == 63
    # meet(pi,sigma)=discrete iff collisions disjoint, checked on all 15x15 pairs
    parts = [core.RGS_OF_MASK[m] for m in core.MASK_LIST]
    for i, m1 in enumerate(core.MASK_LIST):
        for j, m2 in enumerate(core.MASK_LIST):
            assert core.meet_is_discrete_masks(m1, m2) == core.meet_is_discrete_parts(
                parts[i], parts[j]
            )
    # no strict pointwise dominated partition pairs
    for m in core.MASK_LIST:
        for x in core.MASK_LIST:
            if x != m and core.Q_OF_MASK[x] <= core.Q_OF_MASK[m]:
                assert (x & m) != x
    # compatibility counts per representative kind
    reps = {}
    for kind in core.KIND_ORDER:
        m = [x for x in core.MASK_LIST if core.KIND_OF_MASK[x] == kind][0]
        reps[kind] = sum(1 for x in core.MASK_LIST if (m & x) == 0)
    assert reps == {
        "constant": 1,
        "discrete": 15,
        "singleton_pair": 10,
        "balanced_binary": 7,
        "unbalanced_binary": 4,
    }


def test_binary_cap_iff_three_colorable():
    for H in (
        core.complete_graph(2), core.complete_graph(3), core.complete_graph(4),
        core.complete_graph(5), core.cycle_graph(5), core.cycle_graph(6),
        core.star_graph(3), core.wheel5_graph(), core.petersen_graph(),
        core.groetzsch_graph(),
    ):
        bcap = core.binary_cap_result(H)
        assert bcap["feasible"] == core.is_3_colorable(H)
        if bcap["feasible"]:
            assert bcap["min_product"] == (1 << len(H.nonisolated()))
    k3 = core.binary_cap_result(core.complete_graph(3))
    assert k3["min_product"] == 8
    assert not core.binary_cap_result(core.complete_graph(4))["feasible"]
    # exhaustive n <= 4
    for n in range(1, 5):
        for H in core.unlabeled_graphs(n):
            assert core.binary_cap_result(H)["feasible"] == core.is_3_colorable(H)


def test_collision_inequality_and_cost_exactness():
    K4 = core.complete_graph(4)
    res = core.exact_graph_costs(K4)
    assert res["min_product"] == 32 and res["min_ceiling"] == 5
    a = res["log_assignment"]
    assert all(core.meet_is_discrete_masks(a[u], a[v]) for u, v in K4.edges)
    assert sum(core.A_OF_Q4[core.Q_OF_MASK[m]] for m in a) == 6
    assert core.independence_number(K4) == 1
    # star K1,3: unrestricted 2 bits vs binary cap 4 bits
    star = core.star_graph(3)
    assert core.exact_graph_costs(star)["min_product"] == 4
    assert core.binary_cap_result(star)["min_product"] == 16
    # named exact values
    expected = {
        "K2": 4, "K3": 8, "K4": 32, "K5": 128, "K6": 512, "K7": 2048,
        "W5": 128, "triangular_prism": 64, "Petersen": 1024, "Groetzsch": 4096,
    }
    named = dict(core.named_graph_catalog())
    for name, prod in expected.items():
        r = core.exact_graph_costs(named[name], cap_nodes=600000)
        assert not r["capped"]
        assert r["min_product"] == prod, name
    assert core.exact_graph_costs(named["W5"], cap_nodes=600000)["min_ceiling"] == 7
    assert core.exact_graph_costs(named["Groetzsch"], cap_nodes=600000)["min_ceiling"] == 12


def test_profile_relaxation_closed_form():
    for N in range(0, 8):
        for alpha in range(0, N + 1):
            E = core.profile_exponent_closed_form(N, alpha)
            for mode in ("log", "ceil"):
                r = core.profile_relaxation(N, alpha, cost_mode=mode)
                assert r["closed_form_attained"]
                assert r["min_value"] == ((1 << E) if mode == "log" else E)
    assert core.profile_exponent_closed_form(6, 2) == 6   # 3alpha=6 -> 12-6
    assert core.profile_exponent_closed_form(6, 1) == 9   # 2N-3alpha
    assert core.profile_exponent_closed_form(6, 3) == 5   # ceil(9/2)
    r = core.profile_relaxation_b(6, 2, 2, cost_mode="log")
    assert r["min_value"] == (1 << 6)


def test_candidate_2N_minus_3alpha_is_lower_not_upper():
    # K2: candidate 1, exact product 4 -> lower bound holds, upper reading fails
    K2 = core.complete_graph(2)
    assert 2 * 2 - 3 * core.independence_number(K2) == 1
    assert core.exact_graph_costs(K2)["min_product"] == 4
    # K4: candidate 5 = exact 2^5
    K4 = core.complete_graph(4)
    assert 2 * 4 - 3 * core.independence_number(K4) == 5
    assert core.exact_graph_costs(K4)["min_product"] == (1 << 5)
    # C6: candidate 3 < profile E=5 < exact 6 bits
    C6 = core.cycle_graph(6)
    assert 2 * 6 - 3 * core.independence_number(C6) == 3
    assert core.profile_exponent_closed_form(6, 3) == 5
    assert core.exact_graph_costs(C6)["min_ceiling"] == 6
    # all catalog graphs satisfy the lower bound
    for n in range(1, 6):
        for H in core.unlabeled_graphs(n):
            active = H.nonisolated()
            Hact, _ = core.induced_subgraph(H, active) if active else (core.Graph(0, []), ())
            alpha_act = core.independence_number(Hact) if active else 0
            cand = 2 * len(active) - 3 * alpha_act
            costs = core.exact_graph_costs(H, cap_nodes=200000)
            if cand > 0:
                assert costs["min_product"] >= (1 << cand), (n, H.edges, cand)


def test_unbalanced_exclusion_and_weighted_bound():
    # unbalanced partitions never strictly improve the exact minimum here
    named = dict(core.named_graph_catalog())
    for name in ("K6", "W5", "triangular_prism", "star_K1_3"):
        H = named[name]
        full = core.exact_graph_costs(H, cap_nodes=600000)
        for mode in ("log", "ceil"):
            noun = core.exact_min_assignment(
                H, mode, allowed_masks=core.NO_UNBALANCED_MASKS, cap_nodes=600000
            )
            key = "min_product" if mode == "log" else "min_ceiling"
            assert full[key] == noun[key]
    # weighted bound K4 weights (1,2,3,4)
    K4 = core.complete_graph(4)
    w = (1, 2, 3, 4)
    rlog = core.exact_min_assignment(K4, "log", weights=w, cap_nodes=200000)
    rceil = core.exact_min_assignment(K4, "ceil", weights=w, cap_nodes=200000)
    alpha_w = core.independence_number(K4, w)
    exp = 2 * sum(w) - 3 * alpha_w
    assert alpha_w == 4 and exp == 8
    assert rlog["min_product"] == 2048 and rlog["min_product"] >= (1 << exp)
    assert rceil["min_ceiling"] == 11 and rceil["min_ceiling"] >= exp


def test_high_girth_local_forest_and_finite_examples():
    petersen = core.petersen_graph()
    assert core.girth(petersen) == 5
    assert core.independence_number(petersen) == 4
    for mask in range(1 << petersen.n):
        size = mask.bit_count()
        if size == 0 or size >= 5:
            continue
        verts = [v for v in range(petersen.n) if (mask >> v) & 1]
        HS, _ = core.induced_subgraph(petersen, verts)
        assert core.is_forest(HS)
        if size <= 3:
            bcap = core.binary_cap_result(HS)
            assert bcap["feasible"]
            assert bcap["min_product"] == (1 << len(HS.nonisolated()))
            assert bcap["min_product"] <= (1 << size)
    heawood = core.heawood_graph()
    assert core.girth(heawood) == 6
    assert core.independence_number(heawood) == 7
    assert core.chromatic_number(heawood) == 2
    assert core.binary_cap_result(heawood)["min_product"] == (1 << 14)


def test_b2_gf_projective_and_t_copy_bounds():
    # coordinate partitions
    for b in (2, 3, 4):
        rows, cols = core.row_column_partitions(b)
        ok, _, counts = core.pairwise_meet_discrete([rows, cols], b * b)
        assert ok and counts == [b, b]
    # collision constants
    info2 = core.best_collision_constant_b(2)
    info4 = core.best_collision_constant_b(4)
    assert (info2["q"], info2["a"], info2["K"]) == (2, 2, 3)
    assert (info4["q"], info4["a"], info4["K"]) == (8, 8, 15)
    # GF(2^t) directions for t=1,2,3
    for t in (1, 2, 3):
        assert core.gf_is_field(t)
        parts = core.gf_projective_direction_partitions(t)
        q = 1 << t
        ok, _, counts = core.pairwise_meet_discrete(parts, q * q)
        assert ok and len(parts) == q + 1 and set(counts) == {q}
        if t == 1:
            masks = {core.collision_mask_of_partition(p) for p in parts}
            assert masks == set(core.BALANCED_BINARY_MASKS)
    # t=2 (b=4) exact clique values and open intervals
    assert core.profile_relaxation_b(4, 4, 1, cost_mode="log")["min_value"] == 144
    assert core.profile_relaxation_b(5, 4, 1, cost_mode="log")["min_value"] == 1024
    assert core.profile_relaxation_b(6, 4, 1, cost_mode="log")["min_value"] == 10000
    assert core.profile_relaxation_b(7, 4, 1, cost_mode="log")["min_value"] == 108000
    # fpm bound at b=2: P*(H) >= 2^N
    for H in (core.complete_graph(3), core.complete_graph(4), core.cycle_graph(4),
              core.petersen_graph()):
        assert core.fractional_perfect_matching_exists(H) == core.fpm_criterion(H)
        assert core.exact_graph_costs(H, cap_nodes=600000)["min_product"] >= (1 << H.n)
    assert not core.fpm_criterion(core.star_graph(3))
