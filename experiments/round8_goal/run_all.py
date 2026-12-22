"""Build, check and evaluate the committed Round-8 mission queue.

``--check`` verifies ``mission_queue_round8.json`` is byte-identical to the
deterministic generator output.  ``--evaluate`` prints a passive evaluation of
the current repository (pending/blocked/stale/satisfied statuses) and never
writes or runs tests.  No clock, randomness or network input is used.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .evaluator import evaluate_queue_file
from .queue import QUEUE_PATH, ROOT, build_queue, dump_json


def write_queue(root: Path | str = ROOT) -> dict:
    root_path = Path(root)
    queue = build_queue(root_path)
    path = root_path / QUEUE_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump_json(queue), encoding="utf-8")
    return queue


def check(root: Path | str = ROOT) -> bool:
    root_path = Path(root)
    path = root_path / QUEUE_PATH
    queue = build_queue(root_path)
    if not path.is_file():
        print(f"missing {QUEUE_PATH}")
        return False
    if path.read_text(encoding="utf-8") != dump_json(queue):
        print(f"{QUEUE_PATH} differs from generator output")
        return False
    print(f"ok: {QUEUE_PATH} matches generator output")
    return True


def status_summary(evaluation: dict) -> dict:
    summary = evaluation.get("summary", {})
    goal_statuses = {
        gid: record.get("derived_status")
        for gid, record in sorted((evaluation.get("goals") or {}).items())
    }
    pending_gates = sorted(
        {
            criterion.get("gate")
            for criterion in evaluation.get("criteria", [])
            if criterion.get("status") == "pending" and criterion.get("gate")
        }
    )
    passed_gates = sorted(
        {
            criterion.get("gate")
            for criterion in evaluation.get("criteria", [])
            if criterion.get("status") == "passed" and criterion.get("gate")
        }
    )
    return {
        "ok": evaluation.get("ok"),
        "summary": summary,
        "goal_statuses": goal_statuses,
        "pending_gates": pending_gates,
        "passed_gates": passed_gates,
        "stale_review": evaluation.get("stale_review", []),
        "next_wave_proposal_ids": [
            item.get("id") for item in evaluation.get("next_wave_proposal", [])
        ],
        "error_count": len(evaluation.get("errors", [])),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build or check Round-8 queue artifacts.")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--evaluate", action="store_true")
    parser.add_argument("--status", action="store_true", help="print concise status summary")
    args = parser.parse_args(argv)
    root = Path(args.root)
    if args.check:
        return 0 if check(root) else 1
    if args.evaluate or args.status:
        evaluation = evaluate_queue_file(root / QUEUE_PATH, root=root)
        if args.status:
            print(json.dumps(status_summary(evaluation), indent=2, sort_keys=True) + "\n", end="")
        else:
            print(dump_json(evaluation), end="")
        return 0 if evaluation.get("ok") else 1
    queue = write_queue(root)
    print(
        f"wrote {root / QUEUE_PATH} ({len(queue['goals'])} goal, "
        f"{len(queue['goals'][0]['tasks'])} tasks)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
