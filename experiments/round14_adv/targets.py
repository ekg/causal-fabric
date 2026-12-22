"""Read-only provenance loading and comparison bookkeeping for lane C1.

Target lane artifacts are parsed as data only (JSON / TSV).  No target module is
imported anywhere in this package; ``ast_audit`` verifies that statically.
"""

from __future__ import annotations

import ast
import csv
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import core

LANES = (
    "org_formalism",
    "org_discovery",
    "panel_org",
    "bench",
    "perturbation",
    "reproduction",
    "sustained_org",
    "competitive_hunt",
    "competitive_org",
    "cybernetic",
)

LANE_LABEL = {
    "org_formalism": "A1",
    "org_discovery": "A2",
    "panel_org": "A3",
    "bench": "A4",
    "perturbation": "B1",
    "reproduction": "B2",
    "sustained_org": "B3",
    "competitive_hunt": "B3",
    "competitive_org": "B3",
    "cybernetic": "B4",
}

EXTRA_FILES = (
    "sources/round14_claims.tsv",
    "sources/round14_findings.md",
    "sources/round14_sources.md",
)

PRIOR_DATA_FILES = (
    "experiments/round13_closure_chemistry/data/results.json",
    "experiments/round12_cycle/data/results.json",
)


class Recorder:
    """Collects field-level crosschecks and verdicts."""

    VERDICTS = (
        "replicated",
        "replicated_with_qualification",
        "refuted",
        "underdetermined",
    )

    def __init__(self) -> None:
        self.records: List[Dict[str, Any]] = []

    def add(
        self,
        check_id: str,
        lane: str,
        target_path: str,
        reported: Any,
        computed: Any,
        verdict: Optional[str] = None,
        qualification: str = "",
        evidence: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        match = None
        if verdict is None:
            match = reported == computed
            verdict = "replicated" if match else "refuted"
        else:
            match = reported == computed
        if verdict not in self.VERDICTS:
            raise ValueError(f"invalid verdict {verdict!r}")
        rec = {
            "id": check_id,
            "lane": lane,
            "target_path": target_path,
            "reported": reported,
            "computed": computed,
            "match": match,
            "verdict": verdict,
            "qualification": qualification,
        }
        if evidence is not None:
            rec["evidence"] = evidence
        self.records.append(rec)
        return rec

    def summary(self) -> Dict[str, Any]:
        by_lane: Dict[str, Dict[str, Any]] = {}
        verdicts = {v: 0 for v in self.VERDICTS}
        mismatches = []
        for rec in self.records:
            lane = rec["lane"]
            b = by_lane.setdefault(
                lane,
                {
                    "checks": 0,
                    "matched": 0,
                    "mismatched": 0,
                    "verdicts": {v: 0 for v in self.VERDICTS},
                },
            )
            b["checks"] += 1
            if rec["match"]:
                b["matched"] += 1
            else:
                b["mismatched"] += 1
                mismatches.append(
                    {
                        "id": rec["id"],
                        "lane": lane,
                        "target_path": rec["target_path"],
                        "reported": rec["reported"],
                        "computed": rec["computed"],
                        "verdict": rec["verdict"],
                        "qualification": rec["qualification"],
                    }
                )
            b["verdicts"][rec["verdict"]] += 1
            verdicts[rec["verdict"]] += 1
        return {
            "checks_total": len(self.records),
            "matched_total": sum(1 for r in self.records if r["match"]),
            "mismatched_total": sum(1 for r in self.records if not r["match"]),
            "verdict_totals": verdicts,
            "by_lane": by_lane,
            "mismatches": mismatches,
        }


def load_targets(repo_root: Path) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for lane in LANES:
        base = repo_root / "experiments" / f"round14_{lane}"
        for fname in ("data/results.json", "claims.tsv", "manifest.json"):
            path = base / fname
            rel = os.path.relpath(path, repo_root)
            if not path.exists():
                out[rel] = {"exists": False}
                continue
            sha, size = core.sha256_file(str(path))
            entry: Dict[str, Any] = {
                "exists": True,
                "bytes": size,
                "sha256": sha,
            }
            if fname.endswith(".json"):
                entry["data"] = json.loads(path.read_text(encoding="utf-8"))
            elif fname.endswith(".tsv"):
                with path.open(newline="", encoding="utf-8") as fh:
                    entry["rows"] = list(csv.reader(fh, delimiter="\t"))
            out[rel] = entry
    for rel in EXTRA_FILES:
        path = repo_root / rel
        if path.exists():
            sha, size = core.sha256_file(str(path))
            out[rel] = {"exists": True, "bytes": size, "sha256": sha}
    for rel in PRIOR_DATA_FILES:
        path = repo_root / rel
        if path.exists():
            sha, size = core.sha256_file(str(path))
            out[rel] = {
                "exists": True,
                "bytes": size,
                "sha256": sha,
                "data": json.loads(path.read_text(encoding="utf-8")),
            }
    return out


def target_data(targets: Dict[str, Dict[str, Any]], lane: str, rel_name: str = "data/results.json") -> Dict[str, Any]:
    key = f"experiments/round14_{lane}/{rel_name}"
    if key not in targets or not targets[key].get("exists"):
        raise KeyError(key)
    return targets[key]["data"]


def target_claims(targets: Dict[str, Dict[str, Any]], lane: str) -> List[Dict[str, str]]:
    key = f"experiments/round14_{lane}/claims.tsv"
    rows = targets[key]["rows"]
    header = rows[0]
    return [dict(zip(header, r)) for r in rows[1:] if len(r) == len(header)]


def provenance_table(targets: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    out = {}
    for rel, info in targets.items():
        out[rel] = {
            "bytes": info.get("bytes"),
            "sha256": info.get("sha256"),
            "exists": info.get("exists"),
        }
    return out


def ast_audit(package_dir: Path) -> Dict[str, Any]:
    """Static AST audit: every import must be stdlib or experiments.round14_adv."""
    stdlib = set(getattr(sys, "stdlib_module_names", ()))
    allowed_experiments = {"experiments", "experiments.round14_adv"}
    files = sorted(package_dir.glob("*.py"))
    imports: List[Dict[str, Any]] = []
    violations: List[Dict[str, Any]] = []
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        rel = os.path.relpath(path, package_dir.parent.parent)
        for node in ast.walk(tree):
            names: List[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    # relative import inside this package
                    names = [f"experiments.round14_adv.{node.module or ''}".rstrip(".")]
                elif node.module:
                    names = [node.module]
            for name in names:
                top = name.split(".")[0]
                ok = (
                    top in stdlib
                    or name == "experiments"
                    or name.startswith("experiments.round14_adv")
                )
                entry = {"file": rel, "module": name, "line": getattr(node, "lineno", None), "allowed": ok}
                imports.append(entry)
                if not ok:
                    violations.append(entry)
    return {
        "files_audited": [os.path.relpath(p, package_dir.parent.parent) for p in files],
        "import_count": len(imports),
        "imports": imports,
        "violations": violations,
        "only_stdlib_and_self": len(violations) == 0,
    }
