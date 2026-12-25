#!/usr/bin/env python3
"""Standalone checker for the Mathlib-free `NecessaryOrganization` Lean library.

Run from the repository root:
    python3 tools/check_necessary_organization_lean.py [--json]

Checks:
  1. `cd proofs/lean && lake build NecessaryOrganization` succeeds.
  2. lakefile.toml defines the `NecessaryOrganization` lean_lib and includes it
     in defaultTargets; the umbrella imports all eighteen modules.
  3. All Lean sources under proofs/lean/NecessaryOrganization/ and the umbrella
     contain none of the forbidden tokens (after stripping comments) and import
     only local NecessaryOrganization modules; the local import graph is acyclic.
  4. Every public theorem is probed with `#check` and `#print axioms` using
     `lake env lean`; no `sorryAx`, and axiom dependencies are within
     {propext, Classical.choice, Quot.sound}.
  5. theorem_map.tsv covers every public theorem declaration; claims.tsv has the
     nine-column schema, unique ids, allowed statuses and owner/round values.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = ROOT / "proofs" / "lean"
LIB_DIR = LEAN_DIR / "NecessaryOrganization"
UMBRELLA = LEAN_DIR / "NecessaryOrganization.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"
META_DIR = LEAN_DIR / "necessary_organization"
CLAIMS = META_DIR / "claims.tsv"
NOTES = META_DIR / "notes.md"
THEOREM_MAP = META_DIR / "theorem_map.tsv"

MODULES = [
    "Partition", "Network", "Realization", "Interface", "Relaxation", "Graph",
    "Gstar", "Gluing", "JointEncoding", "Linear", "Rule150", "Layout", "Certificate",
    "ConstantsForbidden", "HypergraphCollapse", "PersistentObstruction",
    "OperationalEquivalence", "SharedInterface",
]
CLAIM_COLUMNS = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]
ALLOWED_STATUSES = {
    "proved", "independently reproduced", "numerically supported",
    "conjectural", "refuted",
}
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = [
    "sorry", "admit", "native_decide", "Mathlib", "Std", "Classical.choice",
    "noncomputable", "unsafe", "axiom",
]


def _strip_comments(text: str) -> str:
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--[^\n]*", "", text)
    return text


def declared_theorems() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for path in sorted(LIB_DIR.glob("*.lean")):
        source = _strip_comments(path.read_text(encoding="utf-8"))
        ns: list[str] = []
        names: list[str] = []
        for raw in source.splitlines():
            line = raw.strip()
            m = re.match(r"namespace\s+([A-Za-z0-9_.]+)", line)
            if m:
                ns.append(m.group(1))
                continue
            m = re.match(r"end\s+([A-Za-z0-9_.]+)?", line)
            if m and line.startswith("end "):
                if m.group(1) and ns and ns[-1] == m.group(1):
                    ns.pop()
                    continue
                if not m.group(1) and ns:
                    ns.pop()
                    continue
            m = re.match(r"theorem\s+([A-Za-z0-9_'.?]+)", line)
            if m and not line.startswith("private "):
                names.append(".".join(ns + [m.group(1)]))
        out[path.stem] = names
    return out


def _run(cmd: list[str], cwd: Path = LEAN_DIR, timeout: int = 900):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)


def check() -> tuple[bool, list[dict[str, object]], dict[str, object]]:
    results: list[dict[str, object]] = []
    details: dict[str, object] = {}

    def add(name: str, passed: bool, detail: str):
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    # 1. lakefile / umbrella
    lake_text = LAKEFILE.read_text(encoding="utf-8")
    has_target = bool(re.search(r'name\s*=\s*"NecessaryOrganization"', lake_text))
    default_ok = bool(re.search(
        r'defaultTargets\s*=\s*\[[^\]]*"NecessaryOrganization"', lake_text))
    add("lakefile_target", has_target and default_ok,
        "NecessaryOrganization lean_lib and defaultTargets entry present"
        if has_target and default_ok else "missing target or defaultTargets entry")
    umbrella = _strip_comments(UMBRELLA.read_text(encoding="utf-8"))
    imports = re.findall(r"^import\s+(\S+)", umbrella, flags=re.M)
    expected = [f"NecessaryOrganization.{m}" for m in MODULES]
    umb_ok = set(imports) == set(expected)
    add("umbrella_imports", umb_ok,
        "umbrella imports all eighteen modules" if umb_ok else f"umbrella imports {imports}")

    # 2. forbidden tokens and local import graph
    forbidden_hits: list[str] = []
    import_graph: dict[str, set[str]] = {}
    for path in [UMBRELLA] + sorted(LIB_DIR.glob("*.lean")):
        raw = path.read_text(encoding="utf-8")
        source = _strip_comments(raw)
        for token in FORBIDDEN:
            if token in source:
                forbidden_hits.append(f"{path.name}:{token}")
        mod = "NecessaryOrganization" if path == UMBRELLA else f"NecessaryOrganization.{path.stem}"
        found = re.findall(r"^import\s+(\S+)", source, flags=re.M)
        for imp in found:
            if imp not in expected:
                forbidden_hits.append(f"{path.name}:nonlocal-import:{imp}")
        import_graph[mod] = set(found)
    add("forbidden_tokens_and_imports", not forbidden_hits,
        "no forbidden tokens or nonlocal imports" if not forbidden_hits else "; ".join(forbidden_hits))
    # acyclicity DFS
    state: dict[str, int] = {}

    def visit(node: str) -> bool:
        state[node] = 1
        for nxt in import_graph.get(node, set()):
            if state.get(nxt, 0) == 1:
                return False
            if state.get(nxt, 0) == 0 and nxt in import_graph:
                if not visit(nxt):
                    return False
        state[node] = 2
        return True

    acyclic = all(visit(n) for n in import_graph if state.get(n, 0) == 0)
    add("import_graph_acyclic", acyclic,
        "local import graph is acyclic" if acyclic else "cycle in local import graph")

    # 3. build
    build = _run(["lake", "build", "NecessaryOrganization"])
    build_out = build.stdout + build.stderr
    build_ok = build.returncode == 0 and "error" not in build_out.lower()
    add("lake_build", build_ok,
        "lake build NecessaryOrganization completed" if build_ok
        else build_out[-2000:])
    details["build_stdout_tail"] = build.stdout[-1000:]

    # 4. theorem inventory and axioms probe
    by_mod = declared_theorems()
    theorem_names = [n for names in by_mod.values() for n in names]
    details["theorem_count"] = len(theorem_names)
    details["theorems_by_module"] = by_mod
    if build_ok:
        lines: list[str] = ["import NecessaryOrganization", ""]
        for name in theorem_names:
            lines.append(f"#check @{name}")
        lines.append("")
        for name in theorem_names:
            lines.append(f"#print axioms {name}")
        probe_text = "\n".join(lines) + "\n"
        with tempfile.TemporaryDirectory() as td:
            probe = Path(td) / "NecessaryOrganizationProbe.lean"
            probe.write_text(probe_text, encoding="utf-8")
            proc = _run(["lake", "env", "lean", str(probe)])
        pout = proc.stdout + proc.stderr
        missing = [n for n in theorem_names if n not in pout]
        bad_axioms: list[str] = []
        for m in re.finditer(r"'([^']+)' depends on axioms: \[(.*?)\]", pout, flags=re.S):
            used = {a.strip() for a in m.group(2).split(",") if a.strip()}
            extra = used - ALLOWED_AXIOMS
            if extra:
                bad_axioms.append(f"{m.group(1)}:{sorted(extra)}")
        no_sorry = "sorryAx" not in pout
        probe_ok = proc.returncode == 0 and not missing and not bad_axioms and no_sorry
        detail = "all theorems probed; axiom footprint within allowed set"
        if not probe_ok:
            detail = f"rc={proc.returncode}; missing={missing[:5]}; bad_axioms={bad_axioms[:5]}; no_sorry={no_sorry}"
        add("theorem_probe_and_axioms", probe_ok, detail)
        details["probe_output_tail"] = pout[-1200:]
    else:
        add("theorem_probe_and_axioms", False, "build failed; probe skipped")

    # 5. metadata coverage
    tm_ok = THEOREM_MAP.exists() and NOTES.exists() and CLAIMS.exists()
    tm_text = THEOREM_MAP.read_text(encoding="utf-8") if THEOREM_MAP.exists() else ""
    missing_tm = [n for n in theorem_names if n not in tm_text]
    with THEOREM_MAP.open(newline="", encoding="utf-8") as f:
        tm_rows = list(csv.DictReader(f, delimiter="\t"))
    tm_schema_ok = set(tm_rows[0].keys()) == {
        "assignment", "manuscript_source", "lean_module", "lean_declarations", "status", "notes"
    } if tm_rows else False
    add("theorem_map_coverage", tm_ok and tm_schema_ok and not missing_tm,
        "theorem_map.tsv schema and full declaration coverage"
        if tm_ok and tm_schema_ok and not missing_tm
        else f"missing={missing_tm[:5]} schema_ok={tm_schema_ok}")

    claims_ok = False
    claims_detail = "claims.tsv missing"
    if CLAIMS.exists():
        with CLAIMS.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")
            fieldnames = reader.fieldnames
            rows = list(reader)
        ids = [r["id"].strip() for r in rows]
        errs: list[str] = []
        if fieldnames != CLAIM_COLUMNS:
            errs.append(f"columns={fieldnames}")
        if len(ids) != len(set(ids)):
            errs.append("duplicate ids")
        for r in rows:
            if r["status"].strip() not in ALLOWED_STATUSES:
                errs.append(f"{r['id']}:status={r['status']}")
            for col in ["id", "claim", "evidence", "source", "assumptions", "strongest_objection"]:
                if not r[col].strip():
                    errs.append(f"{r['id']}:empty:{col}")
            if r["owner"].strip() != "necessary-organization-lean":
                errs.append(f"{r['id']}:owner")
            if r["round"].strip() not in {"20", "21", "22"}:
                errs.append(f"{r['id']}:round")
        claims_ok = not errs
        claims_detail = "claims.tsv schema/ids/statuses/owner/round valid" if claims_ok else "; ".join(errs[:8])
    add("claims_schema", claims_ok, claims_detail)

    # 6. declaration-to-claim correspondence: module coverage, declaration token
    # coverage, and status consistency against theorem_map.
    corr_errors: list[str] = []
    if CLAIMS.exists() and THEOREM_MAP.exists():
        with THEOREM_MAP.open(newline="", encoding="utf-8") as f:
            tm_rows = list(csv.DictReader(f, delimiter="\t"))
        tm_by_id = {r.get("assignment", "").strip(): r for r in tm_rows}
        with CLAIMS.open(newline="", encoding="utf-8") as f:
            c_rows = list(csv.DictReader(f, delimiter="\t"))
        for r in c_rows:
            cid = r.get("id", "").strip()
            tr = tm_by_id.get(cid)
            if tr is None:
                corr_errors.append(f"{cid}:missing_theorem_map_row")
                continue
            decls = [d.strip() for d in tr.get("lean_declarations", "").split(";") if d.strip()]
            modules = sorted({d.split(".")[1] for d in decls if d.startswith("NecessaryOrganization.") and len(d.split(".")) >= 3})
            claim_blob = " ".join([r.get("claim", ""), r.get("evidence", ""), r.get("source", "")])
            for mod in modules:
                if mod not in claim_blob:
                    corr_errors.append(f"{cid}:module_not_in_claim:{mod}")
            names = [d.split(".")[-1] for d in decls if d.startswith("NecessaryOrganization.")]
            if names and not any(nm in claim_blob for nm in names):
                corr_errors.append(f"{cid}:no_declaration_in_claim")
            mstat = tr.get("status", "").strip().lower()
            cstat = r.get("status", "").strip().lower()
            if cstat == "proved" and mstat.startswith("open"):
                corr_errors.append(f"{cid}:proved_claim_but_open_map")
            if mstat.startswith("proved") and "open" not in mstat and "partial" not in mstat:
                if cstat not in {"proved", "independently reproduced"}:
                    corr_errors.append(f"{cid}:map_proved_but_claim_{cstat}")
    else:
        corr_errors.append("missing_claims_or_theorem_map")
    add("claims_theorem_map_correspondence", not corr_errors,
        "claims module/declaration coverage and status consistency against theorem_map"
        if not corr_errors else "; ".join(corr_errors[:8]))
    details["correspondence_errors"] = corr_errors

    # 7. Pinned Mathlib-backed project check (post-audit Round-22 remediation).
    # Invokes the dedicated standalone checker, which builds the pinned project,
    # probes every public theorem with #check/#print axioms, scans forbidden
    # tokens/imports and validates its own MM-00..MM-04 metadata.
    mathlib_checker = ROOT / "tools" / "check_necessary_organization_mathlib_lean.py"
    if mathlib_checker.exists():
        try:
            mproc = subprocess.run(
                [sys.executable, str(mathlib_checker), "--json"],
                cwd=str(ROOT), capture_output=True, text=True, timeout=1200,
            )
            mok = mproc.returncode == 0
            detail = "pinned Mathlib-backed NecessaryOrganizationMathlib checker PASS"
            if not mok:
                detail = (mproc.stdout + mproc.stderr)[-1200:]
            add("mathlib_backed_project", mok, detail)
        except Exception as exc:  # noqa: BLE001 - checker reports failure detail
            add("mathlib_backed_project", False, f"exception: {exc}")
    else:
        add("mathlib_backed_project", False, "missing tools/check_necessary_organization_mathlib_lean.py")

    # 8. Round-23 lane suite check (if present in this checkout).
    r23_checker = ROOT / "tools" / "check_round23_all.py"
    if r23_checker.exists():
        try:
            rproc = subprocess.run(
                [sys.executable, str(r23_checker), "--json"],
                cwd=str(ROOT), capture_output=True, text=True, timeout=300,
            )
            rok = rproc.returncode == 0
            rdetail = "Round-23 lane manifests/claims/tests/docs/historical preservation PASS"
            if not rok:
                rdetail = (rproc.stdout + rproc.stderr)[-1400:]
            add("round23_lane_suite", rok, rdetail)
        except Exception as exc:  # noqa: BLE001
            add("round23_lane_suite", False, f"exception: {exc}")
    else:
        add("round23_lane_suite", False, "missing tools/check_round23_all.py")

    passed = all(bool(r["passed"]) for r in results)
    return passed, results, details


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    passed, results, details = check()
    payload = {"passed": passed, "checks": results, "details": details}
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        for r in results:
            print(f"[{'PASS' if r['passed'] else 'FAIL'}] {r['name']}: {r['detail']}")
        print(f"theorem_count={details.get('theorem_count')} overall={'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
