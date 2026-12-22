"""Tests for Round-8 lane X2: mission queue, complete-certificate gate, evaluator.

All checks are exact, offline and bounded.  The committed queue is validated
structurally; evaluation on the live repository must have no failures while
allowed to record pending gate criteria.  Certificate completeness is tested
on synthetic complete worlds and on targeted mutations (missing/mismatched
proof binding, non-terminal claims, non-independent adversarial replication,
missing source-novelty audit, missing tests/Lean/checker/commands).  Pending,
enforced-failure, dependency-blocking, next-wave-proposal, caller-state and
caller-clock staleness semantics are covered, followed by queue structural
mutations and CLI state round trips.
"""

from __future__ import annotations

import copy
import csv
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.round8_goal import certificates, evaluator, queue, run_all

COMMITTED_QUEUE = ROOT / "mission_queue_round8.json"
LANE_DIR = ROOT / "experiments" / "round8_goal"


# ---------------------------------------------------------------------------
# Fixture helpers
# ---------------------------------------------------------------------------


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_claims(path: Path, rows: list[dict[str, str]]) -> None:
    lines = ["\t".join(certificates.CLAIM_COLUMNS)]
    for row in rows:
        lines.append("\t".join(row.get(col, "") for col in certificates.CLAIM_COLUMNS))
    _write(path, "\n".join(lines) + "\n")


def _claim_row(claim_id: str, status: str, evidence: str, owner: str = "fixture-lane") -> dict:
    return {
        "id": claim_id,
        "claim": f"fixture claim {claim_id}",
        "status": status,
        "evidence": evidence,
        "source": "fixture source",
        "assumptions": "fixture assumptions",
        "strongest_objection": "fixture objection",
        "owner": owner,
        "round": "8",
    }


def _write_cert_world(
    root: Path,
    *,
    track: str = "A",
    certificate_id: str | None = None,
    author_lane: str | None = None,
    adv_lane: str | None = None,
    source_lane: str = "lane-source-audit",
) -> dict:
    tag = track.lower()
    certificate_id = certificate_id or f"CERT-{track}-1"
    author_lane = author_lane or f"lane-{tag}"
    adv_lane = adv_lane or f"lane-{tag}-adv"
    base = f"experiments/lane_{tag}"
    proof = f"{base}/proof.md"
    adv = f"{base}_adv/replication.md"
    source = f"sources/round8_test_novelty_{tag}.md"
    proof_claims = f"{base}/claims.tsv"
    adv_claims = f"{base}_adv/claims.tsv"
    source_claims = f"sources/round8_test_claims_{tag}.tsv"
    test = f"tests/test_lane_{tag}.py"
    lean = f"proofs/lean/round8/TestCore{track}.lean"
    checker = f"{base}/checker.py"
    certificate = f"{base}/proof_certificate.json"

    _write(root / proof, "# Proof\n\nTheorem 1: declared statement.\n")
    _write(root / adv, "# Independent replication\n\nReplicated with separate implementation.\n")
    _write(root / source, "# Source novelty audit\n\nClosest prior work: no identical theorem found.\n")
    _write(
        root / test,
        "def test_lane_certificate():\n    assert True\n\ndef test_other():\n    pass\n",
    )
    _write(root / lean, "theorem laneCore : True := True.intro\n")
    _write(root / checker, "def check():\n    return True\n")
    _write_claims(
        root / proof_claims,
        [_claim_row("P-1", "proved", f"{proof}; {certificate}::{certificate_id}", author_lane)],
    )
    _write_claims(
        root / adv_claims,
        [
            _claim_row(
                "ADV-1",
                "independently reproduced",
                f"{adv}; {certificate}::{certificate_id}",
                adv_lane,
            )
        ],
    )
    _write_claims(
        root / source_claims,
        [_claim_row("SRC-1", "proved", f"{source}; {certificate}::{certificate_id}", source_lane)],
    )

    model = {
        "summary": f"declared track {track} model",
        "cost_unit": "declared exact operation unit",
        "hypotheses": ["H-1: declared hypothesis"],
    }
    for field in certificates.MODEL_FIELDS_BY_TRACK[track]:
        model[field] = f"declared {field}"

    cert = {
        "schema": certificates.CERT_SCHEMA,
        "certificate_id": certificate_id,
        "goal_id": certificates.GOAL_ID,
        "track": track,
        "theorem_id": f"THM-{track}-1",
        "status": "proved",
        "result_kind": "theorem",
        "statement": f"Track {track} frontier theorem statement.",
        "author_lane": author_lane,
        "strongest_objection": "Bounded searches cannot establish this; only the exact proof does.",
        "model": model,
        "proof": {"artifact": proof, "artifact_sha256": _sha(root / proof), "locator": "Theorem 1"},
        "claims": [{"ledger": proof_claims, "claim_id": "P-1"}],
        "adversarial_replication": {
            "lane": adv_lane,
            "outcome": "confirmed",
            "scope": "independent replay of all finite checks and proof steps",
            "artifact": adv,
            "artifact_sha256": _sha(root / adv),
            "claims": [{"ledger": adv_claims, "claim_id": "ADV-1"}],
        },
        "source_novelty": {
            "lane": source_lane,
            "artifact": source,
            "artifact_sha256": _sha(root / source),
            "novelty": "novel",
            "closest_prior_work": ["Neary-Woods unary-T P-completeness; no prior SLP binary-T theorem"],
            "claims": [{"ledger": source_claims, "claim_id": "SRC-1"}],
        },
        "verification": {
            "tests": [
                {
                    "path": test,
                    "test_name": "test_lane_certificate",
                    "sha256": _sha(root / test),
                }
            ],
            "lean": {"artifact": lean, "sha256": _sha(root / lean), "declaration": "laneCore"},
            "checker": {"path": checker, "sha256": _sha(root / checker)},
            "commands": [
                {
                    "command": f"python3 -m pytest -q {test}",
                    "result": "passed",
                    "summary": "fixture test passed",
                }
            ],
        },
    }
    _write(root / certificate, json.dumps(cert, indent=2, sort_keys=True) + "\n")
    return {
        "certificate": certificate,
        "certificate_id": certificate_id,
        "proof": proof,
        "adversarial": adv,
        "source": source,
        "proof_claims": proof_claims,
        "adversarial_claims": adv_claims,
        "source_claims": source_claims,
        "test": test,
        "lean": lean,
        "checker": checker,
        "track": track,
    }


