"""Tests for Round-8 lane X5: independent certificate registry/verifier."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.round8_certcheck import builder, core, run_all, verifier

ROOT = Path(__file__).resolve().parents[1]
LANE = ROOT / "experiments/round8_certcheck"
REGISTRY = json.loads((LANE / "registry.json").read_text(encoding="utf-8"))
RESULTS = json.loads((LANE / "results.json").read_text(encoding="utf-8"))
MANIFEST = json.loads((LANE / "manifest.json").read_text(encoding="utf-8"))

_REAL_VERIFICATION = None


class FakeRunner:
    def __init__(self, outcomes: dict | None = None):
        self.outcomes = outcomes or {}
        self.calls: list[str] = []

    def run(self, node: str, timeout_seconds: int) -> dict:
        self.calls.append(node)
        outcome = self.outcomes.get(
            node,
            {"returncode": 0, "timed_out": False, "summary": "1 passed"},
        )
        return {"node": node, **outcome}


def _certificate(certificate_id: str) -> dict:
    for cert in REGISTRY["certificates"]:
        if cert["certificate_id"] == certificate_id:
            return copy.deepcopy(cert)
    raise AssertionError(f"missing certificate {certificate_id}")


def _verify(cert: dict, runner=None, policy=None) -> dict:
    return verifier.verify_certificate(
        cert,
        ROOT,
        policy or verifier.VerificationPolicy(),
        runner or FakeRunner(),
    )


def _codes(result: dict) -> set[str]:
    return {error["code"] for error in result["errors"]}


def _write_ledger(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["\t".join(core.CLAIM_COLUMNS)]
    for row in rows:
        lines.append("\t".join(row[column] for column in core.CLAIM_COLUMNS))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_temp_workspace(root: Path, test_body: str) -> None:
    (root / "tests").mkdir(parents=True, exist_ok=True)
    (root / "sources").mkdir(parents=True, exist_ok=True)
    _write_ledger(
        root / "claims.tsv",
        [
            {
                "id": "T-C1",
                "claim": "Temporary test claim",
                "status": "proved",
                "evidence": "temp",
                "source": "temp",
                "assumptions": "none",
                "strongest_objection": "none",
                "owner": "temp",
                "round": "8",
            }
        ],
    )
    _write_ledger(
        root / "adv_claims.tsv",
        [
            {
                "id": "T-A1",
                "claim": "Temporary adversarial claim",
                "status": "independently reproduced",
                "evidence": "temp",
                "source": "temp",
                "assumptions": "none",
                "strongest_objection": "none",
                "owner": "temp",
                "round": "8",
            }
        ],
    )
    _write_ledger(
        root / "src_claims.tsv",
        [
            {
                "id": "T-S1",
                "claim": "Temporary novelty claim",
                "status": "conjectural",
                "evidence": "temp",
                "source": "temp",
                "assumptions": "none",
                "strongest_objection": "none",
                "owner": "temp",
                "round": "8",
            }
        ],
    )
    (root / "proof.md").write_text("# Temporary proof\n", encoding="utf-8")
    (root / "impl.py").write_text(
        "def implemented_symbol():\n    return 1\n", encoding="utf-8"
    )
    (root / "data.json").write_text('{"ok": true}\n', encoding="utf-8")
    (root / "sources/findings.md").write_text(
        "# Findings\n\n### B9. Temporary section\n"
        "Exact novelty excerpt for verification.\n",
        encoding="utf-8",
    )
    (root / "tests/test_min.py").write_text(test_body, encoding="utf-8")


def _temp_spec(
    root: Path,
    test_body: str,
    *,
    kind: str = "algorithm",
    lean_body: str | None = None,
) -> dict:
    _write_temp_workspace(root, test_body)
    proof_files = ["proof.md"]
    implementation_files: list[str] = []
    theorem_ids: list[dict[str, str]] = []
    if kind == "algorithm":
        implementation_files = ["impl.py"]
    if lean_body is not None:
        (root / "toy.lean").write_text(lean_body, encoding="utf-8")
        proof_files.append("toy.lean")
        theorem_ids.append({"name": "toy_statement", "file": "toy.lean"})
    return {
        "certificate_id": "T-CERT",
        "target": "A",
        "kind": kind,
        "title": "Temporary certificate",
        "status": "proved",
        "model_scope": "temporary bounded verifier workspace",
        "assumptions": ["temporary exact fixture"],
        "claim_refs": [{"ledger": "claims.tsv", "id": "T-C1", "status": "proved"}],
        "theorem_ids": theorem_ids,
        "proof_files": proof_files,
        "implementation_files": implementation_files,
        "data_files": ["data.json"],
        "test_invocations": [
            {"node": "tests/test_min.py::test_min", "expected": "pass"}
        ],
        "adversarial_audit": {
            "verdict": "independently_reproduced",
            "claim_ref": {
                "ledger": "adv_claims.tsv",
                "id": "T-A1",
                "status": "independently reproduced",
            },
            "artifact": "data.json",
        },
        "novelty_audit": {
            "verdict": "search_based_novelty_gap",
            "artifact": "sources/findings.md",
            "section": "B9",
            "excerpt": "Exact novelty excerpt for verification.",
            "claim_ref": {
                "ledger": "src_claims.tsv",
                "id": "T-S1",
                "status": "conjectural",
            },
        },
    }


def _real_verification():
    global _REAL_VERIFICATION
    if _REAL_VERIFICATION is None:
        policy = verifier.VerificationPolicy()
        runner = verifier.PytestRunner(ROOT, policy)
        result = verifier.verify_registry(REGISTRY, ROOT, policy, runner)
        _REAL_VERIFICATION = (result, runner)
    return _REAL_VERIFICATION


def test_core_hashers_claims_lean_and_markdown_helpers():
    assert core.sha256_text("abc") == hashlib.sha256(b"abc").hexdigest()
    assert core.is_sha256_hex("0" * 64)
    assert not core.is_sha256_hex("0" * 63)
    with pytest.raises(ValueError):
        core.resolve_project_path(ROOT, "../outside")
    with pytest.raises(ValueError):
        core.resolve_project_path(ROOT, "/etc/passwd")

    rows = core.load_claim_ledger(
        ROOT / "experiments/round7_slp_algorithms/claims.tsv"
    )
    assert rows["L7-L5-C4"]["status"] == "proved"
    text = (ROOT / "proofs/lean/Round7.lean").read_text(encoding="utf-8")
    declaration = core.extract_lean_declaration(text, "phaseMachine_realizes")
    assert declaration is not None
    kind, statement = declaration
    assert kind == "theorem"
    assert "phaseMachine_realizes" in statement
    assert statement.rstrip().endswith(":= by")
    assert core.extract_lean_declaration(text, "not_a_declaration") is None
    assert core.lean_has_sorry("theorem x : True := by sorry") is True
    assert core.lean_has_sorry("-- sorry\n/- admit -/\ntheorem x : True := trivial") is False

    findings = (ROOT / "sources/round7_findings.md").read_text(encoding="utf-8")
    section = core.extract_markdown_section(findings, "B9")
    assert section is not None
    assert "This is a search-based absence, not proof of novelty." in section
    assert core.extract_markdown_section(findings, "Z99") is None

    assert core.split_test_node("tests/test_x.py::test_ok") == (
        "tests/test_x.py",
        "test_ok",
    )
    assert core.split_test_node("../test_x.py::test_ok") is None
    assert core.split_test_node("tests/test_x.py::helper") is None
    source = (ROOT / "tests/test_round7_adversarial.py").read_text(encoding="utf-8")
    assert "test_additive_ring_exhaustive_and_open_boundary_failure" in core.test_function_names(source)
    assert core.python_has_callable("def f():\n    return 1\n") is True
    assert core.python_has_callable("x = 1\n") is False


def test_registry_matches_committed_artifacts_and_summary():
    assert REGISTRY["schema"] == core.REGISTRY_SCHEMA
    rebuilt = builder.build_registry(ROOT)
    assert builder.registry_text(rebuilt) == (LANE / "registry.json").read_text(
        encoding="utf-8"
    )
    certs = REGISTRY["certificates"]
    assert len(certs) == 10
    assert {cert["target"] for cert in certs} == {"A", "B", "C"}
    assert {cert["kind"] for cert in certs} == {"proof", "counterexample", "algorithm"}
    by_target = {t: sum(c["target"] == t for c in certs) for t in ("A", "B", "C")}
    assert by_target == {"A": 3, "B": 4, "C": 3}
    by_kind = {
        k: sum(c["kind"] == k for c in certs)
        for k in ("proof", "counterexample", "algorithm")
    }
    assert by_kind == {"proof": 2, "counterexample": 6, "algorithm": 2}
    for cert in certs:
        assert cert["claim_refs"]
        assert cert["test_invocations"]
        assert cert["adversarial_audit"]["verdict"] in core.ALLOWED_ADVERSARIAL_VERDICTS
        assert cert["novelty_audit"]["verdict"] in core.ALLOWED_NOVELTY_VERDICTS
        assert cert["novelty_audit"]["excerpt"]

    assert RESULTS["lane"] == "round8_certcheck"
    assert RESULTS["accepted"] is True
    assert RESULTS["registry_errors"] == []
    assert RESULTS["registry_sha256"] == core.sha256_file(LANE / "registry.json")
    assert RESULTS["summary"]["certificates"] == 10
    assert RESULTS["summary"]["accepted"] == 10
    assert RESULTS["summary"]["rejected"] == 0
    assert RESULTS["summary"]["accepted_by_target"] == by_target
    assert RESULTS["summary"]["accepted_by_kind"] == by_kind
    assert RESULTS["summary"]["test_invocations_run"] == 15
    assert RESULTS["summary"]["tests_passed"] == 15
    assert RESULTS["summary"]["theorems_checked"] == 10
    assert RESULTS["summary"]["policy"] == {
        key: value
        for key, value in verifier.VerificationPolicy().__dict__.items()
    }
    assert all(item["accepted"] for item in RESULTS["certificates"])
    assert all(not item["errors"] for item in RESULTS["certificates"])

    assert MANIFEST["validation"] == "passed"
    assert MANIFEST["registry_sha256"] == core.sha256_file(LANE / "registry.json")
    assert MANIFEST["results_sha256"] == core.sha256_file(LANE / "results.json")
    assert MANIFEST["results_bytes"] == (LANE / "results.json").stat().st_size
    assert MANIFEST["claims_sha256"] == core.sha256_file(LANE / "claims.tsv")
    assert MANIFEST["notes_sha256"] == core.sha256_file(LANE / "notes.md")
    assert MANIFEST["test_file_sha256"] == core.sha256_file(
        ROOT / "tests/test_round8_certcheck.py"
    )
    for name, want in MANIFEST["source_files"].items():
        assert core.sha256_file(LANE / name) == want
    assert set(MANIFEST["source_files"]) == {
        path.name for path in LANE.glob("*.py")
    }


def test_real_registry_verifies_with_bounded_pytest_runner():
    result, runner = _real_verification()
    assert result["accepted"] is True
    assert result["registry_errors"] == []
    assert result["summary"]["accepted"] == 10
    assert result["summary"]["tests_passed"] == 15
    assert result["summary"]["test_invocations_run"] == 15
    assert runner.executed == 15
    assert len(runner._cache) == 15
    assert runner.spent_seconds <= runner.total_budget_seconds
    for item in result["certificates"]:
        assert item["accepted"] is True, item["errors"]
        assert item["checks"]["tests"]
        assert all(t["outcome"] == "passed" for t in item["checks"]["tests"])
        assert item["checks"]["adversarial"]["ok"] is True
        assert item["checks"]["novelty"]["ok"] is True


def test_metadata_only_certificates_are_rejected():
    no_artifacts = _certificate("X5-A-ALG-DYADIC-SLP")
    no_artifacts["proof_files"] = []
    no_artifacts["implementation_files"] = []
    no_artifacts["data_files"] = []
    result = _verify(no_artifacts)
    assert result["accepted"] is False
    assert "metadata_only" in _codes(result)

    no_tests = _certificate("X5-A-ALG-DYADIC-SLP")
    no_tests["test_invocations"] = []
    result = _verify(no_tests)
    assert result["accepted"] is False
    assert "metadata_only" in _codes(result)

    algorithm_no_impl = _certificate("X5-A-ALG-DYADIC-SLP")
    algorithm_no_impl["implementation_files"] = []
    result = _verify(algorithm_no_impl)
    assert result["accepted"] is False
    assert "metadata_only" in _codes(result)

    counterexample_no_witness = _certificate("X5-A-CEX-OPEN-BOUNDARY-TRUNCATION")
    counterexample_no_witness.pop("counterexample")
    result = _verify(counterexample_no_witness)
    assert result["accepted"] is False
    assert "metadata_only" in _codes(result)

    equal_outcomes = _certificate("X5-A-CEX-OPEN-BOUNDARY-TRUNCATION")
    equal_outcomes["counterexample"]["observed_outcome"] = equal_outcomes[
        "counterexample"
    ]["claimed_outcome"]
    result = _verify(equal_outcomes)
    assert result["accepted"] is False
    assert "counterexample_outcome_equal" in _codes(result)


def test_failed_test_certificate_rejected_by_real_runner(tmp_path):
    fail_root = tmp_path / "fail"
    fail_spec = _temp_spec(
        fail_root, "def test_min():\n    assert False\n", kind="algorithm"
    )
    fail_registry = builder.build_registry(fail_root, [fail_spec])
    policy = verifier.VerificationPolicy(
        test_timeout_seconds=30, total_test_budget_seconds=60.0
    )
    runner = verifier.PytestRunner(fail_root, policy)
    result = verifier.verify_registry(fail_registry, fail_root, policy, runner)
    assert result["accepted"] is False
    cert_result = result["certificates"][0]
    assert cert_result["accepted"] is False
    assert "failed_test" in _codes(cert_result)
    assert cert_result["checks"]["tests"][0]["outcome"] == "failed"
    assert runner.executed == 1

    ok_root = tmp_path / "ok"
    ok_spec = _temp_spec(ok_root, "def test_min():\n    assert True\n", kind="algorithm")
    ok_registry = builder.build_registry(ok_root, [ok_spec])
    ok_runner = verifier.PytestRunner(ok_root, policy)
    ok_result = verifier.verify_registry(ok_registry, ok_root, policy, ok_runner)
    assert ok_result["accepted"] is True
    assert ok_result["summary"]["tests_passed"] == 1
    assert ok_runner.executed == 1


def test_hash_tamper_missing_file_and_claim_mismatch_rejected():
    tampered = _certificate("X5-A-ALG-DYADIC-SLP")
    tampered["proof_files"][0]["sha256"] = "0" * 64
    result = _verify(tampered)
    assert result["accepted"] is False
    assert "hash_mismatch" in _codes(result)

    missing = _certificate("X5-A-ALG-DYADIC-SLP")
    missing["proof_files"][0]["path"] = "experiments/round7_slp_algorithms/missing.md"
    result = _verify(missing)
    assert result["accepted"] is False
    assert "missing_file" in _codes(result)

    escape = _certificate("X5-A-ALG-DYADIC-SLP")
    escape["proof_files"][0]["path"] = "../outside.md"
    result = _verify(escape)
    assert result["accepted"] is False
    assert "invalid_path" in _codes(result)

    claim_hash = _certificate("X5-A-ALG-DYADIC-SLP")
    claim_hash["claim_refs"][0]["statement_sha256"] = "0" * 64
    result = _verify(claim_hash)
    assert result["accepted"] is False
    assert "claim_statement_mismatch" in _codes(result)

    claim_status = _certificate("X5-A-ALG-DYADIC-SLP")
    claim_status["claim_refs"][0]["status"] = "refuted"
    result = _verify(claim_status)
    assert result["accepted"] is False
    assert "claim_status_mismatch" in _codes(result)
    assert "status_mismatch" in _codes(result)

    ledger_hash = _certificate("X5-A-ALG-DYADIC-SLP")
    ledger_hash["claim_refs"][0]["ledger_sha256"] = "0" * 64
    result = _verify(ledger_hash)
    assert result["accepted"] is False
    assert "hash_mismatch" in _codes(result)


def test_theorem_statement_and_sorry_checks(tmp_path):
    statement = _certificate("X5-C-THM-COLLAPSE-RECOVERY")
    statement["theorem_ids"][0]["statement_sha256"] = "0" * 64
    result = _verify(statement)
    assert result["accepted"] is False
    assert "theorem_statement_mismatch" in _codes(result)

    missing = _certificate("X5-C-THM-COLLAPSE-RECOVERY")
    missing["theorem_ids"][0]["name"] = "not_a_real_theorem"
    result = _verify(missing)
    assert result["accepted"] is False
    assert "missing_theorem" in _codes(result)

    wrong_file = _certificate("X5-C-THM-COLLAPSE-RECOVERY")
    wrong_file["theorem_ids"][0]["file"] = "experiments/round7_clockfree_theory/notes.md"
    result = _verify(wrong_file)
    assert result["accepted"] is False
    assert "theorem_file_not_proof" in _codes(result)

    sorry_root = tmp_path / "sorry"
    sorry_spec = _temp_spec(
        sorry_root,
        "def test_min():\n    assert True\n",
        kind="proof",
        lean_body="theorem toy_statement (n : Nat) : n = n := by\n  sorry\n",
    )
    sorry_registry = builder.build_registry(sorry_root, [sorry_spec])
    sorry_result = verifier.verify_registry(
        sorry_registry,
        sorry_root,
        verifier.VerificationPolicy(),
        FakeRunner(),
    )
    assert sorry_result["accepted"] is False
    assert "sorry_in_proof" in _codes(sorry_result["certificates"][0])


def test_adversarial_and_novelty_linkage_required_and_grounded():
    missing_adv = _certificate("X5-A-ALG-DYADIC-SLP")
    missing_adv.pop("adversarial_audit")
    result = _verify(missing_adv)
    assert result["accepted"] is False
    assert "missing_adversarial_audit" in _codes(result)

    unverified_adv = _certificate("X5-A-ALG-DYADIC-SLP")
    unverified_adv["adversarial_audit"]["verdict"] = "unverified"
    result = _verify(unverified_adv)
    assert result["accepted"] is False
    assert "adversarial_not_confirmed" in _codes(result)

    missing_adv_claim = _certificate("X5-A-ALG-DYADIC-SLP")
    missing_adv_claim["adversarial_audit"]["claim_ref"]["id"] = "L9R7-NOPE"
    result = _verify(missing_adv_claim)
    assert result["accepted"] is False
    assert "claim_missing" in _codes(result)

    missing_nov = _certificate("X5-A-ALG-DYADIC-SLP")
    missing_nov.pop("novelty_audit")
    result = _verify(missing_nov)
    assert result["accepted"] is False
    assert "missing_novelty_audit" in _codes(result)

    unverified_nov = _certificate("X5-A-ALG-DYADIC-SLP")
    unverified_nov["novelty_audit"]["verdict"] = "unverified"
    result = _verify(unverified_nov)
    assert result["accepted"] is False
    assert "novelty_not_grounded" in _codes(result)

    bad_section = _certificate("X5-A-ALG-DYADIC-SLP")
    bad_section["novelty_audit"]["section"] = "Z99"
    result = _verify(bad_section)
    assert result["accepted"] is False
    assert "novelty_section_missing" in _codes(result)

    bad_excerpt = _certificate("X5-A-ALG-DYADIC-SLP")
    bad_excerpt["novelty_audit"]["excerpt"] = "this excerpt is absent from the audit"
    result = _verify(bad_excerpt)
    assert result["accepted"] is False
    assert "novelty_excerpt_missing" in _codes(result)

    bad_nov_claim = _certificate("X5-A-ALG-DYADIC-SLP")
    bad_nov_claim["novelty_audit"]["claim_ref"]["id"] = "R7-C-NOPE"
    result = _verify(bad_nov_claim)
    assert result["accepted"] is False
    assert "claim_missing" in _codes(result)


def test_budgets_timeout_and_duplicate_registry_ids_rejected():
    artifact_policy = verifier.VerificationPolicy(max_artifacts_per_certificate=2)
    result = _verify(_certificate("X5-A-ALG-DYADIC-SLP"), policy=artifact_policy)
    assert result["accepted"] is False
    assert "budget_exceeded" in _codes(result)

    test_policy = verifier.VerificationPolicy(max_test_invocations_per_certificate=1)
    result = _verify(_certificate("X5-A-ALG-DYADIC-SLP"), policy=test_policy)
    assert result["accepted"] is False
    assert "budget_exceeded" in _codes(result)

    total_policy = verifier.VerificationPolicy(max_total_test_invocations=2)
    registry_result = verifier.verify_registry(
        REGISTRY, ROOT, total_policy, FakeRunner()
    )
    assert registry_result["accepted"] is False
    assert "budget_exceeded" in {
        error["code"] for error in registry_result["registry_errors"]
    }
    assert registry_result["certificates"] == []

    timeout_runner = FakeRunner(
        {
            "tests/test_round7_slp_algorithms.py"
            "::test_large_delta_fast_path_matches_exact_formulas_and_ratios": {
                "returncode": None,
                "timed_out": True,
                "summary": "timeout after 0.1s",
            }
        }
    )
    result = _verify(_certificate("X5-A-ALG-DYADIC-SLP"), runner=timeout_runner)
    assert result["accepted"] is False
    assert "test_timeout" in _codes(result)

    duplicated = copy.deepcopy(REGISTRY)
    duplicated["certificates"].append(copy.deepcopy(duplicated["certificates"][0]))
    dup_result = verifier.verify_registry(
        duplicated,
        ROOT,
        verifier.VerificationPolicy(max_total_test_invocations=30),
        FakeRunner(),
    )
    assert dup_result["accepted"] is False
    assert "duplicate_certificate_id" in {
        error["code"] for error in dup_result["registry_errors"]
    }


def test_missing_test_node_function_and_invalid_expectation_rejected():
    missing_func = _certificate("X5-A-ALG-DYADIC-SLP")
    missing_func["test_invocations"][0]["node"] = (
        "tests/test_round7_slp_algorithms.py::test_not_present"
    )
    result = _verify(missing_func)
    assert result["accepted"] is False
    assert "test_function_missing" in _codes(result)

    invalid_node = _certificate("X5-A-ALG-DYADIC-SLP")
    invalid_node["test_invocations"][0]["node"] = "tests/test_round7_slp_algorithms.py"
    result = _verify(invalid_node)
    assert result["accepted"] is False
    assert "invalid_test_node" in _codes(result)

    wrong_expect = _certificate("X5-A-ALG-DYADIC-SLP")
    wrong_expect["test_invocations"][0]["expected"] = "fail"
    result = _verify(wrong_expect)
    assert result["accepted"] is False
    assert "invalid_test_expectation" in _codes(result)

    tampered_test = _certificate("X5-A-ALG-DYADIC-SLP")
    tampered_test["test_invocations"][0]["test_file_sha256"] = "0" * 64
    result = _verify(tampered_test)
    assert result["accepted"] is False
    assert "hash_mismatch" in _codes(result)
