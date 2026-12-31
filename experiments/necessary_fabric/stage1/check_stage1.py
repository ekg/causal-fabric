#!/usr/bin/env python3
"""Independent Stage-1 contract checker for Necessary Fabric.

The checker is cwd-independent: it resolves the repository root from its own
absolute path, so it can be invoked from the repository root or from /tmp.

Checks performed:
  1. Required program/manuscript/notes/claims/visualizations exist and are
     well-formed; claims.tsv and theorem_map.tsv have the declared rows.
  2. manifest.json hash declarations, when a manifest is present (doc_hashes,
     source_sha256, data_files, claim_sha256, etc.).
  3. All earlier necessary_causal_geometry artifacts are byte-identical to git
     HEAD (git diff/status empty for prior paths) and root claims.tsv is
     unchanged from git HEAD.
  4. verifier.py CLI reports PASS with >=30 tamper probes in >=8 categories.
  5. NecessaryFabricStage1.lean compiles via `cd proofs/lean_mathlib && lake env
     lean <abs path>` rc=0, has no forbidden declarations, and `#print axioms`
     contains only allowed axioms (propext / Classical.choice / Quot.sound).
  6. pytest runs the stage contract tests successfully.
  7. Visualizations are accessible SVGs with JSON metadata; embedded metadata,
     metadata.json checksums, and semantic values match data/raw.json.

The checker never edits repository files.  It writes only a temporary Lean
file under the system temp directory for the `#print axioms` probe.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence, Tuple


def _find_root() -> Path:
    here = Path(__file__).resolve()
    for candidate in here.parents:
        if (candidate / ".git").exists():
            return candidate
    raise RuntimeError(f"could not locate repository root (.git) above {here}")


ROOT = _find_root()
LANE = ROOT / "experiments" / "necessary_fabric" / "stage1"
NOTES = ROOT / "notes" / "necessary_fabric" / "stage1"
DATA = LANE / "data"
VIZ = NOTES / "visualizations"
DATA_VIZ = DATA / "visualizations"
LEAN_FILE = LANE / "NecessaryFabricStage1.lean"
TEST_FILE = LANE / "test_stage1_contract.py"
VERIFIER_FILE = LANE / "verifier.py"
VISUALIZER_FILE = LANE / "visualize.py"

REQUIRED_DOCS: Tuple[str, ...] = (
    "NECESSARY_FABRIC_PROGRAM.md",
    "manuscript_necessary_fabric.md",
    "notes/necessary_fabric/stage1/orientation.md",
    "notes/necessary_fabric/stage1/report.md",
    "notes/necessary_fabric/stage1/STATUS.md",
    "notes/necessary_fabric/stage1/ASSUMPTIONS.md",
    "notes/necessary_fabric/stage1/evidence_record.md",
    "notes/necessary_fabric/stage1/discoveries.md",
    "notes/necessary_fabric/stage1/claims.tsv",
    "notes/necessary_fabric/stage1/theorem_map.tsv",
    "notes/necessary_fabric/stage1/prior_art/source_review.md",
    "notes/necessary_fabric/stage1/lanes/A_persistence.md",
    "notes/necessary_fabric/stage1/lanes/B_necessary_observer.md",
    "notes/necessary_fabric/stage1/lanes/C_emergence_lab.md",
    "notes/necessary_fabric/stage1/lanes/D_geometry_fabric.md",
    "notes/necessary_fabric/stage1/lanes/E_lifts_review.md",
    "notes/necessary_fabric/stage1/lanes/F_adversarial.md",
)
REQUIRED_CODE: Tuple[str, ...] = (
    "experiments/necessary_fabric/stage1/core.py",
    "experiments/necessary_fabric/stage1/lane_a.py",
    "experiments/necessary_fabric/stage1/lane_b.py",
    "experiments/necessary_fabric/stage1/lane_c.py",
    "experiments/necessary_fabric/stage1/lane_c_discovery.py",
    "experiments/necessary_fabric/stage1/lab_observer_discovery.py",
    "experiments/necessary_fabric/stage1/lane_d.py",
    "experiments/necessary_fabric/stage1/lane_e.py",
    "experiments/necessary_fabric/stage1/lane_f.py",
    "experiments/necessary_fabric/stage1/run_all.py",
    "experiments/necessary_fabric/stage1/verifier.py",
    "experiments/necessary_fabric/stage1/check_stage1.py",
    "experiments/necessary_fabric/stage1/test_stage1_contract.py",
    "experiments/necessary_fabric/stage1/NecessaryFabricStage1.lean",
)
REQUIRED_DATA: Tuple[str, ...] = (
    "experiments/necessary_fabric/stage1/data/raw.json",
    "experiments/necessary_fabric/stage1/data/results.json",
    "experiments/necessary_fabric/stage1/data/lab/public/train.json",
    "experiments/necessary_fabric/stage1/data/lab/public/queries.json",
    "experiments/necessary_fabric/stage1/data/lab/private/hidden.json",
    "experiments/necessary_fabric/stage1/data/lab/observer/commitment.json",
    "experiments/necessary_fabric/stage1/data/lab/observer/predictions.json",
    "experiments/necessary_fabric/stage1/data/lab_discovery/public/train.json",
    "experiments/necessary_fabric/stage1/data/lab_discovery/public/queries.json",
    "experiments/necessary_fabric/stage1/data/lab_discovery/private/hidden.json",
    "experiments/necessary_fabric/stage1/data/lab_discovery/observer/commitment.json",
    "experiments/necessary_fabric/stage1/data/lab_discovery/observer/predictions.json",
)
PRIOR_PATHS: Tuple[str, ...] = (
    "experiments/necessary_causal_geometry",
    "notes/necessary_causal_geometry",
    "manuscript_necessary_causal_geometry.md",
    "NECESSARY_CAUSAL_GEOMETRY_PROGRAM.md",
)
LEAN_DECLARATIONS: Tuple[str, ...] = (
    "LocalEvent",
    "LocalState",
    "applyEvent",
    "runLocal",
    "output",
    "BehEq",
    "Distinguishable",
    "Restores",
    "RestoresState",
    "outputTrace",
    "activeSites",
    "activeCount",
    "wordCost",
    "recovery_preserves_distinct_damaged_states",
    "state_repair_preserves_distinct_damaged_states",
    "repair_restores_empty_continuation",
    "generative_event_lower_bound",
    "generative_cost_lower_bound",
)
LEAN_THEOREMS: Tuple[str, ...] = (
    "recovery_preserves_distinct_damaged_states",
    "state_repair_preserves_distinct_damaged_states",
    "repair_restores_empty_continuation",
    "generative_event_lower_bound",
    "generative_cost_lower_bound",
)
ALLOWED_LEAN_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
EXPECTED_VISUALIZATION_FIGURES: Tuple[str, ...] = (
    "persistence_profiles.svg",
    "geometry_response.svg",
    "observer_access.svg",
)


def _err(errors: List[str], message: str) -> None:
    errors.append(message)


def _display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _run(
    cmd: Sequence[str],
    cwd: Path = ROOT,
    timeout: int = 300,
) -> subprocess.CompletedProcess:
    return subprocess.run(
        list(cmd),
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _git(args: Sequence[str], binary: bool = False) -> subprocess.CompletedProcess:
    git_bin = shutil.which("git")
    if git_bin is None:
        raise RuntimeError("git executable not found")
    return subprocess.run(
        [git_bin, "-C", str(ROOT), *args],
        capture_output=True,
        text=not binary,
        timeout=120,
    )


# ---------------------------------------------------------------------------
# required docs / claims / git preservation
# ---------------------------------------------------------------------------


def check_required_artifacts(errors: List[str], details: Dict[str, Any]) -> None:
    missing: List[str] = []
    thin: List[str] = []
    for rel in REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA:
        path = ROOT / rel
        if not path.exists():
            missing.append(rel)
            continue
        size = path.stat().st_size
        if size <= 0:
            thin.append(rel)
        elif rel.endswith(".md") and size < 100:
            thin.append(rel)
    # visualize.py exists in this stage but is not required by the original task
    # list; require it only when a manifest later claims to cover it.
    for rel in missing:
        _err(errors, f"missing_required_artifact:{rel}")
    for rel in thin:
        _err(errors, f"thin_or_empty_artifact:{rel}")

    # .pi dialectic discoveries note for the active run.
    pi_candidates: List[Path] = []
    active_run: str | None = None
    state_path = ROOT / ".pi" / "dialectic" / "state.json"
    if state_path.exists():
        try:
            active_run = json.loads(state_path.read_text()).get("activeRunId")
        except Exception:
            active_run = None
    if active_run:
        active_note = (
            ROOT / ".pi" / "dialectic" / "runs" / active_run / "discoveries" / "stage-1.md"
        )
        if active_note.exists():
            pi_candidates.append(active_note)
    if not pi_candidates:
        # Fall back to any recorded stage-1 discovery note if the active run id
        # has moved on (for example, a later stage run in the same repo).
        pi_candidates = sorted(
            ROOT.glob(".pi/dialectic/runs/*/discoveries/stage-1.md")
        )
        if not pi_candidates:
            _err(errors, "missing_pi_discoveries_note")
    for note in pi_candidates[:1]:
        text = note.read_text()
        for heading in ("## Findings", "## Surprises", "## Open questions"):
            if heading not in text:
                _err(errors, f"pi_discoveries_missing_section:{heading}")
    details["pi_active_run"] = active_run
    details["required_docs"] = {
        "missing": missing,
        "thin": thin,
        "pi_discoveries": [_display_path(p) for p in pi_candidates],
    }


def check_claims_and_theorem_map(errors: List[str], details: Dict[str, Any]) -> None:
    claims_path = NOTES / "claims.tsv"
    theorem_path = NOTES / "theorem_map.tsv"
    if not claims_path.exists():
        return
    rows = list(csv.DictReader(claims_path.open(encoding="utf-8"), delimiter="\t"))
    expected_columns = [
        "id",
        "status",
        "claim",
        "evidence",
        "provenance",
        "scope",
        "caveats",
        "owner",
        "stage",
    ]
    if not rows:
        _err(errors, "claims_empty")
    else:
        missing_cols = [c for c in expected_columns if c not in rows[0]]
        if missing_cols:
            _err(errors, "claims_missing_columns:" + ",".join(missing_cols))
    expected_ids = [f"NF1-{i:02d}" for i in range(1, 10)]
    ids = [r.get("id", "") for r in rows]
    if ids != expected_ids:
        _err(errors, f"claims_ids_mismatch:got={ids}")
    status_counts: Dict[str, int] = {}
    for row in rows:
        status_counts[row.get("status", "")] = status_counts.get(row.get("status", ""), 0) + 1
        for col in expected_columns:
            if not str(row.get(col, "")).strip():
                _err(errors, f"claims_empty_field:{row.get('id', '?')}:{col}")
        if str(row.get("stage", "")) != "1":
            _err(errors, f"claims_stage_not_1:{row.get('id', '?')}")
    if status_counts != {"theorem": 5, "counterexample": 3, "open": 1}:
        _err(errors, f"claims_status_counts_mismatch:{status_counts}")
    details["claims"] = {"count": len(rows), "status_counts": status_counts}

    if theorem_path.exists():
        trows = list(
            csv.DictReader(theorem_path.open(encoding="utf-8"), delimiter="\t")
        )
        names = {r.get("name", "") for r in trows}
        for theorem in LEAN_THEOREMS:
            if theorem not in names:
                _err(errors, f"theorem_map_missing:{theorem}")
        for row in trows:
            if "NecessaryFabricStage1.lean" not in row.get("file", ""):
                _err(errors, f"theorem_map_wrong_file:{row.get('name', '?')}")
        details["theorem_map"] = {"rows": len(trows), "names": sorted(names)}


def check_git_preservation(errors: List[str], details: Dict[str, Any]) -> None:
    try:
        head_proc = _git(["rev-parse", "HEAD"])
        if head_proc.returncode != 0:
            _err(errors, "git_head_unavailable")
            return
        head = head_proc.stdout.strip()
        details["git_head"] = head

        # All earlier necessary_causal_geometry files byte-identical to HEAD:
        # tracked diff must be empty and no untracked extras may exist.
        diff_proc = _git(["diff", "--name-status", "HEAD", "--", *PRIOR_PATHS])
        if diff_proc.returncode != 0:
            _err(errors, "git_prior_diff_failed")
        elif diff_proc.stdout.strip():
            _err(errors, "prior_paths_diff_nonempty:" + diff_proc.stdout.strip().replace("\n", ";")[:500])

        untracked_proc = _git(
            ["ls-files", "--others", "--exclude-standard", "--", *PRIOR_PATHS]
        )
        untracked = [
            line
            for line in untracked_proc.stdout.splitlines()
            if line.strip()
            and "__pycache__" not in line
            and not line.endswith(".pyc")
            and ".pytest_cache" not in line
        ]
        if untracked:
            _err(errors, "prior_paths_untracked:" + ",".join(untracked[:10]))

        tree_proc = _git(["ls-tree", "-r", "--name-only", "HEAD", "--", *PRIOR_PATHS])
        prior_files = [line for line in tree_proc.stdout.splitlines() if line.strip()]
        if not prior_files:
            _err(errors, "prior_paths_not_in_head")
        missing_prior = [p for p in prior_files if not (ROOT / p).exists()]
        if missing_prior:
            _err(errors, "prior_paths_missing_on_disk:" + ",".join(missing_prior[:10]))
        details["prior_git"] = {
            "head": head,
            "file_count": len(prior_files),
            "diff_empty": diff_proc.returncode == 0 and not diff_proc.stdout.strip(),
            "untracked": untracked,
        }

        # Root claims.tsv unchanged against HEAD (byte compare + clean diff).
        claims_blob = _git(["show", "HEAD:claims.tsv"], binary=True)
        disk_claims = (ROOT / "claims.tsv").read_bytes()
        if claims_blob.returncode != 0:
            _err(errors, "root_claims_not_in_head")
        elif claims_blob.stdout != disk_claims:
            _err(errors, "root_claims_changed")
        claims_diff = _git(["diff", "--name-status", "HEAD", "--", "claims.tsv"])
        if claims_diff.returncode != 0 or claims_diff.stdout.strip():
            _err(errors, "root_claims_diff_nonempty")
        details["root_claims_sha256"] = _sha256_bytes(disk_claims)

        # No staged files: ordinary working-tree changes are irrelevant, but the
        # acceptance contract requires a clean index.
        staged = _git(["diff", "--cached", "--name-only"])
        staged_files = [line for line in staged.stdout.splitlines() if line.strip()]
        if staged_files:
            _err(errors, "staged_files_present:" + ",".join(staged_files[:10]))
        details["staged_files"] = staged_files
    except Exception as exc:  # pragma: no cover - defensive
        _err(errors, f"git_check_error:{type(exc).__name__}:{exc}")


def check_manifest(errors: List[str], details: Dict[str, Any]) -> None:
    manifest_path = LANE / "manifest.json"
    details["manifest_present"] = manifest_path.exists()
    if not manifest_path.exists():
        return
    try:
        manifest = json.loads(manifest_path.read_text())
    except Exception as exc:
        _err(errors, f"manifest_parse_error:{exc}")
        return
    if not isinstance(manifest, dict):
        _err(errors, "manifest_not_object")
        return

    hash_maps: Dict[str, Dict[str, Any]] = {}
    map_keys = [
        "doc_hashes",
        "docs_sha256",
        "doc_sha256",
        "source_sha256",
        "source_hashes",
        "data_files",
        "data_hashes",
        "file_hashes",
        "visualization_hashes",
        "visualization_sha256",
        "viz_hashes",
    ]
    seen_keys = set(map_keys)
    for key, value in manifest.items():
        if key in seen_keys:
            continue
        if (key.endswith("_hashes") or key.endswith("_sha256")) and isinstance(
            value, dict
        ):
            map_keys.append(key)
    for key in map_keys:
        value = manifest.get(key)
        if value is None:
            continue
        if not isinstance(value, dict) or not value:
            _err(errors, f"manifest_{key}_invalid_or_empty")
            continue
        hash_maps[key] = value
        for rel, expected in value.items():
            if not isinstance(rel, str) or not isinstance(expected, str):
                _err(errors, f"manifest_{key}_invalid_entry:{rel!r}")
                continue
            candidate = Path(rel)
            path = candidate if candidate.is_absolute() else ROOT / rel
            try:
                resolved = path.resolve()
                resolved.relative_to(ROOT.resolve())
            except (ValueError, OSError):
                _err(errors, f"manifest_path_outside_root:{rel}")
                continue
            if not resolved.exists():
                _err(errors, f"manifest_missing_file:{rel}")
                continue
            actual = _sha256_file(resolved)
            if actual.lower() != expected.strip().lower():
                _err(errors, f"manifest_hash_mismatch:{key}:{rel}")

    all_hashed = {rel for mapping in hash_maps.values() for rel in mapping}
    claims_sha = _sha256_file(NOTES / "claims.tsv")
    claims_covered = "notes/necessary_fabric/stage1/claims.tsv" in all_hashed
    if "claim_sha256" in manifest:
        if str(manifest["claim_sha256"]).strip().lower() != claims_sha:
            _err(errors, "manifest_claim_sha256_mismatch")
        claims_covered = True
    if not claims_covered:
        _err(errors, "manifest_claims_hash_missing")
    if "claim_count" in manifest and manifest["claim_count"] != 9:
        _err(errors, f"manifest_claim_count_mismatch:{manifest['claim_count']}")
    if "baseline" in manifest:
        base = str(manifest["baseline"])
        check_base = _git(["cat-file", "-e", f"{base}^{{commit}}"])
        if check_base.returncode != 0:
            _err(errors, f"manifest_baseline_unknown:{base}")

    # When a manifest exists it must cover the load-bearing source, data, and
    # documentation/visualization artifacts declared for this stage.
    required_for_manifest = list(REQUIRED_DOCS + REQUIRED_CODE + REQUIRED_DATA)
    required_for_manifest.append("notes/necessary_fabric/stage1/visualizations/metadata.json")
    required_for_manifest.extend(
        f"notes/necessary_fabric/stage1/visualizations/{name}"
        for name in EXPECTED_VISUALIZATION_FIGURES
    )
    if VISUALIZER_FILE.exists():
        required_for_manifest.append(
            "experiments/necessary_fabric/stage1/visualize.py"
        )
    missing_coverage = sorted(
        rel for rel in required_for_manifest if rel not in all_hashed
    )
    if missing_coverage:
        _err(
            errors,
            "manifest_coverage_missing:" + ",".join(missing_coverage[:12]),
        )
    details["manifest"] = {
        "hash_maps": {key: len(value) for key, value in hash_maps.items()},
        "claim_sha256": manifest.get("claim_sha256"),
        "claims_covered": claims_covered,
        "coverage_missing_count": len(missing_coverage),
    }


# ---------------------------------------------------------------------------
# verifier, Lean, pytest
# ---------------------------------------------------------------------------


def check_verifier(errors: List[str], details: Dict[str, Any]) -> None:
    if not VERIFIER_FILE.exists():
        _err(errors, "verifier_missing")
        return
    proc = _run([sys.executable, str(VERIFIER_FILE), "--json"], cwd=ROOT)
    output = proc.stdout + proc.stderr
    try:
        report = json.loads(proc.stdout)
    except Exception as exc:
        _err(
            errors,
            f"verifier_output_not_json:rc={proc.returncode}:{type(exc).__name__}:{output[:300]}",
        )
        return
    if proc.returncode != 0:
        _err(errors, f"verifier_rc_nonzero:{proc.returncode}")
    if report.get("status") != "PASS":
        _err(errors, f"verifier_status:{report.get('status')}")
    if report.get("errors"):
        _err(errors, f"verifier_errors:{report.get('errors')[:5]}")
    if report.get("tamper_failures"):
        _err(errors, f"verifier_tamper_failures:{report.get('tamper_failures')[:5]}")
    probes = report.get("tamper_probes", 0)
    categories = report.get("tamper_categories", [])
    if not isinstance(probes, int) or probes < 30:
        _err(errors, f"verifier_tamper_probes_below_30:{probes}")
    if not isinstance(categories, list) or len(categories) < 8:
        _err(errors, f"verifier_tamper_categories_below_8:{categories}")
    checks = report.get("checks", [])
    if not checks:
        _err(errors, "verifier_no_checks")
    details["verifier"] = {
        "rc": proc.returncode,
        "status": report.get("status"),
        "tamper_probes": probes,
        "tamper_categories": categories,
        "tamper_coverage_minima": report.get("tamper_coverage_minima"),
        "check_count": len(checks),
    }


def _strip_lean_comments(source: str) -> str:
    # Handle block comments (including doc comments) and line comments.
    prev = None
    cleaned = source
    while prev != cleaned:
        prev = cleaned
        cleaned = re.sub(r"/-.*?-/", "", cleaned, flags=re.S)
    return re.sub(r"--[^\n]*", "", cleaned)


def _parse_axiom_output(output: str) -> Dict[str, set]:
    found: Dict[str, set] = {}
    for match in re.finditer(
        r"'([^']+)'\s+does not depend on any axioms", output
    ):
        found[match.group(1)] = set()
    for match in re.finditer(
        r"'([^']+)'\s+depends on axioms:\s*\[(.*?)\]", output, flags=re.S
    ):
        found[match.group(1)] = {
            item.strip() for item in match.group(2).split(",") if item.strip()
        }
    return found


def check_lean(errors: List[str], details: Dict[str, Any]) -> None:
    if not LEAN_FILE.exists():
        _err(errors, "lean_file_missing")
        return
    source = LEAN_FILE.read_text()
    cleaned = _strip_lean_comments(source)
    for token in ("sorry", "admit", "native_decide", "unsafe", "axiom"):
        if re.search(r"\b" + token + r"\b", cleaned):
            _err(errors, f"lean_forbidden_token:{token}")
    for declaration in LEAN_DECLARATIONS:
        if not re.search(
            r"\b(?:def|structure|abbrev|theorem)\s+"
            + re.escape(declaration)
            + r"\b",
            cleaned,
        ):
            _err(errors, f"lean_missing_declaration:{declaration}")

    lean_cwd = ROOT / "proofs" / "lean_mathlib"
    if not lean_cwd.exists():
        _err(errors, "lean_mathlib_dir_missing")
        return
    proc = _run(
        ["lake", "env", "lean", str(LEAN_FILE.resolve())], cwd=lean_cwd
    )
    out = proc.stdout + proc.stderr
    if proc.returncode != 0 or re.search(r"\berror:", out):
        _err(errors, f"lean_compile_failed:rc={proc.returncode}:{out[:500]}")
    if "sorryAx" in out:
        _err(errors, "lean_compile_sorryAx")

    # #print axioms probe on a temp copy (the repository file is untouched).
    probe_text = source + "".join(
        f"\n#print axioms NecessaryFabric.Stage1.{name}\n"
        for name in LEAN_THEOREMS
    )
    tmp_path: Path | None = None
    axiom_output = ""
    axiom_rc = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".lean",
            prefix="nf_stage1_axioms_",
            dir=tempfile.gettempdir(),
            delete=False,
            encoding="utf-8",
        ) as handle:
            handle.write(probe_text)
            tmp_path = Path(handle.name)
        probe = _run(["lake", "env", "lean", str(tmp_path.resolve())], cwd=lean_cwd)
        axiom_rc = probe.returncode
        axiom_output = probe.stdout + probe.stderr
        if probe.returncode != 0 or re.search(r"\berror:", axiom_output):
            _err(
                errors,
                f"lean_axioms_probe_failed:rc={probe.returncode}:{axiom_output[:500]}",
            )
        if "sorryAx" in axiom_output:
            _err(errors, "lean_axioms_sorryAx")
        found = _parse_axiom_output(axiom_output)
        theorem_axioms: Dict[str, List[str]] = {}
        for short_name in LEAN_THEOREMS:
            matches = [
                name for name in found if name.endswith(short_name)
            ]
            if not matches:
                _err(errors, f"lean_axioms_missing_theorem:{short_name}")
                continue
            axioms = found[matches[0]]
            theorem_axioms[short_name] = sorted(axioms)
            bad = sorted(axioms - ALLOWED_LEAN_AXIOMS)
            if bad:
                _err(errors, f"lean_bad_axioms:{short_name}:{bad}")
            if "sorryAx" in axioms:
                _err(errors, f"lean_sorryAx_axiom:{short_name}")
        details["lean"] = {
            "compile_rc": proc.returncode,
            "axioms_probe_rc": axiom_rc,
            "theorem_axioms": theorem_axioms,
            "axioms_output": axiom_output.strip().splitlines()[-4:],
        }
    finally:
        if tmp_path is not None:
            try:
                tmp_path.unlink(missing_ok=True)
            except OSError:
                pass


def check_pytest(errors: List[str], details: Dict[str, Any]) -> None:
    if not TEST_FILE.exists():
        _err(errors, "contract_test_file_missing")
        return
    proc = _run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            str(TEST_FILE),
        ],
        cwd=ROOT,
    )
    output = proc.stdout + proc.stderr
    if proc.returncode != 0:
        _err(errors, f"pytest_failed:rc={proc.returncode}:{output[-800:]}")
    match = re.search(r"(\d+) passed", output)
    passed = int(match.group(1)) if match else 0
    if passed < 1:
        _err(errors, "pytest_no_passed_tests")
    failed_match = re.search(r"(\d+) failed", output)
    error_match = re.search(r"(\d+) error", output)
    if (failed_match and int(failed_match.group(1)) > 0) or (
        error_match and int(error_match.group(1)) > 0
    ):
        _err(errors, f"pytest_reported_failures:{output[-300:]}")
    details["pytest"] = {
        "rc": proc.returncode,
        "passed": passed,
        "summary": output.strip().splitlines()[-1] if output.strip() else "",
    }


# ---------------------------------------------------------------------------
# visualizations accessibility / metadata / semantic equality with raw.json
# ---------------------------------------------------------------------------


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _raw_subset_mismatches(
    expected: Any, got: Any, path: str = ""
) -> List[str]:
    """Return paths where every value declared in `expected` differs in `got`.

    Extra keys in `got` are allowed (the visualizer embeds recomputed fields in
    addition to raw.json sections).  Boolean/int distinction is kept strict.
    """
    problems: List[str] = []
    if isinstance(expected, dict):
        if not isinstance(got, dict):
            return [f"{path}: expected object got {type(got).__name__}"]
        for key, value in expected.items():
            child = f"{path}/{key}"
            if key not in got:
                problems.append(f"{child}: missing")
            else:
                problems.extend(_raw_subset_mismatches(value, got[key], child))
        return problems
    if isinstance(expected, list):
        if expected != got:
            problems.append(f"{path}: list differs")
        return problems
    if isinstance(expected, bool) or isinstance(got, bool):
        if not (isinstance(expected, bool) and isinstance(got, bool) and expected == got):
            problems.append(f"{path}: {expected!r} != {got!r}")
        return problems
    if expected != got:
        problems.append(f"{path}: {expected!r} != {got!r}")
    return problems


def _shared_mismatches(provided: Any, raw_ref: Any, path: str = "") -> List[str]:
    """Check every leaf key present in `provided` against raw when raw has it.

    Used for embedded metadata that intentionally omits some raw prose keys
    (e.g. definition_note) but must never change a semantic value it carries.
    """
    problems: List[str] = []
    if isinstance(provided, dict) and isinstance(raw_ref, dict):
        for key, value in provided.items():
            if key not in raw_ref:
                continue
            child = f"{path}/{key}"
            if isinstance(value, dict) and isinstance(raw_ref[key], dict):
                problems.extend(_shared_mismatches(value, raw_ref[key], child))
            elif isinstance(value, list) or isinstance(raw_ref[key], list):
                if value != raw_ref[key]:
                    problems.append(f"{child}: list differs")
            else:
                if isinstance(value, bool) or isinstance(raw_ref[key], bool):
                    if not (
                        isinstance(value, bool)
                        and isinstance(raw_ref[key], bool)
                        and value == raw_ref[key]
                    ):
                        problems.append(f"{child}: {value!r} != {raw_ref[key]!r}")
                elif value != raw_ref[key]:
                    problems.append(f"{child}: {value!r} != {raw_ref[key]!r}")
    return problems


def _extract_metadata_json(root: ET.Element) -> Tuple[Any, List[str]]:
    problems: List[str] = []
    metadata_nodes = [el for el in root.iter() if _local_tag(el.tag) == "metadata"]
    if not metadata_nodes:
        return None, ["missing_metadata_element"]
    text = "".join(metadata_nodes[0].itertext()).strip()
    if not text:
        return None, ["empty_metadata_element"]
    try:
        return json.loads(text), problems
    except Exception as exc:
        return None, [f"metadata_json_invalid:{type(exc).__name__}:{exc}"]


def _check_svg_accessibility(
    name: str, root: ET.Element, text: str
) -> List[str]:
    problems: List[str] = []
    if _local_tag(root.tag) != "svg":
        problems.append("root_not_svg")
    role = root.attrib.get("role", "").strip()
    if role != "img":
        problems.append(f"role_not_img:{role!r}")
    aria = root.attrib.get("aria-label", "").strip()
    if not aria:
        problems.append("missing_aria_label")
    if not root.attrib.get("viewBox") and not (
        root.attrib.get("width") and root.attrib.get("height")
    ):
        problems.append("missing_dimensions")
    for tag in ("title", "desc"):
        nodes = [el for el in root.iter() if _local_tag(el.tag) == tag]
        if not nodes:
            problems.append(f"missing_{tag}")
        elif not "".join(nodes[0].itertext()).strip():
            problems.append(f"empty_{tag}")
    graphics = sum(
        1
        for el in root.iter()
        if _local_tag(el.tag)
        in {
            "rect",
            "circle",
            "ellipse",
            "line",
            "polyline",
            "polygon",
            "path",
            "text",
            "use",
            "g",
        }
    )
    if graphics < 2:
        problems.append(f"insufficient_graphic_elements:{graphics}")
    if len(text.strip()) < 200:
        problems.append("svg_too_small")
    return problems


def _check_visualization_semantics(
    embedded: Mapping[str, Any], raw: Mapping[str, Any]
) -> Tuple[List[str], set]:
    """Check embedded SVG semantic metadata against raw.json; return sections."""
    problems: List[str] = []
    sections: set = set()
    stage = embedded.get("stage")
    if stage not in (1, "1", "stage1", "necessary_fabric_stage1"):
        problems.append(f"unexpected_stage:{stage!r}")
    if not isinstance(embedded.get("figure"), str) or not embedded["figure"].strip():
        problems.append("missing_figure_name")
    if "lane_a" in embedded and isinstance(embedded["lane_a"], dict):
        lane_a = embedded["lane_a"]
        sections.add("lane_a")
        if "summary" in lane_a:
            problems.extend(
                _raw_subset_mismatches(
                    raw["lane_a"]["summary"], lane_a["summary"], "/lane_a/summary"
                )
            )
        if "expected_summary" in lane_a:
            problems.extend(
                _raw_subset_mismatches(
                    raw["lane_a"]["expected_summary"],
                    lane_a["expected_summary"],
                    "/lane_a/expected_summary",
                )
            )
        profiles = lane_a.get("profiles")
        if isinstance(profiles, dict):
            if set(profiles) != set(raw["lane_a"]["profiles"]):
                problems.append("/lane_a/profiles: profile set differs")
            for profile_name, profile in profiles.items():
                ref = raw["lane_a"]["profiles"].get(profile_name)
                if isinstance(ref, dict) and isinstance(profile, dict):
                    problems.extend(
                        _shared_mismatches(
                            profile, ref, f"/lane_a/profiles/{profile_name}"
                        )
                    )
    if "lane_b" in embedded and isinstance(embedded["lane_b"], dict):
        sections.add("lane_b")
        problems.extend(
            _raw_subset_mismatches(raw["lane_b"], embedded["lane_b"], "/lane_b")
        )
    if "geometric_ring" in embedded and "low_diameter_star" in embedded:
        sections.add("lane_d")
        problems.extend(
            _raw_subset_mismatches(raw["lane_d"], embedded, "/lane_d")
        )
    external = embedded.get("lane_d_external_observer")
    if isinstance(external, dict):
        sections.add("lane_d")
        finding = raw["lane_d"]["geometry_response_finding"]
        required_external = (
            "external_fixed_0_4",
            "external_fixed_1_2",
            "internal_shortcut_0_4",
            "internal_shortcut_1_2",
            "restricted_external_observer_relation_size",
            "restricted_external_observer_bisimulation_equivalent",
        )
        for key in required_external:
            if key not in external:
                problems.append(f"/lane_d_external_observer/{key}: missing")
            else:
                problems.extend(
                    _raw_subset_mismatches(
                        finding[key],
                        external[key],
                        f"/lane_d_external_observer/{key}",
                    )
                )
    return problems, sections


def check_visualizations(errors: List[str], details: Dict[str, Any]) -> None:
    raw_path = DATA / "raw.json"
    if not raw_path.exists():
        _err(errors, "raw_json_missing_for_visualizations")
        return
    raw = json.loads(raw_path.read_text())
    raw_sha = _sha256_file(raw_path)

    if not VIZ.is_dir():
        _err(errors, f"visualizations_dir_missing:{_display_path(VIZ)}")
        return
    svg_paths = sorted(VIZ.glob("*.svg"))
    if len(svg_paths) < 3:
        _err(errors, f"visualizations_count_below_3:{len(svg_paths)}")
    meta_path = VIZ / "metadata.json"
    if not meta_path.exists():
        _err(errors, "visualization_metadata_json_missing")
    metadata: Dict[str, Any] = {}
    if meta_path.exists():
        try:
            parsed = json.loads(meta_path.read_text())
            if not isinstance(parsed, dict):
                _err(errors, "visualization_metadata_not_object")
            else:
                metadata = parsed
        except Exception as exc:
            _err(errors, f"visualization_metadata_parse_error:{exc}")

    actual_names = [p.name for p in svg_paths]
    if metadata:
        if metadata.get("schema") != "necessary_fabric_stage1_visual_metadata_v1":
            _err(errors, f"visualization_metadata_schema:{metadata.get('schema')}")
        if metadata.get("stage") != "necessary_fabric_stage1":
            _err(errors, f"visualization_metadata_stage:{metadata.get('stage')}")
        if metadata.get("svg_count") != len(actual_names):
            _err(
                errors,
                f"visualization_svg_count_mismatch:metadata={metadata.get('svg_count')}:actual={len(actual_names)}",
            )
        figure_order = metadata.get("figure_order", [])
        if not isinstance(figure_order, list) or set(figure_order) != set(actual_names):
            _err(errors, "visualization_figure_order_mismatch")
        figures = metadata.get("figures", {})
        if not isinstance(figures, dict) or set(figures) != set(actual_names):
            _err(errors, "visualization_figures_map_mismatch")
        source = metadata.get("source", {})
        if not isinstance(source, dict):
            _err(errors, "visualization_source_not_object")
        else:
            if source.get("sha256") != raw_sha:
                _err(errors, "visualization_source_raw_sha_mismatch")
            if source.get("schema") != raw.get("schema"):
                _err(errors, "visualization_source_raw_schema_mismatch")
            source_path = source.get("path")
            if isinstance(source_path, str):
                try:
                    resolved_source = (ROOT / source_path).resolve()
                    if resolved_source != raw_path.resolve():
                        _err(errors, f"visualization_source_path_mismatch:{source_path}")
                except Exception:
                    _err(errors, f"visualization_source_path_invalid:{source_path}")

        checksums = metadata.get("checksums", {})
        if not isinstance(checksums, dict):
            checksums = {}
            _err(errors, "visualization_checksums_not_object")
        if checksums.get("raw.json") != raw_sha:
            _err(errors, "visualization_checksums_raw_mismatch")
        semantic_sha = metadata.get("semantic_values_sha256")
        if checksums.get("semantics") != semantic_sha:
            _err(errors, "visualization_checksums_semantics_mismatch")
        semantic_values = metadata.get("semantic_values")
        if not isinstance(semantic_values, dict):
            _err(errors, "visualization_semantic_values_not_object")
        else:
            if semantic_sha != _sha256_bytes(
                _canonical_json(semantic_values).encode("utf-8")
            ):
                _err(errors, "visualization_semantic_values_sha_mismatch")
            for section in ("lane_a", "lane_b", "lane_d"):
                if section not in semantic_values:
                    _err(errors, f"visualization_semantic_values_missing:{section}")
                    continue
                problems = _raw_subset_mismatches(
                    raw[section],
                    semantic_values[section],
                    f"/semantic_values/{section}",
                )
                if problems:
                    _err(
                        errors,
                        "visualization_semantic_values_vs_raw:"
                        + ";".join(problems[:6]),
                    )

        key_values = metadata.get("key_values", {})
        if not isinstance(key_values, dict):
            _err(errors, "visualization_key_values_not_object")
            key_values = {}
        expected_kv = {
            ("lane_a_profiles",): raw["lane_a"]["summary"],
            ("lane_b_observer_equivalence", "equivalent"): True,
            ("lane_b_observer_equivalence", "relation_size"): 6,
            ("lane_b_observer_equivalence", "pulse_cost_direct"): "1",
            ("lane_b_observer_equivalence", "pulse_cost_relay"): "2",
            ("lane_b_observer_equivalence", "reading_h_distinguishes"): True,
            ("lane_b_retention", "theorem_id"): raw["lane_b"]["theorem_id"],
            ("lane_b_retention", "positive_distinct_damaged_states"): True,
            ("lane_b_retention", "collapse_collapsed"): True,
            ("lane_b_retention", "collapse_universal_repair_word_up_to_length_3"): None,
            ("lane_b_retention", "finite_enumeration_checked"): 64,
            ("lane_b_retention", "finite_enumeration_universal_restore_pairs"): 4,
            (
                "lane_b_retention",
                "finite_enumeration_universal_restore_with_collapsed_damage",
            ): 0,
            ("lane_b_retention", "finite_enumeration_implication_holds"): True,
            ("lane_d_ring", "source_sum_base"): 28,
            ("lane_d_ring", "source_sum_shortcut"): 16,
            ("lane_d_ring", "source_sum_delta"): 12,
            ("lane_d_ring", "all_pairs_sum_base"): 224,
            ("lane_d_ring", "all_pairs_sum_shortcut"): 194,
            ("lane_d_ring", "all_pairs_sum_delta"): 30,
            ("lane_d_ring", "pair_0_4_delta"): 3,
            ("lane_d_ring", "diameter_base"): 7,
            ("lane_d_star", "hub_source_sum_base"): 7,
            ("lane_d_star", "hub_source_sum_delta"): 0,
            ("lane_d_star", "leaf1_source_sum_base"): 13,
            ("lane_d_star", "leaf1_source_sum_shortcut"): 12,
            ("lane_d_star", "leaf1_source_sum_delta"): 1,
            ("lane_d_star", "pair_leaf1_leaf2_delta"): 1,
            ("lane_d_star", "diameter_base"): 2,
            ("lane_d_star", "diameter_shortcut"): 2,
            ("lane_d_observer", "external_fixed_0_4"): 4,
            ("lane_d_observer", "internal_shortcut_0_4"): 1,
            ("lane_d_observer", "external_fixed_1_2"): 2,
            ("lane_d_observer", "internal_shortcut_1_2"): 1,
            ("lane_d_observer", "restricted_external_observer_relation_size"): 24,
            (
                "lane_d_observer",
                "restricted_external_observer_bisimulation_equivalent",
            ): True,
        }
        for path, expected in expected_kv.items():
            current: Any = key_values
            ok = True
            for key in path:
                if not isinstance(current, dict) or key not in current:
                    ok = False
                    break
                current = current[key]
            if not ok:
                _err(errors, "visualization_key_value_missing:" + "/".join(path))
                continue
            if isinstance(expected, bool) or isinstance(current, bool):
                match = isinstance(expected, bool) and isinstance(current, bool) and expected == current
            else:
                match = expected == current
            if not match:
                _err(
                    errors,
                    f"visualization_key_value_mismatch:{'/'.join(path)}:{current!r}!={expected!r}",
                )

    # Validate every SVG's accessibility, embedded metadata, hashes, and raw
    # semantic content independently.
    covered_sections: set = set()
    figure_meta = metadata.get("figures", {}) if metadata else {}
    for svg_path in svg_paths:
        name = svg_path.name
        text = svg_path.read_text()
        try:
            root = ET.fromstring(text)
        except ET.ParseError as exc:
            _err(errors, f"svg_parse_error:{name}:{exc}")
            continue
        for problem in _check_svg_accessibility(name, root, text):
            _err(errors, f"svg_accessibility:{name}:{problem}")
        embedded, meta_problems = _extract_metadata_json(root)
        for problem in meta_problems:
            _err(errors, f"svg_metadata:{name}:{problem}")
        if not isinstance(embedded, dict):
            if embedded is not None:
                _err(errors, f"svg_metadata_not_object:{name}")
            continue
        raw_problems, sections = _check_visualization_semantics(embedded, raw)
        covered_sections |= sections
        if raw_problems:
            _err(
                errors,
                f"svg_semantic_vs_raw:{name}:" + ";".join(raw_problems[:8]),
            )
        if isinstance(figure_meta, dict) and name in figure_meta:
            fig = figure_meta[name]
            if not isinstance(fig, dict):
                _err(errors, f"visualization_figure_meta_invalid:{name}")
            else:
                if fig.get("sha256") != _sha256_file(svg_path):
                    _err(errors, f"visualization_svg_sha_mismatch:{name}")
                if fig.get("bytes") != svg_path.stat().st_size:
                    _err(errors, f"visualization_svg_bytes_mismatch:{name}")
                if fig.get("embedded_metadata") != embedded:
                    _err(errors, f"visualization_embedded_metadata_mismatch:{name}")
                embedded_sha = _sha256_bytes(
                    _canonical_json(embedded).encode("utf-8")
                )
                if fig.get("embedded_metadata_sha256") != embedded_sha:
                    _err(errors, f"visualization_embedded_sha_mismatch:{name}")
                if metadata.get("checksums", {}).get(
                    f"embedded_metadata/{name}"
                ) != embedded_sha:
                    _err(errors, f"visualization_checksum_embedded_mismatch:{name}")
                if metadata.get("checksums", {}).get(name) != fig.get("sha256"):
                    _err(errors, f"visualization_checksum_svg_mismatch:{name}")
                titles = [
                    "".join(el.itertext())
                    for el in root.iter()
                    if _local_tag(el.tag) == "title"
                ]
                descs = [
                    "".join(el.itertext())
                    for el in root.iter()
                    if _local_tag(el.tag) == "desc"
                ]
                if titles and fig.get("title") != titles[0]:
                    _err(errors, f"visualization_title_mismatch:{name}")
                if descs and fig.get("desc") != descs[0]:
                    _err(errors, f"visualization_desc_mismatch:{name}")
                if fig.get("aria_label") != root.attrib.get("aria-label"):
                    _err(errors, f"visualization_aria_label_mismatch:{name}")
        else:
            _err(errors, f"visualization_figure_meta_missing:{name}")

    for section in ("lane_a", "lane_b", "lane_d"):
        if section not in covered_sections:
            _err(errors, f"visualizations_raw_semantics_not_covered:{section}")

    # The required figure set must be present; additional SVGs are allowed if
    # metadata covers them and their semantics match raw.
    missing_figures = [
        name for name in EXPECTED_VISUALIZATION_FIGURES if name not in actual_names
    ]
    if missing_figures:
        _err(
            errors,
            "visualization_required_figures_missing:" + ",".join(missing_figures),
        )

    # Any SVGs in data/visualizations must mirror the notes visualizations.
    if DATA_VIZ.is_dir():
        data_svgs = sorted(DATA_VIZ.glob("*.svg"))
        for path in data_svgs:
            mirror = VIZ / path.name
            if not mirror.exists():
                _err(errors, f"data_visualization_without_notes_mirror:{path.name}")
            elif path.read_bytes() != mirror.read_bytes():
                _err(errors, f"data_visualization_mismatch:{path.name}")

    # Supplemental deterministic check by the visualizer module, if present.
    if VISUALIZER_FILE.exists():
        try:
            proc = _run(
                [sys.executable, str(VISUALIZER_FILE), "--check"], cwd=ROOT
            )
            try:
                report = json.loads(proc.stdout)
            except Exception:
                report = None
            if proc.returncode != 0 or not isinstance(report, dict) or report.get("ok") is not True or report.get("errors"):
                _err(
                    errors,
                    f"visualizer_check_failed:rc={proc.returncode}:{(proc.stdout + proc.stderr)[:400]}",
                )
            else:
                details["visualizer_check"] = {
                    "ok": report.get("ok"),
                    "checked_svg_count": report.get("checked_svg_count"),
                    "raw_sha256": report.get("raw_sha256"),
                }
        except Exception as exc:
            _err(errors, f"visualizer_check_error:{type(exc).__name__}:{exc}")

    details["visualizations"] = {
        "dir": _display_path(VIZ),
        "svg_files": actual_names,
        "metadata_present": meta_path.exists(),
        "covered_raw_sections": sorted(covered_sections),
    }


# ---------------------------------------------------------------------------
# entry point
# ---------------------------------------------------------------------------


def check() -> Dict[str, Any]:
    errors: List[str] = []
    details: Dict[str, Any] = {}
    check_required_artifacts(errors, details)
    check_claims_and_theorem_map(errors, details)
    check_git_preservation(errors, details)
    check_manifest(errors, details)
    check_verifier(errors, details)
    check_lean(errors, details)
    check_pytest(errors, details)
    check_visualizations(errors, details)
    report = {
        "overall": "PASS" if not errors else "FAIL",
        "errors": errors,
        "details": details,
        "checks": [
            "required_docs_notes_claims",
            "claims_theorem_map",
            "git_prior_artifacts_and_root_claims",
            "manifest_hashes_if_present",
            "independent_verifier_pass_tamper_30_8",
            "lean_compile_and_axioms",
            "pytest_contract_tests",
            "visualizations_accessibility_metadata_semantics",
        ],
    }
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Cwd-independent Stage-1 contract checker for Necessary Fabric"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print the checker result as JSON (always JSON in this version)",
    )
    parser.parse_args(argv)
    report = check()
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
