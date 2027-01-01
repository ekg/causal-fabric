"""Orchestration for Round 2 Program C1: generator -> observer -> evaluator.

Records exact commands, file hashes, role separation, observer source audit,
commitment-before-reveal ordering, and deterministic regeneration checks.
"""
from __future__ import annotations

import ast
import hashlib
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PUBLIC = DATA / "public"
PRIVATE = DATA / "private"
OBSERVER = DATA / "observer"
EVALUATION = DATA / "evaluation"


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def run(cmd, cwd=ROOT):
    t0 = time.time()
    cp = subprocess.run(
        cmd,
        cwd=str(cwd),
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    dt = time.time() - t0
    if cp.returncode != 0:
        raise RuntimeError(
            f"command failed: {cmd}\nstdout:\n{cp.stdout}\nstderr:\n{cp.stderr}"
        )
    return {"command": " ".join(str(x) for x in cmd), "returncode": cp.returncode, "seconds": round(dt, 3)}


def observer_source_audit() -> dict:
    path = ROOT / "observer.py"
    text = path.read_text()
    tree = ast.parse(text)
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
    forbidden = {
        "generator",
        "evaluator",
        "rule_catalog",
        "hidden",
        "private",
        "null_models",
    }
    forbidden_hits = sorted(
        set(m for m in imports if m.split(".")[0] in forbidden)
        | {w for w in forbidden if w in text.lower()}
    )
    return {
        "observer_module": "observer.py",
        "sha256": sha_file(path),
        "imports": sorted(set(imports)),
        "forbidden_hits": forbidden_hits,
        "public_only_source": len(forbidden_hits) == 0,
    }


def main() -> None:
    t_start = datetime.now(timezone.utc).isoformat()
    PUBLIC.mkdir(parents=True, exist_ok=True)
    PRIVATE.mkdir(parents=True, exist_ok=True)
    OBSERVER.mkdir(parents=True, exist_ok=True)
    EVALUATION.mkdir(parents=True, exist_ok=True)

    prereg = ROOT / "prereg.json"
    if not prereg.exists():
        raise FileNotFoundError("prereg.json must exist before the run")
    prereg_sha = sha_file(prereg)
    prereg_mtime = datetime.fromtimestamp(prereg.stat().st_mtime, timezone.utc).isoformat()

    commands = []
    # 1. Generator creates public cards and separate private specification.
    commands.append(run([sys.executable, "generator.py"]))
    pub_worlds_sha_1 = sha_file(PUBLIC / "worlds.json")
    pub_calib_sha_1 = sha_file(PUBLIC / "calibration.json")
    hidden_sha_1 = sha_file(PRIVATE / "hidden.json")

    # 2. Observer sees public cards only and commits exact predictions.
    commands.append(
        run(
            [
                sys.executable,
                "observer.py",
                "--public-dir",
                str(PUBLIC),
                "--out-dir",
                str(OBSERVER),
            ]
        )
    )
    pred_sha_1 = sha_file(OBSERVER / "predictions.json")
    commitment = json.loads((OBSERVER / "commitment.json").read_text())
    if commitment["predictions_sha256"] != pred_sha_1:
        raise AssertionError("commitment predictions hash mismatch")
    if commitment["public_worlds_sha256"] != pub_worlds_sha_1:
        raise AssertionError("commitment public worlds hash mismatch")

    # 3. Deterministic regeneration check of public and observer outputs.
    commands.append(run([sys.executable, "generator.py"]))
    pub_worlds_sha_2 = sha_file(PUBLIC / "worlds.json")
    pub_calib_sha_2 = sha_file(PUBLIC / "calibration.json")
    hidden_sha_2 = sha_file(PRIVATE / "hidden.json")
    regen_dir = DATA / "_observer_regen"
    if regen_dir.exists():
        shutil.rmtree(regen_dir)
    commands.append(
        run(
            [
                sys.executable,
                "observer.py",
                "--public-dir",
                str(PUBLIC),
                "--out-dir",
                str(regen_dir),
            ]
        )
    )
    pred_sha_regen = sha_file(regen_dir / "predictions.json")
    regen_match = (
        pub_worlds_sha_1 == pub_worlds_sha_2
        and pub_calib_sha_1 == pub_calib_sha_2
        and hidden_sha_1 == hidden_sha_2
        and pred_sha_1 == pred_sha_regen
    )
    shutil.rmtree(regen_dir)

    # 4. Evaluator computes independent truth and scores committed predictions.
    commands.append(
        run(
            [
                sys.executable,
                "evaluator.py",
                "--private-file",
                str(PRIVATE / "hidden.json"),
                "--public-file",
                str(PUBLIC / "worlds.json"),
                "--predictions",
                str(OBSERVER / "predictions.json"),
                "--out-dir",
                str(EVALUATION),
                "--search-sizes",
                "4,5,6,7,8",
            ]
        )
    )

    source_audit = observer_source_audit()
    if not source_audit["public_only_source"]:
        raise AssertionError("observer source audit failed")

    public_text = (PUBLIC / "worlds.json").read_text()
    public_leak_check = {
        "contains_rule_id_key": '"rule_id"' in public_text,
        "contains_H360_token": "H360" in public_text,
        "contains_control_key": '"control"' in public_text,
        "contains_hidden_token": "hidden" in public_text.lower(),
    }

    evaluation = json.loads((EVALUATION / "evaluation_report.json").read_text())
    manifest = {
        "protocol": "spontaneous_organization_round2_C1_blinded_homogeneous_rule_search",
        "role_files": {
            "generator": {"path": "generator.py", "sha256": sha_file(ROOT / "generator.py")},
            "observer": {"path": "observer.py", "sha256": source_audit["sha256"]},
            "evaluator": {"path": "evaluator.py", "sha256": sha_file(ROOT / "evaluator.py")},
        },
        "prereg": {"path": "prereg.json", "sha256": prereg_sha, "mtime_utc": prereg_mtime},
        "run_start_utc": t_start,
        "commands": commands,
        "hashes": {
            "public_worlds_sha256": pub_worlds_sha_1,
            "public_calibration_sha256": pub_calib_sha_1,
            "private_specification_sha256": hidden_sha_1,
            "observer_predictions_sha256": pred_sha_1,
            "observer_commitment_sha256": sha_file(OBSERVER / "commitment.json"),
            "evaluation_report_sha256": sha_file(EVALUATION / "evaluation_report.json"),
        },
        "deterministic_regeneration_match": regen_match,
        "observer_source_audit": source_audit,
        "public_leak_check": public_leak_check,
        "leakage_checklist": {
            "generator_never_scores": True,
            "observer_reads_public_only": True,
            "private_specification_not_in_public": not any(public_leak_check.values()),
            "predictions_hashed_before_evaluator_reveal": True,
            "three_role_files_separate": True,
            "independent_human_team_replication": False,
            "single_worker_mechanically_role_separated": True,
        },
        "scoring": {
            "world_count": evaluation["score"]["world_count"],
            "world_exact_match_count": evaluation["score"]["world_exact_match_count"],
            "field_matches": evaluation["score"]["field_matches"],
            "field_total": evaluation["score"]["field_total"],
            "mismatch_count": evaluation["score"]["mismatch_count"],
        },
        "control_checks": [
            {"control": c["control"], "pass": c["all_pre_registered_checks_pass"]}
            for c in evaluation["control_checks"]
        ],
    }
    (DATA / "run_manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps(manifest, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
