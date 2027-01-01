#!/usr/bin/env python3
"""Independent verifier for the Wave-2 CausalFabric Lean formal core.

Stdlib only.  Discovers every ``*.lean`` file under ``proofs/lean/CausalFabric``
and:

1. strips Lean comments / string literals and scans executable source for
   ``sorry``, ``admit``, ``native_decide``, ``unsafe`` and custom ``axiom``
   declarations;
2. compiles every module in dependency order with the Mathlib-enabled Lake
   project ``proofs/lean_mathlib`` (``lake env lean --root=../lean -o ...``);
3. compiles ``Integration.lean`` (the aggregate import/audit entry point);
4. compiles a temporary audit driver that imports every module, calls
   ``Lean.collectAxioms`` on every constant declared in a ``CausalFabric.*``
   module, rejects every axiom outside ``{propext, Classical.choice,
   Quot.sound}``, rejects any in-module ``axiom`` and any ``unsafe`` constant,
   and prints machine-readable ``AXIOM_AUDIT`` rows;
5. generates an explicit ``#print axioms`` probe for every public theorem
   discovered in step 4 and checks every reported axiom list;
6. emits a JSON summary on stdout and exits non-zero on any failure.

It never edits any Lean source file and uses a throw-away build directory.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent          # proofs/lean/CausalFabric
LEAN_ROOT = SCRIPT_DIR.parent                         # proofs/lean
LEAN_MATHLIB = LEAN_ROOT.parent / "lean_mathlib"      # proofs/lean_mathlib
ALLOWED_AXIOMS = ["propext", "Classical.choice", "Quot.sound"]
FORBIDDEN_TOKENS = ["sorry", "admit", "native_decide", "unsafe", "axiom"]
ADVISORY_TOKENS = ["implemented_by", "extern", "skipKernelTC"]
TOOLCHAIN_PATHS = [LEAN_ROOT / "lean-toolchain", LEAN_MATHLIB / "lean-toolchain"]


def rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(p)


def strip_lean_comments_and_strings(src: str) -> str:
    """Replace comments and double-quoted string bodies by spaces (keep newlines)."""
    out: list[str] = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c == "/" and i + 1 < n and src[i + 1] == "-":
            # Block comment, nested in Lean.  Keep newlines for line numbers.
            depth = 1
            i += 2
            while i < n and depth > 0:
                if src[i] == "/" and i + 1 < n and src[i + 1] == "-":
                    depth += 1
                    i += 2
                elif src[i] == "-" and i + 1 < n and src[i + 1] == "/":
                    depth -= 1
                    i += 2
                else:
                    if src[i] == "\n":
                        out.append("\n")
                    i += 1
            out.append(" ")
        elif c == "-" and i + 1 < n and src[i + 1] == "-":
            while i < n and src[i] != "\n":
                i += 1
        elif c == '"':
            out.append('""')
            i += 1
            while i < n:
                if src[i] == "\\" and i + 1 < n:
                    if src[i + 1] == "\n":
                        out.append("\n")
                    i += 2
                elif src[i] == '"':
                    i += 1
                    break
                else:
                    if src[i] == "\n":
                        out.append("\n")
                    i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def static_scan(lean_files: list[Path]) -> dict:
    forbidden: list[dict] = []
    advisory: list[dict] = []
    scanned = 0
    for f in lean_files:
        try:
            src = f.read_text(encoding="utf-8")
        except OSError as exc:
            forbidden.append({"file": rel(f), "line": 0, "token": "unreadable", "detail": str(exc)})
            continue
        scanned += 1
        stripped = strip_lean_comments_and_strings(src)
        for lineno, line in enumerate(stripped.splitlines(), start=1):
            for tok in FORBIDDEN_TOKENS:
                if re.search(rf"\b{re.escape(tok)}\b", line):
                    forbidden.append({"file": rel(f), "line": lineno, "token": tok})
            for tok in ADVISORY_TOKENS:
                if re.search(rf"\b{re.escape(tok)}\b", line):
                    advisory.append({"file": rel(f), "line": lineno, "token": tok})
    return {
        "files_scanned": scanned,
        "forbidden_hits": forbidden,
        "advisory_hits": advisory,
        "status": "pass" if not forbidden else "fail",
    }


def module_name_for(f: Path) -> str:
    r = f.relative_to(SCRIPT_DIR)
    parts = list(r.with_suffix("").parts)
    return "CausalFabric." + ".".join(parts)


def discover_modules() -> dict[str, Path]:
    mods: dict[str, Path] = {}
    for f in sorted(SCRIPT_DIR.rglob("*.lean")):
        mods[module_name_for(f)] = f
    return mods


def parse_lean_imports(f: Path) -> list[str]:
    imps: list[str] = []
    for line in f.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*import\s+([A-Za-z0-9_.«»]+)\s*$", line)
        if m:
            imps.append(m.group(1))
    return imps


def topo_order(mods: dict[str, Path]) -> tuple[list[str], list[dict]]:
    deps: dict[str, set[str]] = {}
    missing: list[dict] = []
    for name, f in mods.items():
        ds: set[str] = set()
        for imp in parse_lean_imports(f):
            if imp.startswith("CausalFabric."):
                if imp in mods:
                    ds.add(imp)
                else:
                    missing.append({"module": name, "missing_import": imp})
        deps[name] = ds
    order: list[str] = []
    state: dict[str, int] = {}
    cycles: list[list[str]] = []

    def visit(n: str, stack: list[str]) -> None:
        s = state.get(n, 0)
        if s == 2:
            return
        if s == 1:
            cycles.append(stack[stack.index(n):] + [n])
            return
        state[n] = 1
        for d in sorted(deps.get(n, set())):
            visit(d, stack + [n])
        state[n] = 2
        order.append(n)

    for n in sorted(mods):
        visit(n, [])
    return order, missing + [{"cycle": c} for c in cycles]


def run(cmd: list[str], cwd: Path, env_extra: dict[str, str] | None = None, timeout: int = 600) -> tuple[int, str]:
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    try:
        p = subprocess.run(cmd, cwd=str(cwd), env=env, text=True, capture_output=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired as exc:
        return 124, f"TIMEOUT after {timeout}s\n{exc.stdout or ''}{exc.stderr or ''}"
    except OSError as exc:
        return 127, f"OS error: {exc}"


def compile_module(mod: str, src: Path, build_dir: Path, timeout: int) -> dict:
    olean = build_dir / (mod.replace(".", "/") + ".olean")
    olean.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["lake", "env", "lean", f"--root={LEAN_ROOT}", "-o", str(olean), str(src)]
    rc, out = run(cmd, LEAN_MATHLIB, {"LEAN_PATH": str(build_dir)}, timeout)
    errors = [ln for ln in out.splitlines() if ": error" in ln or "error:" in ln]
    sorry_warn = any("declaration uses 'sorry'" in ln or "uses 'sorry'" in ln for ln in out.splitlines())
    audit_status = None
    audit_violations = []
    for ln in out.splitlines():
        if ln.startswith("AXIOM_AUDIT_STATUS\t"):
            parts = ln.split("\t")
            audit_status = parts[1] if len(parts) > 1 else "unknown"
        elif ln.startswith("AXIOM_VIOLATION\t"):
            audit_violations.append(ln)
    return {
        "module": mod,
        "file": rel(src),
        "command": " ".join(cmd),
        "returncode": rc,
        "status": "pass" if rc == 0 else "fail",
        "error_count": len(errors),
        "errors": errors[:20],
        "sorry_warning": sorry_warn,
        "audit_status": audit_status,
        "audit_violations": audit_violations[:20],
        "output_tail": out.splitlines()[-25:],
    }


AUDIT_LEAN = r"""
import Lean
{imports}
open Lean

