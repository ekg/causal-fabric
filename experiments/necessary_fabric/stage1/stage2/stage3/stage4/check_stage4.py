#!/usr/bin/env python3
"""Cwd-independent contract checker for Necessary Fabric Stage 4."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path
from typing import Any, Dict, List, Sequence

def _find_root() -> Path:
    for p in Path(__file__).resolve().parents:
        if (p / ".git").exists(): return p
    raise RuntimeError("repo root not found")

ROOT = _find_root()
STAGE1 = ROOT / "experiments" / "necessary_fabric" / "stage1"
STAGE2 = STAGE1 / "stage2"
STAGE3 = STAGE2 / "stage3"
STAGE4 = STAGE3 / "stage4"
NOTES3 = ROOT / "notes" / "necessary_fabric" / "stage1" / "stage2" / "stage3"
NOTES4 = NOTES3 / "stage4"
DATA = STAGE4 / "data"
VIZ = NOTES4 / "visualizations"
LEAN_FILE = STAGE4 / "NecessaryFabricStage4.lean"
BASELINE = "00d2d417"

REQUIRED_DOCS = tuple(f"notes/necessary_fabric/stage1/stage2/stage3/stage4/{f}" for f in (
    "orientation.md", "report.md", "STATUS.md", "ASSUMPTIONS.md", "dispositions.md",
    "evidence_record.md", "claims.tsv", "theorem_map.tsv", "discoveries.md",
))
REQUIRED_CODE = tuple(f"experiments/necessary_fabric/stage1/stage2/stage3/stage4/{f}" for f in (
    "stochastic_pomdp.py", "infinite_site_uniformity.py", "fabric_response_law.py",
    "NecessaryFabricStage4.lean", "run_all.py", "verifier.py", "visualize.py",
    "check_stage4.py", "test_stage4_contract.py",
))
REQUIRED_DATA = (
    "experiments/necessary_fabric/stage1/stage2/stage3/stage4/data/raw.json",
    "experiments/necessary_fabric/stage1/stage2/stage3/stage4/data/results.json",
)
FIGURES = ("pomdp_horizons.svg", "infinite_site_and_shortcut_law.svg", "stage4_dispositions.svg")
LEAN_THEOREMS = ("bounded_counter_no_uniform_finite_depth", "bounded_counter_separating_word")
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}

def _sha(p: Path): return hashlib.sha256(p.read_bytes()).hexdigest()
def _run(cmd: Sequence[str], cwd=None): return subprocess.run(list(cmd), cwd=str(cwd) if cwd else None, capture_output=True, text=True)
def _git(args: Sequence[str]): return _run(["git", *args], cwd=ROOT)

def check_required(errors: List[str]) -> None:
    for rel in REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA:
        if not (ROOT / rel).exists(): errors.append(f"missing_required:{rel}")
    for f in FIGURES:
        if not (VIZ / f).exists(): errors.append(f"missing_visualization:{f}")
    if not (VIZ / "metadata.json").exists(): errors.append("missing_metadata")
    if not (DATA / "raw.json").exists(): return
    if json.loads((DATA / "raw.json").read_text()).get("schema") != "necessary_fabric_stage4_v1":
        errors.append("raw_schema_mismatch")
    claims = list(csv.DictReader((NOTES4 / "claims.tsv").open(), delimiter="\t"))
    if not claims: errors.append("claims_empty")
    tm = list(csv.DictReader((NOTES4 / "theorem_map.tsv").open(), delimiter="\t"))
    names = {r.get("name", "") for r in tm}
    for t in LEAN_THEOREMS:
        if t not in names: errors.append(f"theorem_map_missing:{t}")

def check_manifest(errors: List[str]) -> None:
    mp = STAGE4 / "manifest.json"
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
    req += [f"notes/necessary_fabric/stage1/stage2/stage3/stage4/visualizations/{f}" for f in FIGURES]
    req += ["notes/necessary_fabric/stage1/stage2/stage3/stage4/visualizations/metadata.json"]
    missing = [r for r in req if r not in all_hashed]
    if missing: errors.append(f"manifest_coverage_missing:{missing[:12]}")
    claims_sha = _sha(NOTES4 / "claims.tsv")
    if man.get("claim_sha256") and str(man["claim_sha256"]).lower() != claims_sha:
        errors.append("manifest_claim_sha256_mismatch")
    if "notes/necessary_fabric/stage1/stage2/stage3/stage4/claims.tsv" not in all_hashed:
        errors.append("manifest_claims_not_covered")
    if "claim_count" in man:
        claims = list(csv.DictReader((NOTES4 / "claims.tsv").open(), delimiter="\t"))
        if man["claim_count"] != len(claims): errors.append("manifest_claim_count_mismatch")

def check_preservation(errors: List[str]) -> None:
    proc = _git(["diff", "--name-only", BASELINE, "--", "experiments/necessary_causal_geometry", "notes/necessary_causal_geometry", "NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md", "manuscript_necessary_causal_geometry.md", "claims.tsv"])
    if proc.returncode == 0 and proc.stdout.strip(): errors.append("prior_changed:" + proc.stdout.strip().splitlines()[0])
    proc = _git(["diff", "--name-only", BASELINE, "--", "experiments/necessary_fabric/stage1", "notes/necessary_fabric/stage1"])
    allowed = ("experiments/necessary_fabric/stage1/stage2/stage3/stage4/", "notes/necessary_fabric/stage1/stage2/stage3/stage4/")
    allowed_exact = {"experiments/necessary_fabric/stage1/manifest.json"}
    if proc.returncode == 0:
        for line in proc.stdout.strip().splitlines():
            if line.startswith(allowed) or line in allowed_exact: continue
            errors.append(f"stage1_2_3_frozen_changed:{line}")
    else: errors.append("git_diff_failed")
    old = _git(["show", f"{BASELINE}:experiments/necessary_fabric/stage1/manifest.json"])
    if old.returncode == 0:
        oldman = json.loads(old.stdout); newman = json.loads((STAGE1 / "manifest.json").read_text())
        oldh = oldman.get("file_hashes", {}); newh = newman.get("file_hashes", {})
        if set(oldh) != set(newh): errors.append("stage1_manifest_keys_changed")
        changed = [k for k in oldh if newh.get(k) != oldh[k]]
        if not set(changed).issubset({"NECESSARY_FABRIC_PROGRAM.md", "manuscript_necessary_fabric.md"}):
            errors.append("stage1_manifest_nonliving_changed")
        for k in ("stage", "baseline", "claim_count", "claim_sha256", "data_files", "visualization_hashes"):
            if oldman.get(k) != newman.get(k): errors.append(f"stage1_manifest_{k}_changed")
    else: errors.append("stage1_baseline_manifest_unreadable")
    for label, path in (("stage2_manifest", "experiments/necessary_fabric/stage1/stage2/manifest.json"), ("stage3_manifest", "experiments/necessary_fabric/stage1/stage2/stage3/manifest.json")):
        p = _git(["diff", "--name-only", BASELINE, "--", path])
        if p.returncode == 0 and p.stdout.strip(): errors.append(f"{label}_changed")

def check_verifier(errors: List[str], details: Dict[str, Any]) -> None:
    p = _run([sys.executable, str(STAGE4 / "verifier.py")], cwd=ROOT)
    if p.returncode != 0: errors.append("verifier_failed"); return
    try: r = json.loads(p.stdout)
    except Exception as exc: errors.append(f"verifier_json:{exc}"); return
    details["verifier"] = r
    if r.get("status") != "PASS" or r.get("errors") or r.get("tamper_failures"): errors.append("verifier_not_pass")
    if r.get("tamper_probes", 0) < 20 or len(r.get("tamper_categories", [])) < 4: errors.append("verifier_tamper_floor")

def check_lean(errors: List[str], details: Dict[str, Any]) -> None:
    lean_cwd = ROOT / "proofs" / "lean_mathlib"; src = LEAN_FILE.read_text()
    cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S); cleaned = re.sub(r"--[^\n]*", "", cleaned)
    for tok in ("sorry", "admit", "native_decide", "unsafe", "axiom"):
        if re.search(r"\b" + tok + r"\b", cleaned): errors.append(f"lean_forbidden:{tok}")
    p = _run(["lake", "env", "lean", str(LEAN_FILE.resolve())], cwd=lean_cwd)
    out = p.stdout + p.stderr
    if p.returncode != 0 or "error:" in out: errors.append("lean_compile_failed:" + out[:200]); return
    tmp = Path(tempfile.mkstemp(suffix=".lean", prefix="nf4_ax_")[1])
    try:
        tmp.write_text(src + "".join(f"\n#print axioms NecessaryFabric.Stage4.{t}\n" for t in LEAN_THEOREMS))
        p2 = _run(["lake", "env", "lean", str(tmp)], cwd=lean_cwd); out2 = p2.stdout + p2.stderr
        details["lean"] = {"compile_rc": p.returncode, "axioms_rc": p2.returncode, "axioms_output": out2.strip().splitlines()[-4:]}
        if p2.returncode != 0 or "error:" in out2: errors.append("lean_axioms_probe_failed")
        found = {}
        for line in out2.splitlines():
            m = re.match(r"'([^']+)' does not depend on any axioms", line.strip())
            if m: found[m.group(1)] = set()
            m = re.match(r"'([^']+)' depends on axioms: \[(.*?)\]", line.strip(), flags=re.S)
            if m: found[m.group(1)] = {x.strip() for x in m.group(2).split(",") if x.strip()}
        # parse multiline axiom lists too
        if "depends on axioms" in out2:
            chunks = out2.split("depends on axioms:")
            names = re.findall(r"'([^']+)'", out2)
            for idx, chunk in enumerate(chunks[1:]):
                content = chunk.split("'")[0]
                items = {x.strip() for x in content.replace("[", "").replace("]", "").replace("\n", ",").split(",") if x.strip()}
                if idx < len(names):
                    found.setdefault(names[idx], set()).update(items)
        for t in LEAN_THEOREMS:
            matches = [k for k in found if k.endswith(t)]
            if not matches: errors.append(f"lean_axioms_missing:{t}")
            elif found[matches[0]] - ALLOWED_AXIOMS: errors.append(f"lean_bad_axioms:{t}:{sorted(found[matches[0]]-ALLOWED_AXIOMS)}")
    finally:
        tmp.unlink(missing_ok=True)

def check_tests_checkers(errors: List[str], details: Dict[str, Any]) -> None:
    p = _run([sys.executable, "-m", "pytest", "-q", str(STAGE4 / "test_stage4_contract.py")], cwd=ROOT)
    details["pytest"] = {"rc": p.returncode, "tail": p.stdout.strip().splitlines()[-3:]}
    if p.returncode != 0: errors.append("pytest_failed")
    pv = _run([sys.executable, str(STAGE4 / "visualize.py"), "--check", "--json"], cwd=ROOT)
    if pv.returncode != 0: errors.append("visualize_check_failed")
    else:
        try: details["visualizations"] = json.loads(pv.stdout)
        except Exception: errors.append("visualize_json_error")
    for label, c in (("stage3", STAGE3 / "check_stage3.py"), ("stage2", STAGE2 / "check_stage2.py"), ("stage1", STAGE1 / "check_stage1.py")):
        if not c.exists(): errors.append(f"{label}_checker_missing"); continue
        px = _run([sys.executable, str(c), "--json"], cwd=ROOT)
        try:
            r = json.loads(px.stdout); details[f"{label}_checker"] = {"rc": px.returncode, "overall": r.get("overall"), "errors": r.get("errors")}
            if px.returncode != 0 or r.get("overall") != "PASS": errors.append(f"{label}_checker_failed")
        except Exception as exc: errors.append(f"{label}_checker_json:{exc}")

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--json", action="store_true"); ap.parse_args()
    errors: List[str] = []; details: Dict[str, Any] = {}
    check_required(errors); check_manifest(errors); check_preservation(errors)
    check_verifier(errors, details); check_lean(errors, details); check_tests_checkers(errors, details)
    report = {
        "overall": "PASS" if not errors else "FAIL",
        "errors": errors,
        "details": details,
        "checks": ["required_docs_code_data_claims", "manifest_hashes_coverage", "stage1_2_3_frozen_preservation_and_stage1_living_hash_only", "verifier_pass_tamper_floor", "lean_compile_axioms", "pytest_visualizations", "stage1_stage2_stage3_checkers_pass"],
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["overall"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
