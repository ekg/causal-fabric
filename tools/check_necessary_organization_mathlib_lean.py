#!/usr/bin/env python3
"""Checker for the pinned Mathlib-backed `NecessaryOrganizationMathlib` project.

Run from repository root:
    python3 tools/check_necessary_organization_mathlib_lean.py [--json]

Checks:
  1. lakefile.toml/lean-toolchain/lake-manifest.json pin Mathlib to the same
     git revision and declare the umbrella library/default target.
  2. Umbrella imports all expected modules.
  3. Forbidden tokens (`sorry`, `admit`, `native_decide`, `unsafe`, `axiom`)
     absent from stripped source; local import graph acyclic.
  4. `lake build` succeeds.
  5. Every public theorem is probed with `#check` and `#print axioms`; no
     sorryAx; axioms within `{propext, Classical.choice, Quot.sound}`.
  6. `necessary_organization_mathlib/{claims.tsv,theorem_map.tsv,notes.md}`
     exist, cover every declaration, and satisfy schema/status/owner checks.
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
PROJECT = ROOT / "proofs" / "lean_mathlib"
LIB = PROJECT / "NecessaryOrganizationMathlib"
UMBRELLA = PROJECT / "NecessaryOrganizationMathlib.lean"
LAKEFILE = PROJECT / "lakefile.toml"
MANIFEST = PROJECT / "lake-manifest.json"
TOOLCHAIN = PROJECT / "lean-toolchain"
META = PROJECT / "necessary_organization_mathlib"
CLAIMS = META / "claims.tsv"
CLAIMS_ROUND24 = META / "claims_round24.tsv"
THEOREM_MAP = META / "theorem_map.tsv"
NOTES = META / "notes.md"
PINNED_REV = "58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf"
EXPECTED_MODULES = [
    "Basic", "Projective", "HalfIntegral", "JointLaw", "DagEquivalence",
    "MultiInterface", "MDS", "HypergraphMDS", "ConstantsForbiddenGeneral", "ProductForm", "Round23", "Round23Model", "Round23Linear", "CausalEvent", "CausalDelay", "CausalGraph", "CausalMemory", "CausalSpatial", "CausalRegularization", "CausalCommitment", "CausalCadenceBridge", "CausalBinaryCode",
]
ALLOWED_STATUSES = {
    "proved", "independently reproduced", "numerically supported",
    "conjectural", "refuted",
}
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
FORBIDDEN = ["sorry", "admit", "native_decide", "unsafe", "axiom"]
CLAIM_COLUMNS = [
    "id", "claim", "status", "evidence", "source", "assumptions",
    "strongest_objection", "owner", "round",
]


def _strip_comments(text: str) -> str:
    text = re.sub(r"/-.*?-/", "", text, flags=re.S)
    text = re.sub(r"--[^\n]*", "", text)
    return text


def declared_theorems() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for path in sorted(LIB.glob("*.lean")):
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
                elif not m.group(1) and ns:
                    ns.pop()
                continue
            m = re.match(r"theorem\s+([A-Za-z0-9_'.?]+)", line)
            if m and not line.startswith("private "):
                names.append(".".join(ns + [m.group(1)]))
        out[path.stem] = names
    return out


def _run(cmd: list[str], cwd: Path = PROJECT, timeout: int = 1200):
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, timeout=timeout)


def check() -> tuple[bool, list[dict[str, object]], dict[str, object]]:
    results: list[dict[str, object]] = []
    details: dict[str, object] = {}

    def add(name: str, passed: bool, detail: str):
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    # 1. pinning and umbrella
    lake_text = LAKEFILE.read_text(encoding="utf-8")
    manifest_text = MANIFEST.read_text(encoding="utf-8") if MANIFEST.exists() else ""
    toolchain = TOOLCHAIN.read_text(encoding="utf-8").strip() if TOOLCHAIN.exists() else ""
    pin_ok = (
        PINNED_REV in lake_text
        and PINNED_REV in manifest_text
        and "github.com/leanprover-community/mathlib4" in lake_text
        and "github.com/leanprover-community/mathlib4" in manifest_text
        and toolchain == "leanprover/lean4:v4.37.1"
        and re.search(r'name\s*=\s*"NecessaryOrganizationMathlib"', lake_text) is not None
        and re.search(r'defaultTargets\s*=\s*\[[^\]]*"NecessaryOrganizationMathlib"', lake_text) is not None
    )
    add("pinned_mathlib_and_target", pin_ok,
        "Mathlib git rev/toolchain/target pinned consistently" if pin_ok
        else "lakefile/manifest/toolchain pin mismatch")
    umbrella = _strip_comments(UMBRELLA.read_text(encoding="utf-8"))
    imports = re.findall(r"^import\s+(\S+)", umbrella, flags=re.M)
    expected = [f"NecessaryOrganizationMathlib.{m}" for m in EXPECTED_MODULES]
    umb_ok = set(imports) == set(expected)
    add("umbrella_imports", umb_ok,
        "umbrella imports all twenty-two modules" if umb_ok else f"umbrella imports {imports}")

    # 2. forbidden tokens and local import graph
    forbidden_hits: list[str] = []
    import_graph: dict[str, set[str]] = {}
    for path in [UMBRELLA] + sorted(LIB.glob("*.lean")):
        raw = path.read_text(encoding="utf-8")
        source = _strip_comments(raw)
        for token in FORBIDDEN:
            if token in source:
                forbidden_hits.append(f"{path.name}:{token}")
        mod = "NecessaryOrganizationMathlib" if path == UMBRELLA else f"NecessaryOrganizationMathlib.{path.stem}"
        found = re.findall(r"^import\s+(\S+)", source, flags=re.M)
        local = {imp for imp in found if imp.startswith("NecessaryOrganizationMathlib")}
        for imp in local:
            if imp not in expected:
                forbidden_hits.append(f"{path.name}:unknown-local-import:{imp}")
        import_graph[mod] = local
    add("forbidden_tokens", not forbidden_hits,
        "no forbidden proof tokens in Mathlib-backed sources" if not forbidden_hits else "; ".join(forbidden_hits))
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
    add("local_import_graph_acyclic", acyclic,
        "local import graph is acyclic" if acyclic else "cycle in local import graph")

    # 3. build
    build = _run(["lake", "build"])
    build_out = build.stdout + build.stderr
    build_ok = build.returncode == 0 and "error" not in build_out.lower()
    add("lake_build", build_ok,
        "lake build completed for all Mathlib-backed modules" if build_ok else build_out[-3000:])
    details["build_stdout_tail"] = build.stdout[-1000:]

    # 4. public theorem probe and axioms
    by_mod = declared_theorems()
    theorem_names = [n for names in by_mod.values() for n in names]
    details["theorem_count"] = len(theorem_names)
    details["theorems_by_module"] = by_mod
    expected_core = {
        "NecessaryOrganizationMathlib.Projective.projectiveFamily_exists",
        "NecessaryOrganizationMathlib.HalfIntegral.extreme_point_half_integral",
        "NecessaryOrganizationMathlib.HalfIntegral.fractional_half_integral_rounding",
        "NecessaryOrganizationMathlib.JointLaw.weighted_joint_encoding_law_unconditional",
        "NecessaryOrganizationMathlib.JointLaw.clique_threshold_unconditional",
        "NecessaryOrganizationMathlib.MDS.mds_linear_injective",
        "NecessaryOrganizationMathlib.HypergraphMDS.mds_block_construction",
        "NecessaryOrganizationMathlib.HypergraphMDS.hypergraph_collapse_asymptotic",
        "NecessaryOrganizationMathlib.DagEquivalence.dag_program_iff_partition",
        "NecessaryOrganizationMathlib.MultiInterface.multi_interface_tables_iff",
        "NecessaryOrganizationMathlib.MultiInterface.multi_interface_cost_product",
        "NecessaryOrganizationMathlib.ConstantsForbiddenGeneral.constants_forbidden_general",
        "NecessaryOrganizationMathlib.ConstantsForbiddenGeneral.constants_forbidden_uniform_threshold",
        "NecessaryOrganizationMathlib.ProductForm.joint_beats_coordinatewise_k4_t2",
        "NecessaryOrganizationMathlib.Round23.distributed_xor_card_lower",
        "NecessaryOrganizationMathlib.Round23.distributed_xor_cost_lower",
        "NecessaryOrganizationMathlib.Round23.common_source_xor_upper",
        "NecessaryOrganizationMathlib.Round23Model.coverage_iff",
        "NecessaryOrganizationMathlib.Round23Model.single_demand_disjoint_lower",
        "NecessaryOrganizationMathlib.Round23Model.single_demand_disjoint_upper",
        "NecessaryOrganizationMathlib.Round23Linear.ingleton_subspaces",
        "NecessaryOrganizationMathlib.Round23Linear.linear_separation_lower",
        "NecessaryOrganizationMathlib.Round23Linear.linear_profile_reduction",
        "NecessaryOrganizationMathlib.CausalEvent.maximal_frontier_antichain",
        "NecessaryOrganizationMathlib.CausalEvent.boundary_sources_not_antichain_example",
        "NecessaryOrganizationMathlib.CausalEvent.local_execution_no_self_return",
        "NecessaryOrganizationMathlib.CausalEvent.refinement_preserves_reach",
        "NecessaryOrganizationMathlib.CausalEvent.residual_equiv_trans",
        "NecessaryOrganizationMathlib.CausalDelay.collision_horizon_bound",
        "NecessaryOrganizationMathlib.CausalDelay.collision_limit_bound",
        "NecessaryOrganizationMathlib.CausalDelay.collision_upper_bound",
        "NecessaryOrganizationMathlib.CausalGraph.weighted_collision_limit_bound",
        "NecessaryOrganizationMathlib.CausalGraph.weighted_collision_upper_bound",
        "NecessaryOrganizationMathlib.CausalGraph.fractional_chromatic_necessary_bound",
        "NecessaryOrganizationMathlib.CausalMemory.distinct_residuals_need_states",
        "NecessaryOrganizationMathlib.CausalMemory.few_states_collide",
        "NecessaryOrganizationMathlib.CausalSpatial.lineDist_triangle",
        "NecessaryOrganizationMathlib.CausalSpatial.path_order_reach_iff",
        "NecessaryOrganizationMathlib.CausalRegularization.burstRate_antitone",
        "NecessaryOrganizationMathlib.CausalRegularization.exists_burstRate_le",
        "NecessaryOrganizationMathlib.CausalRegularization.burstStateRate_persistent_gap",
        "NecessaryOrganizationMathlib.CausalCommitment.runN_passCount",
        "NecessaryOrganizationMathlib.CausalCommitment.commitment_pass_strict",
        "NecessaryOrganizationMathlib.CausalCadenceBridge.cadence_iterated_pass",
        "NecessaryOrganizationMathlib.CausalCadenceBridge.message_flow_not_reversed",
        "NecessaryOrganizationMathlib.CausalCadenceBridge.path_layering_strict_order",
        "NecessaryOrganizationMathlib.CausalBinaryCode.binary_assignment_disjoint",
        "NecessaryOrganizationMathlib.CausalBinaryCode.positions_lengths",
    }
    missing_core = sorted(expected_core - set(theorem_names))
    if build_ok:
        lines: list[str] = ["import NecessaryOrganizationMathlib", ""]
        for name in theorem_names:
            lines.append(f"#check @{name}")
        lines.append("")
        for name in theorem_names:
            lines.append(f"#print axioms {name}")
        probe_text = "\n".join(lines) + "\n"
        with tempfile.TemporaryDirectory() as td:
            probe = Path(td) / "MathlibProbe.lean"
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
        probe_ok = (
            proc.returncode == 0 and not missing and not bad_axioms and no_sorry
            and not missing_core
        )
        detail = "all public theorems probed; core theorem targets present; axiom footprint within allowed set"
        if not probe_ok:
            detail = (f"rc={proc.returncode}; missing={missing[:5]}; missing_core={missing_core[:5]}; "
                      f"bad_axioms={bad_axioms[:5]}; no_sorry={no_sorry}")
        add("theorem_probe_and_axioms", probe_ok, detail)
        details["probe_output_tail"] = pout[-1200:]
    else:
        add("theorem_probe_and_axioms", False, "build failed; probe skipped")

    # 5. metadata coverage/schema
    tm_ok = THEOREM_MAP.exists() and NOTES.exists() and CLAIMS.exists()
    tm_text = THEOREM_MAP.read_text(encoding="utf-8") if THEOREM_MAP.exists() else ""
    missing_tm = [n for n in theorem_names if n not in tm_text]
    tm_rows: list[dict[str, str]] = []
    if THEOREM_MAP.exists():
        with THEOREM_MAP.open(newline="", encoding="utf-8") as f:
            tm_rows = list(csv.DictReader(f, delimiter="\t"))
    tm_schema_ok = set(tm_rows[0].keys()) == {
        "assignment", "manuscript_source", "lean_module", "lean_declarations", "status", "notes"
    } if tm_rows else False
    add("theorem_map_coverage", tm_ok and tm_schema_ok and not missing_tm,
        "theorem_map.tsv schema and full declaration coverage"
        if tm_ok and tm_schema_ok and not missing_tm
        else f"missing={missing_tm[:8]} schema_ok={tm_schema_ok}")

    claims_ok = False
    claims_detail = "claims.tsv missing"
    if CLAIMS.exists():
        with CLAIMS.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f, delimiter="\t")
            fieldnames = reader.fieldnames
            rows = list(reader)
        errs: list[str] = []
        if CLAIMS_ROUND24.exists():
            with CLAIMS_ROUND24.open(newline="", encoding="utf-8") as f:
                r2 = csv.DictReader(f, delimiter="\t")
                if r2.fieldnames != fieldnames:
                    errs.append("round24_headermismatch")
                rows.extend(list(r2))
        ids = [r["id"].strip() for r in rows]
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
            if r["owner"].strip() != "necessary-organization-mathlib":
                errs.append(f"{r['id']}:owner")
            if r["round"].strip() not in {"22", "23", "24"}:
                errs.append(f"{r['id']}:round")
        claims_ok = not errs
        claims_detail = "claims.tsv schema/ids/statuses/owner/round valid" if claims_ok else "; ".join(errs[:8])
    add("claims_schema", claims_ok, claims_detail)

    # 6. declaration-to-claim correspondence
    corr_errors: list[str] = []
    if CLAIMS.exists() and THEOREM_MAP.exists():
        tm_by_id = {r.get("assignment", "").strip(): r for r in tm_rows}
        with CLAIMS.open(newline="", encoding="utf-8") as f:
            c_rows = list(csv.DictReader(f, delimiter="\t"))
        if CLAIMS_ROUND24.exists():
            with CLAIMS_ROUND24.open(newline="", encoding="utf-8") as f:
                c_rows.extend(list(csv.DictReader(f, delimiter="\t")))
        for r in c_rows:
            cid = r.get("id", "").strip()
            tr = tm_by_id.get(cid)
            if tr is None:
                corr_errors.append(f"{cid}:missing_theorem_map_row")
                continue
            decls = [d.strip() for d in tr.get("lean_declarations", "").split(";") if d.strip()]
            for d in decls:
                if d not in theorem_names:
                    corr_errors.append(f"{cid}:unknown_declaration:{d}")
            if tr.get("status", "").strip() != r.get("status", "").strip():
                corr_errors.append(f"{cid}:status_mismatch")
        mapped = set()
        for tr in tm_rows:
            mapped.update(d.strip() for d in tr.get("lean_declarations", "").split(";") if d.strip())
        for n in theorem_names:
            if n not in mapped:
                corr_errors.append(f"unmapped:{n}")
    add("declaration_claim_correspondence", not corr_errors,
        "claims and theorem_map declarations correspond" if not corr_errors else "; ".join(corr_errors[:10]))

    overall = all(r["passed"] for r in results)
    details["checks"] = len(results)
    details["passed"] = sum(1 for r in results if r["passed"])
    return overall, results, details


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    ok, results, details = check()
    out = {"overall": "PASS" if ok else "FAIL", "checks": results, **details}
    if args.json:
        print(json.dumps(out, indent=2, sort_keys=True))
    else:
        for r in results:
            print(("PASS" if r["passed"] else "FAIL"), r["name"], "-", r["detail"])
        print("overall=%s (%s/%s checks)" % (out["overall"], details["passed"], details["checks"]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
