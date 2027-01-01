"""Reveal step: unseal hidden query/null truth ONLY after observer commitments.

Verifies for every horizon:
  * observer predictions.json exists and its SHA256 matches commitment.json;
  * the public input hashes match the generator public files;
  * commitment records hidden_reads=false.
Then copies hidden truth to data/revealed/ and writes reveal_log.json.
Does not score; evaluate.py must verify reveal hashes.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import sys
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
HIDDEN = DATA / "hidden"
PUBLIC = DATA / "public"
PRED = DATA / "predictions"
REVEALED = DATA / "revealed"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    REVEALED.mkdir(parents=True, exist_ok=True)
    horizons = [1, 2, 3]
    checks = []
    for L in horizons:
        pub_dir = PUBLIC / f"L{L}"
        pred_dir = PRED / f"L{L}"
        commit_path = pred_dir / "commitment.json"
        pred_path = pred_dir / "predictions.json"
        if not commit_path.exists() or not pred_path.exists():
            raise SystemExit(f"missing observer commitment for horizon L{L}; refusing reveal")
        commit = json.loads(commit_path.read_text())
        if bool(commit.get("hidden_reads", True)):
            raise SystemExit(f"commitment L{L} reports hidden_reads!=false; refusing reveal")
        actual_pred_hash = sha256_file(pred_path)
        if actual_pred_hash != commit["predictions_sha256"]:
            raise SystemExit(f"predictions hash mismatch L{L}; refusing reveal")
        for entry in commit["public_files_read"]:
            p = pub_dir / entry["path"]
            if not p.exists() or sha256_file(p) != entry["sha256"]:
                raise SystemExit(f"public input hash mismatch L{L} {entry['path']}; refusing reveal")
        checks.append({
            "horizon": L,
            "commitment_sha256": sha256_file(commit_path),
            "predictions_sha256": actual_pred_hash,
            "public_files_matched": True,
        })
    # Copy sealed truth to revealed directory
    for name in ("queries_truth.json", "nulls_truth.json", "train_metadata.json"):
        src = HIDDEN / name
        dst = REVEALED / name
        shutil.copyfile(src, dst)
    public_manifest = json.loads((DATA / "public_manifest.json").read_text())
    hidden_manifest = json.loads((DATA / "hidden_manifest.json").read_text())
    log = {
        "role": "reveal_log",
        "revealed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "horizon_commitment_checks": checks,
        "public_manifest_sha256": sha256_file(DATA / "public_manifest.json"),
        "hidden_manifest_sha256": sha256_file(DATA / "hidden_manifest.json"),
        "hidden_file_hashes": {f["path"]: f["sha256"] for f in hidden_manifest["files"]},
        "revealed_file_hashes": {
            f"revealed/{name}": sha256_file(REVEALED / name)
            for name in ("queries_truth.json", "nulls_truth.json", "train_metadata.json")
        },
        "public_file_count": len(public_manifest["files"]),
        "note": "Reveal performed after all three horizon observer commitments; evaluate.py verifies these hashes.",
    }
    (DATA / "reveal_log.json").write_text(json.dumps(log, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "reveal_utc": log["revealed_utc"],
        "commitments_verified": len(checks),
        "revealed_hashes": log["revealed_file_hashes"],
        "note": "Hidden truth is now in data/revealed; run evaluate.py for scoring.",
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
