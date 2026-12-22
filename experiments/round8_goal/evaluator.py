"""Deterministic passive evaluator for the Round-8 frontier mission queue.

The evaluator is a pure function over a queue object, a repository root, an
optional opaque caller-persisted state object and an optional caller-supplied
``now_epoch``.  It validates the queue structure, evaluates acceptance
criteria (files, text, test nodes, claim rows, JSON fields and complete proof
certificates), derives deterministic pending / blocked / stale / failed /
satisfied statuses, and returns an updated state object for an external
scheduler to persist.

It records pending and stale states without pretending to be a daemon:

* unenforced failed criteria are reported ``pending`` and are not errors;
* enforced failures (queue checks, ``done`` tasks/goals, ``enforce_now``)
  are reported ``failed`` and make ``ok`` false;
* staleness only advances from caller-supplied state and caller clock;
* no clock, thread, loop, subprocess or network call exists in this module.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from .certificates import (
    CERT_STATUSES,
    GOAL_ID,
    TRACKS,
    canonical_json,
    claim_row_fingerprint,
    file_has_test,
    load_claim_rows,
    safe_rel_path,
    sha256_file,
    sha256_text,
    verify_certificate,
)

ROOT = Path(__file__).resolve().parents[2]
QUEUE_SCHEMA = "round8_mission_queue_v1"
EVAL_SCHEMA = "round8_goal_evaluation_v1"
STATE_SCHEMA = "round8_goal_state_v1"

STATUS_LABELS = [
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
]
GOAL_STATUSES = ["active", "queued", "blocked", "done"]
TASK_STATUSES = ["queued", "active", "done", "redirected"]
DERIVED_STATUSES = ["satisfied", "pending", "stale", "blocked", "failed"]
CRITERION_STATUSES = ["passed", "pending", "failed"]
REQUIRED_GATES = [
    "frontier_theorem",
    "adversarial_replication",
    "source_novelty",
    "tests_lean",
    "final_report",
]
CRITERION_KINDS = [
    "file_exists",
    "text_contains",
    "text_contains_all",
    "claim_status",
    "json_value_equals",
    "test_node",
    "proof_certificate",
    "proof_certificate_any",
]
DEFAULT_STALE_AFTER_EVALUATIONS = 2
DEFAULT_STALE_AFTER_SECONDS = 7 * 24 * 3600

REQUIRED_TOP_KEYS = [
    "schema",
    "goal_id",
    "current_round",
    "protocol",
    "external_requirements",
    "priorities",
    "queue_checks",
    "goals",
]
REQUIRED_PROTOCOL_KEYS = [
    "status_labels",
    "goal_statuses",
    "task_statuses",
    "report_fields",
    "required_acceptance_gates",
    "stop_after_rounds_without_progress",
    "evaluator",
]
REQUIRED_GOAL_KEYS = [
    "id",
    "title",
    "priority",
    "status",
    "status_label",
    "last_progress_round",
    "objective",
    "model_assumptions",
    "dependencies",
    "success_certificate",
    "baselines",
    "acceptance_criteria",
    "stop_rules",
    "next_experiment",
    "tasks",
]
REQUIRED_TASK_KEYS = [
    "id",
    "title",
    "priority",
    "owner_lane",
    "status",
    "deliverable",
    "evidence",
    "depends_on",
    "acceptance_criteria",
]


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _nonempty_str_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) > 0
        and all(_nonempty_str(item) for item in value)
    )


def _path_shape_error(path: Any) -> str | None:
    if not _nonempty_str(path):
        return "path must be a non-empty string"
    candidate = Path(path)
    if candidate.is_absolute():
        return f"path must be relative: {path}"
    if any(part == ".." for part in candidate.parts):
        return f"path must not contain '..': {path}"
    return None


def _json_equal(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return type(a) is type(b) and a == b
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(_json_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return set(a) == set(b) and all(_json_equal(a[k], b[k]) for k in a)
    return a == b


def _resolve_json_path(data: Any, json_path: str) -> tuple[bool, Any]:
    cur = data
    for segment in json_path.split("."):
        if segment == "":
            return False, None
        if isinstance(cur, dict):
            if segment not in cur:
                return False, None
            cur = cur[segment]
        elif isinstance(cur, list):
            try:
                index = int(segment)
            except ValueError:
                return False, None
            if index < 0 or index >= len(cur):
                return False, None
            cur = cur[index]
        else:
            return False, None
    return True, cur


def validate_criterion(criterion: Any) -> list[str]:
    """Return structural errors for one acceptance criterion."""
    errors: list[str] = []
    if not isinstance(criterion, dict):
        return ["criterion must be an object"]
    for key in ("id", "description", "kind"):
        if not _nonempty_str(criterion.get(key)):
            errors.append(f"criterion missing non-empty {key}")
    if "gate" in criterion and not _nonempty_str(criterion["gate"]):
        errors.append("criterion gate must be a non-empty string")
    if "enforce_now" in criterion and not isinstance(criterion["enforce_now"], bool):
        errors.append("criterion enforce_now must be bool")
    kind = criterion.get("kind")
    if kind not in CRITERION_KINDS:
        errors.append(f"criterion kind {kind!r} not in {CRITERION_KINDS}")
        return errors

    def require_path(key: str = "path") -> None:
        shape = _path_shape_error(criterion.get(key))
        if shape:
            errors.append(f"{kind} criterion {key}: {shape}")

    if kind in ("file_exists", "text_contains", "text_contains_all", "json_value_equals", "test_node"):
        require_path()
    if kind == "text_contains" and not _nonempty_str(criterion.get("needle")):
        errors.append("text_contains criterion missing non-empty needle")
    if kind == "text_contains_all":
        needles = criterion.get("needles")
        if not _nonempty_str_list(needles):
            errors.append("text_contains_all criterion needs non-empty needles")
    if kind == "claim_status":
        ledger = criterion.get("ledger")
        shape = _path_shape_error(ledger)
        if shape:
            errors.append(f"claim_status criterion ledger: {shape}")
        if "claim_id" in criterion and not _nonempty_str(criterion["claim_id"]):
            errors.append("claim_status criterion claim_id must be non-empty string")
        if "evidence_contains" in criterion and not _nonempty_str(criterion["evidence_contains"]):
            errors.append("claim_status criterion evidence_contains must be non-empty string")
        allowed = criterion.get("allowed_statuses")
        if not _nonempty_str_list(allowed):
            errors.append("claim_status criterion needs non-empty allowed_statuses")
        else:
            for status in allowed:
                if status not in STATUS_LABELS:
                    errors.append(f"claim_status criterion unknown allowed status {status!r}")
    if kind == "json_value_equals":
        if not _nonempty_str(criterion.get("json_path")):
            errors.append("json_value_equals criterion missing json_path")
        if "expected" not in criterion:
            errors.append("json_value_equals criterion missing expected")
    if kind == "test_node" and "test_name" in criterion:
        if not _nonempty_str(criterion["test_name"]):
            errors.append("test_node criterion test_name must be a non-empty string")
    if kind == "proof_certificate":
        require_path()
        _validate_certificate_options(criterion, errors)
    if kind == "proof_certificate_any":
        paths = criterion.get("paths")
        if not is_path_list(paths):
            errors.append("proof_certificate_any criterion paths must be a non-empty list of paths")
        _validate_certificate_options(criterion, errors)
    return errors


def is_path_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) > 0
        and all(_path_shape_error(item) is None for item in value)
    )


def _validate_certificate_options(criterion: dict, errors: list[str]) -> None:
    if "tracks" in criterion:
        tracks = criterion["tracks"]
        if not _nonempty_str_list(tracks) or any(track not in TRACKS for track in tracks):
            errors.append(f"certificate criterion tracks must be a non-empty subset of {TRACKS}")
    if "status_in" in criterion:
        statuses = criterion["status_in"]
        if not _nonempty_str_list(statuses) or any(status not in CERT_STATUSES for status in statuses):
            errors.append(
                f"certificate criterion status_in must be a non-empty subset of {CERT_STATUSES}"
            )
    if "goal_id" in criterion and not _nonempty_str(criterion["goal_id"]):
        errors.append("certificate criterion goal_id must be a non-empty string")


def _check_file_observation(root: Path, spec: str) -> dict:
    path = root / spec
    return {
        "path": spec,
        "exists": path.is_file(),
        "sha256": sha256_file(path) if path.is_file() else None,
    }


def _check_text_observation(root: Path, spec: str) -> tuple[dict, str | None]:
    path = root / spec
    observation = {
        "path": spec,
        "exists": path.is_file(),
        "sha256": sha256_file(path) if path.is_file() else None,
    }
    if not path.is_file():
        return observation, None
    try:
        return observation, path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return observation, None


def _evaluate_test_node(root: Path, criterion: dict) -> tuple[bool, str, dict]:
    spec = criterion["path"]
    test_name = criterion.get("test_name")
    path = root / spec
    exists = path.is_file()
    present = exists and file_has_test(path, test_name)
    observation = {
        "path": spec,
        "exists": exists,
        "test_name": test_name,
        "test_present": present,
        "sha256": sha256_file(path) if exists else None,
    }
    if not exists:
        return False, f"missing test file {spec}", observation
    if not present:
        if test_name:
            return False, f"missing test function {spec}::{test_name}", observation
        return False, f"no test_ function in {spec}", observation
    if test_name:
        return True, f"test node exists: {spec}::{test_name}", observation
    return True, f"test file has test_ function: {spec}", observation


def _evaluate_claim_status(root: Path, criterion: dict) -> tuple[bool, str, dict]:
    ledger = criterion["ledger"]
    path = root / ledger
    observation = {
        "ledger": ledger,
        "ledger_exists": path.is_file(),
        "ledger_sha256": sha256_file(path) if path.is_file() else None,
        "matched": [],
    }
    rows, load_err = load_claim_rows(path)
    if load_err or rows is None:
        return False, f"claim ledger error {ledger}: {load_err}", observation
    allowed = set(criterion["allowed_statuses"])
    if "claim_id" in criterion:
        selector_kind = "claim_id"
        selector = criterion["claim_id"]
        selected = [row for row in rows if row.get("id", "") == selector]
    elif "evidence_contains" in criterion:
        selector_kind = "evidence_contains"
        selector = criterion["evidence_contains"]
        selected = [row for row in rows if selector in row.get("evidence", "")]
    else:
        selector_kind = "any_claim"
        selector = ""
        selected = list(rows)
    observation["selector_kind"] = selector_kind
    observation["selector"] = selector
    matched = [
        {
            "id": row.get("id", ""),
            "status": row.get("status", ""),
            "fingerprint": claim_row_fingerprint(row),
        }
        for row in selected
    ]
    matched.sort(key=lambda item: (item["id"], item["status"], item["fingerprint"]))
    observation["matched"] = matched
    if not selected:
        return False, f"{selector_kind} not found in {ledger}", observation
    satisfying = [row for row in selected if row.get("status", "") in allowed]
    if not satisfying:
        seen = sorted({row.get("status", "") for row in selected})
        return False, f"status not allowed in {ledger}: {','.join(seen)}", observation
    return True, f"claim status allowed in {ledger} ({selector_kind})", observation


def _evaluate_criterion(root: Path, criterion: dict) -> tuple[bool, str, dict]:
    kind = criterion["kind"]
    if kind == "file_exists":
        obs = _check_file_observation(root, criterion["path"])
        if obs["exists"]:
            return True, f"file exists: {criterion['path']}", obs
        return False, f"missing file {criterion['path']}", obs
    if kind == "text_contains":
        obs, text = _check_text_observation(root, criterion["path"])
        obs["needle"] = criterion["needle"]
        if not obs["exists"]:
            return False, f"missing file {criterion['path']}", obs
        if text is None:
            return False, f"cannot read {criterion['path']}", obs
        if criterion["needle"] not in text:
            obs["matched"] = False
            return False, f"{criterion['path']} does not contain {criterion['needle']!r}", obs
        obs["matched"] = True
        return True, f"{criterion['path']} contains {criterion['needle']!r}", obs
    if kind == "text_contains_all":
        obs, text = _check_text_observation(root, criterion["path"])
        needles = list(criterion["needles"])
        obs["needles"] = needles
        if not obs["exists"]:
            obs["missing_needles"] = needles
            return False, f"missing file {criterion['path']}", obs
        if text is None:
            obs["missing_needles"] = needles
            return False, f"cannot read {criterion['path']}", obs
        missing = [needle for needle in needles if needle not in text]
        obs["missing_needles"] = missing
        if missing:
            return False, f"{criterion['path']} missing needles {missing}", obs
        return True, f"{criterion['path']} contains all {len(needles)} needles", obs
    if kind == "claim_status":
        return _evaluate_claim_status(root, criterion)
    if kind == "json_value_equals":
        spec = criterion["path"]
        path = root / spec
        obs = {
            "path": spec,
            "exists": path.is_file(),
            "sha256": sha256_file(path) if path.is_file() else None,
            "json_path": criterion["json_path"],
        }
        if not path.is_file():
            return False, f"missing JSON file {spec}", obs
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return False, f"cannot parse JSON {spec}", obs
        found, actual = _resolve_json_path(data, criterion["json_path"])
        obs["actual"] = actual if found else None
        if not found:
            return False, f"JSON path {criterion['json_path']} not found in {spec}", obs
        if not _json_equal(actual, criterion["expected"]):
            return (
                False,
                f"{spec}:{criterion['json_path']} = {actual!r} != {criterion['expected']!r}",
                obs,
            )
        return True, f"{spec}:{criterion['json_path']} == {criterion['expected']!r}", obs
    if kind == "test_node":
        return _evaluate_test_node(root, criterion)
    if kind == "proof_certificate":
        result = verify_certificate(
            root,
            criterion["path"],
            expected_goal_id=criterion.get("goal_id"),
            allowed_tracks=criterion.get("tracks"),
            allowed_statuses=criterion.get("status_in"),
        )
        obs = {
            "certificate": result,
            "certificate_sha256": result.get("certificate_sha256"),
            "reasons": list(result.get("reasons") or []),
        }
        if result["complete"]:
            detail = (
                f"certificate complete: {result.get('certificate_id')} "
                f"(track {result.get('track')}, status {result.get('status')})"
            )
            return True, detail, obs
        detail = "certificate incomplete: " + ", ".join(result.get("reasons") or ["unknown"])
        return False, detail, obs
    if kind == "proof_certificate_any":
        candidates = []
        complete_result = None
        for rel_path in criterion["paths"]:
            result = verify_certificate(
                root,
                rel_path,
                expected_goal_id=criterion.get("goal_id"),
                allowed_tracks=criterion.get("tracks"),
                allowed_statuses=criterion.get("status_in"),
            )
            summary = {
                "path": rel_path,
                "exists": result.get("exists"),
                "complete": result.get("complete"),
                "certificate_id": result.get("certificate_id"),
                "certificate_sha256": result.get("certificate_sha256"),
                "track": result.get("track"),
                "status": result.get("status"),
                "reasons": list(result.get("reasons") or []),
            }
            candidates.append(summary)
            if result["complete"] and complete_result is None:
                complete_result = (rel_path, result)
        obs = {"candidates": candidates}
        if complete_result is not None:
            rel_path, result = complete_result
            detail = (
                f"certificate complete at {rel_path}: {result.get('certificate_id')} "
                f"(track {result.get('track')}, status {result.get('status')})"
            )
            return True, detail, obs
        pieces = []
        for summary in candidates:
            reason = summary["reasons"][0] if summary["reasons"] else "incomplete"
            pieces.append(f"{summary['path']}:{reason}")
        return False, "no complete certificate among candidates: " + "; ".join(pieces), obs
    return False, f"unsupported criterion kind {kind!r}", {}


def _evaluate_staleness(
    signature: str,
    previous: dict | None,
    satisfied: bool,
    now_epoch: int | None,
    stale_after_evaluations: int,
    stale_after_seconds: int,
) -> dict:
    prev = previous or {}
    prev_signature = prev.get("progress_signature")
    if prev_signature == signature:
        unchanged_evaluations = int(prev.get("unchanged_evaluations", 0)) + 1
        last_changed_epoch = prev.get("last_changed_epoch")
        if last_changed_epoch is None and now_epoch is not None:
            last_changed_epoch = now_epoch
    else:
        unchanged_evaluations = 0
        if now_epoch is not None:
            last_changed_epoch = now_epoch
        else:
            last_changed_epoch = prev.get("last_changed_epoch")
    last_evaluated_epoch = (
        now_epoch if now_epoch is not None else prev.get("last_evaluated_epoch")
    )
    if satisfied:
        stale = False
        stale_reason = "acceptance_met"
    elif unchanged_evaluations >= stale_after_evaluations:
        stale = True
        stale_reason = f"no_progress_for_{unchanged_evaluations}_evaluations"
    elif (
        now_epoch is not None
        and last_changed_epoch is not None
        and now_epoch - int(last_changed_epoch) >= stale_after_seconds
    ):
        stale = True
        stale_reason = "time_threshold_exceeded"
    elif prev_signature is None:
        stale = False
        stale_reason = "first_evaluation"
    elif prev_signature == signature:
        stale = False
        stale_reason = "unchanged_below_threshold"
    else:
        stale = False
        stale_reason = "progress_since_last_evaluation"
    return {
        "progress_signature": signature,
        "unchanged_evaluations": unchanged_evaluations,
        "last_changed_epoch": last_changed_epoch,
        "last_evaluated_epoch": last_evaluated_epoch,
        "stale": stale,
        "stale_reason": stale_reason,
    }


def _validate_queue_structure(
    queue: Any,
    root: Path,
) -> tuple[list[str], list[str], dict[str, Any]]:
    """Validate queue structure and return errors, warnings and parsed nodes."""
    errors: list[str] = []
    warnings: list[str] = []
    parsed: dict[str, Any] = {
        "goal_ids": [],
        "task_ids": [],
        "goals": {},
        "tasks": {},
        "queue_checks": [],
        "protocol": {},
    }
    if not isinstance(queue, dict):
        return ["queue root must be a JSON object"], warnings, parsed
    for key in REQUIRED_TOP_KEYS:
        if key not in queue:
            errors.append(f"queue missing required key {key}")
    if queue.get("schema") != QUEUE_SCHEMA:
        errors.append(f"schema must be {QUEUE_SCHEMA!r}, got {queue.get('schema')!r}")
    if not _nonempty_str(queue.get("goal_id")):
        errors.append("goal_id must be a non-empty string")
    current_round = queue.get("current_round")
    if (
        not isinstance(current_round, int)
        or isinstance(current_round, bool)
        or current_round < 1
    ):
        errors.append("current_round must be a positive integer")
        current_round = 1

    protocol = queue.get("protocol")
    if not isinstance(protocol, dict):
        errors.append("protocol must be an object")
        protocol = {}
    for key in REQUIRED_PROTOCOL_KEYS:
        if key not in protocol:
            errors.append(f"protocol missing {key}")
    if protocol.get("status_labels") != STATUS_LABELS:
        errors.append("protocol.status_labels must equal the canonical status label list")
    if protocol.get("goal_statuses") != GOAL_STATUSES:
        errors.append("protocol.goal_statuses must equal the canonical goal status list")
    if protocol.get("task_statuses") != TASK_STATUSES:
        errors.append("protocol.task_statuses must equal the canonical task status list")
    if not _nonempty_str_list(protocol.get("report_fields")):
        errors.append("protocol.report_fields must be a non-empty string list")
    required_gates = protocol.get("required_acceptance_gates")
    if not _nonempty_str_list(required_gates):
        errors.append("protocol.required_acceptance_gates must be a non-empty string list")
        required_gates = []
    else:
        for gate in required_gates:
            if gate not in REQUIRED_GATES:
                errors.append(f"protocol.required_acceptance_gates unknown gate {gate!r}")
    stop_after = protocol.get("stop_after_rounds_without_progress")
    if (
        not isinstance(stop_after, int)
        or isinstance(stop_after, bool)
        or stop_after < 1
    ):
        errors.append("protocol.stop_after_rounds_without_progress must be a positive integer")
        stop_after = 2
    evaluator_meta = protocol.get("evaluator")
    if not isinstance(evaluator_meta, dict) or not _nonempty_str(
        evaluator_meta.get("command")
    ):
        errors.append("protocol.evaluator must declare a non-empty command")
    else:
        if evaluator_meta.get("passive") is not True:
            errors.append("protocol.evaluator.passive must be true")
        if evaluator_meta.get("deterministic") is not True:
            errors.append("protocol.evaluator.deterministic must be true")
        if evaluator_meta.get("requires_external_scheduler") is not True:
            errors.append("protocol.evaluator.requires_external_scheduler must be true")
    parsed["protocol"] = protocol

    external = queue.get("external_requirements")
    if not isinstance(external, dict):
        errors.append("external_requirements must be an object")
    else:
        if external.get("evaluator_is_passive") is not True:
            errors.append("external_requirements.evaluator_is_passive must be true")
        if external.get("no_daemon_or_polling_in_package") is not True:
            errors.append("external_requirements.no_daemon_or_polling_in_package must be true")
        if not _nonempty_str_list(external.get("scheduler_wake_source_required")):
            errors.append(
                "external_requirements.scheduler_wake_source_required must be a non-empty string list"
            )
        if not _nonempty_str_list(external.get("not_implemented")):
            errors.append("external_requirements.not_implemented must be a non-empty string list")

    seen_criterion_ids: set[str] = set()

    def validate_criteria(criteria: Any, scope: str) -> list[dict]:
        if not isinstance(criteria, list) or not criteria:
            errors.append(f"{scope}: acceptance_criteria must be a non-empty list")
            return []
        valid = []
        for criterion in criteria:
            structural = validate_criterion(criterion)
            if not isinstance(criterion, dict):
                errors.extend(f"{scope}: {msg}" for msg in structural)
                continue
            cid = criterion.get("id")
            if isinstance(cid, str) and cid:
                if cid in seen_criterion_ids:
                    errors.append(f"{scope}: duplicate criterion id {cid!r}")
                seen_criterion_ids.add(cid)
            if structural:
                errors.extend(f"{scope}: {msg}" for msg in structural)
                continue
            valid.append(criterion)
        return valid

    queue_checks = queue.get("queue_checks")
    if not isinstance(queue_checks, list) or not queue_checks:
        errors.append("queue_checks must be a non-empty list of criteria")
        queue_checks = []
    parsed["queue_checks"] = validate_criteria(queue_checks, "queue")

    goals = queue.get("goals")
    if not isinstance(goals, list) or not goals:
        errors.append("goals must be a non-empty list")
        goals = []

    goal_ids: list[str] = []
    task_ids: list[str] = []
    goal_priority: dict[str, int] = {}
    goal_dependencies: dict[str, list[str]] = {}
    task_dependencies: dict[str, list[str]] = {}
    all_nodes: dict[str, dict] = {}

    for goal_index, goal in enumerate(goals):
        if not isinstance(goal, dict):
            errors.append(f"goal[{goal_index}] must be an object")
            continue
        missing = [key for key in REQUIRED_GOAL_KEYS if key not in goal]
        if missing:
            errors.append(f"goal[{goal_index}] missing keys {missing}")
        gid = goal.get("id")
        scope = f"goal:{gid}" if _nonempty_str(gid) else f"goal[{goal_index}]"
        if not _nonempty_str(gid):
            errors.append(f"{scope}: missing non-empty id")
            continue
        if gid in goal_ids:
            errors.append(f"{scope}: duplicate goal id {gid!r}")
            continue
        goal_ids.append(gid)
        all_nodes[gid] = {"kind": "goal"}
        for key in ("title", "objective", "success_certificate", "next_experiment"):
            if not _nonempty_str(goal.get(key)):
                errors.append(f"{scope}: {key} must be a non-empty string")
        for key in ("model_assumptions", "baselines"):
            if not _nonempty_str_list(goal.get(key)):
                errors.append(f"{scope}: {key} must be a non-empty string list")
        status = goal.get("status")
        if status not in GOAL_STATUSES:
            errors.append(f"{scope}: status {status!r} not in {GOAL_STATUSES}")
        status_label = goal.get("status_label")
        if status_label not in STATUS_LABELS:
            errors.append(f"{scope}: status_label {status_label!r} not in {STATUS_LABELS}")
        priority = goal.get("priority")
        if not isinstance(priority, int) or isinstance(priority, bool) or priority < 1:
            errors.append(f"{scope}: priority must be a positive integer")
            priority = 0
        goal_priority[gid] = priority
        last_progress = goal.get("last_progress_round")
        if (
            not isinstance(last_progress, int)
            or isinstance(last_progress, bool)
            or last_progress < 1
            or last_progress > current_round
        ):
            errors.append(f"{scope}: last_progress_round must be in [1, current_round]")
            last_progress = current_round
        if status == "active" and current_round - last_progress >= stop_after:
            if not _nonempty_str(goal.get("obstruction_record")):
                errors.append(
                    f"{scope}: active and stalled {current_round - last_progress} rounds "
                    f">= {stop_after} without obstruction_record"
                )
        deps = goal.get("dependencies")
        if not isinstance(deps, list) or not all(_nonempty_str(dep) for dep in deps):
            errors.append(f"{scope}: dependencies must be a list of goal/task ids")
            deps = []
        goal_dependencies[gid] = list(deps)
        stop_rules = goal.get("stop_rules")
        if not isinstance(stop_rules, list) or not stop_rules:
            errors.append(f"{scope}: stop_rules must be a non-empty list")
            stop_rules = []
        for idx, rule in enumerate(stop_rules):
            if not isinstance(rule, dict):
                errors.append(f"{scope}: stop_rules[{idx}] must be an object")
                continue
            if not _nonempty_str(rule.get("condition")):
                errors.append(f"{scope}: stop_rules[{idx}] missing condition")
            if not _nonempty_str(rule.get("redirect")):
                errors.append(f"{scope}: stop_rules[{idx}] missing redirect")
            if "max_rounds_without_progress" in rule:
                val = rule["max_rounds_without_progress"]
                if not isinstance(val, int) or isinstance(val, bool) or val < 1:
                    errors.append(
                        f"{scope}: stop_rules[{idx}].max_rounds_without_progress must be positive int"
                    )
        goal_criteria = validate_criteria(goal.get("acceptance_criteria"), scope)
        gate_tags = {
            criterion.get("gate")
            for criterion in goal_criteria
            if isinstance(criterion.get("gate"), str)
        }
        for gate in required_gates or []:
            if gate not in gate_tags:
                errors.append(f"{scope}: missing goal acceptance criterion for gate {gate!r}")

        tasks = goal.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            errors.append(f"{scope}: tasks must be a non-empty list")
            tasks = []
        done_task_count = 0
        task_priorities: set[int] = set()
        for task_index, task in enumerate(tasks):
            if not isinstance(task, dict):
                errors.append(f"{scope}: task[{task_index}] must be an object")
                continue
            missing = [key for key in REQUIRED_TASK_KEYS if key not in task]
            tid = task.get("id")
            tscope = f"task:{tid}" if _nonempty_str(tid) else f"{scope}:task[{task_index}]"
            if missing:
                errors.append(f"{tscope}: missing keys {missing}")
            if not _nonempty_str(tid):
                errors.append(f"{tscope}: missing non-empty id")
                continue
            if tid in task_ids or tid in goal_ids:
                errors.append(f"{tscope}: duplicate task id {tid!r}")
                continue
            task_ids.append(tid)
            all_nodes[tid] = {"kind": "task", "owner": gid}
            for key in ("title", "owner_lane", "deliverable"):
                if not _nonempty_str(task.get(key)):
                    errors.append(f"{tscope}: {key} must be a non-empty string")
            tstatus = task.get("status")
            if tstatus not in TASK_STATUSES:
                errors.append(f"{tscope}: status {tstatus!r} not in {TASK_STATUSES}")
            if tstatus == "done":
                done_task_count += 1
            tpriority = task.get("priority")
            if (
                not isinstance(tpriority, int)
                or isinstance(tpriority, bool)
                or tpriority < 1
            ):
                errors.append(f"{tscope}: priority must be a positive integer")
            elif tpriority in task_priorities:
                errors.append(f"{tscope}: duplicate task priority {tpriority}")
            else:
                task_priorities.add(tpriority)
            evidence = task.get("evidence")
            if not isinstance(evidence, list) or not all(_nonempty_str(p) for p in evidence):
                errors.append(f"{tscope}: evidence must be a list of relative paths")
                evidence = []
            for example_path in evidence:
                shape = _path_shape_error(example_path)
                if shape:
                    errors.append(f"{tscope}: evidence {example_path!r}: {shape}")
                elif tstatus == "done" and not (root / example_path).is_file():
                    errors.append(f"{tscope}: evidence file missing: {example_path}")
            if tstatus == "done" and not evidence:
                errors.append(f"{tscope}: done task must list non-empty evidence")
            tdeps = task.get("depends_on")
            if not isinstance(tdeps, list) or not all(_nonempty_str(d) for d in tdeps):
                errors.append(f"{tscope}: depends_on must be a list of ids")
                tdeps = []
            task_dependencies[tid] = list(tdeps)
            task_criteria = validate_criteria(task.get("acceptance_criteria"), tscope)
            parsed["tasks"][tid] = {
                "goal_id": gid,
                "task": task,
                "criteria": task_criteria,
            }
        if status == "done" and done_task_count != len(tasks):
            errors.append(f"{scope}: done goal has {len(tasks) - done_task_count} non-done tasks")
        parsed["goals"][gid] = {
            "goal": goal,
            "criteria": goal_criteria,
        }
        parsed["goal_ids"].append(gid)

    # Goal order/priorities.
    priorities = queue.get("priorities")
    if not isinstance(priorities, list) or not priorities or not all(
        _nonempty_str(x) for x in priorities
    ):
        errors.append("priorities must be a non-empty list of goal ids")
        priorities = []
    if len(set(priorities)) != len(priorities):
        errors.append("priorities contains duplicate goal ids")
    if priorities:
        if set(priorities) != set(goal_ids):
            errors.append("priorities must list each goal id exactly once")
        expected_order = sorted(
            [gid for gid in goal_ids if gid in goal_priority],
            key=lambda gid: goal_priority.get(gid, 0),
        )
        if priorities != expected_order:
            errors.append("priorities must match ascending goal priority order")
    ordered_priorities = [goal_priority[gid] for gid in goal_ids if gid in goal_priority]
    if len(ordered_priorities) != len(set(ordered_priorities)):
        errors.append("goal priorities must be unique")

    # Dependency graph over goals+tasks: existence, self-loops, cycles.
    node_ids = set(all_nodes)
    edges: dict[str, list[str]] = {}
    for gid, deps in goal_dependencies.items():
        edges[gid] = list(deps)
        for dep in deps:
            if dep == gid:
                errors.append(f"goal:{gid}: depends on itself")
            elif dep not in node_ids:
                errors.append(f"goal:{gid}: unknown dependency {dep!r}")
            elif dep in goal_priority and goal_priority[dep] >= goal_priority[gid]:
                errors.append(
                    f"goal:{gid}: dependency {dep} has priority {goal_priority[dep]} "
                    f">= {goal_priority[gid]}"
                )
    for tid, deps in task_dependencies.items():
        edges[tid] = list(deps)
        for dep in deps:
            if dep == tid:
                errors.append(f"task:{tid}: depends on itself")
            elif dep not in node_ids:
                errors.append(f"task:{tid}: unknown dependency {dep!r}")

    color: dict[str, int] = {node: 0 for node in node_ids}

    def visit(node: str, trail: list[str]) -> bool:
        color[node] = 1
        for dep in edges.get(node, []):
            if dep not in node_ids:
                continue
            if color[dep] == 1:
                errors.append(f"dependency cycle detected: {' -> '.join(trail + [dep])}")
                return False
            if color[dep] == 0 and not visit(dep, trail + [dep]):
                return False
        color[node] = 2
        return True

    for node in sorted(node_ids):
        if color[node] == 0:
            if not visit(node, [node]):
                break

    parsed["task_ids"] = list(task_ids)
    parsed["node_ids"] = node_ids
    parsed["goal_dependencies"] = goal_dependencies
    parsed["task_dependencies"] = task_dependencies
    parsed["all_nodes"] = all_nodes
    return errors, warnings, parsed


def evaluate_queue(
    queue: dict,
    root: Path | str = ROOT,
    state: dict | None = None,
    now_epoch: int | None = None,
    max_next: int = 5,
) -> dict:
    """Evaluate a Round-8 mission queue deterministically."""
    root_path = Path(root).resolve()
    errors, warnings, parsed = _validate_queue_structure(queue, root_path)
    criterion_records: list[dict] = []

    def run_criteria(
        criteria: list[dict],
        scope: str,
        enforced_override: bool,
    ) -> list[dict]:
        records = []
        for criterion in criteria:
            passed, detail, observation = _evaluate_criterion(root_path, criterion)
            enforced = enforced_override or criterion.get("enforce_now") is True
            if passed:
                status = "passed"
            elif enforced:
                status = "failed"
                errors.append(f"{scope}: criterion {criterion['id']} failed: {detail}")
            else:
                status = "pending"
            record = {
                "scope": scope,
                "id": criterion["id"],
                "gate": criterion.get("gate"),
                "kind": criterion["kind"],
                "description": criterion["description"],
                "enforced": enforced,
                "status": status,
                "detail": detail,
                "observation": observation,
            }
            records.append(record)
            criterion_records.append(record)
        return records

    # Always-enforced queue checks.
    run_criteria(parsed["queue_checks"], "queue", True)

    if not isinstance(queue, dict):
        return _error_report(queue, errors, warnings, criterion_records, now_epoch)

    previous_state = state or {}
    prev_goals = previous_state.get("goals") or {}
    prev_tasks = previous_state.get("tasks") or {}

    goal_records: dict[str, dict] = {}
    task_records: dict[str, dict] = {}
    task_signatures: dict[str, str] = {}
    goal_criteria_records: dict[str, list[dict]] = {}
    task_criteria_records: dict[str, list[dict]] = {}

    # Collect declared nodes in deterministic queue order.
    goals_list = queue.get("goals") if isinstance(queue.get("goals"), list) else []
    for goal in goals_list:
        if not isinstance(goal, dict) or not _nonempty_str(goal.get("id")):
            continue
        gid = goal["id"]
        if gid not in parsed["goals"]:
            continue
        goal_declared = goal
        goal_criteria = parsed["goals"][gid]["criteria"]
        goal_enforced = goal_declared.get("status") == "done"
        gcrit = run_criteria(goal_criteria, f"goal:{gid}", goal_enforced)
        goal_criteria_records[gid] = gcrit
        tasks = goal_declared.get("tasks") if isinstance(goal_declared.get("tasks"), list) else []
        for task in tasks:
            if not isinstance(task, dict) or not _nonempty_str(task.get("id")):
                continue
            tid = task["id"]
            if tid not in parsed["tasks"]:
                continue
            task_criteria = parsed["tasks"][tid]["criteria"]
            task_enforced = task.get("status") == "done"
            tcrit = run_criteria(task_criteria, f"task:{tid}", task_enforced)
            task_criteria_records[tid] = tcrit
            task_obs = {
                "declared_status": task.get("status"),
                "criteria": [
                    {
                        "id": rec["id"],
                        "status": rec["status"],
                        "detail": rec["detail"],
                        "observation": rec["observation"],
                    }
                    for rec in tcrit
                ],
            }
            task_signature = sha256_text(canonical_json(task_obs))
            task_signatures[tid] = task_signature
            task_records[tid] = {
                "id": tid,
                "goal_id": gid,
                "priority": task.get("priority"),
                "owner_lane": task.get("owner_lane"),
                "title": task.get("title"),
                "declared_status": task.get("status"),
                "depends_on": list(task.get("depends_on") or []),
                "criteria_ids": [rec["id"] for rec in tcrit],
                "criteria_passed": all(rec["status"] == "passed" for rec in tcrit)
                and bool(tcrit)
                and len(tcrit) == len(task.get("acceptance_criteria") or []),
                "criteria_failed": any(rec["status"] == "failed" for rec in tcrit)
                or len(tcrit) != len(task.get("acceptance_criteria") or []),
                "progress_signature": task_signature,
            }

    # Deterministic order lists.
    ordered_task_ids: list[str] = []
    for goal in goals_list:
        if not isinstance(goal, dict):
            continue
        for task in goal.get("tasks") or []:
            if isinstance(task, dict) and task.get("id") in task_records:
                ordered_task_ids.append(task["id"])
    ordered_goal_ids = [
        goal["id"]
        for goal in goals_list
        if isinstance(goal, dict) and goal.get("id") in parsed["goals"]
    ]

    # First pass: criteria satisfaction before dependency/staleness statuses.
    task_all_passed = {tid: task_records[tid]["criteria_passed"] for tid in ordered_task_ids}
    task_any_failed = {tid: task_records[tid]["criteria_failed"] for tid in ordered_task_ids}
    goal_all_passed: dict[str, bool] = {}
    goal_any_failed: dict[str, bool] = {}
    for gid in ordered_goal_ids:
        gcrit = goal_criteria_records.get(gid, [])
        goal_all_passed[gid] = (
            all(rec["status"] == "passed" for rec in gcrit)
            and bool(gcrit)
            and len(gcrit) == len(parsed["goals"][gid]["goal"].get("acceptance_criteria") or [])
        )
        nested_tasks = [
            tid for tid in ordered_task_ids if task_records[tid]["goal_id"] == gid
        ]
        goal_any_failed[gid] = (
            any(rec["status"] == "failed" for rec in gcrit)
            or len(gcrit) != len(parsed["goals"][gid]["goal"].get("acceptance_criteria") or [])
            or any(task_any_failed[tid] for tid in nested_tasks)
        )

    def dependency_satisfied(dep: str) -> bool:
        if dep in goal_all_passed:
            return goal_all_passed[dep]
        if dep in task_all_passed:
            return task_all_passed[dep]
        return False

    # Task staleness/status.
    for tid in ordered_task_ids:
        record = task_records[tid]
        gid = record["goal_id"]
        goal_obj = parsed["goals"][gid]["goal"]
        threshold_eval = int(
            parsed["tasks"][tid]["task"].get(
                "stale_after_evaluations",
                goal_obj.get("stale_after_evaluations", DEFAULT_STALE_AFTER_EVALUATIONS),
            )
        )
        threshold_sec = int(
            parsed["tasks"][tid]["task"].get(
                "stale_after_seconds",
                goal_obj.get("stale_after_seconds", DEFAULT_STALE_AFTER_SECONDS),
            )
        )
        staleness = _evaluate_staleness(
            record["progress_signature"],
            prev_tasks.get(tid),
            task_all_passed[tid],
            now_epoch,
            threshold_eval,
            threshold_sec,
        )
        record.update(staleness)
        record["stale_after_evaluations"] = threshold_eval
        record["stale_after_seconds"] = threshold_sec
        deps = record["depends_on"]
        blocked_by = [dep for dep in deps if not dependency_satisfied(dep)]
        record["blocked_by"] = blocked_by
        if task_any_failed[tid]:
            derived = "failed"
            action = "fix_or_retract"
        elif task_all_passed[tid]:
            derived = "satisfied"
            action = "none"
        elif blocked_by:
            derived = "blocked"
            action = "wait_on_dependencies"
        elif record["stale"]:
            derived = "stale"
            action = "stop_or_redirect_review"
        else:
            derived = "pending"
            action = "propose"
        record["derived_status"] = derived
        record["action"] = action
        record["ready"] = derived == "pending"

    # Goal staleness/status.
    for gid in ordered_goal_ids:
        goal_obj = parsed["goals"][gid]["goal"]
        gcrit = goal_criteria_records.get(gid, [])
        nested_tids = [tid for tid in ordered_task_ids if task_records[tid]["goal_id"] == gid]
        goal_obs = {
            "declared_status": goal_obj.get("status"),
            "criteria": [
                {
                    "id": rec["id"],
                    "status": rec["status"],
                    "detail": rec["detail"],
                    "observation": rec["observation"],
                }
                for rec in gcrit
            ],
            "task_signatures": {tid: task_signatures[tid] for tid in nested_tids},
        }
        signature = sha256_text(canonical_json(goal_obs))
        threshold_eval = int(
            goal_obj.get("stale_after_evaluations", DEFAULT_STALE_AFTER_EVALUATIONS)
        )
        threshold_sec = int(
            goal_obj.get("stale_after_seconds", DEFAULT_STALE_AFTER_SECONDS)
        )
        staleness = _evaluate_staleness(
            signature,
            prev_goals.get(gid),
            goal_all_passed[gid],
            now_epoch,
            threshold_eval,
            threshold_sec,
        )
        deps = list(goal_obj.get("dependencies") or [])
        blocked_by = [dep for dep in deps if not dependency_satisfied(dep)]
        record = {
            "id": gid,
            "priority": goal_obj.get("priority"),
            "title": goal_obj.get("title"),
            "declared_status": goal_obj.get("status"),
            "status_label": goal_obj.get("status_label"),
            "depends_on": deps,
            "blocked_by": blocked_by,
            "criteria_ids": [rec["id"] for rec in gcrit],
            "task_ids": nested_tids,
            "progress_signature": signature,
            **staleness,
            "stale_after_evaluations": threshold_eval,
            "stale_after_seconds": threshold_sec,
        }
        if goal_any_failed[gid]:
            derived = "failed"
            action = "fix_or_retract"
        elif goal_all_passed[gid]:
            derived = "satisfied"
            action = "none"
        elif blocked_by:
            derived = "blocked"
            action = "wait_on_dependencies"
        elif record["stale"]:
            derived = "stale"
            action = "stop_or_redirect_review"
        else:
            derived = "pending"
            action = "propose"
        record["derived_status"] = derived
        record["action"] = action
        record["ready"] = derived == "pending"
        goal_records[gid] = record

    def ids_where(items: list[str], records: dict[str, dict], key: str, value: str) -> list[str]:
        return [
            item
            for item in items
            if item in records and records[item].get(key) == value
        ]

    summary = {
        "goals": len(ordered_goal_ids),
        "tasks": len(ordered_task_ids),
        "queue_checks": len(parsed["queue_checks"]),
        "criteria": {
            "passed": sum(1 for r in criterion_records if r["status"] == "passed"),
            "pending": sum(1 for r in criterion_records if r["status"] == "pending"),
            "failed": sum(1 for r in criterion_records if r["status"] == "failed"),
            "total": len(criterion_records),
        },
        "goal_statuses": {
            status: sum(
                1 for gid in ordered_goal_ids if goal_records[gid]["derived_status"] == status
            )
            for status in DERIVED_STATUSES
        },
        "task_statuses": {
            status: sum(
                1 for tid in ordered_task_ids if task_records[tid]["derived_status"] == status
            )
            for status in DERIVED_STATUSES
        },
        "satisfied_goal_ids": ids_where(
            ordered_goal_ids, goal_records, "derived_status", "satisfied"
        ),
        "pending_goal_ids": ids_where(
            ordered_goal_ids, goal_records, "derived_status", "pending"
        ),
        "stale_goal_ids": ids_where(
            ordered_goal_ids, goal_records, "derived_status", "stale"
        ),
        "blocked_goal_ids": ids_where(
            ordered_goal_ids, goal_records, "derived_status", "blocked"
        ),
        "failed_goal_ids": ids_where(
            ordered_goal_ids, goal_records, "derived_status", "failed"
        ),
        "satisfied_task_ids": ids_where(
            ordered_task_ids, task_records, "derived_status", "satisfied"
        ),
        "pending_task_ids": ids_where(
            ordered_task_ids, task_records, "derived_status", "pending"
        ),
        "stale_task_ids": ids_where(
            ordered_task_ids, task_records, "derived_status", "stale"
        ),
        "blocked_task_ids": ids_where(
            ordered_task_ids, task_records, "derived_status", "blocked"
        ),
        "failed_task_ids": ids_where(
            ordered_task_ids, task_records, "derived_status", "failed"
        ),
    }

    proposal_candidates = []
    for gid in ordered_goal_ids:
        goal_priority = goal_records[gid]["priority"] if goal_records[gid]["priority"] else 0
        for tid in goal_records[gid]["task_ids"]:
            record = task_records[tid]
            if record["ready"]:
                proposal_candidates.append(
                    (
                        goal_priority,
                        record["priority"] if record["priority"] else 0,
                        tid,
                        {
                            "id": tid,
                            "kind": "task",
                            "goal_id": gid,
                            "priority": record["priority"],
                            "owner_lane": record["owner_lane"],
                            "title": record["title"],
                            "derived_status": record["derived_status"],
                        },
                    )
                )
    proposal_candidates.sort(key=lambda item: (item[0], item[1], item[2]))
    next_wave_proposal = [item[3] for item in proposal_candidates[: max(0, int(max_next))]]

    stale_review = []
    for gid in ordered_goal_ids:
        record = goal_records[gid]
        if record["stale"]:
            stale_review.append(
                {"id": gid, "kind": "goal", "goal_id": gid, "reason": record["stale_reason"]}
            )
    for tid in ordered_task_ids:
        record = task_records[tid]
        if record["stale"]:
            stale_review.append(
                {
                    "id": tid,
                    "kind": "task",
                    "goal_id": record["goal_id"],
                    "reason": record["stale_reason"],
                }
            )

    updated_state_goals = {}
    for gid in ordered_goal_ids:
        record = goal_records[gid]
        updated_state_goals[gid] = {
            "progress_signature": record["progress_signature"],
            "unchanged_evaluations": record["unchanged_evaluations"],
            "last_changed_epoch": record["last_changed_epoch"],
            "last_evaluated_epoch": record["last_evaluated_epoch"],
            "satisfied": record["derived_status"] == "satisfied",
            "derived_status": record["derived_status"],
            "stale": record["stale"],
        }
    updated_state_tasks = {}
    for tid in ordered_task_ids:
        record = task_records[tid]
        updated_state_tasks[tid] = {
            "progress_signature": record["progress_signature"],
            "unchanged_evaluations": record["unchanged_evaluations"],
            "last_changed_epoch": record["last_changed_epoch"],
            "last_evaluated_epoch": record["last_evaluated_epoch"],
            "satisfied": record["derived_status"] == "satisfied",
            "derived_status": record["derived_status"],
            "stale": record["stale"],
        }

    return {
        "schema": EVAL_SCHEMA,
        "queue_schema": queue.get("schema") if isinstance(queue, dict) else None,
        "queue_goal_id": queue.get("goal_id") if isinstance(queue, dict) else None,
        "now_epoch": now_epoch,
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "summary": summary,
        "goals": goal_records,
        "tasks": task_records,
        "criteria": criterion_records,
        "next_wave_proposal": next_wave_proposal,
        "stale_review": stale_review,
        "updated_state": {
            "schema": STATE_SCHEMA,
            "goals": updated_state_goals,
            "tasks": updated_state_tasks,
        },
        "external_requirements": (
            queue.get("external_requirements") if isinstance(queue, dict) else None
        ),
    }


def _error_report(
    queue: Any,
    errors: list[str],
    warnings: list[str],
    criterion_records: list[dict],
    now_epoch: int | None,
) -> dict:
    return {
        "schema": EVAL_SCHEMA,
        "queue_schema": queue.get("schema") if isinstance(queue, dict) else None,
        "queue_goal_id": queue.get("goal_id") if isinstance(queue, dict) else None,
        "now_epoch": now_epoch,
        "ok": False,
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "goals": 0,
            "tasks": 0,
            "criteria": {
                "passed": sum(1 for r in criterion_records if r["status"] == "passed"),
                "pending": sum(1 for r in criterion_records if r["status"] == "pending"),
                "failed": sum(1 for r in criterion_records if r["status"] == "failed"),
                "total": len(criterion_records),
            },
        },
        "goals": {},
        "tasks": {},
        "criteria": criterion_records,
        "next_wave_proposal": [],
        "stale_review": [],
        "updated_state": {"schema": STATE_SCHEMA, "goals": {}, "tasks": {}},
        "external_requirements": None,
    }


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(value: Any) -> str:
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True) + "\n"


def evaluate_queue_file(
    queue_path: Path | str = ROOT / "mission_queue_round8.json",
    root: Path | str = ROOT,
    state: dict | None = None,
    now_epoch: int | None = None,
    max_next: int = 5,
) -> dict:
    path = Path(queue_path)
    root_path = Path(root)
    try:
        queue = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        return {
            "schema": EVAL_SCHEMA,
            "ok": False,
            "errors": [f"cannot read queue {path}: {exc}"],
            "warnings": [],
            "criteria": [],
            "summary": {},
            "goals": {},
            "tasks": {},
            "next_wave_proposal": [],
            "stale_review": [],
            "updated_state": {"schema": STATE_SCHEMA, "goals": {}, "tasks": {}},
        }
    except json.JSONDecodeError as exc:
        return {
            "schema": EVAL_SCHEMA,
            "ok": False,
            "errors": [f"cannot parse queue JSON {path}: {exc}"],
            "warnings": [],
            "criteria": [],
            "summary": {},
            "goals": {},
            "tasks": {},
            "next_wave_proposal": [],
            "stale_review": [],
            "updated_state": {"schema": STATE_SCHEMA, "goals": {}, "tasks": {}},
        }
    report = evaluate_queue(queue, root=root_path, state=state, now_epoch=now_epoch, max_next=max_next)
    try:
        report["queue_path"] = str(path.resolve().relative_to(root_path.resolve()))
    except ValueError:
        report["queue_path"] = str(path)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Passive deterministic Round-8 queue evaluator requiring complete proof "
            "certificates.  Requires an external scheduler/wake source; no daemon."
        )
    )
    parser.add_argument("--queue", default=str(ROOT / "mission_queue_round8.json"))
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--state", default=None, help="existing caller state JSON (optional)")
    parser.add_argument(
        "--write-state",
        default=None,
        help="persist updated_state JSON here; caller/scheduler responsibility",
    )
    parser.add_argument(
        "--now-epoch",
        type=int,
        default=None,
        help="caller-supplied epoch seconds for time-based staleness; omitted means no clock",
    )
    parser.add_argument("--max-next", type=int, default=5)
    parser.add_argument("--output", default=None)
    args = parser.parse_args(argv)

    path = Path(args.queue)
    state = None
    if args.state and Path(args.state).is_file():
        state = load_json(Path(args.state))
    if not path.is_file():
        evaluation = {
            "schema": EVAL_SCHEMA,
            "ok": False,
            "errors": [f"missing queue {path}"],
            "warnings": [],
            "criteria": [],
            "summary": {},
            "goals": {},
            "tasks": {},
            "next_wave_proposal": [],
            "stale_review": [],
            "updated_state": {"schema": STATE_SCHEMA, "goals": {}, "tasks": {}},
        }
    else:
        try:
            queue = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            evaluation = {
                "schema": EVAL_SCHEMA,
                "ok": False,
                "errors": [f"cannot parse queue JSON {path}: {exc}"],
                "warnings": [],
                "criteria": [],
                "summary": {},
                "goals": {},
                "tasks": {},
                "next_wave_proposal": [],
                "stale_review": [],
                "updated_state": {"schema": STATE_SCHEMA, "goals": {}, "tasks": {}},
            }
        else:
            evaluation = evaluate_queue(
                queue,
                root=Path(args.root),
                state=state,
                now_epoch=args.now_epoch,
                max_next=args.max_next,
            )
            try:
                evaluation["queue_path"] = str(
                    path.resolve().relative_to(Path(args.root).resolve())
                )
            except ValueError:
                evaluation["queue_path"] = str(path)
    text = dump_json(evaluation)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    if args.write_state:
        Path(args.write_state).write_text(dump_json(evaluation["updated_state"]), encoding="utf-8")
    print(text, end="")
    return 0 if evaluation.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
