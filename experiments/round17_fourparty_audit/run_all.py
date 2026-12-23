"""Deterministic runner for Round-17 audit lane ``fourparty_audit``.

Reads target lane files as data only (JSON/TSV/manifest text), never imports
sibling code, builds exact results, writes data/results.json and manifest.json.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_fourparty_audit"
OWNER = "round17-fourparty-audit"
ROUND = 17
PREFIX = "R17FOURAUD-"
COMMAND = "python3 -m experiments.round17_fourparty_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_fourparty_audit.py"

TARGET_REL = "experiments/round17_fourparty"
TARGET_FILES = [
    "__init__.py",
    "core.py",
    "run_all.py",
    "notes.md",
    "claims.tsv",
    "manifest.json",
    "data/results.json",
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def load_target_snapshot() -> dict:
    """Parse target lane as data only (no imports)."""
    base = ROOT / TARGET_REL
    files = []
    for name in TARGET_FILES:
        p = base / name
        if p.exists():
            data = p.read_bytes()
            files.append({"path": f"{TARGET_REL}/{name}", "sha256": sha256_bytes(data), "bytes": len(data)})
    results = json.loads((base / "data" / "results.json").read_text())
    claim_rows = []
    lines = (base / "claims.tsv").read_text().splitlines()
    header = lines[0].split("\t")
    for line in lines[1:]:
        vals = line.split("\t")
        if len(vals) != len(header):
            raise ValueError(f"bad target claims row: {line[:80]}")
        claim_rows.append(dict(zip(header, vals)))
    manifest = json.loads((base / "manifest.json").read_text())
    return {
        "snapshot": {
            "target_lane": "round17_fourparty",
            "parsed_as_data_only": True,
            "no_sibling_imports": True,
            "files": files,
            "manifest_results_sha256": manifest.get("results_sha256"),
            "manifest_results_bytes": manifest.get("results_bytes"),
        },
        "results": results,
        "claims": claim_rows,
    }


def build_results() -> dict:
    snapshot = load_target_snapshot()
    body = core.build_all(snapshot)
    return {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        **body,
    }


def write_results_and_manifest(results: dict) -> dict:
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (data_dir / "results.json").write_bytes(blob)
    results_sha = sha256_bytes(blob)
    source_sha = {}
    for name in ["__init__.py", "core.py", "run_all.py", "notes.md", "claims.tsv"]:
        p = LANE_DIR / name
        if p.exists():
            source_sha[f"{REL_DIR.as_posix()}/{name}"] = sha256_file(p)
    test_path = ROOT / "tests" / "test_round17_fourparty_audit.py"
    if test_path.exists():
        source_sha["tests/test_round17_fourparty_audit.py"] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(blob),
        "source_sha256": source_sha,
        "parameters": results["parameters"],
        "notes": (
            "Fresh independent non-importing adversarial audit of round17_fourparty (follow-up "
            "refresh): all 14 ordered cut spectra replicated; balanced/connected/concise; "
            "R(T2)=8; R(T1) in [9,14] via row-space polynomial certificate and explicit "
            "Strassen*Bell 14-term upper; concise restriction incomparability; GL/LU "
            "inequivalence; subsystem-split caveat; T1 exact graph tensor, T2 non-graph but "
            "both in T_lq; laminar quantum functionals blind. General all-n>=4 family T1_m/T2_m "
            "independently reconstructed for m=1,2,3 over all cuts with symbolic all-m proof: "
            "R(T2_m)=4*2^m, R(T1_m)>=4*2^m+1 via generalized row-space no-rank-one "
            "obstruction, upper 7*2^m via Strassen7*Bell^(2^m), interval [4*2^m+1,7*2^m] "
            "open beyond; all-m T_lq membership and flat-cut laminar blindness. Current "
            "repaired target snapshot crosschecked: D1-D4 resolved, target claims 01-07 "
            "replicated, zero refutations, D5 scope wording qualification only; novelty "
            "low/incremental controlled lift; claims 01-10 recorded."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
    return manifest


def main():
    results = build_results()
    manifest = write_results_and_manifest(results)
    print(
        json.dumps(
            {
                "lane": manifest["lane"],
                "results_bytes": manifest["results_bytes"],
                "results_sha256": manifest["results_sha256"],
                "source_files": len(manifest["source_sha256"]),
                "checks": results["summary"]["check_count"],
                "failures": results["summary"]["check_failures"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
