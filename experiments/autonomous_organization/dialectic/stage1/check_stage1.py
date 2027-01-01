#!/usr/bin/env python3
"""Cwd-independent contract checker for Autonomous Organization Dialectic Stage 1.

Verifies required docs/code/data/visualizations, manifest hashes and coverage
(with claim_sha256 + claim_count), preservation of all prior tracked files
against git baseline 5277dc49 (only AO Dialectic Stage-1 paths, the exact
stage-1 discovery note, and operator-authorized additive Spontaneous
Organization successor paths may be new/changed; prior frozen files remain
byte-identical, and successor files are not part of the Stage-1 manifest/
results), verifier PASS with tamper floor, pytest, visualize.py --check, and
Lean compile + axiom audit.
"""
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
from typing import Any, Dict, List, Tuple


def _find_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / ".git").exists():
            return parent
    raise RuntimeError("repository root (.git) not found")


ROOT = _find_root()
BASE = ROOT / "experiments" / "autonomous_organization"
S1 = BASE / "dialectic" / "stage1"
NOTES = ROOT / "notes" / "autonomous_organization" / "dialectic" / "stage1"
VIZ = NOTES / "visualizations"
DATA = S1 / "data"
LEAN = S1 / "AutonomousDialecticStage1.lean"
MANIFEST = S1 / "manifest.json"
BASELINE = "5277dc49"
RUN_ID = "d-20261231T092855-86b69918"
DISCOVERY_REL = f".pi/dialectic/runs/{RUN_ID}/discoveries/stage-1.md"
DISCOVERY = ROOT / DISCOVERY_REL
AGENDA = "AUTONOMOUS_ORGANIZATION_AGENDA.md"
# Baseline 5277dc49 frozen prior trees/root claims remain byte-identical.
# Allowed prefixes cover the AO Dialectic Stage-1 trees plus the additive
# Spontaneous Organization successor paths authorized by the 2026-12-31
# operator directive and OPERATOR_ACCEPTANCE_20261231.md. None of these paths
# existed at baseline 5277dc49; every other tracked or .pi path change remains
# a preservation failure. Successor files are additive artifacts outside the
# Stage-1 manifest/results and are not verified as Stage-1 deliverables here.
ALLOWED_PREFIXES = (
    "experiments/autonomous_organization/dialectic/",
    "notes/autonomous_organization/dialectic/",
    "experiments/spontaneous_organization/",
    "notes/spontaneous_organization/",
)
# The mandatory stage-1 discovery note is tracked in the stage commit and must
# be allowed exactly; every other .pi change remains a preservation failure.
# SPONTANEOUS_ORGANIZATION_PROGRAM.md is the exact additive successor program
# brief authorized by the operator. manuscript_spontaneous_organization.md is
# the optionally allowed future exact living-doc path (absent today; also
# outside the Stage-1 manifest/results). All other root/frozen path changes
# remain rejected.
ALLOWED_EXACT_PATHS = (
    DISCOVERY_REL,
    "SPONTANEOUS_ORGANIZATION_PROGRAM.md",
    "manuscript_spontaneous_organization.md",
)


def _path_allowed(rel: str) -> bool:
    return rel in ALLOWED_EXACT_PATHS or rel.startswith(ALLOWED_PREFIXES)

