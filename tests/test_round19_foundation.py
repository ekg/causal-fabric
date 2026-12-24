"""Tests for the Round-19 lane `round19_foundation`.

Exact integer assertions only; no float certificates.  Checks schema, manifest,
determinism, no-sibling/no-random/no-clock imports, declared model, analytic
local/global theorems, solver/certificate soundness, bounded enumerations,
minimal infeasible examples, organization gap, foundational ledger and
primary-source provenance.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round19_foundation import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round19_foundation"
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"
CLAIMS_PATH = LANE_DIR / "claims.tsv"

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
    allowed_lane = "experiments.round19_foundation"
    forbidden = {"random", "time", "datetime", "numpy", "scipy", "secrets"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py", LANE_DIR / "run_all.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert alias.name not in forbidden, f"forbidden import {alias.name}"
                    assert (not alias.name.startswith("experiments.")
                            or alias.name.startswith(allowed_lane)), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                assert mod not in forbidden, f"forbidden import {mod}"
                assert (not mod.startswith("experiments.")
                        or mod.startswith(allowed_lane)), (
                    f"sibling from-import {mod} in {path.name}")
                for alias in node.names:
                    assert alias.name not in forbidden
            elif isinstance(node, ast.Constant):
                assert not isinstance(node.value, float), (
                    f"float literal {node.value} in {path.name}")


def test_results_json_has_no_float_literals():
    def walk(node, path=""):
        assert not isinstance(node, float), f"float value at {path}"
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")))


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round19_foundation"
    assert manifest["owner"] == "round19-foundation"
    assert manifest["round"] == 19
    assert manifest["prefix"] == "R19FND-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round19_foundation.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round19_foundation.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["check_count"] == 9
    assert manifest["checks_passed"] == 9
    assert manifest["claim_count"] == 12
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
    for required in (
        "tests/test_round19_foundation.py",
        "experiments/round19_foundation/__init__.py",
        "experiments/round19_foundation/core.py",
        "experiments/round19_foundation/sections.py",
        "experiments/round19_foundation/run_all.py",
        "experiments/round19_foundation/notes.md",
        "experiments/round19_foundation/claims.tsv",
    ):
        assert required in manifest["source_sha256"]
    params = manifest["parameters"]
    assert params["no_floating_point"] is True
    assert params["no_randomness"] is True
    assert params["no_wall_clock"] is True
    assert params["no_sibling_lane_import"] is True
    assert params["caps"]["solver_max_n"] == 4
    assert params["caps"]["solver_max_groups"] == 6
    assert params["web_search_startup_response_ids"] == ["my1iywai2lipyw", "my1izjbw93acbr"]
    assert params["source_fetch_response_ids"] == [
        "my1iz5oteyn127", "my1iz8x3mwj7e3", "my1iz96w9zjer4"
    ]
    assert len(params["theorems"]) == 12


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 12
    assert [r["id"] for r in rows] == [f"{k:02d}" for k in range(1, 13)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round19-foundation"
        assert r["round"] == "19"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["strongest_objection"].strip()
    by_id = {r["id"]: r for r in rows}
    assert by_id["02"]["status"] == "proved"
    assert by_id["03"]["status"] == "proved"
    assert by_id["04"]["status"] == "proved"
    assert by_id["05"]["status"] == "proved"
    assert by_id["06"]["status"] == "proved"
    assert by_id["08"]["status"] == "independently reproduced"


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Core exact partition algebra and local compatibility
# ---------------------------------------------------------------------------


def test_partition_algebra_exact():
    assert [len(core.all_partitions(n)) for n in range(1, 5)] == [1, 2, 5, 15]
    assert core.rgs_from_values(["a", "b", "a"]) == (0, 1, 0)
    assert core.class_count((0, 1, 1)) == 2
    assert core.kernel_rgs([10, 20, 10]) == (0, 1, 0)
    # Inclusion direction: refines(a, b) iff ker(a) subseteq ker(b).
    assert core.refines(core.discrete_rgs(3), (0, 1, 1))
    assert not core.refines((0, 1, 1), core.discrete_rgs(3))
    assert core.refines(core.universal_rgs(3), core.universal_rgs(3))
    assert not core.refines(core.universal_rgs(3), (0, 1, 1))
    # Meet = intersection of equivalence relations; identity = universal.
    assert core.meet_rgs((0, 1, 1), (0, 0, 1)) == (0, 1, 2)
    assert core.meet_rgs(core.universal_rgs(3), (0, 1, 1)) == (0, 1, 1)
    assert core.meet_rgs((0, 1, 1), (0, 1, 1)) == (0, 1, 1)
    # Join = transitive closure; identity = discrete.
    assert core.join_rgs((0, 0, 1), (0, 1, 1)) == (0, 0, 0)
    assert core.join_rgs(core.discrete_rgs(3), (0, 1, 1)) == (0, 1, 1)
    # Universal-property spot checks on tables.
    t = core.partition_tables(3)
    a = t["index"][(0, 0, 1)]
    b = t["index"][(0, 1, 1)]
    m = t["meet"][a][b]
    j = t["join"][a][b]
    assert t["partitions"][m] == (0, 1, 2)
    assert t["partitions"][j] == (0, 0, 0)


def test_local_compatibility_theorem_direction_and_empty():
    # Coarse incoming cannot produce fine outgoing.
    coarse_in = [0, 1, 1]
    fine_out = [0, 1, 2]
    assert not core.local_table_exists([coarse_in], fine_out)
    assert not core.local_compatibility_predicted([coarse_in], fine_out)
    # Fine incoming can produce coarse outgoing (discard information).
    assert core.local_table_exists([fine_out], coarse_in)
    assert core.local_compatibility_predicted([fine_out], coarse_in)
    # Two coarse messages can jointly produce a finer map than either alone.
    m1 = [0, 1, 1]
    m2 = [0, 0, 1]
    assert core.local_table_exists([m1, m2], fine_out)
    assert core.local_compatibility_predicted([m1, m2], fine_out)
    # Empty incoming family: only constant outgoing maps are computable.
    assert core.local_table_exists([], [0, 0, 0])
    assert not core.local_table_exists([], [0, 0, 1])
    assert core.local_compatibility_predicted([], [0, 0, 0])
    assert not core.local_compatibility_predicted([], [0, 0, 1])
    # Explicit truth table witness on all X for two coarse inputs.
    table = {}
    for x in range(3):
        table[(m1[x], m2[x])] = fine_out[x]
    assert table == {(0, 0): 0, (1, 0): 1, (1, 1): 2}


# ---------------------------------------------------------------------------
# Model, theorems, conventions, provenance, ledger
# ---------------------------------------------------------------------------


def test_conventions_and_theorems(results):
    conv = results["conventions"]
    for key in [f"M{i}" for i in range(1, 13)]:
        # model_axioms keys have descriptive suffixes
        matches = [k for k in conv["model_axioms"] if k.startswith(key + "_")]
        assert len(matches) == 1 and conv["model_axioms"][matches[0]].strip()
    fields = conv["fields"]
    assert fields["no_floating_point"] is True
    assert fields["no_randomness"] is True
    assert fields["no_wall_clock"] is True
    assert fields["no_sibling_lane_import"] is True
    assert fields["no_third_party_import"] is True
    assert conv["web_search_startup_response_ids"] == ["my1iywai2lipyw", "my1izjbw93acbr"]
    assert conv["source_fetch_response_ids"] == [
        "my1iz5oteyn127", "my1iz8x3mwj7e3", "my1iz96w9zjer4"
    ]
    th = results["theorems"]
    for i in range(1, 13):
        tid = f"R19FND-{i:02d}"
        assert tid in th and th[tid]["title"] and th[tid]["status"]
        assert th[tid]["statement"].strip()
    assert th["R19FND-02"]["status"] == "proved"
    assert th["R19FND-03"]["status"] == "proved"
    assert th["R19FND-04"]["status"] == "proved"
    assert th["R19FND-05"]["status"] == "proved"
    assert th["R19FND-06"]["status"] == "proved"
    assert th["R19FND-08"]["status"] == "independently reproduced"
    assert "SUBSETEQ" in th["R19FND-02"]["direction_warning"]


def test_primary_source_provenance(results):
    sources = {s["key"]: s for s in results["conventions"]["sources"]}
    for key in ("WALSH2012", "HKM2005", "TORONTO2022", "LATTICE_SEARCH"):
        assert key in sources
        s = sources[key]
        assert s["url"].startswith("http")
        assert s["response_id"].strip()
        assert s["used"].strip() and s["caveat"].strip()
    assert sources["WALSH2012"]["response_id"] == "my1iz8x3mwj7e3"
    assert sources["HKM2005"]["response_id"] == "my1iz96w9zjer4"
    assert sources["TORONTO2022"]["response_id"] == "my1iz5oteyn127"


def test_foundational_ledger_separation(results):
    ledger = results["foundational_ledger"]
    assert set(ledger.keys()) == {"definitions", "theorems", "finite_results", "open_questions"}
    defs = ledger["definitions"]
    thms = ledger["theorems"]
    fins = ledger["finite_results"]
    opens = ledger["open_questions"]
    assert len(defs) == 10 and len(thms) == 5 and len(fins) == 5 and len(opens) == 6
    assert [d["id"] for d in defs] == [f"R19FND-D{i}" for i in range(1, 11)]
    assert [t["id"] for t in thms] == [f"R19FND-T{i}" for i in range(1, 6)]
    assert [f["id"] for f in fins] == [f"R19FND-F{i}" for i in range(1, 6)]
    assert [o["id"] for o in opens] == [f"R19FND-O{i}" for i in range(1, 7)]
    claim_ids = {f"R19FND-{i:02d}" for i in range(1, 13)}
    for entry in defs + thms + fins:
        assert entry["claim_id"] in claim_ids
        assert entry["statement"].strip()
    for o in opens:
        assert o["statement"].strip()


# ---------------------------------------------------------------------------
# Solver, certificates, forced closure
# ---------------------------------------------------------------------------


def test_solver_direct_and_empty_fanout():
    net2 = core.template_direct(3, [0, 1, 2], 2)
    r2 = core.solve_network(net2)
    assert r2["feasible"] is False
    assert r2["solution_count"] == 0
    assert r2["infeasibility_certificate"]["kind"] == "exhaustive_declared_domains"
    assert r2["infeasibility_certificate"]["exhausted"] is True
    net3 = core.template_direct(3, [0, 1, 2], 3)
    r3 = core.solve_network(net3)
    assert r3["feasible"] is True
    assert r3["solution_count"] == 1
    assert r3["min_cost"]["total_classes_root_edges"] == 3
    assert r3["min_cost"]["total_communication_bit_ceiling"] == 2
    assert r3["realization"]["verification"]["passed"] is True
    assert r3["realization"]["edge_maps"]["e0"] == [0, 1, 2]
    assert core.brute_force_feasible(net2)["feasible"] is False
    assert core.brute_force_feasible(net3)["feasible"] is True


def test_solver_two_source_joint_meet():
    net = core.template_two_source(4, [0, 1, 2, 3], 2, 2, 4)
    r = core.solve_network(net)
    assert r["feasible"] is True
    assert r["solution_count"] == 6
    assert r["min_cost"]["total_classes_root_edges"] == 8
    assert r["min_cost"]["max_edge_classes"] == 4
    assert r["realization"]["verification"]["passed"] is True
    # Infeasible with constant source messages.
    r_bad = core.solve_network(core.template_two_source(4, [0, 1, 2, 3], 1, 1, 4))
    assert r_bad["feasible"] is False
    assert r_bad["solution_count"] == 0
    # Independent condition confirms the 2x2 grid.
    t = core.partition_tables(4)
    Kd = t["index"][(0, 1, 2, 3)]
    assert sections._two_source_independent(4, Kd, 2, 2, 4) is True
    assert sections._two_source_independent(4, Kd, 1, 1, 4) is False


def test_solver_broadcast_and_fanout_separate():
    net_bad = core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 2)
    r_bad = core.solve_network(net_bad)
    assert r_bad["feasible"] is False
    net_ok = core.template_broadcast(3, [0, 1, 1], [0, 0, 1], 3)
    r_ok = core.solve_network(net_ok)
    assert r_ok["feasible"] is True
    assert r_ok["min_cost"]["total_classes_root_edges"] == 3
    assert r_ok["realization"]["verification"]["passed"] is True
    sep = core.template_fanout_separate(3, [0, 1, 1], [0, 0, 1], 2, 2)
    r_sep = core.solve_network(sep)
    assert r_sep["feasible"] is True
    assert r_sep["min_cost"]["total_classes_root_edges"] == 4
    assert r_sep["realization"]["verification"]["passed"] is True


def test_solver_chain_diamond_and_copy_cost():
    chain = core.template_chain2(3, [0, 1, 2], 3, 3)
    r_chain = core.solve_network(chain)
    assert r_chain["feasible"] is True
    assert r_chain["min_cost"]["total_classes_root_edges"] == 6
    diamond = core.template_diamond(3, [0, 1, 2], [3, 3, 3, 3])
    r_dia = core.solve_network(diamond)
    assert r_dia["feasible"] is True
    assert r_dia["min_cost"]["total_classes_root_edges"] == 10
    assert r_dia["solution_count"] == 15
    assert r_dia["realization"]["verification"]["passed"] is True
    # Copy edge is free: root charged 2 classes, total across all edges 4.
    cp = core.template_fanout_copy(3, [0, 1, 1], 2)
    r_cp = core.solve_network(cp)
    assert r_cp["feasible"] is True
    assert r_cp["min_cost"]["total_classes_root_edges"] == 2
    assert r_cp["min_cost"]["total_classes_all_edges"] == 4
    assert r_cp["min_cost"]["root_edge_count"] == 1
    assert r_cp["min_cost"]["total_edge_count"] == 2
    assert r_cp["realization"]["verification"]["passed"] is True


def test_solver_certificate_tamper_detection():
    net = core.template_chain2(3, [0, 1, 2], 3, 3)
    r = core.solve_network(net)
    cert = json.loads(json.dumps(r["realization"]))
    assert core.verify_realization(net, cert)["passed"] is True
    # Corrupt an edge map.
    bad = json.loads(json.dumps(cert))
    bad["edge_maps"]["e1"][0] = 2
    assert core.verify_realization(net, bad)["passed"] is False
    # Corrupt an output decoder table entry for a reachable tuple.
    bad2 = json.loads(json.dumps(cert))
    entry = bad2["output_decoders"]["o0"]["table"][0]
    entry["output"] = 1 - entry["output"]
    assert core.verify_realization(net, bad2)["passed"] is False


def test_solver_caps_enforced():
    with pytest.raises(ValueError):
        core.solve_network(core.template_direct(5, list(range(5)), 5))


def test_forced_closure_and_partial_extension():
    chain = core.template_chain2(3, [0, 0, 1], 3, 3)
    fc = core.forced_closure(chain)
    assert fc["extendable"] is True
    assert fc["forced_relations"]["e0"] == [0, 1, 2]
    assert fc["forced_relations"]["e1"] == [0, 1, 2]
    # Fixed to the target 2-class kernel: cap-free extendable and feasible.
    f_ok = {"e1": (0, 0, 1)}
    r_ok = core.solve_network(chain, fixed_relations=f_ok)
    assert core.forced_closure(chain, f_ok)["extendable"] is True
    assert r_ok["feasible"] is True
    assert r_ok["realization"]["verification"]["passed"] is True
    # Fixed to a different 2-class partition: output not decodable.
    f_bad = {"e1": (0, 1, 1)}
    r_bad = core.solve_network(chain, fixed_relations=f_bad)
    assert core.forced_closure(chain, f_bad)["extendable"] is False
    assert r_bad["feasible"] is False
    # Cap-free extendable but cap-infringing fixed relation -> capped infeasible.
    direct_cap2 = core.template_direct(3, [0, 1, 2], 2)
    fixed_discrete = {"e0": (0, 1, 2)}
    assert core.forced_closure(direct_cap2, fixed_discrete)["extendable"] is True
    r_cap = core.solve_network(direct_cap2, fixed_relations=fixed_discrete)
    assert r_cap["feasible"] is False
    # Conflicting fixed values on copy edges.
    cp = core.template_fanout_copy(3, [0, 1, 1], 3)
    with pytest.raises(ValueError):
        core.solve_network(cp, fixed_relations={"e0": (0, 1, 1), "e1": (0, 0, 1)})
    fc_conflict = core.forced_closure(cp, {"e0": (0, 1, 1), "e1": (0, 0, 1)})
    assert fc_conflict["extendable"] is False


def test_partition_lattice_certificates(results):
    cert = results["partition_lattice_certificates"]
    assert cert["all_ok"] is True
    assert cert["total_pairs_checked"] == 3762
    rows = {r["n"]: r for r in cert["rows"]}
    assert rows[2]["bell_number"] == 2
    assert rows[3]["bell_number"] == 5
    assert rows[4]["bell_number"] == 15
    assert rows[2]["lattice_triple_checks"] == 8
    assert rows[3]["lattice_triple_checks"] == 125
    assert rows[4]["lattice_triple_checks"] == 3375
    for n in (2, 3, 4):
        r = rows[n]
        assert r["lattice_failures"] == 0
        assert r["single_input"]["mismatches"] == 0
        assert r["joint_two_input"]["mismatches"] == 0
        assert r["single_input"]["predicted_compatible"] == r["single_input"]["actual_compatible"]
        assert r["joint_two_input"]["predicted_compatible"] == r["joint_two_input"]["actual_compatible"]
        assert r["empty_input"]["predicted_compatible"] == 1
        assert r["empty_input"]["actual_compatible"] == 1
    assert rows[2]["distributivity_counterexample"] is None
    assert rows[3]["distributivity_counterexample"] is not None
    assert rows[4]["distributivity_counterexample"] is not None
    assert rows[2]["single_input"]["predicted_compatible"] == 3
    assert rows[3]["single_input"]["predicted_compatible"] == 12
    assert rows[4]["single_input"]["predicted_compatible"] == 60
    assert rows[3]["joint_two_input"]["predicted_compatible"] == 94
    assert rows[4]["joint_two_input"]["predicted_compatible"] == 2188


def test_solver_verification_suite(results):
    suite = results["solver_verification_suite"]
    assert suite["all_ok"] is True
    assert suite["representative_count"] == 15
    assert suite["feasible_instances"] == 8
    assert suite["infeasible_instances"] == 7
    assert suite["certificates_verified"] == 8
    assert suite["verification_failures"] == 0
    assert suite["brute_force_agreements"] == 15
    assert suite["brute_force_mismatches"] == 0
    assert suite["forced_closure_cap_free_agreements"] == 4
    assert suite["forced_closure_cap_free_mismatches"] == 0
    cc = suite["solver_cross_check"]
    assert cc["instances_total"] == 95
    assert cc["agreements"] == 95
    assert cc["mismatches"] is False
    reps = suite["representative_instances"]
    assert reps["two_source_n4_injective_c_2_2_4_feasible"]["solver"]["min_cost"][
        "total_classes_root_edges"] == 8
    assert reps["two_source_n4_injective_c_2_2_4_feasible"]["solver"]["solution_count"] == 6
    assert reps["diamond_n3_injective_unrestricted_feasible"]["solver"]["min_cost"][
        "total_classes_root_edges"] == 10
    assert reps["broadcast_n3_cap2_infeasible"]["solver"]["feasible"] is False
    assert reps["broadcast_n3_cap3_feasible"]["solver"]["feasible"] is True


def test_behavior_enumeration_and_topology_counts(results):
    be = results["behavior_enumeration"]
    assert be["all_ok"] is True
    rows = {r["n"]: r for r in be["rows"]}
    assert rows[2]["binary_functions_total"] == 4
    assert rows[3]["binary_functions_total"] == 8
    assert rows[4]["binary_functions_total"] == 16
    assert rows[2]["normalized_partition_behaviors"] == 2
    assert rows[3]["normalized_partition_behaviors"] == 5
    assert rows[4]["normalized_partition_behaviors"] == 15
    assert all(r["binary_kernel_count_matches"] for r in be["rows"])

    enum = results["enumeration"]
    assert enum["all_predictors_agree"] is True
    assert enum["predictor_mismatches_total"] == 0
    assert enum["total_solver_calls"] == 7425
    fam = enum["families"]
    expected = {
        "direct_n3": (15, 10, 5),
        "direct_n4": (60, 38, 22),
        "chain2_n3": (45, 22, 23),
        "chain2_n4": (240, 104, 136),
        "two_source_n3": (135, 81, 54),
        "two_source_n4": (960, 546, 414),
        "broadcast_n3": (75, 36, 39),
        "broadcast_n4": (900, 360, 540),
        "fanout_separate_n3": (225, 100, 125),
        "fanout_separate_n4": (3600, 1444, 2156),
        "two_index_n3": (1125, 627, 498),
        "diamond_n3": (15, 10, 5),
        "diamond_n4": (30, 9, 21),
    }
    for key, (tot, feas, infeas) in expected.items():
        assert fam[key]["total_pairs"] == tot
        assert fam[key]["feasible_pairs"] == feas
        assert fam[key]["infeasible_pairs"] == infeas
        if "predictor_mismatches" in fam[key]:
            assert fam[key]["predictor_mismatches"] == 0
    assert fam["broadcast_n3"]["predictor"].startswith("feasible iff")
    assert fam["two_source_n4"]["grid_note"].strip()


def test_minimal_infeasible_and_organization_gap(results):
    mi = results["minimal_infeasible_examples"]
    assert mi["all_ok"] is True
    assert len(mi["examples"]) == 5
    for name, ex in mi["examples"].items():
        assert ex["ok"] is True
        assert ex["feasible"] is False
        assert ex["brute_force"]["feasible"] is False
        assert ex["infeasibility_certificate"]["exhausted"] is True
    assert mi["contrast_witnesses"]["broadcast_n3_cap3_feasible"] is True
    assert mi["contrast_witnesses"]["two_index_n3_2_2_3_feasible"] is True
    assert mi["contrast_witnesses"]["fanout_separate_n3_2_2_feasible"] is True

    gap = results["organization_gap_examples"]
    assert gap["all_ok"] is True
    inst = gap["instance"]
    assert inst["n"] == 3
    assert inst["cap_e0"] == 3
    assert inst["C_realizable_classes"] == 3
    assert inst["C_local_bounds_classes"] == 2
    assert inst["organization_gap_classes"] == 1
    assert inst["solver_feasible"] is True
    assert inst["realization_verification"]["passed"] is True
    assert gap["cap2_obstruction"]["globally_feasible"] is False
    assert gap["cap2_obstruction"]["brute_force_agrees"] is True
    assert gap["separate_edges_witness_cap2_each"]["feasible"] is True


def test_capacity_monotonicity_extension_and_nonclosure(results):
    cm = results["capacity_monotonicity"]
    assert cm["all_ok"] is True
    assert len(cm["rows"]) == 3
    for row in cm["rows"]:
        if row["low_feasible"]:
            assert row["high_feasible"] is True
            assert row["high_min_classes"] <= row["low_min_classes"]
    pe = results["partial_extension_checks"]
    assert pe["all_ok"] is True
    nc = results["capacitated_nonclosure_witness"]
    assert nc["both_within_cap"] is True
    assert nc["meet_violates_cap"] is True
    assert nc["R1_class_count"] == 2 and nc["R2_class_count"] == 2
    assert nc["meet_class_count"] == 3


def test_network_signature_and_templates():
    net = core.template_diamond(3, [0, 1, 2], [3, 3, 3, 3])
    r = core.solve_network(net)
    sig = core.network_signature(net, r["realization"])
    topo = sig["topology"]
    assert topo["vertex_count"] == 3
    assert topo["edge_count_total"] == 4
    assert topo["source_edge_count"] == 1
    assert topo["internal_edge_count"] == 3
    assert topo["edge_group_count"] == 4
    assert topo["depth_internal_vertices_to_output"] == 2
    assert topo["max_vertex_indegree"] == 2
    assert topo["declared_geometry"] == "none"
    assert sig["boundary_input_alphabets"] == {"id": 3}
    assert sig["realized_cost"]["total_classes_root_edges"] == 10
    assert r["search"]["exhausted"] is True
    assert r["search"]["solver_caps"] == {"max_n": 4, "max_groups": 6}


def test_obstruction_register_and_summary(results):
    obs = results["obstruction_register"]
    assert [o["id"] for o in obs] == [f"O{i}" for i in range(1, 9)]
    assert all(o["statement"].strip() for o in obs)
    summary = results["summary"]
    assert summary["check_count"] == 9
    assert summary["checks_passed"] == 9
    assert summary["all_checks_passed"] is True
    assert all(c["ok"] for c in summary["checks"])
