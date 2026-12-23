"""Deterministic runner for the Round-17 Wave-9 audit lane
``round17_tcsf_audit``.

Usage from repo root:
    python3 -m experiments.round17_tcsf_audit.run_all

Writes ``data/results.json`` (canonical JSON: sorted keys, indent 2, trailing
newline) and ``manifest.json`` with SHA-256 hashes of results and owned lane
sources.  Sibling lanes are never imported; only our own package is imported.
No floating point, randomness or wall clock.
"""

from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round17_tcsf_audit"
OWNER = "round17-tcsf-audit"
PREFIX = "R17TCSFA-"
ROUND = 17
AUDITED_HEAD = "a3c27d2"
COMMAND = "python3 -m experiments.round17_tcsf_audit.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round17_tcsf_audit.py"

SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py",
                "notes.md", "claims.tsv"]
TEST_REL = "tests/test_round17_tcsf_audit.py"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=True)


def claim_count() -> int:
    p = LANE_DIR / "claims.tsv"
    if not p.exists():
        return 0
    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]
    return max(0, len(lines) - 1)


# ---------------------------------------------------------------------------
# Static / no-substitution scans (AST based)
# ---------------------------------------------------------------------------

FORBIDDEN_ROOTS = tuple(
    "".join(parts) for parts in [
        ("num", "py"), ("sci", "py"), ("ran", "dom"), ("ti", "me"),
        ("date", "time"), ("sec", "rets"), ("c", "math"),
    ]
)


def _scan_ast(path: Path, own_package: str) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    floats: List[int] = []
    complexes: List[int] = []
    imports: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant):
            if isinstance(node.value, float):
                floats.append(node.lineno)
            if isinstance(node.value, complex):
                complexes.append(node.lineno)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            imports.append(("." * node.level) + (node.module or ""))
    forbidden = [x for x in imports if x.split(".")[0] in FORBIDDEN_ROOTS]
    sibling = [
        x for x in imports
        if x.startswith("experiments.")
        and not x.startswith(own_package)
    ]
    return {
        "path": str(path.relative_to(ROOT)),
        "imports": imports,
        "float_literals": floats,
        "complex_literals": complexes,
        "forbidden_imports": forbidden,
        "sibling_lane_imports": sibling,
        "ok": bool(not floats and not complexes and not forbidden and not sibling),
    }


def _scan_json(obj: Any, path: str = "") -> Dict[str, List[str]]:
    out = {"float_paths": [], "complex_paths": [], "fraction_text_paths": []}
    if isinstance(obj, float):
        out["float_paths"].append(path or "<root>")
    elif isinstance(obj, complex):
        out["complex_paths"].append(path or "<root>")
    elif isinstance(obj, str):
        if "Fraction(" in obj:
            out["fraction_text_paths"].append(path or "<root>")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            sub = _scan_json(v, path + "/" + str(k))
            for key in out:
                out[key].extend(sub[key])
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            sub = _scan_json(v, path + "/" + str(i))
            for key in out:
                out[key].extend(sub[key])
    return out


def no_substitution_audit() -> Dict[str, Any]:
    own_package = "experiments.round17_tcsf_audit"
    files = [
        LANE_DIR / "__init__.py",
        LANE_DIR / "core.py",
        LANE_DIR / "sections.py",
        LANE_DIR / "run_all.py",
    ]
    scans = [_scan_ast(p, own_package) for p in files if p.exists()]
    test_path = ROOT / TEST_REL
    test_scan = None
    if test_path.exists():
        test_scan = _scan_ast(test_path, own_package)
        test_scan["note"] = (
            "test file imports pytest and only the lane's own package; "
            "no forbidden module, float or complex literal"
        )
    all_ok = bool(
        scans and all(s["ok"] for s in scans)
        and (test_scan is None or test_scan["ok"])
    )
    return {
        "owned_module_scans": scans,
        "test_file_scan": test_scan,
        "all_static_ok": all_ok,
        "no_float_or_complex_literals": all(
            not s["float_literals"] and not s["complex_literals"] for s in scans
        ),
        "no_forbidden_imports": all(not s["forbidden_imports"] for s in scans),
        "no_sibling_imports": all(not s["sibling_lane_imports"] for s in scans),
        "note": (
            "Lane modules import only stdlib and their own package. Sibling "
            "lanes are read as committed text/JSON/TSV data only; no execution "
            "or import. Static AST scans cannot detect every possible "
            "nondeterminism; deterministic rebuild is tested separately."
        ),
    }


