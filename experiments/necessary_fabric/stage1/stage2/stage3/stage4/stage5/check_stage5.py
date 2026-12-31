#!/usr/bin/env python3
"""Cwd-independent contract checker for Necessary Fabric Stage 5."""
from __future__ import annotations
import argparse, csv, hashlib, json, subprocess, sys
from pathlib import Path
from typing import Any, Dict, List, Sequence

def _root():
    for p in Path(__file__).resolve().parents:
        if (p / ".git").exists(): return p
    raise RuntimeError("root")

ROOT = _root()
S1 = ROOT / "experiments" / "necessary_fabric" / "stage1"
S2 = S1 / "stage2"; S3 = S2 / "stage3"; S4 = S3 / "stage4"; S5 = S4 / "stage5"
N3 = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3"
N4 = N3 / "stage4"; N5 = N4 / "stage5"
DATA = S5 / "data"; VIZ = N5 / "visualizations"; BASELINE = "4b8d1a6e"
REQUIRED_DOCS = tuple(f"notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/{f}" for f in (
    "orientation.md","report.md","STATUS.md","ASSUMPTIONS.md","dispositions.md",
    "evidence_record.md","claims.tsv","theorem_map.tsv","discoveries.md"))
REQUIRED_CODE = tuple(f"experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/{f}" for f in (
    "infinite_horizon_pomdp.py","shortcut_response_formula.py","infinite_site_limit.py",
    "run_all.py","verifier.py","visualize.py","check_stage5.py","test_stage5_contract.py"))
REQUIRED_DATA = ("experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/data/raw.json",
                 "experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/data/results.json")
FIGURES = ("pomdp_plateau_limits.svg","shortcut_formula.svg","infinite_site_scope.svg")

def _sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def _run(cmd, cwd=None): return subprocess.run(list(cmd), cwd=str(cwd) if cwd else None, capture_output=True, text=True)
def _git(args): return _run(["git", *args], cwd=ROOT)

def check_required(errors: List[str]) -> None:
    for rel in REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA:
        if not (ROOT / rel).exists(): errors.append(f"missing_required:{rel}")
    for f in FIGURES:
        if not (VIZ / f).exists(): errors.append(f"missing_visualization:{f}")
    if not (VIZ / "metadata.json").exists(): errors.append("missing_metadata")
    if not (DATA / "raw.json").exists(): return
    if json.loads((DATA / "raw.json").read_text()).get("schema") != "necessary_fabric_stage5_v1":
        errors.append("raw_schema_mismatch")
    claims = list(csv.DictReader((N5 / "claims.tsv").open(), delimiter="\t"))
    if not claims: errors.append("claims_empty")
    if (N5 / "theorem_map.tsv").read_text().splitlines()[0] != "name\tfile\tstatement_role\taxioms":
        errors.append("theorem_map_header_mismatch")

def check_manifest(errors: List[str]) -> None:
    mp = S5 / "manifest.json"
    if not mp.exists(): errors.append("manifest_missing"); return
    try: man = json.loads(mp.read_text())
    except Exception as exc: errors.append(f"manifest_parse:{exc}"); return
    maps = {k: v for k, v in man.items() if (k.endswith("_hashes") or k.endswith("_sha256")) and isinstance(v, dict)}
    all_hashed = {rel for m in maps.values() for rel in m}
    for key, mapping in maps.items():
        for rel, exp in mapping.items():
            p = ROOT / rel
            if not p.exists(): errors.append(f"manifest_missing:{key}:{rel}")
            elif _sha(p) != str(exp).lower(): errors.append(f"manifest_hash_mismatch:{key}:{rel}")
    req = list(REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA)
    req += [f"notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/visualizations/{f}" for f in FIGURES]
    req += ["notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/visualizations/metadata.json"]
    missing = [r for r in req if r not in all_hashed]
    if missing: errors.append(f"manifest_coverage_missing:{missing[:12]}")
    if man.get("claim_sha256") and str(man["claim_sha256"]).lower() != _sha(N5 / "claims.tsv"):
        errors.append("manifest_claim_sha256_mismatch")
    if "notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/claims.tsv" not in all_hashed:
        errors.append("manifest_claims_not_covered")
    if "claim_count" in man:
        claims = list(csv.DictReader((N5 / "claims.tsv").open(), delimiter="\t"))
        if man["claim_count"] != len(claims): errors.append("manifest_claim_count_mismatch")