run_cmd do
  let allowed : List Name := [``propext, ``Classical.choice, ``Quot.sound]
  let env ← getEnv
  let names := env.constants.fold (fun acc n cinfo => acc.push (n, cinfo)) #[]
  let mut checked : Nat := 0
  let mut theorems : Nat := 0
  let mut violations : Nat := 0
  for (n, cinfo) in names do
    if let some idx := env.getModuleIdxFor? n then
      let modName := env.header.moduleNames[idx.toNat]!
      if ("CausalFabric.").isPrefixOf modName.toString then
        checked := checked + 1
        let axs ← Lean.collectAxioms n
        let axStr := String.intercalate "," (axs.toList.map (fun a => a.toString))
        let kind :=
          if cinfo.isTheorem then "theorem"
          else if cinfo.isDefinition then "def"
          else if cinfo.isAxiom then "axiom"
          else if cinfo.isInductive then "inductive"
          else if cinfo.isCtor then "ctor"
          else "other"
        if cinfo.isTheorem then theorems := theorems + 1
        let ns := n.toString
        let generated := (ns.splitOn "._impl").length > 1 || (ns.splitOn "._boxed").length > 1 || (ns.splitOn "._closed_").length > 1
        let badAxiom := axs.any (fun a => !allowed.contains a)
        let badDecl := cinfo.isAxiom || (cinfo.isUnsafe && !generated)
        if badAxiom || badDecl then
          violations := violations + 1
          logInfo ("AXIOM_VIOLATION\t" ++ modName.toString ++ "\t" ++ n.toString ++ "\t" ++ kind ++ "\t" ++ axStr)
        logInfo ("AXIOM_AUDIT\t" ++ modName.toString ++ "\t" ++ n.toString ++ "\t" ++ kind ++ "\t" ++ axStr)
  let verdict := if violations == 0 then "pass" else "fail"
  logInfo ("AXIOM_AUDIT_STATUS\t" ++ verdict ++ "\tchecked=" ++ toString checked ++ "\ttheorems=" ++ toString theorems ++ "\tviolations=" ++ toString violations)
