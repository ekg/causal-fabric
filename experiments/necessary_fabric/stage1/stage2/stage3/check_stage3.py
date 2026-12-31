#!/usr/bin/env python3
"""Cwd-independent contract checker for Necessary Fabric Stage 3."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Sequence

def _find_root() -> Path:
    here = Path(__file__).resolve()
    for p in here.parents:
        if (p / ".git").exists():
            return p
    raise RuntimeError("repo root not found")

ROOT = _find_root()
STAGE1 = ROOT / "experiments" / "necessary_fabric" / "stage1"
STAGE2 = STAGE1 / "stage2"
STAGE3 = STAGE2 / "stage3"
NOTES2 = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2"
NOTES3 = NOTES2 / "stage3"
DATA = STAGE3 / "data"
VIZ = NOTES3 / "visualizations"
LEAN_FILE = STAGE3 / "NecessaryFabricStage3.lean"
BASELINE = "146a5b7c"

REQUIRED_DOCS = (
    "notes/necessary_fabric/stage1/stage2/stage3/orientation.md",
    "notes/necessary_fabric/stage1/stage2/stage3/report.md",
    "notes/necessary_fabric/stage1/stage2/stage3/STATUS.md",
    "notes/necessary_fabric/stage1/stage2/stage3/ASSUMPTIONS.md",
    "notes/necessary_fabric/stage1/stage2/stage3/dispositions.md",
    "notes/necessary_fabric/stage1/stage2/stage3/evidence_record.md",
    "notes/necessary_fabric/stage1/stage2/stage3/claims.tsv",
    "notes/necessary_fabric/stage1/stage2/stage3/theorem_map.tsv",
    "notes/necessary_fabric/stage1/stage2/stage3/discoveries.md",
)
REQUIRED_CODE = (
    "experiments/necessary_fabric/stage1/stage2/stage3/adaptive_policy_synthesis.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/stochastic_local.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/infinite_boundary.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/fabric_families.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/NecessaryFabricStage3.lean",
    "experiments/necessary_fabric/stage1/stage2/stage3/run_all.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/verifier.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/visualize.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/check_stage3.py",
    "experiments/necessary_fabric/stage1/stage2/stage3/test_stage3_contract.py",
)
REQUIRED_DATA = (
    "experiments/necessary_fabric/stage1/stage2/stage3/data/raw.json",
    "experiments/necessary_fabric/stage1/stage2/stage3/data/results.json",
)
FIGURES = ("adaptive_policy.svg", "stochastic_probabilities.svg", "infinite_fabric_boundary.svg")
LEAN_THEOREMS = ("history_policy_collapsed_prefix_cannot_restore_distinguishable",)
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

def _err(errors: List[str], msg: str) -> None: errors.append(msg)
def _sha(path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()
def _run(cmd: Sequence[str], cwd: Path | None = None):
    return subprocess.run(list(cmd), cwd=str(cwd) if cwd else None, capture_output=True, text=True)
def _git(args: Sequence[str]): return _run(["git", *args], cwd=ROOT)

def check_required(errors: List[str]) -> None:
    for rel in REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA:
        if not (ROOT / rel).exists(): _err(errors, f"missing_required:{rel}")
    for fig in FIGURES:
        if not (VIZ / fig).exists(): _err(errors, f"missing_visualization:{fig}")
    if not (VIZ / "metadata.json").exists(): _err(errors, "missing_metadata")
    if not (DATA / "raw.json").exists(): return
    raw = json.loads((DATA / "raw.json").read_text())
    if raw.get("schema") != "necessary_fabric_stage3_v1": _err(errors, "raw_schema_mismatch")
    claims = list(csv.DictReader((NOTES3 / "claims.tsv").open(), delimiter="\t"))
    if not claims: _err(errors, "claims_empty")
    theom = list(csv.DictReader((NOTES3 / "theorem_map.tsv").open(), delimiter="\t"))
    names = {r.get("name", "") for r in theom}
    for n in LEAN_THEOREMS:
        if n not in names: _err(errors, f"theorem_map_missing:{n}")

def check_manifest(errors: List[str]) -> None:
    mp = STAGE3 / "manifest.json"
    if not mp.exists(): _err(errors, "manifest_missing"); return
    try: man = json.loads(mp.read_text())
    except Exception as exc: _err(errors, f"manifest_parse_error:{exc}"); return
    maps = {k: v for k, v in man.items() if (k.endswith("_hashes") or k.endswith("_sha256")) and isinstance(v, dict)}
    all_hashed = {rel for m in maps.values() for rel in m}
    for key, mapping in maps.items():
        for rel, exp in mapping.items():
            p = ROOT / rel
            if not p.exists(): _err(errors, f"manifest_missing:{key}:{rel}")
            elif _sha(p) != str(exp).lower(): _err(errors, f"manifest_hash_mismatch:{key}:{rel}")
    req = list(REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA)
    req += [f"notes/necessary_fabric/stage1/stage2/stage3/visualizations/{f}" for f in FIGURES]
    req += ["notes/necessary_fabric/stage1/stage2/stage3/visualizations/metadata.json"]
    missing = [r for r in req if r not in all_hashed]
    if missing: _err(errors, f"manifest_coverage_missing:{missing[:12]}")
    claims_sha = _sha(NOTES3 / "claims.tsv")
    if man.get("claim_sha256") and str(man["claim_sha256"]).lower() != claims_sha:
        _err(errors, "manifest_claim_sha256_mismatch")
    if "notes/necessary_fabric/stage1/stage2/stage3/claims.tsv" not in all_hashed:
        _err(errors, "manifest_claims_not_covered")
    if "claim_count" in man:
        claims = list(csv.DictReader((NOTES3 / "claims.tsv").open(), delimiter="\t"))
        if man["claim_count"] != len(claims): _err(errors, "manifest_claim_count_mismatch")

def check_preservation(errors: List[str]) -> None:
    # Prior geometry and root claims unchanged.
    proc = _git(["diff", "--name-only", BASELINE, "--", "experiments/necessary_causal_geometry", "notes/necessary_causal_geometry", "NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md", "manuscript_necessary_causal_geometry.md", "claims.tsv"])
    if proc.returncode == 0 and proc.stdout.strip(): _err(errors, "prior_changed:" + proc.stdout.strip().splitlines()[0])
    # Stage-1 and Stage-2 trees: allow only nested stage3 and Stage-1 manifest living-doc hash refresh.
    proc = _git(["diff", "--name-only", BASELINE, "--", "experiments/necessary_fabric/stage1", "notes/necessary_fabric/stage1"])
    allowed = (
        "experiments/necessary_fabric/stage1/stage2/stage3/",
        "notes/necessary_fabric/stage1/stage2/stage3/",
    )
    allowed_exact = {"experiments/necessary_fabric/stage1/manifest.json"}
    if proc.returncode == 0:
        for line in proc.stdout.strip().splitlines():
            if line.startswith(allowed) or line in allowed_exact: continue
            _err(errors, f"stage1_or_stage2_frozen_changed:{line}")
    else: _err(errors, "git_diff_failed")
    # Stage-1 manifest diff only living-doc file_hashes.
    old = _git(["show", f"{BASELINE}:experiments/necessary_fabric/stage1/manifest.json"])
    if old.returncode == 0:
        oldman = json.loads(old.stdout); newman = json.loads((STAGE1 / "manifest.json").read_text())
        oldh = oldman.get("file_hashes", {}); newh = newman.get("file_hashes", {})
        if set(oldh) != set(newh): _err(errors, "stage1_manifest_keys_changed")
        changed = [k for k in oldh if newh.get(k) != oldh[k]]
        if not set(changed).issubset({"NECESSARY_FABRIC_PROGRAM.md", "manuscript_necessary_fabric.md"}):
            _err(errors, f"stage1_manifest_nonliving_changed:{sorted(set(changed)-{'NECESSARY_FABRIC_PROGRAM.md','manuscript_necessary_fabric.md'})}")
        for k in ("stage", "baseline", "claim_count", "claim_sha256", "data_files", "visualization_hashes"):
            if oldman.get(k) != newman.get(k): _err(errors, f"stage1_manifest_{k}_changed")
    else: _err(errors, "stage1_manifest_baseline_unreadable")
    # Stage-2 manifest unchanged.
    p2 = _git(["diff", "--name-only", BASELINE, "--", "experiments/necessary_fabric/stage1/stage2/manifest.json"])
    if p2.returncode == 0 and p2.stdout.strip(): _err(errors, "stage2_manifest_changed")

def check_verifier(errors: List[str], details: Dict[str, Any]) -> None:
    proc = _run([sys.executable, str(STAGE3 / "verifier.py")], cwd=ROOT)
    if proc.returncode != 0: _err(errors, f"verifier_failed:{proc.stdout[:300]}"); return
    try: rep = json.loads(proc.stdout)
    except Exception as exc: _err(errors, f"verifier_json:{exc}"); return
    details["verifier"] = rep
    if rep.get("status") != "PASS" or rep.get("errors") or rep.get("tamper_failures"): _err(errors, "verifier_not_pass")
    if rep.get("tamper_probes", 0) < 25 or len(rep.get("tamper_categories", [])) < 6: _err(errors, "verifier_tamper_floor")

def check_lean(errors: List[str], details: Dict[str, Any]) -> None:
    lean_cwd = ROOT / "proofs" / "lean_mathlib"
    src = LEAN_FILE.read_text(); cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S); cleaned = re.sub(r"--[^\n]*", "", cleaned)
    for token in ("sorry", "admit", "native_decide", "unsafe", "axiom"):
        if re.search(r"\b" + token + r"\b", cleaned): _err(errors, f"lean_forbidden_token:{token}")
    proc = _run(["lake", "env", "lean", str(LEAN_FILE.resolve())], cwd=lean_cwd)
    out = proc.stdout + proc.stderr
    if proc.returncode != 0 or "error:" in out: _err(errors, f"lean_compile_failed:{out[:300]}"); return
    tmp = Path(tempfile.mkstemp(suffix=".lean", prefix="nf3_ax_")[1])
    try:
        tmp.write_text(src + "".join(f"\n#print axioms NecessaryFabric.Stage3.{n}\n" for n in LEAN_THEOREMS))
        p2 = _run(["lake", "env", "lean", str(tmp)], cwd=lean_cwd); out2 = p2.stdout + p2.stderr
        details["lean"] = {"compile_rc": proc.returncode, "axioms_rc": p2.returncode, "axioms_output": out2.strip().splitlines()[-3:]}
        if p2.returncode != 0 or "error:" in out2: _err(errors, "lean_axioms_probe_failed")
        found = {}
        for line in out2.splitlines():
            m = re.match(r"'([^']+)' does not depend on any axioms", line.strip())
            if m: found[m.group(1)] = set()
            m = re.match(r"'([^']+)' depends on axioms: \[(.*)\]", line.strip())
            if m: found[m.group(1)] = {x.strip() for x in m.group(2).split(",") if x.strip()}
        for n in LEAN_THEOREMS:
            match = [k for k in found if k.endswith(n)]
            if not match: _err(errors, f"lean_axioms_missing:{n}")
            elif found[match[0]] - ALLOWED_AXIOMS: _err(errors, f"lean_bad_axioms:{n}")
    finally: tmp.unlink(missing_ok=True)

def check_pytest_visuals_checkers(errors: List[str], details: Dict[str, Any]) -> None:
    proc = _run([sys.executable, "-m", "pytest", "-q", str(STAGE3 / "test_stage3_contract.py")], cwd=ROOT)
    details["pytest"] = {"rc": proc.returncode, "tail": proc.stdout.strip().splitlines()[-3:]}
    if proc.returncode != 0: _err(errors, "pytest_failed:" + proc.stdout[-200:])
    pv = _run([sys.executable, str(STAGE3 / "visualize.py"), "--check", "--json"], cwd=ROOT)
    if pv.returncode != 0: _err(errors, "visualize_check_failed")
    else:
        try: details["visualizations"] = json.loads(pv.stdout)
        except Exception: _err(errors, "visualize_json_error")
    for label, c in (("stage2", STAGE2 / "check_stage2.py"), ("stage1", STAGE1 / "check_stage1.py")):
        if not c.exists(): _err(errors, f"{label}_checker_missing"); continue
        p = _run([sys.executable, str(c), "--json"], cwd=ROOT)
        try:
            r = json.loads(p.stdout)
            details[f"{label}_checker"] = {"rc": p.returncode, "overall": r.get("overall"), "errors": r.get("errors")}
            if p.returncode != 0 or r.get("overall") != "PASS": _err(errors, f"{label}_checker_failed")
        except Exception as exc: _err(errors, f"{label}_checker_json:{exc}")

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--json", action="store_true"); ap.parse_args()
    errors: List[str] = []; details: Dict[str, Any] = {}
    check_required(errors); check_manifest(errors); check_preservation(errors)
    check_verifier(errors, details); check_lean(errors, details); check_pytest_visuals_checkers(errors, details)
    report = {
        "overall": "PASS" if not errors else "FAIL",
        "errors": errors,
        "details": details,
        "checks": ["required_docs_code_data_claims", "manifest_hashes_coverage", "stage1_stage2_frozen_preservation_and_stage1_living_hash_only", "independent_verifier_pass_tamper_floor", "lean_compile_axioms", "pytest_visualizations", "stage1_stage2_checkers_pass"],
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["overall"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