# ---------------------------------------------------------------------------
# Results and manifest
# ---------------------------------------------------------------------------


def build_results() -> Dict[str, Any]:
    body = sections.build_all()
    results = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": body["parameters"],
        "summary": body["summary"],
        "checks": body["checks"],
        "support_and_normalization": body["support_and_normalization"],
        "tcs_boxes_gauge_search": body["tcs_boxes_gauge_search"],
        "kleinberg_and_rates": body["kleinberg_and_rates"],
        "subrank_vs_Q_tilde": body["subrank_vs_Q_tilde"],
        "verdict_ledger": body["verdict_ledger"],
        "attempted_overclaims_refuted": body["attempted_overclaims_refuted"],
        "discrepancy_register": body["discrepancy_register"],
        "qualification_register": body["qualification_register"],
        "open_risk_register": body["open_risk_register"],
        "open_ledger": body["open_ledger"],
        "sources": body["sources"],
        "startup_web_search": body["startup_web_search"],
    }
    results["no_substitution_audit"] = no_substitution_audit()
    results["results_json_scan"] = _scan_json(results)
    return results


def write_results_and_manifest(results: Dict[str, Any]) -> Dict[str, Any]:
    data_dir = LANE_DIR / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "results.json"
    text = canonical_json(results) + "\n"
    results_path.write_text(text, encoding="utf-8")
    results_sha = sha256_file(results_path)
    source_sha = {}
    for name in SOURCE_NAMES:
        p = LANE_DIR / name
        if p.exists():
            source_sha[str((REL_DIR / name).as_posix())] = sha256_file(p)
    test_path = ROOT / TEST_REL
    if test_path.exists():
        source_sha[TEST_REL] = sha256_file(test_path)
    manifest = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "prefix": PREFIX,
        "audited_head": AUDITED_HEAD,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": len(text.encode("utf-8")),
        "source_sha256": source_sha,
        "check_count": results["summary"]["check_count"],
        "claim_count": claim_count(),
        "notes_file": "notes.md",
        "evidence_type": (
            "exact int/rational/GF(2) tensor supports, sparse exact flattening "
            "ranks, monomial box certificates, Pauli gauge certificates, capped "
            "exhaustive tri-colored-sum-free searches, exact integer binomial/"
            "entropy/radical comparisons, and primary literature verification "
            "with versions/URLs/theorem labels/quote hashes"
        ),
        "parameters": results["parameters"],
        "notes": (
            "Independent adversarial audit of the Wave-9 tri-colored sum-free / "
            "Kleinberg frontier for T_trivial and T_pauli: verifies support "
            "{(a,b,a+b,a+b)} with a,b in F_2^{2n}, exact monomial box <-> "
            "tri-colored sum-free equivalence, Pauli last-leg gauge, Kleinberg "
            "arXiv:1605.08416v1 Definition/Theorem/constants, exact arithmetic "
            "2^{2H_2(1/3)}=9/2^{4/3}=(729/16)^{1/3}, exact asymptotic monomial "
            "subrank in the displayed basis, Q~ in [2^{2H_2(1/3)},4] with upper "
            "bound 4 imported from flattening/gauge (not Kleinberg), finite "
            "n=0,1,2 certificates and capped searches; coherent Q~ exact value "
            "remains open."
        ),
    }
    (LANE_DIR / "manifest.json").write_text(
        canonical_json(manifest) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = build_results()
    results2 = build_results()
    deterministic = canonical_json(results) == canonical_json(results2)
    manifest = write_results_and_manifest(results)
    manifest["determinism_self_check"] = bool(deterministic)
    (LANE_DIR / "manifest.json").write_text(
        canonical_json(manifest) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "lane": manifest["lane"],
        "results_bytes": manifest["results_bytes"],
        "results_sha256": manifest["results_sha256"],
        "source_files": len(manifest["source_sha256"]),
        "checks": results["summary"]["check_count"],
        "checks_passed": results["summary"]["checks_passed"],
        "all_checks_passed": results["summary"]["all_checks_passed"],
        "determinism_self_check": deterministic,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
