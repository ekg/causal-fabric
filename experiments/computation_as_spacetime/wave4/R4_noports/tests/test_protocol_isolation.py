"""Tests for the Wave-6 separate-process / pre-reveal-commitment protocol in R4.

These tests assert the corrected R4 protocol from the persisted `protocol_log.json`
and `protocol_artifacts/`, plus a builder unit test and a tamper test that
proves the evaluator verifies the commitment before reading truth.
"""

from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

import run_experiment  # noqa: E402


def _load(name: str):
    return json.loads((BASE / name).read_text())


def test_protocol_log_order_commands_and_distinct_subprocess_pids():
    log = _load("protocol_log.json")
    assert log["order"] == ["generate", "predict", "commit", "reveal", "evaluate"]
    stages = log["stages"]
    assert [s["stage"] for s in stages] == [
        "generate", "predict", "predict", "commit", "reveal", "evaluate"]
    assert [s.get("sub_stage") for s in stages[:3]] == [
        None, "main_noports", "ordered_reference"]

    subprocess_stages = [s for s in stages if s.get("subprocess")]
    assert len(subprocess_stages) == 4
    pids = [s["pid"] for s in subprocess_stages]
    assert all(isinstance(p, int) and p > 0 for p in pids)
    assert len(set(pids)) == 4
    assert log["subprocess_pids"] == {
        "generate": stages[0]["pid"],
        "predict_main_noports": stages[1]["pid"],
        "predict_ordered_reference": stages[2]["pid"],
        "evaluate": stages[5]["pid"],
        "distinct_count": 4,
        "all_distinct": True,
    }
    for s in subprocess_stages:
        assert s["reported_pid"] == s["pid"]
        assert s["returncode"] == 0
        assert isinstance(s["argv"], list) and len(s["argv"]) >= 2
        assert isinstance(s["command"], str) and s["command"]
        assert s["started_at_utc"] and s["ended_at_utc"]
        assert s["started_epoch"] <= s["ended_epoch"]
        assert s["artifacts"] and all("sha256" in a for a in s["artifacts"])

    gen, pred_main, pred_ordered, commit, reveal, evaluate = stages
    assert commit["subprocess"] is False and reveal["subprocess"] is False
    assert commit["pid"] == reveal["pid"] == log["orchestrator"]["pid"]
    assert commit["returncode"] == 0 and reveal["returncode"] == 0
    assert gen["ended_epoch"] <= pred_main["started_epoch"]
    assert pred_main["ended_epoch"] <= pred_ordered["started_epoch"]
    assert pred_main["started_epoch"] <= pred_main["ended_epoch"]
    assert pred_ordered["ended_epoch"] <= commit["started_epoch"]
    assert commit["ended_epoch"] <= reveal["started_epoch"]
    assert reveal["ended_epoch"] <= evaluate["started_epoch"]
    assert evaluate["started_epoch"] <= evaluate["reported_process_started_epoch"]
    assert evaluate["reported_process_started_epoch"] <= evaluate["ended_epoch"]
    assert log["commitment"]["commitment_file_mtime_epoch"] <= evaluate["started_epoch"]
    assert log["commitment"]["commitment_file_mtime_epoch"] <= \
        evaluate["reported_process_started_epoch"]

    order_checks = log["order_checks"]
    assert order_checks["sequence"] == ["generate", "predict", "commit", "reveal", "evaluate"]
    for key, value in order_checks.items():
        if isinstance(value, bool):
            assert value is True, key
    assert log["timeline"]
    epochs = [e["epoch"] for e in log["timeline"]]
    assert epochs == sorted(epochs)
    events = [e["event"] for e in log["timeline"]]
    for expected in ("generate_start", "generate_end", "predict_main_start",
                     "predict_main_end", "predict_ordered_start", "predict_ordered_end",
                     "commit_start", "commit_end", "reveal_start", "reveal_end",
                     "evaluate_start", "evaluate_end", "results_written"):
        assert expected in events