"""


def write_audit_driver(build_dir: Path, mods: list[str]) -> Path:
    imports = "\n".join(f"import {m}" for m in mods)
    p = build_dir / "AxiomAudit.lean"
    p.write_text(AUDIT_LEAN.format(imports=imports), encoding="utf-8")
    return p


def parse_audit_rows(out: str) -> dict:
    rows: list[dict] = []
    violations: list[dict] = []
    status_line = None
    for line in out.splitlines():
        line = line.strip()
        if line.startswith("AXIOM_AUDIT\t"):
            parts = line.split("\t")
            if len(parts) >= 4:
                rows.append({"module": parts[1], "name": parts[2], "kind": parts[3],
                             "axioms": [a for a in (parts[4] if len(parts) > 4 else "").split(",") if a]})
        elif line.startswith("AXIOM_VIOLATION\t"):
            parts = line.split("\t")
            if len(parts) >= 4:
                violations.append({"module": parts[1], "name": parts[2], "kind": parts[3],
                                   "axioms": [a for a in (parts[4] if len(parts) > 4 else "").split(",") if a]})
        elif line.startswith("AXIOM_AUDIT_STATUS\t"):
            status_line = line
    bad_ax = [r for r in rows if any(a not in ALLOWED_AXIOMS for a in r["axioms"])]
    status_checked = None
    if status_line:
        m = re.search(r"checked=(\d+)", status_line)
        if m:
            status_checked = int(m.group(1))
    count_ok = status_checked is None or status_checked == len(rows)
    return {
        "rows": rows,
        "violations": violations,
        "bad_axiom_rows": bad_ax,
        "status_line": status_line,
        "status_checked": status_checked,
        "row_count": len(rows),
        "checked_constants": len(rows),
        "theorems": sum(1 for r in rows if r["kind"] == "theorem"),
        "status": "pass" if (not violations and not bad_ax and status_line and "\tpass\t" in status_line and count_ok) else "fail",
    }


PRINT_AXIOMS_RE = re.compile(r"^'([^']+)' (depends on axioms: \[(.*?)\]|does not depend on any axioms)\s*$")


def public_theorem_names(rows: list[dict]) -> list[str]:
    names: list[str] = []
    seen: set[str] = set()
    for r in rows:
        if r["kind"] != "theorem":
            continue
        n = r["name"]
        if any(tag in n for tag in ("_proof_", "_private", ".match_", "._hyg", "._boxed", "_closed_", "._elab")):
            continue
        if n not in seen:
            seen.add(n)
            names.append(n)
    return sorted(names)


def run_print_axioms_probe(build_dir: Path, mods: list[str], names: list[str], timeout: int) -> dict:
    if not names:
        return {"requested": 0, "observed": 0, "missing": [], "violations": [], "status": "pass",
                "note": "no public theorems discovered"}
    imports = "\n".join(f"import {m}" for m in mods)
    body = "\n".join(f"#print axioms {n}" for n in names)
    probe = build_dir / "PrintAxiomsProbe.lean"
    probe.write_text(imports + "\n\n" + body + "\n", encoding="utf-8")
    rc, out = run(["lake", "env", "lean", str(probe)], LEAN_MATHLIB, {"LEAN_PATH": str(build_dir)}, timeout)
    observed: dict[str, list[str]] = {}
    violations: list[dict] = []
    lines = out.splitlines()
    i = 0
    while i < len(lines):
        m = re.match(r"^'([^']+)'\s+(.*)$", lines[i].strip())
        if not m:
            i += 1
            continue
        name = m.group(1)
        rest = m.group(2)
        while "does not depend" not in rest and "]" not in rest and i + 1 < len(lines):
            i += 1
            rest += " " + lines[i].strip()
        if "does not depend" in rest:
            observed[name] = []
        else:
            m2 = re.search(r"\[(.*?)\]", rest, re.S)
            if m2 is None:
                i += 1
                continue
            axs = [a.strip() for a in m2.group(1).replace("\n", " ").split(",") if a.strip()]
            observed[name] = axs
            if any(a not in ALLOWED_AXIOMS for a in axs):
                violations.append({"name": name, "axioms": axs})
        i += 1
    missing = [n for n in names if n not in observed]
    errors = [ln for ln in out.splitlines() if ": error" in ln or "error:" in ln]
    status = "pass" if rc == 0 and not missing and not violations else "fail"
    return {
        "requested": len(names),
        "observed": len(observed),
        "missing": missing[:30],
        "violations": violations[:30],
        "returncode": rc,
        "errors": errors[:20],
        "status": status,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json-out", type=Path, default=None, help="also write the JSON summary to this path")
    ap.add_argument("--timeout", type=int, default=600, help="per-command timeout seconds")
    ap.add_argument("--quiet", action="store_true", help="print only JSON, no human summary")
    args = ap.parse_args()

    lean_files = sorted(SCRIPT_DIR.rglob("*.lean"))
    mods = discover_modules()
    order, topo_problems = topo_order(mods)

    summary: dict = {
        "schema": "causal-fabric-lean-verification-v1",
        "generated_utc": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": rel(SCRIPT_DIR),
        "project": rel(LEAN_MATHLIB),
        "toolchain": TOOLCHAIN_PATHS[0].read_text(encoding="utf-8").strip() if TOOLCHAIN_PATHS[0].exists() else "unknown",
        "modules": sorted(mods),
        "static_scan": static_scan(lean_files),
        "topology": {"order": order, "problems": topo_problems, "status": "pass" if not topo_problems else "fail"},
        "compile": {"per_module": [], "all_ok": False},
        "integration": {},
        "axiom_audit": {},
        "print_axioms": {},
        "passed": False,
        "failures": [],
    }

    build_dir = Path(tempfile.mkdtemp(prefix="causal_fabric_lean_"))
    try:
        for mod in order:
            res = compile_module(mod, mods[mod], build_dir, args.timeout)
            summary["compile"]["per_module"].append(res)
        summary["compile"]["all_ok"] = all(r["returncode"] == 0 for r in summary["compile"]["per_module"])

        built = [m for m in order if next(r for r in summary["compile"]["per_module"] if r["module"] == m)["returncode"] == 0]

        # Integration.lean import completeness + compile status
        int_mod = "CausalFabric.Integration"
        int_res = next((r for r in summary["compile"]["per_module"] if r["module"] == int_mod), None)
        if int_res is None:
            summary["integration"] = {"present": False, "missing_imports": sorted(set(mods) - {int_mod}), "status": "fail"}
        else:
            int_file = mods[int_mod]
            int_imports = [imp for imp in parse_lean_imports(int_file) if imp.startswith("CausalFabric.")]
            other_mods = set(mods) - {int_mod}
            missing_int = sorted(other_mods - set(int_imports))
            int_out_lines = int_res.get("output_tail", [])
            int_audit_status = int_res.get("audit_status") or "not-reported"
            summary["integration"] = {
                "present": True,
                "file": rel(int_file),
                "imports": int_imports,
                "missing_imports": missing_int,
                "returncode": int_res["returncode"],
                "audit_status": int_audit_status,
                "audit_violations": int_res.get("audit_violations", [])[:10],
                "status": "pass" if (int_res["returncode"] == 0 and not missing_int and int_audit_status == "pass") else "fail",
            }

        # Exhaustive axiom audit over every built module (independent of Integration imports)
        if built:
            audit_file = write_audit_driver(build_dir, built)
            rc_audit, out_audit = run(["lake", "env", "lean", str(audit_file)], LEAN_MATHLIB,
                                      {"LEAN_PATH": str(build_dir)}, args.timeout)
            parsed = parse_audit_rows(out_audit)
            summary["axiom_audit"] = {
                "allowed": ALLOWED_AXIOMS,
                "driver_returncode": rc_audit,
                "status_line": parsed["status_line"],
                "checked_constants": parsed["checked_constants"],
                "status_checked": parsed["status_checked"],
                "row_count": parsed["row_count"],
                "theorems": parsed["theorems"],
                "violations": (parsed["violations"] + parsed["bad_axiom_rows"])[:50],
                "violation_count": len(parsed["violations"]) + len(parsed["bad_axiom_rows"]),
                "modules_imported": built,
                "status": "pass" if (rc_audit == 0 and parsed["status"] == "pass") else "fail",
            }
            names = public_theorem_names(parsed["rows"])
            summary["print_axioms"] = run_print_axioms_probe(build_dir, built, names, args.timeout)
        else:
            summary["axiom_audit"] = {"status": "fail", "violations": [{"detail": "no module compiled"}], "violation_count": 1}
            summary["print_axioms"] = {"status": "fail", "missing": [], "violations": []}
    finally:
        shutil.rmtree(build_dir, ignore_errors=True)

    # Aggregate failures
    fails: list[str] = []
    if summary["static_scan"]["status"] != "pass":
        fails.append("static_scan: forbidden token(s) found")
    if summary["topology"]["status"] != "pass":
        fails.append("topology: missing imports or dependency cycle")
    if not summary["compile"]["all_ok"]:
        bad = [r["module"] for r in summary["compile"]["per_module"] if r["returncode"] != 0]
        fails.append(f"compile: failed modules {bad}")
    if any(r.get("sorry_warning") for r in summary["compile"]["per_module"]):
        fails.append("compile: Lean reported a 'sorry' warning")
    if summary.get("integration", {}).get("status") != "pass":
        fails.append("integration: Integration.lean absent, failed, has missing imports, or reports audit failure")
    if summary.get("axiom_audit", {}).get("status") != "pass":
        fails.append("axiom_audit: non-standard axiom, custom axiom, unsafe constant, or audit driver failure")
    if summary.get("print_axioms", {}).get("status") != "pass":
        fails.append("print_axioms: #print axioms probe failed, missing names, or non-standard axioms")
    summary["failures"] = fails
    summary["passed"] = len(fails) == 0

    text = json.dumps(summary, indent=2, sort_keys=False)
    print(text)
    if args.json_out:
        args.json_out.write_text(text + "\n", encoding="utf-8")
    if not args.quiet:
        print("\n# summary: " + ("PASS" if summary["passed"] else "FAIL"), file=sys.stderr)
        for f in fails:
            print("# failure: " + f, file=sys.stderr)
    return 0 if summary["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
