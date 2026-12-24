"""Checker for the dedicated Mathlib-free `NecessaryOrganization` Lean library.

Run from the repository root:
    python3 -m pytest -q tests/test_necessary_organization_lean.py

The test invokes the standalone checker in
``tools/check_necessary_organization_lean.py`` (which runs
``cd proofs/lean && lake build NecessaryOrganization``, probes every public
theorem with ``#check``/``#print axioms``, scans forbidden tokens, checks the
local import DAG, theorem-map coverage and the claims ledger), then asserts the
exact theorem inventory and the presence of the 12 proof-assignment groups and
explicit open-status markers.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

import pytest

from tools import check_necessary_organization_lean as checker

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
LIB_DIR = LEAN_DIR / "NecessaryOrganization"
META_DIR = LEAN_DIR / "necessary_organization"

EXPECTED_THEOREM_COUNT = 180

MAIN_THEOREMS = [
    # NO-01 Partition
    "NecessaryOrganization.Partition.refines_refl",
    "NecessaryOrganization.Partition.meet_refines_iff",
    "NecessaryOrganization.Partition.classCount_normalize",
    "NecessaryOrganization.Partition.partitionList4_length",
    # NO-02..NO-04 Realization/Network
    "NecessaryOrganization.Realization.local_quotient_factorization",
    "NecessaryOrganization.Network.ceilLog2_spec",
    "NecessaryOrganization.Realization.relationAssignment_realization_iff",
    "NecessaryOrganization.Realization.forcedClosure_least",
    "NecessaryOrganization.Realization.capacityFree_realizable_iff",
    # NO-05 Interface
    "NecessaryOrganization.Interface.residualEq_equiv",
    "NecessaryOrganization.Interface.sufficient_iff_refines_residual",
    "NecessaryOrganization.Interface.factor_unique",
    # NO-06 Relaxation
    "NecessaryOrganization.Relaxation.gap_nonneg",
    "NecessaryOrganization.Relaxation.chain_cost_exact",
    # NO-07 Graph
    "NecessaryOrganization.Graph.threeColorable_iff_binaryCap",
    "NecessaryOrganization.Graph.collision_bound_of_indBound",
    "NecessaryOrganization.Graph.collision_bound_pairwise",
    # NO-08 Gstar
    "NecessaryOrganization.Gstar.GstarWitness_product",
    "NecessaryOrganization.Gstar.Gstar_product_lower_bound",
    "NecessaryOrganization.Gstar.sharpLocalBound_eq",
    "NecessaryOrganization.Gstar.gapRatio_cross",
    "NecessaryOrganization.Gstar.ceilBitGapZero",
    "NecessaryOrganization.Gstar.Gstar_productList_replicate",
    "NecessaryOrganization.Gstar.k4T2_meetDiscrete",
    # NO-09 Gluing
    "NecessaryOrganization.Gluing.disjointGlue_realization_iff",
    "NecessaryOrganization.Gluing.cost_serial_additive",
    # NO-10 Linear
    "NecessaryOrganization.Linear.linearDualityStatus_eq",
    "NecessaryOrganization.Linear.gf2_duality_dim1",
    "NecessaryOrganization.Rule150.p5_isUnit",
    "NecessaryOrganization.Rule150.unitCriterionStatus_eq",
    "NecessaryOrganization.Rule150.trivialIntersectionStatus_eq",
    # NO-11 Rule150/Layout
    "NecessaryOrganization.Layout.Rcirc_defect_le",
    "NecessaryOrganization.Layout.Rcirc_defect_sharp_4_dvd_n",
    "NecessaryOrganization.Layout.endpoint_n8_certificate",
    # NO-12 Certificate
    "NecessaryOrganization.Certificate.checkAll_sound",
    "NecessaryOrganization.Certificate.checkAll_true",
    # NO-18 JointEncoding / shared-interface gluing
    "NecessaryOrganization.JointEncoding.weighted_joint_encoding_law_certified",
    "NecessaryOrganization.JointEncoding.clique_threshold_of_projective_family",
    "NecessaryOrganization.JointEncoding.clique_threshold_two",
    "NecessaryOrganization.JointEncoding.regularization_constants_gap",
    "NecessaryOrganization.Gluing.shared_interface_gluing_iff",
    "NecessaryOrganization.Gluing.shared_interface_cost_product",
    # NO-19..NO-23 Round-22 unconditional extensions
    "NecessaryOrganization.ConstantsForbidden.constants_forbidden_star_exact",
    "NecessaryOrganization.ConstantsForbidden.star_list_lower",
    "NecessaryOrganization.HypergraphCollapse.hyperedge_ceiling_lower",
    "NecessaryOrganization.HypergraphCollapse.single_edge_collapse_exact",
    "NecessaryOrganization.PersistentObstruction.distributed_vs_common_persistent_gap",
    "NecessaryOrganization.OperationalEquivalence.executable_tables_realizable_iff",
    "NecessaryOrganization.SharedInterface.interface_tables_iff",
]

OPEN_MARKERS = [
    "linearDualityStatus",
    "unitCriterionStatus",
    "trivialIntersectionStatus",
    "compDefectFormulaStatus",
    "tree_diamond_exactnessStatus",
    "capacityFreePartialExtensionStatus",
    "allN_Dn_classificationStatus",
    "nonMonomial_Rtw_maximumStatus",
    "general_Rcirc_maximumStatus",
    "auditCandidateTwoVMinusThreeAlphaStatus",
    "repeatedRealizationJointOptimalityStatus",
    "sharedInterfaceGluingStatus",
    "operationalDagEquivalenceStatus",
]


@pytest.fixture(scope="module")
def check_result():
    passed, results, details = checker.check()
    return {"passed": passed, "results": results, "details": details}


def _by_name(check_result):
    return {r["name"]: r for r in check_result["results"]}


def test_necessary_organization_build_and_targets(check_result):
    by = _by_name(check_result)
    assert by["lakefile_target"]["passed"], by["lakefile_target"]
    assert by["umbrella_imports"]["passed"], by["umbrella_imports"]
    assert by["lake_build"]["passed"], by["lake_build"]
    lakefile = (LEAN_DIR / "lakefile.toml").read_text(encoding="utf-8")
    assert re.search(r'name\s*=\s*"NecessaryOrganization"', lakefile)
    assert re.search(r'defaultTargets\s*=\s*\[[^\]]*"NecessaryOrganization"', lakefile)
    umbrella = (LEAN_DIR / "NecessaryOrganization.lean").read_text(encoding="utf-8")
    for mod in checker.MODULES:
        assert f"import NecessaryOrganization.{mod}" in umbrella


def test_necessary_organization_forbidden_tokens_and_imports(check_result):
    by = _by_name(check_result)
    assert by["forbidden_tokens_and_imports"]["passed"], by["forbidden_tokens_and_imports"]
    assert by["import_graph_acyclic"]["passed"], by["import_graph_acyclic"]


def test_necessary_organization_theorem_inventory_and_axioms(check_result):
    details = check_result["details"]
    assert details["theorem_count"] == EXPECTED_THEOREM_COUNT
    all_names = {
        name for names in details["theorems_by_module"].values() for name in names
    }
    assert len(all_names) == EXPECTED_THEOREM_COUNT
    for name in MAIN_THEOREMS:
        assert name in all_names, f"missing required theorem {name}"
    by = _by_name(check_result)
    assert by["theorem_probe_and_axioms"]["passed"], by["theorem_probe_and_axioms"]
    probe_output = str(details.get("probe_output_tail", ""))
    assert "sorryAx" not in probe_output


def test_necessary_organization_explicit_open_markers():
    source = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted(LIB_DIR.glob("*.lean"))
    )
    for marker in OPEN_MARKERS:
        assert marker in source, f"missing open-status marker {marker}"
    assert "def exactCollisionBoundStatement" in source
    assert "def auditCandidateTwoVMinusThreeAlphaStatement" in source
    # forbidden constructs must not appear in code (comments stripped by checker too)
    cleaned = checker._strip_comments(source)
    for token in ["sorry", "admit", "native_decide", "Classical.choice", "noncomputable"]:
        assert token not in cleaned, f"forbidden token in Lean code: {token}"
    # no conclusion-restating hypotheses or definitional coverage for the repaired CA/linear claims
    for token in ["FieldDuality", "CanonicalForm", "kernelContainment_iff_rowspace",
                  "wordLength_formula", "tau_gap_endpoints"]:
        assert token not in cleaned, f"stale tautological/abstract Lean token: {token}"
    assert "linearDualityStatement" in source
    assert "UnitCriterionStatement" in source and "TrivialIntersectionStatement" in source


def test_necessary_organization_theorem_map_coverage(check_result):
    by = _by_name(check_result)
    assert by["theorem_map_coverage"]["passed"], by["theorem_map_coverage"]
    tm = (META_DIR / "theorem_map.tsv").read_text(encoding="utf-8")
    for i in range(1, 13):
        assert f"NO-{i:02d}" in tm
    for i in range(13, 24):
        assert f"NO-{i:02d}" in tm
    assert "124" not in tm  # no stale theorem count in map notes
    assert "theorem_map.tsv" in (META_DIR / "notes.md").read_text(encoding="utf-8")


def test_necessary_organization_claims_ledger_schema(check_result):
    by = _by_name(check_result)
    assert by["claims_schema"]["passed"], by["claims_schema"]
    assert by["claims_theorem_map_correspondence"]["passed"], by["claims_theorem_map_correspondence"]
    with (META_DIR / "claims.tsv").open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == checker.CLAIM_COLUMNS
        rows = list(reader)
    assert rows
    ids = [r["id"].strip() for r in rows]
    assert len(ids) == len(set(ids))
    for i in range(1, 24):
        assert f"NO-{i:02d}" in ids
    assert any(r["status"].strip() == "refuted" for r in rows)
    assert any(r["status"].strip() == "conjectural" for r in rows)
    claims_text = (META_DIR / "claims.tsv").read_text(encoding="utf-8")
    for stale in ["Gstar_additive", "glue_realization_iff",
                  "checkNetworkRealization_sound", "realization_iff_relationAssignment"]:
        assert stale not in claims_text, f"stale declaration name in claims.tsv: {stale}"


def test_necessary_organization_corrected_gstar_and_collision():
    gstar = (LIB_DIR / "Gstar.lean").read_text(encoding="utf-8")
    graph = (LIB_DIR / "Graph.lean").read_text(encoding="utf-8")
    for token in ["2048", "1458", "1024", "729", "2916", "Gstar_product_lower_bound",
                  "distinctOnlyHistoricalProduct", "exactCollisionBoundStatement"]:
        assert token in gstar, f"missing Gstar token {token}"
    for token in ["threeColorable_iff_binaryCap", "collision_bound_of_indBound",
                  "collisionSum_minCollisions4_le", "minCollisions4"]:
        assert token in graph, f"missing Graph token {token}"
    # the rejected linear candidate must never appear as a theorem hypothesis
    for line in gstar.splitlines():
        if "auditCandidateTwoVMinusThreeAlpha" in line:
            assert "Statement" in line or "Status" in line or "def " in line or "theorem " in line
