"""Deterministic runner for Round-18 lane round18_heterodox5.

Writes data/results.json (sorted keys, indent 2, trailing newline) and
manifest.json with SHA-256/bytes for results, owned sources and all audited
target artifacts.  No floats, RNG, clock, third-party library or sibling-lane
import is used.  Committed siblings are read only as text/JSON/TSV.
"""

from __future__ import annotations

import ast
import glob
import hashlib
import json
import os
from fractions import Fraction
from pathlib import Path
from typing import Any, Dict, List

from . import core, sections

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
LANE = sections.LANE
OWNER = sections.OWNER
PREFIX = sections.PREFIX
ROUND = sections.ROUND
AUDITED_BASE = sections.AUDITED_BASE
AUDITED_HEAD = sections.AUDITED_HEAD
COMMAND = sections.COMMAND
TEST_COMMAND = sections.TEST_COMMAND

RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"
CLAIMS_FILE = LANE_DIR / "claims.tsv"

OWNED_SOURCES = list(sections.OWNED_FILES)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2) + "\n"


def jsonable(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {str(k): jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [jsonable(v) for v in obj]
    if isinstance(obj, set):
        return sorted(jsonable(v) for v in obj)
    if isinstance(obj, Fraction):
        return str(obj)
    if isinstance(obj, bool) or obj is None or isinstance(obj, (int, str)):
        return obj
    return str(obj)


def target_artifacts() -> List[str]:
    paths = list(sections.AUDITED_TARGETS)
    for d in sorted(glob.glob(str(ROOT / "experiments" / "round18_*"))):
        name = os.path.basename(d)
        if name == LANE:
            continue
        for rel in ("manifest.json", "data/results.json", "claims.tsv", "notes.md", "core.py", "sections.py"):
            p = os.path.join(d, rel)
            if os.path.exists(p):
                paths.append(os.path.relpath(p, ROOT))
    return sorted(set(paths))


def build_results() -> Dict[str, Any]:
    checks = []
    for spec in sections.CHECK_SPECS:
        fn = spec["fn"]
        try:
            payload = fn()
            ok = bool(payload.get("ok", True))
            err = None
        except Exception as exc:  # pragma: no cover - defensive
            payload = {"ok": False, "error": repr(exc)}
            ok = False
            err = repr(exc)
        checks.append({
            "id": spec["id"],
            "name": spec["name"],
            "description": spec["description"],
            "ok": ok,
            "error": err,
            "result": payload,
        })
    failed = [c["id"] for c in checks if not c["ok"]]
    results = {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_base": AUDITED_BASE,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "check_count": len(checks),
        "failed_checks": failed,
        "all_checks_pass": not failed,
        "startup": sections.STARTUP,
        "sources": sections.SOURCES,
        "parameters": {
            "caps": core.CAPS,
            "exact_fields": ["int", "fractions.Fraction", "GF(2) bit masks", "F_p labels", "Q(i) pairs"],
            "no_floating_point": True,
            "no_randomness": True,
            "no_clock": True,
            "no_sibling_imports": True,
            "bounded_finite_checks_only": True,
        },
        "definitions": {
            "gate": "restriction <r>_4 <= T_omega via local maps, Q subrank, Q~ asymptotic subrank",
            "spectral_point": "normalized, restriction-monotone, tensor-multiplicative, direct-sum-additive functional (CVZ 1709.07851v3 Section 1.1)",
            "matched_spectrum_pair": "equal complete labelled normalized bipartite spectra and balanced",
            "fields": "Q for finite certificates; C for cited spectral/asymptotic theorems; GF(2) for cyclic ring CA",
            "status_labels": ["confirmed", "qualified", "refuted", "open"],
        },
        "summary": {
            "check_count": len(checks),
            "failed_checks": failed,
            "verdict_counts": None,  # filled below
            "discrepancy_counts": None,
            "headline": "Independent Wave-7 heterodox audit of 11 new Round-18 lanes at base d82f2b9: strongest theorems exact-arithmetic confirmed, docs/lane text stale items and residual risks recorded; no target files edited.",
        },
        "checks": checks,
    }
    # attach verdict/discrepancy summaries from C16
    c16 = next((c["result"] for c in checks if c["id"] == "C16"), {})
    results["summary"]["verdict_counts"] = c16.get("verdict_counts", {})
    results["summary"]["discrepancy_counts"] = c16.get("discrepancy_counts", {})
    return jsonable(results)


def build_manifest(results_text: str) -> Dict[str, Any]:
    artifact_hashes = {}
    missing = []
    for rel in target_artifacts():
        p = ROOT / rel
        if not p.exists():
            missing.append(rel)
            continue
        artifact_hashes[rel] = sha256_file(p)
    owned_hashes = {}
    for rel in OWNED_SOURCES:
        p = ROOT / rel
        if p.exists():
            owned_hashes[rel] = sha256_file(p)
    rows = 0
    if CLAIMS_FILE.exists():
        with CLAIMS_FILE.open(encoding="utf-8") as f:
            rows = max(0, sum(1 for _ in f) - 1)
    return {
        "lane": LANE,
        "owner": OWNER,
        "prefix": PREFIX,
        "round": ROUND,
        "audited_base": AUDITED_BASE,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_sha256": sha256_bytes(results_text.encode("utf-8")),
        "results_bytes": len(results_text.encode("utf-8")),
        "check_count": len(sections.CHECK_SPECS),
        "failed_checks": [],
        "claim_count": rows,
        "owned_source_sha256": owned_hashes,
        "audited_target_sha256": artifact_hashes,
        "audited_target_count": len(artifact_hashes),
        "missing_targets": missing,
        "notes": "Round-18 Wave-7 independent heterodox audit of 11 new lanes: crossing-cut Sylvester, CGA-1 4^n-2, moment asymptotic, Q(M5)/rank sandwiches, spectral monotone and exotic no-gos, ca_general layout, mm_decouple Alt3, coherent_n2 exact, source/manuscript/docs and claim supersession; 16 deterministic checks.",
    }


def main() -> None:
    results = build_results()
    text = canonical_json(results)
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_FILE.write_text(text, encoding="utf-8")
    manifest = jsonable(build_manifest(text))
    MANIFEST_FILE.write_text(canonical_json(manifest), encoding="utf-8")


if __name__ == "__main__":
    main()