def test_observer_sandboxes_contain_only_observer_and_public_json():
    log = _load("protocol_log.json")
    expected = {
        "observer_main_noports": ("observer.py", 2630),      # 526 x 5 variants
        "observer_ordered_reference": ("observer_ordered.py", 1512),  # 504 x 3 variants
    }
    for key, (module_name, n_public) in expected.items():
        iso = log["isolation_checks"][key]
        assert iso["isolation_checks_passed"] is True
        assert iso["private_dir_inside_sandbox"] is False
        assert iso["private_path_in_argv"] is False
        assert iso["private_path_in_env"] is False
        assert iso["private_path_in_cwd"] is False
        assert iso["observer_copy"]["matches_source"] is True
        assert iso["observer_copy"]["sha256"] == iso["observer_source"]["sha256"]

        before = iso["files_before_run"]
        assert before["forbidden_name_matches"] == []
        assert before["public_input_schema_violations"] == []
        assert before["public_input_count"] == n_public
        assert before["file_count"] == n_public + 1
        assert before["top_level_files"] == [module_name]
        assert before["top_level_entries"] == sorted([module_name, "public_inputs"])
        non_input = {x["relative_path"]: x["sha256"] for x in before["non_input_files"]}
        assert set(non_input) == {module_name}
        assert non_input[module_name] == iso["observer_source"]["sha256"]
        assert iso["runner_copy"]["inside_sandbox"] is False
        assert iso["runner_copy"]["matches_source"] is True

        runtime = iso["observer_runtime_audit"]
        assert runtime["cwd_is_sandbox"] is True
        assert runtime["python_isolated_flag"] is True
        assert runtime["observed_inputs_match_pre_run_orchestrator"] is True
        assert runtime["argv_suspicious_tokens"] == []
        assert runtime["env_suspicious_tokens"] == []
        assert runtime["sys_path_suspicious_tokens"] == []
        for entry in runtime["sys_path"]:
            assert "R4_noports" not in entry
            assert "causal-fabric" not in entry
            assert "PRIVATE" not in entry

        audit = runtime["sandbox_audit"]
        assert audit["module_file_inside_sandbox"] is True
        assert audit["harness_file_inside_sandbox"] is False
        assert audit["harness_file_sha256"] == iso["runner_copy"]["sha256"]
        assert audit["public_input_count"] == n_public
        assert audit["public_input_schema_violations"] == []
        assert audit["public_input_digest_sha256"] == before["public_input_digest_sha256"]
        assert audit["inventory_at_start"]["contains_truth_or_private"] is False
        assert audit["inventory_at_start"]["forbidden_name_matches"] == []
        assert audit["inventory_at_start"]["all_files_count"] == n_public + 1

    assert log["isolation_checks"]["observer_received_no_truth_or_private_path"] is True


def test_commitment_existed_before_evaluator_start_and_evaluator_verified():
    log = _load("protocol_log.json")
    bundle_path = BASE / "protocol_artifacts" / "predictions.json"
    commitment_path = BASE / "protocol_artifacts" / "commitment.json"
    attestation_path = BASE / "protocol_artifacts" / "evaluation_attestation.json"

    bundle_sha = hashlib.sha256(bundle_path.read_bytes()).hexdigest()
    commitment = json.loads(commitment_path.read_text())
    assert commitment["predictions_sha256"] == bundle_sha
    assert commitment["predictions_size_bytes"] == bundle_path.stat().st_size
    assert commitment["hash_algorithm"] == "sha256"

    attestation = json.loads(attestation_path.read_text())
    verification = attestation["commitment_verification"]
    assert verification["verified"] is True
    assert verification["verified_and_committed_before_start"] is True
    assert verification["hash_match"] is True
    assert verification["size_match"] is True
    assert verification["predictions_filename_matches_commitment"] is True
    assert verification["expected_sha256"] == bundle_sha
    assert verification["actual_sha256"] == bundle_sha
    assert verification["commitment_mtime_before_process_start"] is True
    assert verification["verification_completed_before_truth_read"] is True
    assert attestation["truth_read"] is True
    assert attestation["process_started_at_epoch"] >= \
        log["commitment"]["commitment_file_mtime_epoch"]

    evaluate_stage = log["stages"][-1]
    assert evaluate_stage["stage"] == "evaluate"
    assert evaluate_stage["reported_process_started_epoch"] >= \
        log["commitment"]["commitment_file_mtime_epoch"]
    assert "--truth" in evaluate_stage["argv"]
    assert "--predictions" in evaluate_stage["argv"]
    assert "--commitment" in evaluate_stage["argv"]
    assert log["isolation_checks"]["evaluator_verified_commitment_before_reading_truth"] is True
    assert log["isolation_checks"]["evaluator_received_truth_after_commit"] is True

    # persisted commitment and evaluator attestation hashes are recorded and match
    hashes = log["file_hashes"]
    assert hashes["protocol_artifacts/predictions.json"]["sha256"] == bundle_sha
    assert hashes["protocol_artifacts/commitment.json"]["sha256"] == \
        hashlib.sha256(commitment_path.read_bytes()).hexdigest()
    assert hashes["protocol_artifacts/evaluation_attestation.json"]["sha256"] == \
        hashlib.sha256(attestation_path.read_bytes()).hexdigest()
    assert hashes["results"]["sha256"] == \
        hashlib.sha256((BASE / "results.json").read_bytes()).hexdigest()
    assert hashes["preregistration"]["sha256"] == \
        "8db1118cf473ab21878d45096d2da8d35fb5679745a5faa091e1912cbffd8ddd"
    for name, entry in hashes["source_files"].items():
        assert entry["sha256"] == hashlib.sha256((BASE / name).read_bytes()).hexdigest(), name