REQUIRED_DOCS = tuple(
    f"notes/autonomous_organization/dialectic/stage1/{name}"
    for name in (
        "orientation.md",
        "report.md",
        "STATUS.md",
        "ASSUMPTIONS.md",
        "dispositions.md",
        "evidence_record.md",
        "claims.tsv",
        "theorem_map.tsv",
        "discoveries.md",
    )
)
REQUIRED_CODE = tuple(
    f"experiments/autonomous_organization/dialectic/stage1/{name}"
    for name in (
        "generational_organization.py",
        "resource_condensation.py",
        "adaptive_topology_organization.py",
        "cross_family.py",
        "AutonomousDialecticStage1.lean",
        "run_all.py",
        "verifier.py",
        "visualize.py",
        "check_stage1.py",
        "test_stage1_contract.py",
    )
)
REQUIRED_DATA = (
    "experiments/autonomous_organization/dialectic/stage1/data/raw.json",
    "experiments/autonomous_organization/dialectic/stage1/data/results.json",
)
FIGURES = (
    "generational_growth.svg",
    "family_comparison.svg",
    "rule_scale_boundaries.svg",
)
VIZ_FILES = tuple(
    f"notes/autonomous_organization/dialectic/stage1/visualizations/{name}"
    for name in (*FIGURES, "metadata.json")
)
LEAN_THEOREMS = (
    "first_writer_necessity",
    "autonomous_accumulation_lower_bound",
    "combined_structure_growth_lower_bound",
    "condensation_priming_lower_bound",
    "adaptive_topology_spanning_lower_bound",
)
LEAN_STATEMENT_TOKENS = {
    "first_writer_necessity": (
        "∃ e ∈ word, e.write = i",
    ),
    "autonomous_accumulation_lower_bound": (
        "(activeSites active y \\ activeSites active x).card ≤ word.length",
    ),
    "combined_structure_growth_lower_bound": (
        "((structureSites p q y) \\ (structureSites p q x)).card ≤ word.length",
    ),
    "condensation_priming_lower_bound": (
        "∀ e ∈ word, CondAdmissible e",
        "k + 1 ≤ word.length",
        "1 ≤ k",
    ),
    "adaptive_topology_spanning_lower_bound": (
        "nodeActive edgeActive : Fin nsites → Q → Bool",
        "activeSitesIdx nodeActive x",
        "edgeActive i (x i)",
        "2 * (Nnodes.card - 1) ≤ word.length",
    ),
}
LEAN_WITNESS_THEOREMS = (
    "constantCatEvent_not_admissible",
    "cond_run_witness",
    "cond_disrupt_run_witness",
    "cond_admissible_witness",
    "cond_init_witness",
    "cond_structure_count",
    "cond_rule_examples",
    "condensation_witness_lower_bound",
    "ada_run_witness",
    "ada_hpartition",
    "ada_hinitNode",
    "ada_hinitEdge",
    "ada_hfinalNodes",
    "ada_hfinalEdges",
    "adaptive_witness_lower_bound",
    "ada_witness_counts",
)
LEAN_WITNESS_TOKENS = {
    "constantCatEvent_not_admissible": (
        "¬ CondAdmissible",
        "rule := fun _ _ => some CAT",
    ),
    "cond_run_witness": ("runLocal condInit condWord = some condFinal",),
    "cond_disrupt_run_witness": ("runLocal condInit [d5] = some condInit",),
    "cond_admissible_witness": ("∀ e ∈ condWord, CondAdmissible e",),
    "cond_init_witness": ("∀ i, condInit i = VAC ∨ condInit i = RAW",),
    "cond_structure_count": ("(activeSites isStructureVal condFinal).card = 3",),
    "cond_rule_examples": (
        "condRule .disrupt [RAW, CAT] DOUBLE = some VAC",
        "condRule (.gather 2) [RAW, RAW] VAC = some DOUBLE",
        "condRule (.condense 2) [RAW, RAW] DOUBLE = some CAT",
        "condRule .growCatalyst [RAW, CAT] RAW = some CAT",
        "condRule .organize [ROLE, VAC] DOUBLE = some ROLE",
    ),
    "condensation_witness_lower_bound": ("3 + 1 ≤ condWord.length",),
    "ada_run_witness": ("runLocal adaInit adaWord = some adaFinal",),
    "ada_hpartition": ("Disjoint adaNnodes adaNedges",),
    "ada_hinitNode": ("(activeSitesIdx adaNodeActive adaInit).card ≤ 1",),
    "ada_hinitEdge": ("∀ i, adaEdgeActive i (adaInit i) = false",),
    "ada_hfinalNodes": ("∀ i ∈ adaNnodes, adaNodeActive i (adaFinal i) = true",),
    "ada_hfinalEdges": (
        "adaNnodes.card - 1 ≤ (adaNedges.filter (fun i => adaEdgeActive i (adaFinal i) = true)).card",
    ),
    "adaptive_witness_lower_bound": (
        "2 * (adaNnodes.card - 1) ≤ adaWord.length",
    ),
    "ada_witness_counts": (
        "adaNnodes.card = 4",
        "(adaNedges.filter (fun i => adaEdgeActive i (adaFinal i) = true)).card = 3",
        "adaWord.length = 6",
    ),
}
LEAN_REQUIRED_DEFINITIONS = {
    "CondRuleTag": (
        "inductive CondRuleTag",
        "gather (threshold : Nat)",
        "condense (threshold : Nat)",
        "growCatalyst",
        "organize",
        "disrupt",
    ),
    "condRule": ("def condRule",),
    "CondAdmissible": (
        "def CondAdmissible",
        "∃ tag : CondRuleTag, e.rule = condRule tag",
    ),
    "activeSitesIdx": ("def activeSitesIdx",),
    "siteStructureSites": ("def siteStructureSites",),
}
LEAN_THEOREM_FORBIDDEN_TOKENS = {
    "condensation_priming_lower_bound": (
        "hstep",
        "primed : Q → Bool",
        "isStruct primed",
    ),
    "adaptive_topology_spanning_lower_bound": (
        "hpredDisj",
        "nodeActive edgeActive : Q → Bool",
    ),
}
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
MIN_TAMPER_PROBES = 1252
MIN_TAMPER_CATEGORIES = 16
RAW_SCHEMA = "autonomous_dialectic_stage1_v1"
RESULTS_SCHEMA = "autonomous_dialectic_stage1_results_v1"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _run(cmd: List[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(cmd),
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
    )


def _git(args: List[str]) -> subprocess.CompletedProcess:
    return _run(["git", *args], cwd=ROOT)


# ---------------------------------------------------------------------------
# Required artifacts and document contents
# ---------------------------------------------------------------------------

def check_required(errors: List[str]) -> None:
    for rel in REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA + VIZ_FILES:
        if not (ROOT / rel).exists():
            errors.append(f"missing_required:{rel}")
    if not (ROOT / AGENDA).exists():
        errors.append("agenda_missing")

    if (DATA / "raw.json").exists():
        try:
            raw_schema = json.loads((DATA / "raw.json").read_text()).get("schema")
        except Exception as exc:
            errors.append(f"raw_parse:{exc}")
        else:
            if raw_schema != RAW_SCHEMA:
                errors.append(f"raw_schema_mismatch:{raw_schema}")
    if (DATA / "results.json").exists():
        try:
            results_schema = json.loads((DATA / "results.json").read_text()).get("schema")
        except Exception as exc:
            errors.append(f"results_parse:{exc}")
        else:
            if results_schema != RESULTS_SCHEMA:
                errors.append(f"results_schema_mismatch:{results_schema}")

    # Non-empty core narrative docs.
    for rel in REQUIRED_DOCS:
        p = ROOT / rel
        if not p.exists():
            continue
        if rel.endswith(".md") and len(p.read_text().strip()) < 40:
            errors.append(f"doc_too_short:{rel}")

    claims_path = NOTES / "claims.tsv"
    if claims_path.exists():
        try:
            with claims_path.open() as fh:
                rows = list(csv.DictReader(fh, delimiter="\t"))
        except Exception as exc:
            errors.append(f"claims_parse:{exc}")
        else:
            if not rows:
                errors.append("claims_empty")
            for idx, row in enumerate(rows, 1):
                for col in ("id", "status", "claim"):
                    if not (row.get(col) or "").strip():
                        errors.append(f"claims_row_missing_field:{idx}:{col}")

    theorem_map = NOTES / "theorem_map.tsv"
    if theorem_map.exists():
        txt = theorem_map.read_text()
        for thm in LEAN_THEOREMS:
            if thm not in txt:
                errors.append(f"theorem_map_missing:{thm}")

    orientation = NOTES / "orientation.md"
    if orientation.exists():
        txt = orientation.read_text()
        if "DIRECTION.md" not in txt:
            errors.append("orientation_missing_direction_citation")
        # AGENTS.md orientation requires a five-point record (numbered list).
        for marker in ("1.", "2.", "3.", "4.", "5."):
            if marker not in txt:
                errors.append(f"orientation_missing_point:{marker}")

    # Discovery note: existence, headings, and non-empty sections.
    if not DISCOVERY.exists():
        errors.append("discovery_note_missing")
    else:
        txt = DISCOVERY.read_text()
        headings = ("## Findings", "## Surprises", "## Open questions")
        positions: Dict[str, int] = {}
        for h in headings:
            idx = txt.find(h)
            if idx < 0:
                errors.append(f"discovery_note_missing_heading:{h}")
            else:
                positions[h] = idx
        present = [h for h in headings if h in positions]
        for i, h in enumerate(present):
            start = positions[h] + len(h)
            end = (
                positions[present[i + 1]]
                if i + 1 < len(present)
                else len(txt)
            )
            body = txt[start:end].strip()
            if not body:
                errors.append(f"discovery_note_empty_section:{h}")


# ---------------------------------------------------------------------------
# Manifest hashes and coverage
# ---------------------------------------------------------------------------

def check_manifest(errors: List[str]) -> None:
    if not MANIFEST.exists():
        errors.append("manifest_missing")
        return
    try:
        man = json.loads(MANIFEST.read_text())
    except Exception as exc:
        errors.append(f"manifest_parse:{exc}")
        return
    if not isinstance(man, dict):
        errors.append("manifest_not_object")
        return

    maps: Dict[str, Dict[str, Any]] = {}
    for key, value in man.items():
        if key in ("file_hashes", "data_files", "visualization_hashes") or (
            (key.endswith("_hashes") or key.endswith("_sha256")) and isinstance(value, dict)
        ):
            if isinstance(value, dict):
                maps[key] = value
    all_hashed = {rel for mapping in maps.values() for rel in mapping}
    for key, mapping in maps.items():
        for rel, expected in mapping.items():
            p = ROOT / rel
            if not p.exists():
                errors.append(f"manifest_missing:{key}:{rel}")
            elif _sha(p) != str(expected).lower():
                errors.append(f"manifest_hash_mismatch:{key}:{rel}")

    required = list(REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA + VIZ_FILES)
    required.append(AGENDA)
    missing = [rel for rel in required if rel not in all_hashed]
    if missing:
        errors.append(f"manifest_coverage_missing:{missing[:12]}")

    claims_path = NOTES / "claims.tsv"
    if not claims_path.exists():
        errors.append("manifest_claims_missing")
        return
    claim_sha = man.get("claim_sha256")
    if not claim_sha:
        errors.append("manifest_claim_sha256_missing")
    elif str(claim_sha).lower() != _sha(claims_path):
        errors.append("manifest_claim_sha256_mismatch")
    try:
        claim_count = len(list(csv.DictReader(claims_path.open(), delimiter="\t")))
    except Exception as exc:
        errors.append(f"manifest_claim_count_parse:{exc}")
        claim_count = None
    if "claim_count" not in man:
        errors.append("manifest_claim_count_missing")
    elif claim_count is not None and man.get("claim_count") != claim_count:
        errors.append("manifest_claim_count_mismatch")
    if man.get("baseline") != BASELINE:
        errors.append(f"manifest_baseline_mismatch:{man.get('baseline')}")
    if man.get("run_id") != RUN_ID:
        errors.append(f"manifest_run_id_mismatch:{man.get('run_id')}")
    if man.get("stage") != "autonomous_organization_dialectic_stage1":
        errors.append(f"manifest_stage_mismatch:{man.get('stage')}")
    if list(man.get("theorems", [])) != list(LEAN_THEOREMS):
        errors.append(f"manifest_theorems_mismatch:{man.get('theorems')}")
    floor = man.get("verifier_tamper_floor")
    if not isinstance(floor, dict):
        errors.append("manifest_verifier_tamper_floor_missing")
    else:
        total_floor = floor.get("total")
        cat_floor = floor.get("categories")
        if not isinstance(total_floor, int) or total_floor < MIN_TAMPER_PROBES:
            errors.append(f"manifest_verifier_tamper_total_floor:{total_floor}")
        if not isinstance(cat_floor, int) or cat_floor < MIN_TAMPER_CATEGORIES:
            errors.append(f"manifest_verifier_tamper_category_floor:{cat_floor}")


# ---------------------------------------------------------------------------
# Preservation of prior tracked files against baseline
# ---------------------------------------------------------------------------

def _preservation_errors(diff_stdout: str, status_stdout: str) -> List[str]:
    """Pure preservation-allowlist check over git diff/status output."""
    errors: List[str] = []
    for line in diff_stdout.strip().splitlines():
        rel = line.strip()
        if not rel:
            continue
        if not _path_allowed(rel):
            errors.append(f"prior_tracked_changed:{rel}")
    for line in status_stdout.splitlines():
        if not line.strip():
            continue
        rel = line[3:].strip() if len(line) > 3 else line.strip()
        if " -> " in rel:
            rel = rel.split(" -> ", 1)[1].strip()
        rel = rel.strip('"')
        if not _path_allowed(rel):
            errors.append(f"unexpected_new_or_changed:{rel}")
    return errors


def check_preservation(errors: List[str]) -> None:
    verify = _git(["rev-parse", "--verify", f"{BASELINE}^{{commit}}"])
    if verify.returncode != 0:
        errors.append("baseline_commit_missing")
        return
    diff = _git(["diff", "--name-only", BASELINE])
    status = _git(["status", "--porcelain=v1", "--untracked-files=all"])
    if diff.returncode != 0:
        errors.append("git_diff_failed")
    if status.returncode != 0:
        errors.append("git_status_failed")
    errors.extend(
        _preservation_errors(
            diff.stdout if diff.returncode == 0 else "",
            status.stdout if status.returncode == 0 else "",
        )
    )


# ---------------------------------------------------------------------------
# Verifier, pytest, visualization and Lean gates
# ---------------------------------------------------------------------------

def _normalize_axioms(raw: str) -> List[str]:
    return sorted(
        {item.strip() for item in raw.replace("\n", " ").split(",") if item.strip()}
    )


def _lean_cleaned_normalized(src: str) -> str:
    cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S)
    cleaned = re.sub(r"--[^\n]*", "", cleaned)
    return re.sub(r"\s+", " ", cleaned)


