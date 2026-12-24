"""Tests for the Round-20 lane `round20_solver_audit`.

Exact integer assertions only; no float certificates.  Checks schema, manifest,
determinism, no-sibling/no-random/no-clock/no-float imports, collision-set
algebra, local compatibility and inaccessible tuples, solver soundness,
explicit witnesses and refutation certificates, semantic edge cases,
metamorphic invariants, differential agreement with committed Round-19
foundation solver JSON, and agreed/refuted/unknown caps reporting.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
import sys
from pathlib import Path

import pytest

from experiments.round20_solver_audit import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_solver_audit"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"
ROUND19_JSON_PATH = ROOT / "experiments" / "round19_foundation" / "data" / "results.json"

ALLOWED_STATUS = {"proved", "independently reproduced", "numerically supported",
                  "conjectural", "refuted"}
CLAIM_COLUMNS = ["id", "claim", "status", "evidence", "source", "assumptions",
                 "strongest_objection", "owner", "round"]


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="module")
def results():
    return json.loads(RESULTS_PATH.read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# Structural / provenance / schema
# ---------------------------------------------------------------------------


def test_ast_imports_only_stdlib_and_lane_and_no_floats():
    allowed_lane = "experiments.round20_solver_audit"
    forbidden = {"random", "time", "datetime", "numpy", "scipy", "secrets"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name not in forbidden, f"forbidden import {alias.name}"
                    assert "round19" not in alias.name, f"round19 import {alias.name}"
                    assert (not alias.name.startswith("experiments.")
                            or alias.name.startswith(allowed_lane)), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in forbidden, f"forbidden import {mod}"
                assert "round19" not in mod, f"round19 import {mod}"
                assert (not mod.startswith("experiments.")
                        or mod.startswith(allowed_lane)), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name not in forbidden
                    assert "round19" not in alias.name
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), (
                    f"float literal {node.value} in {path.name}")


def test_results_json_has_no_float_literals(results):
    def walk(node, path=""):
        assert not isinstance(node, float), f"float value at {path}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(results)


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round20_solver_audit"
    assert manifest["owner"] == "round20-solver-audit"
    assert manifest["round"] == 20
    assert manifest["prefix"] == "R20AUD-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round20_solver_audit.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round20_solver_audit.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["check_count"] == manifest["checks_passed"]
    assert manifest["check_count"] >= 40
    assert manifest["claim_count"] == 10
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round20_solver_audit.py",
        "experiments/round20_solver_audit/__init__.py",
        "experiments/round20_solver_audit/core.py",
        "experiments/round20_solver_audit/sections.py",
        "experiments/round20_solver_audit/run_all.py",
        "experiments/round20_solver_audit/notes.md",
        "experiments/round20_solver_audit/claims.tsv",
    ):
        assert required in manifest["source_sha256"]
    params = manifest["parameters"]
    assert params["no_floating_point"] is True
    assert params["no_randomness"] is True
    assert params["no_wall_clock"] is True
    assert params["no_third_party_import"] is True
    assert params["no_sibling_lane_import"] is True
    assert params["caps"]["max_n"] == 4
    assert params["caps"]["max_edge_groups"] == 6
    assert params["caps"]["max_domain_product"] == 50000
    r19 = params["round19_foundation_json"]
    assert r19["path"] == "experiments/round19_foundation/data/results.json"
    assert r19["sha256"] == _sha256(ROUND19_JSON_PATH)
    assert r19["bytes"] == ROUND19_JSON_PATH.stat().st_size
    assert "text only" in r19["read_mode"]
    assert manifest["solver_entrypoint"] == "experiments.round20_solver_audit.core.solve_network"


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 10
    assert [r["id"] for r in rows] == [f"{k:02d}" for k in range(1, 11)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round20-solver-audit"
        assert r["round"] == "20"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()
    by_id = {r["id"]: r for r in rows}
    assert by_id["01"]["status"] == "proved"
    assert by_id["03"]["status"] == "proved"
    assert by_id["04"]["status"] == "proved"
    assert by_id["07"]["status"] == "independently reproduced"
    assert by_id["08"]["status"] == "independently reproduced"


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = json.dumps(run_all.build_results(), sort_keys=True, indent=2) + "\n"
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")
    # Core-level determinism: repeated calls return identical values.
    rels_a = core.enumerate_equivalence_relations(4)
    rels_b = core.enumerate_equivalence_relations(4)
    assert rels_a == rels_b
    net = sections.template_chain2(3, [0, 0, 1], 3, 3)
    res_a = core.solve_network(net, want_tree=True)
    res_b = core.solve_network(net, want_tree=True)
    assert json.dumps(res_a, sort_keys=True) == json.dumps(res_b, sort_keys=True)
    # The rebuild must not have imported either Round-19 lane module.
    assert not any(name.startswith("experiments.round19") for name in sys.modules)


# ---------------------------------------------------------------------------
# Collision-set algebra, local compatibility and inaccessible tuples
# ---------------------------------------------------------------------------


def test_collision_relation_algebra_exact():
    assert [len(core.enumerate_equivalence_relations(n)) for n in (1, 2, 3, 4)] == [1, 2, 5, 15]
    for n in (2, 3, 4):
        rels = core.enumerate_equivalence_relations(n)
        assert len(rels) == len(set(rels))
        assert all(core.is_equivalence_relation(r, n) for r in rels)
        for r in rels:
            msg = core.relation_canonical_message(r, n)
            assert core.relation_from_values(msg) == r
            assert core.relation_class_count(r, n) == len(set(msg))
    # Repeated and gapped labels identify kernels, not label maxima.
    ra = core.relation_from_values([5, 2, 2, 9])
    rb = core.relation_from_values([0, 1, 1, 2])
    rc = core.relation_from_values([10, 20, 20, 30])
    assert ra == rb == rc
    assert core.relation_class_count(ra, 4) == 3
    assert core.relation_class_count(ra, 4) != max([5, 2, 2, 9]) + 1
    # Meet is bitwise AND; inclusion direction is pair-set containment.
    rels3 = {r: r for r in core.enumerate_equivalence_relations(3)}
    a = core.relation_from_values([0, 1, 1])
    b = core.relation_from_values([0, 0, 1])
    meet = core.relation_meet(a, b)
    assert meet == core.diagonal_relation(3)
    assert meet in rels3
    assert core.relation_subset(meet, a) and core.relation_subset(meet, b)
    assert not core.relation_subset(a, b) and not core.relation_subset(b, a)
    # Constants: universal relation is top; only constant is subset of it.
    u = core.universal_relation(3)
    assert all(core.relation_subset(r, u) for r in rels3)
    assert [r for r in rels3 if core.relation_subset(u, r)] == [u]


def test_local_compatibility_and_inaccessible_tuples_exact():
    # Single and joint truth-table compatibility matches collision inclusion.
    for n in (2, 3):
        rels = core.enumerate_equivalence_relations(n)
        for a in rels:
            ma = list(core.relation_canonical_message(a, n))
            for b in rels:
                mb = list(core.relation_canonical_message(b, n))
                assert core.relation_subset(a, b) == core.accessible_table_info([ma], mb)["consistent"]
                for c in rels:
                    mc = list(core.relation_canonical_message(c, n))
                    assert core.relation_subset(a & b, c) == core.accessible_table_info([ma, mb], mc)["consistent"]
    # Empty incoming family: only constant maps are consistent.
    assert core.accessible_table_info([], [0, 0, 0])["consistent"] is True
    assert core.accessible_table_info([], [0, 0, 1])["consistent"] is False
    # Inaccessible joint tuples: 2 accessible / 2 inaccessible; rows free.
    info = core.accessible_table_info([[0, 0, 1, 1], [0, 0, 1, 1]], [0, 0, 1, 1])
    assert info["consistent"] is True
    assert info["accessible_tuples"] == 2
    assert info["inaccessible_tuples"] == 2
    assert info["product_tuples"] == 4


# ---------------------------------------------------------------------------
# Solver, witnesses and refutation certificates
# ---------------------------------------------------------------------------


def test_solver_on_declared_small_cases_matches_known_values():
    direct3 = sections.template_direct(3, [0, 1, 2], 3)
    res = core.solve_network(direct3, want_tree=True)
    assert res["feasible"] and res["solution_count"] == 1
    assert res["min_cost"] == {
        "total_classes_root_edges": 3,
        "total_communication_bit_ceiling": 2,
        "max_edge_classes": 3,
        "total_classes_all_edges": 3,
        "root_edge_count": 1,
        "total_edge_count": 1,
    }
    assert core.audit_witness(direct3, res["witness"])["passed"] is True
    assert core.brute_force_feasible(direct3)["feasible_assignments"] == 1

    chain33 = sections.template_chain2(3, [0, 0, 1], 3, 3)
    res = core.solve_network(chain33, want_tree=True)
    assert res["feasible"] and res["solution_count"] == 3
    assert res["min_cost"]["total_classes_root_edges"] == 4

    bc2 = sections.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2)
    res = core.solve_network(bc2, want_tree=True)
    assert not res["feasible"] and res["solution_count"] == 0
    chk = core.check_refutation_certificate(bc2, res["refutation_certificate"])
    assert chk["passed"] is True and chk["leaves_checked"] == 4

    ts = sections.template_two_source(4, [0, 1, 2, 3], 2, 2, 4)
    res = core.solve_network(ts, want_tree=False)
    assert res["feasible"] and res["solution_count"] == 6
    assert res["min_cost"]["total_classes_root_edges"] == 8
    assert core.brute_force_feasible(ts)["feasible_assignments"] == 6

    diamond = sections.template_diamond(3, [0, 1, 2], [3, 3, 3, 3])
    res = core.solve_network(diamond, want_tree=False)
    assert res["feasible"] and res["min_cost"]["total_classes_root_edges"] == 10


def test_witness_auditor_rejects_tampering_and_accepts_valid_relabeling():
    net = sections.template_direct(3, [0, 1, 2], 3)
    base = core.solve_network(net, want_tree=False)
    witness = json.loads(json.dumps(base["witness"]))
    # Relabel raw edge messages with repeated/gapped labels: still valid.
    relabeled = json.loads(json.dumps(witness))
    relabeled["edge_messages"]["e0"] = [10, 20, 30]
    relabeled["edge_alphabet_sizes"]["e0"] = 3
    assert core.audit_witness(net, relabeled)["passed"] is True
    # Wrong edge message breaks output decoding.
    bad = json.loads(json.dumps(witness))
    bad["edge_messages"]["e0"] = [0, 0, 1]
    assert core.audit_witness(net, bad)["passed"] is False
    # Capacity violation.
    cap1 = sections.template_direct(3, [0, 0, 0], 1)
    w1 = json.loads(json.dumps(core.solve_network(cap1, want_tree=False)["witness"]))
    w1["edge_messages"]["e0"] = [0, 1, 2]
    w1["edge_alphabet_sizes"]["e0"] = 3
    assert core.audit_witness(cap1, w1)["passed"] is False
    # Copy mismatch.
    copy_net = sections.template_fanout_copy(3, [0, 1, 1], 2)
    wc = json.loads(json.dumps(core.solve_network(copy_net, want_tree=False)["witness"]))
    wc["edge_messages"]["e1"] = [0, 1, 2]
    wc["edge_alphabet_sizes"]["e1"] = 3
    assert core.audit_witness(copy_net, wc)["passed"] is False
    # Forbidden relation used.
    fnet = json.loads(json.dumps(net))
    fnet["forbidden_relations"] = {"e0": [[0, 1, 2]]}
    assert core.audit_witness(fnet, witness)["passed"] is False
    # Budget exceeded.
    bnet = json.loads(json.dumps(net))
    bnet["budgets"] = {"total_classes_root_edges": 2}
    assert core.audit_witness(bnet, witness)["passed"] is False
    # Fixed relation mismatch.
    xnet = json.loads(json.dumps(net))
    xnet["fixed_relations"] = {"e0": [0, 0, 1]}
    assert core.audit_witness(xnet, witness)["passed"] is False
    # Decoder accessible row corruption.
    bad_dec = json.loads(json.dumps(witness))
    for entry in bad_dec["output_decoders"]["o0"]["table"]:
        if entry["input"] == [0]:
            entry["output"] = 99
    assert core.audit_witness(net, bad_dec)["passed"] is False


def test_refutation_certificate_checker_rejects_tampering():
    net = sections.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2)
    res = core.solve_network(net, want_tree=True)
    cert = res["refutation_certificate"]
    assert core.check_refutation_certificate(net, cert)["passed"] is True
    t = json.loads(json.dumps(cert))
    t["tree"]["children"] = t["tree"]["children"][:-1]
    assert core.check_refutation_certificate(net, t)["passed"] is False
    t = json.loads(json.dumps(cert))
    t["tree"]["children"][0]["relation"] = 0
    assert core.check_refutation_certificate(net, t)["passed"] is False
    t = json.loads(json.dumps(cert))
    t["n"] = 4
    assert core.check_refutation_certificate(net, t)["passed"] is False
    # False empty-domain leaf on a feasible instance.
    feas = sections.template_direct(3, [0, 1, 2], 3)
    fake = {"kind": "collision_refutation_tree", "n": 3, "groups": ["e0"],
            "tree": {"type": "leaf", "reason": "empty_domain", "group": "e0"}}
    assert core.check_refutation_certificate(feas, fake)["passed"] is False


def test_inaccessible_tuple_witness_accepts_inaccessible_and_rejects_accessible_tamper():
    net = {
        "name": "inaccessible_tuples", "n": 4,
        "boundary_inputs": {"id": [0, 1, 2, 3]},
        "edges": [
            {"id": "e1", "cap": 4},
            {"id": "e2", "cap": 4, "copy_of": "e1"},
            {"id": "e3", "cap": 4},
        ],
        "sources": [{"edge": "e1", "available": ["id"]}],
        "vertices": [{"id": "v0", "in": ["e1", "e2"], "out": ["e3"]}],
        "outputs": [{"id": "o0", "in": ["e3"], "F": [0, 0, 0, 0]}],
    }
    comp = core.compile_network(net)
    rel = core.relation_from_values([0, 0, 1, 1])
    witness = core.build_witness(comp, {"e1": rel, "e3": rel})
    assert core.audit_witness(net, witness)["passed"] is True
    info = witness["verification"]
    assert info["accessible_tuple_counts"]["vertices"]["v0->e3"] == 2
    assert info["inaccessible_tuple_counts"]["vertices"]["v0->e3"] == 2
    # Inaccessible row free.
    w_inacc = json.loads(json.dumps(witness))
    for entry in w_inacc["vertex_tables"]["v0"]["e3"]["table"]:
        if entry["input"] == [0, 1]:
            entry["output"] = 77
    assert core.audit_witness(net, w_inacc)["passed"] is True
    # Accessible row constrained.
    w_acc = json.loads(json.dumps(witness))
    for entry in w_acc["vertex_tables"]["v0"]["e3"]["table"]:
        if entry["input"] == [0, 0]:
            entry["output"] = 1
    assert core.audit_witness(net, w_acc)["passed"] is False


# ---------------------------------------------------------------------------
# Semantic edge-case and metamorphic results
# ---------------------------------------------------------------------------


def test_semantic_edge_case_results_cover_required_categories(results):
    sem = results["semantic_edge_case_audit"]
    assert sem["all_ok"] is True
    assert sem["check_count"] == sem["checks_passed"] == 28
    for cat in ("identical partitions", "constants", "repeated labels",
                "inaccessible tuples", "fanout", "shared sources",
                "forbidden intermediate states", "budget inequalities",
                "output bypasses"):
        assert cat in sem["categories"]
    cases = sem["cases"]
    assert cases["identical_partitions_chain33_count3"]["solution_count"] == 3
    assert cases["constant_source_constant_output"]["min_cost"]["total_communication_bit_ceiling"] == 0
    assert cases["constant_source_injective_infeasible"]["certificate_verified"] is True
    assert cases["repeated_gapped_labels_raw"]["feasible"] is True
    assert cases["inaccessible_tuples_vertex_table"]["inaccessible_counts"]["vertices"]["v0->e3"] == 2
    assert cases["fanout_copy_group_cap_min_2"]["min_cost"]["total_classes_all_edges"] == 4
    assert cases["forbid_copy_base_count2"]["solution_count"] == 2
    assert cases["forbid_copy_member_k_count1"]["solution_count"] == 1
    assert cases["forbid_copy_member_both_infeasible"]["feasible"] is False
    ladder = cases["budget_chain_count_ladder"]
    assert [ladder[str(b)]["solution_count"] for b in (2, 3, 4, 5, 6, 7)] == [0, 0, 1, 2, 3, 3]
    assert cases["output_bypass_zero_edges_feasible"]["min_cost"]["total_classes_root_edges"] == 0
    assert cases["output_bypass_nonidentifying_infeasible"]["certificate_verified"] is True
    assert cases["output_shortcut_bypasses_vertex"]["min_cost"]["total_classes_root_edges"] == 5
    assert cases["exact_bit_ceiling_table"]["k_to_ceil_log2"] == {"1": 0, "2": 1, "3": 2, "4": 2}


def test_metamorphic_results_and_direct_checks(results):
    meta = results["metamorphic_audit"]
    assert meta["all_ok"] is True
    assert meta["relabeling_domain"]["checks"] == 82
    assert meta["relabeling_domain"]["mismatches"] == []
    assert meta["relabeling_alphabet"]["mismatches"] == []
    assert meta["add_message"]["mismatches"] == []
    assert meta["add_message"]["witness_extension_ok"] is True
    assert meta["cap_relaxation"]["mismatches"] == []
    assert meta["add_constraint"]["mismatches"] == []
    # Direct spot checks of the transformers on one declared case.
    net = sections.template_broadcast(3, [0, 1, 1], [0, 0, 1], 3)
    base = core.solve_network(net, want_tree=False)
    # Relabeling X by reversal.
    pnet = sections.permuted_net(net, (2, 1, 0))
    pres = core.solve_network(pnet, want_tree=False)
    assert pres["feasible"] == base["feasible"]
    assert pres["solution_count"] == base["solution_count"]
    assert pres["min_cost"] == base["min_cost"]
    # Add constant message: count unchanged, cost +1 class, bits unchanged.
    anet = sections._add_message(net, "constant_source")
    ares = core.solve_network(anet, want_tree=False)
    assert ares["solution_count"] == base["solution_count"]
    assert ares["min_cost"]["total_classes_root_edges"] == base["min_cost"]["total_classes_root_edges"] + 1
    assert ares["min_cost"]["total_communication_bit_ceiling"] == base["min_cost"]["total_communication_bit_ceiling"]
    # Cap relaxation from cap2 (infeasible) to cap3 (feasible).
    low = core.solve_network(sections.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2), want_tree=False)
    high = core.solve_network(sections._raise_caps(
        sections.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2), 1), want_tree=False)
    assert low["feasible"] is False and high["feasible"] is True
    # Add forbidden unique relation: feasible -> infeasible with certificate.
    fnet = json.loads(json.dumps(net))
    fnet["forbidden_relations"] = {"e0": [[0, 1, 2]]}
    fres = core.solve_network(fnet, want_tree=True)
    assert fres["feasible"] is False
    assert core.check_refutation_certificate(fnet, fres["refutation_certificate"])["passed"] is True


# ---------------------------------------------------------------------------
# Differential comparison and caps report
# ---------------------------------------------------------------------------


def test_differential_against_committed_round19_json(results):
    diff = results["differential_comparison"]
    src = diff["round19_json_source"]
    assert src["path"] == "experiments/round19_foundation/data/results.json"
    assert src["sha256"] == _sha256(ROUND19_JSON_PATH)
    assert src["bytes"] == ROUND19_JSON_PATH.stat().st_size
    assert "no Python import" in src["read_mode"]
    rep = diff["representative_summary"]
    assert rep["cases_total"] == 15
    assert rep["agreed"] == 15
    assert rep["refuted"] == 0
    assert rep["mismatches"] == []
    assert rep["brute_force_agreements"] == 15
    assert rep["cap_free_forced_expected"] == rep["cap_free_forced_agreed"] == 4
    assert rep["suite_aggregate_agrees"] is True
    assert rep["suite_aggregate"]["ours_feasible_instances"] == 8
    assert rep["suite_aggregate"]["ours_infeasible_instances"] == 7
    assert rep["suite_aggregate"]["ours_witnesses_verified"] == 8
    assert rep["suite_aggregate"]["ours_refutation_certs_verified"] == 7
    assert diff["all_representative_agreed"] is True
    for name, rec in diff["representative_cases"].items():
        assert rec["status"] == "agreed"
        if rec["feasible"]:
            assert rec["witness_verified"] is True
        else:
            assert rec["certificate_verified"] is True
    fam = diff["family_comparison"]
    assert fam["families_total"] == 13
    assert fam["families_agreed"] == 13
    assert fam["mismatches"] == []
    assert fam["all_agreed"] is True
    assert fam["our_solver_calls"] == 7425
    assert fam["round19_total_solver_calls"] == 7425
    assert fam["solver_calls_match"] is True
    cross = diff["cross_check"]
    assert cross["instances_total"] == 95
    assert cross["agreements"] == 95
    assert cross["all_agreed"] is True
    assert diff["all_lattice_agreed"] is True
    assert diff["all_behavior_labels_agreed"] is True


def test_agreed_refuted_unknown_caps_report(results):
    report = results["differential_caps_report"]
    assert report["summary"]["agreed_scopes"] == 5
    assert report["summary"]["refuted_scope_count"] == 0
    assert report["summary"]["refuted_records"] == 0
    assert report["unknown"] and len(report["unknown"]) == 9
    assert report["refuted"] == []
    scopes = {u["scope"] for u in report["unknown"]}
    for expected in (
        "domain_size_n_gt_4",
        "edge_group_count_gt_6",
        "domain_product_gt_50000",
        "budget_inequalities",
        "forbidden_intermediate_states",
        "output_bypasses",
        "round19_gap_cost_model",
    ):
        assert expected in scopes
    # Domain product cap is the declared audit cap (50000), record reflects it.
    prod_entry = [u for u in report["unknown"]
                  if u["scope"] == "domain_product_gt_50000"][0]
    assert prod_entry["cap"]["max_domain_product"] == 50000
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["parameters"]["differential_caps_summary"] == report["summary"]


def test_unknown_register_and_findings_consistency(results):
    unknowns = results["unknown_register"]
    assert len(unknowns) == len(results["differential_caps_report"]["unknown"])
    assert [u["id"] for u in unknowns] == [f"R20AUD-U{k:02d}" for k in range(1, len(unknowns) + 1)]
    findings = results["findings"]
    assert [f["id"] for f in findings] == [f"R20AUD-{k:02d}" for k in range(1, 10)]
    for f in findings:
        assert f["status"] in ALLOWED_STATUS
        assert f["title"].strip() and f["statement"].strip()
        assert f["evidence"].strip()
    by_id = {f["id"]: f for f in findings}
    assert by_id["R20AUD-06"]["status"] == "independently reproduced"
    assert by_id["R20AUD-07"]["status"] == "independently reproduced"
    assert results["summary"]["all_checks_passed"] is True