def test_evaluator_rejects_tampered_predictions_before_reading_truth():
    commitment_path = BASE / "protocol_artifacts" / "commitment.json"
    bundle_bytes = (BASE / "protocol_artifacts" / "predictions.json").read_bytes()
    needle = b'"R4_committed_predictions_v1"'
    assert needle in bundle_bytes
    tampered = bundle_bytes.replace(needle, b'"R4_committed_predictions_v2"', 1)
    assert len(tampered) == len(bundle_bytes)

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        pred_path = td / "predictions.json"
        pred_path.write_bytes(tampered)
        out_path = td / "evaluation.json"
        # The truth path is deliberately nonexistent: return code 2 with a
        # verification record proves the evaluator checks the commitment before
        # it attempts to read truth.
        proc = subprocess.run(
            [sys.executable, "-I", str(BASE / "stage_evaluate.py"),
             "--truth", str(td / "NO_SUCH_TRUTH.json"),
             "--predictions", str(pred_path),
             "--commitment", str(commitment_path),
             "--out", str(out_path)],
            cwd=str(BASE), capture_output=True, text=True)
        assert proc.returncode == 2, (proc.returncode, proc.stderr)
        assert out_path.exists()
        data = json.loads(out_path.read_text())
        verification = data["commitment_verification"]
        assert verification["verified"] is False
        assert verification["hash_match"] is False
        assert verification["actual_sha256"] != verification["expected_sha256"]
        assert data["truth_read"] is False
        assert "commitment verification failed" in data["error"]


def test_build_observer_sandbox_excludes_private_truth():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        fake_run = td / "run"
        pub_dir = fake_run / "PUBLIC" / "main"
        priv_dir = fake_run / "PRIVATE"
        pub_dir.mkdir(parents=True)
        priv_dir.mkdir(parents=True)
        (priv_dir / "truth.json").write_text('{"effective_arity": 3}\n')
        public = {
            "format": "unlabelled_local_fabric_v2_anonymous",
            "events": [{"id": 0, "label": 0, "preds": []}],
        }
        (pub_dir / "opaque_token.json").write_text(json.dumps(public))

        sandbox = td / "observer_sandbox"
        built = run_experiment.build_observer_sandbox(
            sandbox, BASE / "observer.py", sorted(pub_dir.iterdir()))
        inventory = run_experiment.inventory_observer_sandbox(sandbox, built["inputs_dir"])
        assert inventory["forbidden_name_matches"] == []
        assert inventory["public_input_schema_violations"] == []
        assert inventory["public_input_count"] == 1
        assert inventory["top_level_files"] == ["observer.py"]
        assert inventory["top_level_entries"] == ["observer.py", "public_inputs"]
        assert not (sandbox / "PRIVATE").exists()
        assert not (sandbox / "truth.json").exists()
        assert not (sandbox / "observer_sandbox_runner.py").exists()
        assert hashlib.sha256((sandbox / "observer.py").read_bytes()).hexdigest() == \
            hashlib.sha256((BASE / "observer.py").read_bytes()).hexdigest()


def test_observer_modules_and_runner_import_only_stdlib():
    allowed = {
        "__future__", "argparse", "collections", "datetime", "hashlib",
        "importlib", "itertools", "json", "os", "pathlib", "sys", "time", "typing",
    }
    for name in ("observer.py", "observer_ordered.py", "observer_sandbox_runner.py"):
        tree = ast.parse((BASE / name).read_text())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        assert imported <= allowed, (name, sorted(imported - allowed))
