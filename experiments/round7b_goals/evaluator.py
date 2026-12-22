"""Deterministic acceptance and staleness evaluator for mission queues.

The evaluator is a passive, pure function over:

* a queue JSON object (``mission_queue_round7b.json``);
* the repository root (files, test definitions, TSV claim ledgers);
* an optional opaque state object persisted by an external scheduler;
* an optional caller-supplied ``now_epoch`` (never read from the clock here).

It checks declared acceptance artifacts exist (files, test functions, claim
rows/statuses), computes a content-derived progress signature, and reports
whether progress is stale under declared evaluation-count and time thresholds.
It does not run tests, prove certificates, edit ledgers, wake itself, or
launch agents; see the queue's ``external_requirements`` block and notes.md.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .queue import (
    DEFAULT_STALE_AFTER_EVALUATIONS,
    DEFAULT_STALE_AFTER_SECONDS,
    ROOT,
)

STATE_SCHEMA = "round7b_goal_state_v1"
EVALUATION_SCHEMA = "round7b_evaluation_v1"


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_claim_rows(path: Path) -> tuple[list[dict[str, str]] | None, str | None]:
    if not path.is_file():
        return None, "missing_claim_source"
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            fields = tuple(reader.fieldnames or ())
            required = {"id", "claim", "status", "evidence"}
            if not required.issubset(fields):
                return None, "invalid_claim_source_header"
            rows = []
            for row in reader:
                rows.append({key: (value or "").strip() for key, value in row.items() if key is not None})
            return rows, None
    except (OSError, csv.Error, UnicodeDecodeError):
        return None, "unreadable_claim_source"


def _row_fingerprint(row: dict[str, str]) -> str:
    keys = ("id", "claim", "status", "evidence", "source", "assumptions", "strongest_objection")
    return _sha256_text(_canonical_json({key: row.get(key, "") for key in keys}))


def _check_file(root: Path, spec: str) -> tuple[dict, bool]:
    resolved = root / spec
    exists = resolved.exists()
    observation = {
        "kind": "file",
        "spec": spec,
        "path": spec,
        "exists": exists,
        "sha256": _sha256_file(resolved) if resolved.is_file() else None,
    }
    return observation, exists


def _check_test(root: Path, spec: str) -> tuple[dict, bool]:
    if "::" in spec:
        path_spec, test_name = spec.split("::", 1)
    else:
        path_spec, test_name = spec, None
    resolved = root / path_spec
    exists = resolved.is_file()
    text = ""
    if exists:
        try:
            text = resolved.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            text = ""
    if not exists:
        ok = False
        reason = "missing_test_file"
    elif test_name:
        pattern = re.compile(r"^[ \t]*def\s+" + re.escape(test_name) + r"\s*\(", re.MULTILINE)
        ok = bool(pattern.search(text))
        reason = None if ok else f"missing_test_function:{test_name}"
    else:
        ok = bool(re.search(r"^[ \t]*def\s+test_[A-Za-z0-9_]*\s*\(", text, re.MULTILINE))
        reason = None if ok else "missing_test_function"
    observation = {
        "kind": "test",
        "spec": spec,
        "path": path_spec,
        "test_name": test_name,
        "exists": exists,
        "test_present": ok,
        "file_sha256": _sha256_file(resolved) if exists else None,
        "reason": reason,
    }
    return observation, ok


def _claim_spec_label(spec: dict) -> str:
    source = spec.get("source", "claims.tsv")
    if "claim_id" in spec:
        selector = f"claim_id={spec['claim_id']}"
    elif "evidence_contains" in spec:
        selector = f"evidence_contains={spec['evidence_contains']}"
    else:
        selector = "any_claim"
    return f"{source}:{selector}"


def _check_claim(
    root: Path,
    spec: dict,
    cache: dict[Path, tuple[list[dict[str, str]] | None, str | None]],
) -> tuple[dict, bool]:
    source = spec.get("source", "claims.tsv")
    resolved = root / source
    if resolved not in cache:
        cache[resolved] = _load_claim_rows(resolved)
    rows, load_error = cache[resolved]
    observation = {
        "kind": "claim",
        "spec": dict(spec),
        "label": _claim_spec_label(spec),
        "source": source,
        "source_exists": resolved.is_file(),
        "matched": [],
        "reason": None,
    }
    if load_error or rows is None:
        observation["reason"] = load_error or "missing_claim_source"
        return observation, False

    allowed_raw = spec.get("status_in")
    allowed = set(allowed_raw) if allowed_raw else None
    if "claim_id" in spec:
        selector_kind = "claim_id"
        selector = str(spec["claim_id"])
        selected = [row for row in rows if row.get("id", "") == selector]
    elif "evidence_contains" in spec:
        selector_kind = "evidence_contains"
        selector = str(spec["evidence_contains"])
        selected = [row for row in rows if selector in row.get("evidence", "")]
    else:
        selector_kind = "any_claim"
        selector = ""
        selected = list(rows)
    matched = [
        {
            "id": row.get("id", ""),
            "status": row.get("status", ""),
            "fingerprint": _row_fingerprint(row),
        }
        for row in selected
    ]
    matched.sort(key=lambda item: (item["id"], item["status"], item["fingerprint"]))
    observation["selector_kind"] = selector_kind
    observation["selector"] = selector
    observation["matched"] = matched

    if not selected:
        observation["reason"] = f"{selector_kind}_not_found"
        return observation, False
    satisfying = [row for row in selected if allowed is None or row.get("status", "") in allowed]
    if not satisfying:
        seen = sorted({row.get("status", "") for row in selected})
        observation["reason"] = "status_not_allowed:" + ",".join(seen)
        return observation, False
    return observation, True


def _progress_signature(observations: dict) -> str:
    # File/test/claim observations contain only deterministic fields: paths,
    # existence booleans, content hashes, matched rows and reasons.  No clock
    # or state is included.
    return _sha256_text(_canonical_json(observations))


def evaluate_goal(
    root: Path | str,
    goal: dict,
    state_entry: dict | None = None,
    now_epoch: int | None = None,
) -> dict:
    """Evaluate one goal's acceptance artifacts and staleness."""
    root_path = Path(root)
    acceptance = goal.get("acceptance") or {}
    file_specs = list(acceptance.get("files") or [])
    test_specs = list(acceptance.get("tests") or [])
    claim_specs = list(acceptance.get("claims") or [])

    file_obs = []
    missing_files = []
    for spec in file_specs:
        obs, ok = _check_file(root_path, str(spec))
        file_obs.append(obs)
        if not ok:
            missing_files.append(str(spec))

    test_obs = []
    missing_tests = []
    for spec in test_specs:
        obs, ok = _check_test(root_path, str(spec))
        test_obs.append(obs)
        if not ok:
            missing_tests.append(str(spec))

    claim_cache: dict[Path, tuple[list[dict[str, str]] | None, str | None]] = {}
    claim_obs = []
    missing_claims = []
    for spec in claim_specs:
        obs, ok = _check_claim(root_path, dict(spec), claim_cache)
        claim_obs.append(obs)
        if not ok:
            missing_claims.append(
                {"label": obs["label"], "reason": obs["reason"], "source": obs["source"]}
            )

    observations = {"files": file_obs, "tests": test_obs, "claims": claim_obs}
    signature = _progress_signature(observations)
    acceptance_met = not missing_files and not missing_tests and not missing_claims
    present = (
        sum(1 for obs in file_obs if obs["exists"])
        + sum(1 for obs in test_obs if obs["test_present"])
        + sum(1 for obs in claim_obs if obs.get("reason") is None)
    )
    total = len(file_obs) + len(test_obs) + len(claim_obs)

    thresholds_eval = int(goal.get("stale_after_evaluations", DEFAULT_STALE_AFTER_EVALUATIONS))
    thresholds_sec = int(goal.get("stale_after_seconds", DEFAULT_STALE_AFTER_SECONDS))

    prev = state_entry or {}
    prev_signature = prev.get("progress_signature")
    if prev_signature == signature:
        unchanged_evaluations = int(prev.get("unchanged_evaluations", 0)) + 1
        last_changed_epoch = prev.get("last_changed_epoch")
        if last_changed_epoch is None and now_epoch is not None:
            # Establish a time baseline the first time a caller supplies a clock.
            last_changed_epoch = now_epoch
    else:
        unchanged_evaluations = 0
        if now_epoch is not None:
            last_changed_epoch = now_epoch
        else:
            last_changed_epoch = prev.get("last_changed_epoch")
    last_evaluated_epoch = now_epoch if now_epoch is not None else prev.get("last_evaluated_epoch")

    if acceptance_met:
        stale = False
        stale_reason = "acceptance_met"
    elif unchanged_evaluations >= thresholds_eval:
        stale = True
        stale_reason = f"no_progress_for_{unchanged_evaluations}_evaluations"
    elif (
        now_epoch is not None
        and last_changed_epoch is not None
        and now_epoch - int(last_changed_epoch) >= thresholds_sec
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

    if acceptance_met:
        progress = "accepted"
    elif present > 0:
        progress = "in_progress"
    else:
        progress = "not_started"

    result = {
        "goal_id": goal.get("id"),
        "priority": goal.get("priority"),
        "title": goal.get("title"),
        "category": goal.get("category"),
        "acceptance_met": acceptance_met,
        "missing_files": missing_files,
        "missing_tests": missing_tests,
        "missing_claims": missing_claims,
        "present_artifact_count": present,
        "total_artifact_count": total,
        "progress": progress,
        "progress_signature": signature,
        "unchanged_evaluations": unchanged_evaluations,
        "last_changed_epoch": last_changed_epoch,
        "last_evaluated_epoch": last_evaluated_epoch,
        "stale": stale,
        "stale_reason": stale_reason,
        "stale_after_evaluations": thresholds_eval,
        "stale_after_seconds": thresholds_sec,
        "observations": observations,
    }
    return result


def propose_next_wave(evaluation: dict, max_n: int = 5) -> list[dict]:
    """Return top-priority ready goals from an evaluation result.

    Ready means acceptance not met, no unmet dependency and not stale.  Stale
    goals are excluded and reported separately for stop/redirect review.
    """
    proposal: list[dict] = []
    goals = evaluation.get("goals", {})
    for goal_id in evaluation.get("goals_in_priority_order", []):
        result = goals.get(goal_id)
        if result is None:
            continue
        if result.get("acceptance_met") or result.get("blocked_by") or result.get("stale"):
            continue
        proposal.append(
            {
                "id": goal_id,
                "priority": result.get("priority"),
                "category": result.get("category"),
                "title": result.get("title"),
                "progress": result.get("progress"),
            }
        )
        if len(proposal) >= max_n:
            break
    return proposal


def evaluate_queue(
    queue: dict,
    root: Path | str = ROOT,
    state: dict | None = None,
    now_epoch: int | None = None,
    max_next: int = 5,
) -> dict:
    """Evaluate a whole queue deterministically.

    ``state`` is the state object returned by a previous call under
    ``updated_state``.  The evaluator never persists it; the caller/scheduler
    must store it between wake-ups.
    """
    root_path = Path(root)
    goals = list(queue.get("goals") or [])
    previous_goals = {}
    if state:
        previous_goals = state.get("goals") or {}

    results: dict[str, dict] = {}
    for goal in goals:
        goal_id = goal.get("id")
        results[goal_id] = evaluate_goal(
            root_path,
            goal,
            state_entry=previous_goals.get(goal_id),
            now_epoch=now_epoch,
        )

    accepted = {goal_id: bool(result["acceptance_met"]) for goal_id, result in results.items()}
    for goal in goals:
        goal_id = goal.get("id")
        result = results[goal_id]
        deps = list(goal.get("depends_on") or [])
        blocked_by = [dep for dep in deps if not accepted.get(dep, False)]
        result["depends_on"] = deps
        result["blocked_by"] = blocked_by
        result["ready"] = not result["acceptance_met"] and not blocked_by and not result["stale"]
        if result["acceptance_met"]:
            result["action"] = "none"
        elif blocked_by:
            result["action"] = "wait_on_dependencies"
        elif result["stale"]:
            result["action"] = "stop_or_redirect_review"
        else:
            result["action"] = "propose"

    order = [goal.get("id") for goal in goals]

    def ids_where(predicate) -> list[str]:
        return [goal_id for goal_id in order if predicate(results[goal_id])]

    summary = {
        "accepted_goal_ids": ids_where(lambda r: r["acceptance_met"]),
        "in_progress_goal_ids": ids_where(lambda r: r["progress"] == "in_progress"),
        "not_started_goal_ids": ids_where(lambda r: r["progress"] == "not_started"),
        "blocked_goal_ids": ids_where(lambda r: bool(r["blocked_by"])),
        "stale_goal_ids": ids_where(lambda r: r["stale"]),
        "ready_goal_ids": ids_where(lambda r: r["ready"]),
    }

    updated_state_goals: dict[str, dict] = {}
    for goal_id in order:
        result = results[goal_id]
        updated_state_goals[goal_id] = {
            "progress_signature": result["progress_signature"],
            "unchanged_evaluations": result["unchanged_evaluations"],
            "last_changed_epoch": result["last_changed_epoch"],
            "last_evaluated_epoch": result["last_evaluated_epoch"],
            "accepted": result["acceptance_met"],
            "progress": result["progress"],
            "stale": result["stale"],
        }

    evaluation = {
        "schema": EVALUATION_SCHEMA,
        "queue_schema": queue.get("schema"),
        "root": str(root_path),
        "now_epoch": now_epoch,
        "summary": summary,
        "goals_in_priority_order": order,
        "goals": results,
        "stale_review": [
            {"id": goal_id, "reason": results[goal_id]["stale_reason"]}
            for goal_id in summary["stale_goal_ids"]
        ],
        "updated_state": {"schema": STATE_SCHEMA, "goals": updated_state_goals},
    }
    evaluation["next_wave_proposal"] = propose_next_wave(evaluation, max_n=max_next)
    return evaluation


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(obj: Any) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Passive deterministic evaluator for mission_queue_round7b.json. "
            "Requires an external scheduler/wake source; no polling or daemon."
        )
    )
    parser.add_argument("--queue", default=str(ROOT / "mission_queue_round7b.json"))
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--state", default=None, help="existing state JSON (optional)")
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

    queue = load_json(Path(args.queue))
    state = load_json(Path(args.state)) if args.state and Path(args.state).is_file() else None
    evaluation = evaluate_queue(
        queue,
        root=Path(args.root),
        state=state,
        now_epoch=args.now_epoch,
        max_next=args.max_next,
    )
    text = dump_json(evaluation)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    if args.write_state:
        Path(args.write_state).write_text(dump_json(evaluation["updated_state"]), encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
