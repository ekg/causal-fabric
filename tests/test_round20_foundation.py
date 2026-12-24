"""Tests for the Round-20 lane `round20_foundation`.

Exact integer assertions only; no float certificates.  Checks schema, manifest,
determinism, no-sibling/no-random/no-clock imports, declared operational model,
local quotient-factorization including empty meet, constructive decoder
extension/inaccessible tuples, capacity coding, derived partition semantics,
full-DAG soundness/converse witness reconstruction, the exact solver/selector/
optimizer, separation of P1/P2/P3, hidden-assumption counterexamples, bounded
enumerations, claims ledger and scope limitations.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from pathlib import Path

import pytest

from experiments.round20_foundation import core, run_all, sections

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_foundation"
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
    allowed_lane = "experiments.round20_foundation"
    forbidden = {"random", "time", "datetime", "numpy", "scipy", "secrets"}
    stdlib_allowed = {"__future__", "hashlib", "json", "pathlib", "functools",
                      "itertools", "typing", "copy"}
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py",
                 LANE_DIR / "run_all.py", LANE_DIR / "__init__.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    assert alias.name not in forbidden, f"forbidden import {alias.name}"
                    assert top in stdlib_allowed, f"unexpected import {alias.name} in {path.name}"
                    assert (not alias.name.startswith("experiments.")
                            or alias.name.startswith(allowed_lane)), (
                        f"sibling import {alias.name} in {path.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                top = mod.split(".")[0] if mod else ""
                if node.level > 0:
                    # Relative import within this lane only.
                    assert mod in ("", "core", "sections", "run_all"), (
                        f"unexpected relative import {mod} in {path.name}")
                else:
                    assert mod not in forbidden, f"forbidden from-import {mod}"
                    assert top in stdlib_allowed, f"unexpected from-import {mod} in {path.name}"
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
                assert isinstance(k, str), f"non-string JSON key at {path}"
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(json.loads(RESULTS_PATH.read_text(encoding="utf-8")))


def test_manifest_hashes_match_committed_files():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["lane"] == "round20_foundation"
    assert manifest["owner"] == "round20-foundation"
    assert manifest["round"] == 20
    assert manifest["prefix"] == "R20FND-"
    assert manifest["results_file"] == "data/results.json"
    assert manifest["command"] == "python3 -m experiments.round20_foundation.run_all"
    assert manifest["test_command"] == "python3 -m pytest -q tests/test_round20_foundation.py"
    assert manifest["all_checks_passed"] is True
    assert manifest["check_count"] == 9
    assert manifest["checks_passed"] == 9
    assert manifest["claim_count"] == 13
    rp = LANE_DIR / manifest["results_file"]
    assert _sha256(rp) == manifest["results_sha256"]
    assert rp.stat().st_size == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), f"missing source {rel}"
        assert _sha256(p) == want, f"hash mismatch {rel}"
        assert (rel.startswith("experiments/round20_foundation/")
                or rel == "tests/test_round20_foundation.py"), f"unowned source {rel}"
    for required in (
        "tests/test_round20_foundation.py",
        "experiments/round20_foundation/__init__.py",
        "experiments/round20_foundation/core.py",
        "experiments/round20_foundation/sections.py",
        "experiments/round20_foundation/run_all.py",
        "experiments/round20_foundation/notes.md",
        "experiments/round20_foundation/claims.tsv",
    ):
        assert required in manifest["source_sha256"]
    params = manifest["parameters"]
    assert params["no_floating_point"] is True
    assert params["no_randomness"] is True
    assert params["no_wall_clock"] is True
    assert params["no_sibling_lane_import"] is True
    assert params["no_third_party_import"] is True
    assert params["no_primary_source_imported"] is True
    assert params["model_axiom_count"] == 12
    assert params["caps"]["solver_max_n"] == 4
    assert params["caps"]["solver_max_wires"] == 6
    assert params["caps"]["max_table_entries_per_node"] == 4096
    assert len(params["theorems"]) == 13
    assert manifest["solver_entrypoint"] == "experiments.round20_foundation.core.solve_network"
    assert manifest["selection_entrypoint"] == "experiments.round20_foundation.core.select_simultaneous"
    assert manifest["optimization_entrypoint"] == "experiments.round20_foundation.core.attain_global_minimum"


def test_claims_ledger_schema():
    with CLAIMS_PATH.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS
        rows = list(reader)
    assert len(rows) == 13
    assert [r["id"] for r in rows] == [f"{k:02d}" for k in range(1, 14)]
    for r in rows:
        assert r["status"] in ALLOWED_STATUS
        assert r["owner"] == "round20-foundation"
        assert r["round"] == "20"
        assert r["claim"].strip() and r["evidence"].strip()
        assert r["assumptions"].strip() and r["strongest_objection"].strip()
    by_id = {r["id"]: r for r in rows}
    for key in ("02", "03", "04", "05", "06", "08", "09", "10", "11", "12"):
        assert by_id[key]["status"] == "proved"


def test_determinism_committed_results_equal_rebuild(results):
    rebuilt = json.dumps(run_all.build_results(), indent=2, sort_keys=True) + "\n"
    assert rebuilt == RESULTS_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# Core exact partition algebra and local factorization
# ---------------------------------------------------------------------------


def test_partition_algebra_and_empty_meet_top():
    assert [len(core.all_partitions(n)) for n in range(1, 5)] == [1, 2, 5, 15]
    assert core.rgs_from_values(["a", "b", "a"]) == (0, 1, 0)
    assert core.is_canonical_rgs((0, 1, 1), 3)
    assert not core.is_canonical_rgs((0, 0, 2), 3)
    assert not core.is_canonical_rgs((1, 0, 0), 3)
    # Inclusion direction: refines(a,b) iff ker(a) subseteq ker(b).
    assert core.refines(core.discrete_rgs(3), (0, 1, 1))
    assert not core.refines((0, 1, 1), core.discrete_rgs(3))
    assert core.refines(core.universal_rgs(3), core.universal_rgs(3))
    assert not core.refines(core.universal_rgs(3), (0, 1, 1))
    # Meet is intersection of relations; empty meet is top = universal relation.
    assert core.meet_rgs((0, 1, 1), (0, 0, 1)) == (0, 1, 2)
    assert core.meet_rgs(core.universal_rgs(3), (0, 1, 1)) == (0, 1, 1)
    assert core.meet_kernels([], 3) == core.universal_rgs(3)
    assert core.meet_kernels([(0, 1, 1), (0, 0, 1)], 3) == (0, 1, 2)


def test_local_factorization_theorem_direction_and_empty():
    coarse_in = [0, 1, 1]
    fine_out = [0, 1, 2]
    assert not core.local_table_exists([coarse_in], fine_out)
    assert not core.local_factorization_condition([core.kernel_rgs(coarse_in)],
                                                   core.kernel_rgs(fine_out))
    assert core.local_table_exists([fine_out], coarse_in)
    assert core.local_factorization_condition([core.kernel_rgs(fine_out)],
                                               core.kernel_rgs(coarse_in))
    m1 = [0, 1, 1]
    m2 = [0, 0, 1]
    assert core.local_table_exists([m1, m2], fine_out)
    assert core.local_factorization_condition(
        [core.kernel_rgs(m1), core.kernel_rgs(m2)], core.kernel_rgs(fine_out)
    )
    # Empty incoming family: intersection is top => only constant output.
    assert core.local_table_exists([], [0, 0, 0])
    assert not core.local_table_exists([], [0, 0, 1])
    assert core.local_factorization_condition([], core.universal_rgs(3))
    assert not core.local_factorization_condition([], (0, 1, 1))
    # Conflict witness is produced when the condition fails.
    ext = core.constructive_decoder_extension([[0, 0, 0]], [0, 1, 1],
                                              [[0]], [0, 1], fill_symbol=0)
    assert ext["well_defined"] is False
    assert ext["conflict"]["tuple"] == [0]
    assert ext["conflict"]["out_values"] == [0, 1]


def test_exhaustive_local_certificates(results):
    cert = results["local_factorization"]
    assert cert["totals"]["mismatches"] == 0
    assert cert["totals"]["checks"] == 7955
    per = cert["per_n"]
    assert per["2"]["single_input"] == {"total": 4, "predicted_true": 3,
                                        "actual_true": 3, "mismatches": 0}
    assert per["3"]["single_input"] == {"total": 25, "predicted_true": 12,
                                        "actual_true": 12, "mismatches": 0}
    assert per["4"]["single_input"] == {"total": 225, "predicted_true": 60,
                                        "actual_true": 60, "mismatches": 0}
    assert per["2"]["two_input"] == {"total": 8, "predicted_true": 7,
                                     "actual_true": 7, "mismatches": 0}
    assert per["3"]["two_input"] == {"total": 125, "predicted_true": 94,
                                     "actual_true": 94, "mismatches": 0}
    assert per["4"]["two_input"] == {"total": 3375, "predicted_true": 2188,
                                     "actual_true": 2188, "mismatches": 0}
    for n in ("2", "3", "4"):
        assert per[n]["empty_input"]["compatible"] == 1
        assert per[n]["empty_input"]["mismatches"] == 0
        assert per[n]["restricted_unary_two_input"]["mismatches"] == 0
        assert per[n]["restricted_unary_empty_input"]["compatible"] == 1
    assert per["3"]["three_input"] == {"total": 625, "predicted_true": 558,
                                       "actual_true": 558, "mismatches": 0}


# ---------------------------------------------------------------------------
# Constructive extension, inaccessible tuples and capacity coding
# ---------------------------------------------------------------------------


def test_constructive_extension_and_inaccessible_tuple_count():
    in_maps = [[0, 1, 0], [0, 0, 1]]
    out_map = [0, 1, 1]
    ext0 = core.constructive_decoder_extension(
        in_maps, out_map, [[0, 1], [0, 1]], [0, 1], fill_symbol=0
    )
    ext1 = core.constructive_decoder_extension(
        in_maps, out_map, [[0, 1], [0, 1]], [0, 1], fill_symbol=1
    )
    assert ext0["well_defined"] and ext1["well_defined"]
    assert ext0["reachable_count"] == 3
    assert ext0["inaccessible_count"] == 1
    assert ext0["inaccessible_tuples"] == ((1, 1),)
    assert ext0["total_domain_size"] == 4
    assert ext0["extension_count"] == 2
    assert ext0["table"][(1, 1)] == 0
    assert ext1["table"][(1, 1)] == 1
    for key in ext0["reachable_tuples"]:
        assert ext0["table"][key] == ext1["table"][key]
    # Both total extensions satisfy the equation for every x in X.
    for table in (ext0["table"], ext1["table"]):
        for x in range(3):
            assert table[(in_maps[0][x], in_maps[1][x])] == out_map[x]
    assert ext0["table"] != ext1["table"]
    with pytest.raises(ValueError):
        core.constructive_decoder_extension(
            in_maps, out_map, [[0, 1], [0, 1]], [0, 1], fill_symbol=5
        )


def test_capacity_coding_exact(results):
    assert [core.bit_ceiling(k) for k in range(1, 9)] == [0, 1, 2, 2, 3, 3, 3, 3]
    for k in range(1, 9):
        b = core.bit_ceiling(k)
        assert pow(2, b) >= k
        assert b == 0 or pow(2, b - 1) < k
        codes = core.canonical_binary_code(k)
        assert len(codes) == k and len(set(codes)) == k
        assert all(len(c) == b for c in codes)
    r = (0, 1, 1, 2)
    cert = core.capacity_code_certificate(r)
    assert cert["class_count"] == 3
    assert cert["bit_ceiling"] == 2
    assert cert["codes_injective"] and cert["minimal_bit_length"] and cert["roundtrip_ok"]
    assert cert["all_code_lengths_equal_bit_ceiling"] is True
    assert core.codebook_fits(3, 2) is False
    assert core.codebook_fits(3, 3) is True
    assert core.effective_capacity(4, 3, 2) == 2
    assert core.class_codebook((5, 6, 7), 2) == (5, 6)
    with pytest.raises(ValueError):
        core.class_codebook((0, 1), 3)
    cap = results["capacity_coding"]
    assert cap["totals"] == {"partitions_checked": 22, "mismatches": 0}
    assert cap["bit_ceiling_values"] == {
        "1": 0, "2": 1, "3": 2, "4": 2, "5": 3, "6": 3, "7": 3, "8": 3
    }


# ---------------------------------------------------------------------------
# Typed DAG validation, operational verification and derived semantics
# ---------------------------------------------------------------------------


def test_compile_typed_dag_and_invalid_declarations():
    net = core.template_inaccessible_network()
    comp = core.compile_network(net)
    assert comp["n"] == 3
    assert comp["wire_order"] == ("w0", "w1", "w2")
    assert comp["topo_order"] == ("s0", "s1", "g0", "t0")
    assert comp["wire_producer"] == {"w0": "s0", "w1": "s1", "w2": "g0"}
    assert comp["wires"]["w0"]["effective_capacity"] == 2
    assert comp["nodes"]["g0"]["table_domain_size"] == 4
    assert comp["nodes"]["t0"]["demand_rgs"] == (0, 1, 1)

    base = core.template_direct(3, [0, 1, 2], [0, 1, 2], 3)
    import copy

    def bad(mutator):
        clone = copy.deepcopy(base)
        mutator(clone)
        return clone

    bad_nets = [
        bad(lambda d: d.__setitem__("topo_order", ["t0", "s0"])),
        bad(lambda d: d["nodes"][1].__setitem__("demand", [0, 1])),
        bad(lambda d: d["nodes"][1].__setitem__("in", [])),
        bad(lambda d: d["wires"][0].__setitem__("capacity", 0)),
        bad(lambda d: d["wires"][0].__setitem__("alphabet", [0, 0, 1])),
        bad(lambda d: d["wires"].append({"id": "w_unused", "alphabet": [0, 1], "capacity": 2})),
        bad(lambda d: d["observations"][0].__setitem__("values", [0, "x", 2])),
        bad(lambda d: d["nodes"][1].__setitem__("kind", "mystery")),
    ]
    for net_bad in bad_nets:
        with pytest.raises(ValueError):
            core.compile_network(net_bad)


def test_operational_verification_P1_tamper_and_derived_relations():
    net = core.template_direct(3, [0, 1, 2], [0, 1, 2], 3)
    sol = core.solve_network(net)
    assert sol["feasible"] is True
    assert sol["feasible_count"] == 1
    assert sol["min_cost"]["total_message_classes"] == 3
    assert sol["verification"]["ok"] is True
    assert sol["roundtrip_relations_match"] is True
    witness = core.build_operational_witness(net, sol["best_relations"])
    ver = core.verify_operational_realization(net, witness)
    assert ver["ok"] is True
    assert ver["checks"]["x_evaluated"] == 3
    assert ver["checks"]["equations"] == 2 * 3
    assert ver["checks"]["capacities"] == 1
    assert ver["checks"]["messages"] == 1
    # Tampered total table entry fails exact verification.
    tampered = {
        "messages": {w: tuple(v) for w, v in witness["messages"].items()},
        "tables": {nid: dict(tbl) for nid, tbl in witness["tables"].items()},
    }
    tampered["tables"]["t0"][(0,)] = 1
    bad_ver = core.verify_operational_realization(net, tampered)
    assert bad_ver["ok"] is False and bad_ver["error_count"] == 1
    # Same witness against capacity-2 declaration fails capacity check.
    cap2_net = core.template_direct(3, [0, 1, 2], [0, 1, 2], 2)
    cap_ver = core.verify_operational_realization(cap2_net, witness)
    assert cap_ver["ok"] is False and cap_ver["error_count"] == 1
    # Derived partition semantics: extraction recovers the source assignment.
    extracted = core.relation_assignment_from_realization(net, witness)
    assert extracted == sol["best_relations"]
    rel_report = core.verify_relation_assignment(net, extracted, check_codebook=True)
    assert rel_report["ok"] is True
    assert rel_report["wire_classes"] == {"w0": 3}
    # A relation violating the sink meet condition is rejected.
    assert core.verify_relation_assignment(net, {"w0": (0, 0, 1)})["ok"] is False


def test_source_observation_kernel_restriction():
    # Observation has kernel (0,0,1) (2 classes); source message cannot be the
    # finer discrete partition even though capacity and alphabet allow 3.
    net = core.template_direct(
        3, [0, 1, 2], [0, 1, 2], 3,
        wire_alphabet=[0, 1, 2],
        observation_values=[0, 0, 1],
        observation_alphabet=[0, 1],
    )
    comp = core.compile_network(net)
    assert comp["observations"]["obs"]["kernel_rgs"] == (0, 0, 1)
    bad = core.verify_relation_assignment(net, {"w0": (0, 1, 2)})
    assert bad["ok"] is False
    res = core.solve_network(net)
    assert res["feasible"] is False
    assert res["infeasibility_certificate"]["exhausted"] is True


# ---------------------------------------------------------------------------
# Full DAG converse with witness reconstruction
# ---------------------------------------------------------------------------


def test_converse_witness_reconstruction_all_declared_cases(results):
    R1 = (0, 0, 1, 1)
    R2 = (0, 1, 0, 1)
    cases = [
        ("direct_n3_cap3", core.template_direct(3, [0, 1, 2], [0, 1, 2], 3), None),
        ("broadcast_n3_cap3", core.template_broadcast_capacity_counterexample(3), None),
        ("two_source_n3_cap2_cap2",
         core.template_two_source_sink(3, [0, 1, 2], [0, 1, 2], 2, 2), None),
        ("three_wire_n3_cap2",
         core.template_three_wire_sink(3, [0, 1, 2], [0, 1, 2], 2, [0, 1],
                                       [0, 1, 2], [0, 1, 2]), None),
        ("restricted_gate_fixed", core.template_restricted_gate_network(),
         {"w0": [R1], "w1": [R2]}),
        ("inaccessible_fixed", core.template_inaccessible_network(),
         {"w0": [(0, 1, 0)], "w1": [(0, 0, 1)]}),
    ]
    total = 0
    for name, net, ld in cases:
        comp = core.compile_network(net)
        enum = core.enumerate_feasible_relations(net, ld, comp=comp)
        assert enum["feasible_count"] > 0, name
        for rels in enum["relations"]:
            witness = core.build_operational_witness(net, rels, comp=comp)
            ver = core.verify_operational_realization(net, witness, comp=comp)
            assert ver["ok"] is True, (name, ver["errors"])
            extracted = core.relation_assignment_from_realization(net, witness, comp=comp)
            assert extracted == rels, name
            assert core.verify_relation_assignment(net, extracted, comp=comp)["ok"] is True
            total += 1
    assert total == 52
    assert results["dag_soundness"]["totals"] == {
        "witnesses_verified": 52,
        "operational_failures": 0,
        "extraction_mismatches": 0,
        "relation_check_failures": 0,
    }


def test_inaccessible_tuple_witness_nonuniqueness_network_level():
    net = core.template_inaccessible_network()
    ld = {"w0": [(0, 1, 0)], "w1": [(0, 0, 1)]}
    sol = core.attain_global_minimum(net, ld, verify=True)
    assert sol["feasible"] and sol["feasible_count"] == 1
    assert sol["best_relations"] == {"w0": (0, 1, 0), "w1": (0, 0, 1),
                                     "w2": (0, 1, 1)}
    w0 = core.build_operational_witness(net, sol["best_relations"], fill_symbols={"g0": 0})
    w1 = core.build_operational_witness(net, sol["best_relations"], fill_symbols={"g0": 1})
    assert core.verify_operational_realization(net, w0)["ok"] is True
    assert core.verify_operational_realization(net, w1)["ok"] is True
    assert w0["messages"] == w1["messages"]
    assert w0["tables"]["g0"][(1, 1)] == 0
    assert w1["tables"]["g0"][(1, 1)] == 1
    assert w0["tables"]["g0"] != w1["tables"]["g0"]
    for nid in w0["tables"]:
        if nid != "g0":
            assert w0["tables"][nid] == w1["tables"][nid]
    report = w0["extension_reports"]["g0"]
    assert report["reachable_count"] == 3
    assert report["inaccessible_count"] == 1
    assert report["extension_count"] == 2
    assert report["inaccessible_tuples"] == [[1, 1]]


# ---------------------------------------------------------------------------
# Exact solver, selector, optimizer and brute-force cross-check
# ---------------------------------------------------------------------------


def test_solver_exact_representative_cases_and_cross_checks(results):
    net_cap2 = core.template_direct(3, [0, 1, 2], [0, 1, 2], 2)
    r2 = core.solve_network(net_cap2)
    assert r2["feasible"] is False and r2["feasible_count"] == 0
    assert r2["min_cost"] is None and r2["realization"] is None
    assert r2["infeasibility_certificate"]["kind"] == "exhaustive_finite_domains"
    assert r2["infeasibility_certificate"]["exhausted"] is True

    net_cap3 = core.template_direct(3, [0, 1, 2], [0, 1, 2], 3)
    r3 = core.solve_network(net_cap3)
    assert r3["feasible"] is True and r3["feasible_count"] == 1
    assert r3["min_cost"]["total_message_classes"] == 3
    assert r3["min_cost"]["total_bit_ceiling"] == 2
    assert r3["verification"]["ok"] is True

    # Demand with 2 classes at cap3: two feasible assignments (2-class and discrete).
    k1 = core.template_direct(3, [0, 1, 1], [0, 1], 3)
    rk1 = core.solve_network(k1)
    assert rk1["feasible_count"] == 2
    assert rk1["min_cost"]["total_message_classes"] == 2

    # Two sources n=3 and n=4 cap2 each: six crossing pairs, min 4 classes.
    for n in (3, 4):
        ts = core.template_two_source_sink(
            n, list(range(n)), list(range(n)), 2, 2
        )
        r = core.solve_network(ts)
        assert r["feasible"] is True and r["feasible_count"] == 6
        assert r["min_cost"]["total_message_classes"] == 4
        b = core.brute_force_relations(ts)
        assert b["feasible_count"] == 6 and b["min_classes"] == 4

    # Three-wire n=4 cap2 trap exact counts.
    trap = core.template_three_wire_sink(
        4, [0, 1, 2, 3], [0, 1, 2, 3], 2, [0, 1],
        [0, 1, 2, 3], [0, 1, 2, 3]
    )
    rt = core.solve_network(trap)
    assert rt["feasible"] is True and rt["feasible_count"] == 210
    assert rt["min_cost"]["total_message_classes"] == 5
    assert rt["verification"]["ok"] is True
    bt = core.brute_force_relations(trap)
    assert bt["feasible_count"] == 210 and bt["min_classes"] == 5

    suite = results["solver_verification_suite"]["totals"]
    assert suite == {
        "case_count": 11,
        "expected_mismatches": 0,
        "brute_force_mismatches": 0,
        "witness_failures": 0,
        "infeasibility_certificate_failures": 0,
    }


def test_select_P2_local_nonempty_not_sufficient_and_fanout_separate():
    b2 = core.template_broadcast_capacity_counterexample(2)
    sel2 = core.select_simultaneous(b2)
    assert sel2["all_local_domains_nonempty"] is True
    assert sel2["local_domain_sizes"] == {"w0": 4}
    assert sel2["feasible"] is False
    assert sel2["selection"] is None
    assert sel2["infeasibility_certificate"]["exhausted"] is True
    assert sel2["search"]["exhausted"] is True

    b3 = core.template_broadcast_capacity_counterexample(3)
    sel3 = core.select_simultaneous(b3)
    assert sel3["feasible"] is True
    assert sel3["selection"] == {"w0": (0, 1, 2)}
    assert sel3["operational_verification"]["ok"] is True
    assert sel3["roundtrip_relations_match"] is True

    # Separate fanout: two charged wires of cap2 each realize the two demands.
    sep = core.template_fanout_separate(
        n=3, demand1=[0, 1, 1], demand1_alphabet=[0, 1],
        demand2=[0, 0, 1], demand2_alphabet=[0, 1], capacity=2,
        wire_alphabet=[0, 1, 2], observation_values=[0, 1, 2],
        observation_alphabet=[0, 1, 2],
    )
    sel_sep = core.select_simultaneous(sep)
    assert sel_sep["feasible"] is True
    assert sel_sep["operational_verification"]["ok"] is True
    full = core.attain_global_minimum(sep, verify=True)
    assert full["feasible"] is True
    assert full["min_cost"]["total_message_classes"] == 4


def test_attain_P3_local_bound_and_coordinatewise_local_minima():
    b3 = core.template_broadcast_capacity_counterexample(3)
    r = core.attain_global_minimum(b3, verify=True)
    assert r["feasible"] is True and r["feasible_count"] == 1
    assert r["min_cost"]["total_message_classes"] == 3
    assert r["local_minimum_bound"]["sum_min_classes"] == 1
    assert r["bound_attained"] is False
    assert r["organization_gap_classes"] == 2

    trap = core.template_three_wire_sink(
        4, [0, 1, 2, 3], [0, 1, 2, 3], 2, [0, 1],
        [0, 1, 2, 3], [0, 1, 2, 3]
    )
    cm = core.coordinatewise_local_minima(trap)
    assert cm["feasible"] is True and cm["feasible_count"] == 210
    assert cm["global_min_classes"] == 5
    assert cm["local_minima_count"] == 114
    assert cm["non_global_local_minima_count"] == 96
    hist = {}
    for item in cm["local_minima"]:
        hist[str(item["classes"])] = hist.get(str(item["classes"]), 0) + 1
    assert hist == {"5": 18, "6": 96}
    clean = {"w0": (0, 0, 0, 1), "w1": (0, 0, 1, 0), "w2": (0, 1, 0, 0)}
    assert core.verify_relation_assignment(trap, clean)["ok"] is True
    assert any({w: tuple(v) for w, v in item["relations"].items()} == clean
               for item in cm["local_minima"])
    # The clean witness has cost 6 and no strictly improving single-wire change.
    comp = core.compile_network(trap)
    domains = core.resolve_local_domains(trap, None, comp)
    improving = 0
    for wid in comp["wire_order"]:
        cur_k = core.class_count(clean[wid])
        for cand in domains[wid]:
            if core.class_count(cand) >= cur_k:
                continue
            trial = dict(clean)
            trial[wid] = cand
            if core.verify_relation_assignment(trap, trial, comp=comp)["ok"]:
                improving += 1
    assert improving == 0


# ---------------------------------------------------------------------------
# Hidden-assumption counterexamples
# ---------------------------------------------------------------------------


def test_counterexample_fixed_codebooks():
    net = core.template_fixed_codebook_counterexample()
    comp = core.compile_network(net)
    assert comp["wires"]["w0"]["capacity"] == 3
    assert comp["wires"]["w0"]["alphabet"] == (0, 1)
    assert comp["wires"]["w0"]["effective_capacity"] == 2
    assert core.verify_relation_assignment(
        net, {"w0": (0, 1, 2)}, check_codebook=False
    )["ok"] is True
    assert core.verify_relation_assignment(
        net, {"w0": (0, 1, 2)}, check_codebook=True
    )["ok"] is False
    res = core.solve_network(net)
    assert res["feasible"] is False
    assert res["infeasibility_certificate"]["exhausted"] is True


def test_counterexample_restricted_gates():
    R1 = (0, 0, 1, 1)
    R2 = (0, 1, 0, 1)
    D = (0, 1, 2, 3)
    assert core.local_factorization_condition([R1, R2], D) is True
    assert core.local_table_exists([R1, R2], D) is True
    assert core.unary_restricted_kernel_condition([R1, R2], D) is False
    assert core.unary_restricted_gate_exists([R1, R2], D) is False
    net = core.template_restricted_gate_network()
    ld = {"w0": [R1], "w1": [R2]}
    sol = core.attain_global_minimum(net, ld, verify=True)
    assert sol["feasible"] is True and sol["feasible_count"] == 1
    assert sol["min_cost"]["total_message_classes"] == 8
    assert sol["best_relations"]["w2"] == D
    assert sol["verification"]["ok"] is True
    report = core.unary_restricted_relation_report(net, sol["best_relations"])
    assert report["ok"] is False
    assert [v["node"] for v in report["violations"]] == ["g0"]
    # Unary restricted biconditional agrees exhaustively on n=2,3,4.
    for n in (2, 3, 4):
        for a in core.all_partitions(n):
            for b in core.all_partitions(n):
                for c in core.all_partitions(n):
                    assert core.unary_restricted_kernel_condition([a, b], c) == \
                        core.unary_restricted_gate_exists([a, b], c)


def test_counterexample_inaccessible_tuples_and_capacities():
    ext = core.constructive_decoder_extension(
        [[0, 1, 0], [0, 0, 1]], [0, 1, 1], [[0, 1], [0, 1]], [0, 1]
    )
    assert ext["well_defined"] is True
    assert ext["reachable_count"] == 3
    assert ext["inaccessible_count"] == 1
    assert ext["extension_count"] == 2
    assert ext["inaccessible_tuples"] == ((1, 1),)

    A = (0, 1, 1)
    B = (0, 0, 1)
    assert core.class_count(A) == 2 and core.class_count(B) == 2
    assert core.class_count(core.meet_rgs(A, B)) == 3

    b2 = core.template_broadcast_capacity_counterexample(2)
    rb2 = core.attain_global_minimum(b2, verify=False)
    assert rb2["feasible"] is False and rb2["feasible_count"] == 0
    assert rb2["all_local_domains_nonempty"] is True
    assert rb2["local_minimum_bound"]["sum_min_classes"] == 1
    for demand in ([0, 1, 1], [0, 0, 1]):
        single = core.template_direct(3, demand, [0, 1], 2)
        rs = core.attain_global_minimum(single, verify=False)
        assert rs["feasible"] is True
        assert rs["min_cost"]["total_message_classes"] == 2

    b3 = core.template_broadcast_capacity_counterexample(3)
    rb3 = core.attain_global_minimum(b3, verify=False)
    assert rb3["feasible"] is True
    assert rb3["feasible_count"] == 1
    assert rb3["min_cost"]["total_message_classes"] == 3
    assert rb3["local_minimum_bound"]["sum_min_classes"] == 1
    assert rb3["bound_attained"] is False
    assert rb3["organization_gap_classes"] == 2


# ---------------------------------------------------------------------------
# Bounded enumeration, checks and scope
# ---------------------------------------------------------------------------


def test_bounded_behavior_enumeration_and_result_checks(results):
    bounded = results["bounded_enumeration"]
    assert bounded["totals"] == {
        "solver_calls": 1050,
        "predictor_mismatches": 0,
        "min_cost_mismatches": 0,
    }
    direct_n3 = bounded["families"]["direct"]["n3"]["per_cap"]
    assert {k: v["feasible"] for k, v in direct_n3.items()} == {"1": 1, "2": 4, "3": 5}
    direct_n4 = bounded["families"]["direct"]["n4"]["per_cap"]
    assert {k: v["feasible"] for k, v in direct_n4.items()} == {
        "1": 1, "2": 8, "3": 14, "4": 15
    }
    bcast_n3 = bounded["families"]["broadcast"]["n3"]["per_cap"]
    assert {k: v["feasible"] for k, v in bcast_n3.items()} == {"1": 1, "2": 10, "3": 25}
    bcast_n4 = bounded["families"]["broadcast"]["n4"]["per_cap"]
    assert {k: v["feasible"] for k, v in bcast_n4.items()} == {
        "1": 1, "2": 22, "3": 112, "4": 225
    }

    assert results["summary"] == {
        "check_count": 9,
        "checks_passed": 9,
        "all_checks_passed": True,
    }
    for check in results["checks"]:
        assert check["passed"] is True
    names = [c["name"] for c in results["checks"]]
    assert names == [
        "model_and_compiled_networks",
        "local_factorization_exhaustive",
        "capacity_coding_exhaustive",
        "derived_partition_semantics_and_converse_witness",
        "solver_exactness_and_certificates",
        "three_problem_separation",
        "hidden_assumption_counterexamples",
        "bounded_behavior_enumeration",
        "theorem_ledger_consistency",
    ]


def test_theorems_ledger_limitations_and_scope(results):
    conv = results["conventions"]
    assert conv["lane"] == "round20_foundation"
    for key in [f"M{i}" for i in range(1, 13)]:
        matches = [k for k in conv["model_axioms"] if k.startswith(key + "_")]
        assert len(matches) == 1 and conv["model_axioms"][matches[0]].strip()
    fields = conv["fields"]
    assert fields["no_floating_point"] is True
    assert fields["no_randomness"] is True
    assert fields["no_wall_clock"] is True
    assert fields["no_third_party_import"] is True
    assert fields["no_sibling_lane_import"] is True
    assert fields["no_root_file_edits"] is True
    assert conv["no_primary_source_imported"] is True

    th = results["theorems"]
    for i in range(1, 14):
        tid = f"R20FND-{i:02d}"
        assert tid in th and th[tid]["title"] and th[tid]["statement"].strip()
        assert th[tid]["status"] == "proved"
    for tid in ("R20FND-02", "R20FND-03", "R20FND-04", "R20FND-05", "R20FND-06"):
        assert th[tid]["status"] == "proved"
    assert "SUBSETEQ" in th["R20FND-02"]["direction_warning"]

    ledger = results["foundational_ledger"]
    assert set(ledger.keys()) == {"definitions", "theorems", "finite_results",
                                  "open_questions"}
    assert len(ledger["definitions"]) == 12
    assert len(ledger["theorems"]) == 6
    assert len(ledger["finite_results"]) == 7
    assert len(ledger["open_questions"]) == 6
    assert [o["id"] for o in ledger["open_questions"]] == [
        f"R20FND-O{i}" for i in range(1, 7)
    ]
    for entry in (ledger["definitions"] + ledger["theorems"] +
                  ledger["finite_results"]):
        assert entry["claim_id"] in th
        assert entry["statement"].strip()
    lim = results["limitations"]
    assert lim["non_claims"] and lim["analytic_scope"].strip()
    assert lim["finite_caps_only"].strip()
