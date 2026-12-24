"""Tests for Round-20 lane ``round20_csp_hierarchy``."""

from __future__ import annotations

import ast
import hashlib
import json
from itertools import combinations
from pathlib import Path

import pytest

from experiments.round20_csp_hierarchy import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_csp_hierarchy"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
TEST_PATH = Path(__file__).resolve()

EQ = frozenset({(0, 0), (1, 1)})
NEQ = frozenset({(0, 1), (1, 0)})
EMPTY = frozenset()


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
    assert res["lane"] == "round20_csp_hierarchy"
    assert res["owner"] == "round20-csp-hierarchy"
    assert res["round"] == 20
    assert res["prefix"] == "R20CSP-"
    assert res["summary"]["all_checks_passed"] is True
    assert res["summary"]["failed_checks"] == []
    assert res["summary"]["check_count"] == len(res["checks"]) == 10
    assert res["summary"]["claim_count"] == man["claim_count"] >= 12
    assert man["lane"] == "round20_csp_hierarchy"
    assert man["round"] == 20
    assert man["prefix"] == "R20CSP-"
    assert man["claim_count"] == len(man["claim_ids"])
    assert man["claim_ids"] == ["R20CSP-%02d" % i for i in range(1, man["claim_count"] + 1)]
    lines = [ln for ln in CLAIMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    header = lines[0].split("\t")
    assert header[:3] == ["id", "claim", "status"]
    assert len(lines) - 1 == man["claim_count"]
    for ln in lines[1:]:
        cols = ln.split("\t")
        assert len(cols) == len(header)
        assert cols[0].startswith("R20CSP-")
        assert cols[2].strip() != ""
        assert cols[7] == "round20-csp-hierarchy"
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
    assert res["command"] == "python3 -m experiments.round20_csp_hierarchy.run_all"
    assert man["command"] == res["command"]
    assert man["test_command"] == "python3 -m pytest -q tests/test_round20_csp_hierarchy.py"
    assert run_all.LANE == "round20_csp_hierarchy"
    assert run_all.PREFIX == "R20CSP-"
    assert run_all.ROUND == 20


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
                        if node.module.startswith("experiments"):
                            assert "round20_csp_hierarchy" in node.module, (path.name, node.module)
                            assert node.module.count("round") <= 1, (path.name, node.module)
                for nm in names:
                    assert nm not in forbidden_modules, (path.name, nm)
                    assert nm != "experiments", (path.name, nm)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                assert node.func.id not in {"float", "round"}, (path.name, node.func.id)
        text = path.read_text(encoding="utf-8")
        assert "float(" not in text
        assert "import numpy" not in text and "import scipy" not in text
        # no sibling lane referenced anywhere in the lane code
        for other in ("round19_", "round18_", "round20_algebra", "round20_geometry"):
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


def test_caps_declared_explicitly():
    caps = _load()["parameters"]["caps"]
    assert caps["exhaustive_domain_size"] == 2
    assert caps["exhaustive_max_variables"] == 4
    assert caps["exhaustive_binary_scope_triples"] == 4096
    assert caps["decomposition_chain_families"] == 65536
    assert caps["affine_family_triples"] == 1728
    assert caps["partition_triples"] == 3375
    assert caps["holonomy_bijection_triples"] == 216
    assert "bounded exact enumerations certify only" in caps["note"]


def test_sources_ledger_has_caveats():
    res = _load()
    sources = res["sources"]
    keys = [s["key"] for s in sources]
    for expected in (
        "BFMY1983",
        "FREUDER1985",
        "DECHTER2003",
        "OXLEY2011",
        "ABRAMSKYBRANDENBURGER2011",
    ):
        assert expected in keys
    for s in sources:
        assert s["citation"] and s["theorem"] and s["used_for"] and s["caveat"]
    assert "not re-fetched" in json.dumps(sources) or "not fetched" in json.dumps(sources)


# ---------------------------------------------------------------------------
# exact core recomputation (independent of the stored results file)
# ---------------------------------------------------------------------------


def test_partition_lattice_exact_basics():
    assert [core.bell(i) for i in range(9)] == [1, 1, 2, 5, 15, 52, 203, 877, 4140]
    assert len(core.all_partitions(4)) == 15
    assert core.stirling2(4, 2) == 7
    p, q = core.canon([0, 0, 1, 1]), core.canon([0, 1, 0, 1])
    assert core.meet(p, q) == (0, 1, 2, 3)
    assert core.join(p, q) == (0, 0, 0, 0)
    assert core.refines(core.discrete(4), p)
    assert not core.refines(p, core.discrete(4))
    assert core.nclass(p) == 2
    # exact cost reporting without floating point
    assert core.cost_repr(2048) == {"product": 2048, "bits_exact": 11, "bits_symbolic": "11"}
    assert core.cost_repr(6)["bits_exact"] is None
    assert core.log_ratio_exact(2048, 1024)["bits_exact"] == 1
    assert core.log_ratio_exact(3, 4)["ratio"] == "3/4"


def test_join_tree_predicates_exact():
    assert core.is_tree(3, [(0, 1), (1, 2)])
    assert not core.is_tree(3, [(0, 1)])
    assert core.rip_holds([("a", "b"), ("b", "c")], [(0, 1)])
    assert core.join_trees([("a", "b"), ("b", "c")]) == [[(0, 1)]]
    assert core.join_trees([("a", "b"), ("b", "c"), ("a", "c")]) == []
    assert core.gyo_acyclic([("a", "b"), ("b", "c")])
    assert not core.gyo_acyclic([("a", "b"), ("b", "c"), ("a", "c")])
    assert core.gyo_acyclic([("a", "b")])
    assert core.hypergraph_treewidth(("a", "b", "c"), [("a", "b"), ("b", "c")])["treewidth"] == 1
    assert (
        core.hypergraph_treewidth(("a", "b", "c"), [("a", "b"), ("b", "c"), ("a", "c")])["treewidth"]
        == 2
    )


def test_join_tree_theorem_and_counterexample_recomputed():
    tri = sections._csp3(EQ, EQ, NEQ)
    assert tri.pairwise_overlap_consistent()["holds"] is True
    assert tri.marginal_consistent()["holds"] is False
    assert tri.solutions() == []
    assert tri.join_trees() == []
    assert tri.gyo_acyclic() is False
    assert tri.nve(1)["holds"] is True
    assert tri.nve(2)["holds"] is False
    # path join-tree instance
    path = sections._csp_path3(EQ, EQ)
    assert path.pairwise_overlap_consistent()["holds"] is True
    assert path.marginal_consistent()["holds"] is True
    assert path.nve(1)["holds"] is True
    assert path.treewidth()["treewidth"] == 1
    # single empty relation: MC holds vacuously, unsatisfiable, NVE(1) fails
    empty = core.Csp(("a", "b"), {"a": (0, 1), "b": (0, 1)}, {("a", "b"): EMPTY})
    assert empty.marginal_consistent()["holds"] is True
    assert empty.satisfiable() is False
    assert empty.nve(1)["holds"] is False
    # exhaustive small counts reproduce from the stored check
    ch = _checks()
    assert ch["join_tree_theorem_exhaustive"]["path_counts"]["POC"] == 100
    assert ch["join_tree_theorem_exhaustive"]["star_counts"]["POC"] == 784
    assert ch["join_tree_theorem_exhaustive"]["chain_adjacent_lemma_counts"]["triples_examined"] == 65536
    assert (
        ch["join_tree_theorem_exhaustive"]["chain_adjacent_lemma_counts"][
            "adjacent_agreement_but_not_allpairs"
        ]
        == 0
    )
    assert ch["join_tree_counterexample_without_rip"]["triangle_counts"]["POC_not_MC"] == 240
    assert ch["join_tree_counterexample_without_rip"]["triangle_counts"]["POC"] == 406
    assert ch["join_tree_counterexample_without_rip"]["quad_cycle_parity_witness"]["MC"]["holds"] is False


def test_exhaustive_triangle_counts_recomputed():
    cat = sections.binary_relation_catalogue()
    assert len(cat) == 16
    poc_only = 0
    mc_count = 0
    for r1 in cat:
        for r2 in cat:
            for r3 in cat:
                inst = sections._csp3(r1, r2, r3)
                poc = inst.pairwise_overlap_consistent()["holds"]
                mc = inst.marginal_consistent()["holds"]
                mc_count += 1 if mc else 0
                poc_only += 1 if (poc and not mc) else 0
    assert poc_only == 240
    assert mc_count == 166


def test_kernel_language_costs_and_counting():
    # indicator kernels: relation vs complement collapse and exact count
    states = list(range(4))
    kernels = set()
    for r in range(5):
        for sub in combinations(states, r):
            k1 = core.indicator_kernel(states, sub)
            k2 = core.indicator_kernel(states, set(states) - set(sub))
            assert k1 == k2
            kernels.add(k1)
    assert len(kernels) == 8
    # minimum kernel product over all refining partitions = the target class count
    target = core.canon([0, 0, 1, 1])
    assert core.min_kernel_product(target, core.all_partitions(4))["min_class_count"] == 2
    assert core.min_kernel_product(target, core.all_partitions(4))["partition"] == target
    # counting thresholds
    for n, expected in ((1, 3), (2, 5), (3, 7)):
        target_count = 1 << (1 << n)
        N = 0
        while core.bell(N) < target_count:
            N += 1
        assert N == expected
    # stored kernel cost rows
    ch = _checks()
    rows = ch["kernel_language_simulation_and_counting"]["cost_rows"]
    assert rows["triangle_parity"]["exact_kernel_cost"]["bits_exact"] == 0
    assert rows["triangle_all_equalities"]["exact_kernel_cost"]["bits_exact"] == 1
    assert rows["triangle_parity"]["projection_coding_cost"]["product"] == 64
    assert all(r["meet_of_indicator_kernels_refines_indicator"] for r in rows.values())
    assert all(r["scope_projection_meet_is_discrete"] for r in rows.values())
    blind = ch["kernel_language_simulation_and_counting"]["orientation_blindness"]
    assert blind["same_scope_state_partitions"] is True
    assert blind["triangle_parity_solution_count"] == 0
    assert blind["triangle_all_equalities_solution_count"] == 2
    assert blind["local_indicator_partitions"]["triangle_parity"]["a,b"] == [0, 1, 1, 0]


def test_holonomy_lemma_recomputed():
    d = 3
    perms = core.all_permutations(d)
    assert len(perms) == 6
    subsets = []
    for r in range(d + 1):
        for sub in combinations(range(d), r):
            subsets.append(frozenset(sub))
    identity_count = 0
    checked = 0
    for p12 in perms:
        for p23 in perms:
            for p31 in perms:
                h = core.compose_perm(p31, core.compose_perm(p23, p12))
                if h == (0, 1, 2):
                    identity_count += 1
                for m1 in subsets:
                    m2 = core.permutation_apply(p12, m1)
                    m3 = core.permutation_apply(p23, m2)
                    if core.permutation_apply(p31, m3) != m1:
                        continue
                    checked += 1
                    assert core.permutation_apply(h, m1) == m1
    assert identity_count == 36
    assert checked == 864
    ch = _checks()
    hol = ch["relabeling_holonomy"]
    assert hol["holonomy_cycle_types"] == {"identity": 36, "transposition": 108, "three_cycle": 72}
    assert hol["coboundary_iff_trivial_holonomy"] is True
    assert hol["marginals_are_unions_of_orbits"] is True
    assert hol["invariant_subset_counts_by_holonomy_kind"]["three_cycle"]["invariant_subsets"] == 2


def test_partition_amalgam_criterion_recomputed():
    space = core.StateSpace(("a", "b", "c"), {"a": (0, 1), "b": (0, 1), "c": (0, 1)})
    parity = core.canon([0, 1, 1, 0])
    by_second = core.canon([0, 1, 0, 1])
    scopes = ("a", "b"), ("b", "c"), ("a", "c")
    positive = {s: parity for s in scopes}
    negative = {scopes[0]: by_second, scopes[1]: by_second, scopes[2]: parity}
    assert space.canonical_amalgam(positive)["amalgamable"] is True
    assert space.canonical_amalgam(positive)["rho0_nclass"] == 4
    assert space.canonical_amalgam(negative)["amalgamable"] is False
    assert space.brute_force_amalgam(positive)["exists"] is True
    assert space.brute_force_amalgam(negative)["exists"] is False
    # the defective witness splits the declared classes (forced separation)
    defects = space.canonical_amalgam(negative)["defects"]
    assert len(defects) == 3
    assert all(d["induced_nclass"] > d["declared_nclass"] for d in defects)
    ch = _checks()
    amal = ch["partition_amalgamation_canonical"]
    assert amal["amalgamable"] + amal["defective"] == 3375
    assert amal["amalgamable"] == 503
    assert amal["brute_force_cross_check"]["agreement"] is True
    assert amal["triangle_kernel_orientation_blindness"]["amalgamable"] is True


def test_affine_witness_and_counts_recomputed():
    assert len(core.affine_subspaces(2)) == 12
    eq_rel = frozenset({0, 3})
    neq_rel = frozenset({1, 2})
    witness = core.AffineCsp(
        ("a", "b", "c"),
        {("a", "b"): eq_rel, ("b", "c"): eq_rel, ("a", "c"): neq_rel},
        3,
    )
    assert witness.poc()["holds"] is True
    assert witness.mc()["holds"] is False
    rep = witness.obstruction()
    assert rep["kind"] == "gf2_dependency_circuit"
    assert rep["dependency_circuit"] == ["a,b:3=0", "a,c:3=1", "b,c:3=0"]
    flip = core.AffineCsp(
        ("a", "b", "c"),
        {("a", "b"): eq_rel, ("b", "c"): eq_rel, ("a", "c"): eq_rel},
        3,
    )
    assert flip.mc()["holds"] is True
    assert len(flip.solutions()) == 2
    ch = _checks()
    aff = ch["affine_linear_amalgamation"]
    assert aff["triangle_counts"]["families"] == 1728
    assert aff["triangle_counts"]["POC_not_MC"] == 16
    assert aff["triangle_counts"]["POC"] == 66
    assert aff["obstruction_kind_histogram"]["gf2_dependency_circuit"] == 4
    assert aff["join_tree_counts"]["POC_not_MC"] == 0


def test_width_consistency_and_hierarchy_structure_recomputed():
    # NVE(2) implies MC on the triangle; NVE(1) does not
    cat = sections.binary_relation_catalogue()
    nve1_not_mc = 0
    nve2_not_mc = 0
    for r1 in cat:
        for r2 in cat:
            for r3 in cat:
                inst = sections._csp3(r1, r2, r3)
                mc = inst.marginal_consistent()["holds"]
                if inst.nve(1)["holds"] and not mc:
                    nve1_not_mc += 1
                if inst.nve(2)["holds"] and not mc:
                    nve2_not_mc += 1
    assert nve1_not_mc == 240
    assert nve2_not_mc == 0
    ch = _checks()
    wid = ch["width_consistency_and_hierarchy_cells"]
    assert wid["treewidth_table"]["triangle"]["treewidth"] == 2
    assert wid["treewidth_table"]["single_scope_abc"]["join_tree_count"] > 0
    assert wid["hypergraph_table_v3"]["join_tree_iff_gyo"] is True
    assert wid["hypergraph_table_v3"]["families"] == 15
    assert wid["width_1_path"]["NVE_1_not_MC"] == 0
    assert wid["width_1_path"]["MC_not_NVE_1"] == 51
    assert wid["width_1_star"]["NVE_1_not_MC"] == 0
    assert wid["width_2_triangle"]["NVE_2_not_MC"] == 0
    cells = wid["triangle_hierarchy_cells"]
    assert cells["POC=1,MC=1,NVE1=1,NVE2=1,SAT=1"] == 103
    assert cells["POC=1,MC=0,NVE1=1,NVE2=0,SAT=0"] == 4


def test_theorems_definitions_and_inclusions_declared():
    res = _load()
    ids = [t["id"] for t in res["theorems"]]
    for expected in (
        "T1-join-tree-gluing",
        "T2-adjacent-agreement",
        "T3-rip-necessity",
        "T4-width-consistency",
        "T5-canonical-amalgam",
        "T6-holonomy-coboundary",
        "T7-kernel-universality",
        "T8-counting-obstruction",
        "T9-kernel-blindness-to-orientation",
    ):
        assert expected in ids
    for t in res["theorems"]:
        assert t["statement"] and t["proof"] and t["status"]
    defs = res["definitions"]
    for key in ("POC", "NVE_k", "MC", "HOL", "PAM", "MAT"):
        assert key in defs["hierarchies"], key
    assert "message_kernel_relation_language" in defs
    assert "csp_instance" in defs
    table = _checks()["hierarchy_definitions_and_inclusion_table"]["inclusion_table"]
    entries = {(e["lhs"], e["rhs"]): e["holds"] for e in table}
    assert entries[("MC", "POC")] is True
    assert entries[("POC", "MC")] is False
    assert entries[("POC and join tree", "MC")] is True
    assert entries[("NVE(1)", "MC")] is False
    assert entries[("MC", "NVE(1)")] is False
    assert entries[("MC", "satisfiable")] is False
    assert entries[("NVE(nvars - 1)", "satisfiable")] is True
    assert entries[("HOL with trivial holonomy", "POC")] is True
    assert entries[("HOL", "POC")] is False
    assert entries[("join tree exists", "treewidth <= 1")] is False
    assert entries[("treewidth <= 1", "join tree exists")] is True
    assert entries[("PAM amalgamable", "MC")] is False


def test_open_questions_and_honest_limits_present():
    ch = _checks()["sources_open_questions_ledger"]
    assert len(ch["open_questions"]) >= 4
    assert len(ch["honest_limits"]) >= 4
    assert any("alpha-acyclicity" in q["statement"] for q in ch["open_questions"])
    assert any("matroid" in q["statement"] for q in ch["open_questions"])


def test_notes_document_matches_caps_and_results():
    text = (LANE_DIR / "notes.md").read_text(encoding="utf-8")
    for needle in (
        "join tree",
        "intersection property",
        "POC",
        "MC",
        "holonomy",
        "amalgam",
        "Bell",
        "240",
        "3375",
        "1728",
        "216",
    ):
        assert needle in text, needle
    # notes claim versus stored claim count
    assert "R20CSP-" in CLAIMS_PATH.read_text(encoding="utf-8")