def _lean_statement_slice(src: str, name: str) -> str:
    cleaned = _lean_cleaned_normalized(src)
    match = re.search(r"\btheorem\s+" + re.escape(name) + r"\b", cleaned)
    if not match:
        return ""
    tail = cleaned[match.start():]
    end = tail.find(":= by")
    if end < 0:
        end = min(len(tail), 2500)
    return tail[:end]


def check_gates(errors: List[str], details: Dict[str, Any]) -> None:
    # 1. Independent verifier (JSON report; --json accepted for symmetry).
    p = _run([sys.executable, str(S1 / "verifier.py"), "--json"], cwd=ROOT)
    if p.returncode != 0:
        errors.append("verifier_failed")
    else:
        try:
            r = json.loads(p.stdout)
        except Exception as exc:
            errors.append(f"verifier_json:{exc}")
        else:
            details["verifier"] = {
                "status": r.get("status"),
                "errors": r.get("errors"),
                "tamper_probes": r.get("tamper_probes"),
                "tamper_categories": r.get("tamper_categories"),
                "tamper_failures": r.get("tamper_failures"),
            }
            if r.get("status") != "PASS" or r.get("errors") or r.get("tamper_failures"):
                errors.append("verifier_not_pass")
            if r.get("tamper_probes", 0) < MIN_TAMPER_PROBES:
                errors.append("verifier_tamper_probe_floor")
            if len(r.get("tamper_categories", [])) < MIN_TAMPER_CATEGORIES:
                errors.append("verifier_tamper_category_floor")

    # 2. Pytest contract tests.
    p = _run(
        [sys.executable, "-m", "pytest", "-q", str(S1 / "test_stage1_contract.py")],
        cwd=ROOT,
    )
    details["pytest"] = {
        "rc": p.returncode,
        "tail": p.stdout.strip().splitlines()[-5:],
    }
    if p.returncode != 0:
        errors.append("pytest_failed")

    # 3. Visualization determinism / accessibility check.
    p = _run(
        [sys.executable, str(S1 / "visualize.py"), "--check", "--json"],
        cwd=ROOT,
    )
    if p.returncode != 0:
        errors.append("visualize_check_failed")
    else:
        try:
            vr = json.loads(p.stdout)
        except Exception as exc:
            errors.append(f"visualize_json_error:{exc}")
        else:
            details["visualizations"] = {
                "ok": vr.get("ok"),
                "checked_svg_count": vr.get("checked_svg_count"),
                "errors": vr.get("errors"),
                "raw_source": vr.get("raw_source"),
            }
            if vr.get("ok") is not True or vr.get("errors"):
                errors.append("visualize_not_ok")
            if vr.get("checked_svg_count") != 3:
                errors.append("visualize_svg_count")

    # 4. Lean compile and axiom audit.
    if not LEAN.exists():
        errors.append("lean_file_missing")
        return
    src = LEAN.read_text()
    cleaned = re.sub(r"/-.*?-/", "", src, flags=re.S)
    cleaned = re.sub(r"--[^\n]*", "", cleaned)
    forbidden_found = []
    for tok in ("sorry", "admit", "native_decide", "unsafe", "axiom"):
        if re.search(r"\b" + tok + r"\b", cleaned):
            forbidden_found.append(tok)
            errors.append(f"lean_forbidden:{tok}")
    if "namespace AutonomousOrganization.DialecticStage1" not in src:
        errors.append("lean_namespace_missing")
    normalized_src = _lean_cleaned_normalized(src)
    theorem_positions: List[Tuple[int, str]] = []
    for thm in LEAN_THEOREMS:
        match = re.search(r"\btheorem\s+" + re.escape(thm) + r"\b", normalized_src)
        if not match:
            errors.append(f"lean_theorem_missing:{thm}")
        else:
            theorem_positions.append((match.start(), thm))
        for token in LEAN_STATEMENT_TOKENS[thm]:
            if token not in normalized_src:
                errors.append(f"lean_statement_token_missing:{thm}:{token}")
    if [thm for _, thm in sorted(theorem_positions)] != list(LEAN_THEOREMS):
        errors.append("lean_theorem_order_mismatch")
    for witness in LEAN_WITNESS_THEOREMS:
        if not re.search(
            r"\b(theorem|lemma)\s+" + re.escape(witness) + r"\b", normalized_src
        ):
            errors.append(f"lean_witness_missing:{witness}")
        for token in LEAN_WITNESS_TOKENS[witness]:
            if token not in normalized_src:
                errors.append(f"lean_witness_token_missing:{witness}:{token}")
    for name, tokens in LEAN_REQUIRED_DEFINITIONS.items():
        for token in tokens:
            if token not in normalized_src:
                errors.append(f"lean_definition_missing:{name}:{token}")
    for thm, banned in LEAN_THEOREM_FORBIDDEN_TOKENS.items():
        stmt = _lean_statement_slice(src, thm)
        for token in banned:
            if token in stmt:
                errors.append(f"lean_theorem_forbidden_token:{thm}:{token}")
    lean_cwd = ROOT / "proofs" / "lean_mathlib"
    if not lean_cwd.exists():
        errors.append("lean_mathlib_dir_missing")
        return
    p = _run(["lake", "env", "lean", str(LEAN.resolve())], cwd=lean_cwd)
    out = p.stdout + p.stderr
    if p.returncode != 0 or "error:" in out:
        errors.append("lean_compile_failed:" + out[:300])
        details["lean"] = {
            "compile_rc": p.returncode,
            "compile_output": out.strip().splitlines()[-5:],
            "forbidden_tokens": forbidden_found,
        }
        return

    axiom_names = list(LEAN_THEOREMS) + list(LEAN_WITNESS_THEOREMS)
    tmp = Path(tempfile.mkstemp(suffix=".lean", prefix="ad_stage1_ax_")[1])
    try:
        tmp.write_text(
            src
            + "".join(
                f"\n#print axioms AutonomousOrganization.DialecticStage1.{t}\n"
                for t in axiom_names
            )
        )
        p2 = _run(["lake", "env", "lean", str(tmp)], cwd=lean_cwd)
        out2 = p2.stdout + p2.stderr
        parsed: Dict[str, List[str]] = {}
        if p2.returncode != 0 or "error:" in out2:
            errors.append("lean_axioms_probe_failed:" + out2[:250])
        else:
            for name in axiom_names:
                match = re.search(
                    r"'([^']*" + re.escape(name) + r")' "
                    r"(does not depend on any axioms|depends on axioms: \[([^\]]*)\])",
                    out2,
                    flags=re.S,
                )
                if not match:
                    errors.append(f"lean_axioms_missing:{name}")
                    continue
                axioms = [] if match.group(3) is None else _normalize_axioms(match.group(3))
                parsed[name] = axioms
                extra = set(axioms) - ALLOWED_AXIOMS
                if extra:
                    errors.append(f"lean_bad_axioms:{name}:{sorted(extra)}")
        details["lean"] = {
            "compile_rc": p.returncode,
            "axioms_rc": p2.returncode,
            "axioms": {t: parsed.get(t) for t in LEAN_THEOREMS},
            "witness_axioms": {w: parsed.get(w) for w in LEAN_WITNESS_THEOREMS},
            "theorems": list(LEAN_THEOREMS),
            "witness_theorems": list(LEAN_WITNESS_THEOREMS),
            "forbidden_tokens": forbidden_found,
        }
    finally:
        tmp.unlink(missing_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.parse_args()
    errors: List[str] = []
    details: Dict[str, Any] = {}
    check_required(errors)
    check_manifest(errors)
    check_preservation(errors)
    check_gates(errors, details)
    report = {
        "overall": "PASS" if not errors else "FAIL",
        "errors": errors,
        "details": details,
        "checks": [
            "required_docs_code_data_visualizations",
            "manifest_hashes_coverage_claim_sha_count",
            "prior_tracked_preservation_baseline_5277dc49",
            "discovery_note_headings_content",
            "verifier_pass_tamper_floor",
            "pytest_contract",
            "visualize_check",
            "lean_compile_namespace_axioms",
        ],
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
