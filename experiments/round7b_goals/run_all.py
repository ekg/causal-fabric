"""Build committed lane-10 artifacts deterministically.

Writes:
* ``mission_queue_round7b.json`` (repo root) -- the generated mission queue;
* ``experiments/round7b_goals/results.json`` -- extraction/prioritisation summary.

No timestamps, randomness or network inputs are included, so running this
module twice on the same corpus produces byte-identical files.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .evaluator import evaluate_queue
from .extract import REPORT_PATHS, ROOT, extract_all
from .queue import DEFAULT_MAX_GOALS, build_candidates, build_queue, sha256_file

QUEUE_PATH = "mission_queue_round7b.json"
RESULTS_PATH = "experiments/round7b_goals/results.json"


def _goal_summary(goal: dict) -> dict:
    return {
        "id": goal["id"],
        "priority": goal["priority"],
        "priority_score": goal["priority_score"],
        "category": goal["category"],
        "subtype": goal["subtype"],
        "aligned_goal": goal["aligned_goal"],
        "depends_on": list(goal["depends_on"]),
        "evidence_paths": list(goal["evidence_paths"]),
        "acceptance_files": list(goal["acceptance"]["files"]),
        "acceptance_tests": list(goal["acceptance"]["tests"]),
        "acceptance_claims": list(goal["acceptance"]["claims"]),
        "stop_redirect": goal["stop_redirect"],
    }


def build_results(root: Path = ROOT, max_goals: int = DEFAULT_MAX_GOALS) -> dict:
    extraction = extract_all(root)
    candidates = build_candidates(extraction, root)
    queue = build_queue(root=root, max_goals=max_goals, extraction=extraction)

    findings = []
    for finding in extraction.findings:
        findings.append(
            {
                "id": finding.id,
                "kind": finding.kind,
                "subtype": finding.subtype,
                "title": finding.title,
                "claim_id": finding.claim_id,
                "status": finding.status,
                "round": finding.round,
                "source_path": finding.source_path,
                "source_locator": finding.source_locator,
                "signals": list(finding.signals),
                "evidence_paths": list(finding.evidence_paths),
                "references": list(finding.references),
                "extra": dict(finding.extra),
            }
        )
    candidate_summary = [
        {
            "id": c["id"],
            "source_finding_id": c["source_finding_id"],
            "category": c["category"],
            "subtype": c["subtype"],
            "score": c["score"],
            "aligned_goal": c["aligned_goal"],
            "priority_factors": c["priority_factors"],
        }
        for c in candidates
    ]
    source_hashes = {
        path: sha256_file(root / path)
        for path in ["claims.tsv", "GOALS.md", *[r for r in REPORT_PATHS if (root / r).exists()]]
    }
    return {
        "schema": "round7b_goals_results_v1",
        "generated_by": "experiments/round7b_goals/run_all.py",
        "source_files": list(extraction.source_files),
        "source_sha256": source_hashes,
        "extraction": {
            "claims_total": len(extraction.claims),
            "goals_total": len(extraction.goals),
            "findings_total": len(extraction.findings),
            "counts": extraction.counts,
            "goals": [
                {
                    "id": goal.id,
                    "title": goal.title,
                    "line": goal.line,
                    "objective": goal.objective_text,
                    "success_certificate": goal.success_certificate,
                    "stop_redirect": goal.stop_redirect,
                }
                for goal in extraction.goals
            ],
            "findings": findings,
        },
        "candidate_pool": candidate_summary,
        "queue": {
            "path": QUEUE_PATH,
            "schema": queue["schema"],
            "max_goals": queue["max_goals"],
            "candidate_pool_size": queue["candidate_pool_size"],
            "selected_goal_count": queue["selected_goal_count"],
            "omitted_candidate_ids": queue["omitted_candidate_ids"],
            "goals": [_goal_summary(goal) for goal in queue["goals"]],
            "external_requirements": queue["external_requirements"],
        },
        "evaluator_contract": {
            "checks": [
                "acceptance.files: path exists relative to repo root",
                "acceptance.tests: test file exists and defines test_ functions (or path::test_name exists)",
                "acceptance.claims: claim source TSV exists, selector matches a row, and status is allowed",
            ],
            "progress_signature": "sha256 of canonical observations (paths, existence, content hashes, matched claim status/fingerprint)",
            "staleness_rules": [
                "accepted goals are never stale",
                "unchanged_evaluations >= stale_after_evaluations -> stale",
                "caller-supplied now_epoch - last_changed_epoch >= stale_after_seconds -> stale",
                "first evaluation is not stale; no clock is read inside evaluator",
            ],
            "passive": True,
            "no_daemon": True,
        },
    }


def dump_json(obj: dict) -> str:
    return json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=True) + "\n"


def write_all(
    root: Path = ROOT,
    queue_path: Path | None = None,
    results_path: Path | None = None,
    max_goals: int = DEFAULT_MAX_GOALS,
) -> tuple[dict, dict]:
    root_path = Path(root)
    queue = build_queue(root=root_path, max_goals=max_goals)
    results = build_results(root=root_path, max_goals=max_goals)
    qpath = queue_path or (root_path / QUEUE_PATH)
    rpath = results_path or (root_path / RESULTS_PATH)
    qpath.parent.mkdir(parents=True, exist_ok=True)
    rpath.parent.mkdir(parents=True, exist_ok=True)
    qpath.write_text(dump_json(queue), encoding="utf-8")
    rpath.write_text(dump_json(results), encoding="utf-8")
    return queue, results


def check(root: Path = ROOT, max_goals: int = DEFAULT_MAX_GOALS) -> bool:
    root_path = Path(root)
    queue = build_queue(root=root_path, max_goals=max_goals)
    results = build_results(root=root_path, max_goals=max_goals)
    qpath = root_path / QUEUE_PATH
    rpath = root_path / RESULTS_PATH
    ok = True
    if not qpath.is_file():
        print(f"missing {QUEUE_PATH}")
        ok = False
    elif qpath.read_text(encoding="utf-8") != dump_json(queue):
        print(f"{QUEUE_PATH} differs from generator output")
        ok = False
    if not rpath.is_file():
        print(f"missing {RESULTS_PATH}")
        ok = False
    elif rpath.read_text(encoding="utf-8") != dump_json(results):
        print(f"{RESULTS_PATH} differs from generator output")
        ok = False
    if ok:
        print(f"ok: {QUEUE_PATH} and {RESULTS_PATH} match generator output")
    return ok


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or check lane-10 queue artifacts.")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--max-goals", type=int, default=DEFAULT_MAX_GOALS)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--evaluate-baseline", action="store_true",
                        help="also print a passive baseline evaluation of the committed queue")
    args = parser.parse_args(argv)
    root = Path(args.root)
    if args.check:
        return 0 if check(root=root, max_goals=args.max_goals) else 1
    queue, results = write_all(root=root, max_goals=args.max_goals)
    print(f"wrote {root / QUEUE_PATH} ({len(queue['goals'])} goals) and {root / RESULTS_PATH}")
    if args.evaluate_baseline:
        evaluation = evaluate_queue(queue, root=root)
        print(dump_json({"summary": evaluation["summary"], "next_wave_proposal": evaluation["next_wave_proposal"]}), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
