"""Deterministic evaluator for the Round-7 ``mission_queue.json`` goal protocol.

Usage::

    python3 -m experiments.round7_goal_bench.evaluate_queue
    python3 -m experiments.round7_goal_bench.evaluate_queue --queue path --root path

The evaluator never runs subprocesses, timers or random generators.  It checks
the machine-readable structure of the queue (required fields, allowed status
labels, unique ids, dependency existence/acyclicity, priority order, stop
rules and two-round stall policy) and evaluates declared acceptance criteria
against declared files, TSV claim ledgers and JSON result fields.

Criteria kinds
--------------
``file_exists``        ``path`` must be an existing regular file.
``text_contains``      ``path`` must exist and contain literal ``needle``.
``claim_status``       ``ledger`` TSV row ``claim_id`` exists with non-empty
                       claim/status/evidence fields and a status in
                       ``allowed_statuses`` (which must be a subset of the
                       protocol status labels).
``json_value_equals``  JSON file ``path`` has value at dot-separated
                       ``json_path`` equal (JSON-typed) to ``expected``.

Criteria are always *structurally* validated.  A criterion that evaluates
false is an error when its task/goal is ``done``, when it is inside the
top-level ``queue_checks`` list, or when the criterion sets
``"enforce_now": true``.  Otherwise it is reported as ``pending`` so an
orchestrator can see planned evidence for in-flight goals without failing the
queue.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]

SCHEMA_VERSION = "round7-mission-queue-v1"
STATUS_LABELS = [
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
]
GOAL_STATUSES = ["active", "queued", "blocked", "done"]
TASK_STATUSES = ["queued", "active", "done", "redirected"]
CRITERION_KINDS = ["file_exists", "text_contains", "claim_status", "json_value_equals"]
CLAIM_COLUMNS = [
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
]
REQUIRED_PROTOCOL_KEYS = [
    "status_labels",
    "goal_statuses",
    "task_statuses",
    "stop_after_rounds_without_progress",
    "report_fields",
    "evaluator",
]
REQUIRED_GOAL_KEYS = [
    "id",
    "title",
    "priority",
    "status",
    "status_label",
    "objective",
    "model_assumptions",
    "dependencies",
    "success_certificate",
    "baselines",
    "acceptance_criteria",
    "stop_rules",
    "next_experiment",
    "last_progress_round",
    "tasks",
]
REQUIRED_TASK_KEYS = [
    "id",
    "title",
    "owner_lane",
    "status",
    "deliverable",
    "evidence",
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


def _safe_rel_path(path: Any, root: Path) -> tuple[Path | None, str | None]:
    """Resolve a declared relative path strictly inside ``root``."""
    if not _nonempty_str(path):
        return None, "path must be a non-empty string"
    candidate = Path(path)
    if candidate.is_absolute():
        return None, f"path must be relative: {path}"
    if any(part == ".." for part in candidate.parts):
        return None, f"path must not contain '..': {path}"
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        return None, f"path escapes repository root: {path}"
    return resolved, None


def _json_equal(a: Any, b: Any) -> bool:
    """JSON-typed equality: bool and int are distinct types."""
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
                idx = int(segment)
            except ValueError:
                return False, None
            if idx < 0 or idx >= len(cur):
                return False, None
            cur = cur[idx]
        else:
            return False, None
    return True, cur


def _validate_criterion(criterion: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(criterion, dict):
        return ["criterion must be an object"]
    for key in ("id", "description", "kind"):
        if not _nonempty_str(criterion.get(key)):
            errors.append(f"criterion missing non-empty {key}")
    kind = criterion.get("kind")
    if kind not in CRITERION_KINDS:
        errors.append(f"criterion kind {kind!r} not in {CRITERION_KINDS}")
        return errors
    if "enforce_now" in criterion and not isinstance(criterion["enforce_now"], bool):
        errors.append("criterion enforce_now must be bool")
    if kind in ("file_exists", "text_contains", "json_value_equals", "claim_status"):
        if not _nonempty_str(criterion.get("path") if kind != "claim_status" else criterion.get("ledger")):
            key = "ledger" if kind == "claim_status" else "path"
            errors.append(f"{kind} criterion missing non-empty {key}")
    if kind == "text_contains" and not _nonempty_str(criterion.get("needle")):
        errors.append("text_contains criterion missing non-empty needle")
    if kind == "claim_status":
        if not _nonempty_str(criterion.get("claim_id")):
            errors.append("claim_status criterion missing claim_id")
        allowed = criterion.get("allowed_statuses")
        if not isinstance(allowed, list) or not allowed:
            errors.append("claim_status criterion needs non-empty allowed_statuses")
        else:
            for status in allowed:
                if status not in STATUS_LABELS:
                    errors.append(f"unknown allowed status {status!r}")
    if kind == "json_value_equals":
        if not _nonempty_str(criterion.get("json_path")):
            errors.append("json_value_equals criterion missing json_path")
        if "expected" not in criterion:
            errors.append("json_value_equals criterion missing expected")
    return errors


def _read_claims(path: Path) -> tuple[list[dict] | None, str | None]:
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            if reader.fieldnames is None:
                return None, "claim ledger is empty"
            missing = [col for col in CLAIM_COLUMNS if col not in reader.fieldnames]
            if missing:
                return None, f"claim ledger missing columns {missing}"
            return list(reader), None
    except OSError as exc:
        return None, f"cannot read claim ledger: {exc}"


def _evaluate_criterion(
    criterion: dict,
    root: Path,
) -> tuple[bool, str, dict]:
    kind = criterion["kind"]
    if kind == "file_exists":
        path, err = _safe_rel_path(criterion["path"], root)
        if err:
            return False, err, {}
        if path is None or not path.is_file():
            return False, f"missing file {criterion['path']}", {}
        return True, f"file exists: {criterion['path']}", {}
    if kind == "text_contains":
        path, err = _safe_rel_path(criterion["path"], root)
        if err:
            return False, err, {}
        if path is None or not path.is_file():
            return False, f"missing file {criterion['path']}", {}
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as exc:
            return False, f"cannot read {criterion['path']}: {exc}", {}
        needle = criterion["needle"]
        if needle not in text:
            return False, f"{criterion['path']} does not contain {needle!r}", {}
        return True, f"{criterion['path']} contains {needle!r}", {}
    if kind == "claim_status":
        path, err = _safe_rel_path(criterion["ledger"], root)
        if err:
            return False, err, {}
        if path is None or not path.is_file():
            return False, f"missing claim ledger {criterion['ledger']}", {}
        rows, read_err = _read_claims(path)
        if read_err:
            return False, read_err, {}
        matches = [row for row in rows if row.get("id") == criterion["claim_id"]]
        if not matches:
            return False, f"claim {criterion['claim_id']} not found in {criterion['ledger']}", {}
        row = matches[0]
        for field in ("claim", "status", "evidence"):
            if not _nonempty_str(row.get(field)):
                return False, f"claim {criterion['claim_id']} has empty {field}", {}
        status = row["status"].strip()
        if status not in criterion["allowed_statuses"]:
            return (
                False,
                f"claim {criterion['claim_id']} status {status!r} not in {criterion['allowed_statuses']}",
                {},
            )
        return (
            True,
            f"claim {criterion['claim_id']} status {status!r} allowed",
            {"claim_status": status},
        )
    if kind == "json_value_equals":
        path, err = _safe_rel_path(criterion["path"], root)
        if err:
            return False, err, {}
        if path is None or not path.is_file():
            return False, f"missing JSON file {criterion['path']}", {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return False, f"cannot parse JSON {criterion['path']}: {exc}", {}
        found, actual = _resolve_json_path(data, criterion["json_path"])
        if not found:
            return False, f"JSON path {criterion['json_path']} not found in {criterion['path']}", {}
        expected = criterion["expected"]
        if not _json_equal(actual, expected):
            return (
                False,
                f"{criterion['path']}:{criterion['json_path']} = {actual!r} != {expected!r}",
                {},
            )
        return (
            True,
            f"{criterion['path']}:{criterion['json_path']} == {expected!r}",
            {"value": actual},
        )
    return False, f"unsupported criterion kind {kind!r}", {}


def evaluate_queue(queue: dict, repo_root: Path | str = REPO_ROOT) -> dict:
    """Deterministically validate and evaluate a mission-queue object."""
    root = Path(repo_root).resolve()
    errors: list[str] = []
    warnings: list[str] = []
    criterion_results: list[dict] = []

    if not isinstance(queue, dict):
        return {
            "ok": False,
            "errors": ["queue root must be a JSON object"],
            "warnings": [],
            "criteria": [],
            "summary": {},
        }

    if queue.get("schema_version") != SCHEMA_VERSION:
        errors.append(
            f"schema_version must be {SCHEMA_VERSION!r}, got {queue.get('schema_version')!r}"
        )
    current_round = queue.get("current_round")
    if not isinstance(current_round, int) or isinstance(current_round, bool) or current_round < 1:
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
    stop_after = protocol.get("stop_after_rounds_without_progress")
    if not isinstance(stop_after, int) or isinstance(stop_after, bool) or stop_after < 1:
        errors.append("protocol.stop_after_rounds_without_progress must be a positive integer")
        stop_after = 2
    evaluator_meta = protocol.get("evaluator")
    if not isinstance(evaluator_meta, dict) or not _nonempty_str(evaluator_meta.get("command")):
        errors.append("protocol.evaluator must declare a non-empty command")

    # Always-enforced queue checks.
    queue_checks = queue.get("queue_checks")
    if not isinstance(queue_checks, list) or not queue_checks:
        errors.append("queue_checks must be a non-empty list of criteria")
        queue_checks = []
    seen_criterion_ids: set[str] = set()

    def check_criterion(criterion: Any, scope: str, enforced: bool) -> None:
        structural = _validate_criterion(criterion)
        if not isinstance(criterion, dict):
            errors.extend(f"{scope}: {msg}" for msg in structural)
            return
        cid = criterion.get("id")
        if isinstance(cid, str) and cid:
            if cid in seen_criterion_ids:
                errors.append(f"{scope}: duplicate criterion id {cid!r}")
            seen_criterion_ids.add(cid)
        if structural:
            errors.extend(f"{scope}: {msg}" for msg in structural)
            return
        passed, detail, extra = _evaluate_criterion(criterion, root)
        recorded = {
            "scope": scope,
            "id": criterion["id"],
            "kind": criterion["kind"],
            "description": criterion["description"],
            "status": "passed" if passed else ("failed" if enforced else "pending"),
            "detail": detail,
        }
        recorded.update(extra)
        criterion_results.append(recorded)
        if not passed and enforced:
            errors.append(f"{scope}: criterion {criterion['id']} failed: {detail}")

    for criterion in queue_checks:
        check_criterion(criterion, "queue", True)

    priorities = queue.get("priorities")
    if not isinstance(priorities, list) or not priorities or not all(_nonempty_str(x) for x in priorities):
        errors.append("priorities must be a non-empty list of goal ids")
        priorities = []
    if len(set(priorities)) != len(priorities):
        errors.append("priorities contains duplicate goal ids")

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
    normalized_tasks: dict[str, str] = {}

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
        all_nodes[gid] = {"kind": "goal", "owner": None}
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
        if not isinstance(deps, list) or not all(_nonempty_str(d) for d in deps):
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
        goal_criteria = goal.get("acceptance_criteria")
        if not isinstance(goal_criteria, list) or not goal_criteria:
            errors.append(f"{scope}: acceptance_criteria must be a non-empty list")
            goal_criteria = []
        goal_enforced = status == "done"
        for criterion in goal_criteria:
            enforced = goal_enforced or (
                isinstance(criterion, dict) and criterion.get("enforce_now") is True
            )
            check_criterion(criterion, scope, enforced)

        tasks = goal.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            errors.append(f"{scope}: tasks must be a non-empty list")
            tasks = []
        done_task_count = 0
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
            normalized_tasks[tid] = gid
            for key in ("title", "owner_lane", "deliverable"):
                if not _nonempty_str(task.get(key)):
                    errors.append(f"{tscope}: {key} must be a non-empty string")
            tstatus = task.get("status")
            if tstatus not in TASK_STATUSES:
                errors.append(f"{tscope}: status {tstatus!r} not in {TASK_STATUSES}")
            if tstatus == "done":
                done_task_count += 1
            evidence = task.get("evidence")
            if not isinstance(evidence, list) or not all(_nonempty_str(p) for p in evidence):
                errors.append(f"{tscope}: evidence must be a list of relative paths")
                evidence = []
            if tstatus == "done" and not evidence:
                errors.append(f"{tscope}: done task must list non-empty evidence")
            for example_path in evidence:
                _, path_err = _safe_rel_path(example_path, root)
                if path_err:
                    errors.append(f"{tscope}: evidence {example_path!r}: {path_err}")
                elif tstatus == "done":
                    resolved = root / example_path
                    if not resolved.is_file():
                        errors.append(f"{tscope}: evidence file missing: {example_path}")
            tdeps = task.get("depends_on", [])
            if not isinstance(tdeps, list) or not all(_nonempty_str(d) for d in tdeps):
                errors.append(f"{tscope}: depends_on must be a list of ids")
                tdeps = []
            task_dependencies[tid] = list(tdeps)
            task_criteria = task.get("acceptance_criteria")
            if not isinstance(task_criteria, list) or not task_criteria:
                errors.append(f"{tscope}: acceptance_criteria must be a non-empty list")
                task_criteria = []
            task_enforced = tstatus == "done"
            for criterion in task_criteria:
                enforced = task_enforced or (
                    isinstance(criterion, dict) and criterion.get("enforce_now") is True
                )
                check_criterion(criterion, tscope, enforced)
        if status == "done" and done_task_count != len(tasks):
            errors.append(f"{scope}: done goal has {len(tasks) - done_task_count} non-done tasks")

    # Goal id ordering / priority consistency.
    if len(goal_ids) != len(set(goal_ids)):
        pass  # duplicate already reported
    if priorities:
        if set(priorities) != set(goal_ids):
            errors.append("priorities must list each goal id exactly once")
        if priorities != sorted(
            [gid for gid in goal_ids if gid in goal_priority],
            key=lambda gid: goal_priority.get(gid, 0),
        ):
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
                cycle = " -> ".join(trail + [dep])
                errors.append(f"dependency cycle detected: {cycle}")
                return False
            if color[dep] == 0 and not visit(dep, trail + [dep]):
                return False
        color[node] = 2
        return True

    for node in sorted(node_ids):
        if color[node] == 0:
            if not visit(node, [node]):
                break

    # Goal dependency priority order: dependencies must be strictly higher priority.
    for gid, deps in goal_dependencies.items():
        for dep in deps:
            if dep in goal_priority:
                if goal_priority[dep] >= goal_priority[gid]:
                    errors.append(
                        f"goal:{gid}: dependency {dep} has priority {goal_priority[dep]} "
                        f">= {goal_priority[gid]}"
                    )

    summary_counts = {
        "passed": sum(1 for r in criterion_results if r["status"] == "passed"),
        "failed": sum(1 for r in criterion_results if r["status"] == "failed"),
        "pending": sum(1 for r in criterion_results if r["status"] == "pending"),
        "total": len(criterion_results),
    }
    goal_status_counts = {status: 0 for status in GOAL_STATUSES}
    for goal in goals:
        if isinstance(goal, dict) and goal.get("status") in goal_status_counts:
            goal_status_counts[goal["status"]] += 1
    return {
        "schema_version": queue.get("schema_version"),
        "current_round": current_round,
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "summary": {
            "goals": len(goal_ids),
            "tasks": len(task_ids),
            "criteria": summary_counts,
            "queue_checks": len(queue_checks),
            "goal_statuses": goal_status_counts,
        },
        "criteria": criterion_results,
    }


def evaluate_queue_file(
    queue_path: Path | str = REPO_ROOT / "mission_queue.json",
    repo_root: Path | str = REPO_ROOT,
) -> dict:
    path = Path(queue_path)
    root = Path(repo_root)
    try:
        queue = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        return {
            "ok": False,
            "errors": [f"cannot read queue {path}: {exc}"],
            "warnings": [],
            "criteria": [],
            "summary": {},
        }
    except json.JSONDecodeError as exc:
        return {
            "ok": False,
            "errors": [f"cannot parse queue JSON {path}: {exc}"],
            "warnings": [],
            "criteria": [],
            "summary": {},
        }
    report = evaluate_queue(queue, root)
    try:
        report["queue_path"] = str(path.resolve().relative_to(root.resolve()))
    except ValueError:
        report["queue_path"] = str(path)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", default=str(REPO_ROOT / "mission_queue.json"))
    parser.add_argument("--root", default=str(REPO_ROOT))
    parser.add_argument("--json", action="store_true", help="print full JSON report")
    args = parser.parse_args(argv)
    report = evaluate_queue_file(args.queue, args.root)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(
            "queue validation: "
            f"{'OK' if report['ok'] else 'FAILED'} "
            f"goals={report.get('summary', {}).get('goals', 0)} "
            f"tasks={report.get('summary', {}).get('tasks', 0)} "
            f"criteria={report.get('summary', {}).get('criteria', {})}"
        )
        for err in report.get("errors", []):
            print(f"ERROR: {err}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
