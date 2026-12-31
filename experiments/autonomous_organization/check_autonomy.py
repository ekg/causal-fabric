#!/usr/bin/env python3
"""Cwd-independent checker for the autonomous-organization refocus study."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path
from typing import Any, Dict, List, Sequence

def _root():
    for p in Path(__file__).resolve().parents:
        if (p / ".git").exists(): return p
    raise RuntimeError("root")

ROOT = _root()
BASE = ROOT / "experiments" / "autonomous_organization"
NOTES = ROOT / "notes" / "autonomous_organization"
DATA = BASE / "data"
VIZ = NOTES / "visualizations"
LEAN = BASE / "AutonomousOrganization.lean"
BASELINE = "1a491f39"
AGENDA = "AUTONOMOUS_ORGANIZATION_AGENDA.md"
REQUIRED_DOCS = tuple(f"notes/autonomous_organization/{f}" for f in (
    "orientation.md","claims.tsv","theorem_map.tsv","dispositions.md",
    "evidence_record.md","report.md","STATUS.md","ASSUMPTIONS.md","discoveries.md"))
REQUIRED_CODE = tuple(f"experiments/autonomous_organization/{f}" for f in (
    "autonomy_core.py","autonomy_worlds.py","AutonomousOrganization.lean",
    "run_all.py","verifier.py","visualize.py","check_autonomy.py","test_autonomy_contract.py"))
REQUIRED_DATA = ("experiments/autonomous_organization/data/raw.json",
                 "experiments/autonomous_organization/data/results.json")
FIGURES = ("autonomous_growth.svg","topology_comparison.svg","rule_scale_boundaries.svg")
LEAN_THEOREMS = ("first_writer_necessity","autonomous_accumulation_lower_bound")
ALLOWED = {"propext","Classical.choice","Quot.sound"}

def _sha(p: Path): return hashlib.sha256(p.read_bytes()).hexdigest()
def _run(cmd, cwd=None): return subprocess.run(list(cmd), cwd=str(cwd) if cwd else None, capture_output=True, text=True)
def _git(args): return _run(["git", *args], cwd=ROOT)

def check_required(errors: List[str]) -> None:
    if not (ROOT / AGENDA).exists(): errors.append("agenda_missing")
    else:
        txt = (ROOT / AGENDA).read_text().lower()
        for phrase in ("operator directive", "sustained generative organization", "autonomous", "cumulative"):
            if phrase not in txt: errors.append(f"agenda_missing_phrase:{phrase}")
    for rel in REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA:
        if not (ROOT / rel).exists(): errors.append(f"missing_required:{rel}")
    for f in FIGURES:
        if not (VIZ / f).exists(): errors.append(f"missing_visualization:{f}")
    if not (VIZ / "metadata.json").exists(): errors.append("missing_metadata")
    if not (DATA / "raw.json").exists(): return
    if json.loads((DATA / "raw.json").read_text()).get("schema") != "autonomous_organization_v1":
        errors.append("raw_schema_mismatch")
    claims = list(csv.DictReader((NOTES / "claims.tsv").open(), delimiter="\t"))
    if len(claims) < 5: errors.append("claims_too_few")
    tm = list(csv.DictReader((NOTES / "theorem_map.tsv").open(), delimiter="\t"))
    names = {r.get("name", "") for r in tm}
    for t in LEAN_THEOREMS:
        if t not in names: errors.append(f"theorem_map_missing:{t}")

def check_manifest(errors: List[str]) -> None:
    mp = BASE / "manifest.json"
    if not mp.exists(): errors.append("manifest_missing"); return
    try: man = json.loads(mp.read_text())
    except Exception as exc: errors.append(f"manifest_parse:{exc}"); return
    maps = {k: v for k, v in man.items() if (k.endswith("_hashes") or k.endswith("_sha256")) and isinstance(v, dict)}
    all_h = {r for m in maps.values() for r in m}
    for key, mapping in maps.items():
        for rel, exp in mapping.items():
            p = ROOT / rel
            if not p.exists(): errors.append(f"manifest_missing:{key}:{rel}")
            elif _sha(p) != str(exp).lower(): errors.append(f"manifest_hash_mismatch:{key}:{rel}")
    req = list(REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA)
    req += [f"notes/autonomous_organization/visualizations/{f}" for f in FIGURES]
    req += ["notes/autonomous_organization/visualizations/metadata.json", AGENDA]
    missing = [r for r in req if r not in all_h]
    if missing: errors.append(f"manifest_coverage_missing:{missing[:12]}")
    if str(man.get("claim_sha256", "")).lower() != _sha(NOTES / "claims.tsv"):
        errors.append("manifest_claim_sha256_mismatch")
    if man.get("claim_count") != len(list(csv.DictReader((NOTES / "claims.tsv").open(), delimiter="\t"))):
        errors.append("manifest_claim_count_mismatch")

def check_preservation(errors: List[str]) -> None:
    prior = ["experiments/necessary_fabric", "experiments/necessary_causal_geometry",
             "notes/necessary_fabric", "notes/necessary_causal_geometry",
             "claims.tsv", "DIRECTION.md", "AGENTS.md", "NECESSARY_FABRIC_PROGRAM.md",
             "manuscript_necessary_fabric.md", "NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md",
             "manuscript_necessary_causal_geometry.md"]
    p = _git(["diff", "--name-only", BASELINE, "--", *prior])
    if p.returncode == 0 and p.stdout.strip():
        errors.append("prior_results_changed:" + p.stdout.strip().splitlines()[0])
    elif p.returncode != 0:
        errors.append("git_diff_failed")

def check_gates(errors: List[str], details: Dict[str, Any]) -> None:
    p = _run([sys.executable, str(BASE / "verifier.py")], cwd=ROOT)
    if p.returncode != 0: errors.append("verifier_failed")
    else:
        try:
            r = json.loads(p.stdout); details["verifier"] = r
            if r.get("status") != "PASS" or r.get("errors") or r.get("tamper_failures"): errors.append("verifier_not_pass")
            if r.get("tamper_probes", 0) < 25 or len(r.get("tamper_categories", [])) < 5: errors.append("verifier_tamper_floor")
        except Exception as exc: errors.append(f"verifier_json:{exc}")
    p = _run([sys.executable, "-m", "pytest", "-q", str(BASE / "test_autonomy_contract.py")], cwd=ROOT)
    details["pytest"] = {"rc": p.returncode, "tail": p.stdout.strip().splitlines()[-3:]}
    if p.returncode != 0: errors.append("pytest_failed")
    p = _run([sys.executable, str(BASE / "visualize.py"), "--check", "--json"], cwd=ROOT)
    if p.returncode != 0: errors.append("visualize_check_failed")
    else:
        try: details["visualizations"] = json.loads(p.stdout)
        except Exception: errors.append("visualize_json_error")
    lean_cwd = ROOT / "proofs" / "lean_mathlib"; src = LEAN.read_text()
    cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S); cleaned = re.sub(r"--[^\n]*", "", cleaned)
    for tok in ("sorry","admit","native_decide","unsafe","axiom"):
        if re.search(r"\b" + tok + r"\b", cleaned): errors.append(f"lean_forbidden:{tok}")
    p = _run(["lake","env","lean",str(LEAN.resolve())], cwd=lean_cwd); out = p.stdout + p.stderr
    if p.returncode != 0 or "error:" in out: errors.append("lean_compile_failed:" + out[:200])
    else:
        tmp = Path(tempfile.mkstemp(suffix=".lean", prefix="auto_ax_")[1])
        try:
            tmp.write_text(src + "".join(f"\n#print axioms AutonomousOrganization.{t}\n" for t in LEAN_THEOREMS))
            p2 = _run(["lake","env","lean",str(tmp)], cwd=lean_cwd); out2 = p2.stdout + p2.stderr
            details["lean"] = {"compile_rc": p.returncode, "axioms_rc": p2.returncode, "axioms_output": out2.strip().splitlines()[-3:]}
            if p2.returncode != 0 or "error:" in out2: errors.append("lean_axioms_probe_failed")
            found = {}
            for line in out2.splitlines():
                m = re.match(r"'([^']+)' does not depend on any axioms", line.strip())
                if m: found[m.group(1)] = set()
            if "depends on axioms" in out2:
                names = re.findall(r"'([^']+)'", out2)
                chunks = out2.split("depends on axioms:")
                for idx, chunk in enumerate(chunks[1:]):
                    content = chunk.split("'")[0]
                    items = {x.strip() for x in content.replace("[","").replace("]","").replace("\n",",").split(",") if x.strip()}
                    if idx < len(names): found.setdefault(names[idx], set()).update(items)
            for t in LEAN_THEOREMS:
                matches = [k for k in found if k.endswith(t)]
                if not matches: errors.append(f"lean_axioms_missing:{t}")
                elif found[matches[0]] - ALLOWED: errors.append(f"lean_bad_axioms:{t}:{sorted(found[matches[0]]-ALLOWED)}")
        finally:
            tmp.unlink(missing_ok=True)

def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--json", action="store_true"); ap.parse_args()
    errors: List[str] = []; details: Dict[str, Any] = {}
    check_required(errors); check_manifest(errors); check_preservation(errors); check_gates(errors, details)
    report = {"overall": "PASS" if not errors else "FAIL", "errors": errors, "details": details,
              "checks": ["agenda_and_required_artifacts","manifest_hashes_coverage","prior_results_preserved","verifier_pass_tamper_floor","pytest_visualizations","lean_compile_axioms"]}
    print(json.dumps(report, indent=2, sort_keys=True)); return 0 if report["overall"] == "PASS" else 1

if __name__ == "__main__": raise SystemExit(main())