def check_preservation(errors: List[str]) -> None:
    p = _git(["diff", "--name-only", BASELINE, "--", "experiments/necessary_causal_geometry", "notes/necessary_causal_geometry", "NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md", "manuscript_necessary_causal_geometry.md", "claims.tsv"])
    if p.returncode == 0 and p.stdout.strip(): errors.append("prior_changed:" + p.stdout.strip().splitlines()[0])
    p = _git(["diff", "--name-only", BASELINE, "--", "experiments/necessary_fabric/stage1", "notes/necessary_fabric/stage1"])
    allowed = ("experiments/necessary_fabric/stage1/stage2/stage3/stage4/stage5/", "notes/necessary_fabric/stage1/stage2/stage3/stage4/stage5/")
    allowed_exact = {"experiments/necessary_fabric/stage1/manifest.json"}
    if p.returncode == 0:
        for line in p.stdout.strip().splitlines():
            if line.startswith(allowed) or line in allowed_exact: continue
            errors.append(f"stage1_4_frozen_changed:{line}")
    else: errors.append("git_diff_failed")
    old = _git(["show", f"{BASELINE}:experiments/necessary_fabric/stage1/manifest.json"])
    if old.returncode == 0:
        om = json.loads(old.stdout); nm = json.loads((S1 / "manifest.json").read_text())
        oh = om.get("file_hashes", {}); nh = nm.get("file_hashes", {})
        if set(oh) != set(nh): errors.append("stage1_manifest_keys_changed")
        changed = [k for k in oh if nh.get(k) != oh[k]]
        if not set(changed).issubset({"NECESSARY_FABRIC_PROGRAM.md", "manuscript_necessary_fabric.md"}): errors.append("stage1_manifest_nonliving_changed")
        for k in ("stage", "baseline", "claim_count", "claim_sha256", "data_files", "visualization_hashes"):
            if om.get(k) != nm.get(k): errors.append(f"stage1_manifest_{k}_changed")
    else: errors.append("stage1_manifest_baseline_unreadable")
    for label, path in (("stage2_manifest", "experiments/necessary_fabric/stage1/stage2/manifest.json"),
                        ("stage3_manifest", "experiments/necessary_fabric/stage1/stage2/stage3/manifest.json"),
                        ("stage4_manifest", "experiments/necessary_fabric/stage1/stage2/stage3/stage4/manifest.json")):
        q = _git(["diff", "--name-only", BASELINE, "--", path])
        if q.returncode == 0 and q.stdout.strip(): errors.append(f"{label}_changed")

def check_gates(errors: List[str], details: Dict[str, Any]) -> None:
    p = _run([sys.executable, str(S5 / "verifier.py")], cwd=ROOT)
    if p.returncode != 0: errors.append("verifier_failed")
    else:
        try:
            r = json.loads(p.stdout); details["verifier"] = r
            if r.get("status") != "PASS" or r.get("errors") or r.get("tamper_failures"): errors.append("verifier_not_pass")
            if r.get("tamper_probes", 0) < 20 or len(r.get("tamper_categories", [])) < 4: errors.append("verifier_tamper_floor")
        except Exception as exc: errors.append(f"verifier_json:{exc}")
    p = _run([sys.executable, "-m", "pytest", "-q", str(S5 / "test_stage5_contract.py")], cwd=ROOT)
    details["pytest"] = {"rc": p.returncode, "tail": p.stdout.strip().splitlines()[-3:]}
    if p.returncode != 0: errors.append("pytest_failed")
    p = _run([sys.executable, str(S5 / "visualize.py"), "--check", "--json"], cwd=ROOT)
    if p.returncode != 0: errors.append("visualize_check_failed")
    else:
        try: details["visualizations"] = json.loads(p.stdout)
        except Exception: errors.append("visualize_json_error")
    c = S4 / "check_stage4.py"
    if not c.exists():
        errors.append("stage4_checker_missing")
    else:
        px = _run([sys.executable, str(c), "--json"], cwd=ROOT)
        try:
            r = json.loads(px.stdout)
            details["stage4_checker"] = {"rc": px.returncode, "overall": r.get("overall"), "errors": r.get("errors")}
            if px.returncode != 0 or r.get("overall") != "PASS":
                errors.append("stage4_checker_failed")
            nested = r.get("details", {})
            for label in ("stage3_checker", "stage2_checker", "stage1_checker"):
                nr = nested.get(label, {})
                details[label] = nr
                if nr.get("overall") != "PASS":
                    errors.append(f"{label}_failed_via_stage4")
        except Exception as exc:
            errors.append(f"stage4_checker_json:{exc}")

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--json", action="store_true"); ap.parse_args()
    errors: List[str] = []; details: Dict[str, Any] = {}
    check_required(errors); check_manifest(errors); check_preservation(errors); check_gates(errors, details)
    report = {"overall": "PASS" if not errors else "FAIL", "errors": errors, "details": details,
              "checks": ["required_docs_code_data_claims", "manifest_hashes_coverage", "stage1_4_frozen_preservation_and_stage1_living_hash_only", "verifier_pass_tamper_floor", "pytest_visualizations", "stage1_stage2_stage3_stage4_checkers_pass"]}
    print(json.dumps(report, indent=2, sort_keys=True)); return 0 if report["overall"] == "PASS" else 1

if __name__ == "__main__": raise SystemExit(main())