def _mutate_cert(root: Path, cert_rel: str, mutate) -> None:
    path = root / cert_rel
    cert = json.loads(path.read_text(encoding="utf-8"))
    mutate(cert)
    path.write_text(json.dumps(cert, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _rewrite_claims(root: Path, ledger_rel: str, rows: list[dict[str, str]]) -> None:
    _write_claims(root / ledger_rel, rows)


def _file_criterion(cid: str, path: str, gate: str | None = None) -> dict:
    criterion = {"id": cid, "description": f"fixture file {path}", "kind": "file_exists", "path": path}
    if gate:
        criterion["gate"] = gate
    return criterion


def _gate_criteria() -> list[dict]:
    return [
        _file_criterion(f"FIX-GATE-{index}", f"gates/{gate}.txt", gate)
        for index, gate in enumerate(evaluator.REQUIRED_GATES)
    ]


def _make_task(
    tid: str,
    priority: int = 1,
    criteria: list[dict] | None = None,
    *,
    status: str = "queued",
    depends_on: list[str] | None = None,
    evidence: list[str] | None = None,
) -> dict:
    return {
        "id": tid,
        "priority": priority,
        "title": f"fixture task {tid}",
        "owner_lane": "fixture-lane",
        "status": status,
        "deliverable": "fixture deliverable",
        "evidence": list(evidence or []),
        "depends_on": list(depends_on or []),
        "acceptance_criteria": criteria
        if criteria is not None
        else [_file_criterion(f"FIX-{tid}-AC1", f"tasks/{tid}.txt")],
    }


def _make_goal(
    gid: str = certificates.GOAL_ID,
    *,
    criteria: list[dict] | None = None,
    tasks: list[dict] | None = None,
    status: str = "active",
    priority: int = 1,
    dependencies: list[str] | None = None,
    last_progress_round: int = 8,
    stale_after_evaluations: int = 2,
    stale_after_seconds: int = 604800,
) -> dict:
    return {
        "id": gid,
        "title": "fixture goal",
        "priority": priority,
        "status": status,
        "status_label": "conjectural",
        "last_progress_round": last_progress_round,
        "objective": "fixture objective",
        "model_assumptions": ["fixture assumption"],
        "dependencies": list(dependencies or []),
        "success_certificate": "fixture certificate",
        "baselines": ["fixture baseline"],
        "acceptance_criteria": criteria if criteria is not None else _gate_criteria(),
        "stop_rules": [
            {
                "condition": "two rounds without progress",
                "redirect": "record obstruction and redirect",
                "max_rounds_without_progress": 2,
            }
        ],
        "next_experiment": "fixture next experiment",
        "stale_after_evaluations": stale_after_evaluations,
        "stale_after_seconds": stale_after_seconds,
        "requires_external_scheduler": True,
        "tasks": tasks if tasks is not None else [_make_task("T-1")],
    }


def _base_queue(
    goals: list[dict] | None = None,
    *,
    queue_checks: list[dict] | None = None,
    current_round: int = 8,
) -> dict:
    goals = goals if goals is not None else [_make_goal()]
    return {
        "schema": evaluator.QUEUE_SCHEMA,
        "updated_round": 8,
        "current_round": current_round,
        "goal_id": certificates.GOAL_ID,
        "priorities": [goal["id"] for goal in sorted(goals, key=lambda g: g["priority"])],
        "protocol": {
            "status_labels": list(evaluator.STATUS_LABELS),
            "goal_statuses": list(evaluator.GOAL_STATUSES),
            "task_statuses": list(evaluator.TASK_STATUSES),
            "report_fields": ["objective", "status_label", "open_risks"],
            "required_acceptance_gates": list(evaluator.REQUIRED_GATES),
            "stop_after_rounds_without_progress": 2,
            "evaluator": {
                "command": "python3 -m experiments.round8_goal.evaluator",
                "deterministic": True,
                "passive": True,
                "requires_external_scheduler": True,
            },
        },
        "external_requirements": {
            "evaluator_is_passive": True,
            "no_daemon_or_polling_in_package": True,
            "scheduler_wake_source_required": ["cron/CI/orchestrator must invoke"],
            "not_implemented": ["background daemon", "automatic agent execution"],
        },
        "queue_checks": queue_checks
        if queue_checks is not None
        else [
            {
                "id": "FIX-Q1",
                "description": "fixture queue file exists",
                "kind": "file_exists",
                "path": "mission_queue_round8.json",
            }
        ],
        "goals": goals,
    }


def _evaluate(queue_obj: dict, root: Path, **kwargs) -> dict:
    _write(root / "mission_queue_round8.json", json.dumps(queue_obj))
    return evaluator.evaluate_queue(queue_obj, root=root, **kwargs)


def _write_gate_files(root: Path) -> None:
    for gate in evaluator.REQUIRED_GATES:
        _write(root / f"gates/{gate}.txt", f"{gate}\n")


def _criterion_record(report: dict, cid: str) -> dict:
    return next(record for record in report["criteria"] if record["id"] == cid)


# ---------------------------------------------------------------------------
# Committed queue and live-repo validation
# ---------------------------------------------------------------------------


def test_committed_queue_structure_and_acceptance_gates():
    data = json.loads(COMMITTED_QUEUE.read_text(encoding="utf-8"))
    assert data["schema"] == queue.QUEUE_SCHEMA == "round8_mission_queue_v1"
    assert data["goal_id"] == certificates.GOAL_ID == "mxyg3lem-z1tb6w"
    assert data["current_round"] == 8
    assert data["priorities"] == [certificates.GOAL_ID]
    assert len(data["goals"]) == 1
    goal = data["goals"][0]
    assert goal["id"] == certificates.GOAL_ID
    assert goal["status"] == "active"
    assert goal["last_progress_round"] == 8
    assert goal["dependencies"] == []
    gated = {}
    for criterion in goal["acceptance_criteria"]:
        if criterion.get("gate"):
            gated.setdefault(criterion["gate"], []).append(criterion)
    assert set(evaluator.REQUIRED_GATES) <= set(gated)
    assert all(gate in gated for gate in evaluator.REQUIRED_GATES)

    theorem_criteria = gated["frontier_theorem"]
    assert any(
        criterion["kind"] == "proof_certificate_any"
        and set(criterion["tracks"]) == {"A", "B", "C"}
        and criterion["goal_id"] == certificates.GOAL_ID
        for criterion in theorem_criteria
    )
    assert all(criterion["kind"] != "file_exists" for criterion in theorem_criteria)
    cert_paths = {path for criterion in theorem_criteria for path in criterion["paths"]}
    assert cert_paths == set(queue.ALL_CERTIFICATE_PATHS)

    task_ids = [task["id"] for task in goal["tasks"]]
    assert len(task_ids) == len(set(task_ids)) == 14
    assert [task["priority"] for task in goal["tasks"]] == list(range(1, 15))
    assert {"R8-TA", "R8-TB", "R8-TC", "R8-TADV", "R8-TSRC", "R8-TLEAN", "R8-TINT"} <= set(task_ids)
    x2 = next(task for task in goal["tasks"] if task["id"] == "R8-TCLAIMS")
    assert x2["status"] == "done"
    assert x2["owner_lane"] == "round8-x2-goal"
    for path in x2["evidence"]:
        assert (ROOT / path).is_file(), path
    integration = next(task for task in goal["tasks"] if task["id"] == "R8-TINT")
    assert set(integration["depends_on"]) == {"R8-TADV", "R8-TSRC", "R8-TLEAN"}

    all_ids = [criterion["id"] for criterion in data["queue_checks"]]
    all_ids += [criterion["id"] for criterion in goal["acceptance_criteria"]]
    for task in goal["tasks"]:
        all_ids += [criterion["id"] for criterion in task["acceptance_criteria"]]
    assert len(all_ids) == len(set(all_ids))
    for criterion in data["queue_checks"]:
        assert criterion["kind"] in evaluator.CRITERION_KINDS
    for task in goal["tasks"]:
        for criterion in task["acceptance_criteria"]:
            assert criterion["kind"] in evaluator.CRITERION_KINDS

    external = data["external_requirements"]
    assert external["evaluator_is_passive"] is True
    assert external["no_daemon_or_polling_in_package"] is True
    wake = " ".join(external["scheduler_wake_source_required"]).lower()
    assert "cron" in wake and "now_epoch" in wake and "worktree" in wake
    assert "daemon" in " ".join(external["not_implemented"]).lower()
    assert data["selection"]["candidate_certificates"] == queue.TRACK_CERTIFICATES
    for rel_path, digest in data["source_sha256"].items():
        assert digest == queue.sha256_file(ROOT / rel_path)


def test_queue_generator_is_deterministic_and_matches_committed_file(tmp_path):
    committed = json.loads(COMMITTED_QUEUE.read_text(encoding="utf-8"))
    q1 = queue.build_queue(ROOT)
    q2 = queue.build_queue(ROOT)
    assert q1 == q2 == committed
    assert run_all.check(ROOT) is True
    assert run_all.main(["--check", "--root", str(ROOT)]) == 0

    fixture_root = tmp_path / "fixture"
    fixture_root.mkdir()
    written = run_all.write_queue(fixture_root)
    assert run_all.check(fixture_root) is True
    qpath = fixture_root / "mission_queue_round8.json"
    qpath.write_text(qpath.read_text(encoding="utf-8") + " ", encoding="utf-8")
    assert run_all.check(fixture_root) is False
    assert run_all.main(["--check", "--root", str(fixture_root)]) == 1
    assert written["schema"] == evaluator.QUEUE_SCHEMA


def test_live_repo_evaluation_has_no_failures_and_records_statuses():
    report = evaluator.evaluate_queue_file(COMMITTED_QUEUE, ROOT)
    assert report["ok"] is True, report["errors"]
    assert report["errors"] == []
    assert report["summary"]["criteria"]["failed"] == 0
    assert all(record["status"] in ("passed", "pending") for record in report["criteria"])
    goal_record = report["goals"][certificates.GOAL_ID]
    assert goal_record["derived_status"] in evaluator.DERIVED_STATUSES
    if goal_record["derived_status"] == "satisfied":
        theorem_gate = _criterion_record(report, "R8-G-AC1")
        assert theorem_gate["status"] == "passed"
    assert report["tasks"]["R8-TCLAIMS"]["derived_status"] == "satisfied"
    assert report["summary"]["stale_goal_ids"] == []
    assert report["summary"]["stale_task_ids"] == []
    assert set(evaluator.REQUIRED_GATES) <= {
        record.get("gate") for record in report["criteria"] if record.get("gate")
    }
    assert report["summary"]["criteria"]["total"] == 80
    assert report["summary"]["tasks"] == 14
    assert isinstance(report["next_wave_proposal"], list)
    # A pending/unfinished goal is never silently reported satisfied.
    gate_statuses = {
        record["gate"]: record["status"]
        for record in report["criteria"]
        if record["id"] == "R8-G-AC1"
    }
    if gate_statuses.get("frontier_theorem") != "passed":
        assert goal_record["derived_status"] != "satisfied"
    # run_all --status is passive and exits 0 when evaluation has no errors.
    assert run_all.main(["--status", "--root", str(ROOT)]) == 0


def test_evaluator_and_certificate_modules_are_passive_no_daemon():
    for name in ("evaluator.py", "certificates.py", "run_all.py"):
        source = (LANE_DIR / name).read_text(encoding="utf-8")
        for banned in (
            "import time",
            "import threading",
            "import schedule",
            "import socket",
            "import subprocess",
            "while True",
            "time.time(",
        ):
            assert banned not in source, (name, banned)


# ---------------------------------------------------------------------------
# Complete proof certificate predicate
# ---------------------------------------------------------------------------


def test_complete_proof_certificate_predicate_passes(tmp_path):
    for track in ("A", "B", "C"):
        root = tmp_path / f"root_{track}"
        world = _write_cert_world(root, track=track)
        report = certificates.verify_certificate(
            root,
            world["certificate"],
            expected_goal_id=certificates.GOAL_ID,
            allowed_tracks=(track,),
            allowed_statuses=("proved",),
        )
        assert report["complete"] is True, (track, report["reasons"])
        assert report["reasons"] == []
        assert report["certificate_id"] == world["certificate_id"]
        assert report["track"] == track
        assert report["status"] == "proved"
        assert report["resolved_hashes"][world["proof"]] == _sha(root / world["proof"])
        assert report["resolved_hashes"][world["adversarial"]] == _sha(root / world["adversarial"])
        assert report["resolved_hashes"][world["source"]] == _sha(root / world["source"])
        assert report["resolved_hashes"][world["lean"]] == _sha(root / world["lean"])

    # A criterion passes on a complete certificate; any-track accepts one complete candidate.
    track_c_root = tmp_path / "root_C"
    c_world = _write_cert_world(track_c_root, track="C")
    queue_obj = _base_queue(
        goals=[
            _make_goal(
                tasks=[
                    _make_task(
                        "T-CERT",
                        criteria=[
                            {
                                "id": "FIX-CERT",
                                "description": "complete certificate gate",
                                "kind": "proof_certificate",
                                "path": c_world["certificate"],
                                "goal_id": certificates.GOAL_ID,
                                "tracks": ["C"],
                            }
                        ],
                    )
                ]
            )
        ]
    )
    # Goal gate criteria still pending; task criterion passes.
    report = _evaluate(queue_obj, track_c_root)
    assert report["ok"] is True
    assert _criterion_record(report, "FIX-CERT")["status"] == "passed"
    assert report["tasks"]["T-CERT"]["derived_status"] == "satisfied"


def test_certificate_requires_complete_model_fields_by_track(tmp_path):
    for track, field in (("A", "boundary"), ("B", "time_encoding"), ("C", "replacement_class")):
        root = tmp_path / f"root_{track}"
        world = _write_cert_world(root, track=track)
        _mutate_cert(root, world["certificate"], lambda cert, f=field: cert["model"].pop(f))
        report = certificates.verify_certificate(root, world["certificate"])
        assert report["complete"] is False
        assert f"model_field_missing:{field}" in report["reasons"]
    root = tmp_path / "root_common"
    world = _write_cert_world(root, track="A")
    _mutate_cert(root, world["certificate"], lambda cert: cert["model"].update({"hypotheses": "H"}))
    assert "model_hypotheses_invalid" in certificates.verify_certificate(root, world["certificate"])["reasons"]
    _mutate_cert(root, world["certificate"], lambda cert: cert["model"].pop("cost_unit"))
    assert "model_field_missing:cost_unit" in certificates.verify_certificate(root, world["certificate"])["reasons"]


def test_certificate_rejects_missing_or_mismatched_proof_binding(tmp_path):
    root = tmp_path / "root"
    world = _write_cert_world(root)
    missing = certificates.verify_certificate(root, "experiments/lane_a/no_such_cert.json")
    assert missing["complete"] is False and "missing_certificate" in missing["reasons"]

    # Tamper proof artifact bytes -> hash mismatch.
    original_proof = (root / world["proof"]).read_text(encoding="utf-8")
    _write(root / world["proof"], original_proof + "\ntampered\n")
    report = certificates.verify_certificate(root, world["certificate"])
    assert report["complete"] is False
    assert f"proof_sha256_mismatch:{world['proof']}" in report["reasons"]
    _write(root / world["proof"], original_proof)
    assert certificates.verify_certificate(root, world["certificate"])["complete"] is True

    # Remove proof artifact entirely.
    (root / world["proof"]).unlink()
    report = certificates.verify_certificate(root, world["certificate"])
    assert report["complete"] is False
    assert f"proof_missing:{world['proof']}" in report["reasons"]

    # Structural certificate mutations.
    world2 = _write_cert_world(tmp_path / "root2")
    root2 = tmp_path / "root2"
    _mutate_cert(root2, world2["certificate"], lambda cert: cert.update({"schema": "wrong"}))
    assert any(
        reason.startswith("certificate_schema_invalid")
        for reason in certificates.verify_certificate(root2, world2["certificate"])["reasons"]
    )

    for name, mutation, expected in (
        ("locator", lambda cert: cert["proof"].pop("locator"), "proof_locator_missing"),
        ("goal", lambda cert: cert.update({"goal_id": "other-goal"}), "goal_id_mismatch:other-goal"),
        ("track", lambda cert: cert.update({"track": "Z"}), "track_invalid:Z"),
        ("status", lambda cert: cert.update({"status": "conjectural"}), "status_invalid:conjectural"),
        ("result_kind", lambda cert: cert.update({"result_kind": "guess"}), "result_kind_invalid:guess"),
        (
            "objection",
            lambda cert: cert.pop("strongest_objection"),
            "strongest_objection_missing",
        ),
        ("statement", lambda cert: cert.update({"statement": ""}), "statement_missing"),
    ):
        worldx = _write_cert_world(tmp_path / f"root_{name}")
        rootx = tmp_path / f"root_{name}"
        _mutate_cert(rootx, worldx["certificate"], mutation)
        report = certificates.verify_certificate(
            rootx, worldx["certificate"], expected_goal_id=certificates.GOAL_ID
        )
        assert report["complete"] is False, name
        assert expected in report["reasons"], (name, report["reasons"])

    bad_json_root = tmp_path / "root_bad_json"
    _write(bad_json_root / "bad.json", "{not json")
    bad = certificates.verify_certificate(bad_json_root, "bad.json")
    assert bad["complete"] is False and "certificate_invalid_json" in bad["reasons"]


def test_certificate_requires_terminal_bound_claims(tmp_path):
    root = tmp_path / "root"
    world = _write_cert_world(root)
    proof_rows = [
        _claim_row(
            "P-1",
            "proved",
            f"{world['proof']}; {world['certificate']}::{world['certificate_id']}",
        )
    ]
    adv_rows = [
        _claim_row(
            "ADV-1",
            "independently reproduced",
            f"{world['adversarial']}; {world['certificate']}::{world['certificate_id']}",
        )
    ]
    source_rows = [
        _claim_row(
            "SRC-1",
            "proved",
            f"{world['source']}; {world['certificate']}::{world['certificate_id']}",
        )
    ]
    # Non-terminal proof claim rejects.
    bad = copy.deepcopy(proof_rows)
    bad[0]["status"] = "conjectural"
    _rewrite_claims(root, world["proof_claims"], bad)
    report = certificates.verify_certificate(root, world["certificate"])
    assert report["complete"] is False
    assert "proof_claim_claim_status_not_allowed:P-1:conjectural" in report["reasons"]

    # Evidence must bind artifact or certificate id.
    bad = copy.deepcopy(proof_rows)
    bad[0]["evidence"] = "unrelated.txt"
    _rewrite_claims(root, world["proof_claims"], bad)
    report = certificates.verify_certificate(root, world["certificate"])
    assert "proof_claim_claim_evidence_not_bound:P-1" in report["reasons"]

    # All nine ledger fields are required.
    bad = copy.deepcopy(proof_rows)
    bad[0]["assumptions"] = ""
    _rewrite_claims(root, world["proof_claims"], bad)
    report = certificates.verify_certificate(root, world["certificate"])
    assert "proof_claim_claim_missing_fields:P-1:assumptions" in report["reasons"]

    # Missing claim id in ledger.
    _mutate_cert(
        root,
        world["certificate"],
        lambda cert: cert["claims"][0].update({"claim_id": "P-404"}),
    )
    _rewrite_claims(root, world["proof_claims"], proof_rows)
    report = certificates.verify_certificate(root, world["certificate"])
    assert "proof_claim_claim_not_found:P-404" in report["reasons"]

    # Adversarial claim must be independently reproduced, not merely proved.
    world2 = _write_cert_world(tmp_path / "root2")
    root2 = tmp_path / "root2"
    bad_adv = copy.deepcopy(adv_rows)
    bad_adv[0]["status"] = "proved"
    _rewrite_claims(root2, world2["adversarial_claims"], bad_adv)
    report = certificates.verify_certificate(root2, world2["certificate"])
    assert "adversarial_claim_claim_status_not_allowed:ADV-1:proved" in report["reasons"]

    # Source claim must be terminal proved/independently reproduced.
    bad_source = copy.deepcopy(source_rows)
    bad_source[0]["status"] = "refuted"
    _rewrite_claims(root2, world2["source_claims"], bad_source)
    report = certificates.verify_certificate(root2, world2["certificate"])
    assert "source_claim_claim_status_not_allowed:SRC-1:refuted" in report["reasons"]

    # Invalid ledger header.
    _write(root2 / "bad_ledger.tsv", "id\tclaim\nX\tY\n")
    _mutate_cert(
        root2,
        world2["certificate"],
        lambda cert: cert["claims"][0].update({"ledger": "bad_ledger.tsv"}),
    )
    report = certificates.verify_certificate(root2, world2["certificate"])
    assert any(reason.startswith("proof_claim_ledger_invalid") for reason in report["reasons"])


def test_certificate_requires_independent_confirmed_adversarial_replication(tmp_path):
    world = _write_cert_world(tmp_path / "root")
    root = tmp_path / "root"
    # Author lane cannot self-replicate.
    _mutate_cert(
        root,
        world["certificate"],
        lambda cert: cert["adversarial_replication"].update({"lane": cert["author_lane"]}),
    )
    report = certificates.verify_certificate(root, world["certificate"])
    assert "adversarial_lane_not_independent" in report["reasons"]

    for name, mutation, expected in (
        (
            "outcome_refuted",
            lambda cert: cert["adversarial_replication"].update({"outcome": "refuted"}),
            "adversarial_outcome_not_confirmed:refuted",
        ),
        (
            "outcome_invalid",
            lambda cert: cert["adversarial_replication"].update({"outcome": "maybe"}),
            "adversarial_outcome_invalid:maybe",
        ),
        (
            "scope_missing",
            lambda cert: cert["adversarial_replication"].pop("scope"),
            "adversarial_scope_missing",
        ),
        (
            "claims_empty",
            lambda cert: cert["adversarial_replication"].update({"claims": []}),
            "adversarial_claim_claims_empty",
        ),
    ):
        worldx = _write_cert_world(tmp_path / f"root_{name}")
        rootx = tmp_path / f"root_{name}"
        _mutate_cert(rootx, worldx["certificate"], mutation)
        report = certificates.verify_certificate(rootx, worldx["certificate"])
        assert report["complete"] is False, name
        assert expected in report["reasons"], (name, report["reasons"])

    # Tampered adversarial artifact.
    original = (root / world["adversarial"]).read_text(encoding="utf-8")
    _write(root / world["adversarial"], original + "tamper")
    _write_cert_world_marker = world  # keep naming clear
    report = certificates.verify_certificate(root, _write_cert_world_marker["certificate"])
    assert f"adversarial_sha256_mismatch:{world['adversarial']}" in report["reasons"]

    # Missing whole block.
    world2 = _write_cert_world(tmp_path / "root_missing_block")
    root2 = tmp_path / "root_missing_block"
    _mutate_cert(root2, world2["certificate"], lambda cert: cert.pop("adversarial_replication"))
    report = certificates.verify_certificate(root2, world2["certificate"])
    assert "adversarial_replication_missing" in report["reasons"]


def test_certificate_requires_source_novelty_audit(tmp_path):
    # Artifact must live under sources/.
    world = _write_cert_world(tmp_path / "root")
    root = tmp_path / "root"
    _write(root / "experiments/lane_a/not_sources.md", "audit")
    _mutate_cert(
        root,
        world["certificate"],
        lambda cert: cert["source_novelty"].update(
            {
                "artifact": "experiments/lane_a/not_sources.md",
                "artifact_sha256": _sha(root / "experiments/lane_a/not_sources.md"),
            }
        ),
    )
    report = certificates.verify_certificate(root, world["certificate"])
    assert "source_artifact_not_under_sources:experiments/lane_a/not_sources.md" in report["reasons"]

    for name, mutation, expected in (
        (
            "prior_art",
            lambda cert: cert["source_novelty"].update({"novelty": "prior_art"}),
            "source_novelty_not_accepted:prior_art",
        ),
        (
            "invalid_novelty",
            lambda cert: cert["source_novelty"].update({"novelty": "unknown"}),
            "source_novelty_invalid:unknown",
        ),
        (
            "no_closest",
            lambda cert: cert["source_novelty"].update({"closest_prior_work": []}),
            "source_closest_prior_work_missing",
        ),
        (
            "self_audit",
            lambda cert: cert["source_novelty"].update({"lane": cert["author_lane"]}),
            "source_lane_not_independent",
        ),
        (
            "claims_empty",
            lambda cert: cert["source_novelty"].update({"claims": []}),
            "source_claim_claims_empty",
        ),
    ):
        worldx = _write_cert_world(tmp_path / f"root_{name}")
        rootx = tmp_path / f"root_{name}"
        _mutate_cert(rootx, worldx["certificate"], mutation)
        report = certificates.verify_certificate(rootx, worldx["certificate"])
        assert report["complete"] is False, name
        assert expected in report["reasons"], (name, report["reasons"])

    # Missing source artifact file.
    world2 = _write_cert_world(tmp_path / "root_missing")
    root2 = tmp_path / "root_missing"
    (root2 / world2["source"]).unlink()
    report = certificates.verify_certificate(root2, world2["certificate"])
    assert f"source_missing:{world2['source']}" in report["reasons"]


def test_certificate_requires_tests_lean_or_waiver_and_checker_commands(tmp_path):
    world = _write_cert_world(tmp_path / "root")
    root = tmp_path / "root"

    # Empty tests.
    _mutate_cert(
        root,
        world["certificate"],
        lambda cert: cert["verification"].update({"tests": []}),
    )
    report = certificates.verify_certificate(root, world["certificate"])
    assert "verification_tests_empty" in report["reasons"]

    # Test node with wrong name and hash mismatch.
    world2 = _write_cert_world(tmp_path / "root2")
    root2 = tmp_path / "root2"
    _mutate_cert(
        root2,
        world2["certificate"],
        lambda cert: cert["verification"]["tests"][0].update({"test_name": "test_absent"}),
    )
    report = certificates.verify_certificate(root2, world2["certificate"])
    assert (
        f"verification_test_function_missing:{world2['test']}::test_absent"
        in report["reasons"]
    )
    _write(root2 / world2["test"], "def test_lane_certificate():\n    pass\n")
    report = certificates.verify_certificate(root2, world2["certificate"])
    assert f"verification_test_sha256_mismatch:{world2['test']}" in report["reasons"]

    # Lean checks.
    for name, mutation, expected in (
        (
            "lean_missing",
            lambda cert: cert["verification"].update(
                {
                    "lean": {
                        "artifact": "proofs/lean/round8/Missing.lean",
                        "sha256": "0" * 64,
                        "declaration": "laneCore",
                    }
                }
            ),
            "lean_missing:proofs/lean/round8/Missing.lean",
        ),
        (
            "lean_outside_prefix",
            lambda cert: cert["verification"]["lean"].update(
                {"artifact": "experiments/lane_a/fake.lean"}
            ),
            "lean_artifact_not_under_proofs_lean:experiments/lane_a/fake.lean",
        ),
        (
            "lean_declaration",
            lambda cert: cert["verification"]["lean"].pop("declaration"),
            "lean_declaration_missing",
        ),
        (
            "waiver_reason",
            lambda cert: cert["verification"].update(
                {"lean": {"waived": True, "substitute_tests": cert["verification"]["tests"]}}
            ),
            "lean_waiver_reason_missing",
        ),
        (
            "waiver_substitute",
            lambda cert: cert["verification"].update(
                {"lean": {"waived": True, "reason": "Lean not applicable; exact finite checker"}}
            ),
            "lean_waiver_substitute_tests_empty",
        ),
        (
            "waiver_ambiguous",
            lambda cert: cert["verification"]["lean"].update(
                {"waived": True, "reason": "not applicable"}
            ),
            "lean_waiver_ambiguous",
        ),
        (
            "commands_empty",
            lambda cert: cert["verification"].update({"commands": []}),
            "verification_commands_empty",
        ),
        (
            "command_failed",
            lambda cert: cert["verification"]["commands"][0].update({"result": "failed"}),
            "verification_command_not_passed:0:failed",
        ),
        (
            "command_summary",
            lambda cert: cert["verification"]["commands"][0].pop("summary"),
            "verification_command_missing_summary:0",
        ),
    ):
        worldx = _write_cert_world(tmp_path / f"root_{name}")
        rootx = tmp_path / f"root_{name}"
        _mutate_cert(rootx, worldx["certificate"], mutation)
        report = certificates.verify_certificate(rootx, worldx["certificate"])
        assert report["complete"] is False, name
        assert expected in report["reasons"], (name, report["reasons"])

    # Checker missing / hash mismatch.
    world3 = _write_cert_world(tmp_path / "root3")
    root3 = tmp_path / "root3"
    _mutate_cert(
        root3,
        world3["certificate"],
        lambda cert: cert["verification"]["checker"].update(
            {"path": "experiments/lane_a/no_checker.py"}
        ),
    )
    report = certificates.verify_certificate(root3, world3["certificate"])
    assert "checker_missing:experiments/lane_a/no_checker.py" in report["reasons"]

    # Explicit Lean waiver with valid substitute test is accepted.
    world4 = _write_cert_world(tmp_path / "root4")
    root4 = tmp_path / "root4"
    _mutate_cert(
        root4,
        world4["certificate"],
        lambda cert: cert["verification"].update(
            {
                "lean": {
                    "waived": True,
                    "reason": "Track A finite algorithm has no Lean core; exact test substitutes.",
                    "substitute_tests": cert["verification"]["tests"],
                }
            }
        ),
    )
    report = certificates.verify_certificate(root4, world4["certificate"])
    assert report["complete"] is True, report["reasons"]


def test_files_and_tests_alone_do_not_satisfy_certificate_predicate(tmp_path):
    root = tmp_path / "root"
    _write(root / "experiments/lane_x/notes.md", "notes only\n")
    _write(root / "tests/test_lane_x.py", "def test_fake():\n    assert True\n")
    _write_claims(
        root / "experiments/lane_x/claims.tsv",
        [_claim_row("X-1", "proved", "experiments/lane_x/notes.md")],
    )
    # Complete-looking file/test/claim evidence but no proof certificate.
    criteria = [
        _file_criterion("F-1", "experiments/lane_x/notes.md"),
        {
            "id": "F-2",
            "description": "test node",
            "kind": "test_node",
            "path": "tests/test_lane_x.py",
            "test_name": "test_fake",
        },
        {
            "id": "F-3",
            "description": "proved claim",
            "kind": "claim_status",
            "ledger": "experiments/lane_x/claims.tsv",
            "allowed_statuses": ["proved"],
        },
        {
            "id": "F-4",
            "description": "complete proof certificate required",
            "kind": "proof_certificate",
            "path": "experiments/lane_x/proof_certificate.json",
            "goal_id": certificates.GOAL_ID,
        },
    ]
    queue_obj = _base_queue(goals=[_make_goal(tasks=[_make_task("T-X", criteria=criteria)])])
    report = _evaluate(queue_obj, root)
    assert report["ok"] is True
    for cid in ("F-1", "F-2", "F-3"):
        assert _criterion_record(report, cid)["status"] == "passed"
    cert_record = _criterion_record(report, "F-4")
    assert cert_record["status"] == "pending"
    assert "missing_certificate" in cert_record["detail"]
    assert report["tasks"]["T-X"]["derived_status"] == "pending"

    # A stub certificate JSON with only the schema is still incomplete.
    _write(root / "experiments/lane_x/proof_certificate.json", json.dumps({"schema": "round8_proof_certificate_v1"}))
    report = _evaluate(queue_obj, root)
    cert_record = _criterion_record(report, "F-4")
    assert cert_record["status"] == "pending"
    assert "certificate_missing_keys" in cert_record["detail"]
    assert report["tasks"]["T-X"]["derived_status"] == "pending"

    # Marking the task done enforces the gate: files/tests/claims alone fail.
    queue_obj["goals"][0]["tasks"][0]["status"] = "done"
    queue_obj["goals"][0]["tasks"][0]["evidence"] = [
        "experiments/lane_x/notes.md",
        "tests/test_lane_x.py",
        "experiments/lane_x/claims.tsv",
        "experiments/lane_x/proof_certificate.json",
    ]
    report = _evaluate(queue_obj, root)
    assert report["ok"] is False
    assert _criterion_record(report, "F-4")["status"] == "failed"
    assert any("F-4" in error and "certificate incomplete" in error for error in report["errors"])
    assert report["tasks"]["T-X"]["derived_status"] == "failed"
    assert report["goals"][certificates.GOAL_ID]["derived_status"] == "failed"


def test_pending_vs_enforced_failure_semantics(tmp_path):
    root = tmp_path / "root"
    queue_obj = _base_queue(
        goals=[_make_goal(tasks=[_make_task("T-1", criteria=[_file_criterion("MISS-1", "missing.txt")])])]
    )
    # Unenforced missing artifact -> pending, no error.
    report = _evaluate(queue_obj, root)
    assert report["ok"] is True
    assert report["errors"] == []
    assert _criterion_record(report, "MISS-1")["status"] == "pending"
    assert _criterion_record(report, "MISS-1")["enforced"] is False
    assert report["tasks"]["T-1"]["derived_status"] == "pending"
    assert report["tasks"]["T-1"]["action"] == "propose"

    # enforce_now flips the same missing artifact to a failed criterion.
    queue_obj["goals"][0]["tasks"][0]["acceptance_criteria"][0]["enforce_now"] = True
    report = _evaluate(queue_obj, root)
    assert report["ok"] is False
    assert _criterion_record(report, "MISS-1")["status"] == "failed"
    assert any("criterion MISS-1 failed" in error for error in report["errors"])
    # Remove enforce_now and mark task done: done enforces.
    queue_obj["goals"][0]["tasks"][0]["acceptance_criteria"][0].pop("enforce_now")
    queue_obj["goals"][0]["tasks"][0]["status"] = "done"
    queue_obj["goals"][0]["tasks"][0]["evidence"] = ["mission_queue_round8.json"]
    report = _evaluate(queue_obj, root)
    assert report["ok"] is False
    assert _criterion_record(report, "MISS-1")["status"] == "failed"
    assert report["tasks"]["T-1"]["derived_status"] == "failed"
    assert report["goals"][certificates.GOAL_ID]["derived_status"] == "failed"


def test_tampering_bound_artifacts_breaks_acceptance_and_changes_signature(tmp_path):
    root = tmp_path / "root"
    world = _write_cert_world(root)
    cert_criterion = {
        "id": "CERT-1",
        "description": "complete certificate",
        "kind": "proof_certificate",
        "path": world["certificate"],
        "goal_id": certificates.GOAL_ID,
        "tracks": ["A"],
    }
    queue_obj = _base_queue(
        goals=[
            _make_goal(
                tasks=[
                    _make_task(
                        "T-CERT",
                        criteria=[cert_criterion],
                        evidence=[world["certificate"]],
                    )
                ]
            )
        ]
    )
    report1 = _evaluate(queue_obj, root)
    assert report1["ok"] is True
    assert _criterion_record(report1, "CERT-1")["status"] == "passed"
    assert report1["tasks"]["T-CERT"]["derived_status"] == "satisfied"
    signature1 = report1["tasks"]["T-CERT"]["progress_signature"]

    # Tamper proof artifact (bound by certificate hash): status drops and signature changes.
    _write(root / world["proof"], (root / world["proof"]).read_text(encoding="utf-8") + "tamper")
    report2 = _evaluate(queue_obj, root)
    assert _criterion_record(report2, "CERT-1")["status"] == "pending"
    assert "proof_sha256_mismatch" in _criterion_record(report2, "CERT-1")["detail"]
    assert report2["tasks"]["T-CERT"]["progress_signature"] != signature1
    assert report2["tasks"]["T-CERT"]["derived_status"] == "pending"

    # Enforce by marking task done -> tampering is a failure, not pending.
    queue_obj["goals"][0]["tasks"][0]["status"] = "done"
    report3 = _evaluate(queue_obj, root)
    assert report3["ok"] is False
    assert _criterion_record(report3, "CERT-1")["status"] == "failed"
    assert report3["tasks"]["T-CERT"]["derived_status"] == "failed"

    # Restoring proof restores acceptance; editing the certificate statement changes signature.
    _write(root / world["proof"], (root / world["proof"]).read_text(encoding="utf-8")[: -len("tamper")])
    report4 = _evaluate(queue_obj, root)
    assert report4["ok"] is True
    assert _criterion_record(report4, "CERT-1")["status"] == "passed"
    sig4 = report4["tasks"]["T-CERT"]["progress_signature"]

    _mutate_cert(root, world["certificate"], lambda cert: cert.update({"statement": "changed statement"}))
    report5 = _evaluate(queue_obj, root)
    assert report5["ok"] is True
    assert _criterion_record(report5, "CERT-1")["status"] == "passed"
    assert report5["tasks"]["T-CERT"]["progress_signature"] != sig4

    # Editing a bound claim status invalidates the certificate.
    _rewrite_claims(
        root,
        world["proof_claims"],
        [_claim_row("P-1", "conjectural", f"{world['proof']}; {world['certificate']}::{world['certificate_id']}")],
    )
    report6 = _evaluate(queue_obj, root)
    assert report6["ok"] is False
    assert "proof_claim_claim_status_not_allowed" in _criterion_record(report6, "CERT-1")["detail"]


# ---------------------------------------------------------------------------
# Staleness, dependencies, proposal
# ---------------------------------------------------------------------------


def test_staleness_unchanged_evaluations_and_reset(tmp_path):
    root = tmp_path / "root"
    queue_obj = _base_queue(
        goals=[
            _make_goal(
                stale_after_evaluations=2,
                stale_after_seconds=10**9,
                tasks=[_make_task("T-1", criteria=[_file_criterion("T-1-AC1", "tasks/t1.txt")])],
            )
        ]
    )
    state = None
    reports = []
    for _ in range(3):
        report = _evaluate(queue_obj, root, state=state)
        reports.append(report)
        state = report["updated_state"]
    assert reports[0]["tasks"]["T-1"]["unchanged_evaluations"] == 0
    assert reports[0]["tasks"]["T-1"]["stale"] is False
    assert reports[0]["tasks"]["T-1"]["stale_reason"] == "first_evaluation"
    assert reports[1]["tasks"]["T-1"]["unchanged_evaluations"] == 1
    assert reports[1]["tasks"]["T-1"]["stale"] is False
    assert reports[2]["tasks"]["T-1"]["unchanged_evaluations"] == 2
    assert reports[2]["tasks"]["T-1"]["stale"] is True
    assert reports[2]["tasks"]["T-1"]["stale_reason"] == "no_progress_for_2_evaluations"
    assert reports[2]["tasks"]["T-1"]["derived_status"] == "stale"
    assert reports[2]["tasks"]["T-1"]["action"] == "stop_or_redirect_review"
    assert "T-1" in reports[2]["summary"]["stale_task_ids"]
    assert certificates.GOAL_ID in reports[2]["summary"]["stale_goal_ids"]
    assert reports[2]["ok"] is True
    assert any(
        entry["id"] == "T-1" and entry["reason"] == "no_progress_for_2_evaluations"
        for entry in reports[2]["stale_review"]
    )

    # Writing the missing artifact resets the counter and marks the task satisfied.
    _write(root / "tasks/t1.txt", "done\n")
    changed = _evaluate(queue_obj, root, state=state)
    assert changed["tasks"]["T-1"]["progress_signature"] != reports[-1]["tasks"]["T-1"]["progress_signature"]
    assert changed["tasks"]["T-1"]["unchanged_evaluations"] == 0
    assert changed["tasks"]["T-1"]["stale"] is False
    assert changed["tasks"]["T-1"]["stale_reason"] == "acceptance_met"
    assert changed["tasks"]["T-1"]["derived_status"] == "satisfied"
    assert changed["ok"] is True

    # Satisfied goal is never stale even with repeated state and huge epoch.
    sat_root = tmp_path / "sat_root"
    _write_gate_files(sat_root)
    sat_queue = _base_queue(goals=[_make_goal(stale_after_evaluations=1)])
    sat_queue_obj = copy.deepcopy(sat_queue)
    state_sat = None
    reports_sat = []
    for epoch in (1000, 2000, 3000):
        report = _evaluate(sat_queue_obj, sat_root, state=state_sat, now_epoch=epoch)
        reports_sat.append(report)
        state_sat = report["updated_state"]
    assert reports_sat[-1]["goals"][certificates.GOAL_ID]["derived_status"] == "satisfied"
    assert reports_sat[-1]["goals"][certificates.GOAL_ID]["stale"] is False
    assert reports_sat[-1]["goals"][certificates.GOAL_ID]["stale_reason"] == "acceptance_met"


def test_staleness_caller_supplied_clock_only(tmp_path):
    root = tmp_path / "root"
    queue_obj = _base_queue(
        goals=[
            _make_goal(
                stale_after_evaluations=10,
                stale_after_seconds=100,
                tasks=[_make_task("T-1", criteria=[_file_criterion("T-1-AC1", "missing.txt")])],
            )
        ]
    )
    first = _evaluate(queue_obj, root, now_epoch=1000)
    assert first["goals"][certificates.GOAL_ID]["last_changed_epoch"] == 1000
    assert first["goals"][certificates.GOAL_ID]["stale"] is False
    assert first["goals"][certificates.GOAL_ID]["stale_reason"] == "first_evaluation"
    state = first["updated_state"]
    before = _evaluate(queue_obj, root, state=state, now_epoch=1050)
    assert before["goals"][certificates.GOAL_ID]["stale"] is False
    assert before["goals"][certificates.GOAL_ID]["stale_reason"] == "unchanged_below_threshold"
    after = _evaluate(queue_obj, root, state=before["updated_state"], now_epoch=1101)
    assert after["goals"][certificates.GOAL_ID]["stale"] is True
    assert after["goals"][certificates.GOAL_ID]["stale_reason"] == "time_threshold_exceeded"
    assert "time_threshold_exceeded" in {
        entry["reason"] for entry in after["stale_review"] if entry["id"] == certificates.GOAL_ID
    }

    # Without a caller clock, no time-based staleness can fire and no epoch is invented.
    no_clock = _evaluate(queue_obj, root)
    assert no_clock["goals"][certificates.GOAL_ID]["last_changed_epoch"] is None
    assert no_clock["goals"][certificates.GOAL_ID]["last_evaluated_epoch"] is None
    again = _evaluate(queue_obj, root, state=no_clock["updated_state"])
    assert again["goals"][certificates.GOAL_ID]["stale"] is False
    # First caller clock establishes a baseline.
    clock_start = _evaluate(queue_obj, root, state=no_clock["updated_state"], now_epoch=2000)
    assert clock_start["goals"][certificates.GOAL_ID]["last_changed_epoch"] == 2000
    later = _evaluate(queue_obj, root, state=clock_start["updated_state"], now_epoch=2101)
    assert later["goals"][certificates.GOAL_ID]["stale"] is True
    assert later["goals"][certificates.GOAL_ID]["stale_reason"] == "time_threshold_exceeded"


def test_dependency_blocking_and_next_wave_proposal_and_stale_review(tmp_path):
    root = tmp_path / "root"
    goal = _make_goal(
        stale_after_evaluations=1,
        stale_after_seconds=10**9,
        tasks=[
            _make_task("T-A", 1, [_file_criterion("T-A-AC1", "tasks/a.txt")]),
            _make_task("T-B", 2, [_file_criterion("T-B-AC1", "tasks/b.txt")], depends_on=["T-A"]),
            _make_task("T-C", 3, [_file_criterion("T-C-AC1", "tasks/c.txt")]),
        ],
    )
    queue_obj = _base_queue(goals=[goal])
    report1 = _evaluate(queue_obj, root, max_next=5)
    assert report1["ok"] is True
    assert report1["tasks"]["T-B"]["blocked_by"] == ["T-A"]
    assert report1["tasks"]["T-B"]["derived_status"] == "blocked"
    assert report1["tasks"]["T-B"]["action"] == "wait_on_dependencies"
    assert [item["id"] for item in report1["next_wave_proposal"][:3]] == ["T-A", "T-C"]
    assert "T-B" not in [item["id"] for item in report1["next_wave_proposal"]]

    # Completing dependency makes T-B ready; second evaluation detects stale T-C only.
    _write(root / "tasks/a.txt", "a")
    report2 = _evaluate(queue_obj, root, state=report1["updated_state"], max_next=5)
    assert report2["tasks"]["T-A"]["derived_status"] == "satisfied"
    assert report2["tasks"]["T-B"]["blocked_by"] == []
    assert report2["tasks"]["T-B"]["derived_status"] in ("pending", "stale")
    assert report2["tasks"]["T-C"]["stale"] is True
    assert "T-C" in report2["summary"]["stale_task_ids"]
    assert all(item["id"] != "T-C" for item in report2["next_wave_proposal"])
    assert any(entry["id"] == "T-C" for entry in report2["stale_review"])
    assert report2["ok"] is True

    # Unknown dependency blocks rather than silently ignoring.
    blocked_goal = _make_goal(tasks=[_make_task("T-D", 1, [_file_criterion("T-D-AC1", "tasks/d.txt")], depends_on=["MISSING"])])
    blocked_queue = _base_queue(goals=[blocked_goal])
    blocked_report = evaluator.evaluate_queue(blocked_queue, root=root)
    assert blocked_report["ok"] is False
    assert any("unknown dependency" in error for error in blocked_report["errors"])


# ---------------------------------------------------------------------------
# Queue structural mutation cases
# ---------------------------------------------------------------------------


def test_queue_structural_and_mutation_cases(tmp_path):
    root = tmp_path / "root"
    base = _base_queue()
    baseline = _evaluate(base, root)
    assert baseline["ok"] is True

    def expect_error(mutated: dict, substring: str, name: str) -> None:
        report = _evaluate(mutated, root)
        assert report["ok"] is False, name
        joined = "\n".join(report["errors"])
        assert substring in joined, (name, substring, report["errors"])

    q = copy.deepcopy(base)
    q["schema"] = "wrong"
    expect_error(q, "schema must be", "wrong_schema")

    q = copy.deepcopy(base)
    del q["goals"][0]["objective"]
    expect_error(q, "objective", "missing_objective")

    q = copy.deepcopy(base)
    q["goals"][0]["status"] = "banana"
    expect_error(q, "status", "invalid_goal_status")

    q = copy.deepcopy(base)
    q["goals"][0]["status_label"] = "certain"
    expect_error(q, "status_label", "invalid_status_label")

    q = copy.deepcopy(base)
    q["goals"][0]["tasks"][0]["id"] = q["goals"][0]["id"]
    expect_error(q, "duplicate task id", "task_id_collides_with_goal")

    q = copy.deepcopy(base)
    q["goals"][0]["acceptance_criteria"][0]["id"] = q["queue_checks"][0]["id"]
    expect_error(q, "duplicate criterion id", "duplicate_criterion_id")

    q = copy.deepcopy(base)
    q["goals"][0]["tasks"][0]["depends_on"] = ["MISSING"]
    expect_error(q, "unknown dependency", "unknown_task_dependency")

    q = copy.deepcopy(base)
    tasks = q["goals"][0]["tasks"]
    tasks.append(_make_task("T-2", 2, [_file_criterion("T-2-AC1", "tasks/t2.txt")], depends_on=["T-1"]))
    tasks[0]["depends_on"] = ["T-2"]
    expect_error(q, "dependency cycle", "task_dependency_cycle")

    q = copy.deepcopy(base)
    q["priorities"] = ["other"]
    expect_error(q, "priorities", "priority_list_mismatch")

    q = copy.deepcopy(base)
    del q["goals"][0]["stop_rules"][0]["redirect"]
    expect_error(q, "redirect", "stop_rule_missing_redirect")

    q = copy.deepcopy(base)
    q["current_round"] = 10
    q["goals"][0]["last_progress_round"] = 8
    q["goals"][0].pop("obstruction_record", None)
    expect_error(q, "obstruction_record", "stalled_active_goal")

    q = copy.deepcopy(base)
    q["current_round"] = 10
    q["goals"][0]["last_progress_round"] = 8
    q["goals"][0]["obstruction_record"] = "recorded obstruction with exact caps"
    assert _evaluate(q, root)["ok"] is True

    q = copy.deepcopy(base)
    q["goals"][0]["tasks"][0]["status"] = "done"
    q["goals"][0]["tasks"][0]["evidence"] = ["missing_evidence.py"]
    expect_error(q, "evidence file missing", "done_task_missing_evidence")

    q = copy.deepcopy(base)
    q["goals"][0]["tasks"][0]["status"] = "done"
    q["goals"][0]["tasks"][0]["evidence"] = ["mission_queue_round8.json"]
    # Missing default criterion file tasks/T-1.txt -> enforced failure.
    expect_error(q, "criterion FIX-T-1-AC1 failed", "done_task_criterion_failure")

    q = copy.deepcopy(base)
    q["goals"][0]["acceptance_criteria"] = [
        criterion
        for criterion in q["goals"][0]["acceptance_criteria"]
        if criterion.get("gate") != "final_report"
    ]
    expect_error(q, "missing goal acceptance criterion for gate 'final_report'", "missing_gate")

    q = copy.deepcopy(base)
    q["goals"][0]["tasks"][0]["acceptance_criteria"][0] = {
        "id": "BAD-CERT",
        "description": "bad cert criterion",
        "kind": "proof_certificate",
        "path": "../escape.json",
        "tracks": ["Z"],
    }
    expect_error(q, "tracks", "invalid_certificate_tracks")
    expect_error(q, "..", "path_traversal_rejected")

    q = copy.deepcopy(base)
    q["goals"][0]["tasks"][0]["acceptance_criteria"][0]["kind"] = "magic"
    expect_error(q, "kind", "invalid_criterion_kind")

    q = copy.deepcopy(base)
    q["protocol"]["evaluator"]["passive"] = False
    expect_error(q, "passive", "non_passive_protocol")

    q = copy.deepcopy(base)
    q["external_requirements"]["no_daemon_or_polling_in_package"] = False
    expect_error(q, "no_daemon_or_polling_in_package", "fake_daemon_flag")

    q = copy.deepcopy(base)
    q["goals"][0]["status"] = "done"
    expect_error(q, "non-done tasks", "done_goal_with_queued_task")


def test_certificate_verifier_does_not_mutate_repo(tmp_path):
    root = tmp_path / "root"
    world = _write_cert_world(root)
    criterion = {
        "id": "MUT-1",
        "description": "certificate",
        "kind": "proof_certificate",
        "path": world["certificate"],
        "goal_id": certificates.GOAL_ID,
    }
    queue_obj = _base_queue(goals=[_make_goal(tasks=[_make_task("T-M", criteria=[criterion])])])
    _write(root / "mission_queue_round8.json", json.dumps(queue_obj))
    before = {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}

    for _ in range(2):
        report = certificates.verify_certificate(
            root,
            world["certificate"],
            expected_goal_id=certificates.GOAL_ID,
            allowed_tracks=("A",),
        )
        assert report["complete"] is True
    report = evaluator.evaluate_queue(queue_obj, root=root)
    assert report["ok"] is True
    after = {str(path.relative_to(root)): path.read_bytes() for path in root.rglob("*") if path.is_file()}
    assert after == before


# ---------------------------------------------------------------------------
# CLI, state and lane deliverables
# ---------------------------------------------------------------------------


def test_evaluator_cli_state_roundtrip_and_exit_codes(tmp_path, capsys):
    root = tmp_path / "root"
    queue_obj = _base_queue(
        goals=[
            _make_goal(
                stale_after_evaluations=2,
                tasks=[_make_task("T-1", criteria=[_file_criterion("T-1-AC1", "missing.txt")])],
            )
        ]
    )
    qpath = root / "mission_queue_round8.json"
    _write(qpath, json.dumps(queue_obj))
    state_path = tmp_path / "state.json"
    out_path = tmp_path / "out.json"

    rc = evaluator.main(
        [
            "--queue",
            str(qpath),
            "--root",
            str(root),
            "--write-state",
            str(state_path),
            "--output",
            str(out_path),
            "--now-epoch",
            "1000",
            "--max-next",
            "2",
        ]
    )
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["now_epoch"] == 1000
    assert payload["ok"] is True
    assert json.loads(out_path.read_text()) == payload
    assert state_path.is_file()
    assert payload["updated_state"]["schema"] == evaluator.STATE_SCHEMA
    assert payload["updated_state"]["tasks"]["T-1"]["unchanged_evaluations"] == 0

    before_state = state_path.read_text()
    rc2 = evaluator.main(
        [
            "--queue",
            str(qpath),
            "--root",
            str(root),
            "--state",
            str(state_path),
            "--write-state",
            str(state_path),
            "--now-epoch",
            "1100",
            "--max-next",
            "2",
        ]
    )
    assert rc2 == 0
    payload2 = json.loads(capsys.readouterr().out)
    assert payload2["now_epoch"] == 1100
    assert payload2["updated_state"]["tasks"]["T-1"]["unchanged_evaluations"] == 1
    assert state_path.read_text() != before_state

    # Enforced failure returns exit code 1.
    broken = copy.deepcopy(queue_obj)
    broken["schema"] = "wrong"
    broken_path = root / "mission_queue_round8.json"
    _write(broken_path, json.dumps(broken))
    rc3 = evaluator.main(["--queue", str(broken_path), "--root", str(root)])
    assert rc3 == 1
    payload3 = json.loads(capsys.readouterr().out)
    assert payload3["ok"] is False
    assert any("schema must be" in error for error in payload3["errors"])

    # Missing queue file also returns 1 with a JSON error report.
    rc4 = evaluator.main(["--queue", str(tmp_path / "absent.json"), "--root", str(root)])
    assert rc4 == 1
    payload4 = json.loads(capsys.readouterr().out)
    assert payload4["ok"] is False and "missing queue" in payload4["errors"][0]


def test_lane_claims_and_notes_wellformed():
    claims_path = LANE_DIR / "claims.tsv"
    assert claims_path.is_file()
    with claims_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        assert list(reader.fieldnames or []) == list(certificates.CLAIM_COLUMNS)
        rows = list(reader)
    assert len(rows) >= 5
    ids = [row["id"] for row in rows]
    assert len(ids) == len(set(ids))
    for row in rows:
        assert row["status"] in evaluator.STATUS_LABELS
        for column in certificates.CLAIM_COLUMNS:
            assert row[column].strip(), (row["id"], column)
        assert row["owner"] == "round8-x2-goal"
        assert row["round"] == "8"
    by_id = {row["id"]: row for row in rows}
    assert by_id["R8X2-C3"]["status"] == "proved"
    assert "tests/test_round8_goal.py" in by_id["R8X2-C1"]["evidence"]

    notes = (LANE_DIR / "notes.md").read_text(encoding="utf-8")
    for phrase in (
        "mxyg3lem-z1tb6w",
        "mission_queue_round8.json",
        "proof certificate",
        "adversarial replication",
        "source novelty",
        "tests/Lean",
        "final report",
        "pending",
        "stale",
        "daemon",
        "external scheduler",
        "claims.tsv",
        "mutation",
        "round8_proof_certificate_v1",
    ):
        assert phrase.lower() in notes.lower(), phrase
    assert "TODO" not in notes
    assert "placeholder" not in notes.lower()
