"""Run Stage-2 studies and write exact data artifacts."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import policy_classes  # noqa: E402
import fabric_scaling  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    data_dir = HERE / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    pol = policy_classes.build_study()
    fab = fabric_scaling.build_study()
    raw = {
        "schema": "necessary_fabric_stage2_v1",
        "policy_classes": pol,
        "fabric_scaling": fab,
    }
    raw_path = data_dir / "raw.json"
    raw_path.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    ring_by_n = {str(r["n"]): r for r in fab["ring_scaling"]}
    star_by_n = {str(r["n"]): r for r in fab["star_scaling"]}
    iface_by_n = {str(r["n"]): r for r in fab["interface_ladder"]}
    summary = {
        "stage": "necessary_fabric_stage2",
        "policy_class_summary": pol["policy_class_summary"],
        "policy_lean_theorems": ["state_feedback_policy_retains_distinction", "observer_policy_retains_distinction"],
        "ring_n8": ring_by_n["8"],
        "ring_n64": ring_by_n["64"],
        "star_n8": star_by_n["8"],
        "interface_ladder_n8": iface_by_n["8"],
        "closed_form": fab["closed_form"],
        "asymptotic_scope": fab["asymptotic_scope"],
        "scope": "Stage-2 finite exact policy-class and parametric fabric scaling; no physical/quantum/gravity claim.",
    }
    results = {
        "schema": "necessary_fabric_stage2_results_v1",
        "summary": summary,
        "data_files": {"raw.json": sha256_file(raw_path)},
    }
    (data_dir / "results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
