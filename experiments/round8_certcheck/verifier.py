"""Bounded independent verifier for Round-8 proof/counterexample/algorithm
certificates.

The verifier checks exact artifact hashes, claim statement IDs and hashes,
Lean theorem declaration statements, executable pytest node IDs and bounded
test outcomes, adversarial-audit linkage and novelty-audit linkage.  It
rejects metadata-only certificates and certificates whose declared tests do
not pass.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]

_COUNTEREXAMPLE_KEYS = (
    "refuted_claim_id",
    "summary",
    "instance",
    "claimed_outcome",
    "observed_outcome",
)
_FILE_REF_FIELDS = ("proof_files", "implementation_files", "data_files")


@dataclass(frozen=True)
class VerificationPolicy:
    max_certificates: int = 64
    max_artifacts_per_certificate: int = 24
    max_file_bytes: int = 8 * 1024 * 1024
    max_test_invocations_per_certificate: int = 4
    max_total_test_invocations: int = 24
    test_timeout_seconds: int = 90
    total_test_budget_seconds: float = 240.0
    max_claim_refs: int = 8
    max_theorem_ids: int = 16
    max_excerpt_chars: int = 400


def _normalize_pytest_summary(stdout: str, stderr: str, returncode: object) -> str:
    lines = [line.strip() for line in (stdout or "").splitlines() if line.strip()]
    if not lines:
        lines = [line.strip() for line in (stderr or "").splitlines() if line.strip()]
    if not lines:
        return f"exit code {returncode}"
    last = lines[-1]
    return re.sub(r"\s+in\s+[0-9.]+s(\s*\(.*\))?$", "", last)


class PytestRunner:
    """Bounded subprocess pytest runner with per-run and total time budgets."""

    def __init__(self, root: Path, policy: VerificationPolicy):
        self.root = root
        self.policy = policy
        self.total_budget_seconds = policy.total_test_budget_seconds
        self.spent_seconds = 0.0
        self.executed = 0
        self._cache: dict[str, dict] = {}

    def run(self, node: str, timeout_seconds: int) -> dict:
        if node in self._cache:
            return dict(self._cache[node])
        remaining = self.total_budget_seconds - self.spent_seconds
        if remaining <= 0:
            return {
                "node": node,
                "returncode": None,
                "timed_out": True,
                "summary": "total test time budget exhausted",
            }
        effective_timeout = min(float(timeout_seconds), max(0.1, remaining))
        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        started = time.monotonic()
        try:
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "pytest",
                    "-q",
                    "--disable-warnings",
                    "--maxfail=1",
                    node,
                ],
                cwd=str(self.root),
                env=env,
                capture_output=True,
                text=True,
                timeout=effective_timeout,
            )
            result = {
                "node": node,
                "returncode": proc.returncode,
                "timed_out": False,
                "summary": _normalize_pytest_summary(
                    proc.stdout, proc.stderr, proc.returncode
                ),
            }
        except subprocess.TimeoutExpired:
            result = {
                "node": node,
                "returncode": None,
                "timed_out": True,
                "summary": f"timeout after {effective_timeout:g}s",
            }
        except OSError as exc:
            result = {
                "node": node,
                "returncode": None,
                "timed_out": False,
                "summary": f"runner error: {exc}",
            }
        self.spent_seconds += time.monotonic() - started
        self.executed += 1
        self._cache[node] = result
        return dict(result)


def _add(errors: list[dict], code: str, detail: str = "") -> None:
    errors.append({"code": code, "detail": detail})


def _verify_file_sha(
    root: Path,
    rel: object,
    want_sha: object,
    policy: VerificationPolicy,
    label: str,
    errors: list[dict],
    state: dict,
) -> Path | None:
    if not isinstance(rel, str) or not rel:
        _add(errors, "invalid_path", f"{label}: missing path")
        return None
    try:
        path = core.resolve_project_path(root, rel)
    except ValueError as exc:
        _add(errors, "invalid_path", f"{label}: {exc}")
        return None
    if not path.is_file():
        _add(errors, "missing_file", f"{label}: {rel}")
        return None
    size = path.stat().st_size
    if size > policy.max_file_bytes:
        _add(
            errors,
            "file_too_large",
            f"{label}: {rel} ({size} > {policy.max_file_bytes} bytes)",
        )
        return None
    if size == 0:
        _add(errors, "empty_artifact", f"{label}: {rel}")
        return None
    if not core.is_sha256_hex(want_sha):
        _add(errors, "invalid_hash", f"{label}: {rel}")
        return None
    got = core.sha256_file(path)
    if got != want_sha:
        _add(
            errors,
            "hash_mismatch",
            f"{label}: {rel} expected {want_sha} got {got}",
        )
        return None
    state["files_verified"] += 1
    return path


def _check_file_ref(
    root: Path,
    ref: object,
    policy: VerificationPolicy,
    label: str,
    errors: list[dict],
    state: dict,
) -> str | None:
    if not isinstance(ref, dict):
        _add(errors, "invalid_file_ref", f"{label}: expected object")
        return None
    rel = ref.get("path")
    path = _verify_file_sha(
        root, rel, ref.get("sha256"), policy, label, errors, state
    )
    return rel if path is not None else None


def _ensure_ledger_loaded(
    root: Path,
    ledger_rel: object,
    want_sha: object,
    policy: VerificationPolicy,
    errors: list[dict],
    state: dict,
) -> dict[str, dict[str, str]] | None:
    if not isinstance(ledger_rel, str) or not ledger_rel:
        _add(errors, "invalid_claim_ref", "missing ledger path")
        return None
    entry = state["ledgers"].get(ledger_rel)
    if entry is None:
        try:
            path = core.resolve_project_path(root, ledger_rel)
        except ValueError as exc:
            entry = {"error": f"invalid ledger path: {exc}"}
            state["ledgers"][ledger_rel] = entry
        else:
            if not path.is_file():
                entry = {"error": f"missing claim ledger: {ledger_rel}"}
            elif path.stat().st_size > policy.max_file_bytes:
                entry = {"error": f"claim ledger too large: {ledger_rel}"}
            else:
                try:
                    rows = core.load_claim_ledger(path)
                except Exception as exc:  # malformed ledger is a verifier failure
                    entry = {"error": f"invalid claim ledger {ledger_rel}: {exc}"}
                else:
                    entry = {
                        "sha256": core.sha256_file(path),
                        "rows": rows,
                    }
                    state["files_verified"] += 1
            state["ledgers"][ledger_rel] = entry
    if "error" in entry:
        _add(errors, "ledger_error", entry["error"])
        return None
    if not core.is_sha256_hex(want_sha):
        _add(errors, "invalid_hash", f"claim ledger {ledger_rel}: invalid hash")
        return None
    if entry["sha256"] != want_sha:
        _add(
            errors,
            "hash_mismatch",
            f"claim ledger {ledger_rel}: expected {want_sha} got {entry['sha256']}",
        )
        return None
    return entry["rows"]


def _check_claim_ref(
    root: Path,
    ref: object,
    policy: VerificationPolicy,
    label: str,
    errors: list[dict],
    state: dict,
) -> dict[str, str] | None:
    if not isinstance(ref, dict):
        _add(errors, "invalid_claim_ref", f"{label}: expected object")
        return None
    required = ("ledger", "ledger_sha256", "id", "statement_sha256", "status")
    missing = [key for key in required if key not in ref]
    if missing:
        _add(errors, "claim_ref_schema", f"{label}: missing {missing}")
        return None
    rows = _ensure_ledger_loaded(
        root, ref["ledger"], ref["ledger_sha256"], policy, errors, state
    )
    if rows is None:
        return None
    claim_id = ref["id"]
    row = rows.get(claim_id) if isinstance(claim_id, str) else None
    if row is None:
        _add(errors, "claim_missing", f"{label}: {ref['ledger']}::{claim_id}")
        return None
    ok = True
    if ref["status"] not in core.ALLOWED_STATUS_LABELS:
        _add(errors, "invalid_status", f"{label}: {ref['status']!r}")
        ok = False
    if row["status"] != ref["status"]:
        _add(
            errors,
            "claim_status_mismatch",
            f"{label}: {claim_id} ledger {row['status']!r} != {ref['status']!r}",
        )
        ok = False
    if row["status"] not in core.ALLOWED_STATUS_LABELS:
        _add(errors, "invalid_ledger_status", f"{label}: {claim_id} {row['status']!r}")
        ok = False
    if not core.is_sha256_hex(ref["statement_sha256"]):
        _add(errors, "invalid_hash", f"{label}: invalid statement hash")
        ok = False
    elif core.sha256_text(row["claim"]) != ref["statement_sha256"]:
        _add(
            errors,
            "claim_statement_mismatch",
            f"{label}: {claim_id} statement hash mismatch",
        )
        ok = False
    if ok:
        state["claims_checked"] += 1
        return row
    return None


def _check_lean_theorems(
    cert: dict,
    root: Path,
    policy: VerificationPolicy,
    proof_map: dict[str, str],
    errors: list[dict],
    state: dict,
) -> None:
    theorem_ids = cert.get("theorem_ids", [])
    if not isinstance(theorem_ids, list):
        _add(errors, "schema_invalid", "theorem_ids must be a list")
        return
    if len(theorem_ids) > policy.max_theorem_ids:
        _add(errors, "budget_exceeded", "too many theorem_ids")
        return
    for spec in theorem_ids:
        if not isinstance(spec, dict):
            _add(errors, "invalid_theorem_id", "theorem entry must be an object")
            continue
        name = spec.get("name")
        rel = spec.get("file")
        if not isinstance(name, str) or not isinstance(rel, str):
            _add(errors, "invalid_theorem_id", "theorem name/file missing")
            continue
        if rel not in proof_map or not rel.endswith(".lean"):
            _add(
                errors,
                "theorem_file_not_proof",
                f"{name}: {rel} is not a verified Lean proof_file",
            )
            continue
        try:
            path = core.resolve_project_path(root, rel)
            text = path.read_text(encoding="utf-8")
        except (OSError, ValueError) as exc:
            _add(errors, "theorem_file_error", f"{name}: {exc}")
            continue
        declaration = core.extract_lean_declaration(text, name)
        if declaration is None:
            _add(errors, "missing_theorem", f"{name} not found in {rel}")
            continue
        declaration_kind, statement = declaration
        if spec.get("declaration_kind") != declaration_kind:
            _add(
                errors,
                "theorem_kind_mismatch",
                f"{name}: {spec.get('declaration_kind')!r} != {declaration_kind!r}",
            )
            continue
        statement_sha = spec.get("statement_sha256")
        if not core.is_sha256_hex(statement_sha):
            _add(errors, "invalid_hash", f"{name}: invalid theorem statement hash")
            continue
        if core.sha256_text(statement) != statement_sha:
            _add(
                errors,
                "theorem_statement_mismatch",
                f"{name}: statement hash mismatch in {rel}",
            )
            continue
        state["theorems_checked"] += 1


def _check_counterexample(
    cert: dict, claim_ids: set[str], errors: list[dict]
) -> bool:
    counterexample = cert.get("counterexample")
    if not isinstance(counterexample, dict):
        _add(errors, "metadata_only", "counterexample certificate lacks witness")
        return False
    missing = [key for key in _COUNTEREXAMPLE_KEYS if key not in counterexample]
    if missing:
        _add(errors, "metadata_only", f"counterexample witness missing {missing}")
        return False
    if counterexample["refuted_claim_id"] not in claim_ids:
        _add(errors, "counterexample_claim_mismatch", "refuted_claim_id not in claim_refs")
        return False
    if not isinstance(counterexample["instance"], dict) or not counterexample["instance"]:
        _add(errors, "metadata_only", "counterexample instance must be non-empty object")
        return False
    for key in ("summary", "claimed_outcome", "observed_outcome"):
        value = counterexample[key]
        if not isinstance(value, str) or not value.strip():
            _add(errors, "metadata_only", f"counterexample {key} must be non-empty")
            return False
    if counterexample["claimed_outcome"] == counterexample["observed_outcome"]:
        _add(errors, "counterexample_outcome_equal", "claimed and observed outcomes equal")
        return False
    return True


def _check_test_invocations(
    cert: dict,
    root: Path,
    policy: VerificationPolicy,
    runner,
    errors: list[dict],
    state: dict,
    checks: dict,
) -> None:
    invocations = cert.get("test_invocations")
    if not isinstance(invocations, list) or not invocations:
        _add(errors, "metadata_only", "no executable test_invocations")
        return
    if len(invocations) > policy.max_test_invocations_per_certificate:
        _add(errors, "budget_exceeded", "too many test_invocations for certificate")
        return
    for spec in invocations:
        if not isinstance(spec, dict):
            _add(errors, "invalid_test_invocation", "test invocation must be object")
            continue
        node = spec.get("node")
        parts = core.split_test_node(node)
        if parts is None:
            _add(errors, "invalid_test_node", str(node))
            continue
        if spec.get("expected") != "pass":
            _add(errors, "invalid_test_expectation", f"{node}: expected must be 'pass'")
            continue
        rel, func = parts
        test_path = _verify_file_sha(
            root,
            rel,
            spec.get("test_file_sha256"),
            policy,
            f"test file for {node}",
            errors,
            state,
        )
        if test_path is None:
            continue
        try:
            source = test_path.read_text(encoding="utf-8")
            names = core.test_function_names(source)
        except (OSError, SyntaxError) as exc:
            _add(errors, "invalid_test_file", f"{node}: {exc}")
            continue
        if func not in names:
            _add(errors, "test_function_missing", f"{node}: {func} not defined")
            continue
        result = runner.run(node, policy.test_timeout_seconds)
        outcome = "passed" if result.get("returncode") == 0 and not result.get("timed_out") else "failed"
        record = {
            "node": node,
            "outcome": outcome,
            "returncode": result.get("returncode"),
            "summary": result.get("summary", ""),
        }
        checks["tests"].append(record)
        if result.get("timed_out"):
            _add(errors, "test_timeout", f"{node}: {record['summary']}")
        elif result.get("returncode") != 0:
            _add(errors, "failed_test", f"{node}: {record['summary']}")
        else:
            state["tests_passed"] += 1


def verify_certificate(
    cert: object,
    root: Path,
    policy: VerificationPolicy,
    runner,
    state: dict | None = None,
) -> dict:
    """Verify one machine-readable certificate; never raises for bad data."""
    state = state if state is not None else {
        "files_verified": 0,
        "claims_checked": 0,
        "theorems_checked": 0,
        "tests_passed": 0,
        "ledgers": {},
    }
    start_counts = (
        state["files_verified"],
        state["claims_checked"],
        state["theorems_checked"],
    )
    errors: list[dict] = []
    checks = {
        "files_verified": 0,
        "claims_checked": 0,
        "theorems_checked": 0,
        "tests": [],
        "adversarial": {"ok": False},
        "novelty": {"ok": False},
        "counterexample": {"ok": None},
    }
    if not isinstance(cert, dict):
        _add(errors, "invalid_certificate", "certificate must be an object")
        return {
            "certificate_id": "<invalid>",
            "target": None,
            "kind": None,
            "status": None,
            "accepted": False,
            "errors": errors,
            "checks": checks,
        }

    cert_id = cert.get("certificate_id")
    target = cert.get("target")
    kind = cert.get("kind")
    status = cert.get("status")
    if not isinstance(cert_id, str) or not cert_id.strip():
        _add(errors, "schema_invalid", "missing certificate_id")
        cert_id = "<missing>"
    if target not in core.ALLOWED_TARGETS:
        _add(errors, "schema_invalid", f"invalid target: {target!r}")
    if kind not in core.ALLOWED_KINDS:
        _add(errors, "schema_invalid", f"invalid kind: {kind!r}")
    if status not in core.ALLOWED_STATUS_LABELS:
        _add(errors, "schema_invalid", f"invalid status: {status!r}")
    for field in ("title", "model_scope"):
        if not isinstance(cert.get(field), str) or not cert[field].strip():
            _add(errors, "schema_invalid", f"{field} must be non-empty")
    assumptions = cert.get("assumptions")
    if (
        not isinstance(assumptions, list)
        or not assumptions
        or any(not isinstance(item, str) or not item.strip() for item in assumptions)
    ):
        _add(errors, "schema_invalid", "assumptions must be non-empty strings")

    evidence_fields = {field: cert.get(field, []) for field in _FILE_REF_FIELDS}
    total_raw_artifacts = 0
    for field, refs in evidence_fields.items():
        if not isinstance(refs, list):
            _add(errors, "schema_invalid", f"{field} must be a list")
            continue
        total_raw_artifacts += len(refs)
    for audit_field in ("adversarial_audit", "novelty_audit"):
        audit = cert.get(audit_field)
        if isinstance(audit, dict) and isinstance(audit.get("artifact"), dict):
            total_raw_artifacts += 1
    if total_raw_artifacts > policy.max_artifacts_per_certificate:
        _add(
            errors,
            "budget_exceeded",
            f"{total_raw_artifacts} artifacts exceed per-certificate cap",
        )
        return {
            "certificate_id": cert_id,
            "target": target,
            "kind": kind,
            "status": status,
            "accepted": False,
            "errors": errors,
            "checks": checks,
        }

    claim_refs = cert.get("claim_refs")
    if not isinstance(claim_refs, list) or not claim_refs:
        _add(errors, "metadata_only", "no claim_refs (theorem statement IDs)")
    elif len(claim_refs) > policy.max_claim_refs:
        _add(errors, "budget_exceeded", "too many claim_refs")
    else:
        for index, ref in enumerate(claim_refs):
            _check_claim_ref(
                root, ref, policy, f"claim_refs[{index}]", errors, state
            )
        if claim_refs and isinstance(claim_refs[0], dict):
            primary_status = claim_refs[0].get("status")
            if primary_status in core.ALLOWED_STATUS_LABELS and status != primary_status:
                _add(
                    errors,
                    "status_mismatch",
                    f"certificate status {status!r} != primary claim {primary_status!r}",
                )
    claim_ids = {
        ref.get("id")
        for ref in claim_refs
        if isinstance(ref, dict) and isinstance(ref.get("id"), str)
    } if isinstance(claim_refs, list) else set()

    proof_map: dict[str, str] = {}
    implementation_paths: list[str] = []
    proof_paths: list[str] = []
    for field, refs in evidence_fields.items():
        if not isinstance(refs, list):
            continue
        verified_paths: list[str] = []
        for index, ref in enumerate(refs):
            rel = _check_file_ref(
                root, ref, policy, f"{field}[{index}]", errors, state
            )
            if rel is not None:
                verified_paths.append(rel)
                if field == "proof_files":
                    proof_map[rel] = ref["sha256"]
                    proof_paths.append(rel)
                elif field == "implementation_files":
                    implementation_paths.append(rel)
        if field == "proof_files" and verified_paths:
            checks["files_verified"] += len(verified_paths)

    # Metadata-only rejection for each certificate kind.
    if kind == "proof":
        if not proof_paths:
            _add(errors, "metadata_only", "proof certificate has no verified proof file")
        elif not any(path.endswith(core.PROOF_FILE_SUFFIXES) for path in proof_paths):
            _add(errors, "metadata_only", "proof file has no proof suffix")
    elif kind == "algorithm":
        if not implementation_paths:
            _add(
                errors,
                "metadata_only",
                "algorithm certificate has no verified implementation file",
            )
        elif not any(
            path.endswith(core.IMPLEMENTATION_SUFFIXES)
            for path in implementation_paths
        ):
            _add(errors, "metadata_only", "implementation file is not Python/Lean")
        else:
            has_callable = False
            for rel in implementation_paths:
                if not rel.endswith(".py"):
                    continue
                try:
                    source = core.resolve_project_path(root, rel).read_text(
                        encoding="utf-8"
                    )
                    if core.python_has_callable(source):
                        has_callable = True
                except (OSError, SyntaxError):
                    continue
            if not has_callable:
                _add(
                    errors,
                    "metadata_only",
                    "implementation files contain no Python callable",
                )
    elif kind == "counterexample":
        checks["counterexample"]["ok"] = _check_counterexample(
            cert, claim_ids, errors
        )
    if not (proof_paths or implementation_paths or cert.get("data_files")):
        _add(errors, "metadata_only", "no verified evidence artifact")

    # Lean proofs must not contain sorry/admit.
    for rel in proof_paths:
        if rel.endswith(".lean"):
            try:
                text = core.resolve_project_path(root, rel).read_text(encoding="utf-8")
            except OSError as exc:
                _add(errors, "proof_read_error", f"{rel}: {exc}")
                continue
            if core.lean_has_sorry(text):
                _add(errors, "sorry_in_proof", f"{rel} contains sorry/admit")

    _check_lean_theorems(cert, root, policy, proof_map, errors, state)

    _check_test_invocations(cert, root, policy, runner, errors, state, checks)

    # Adversarial-audit linkage.
    adversarial = cert.get("adversarial_audit")
    adv_errors_before = len(errors)
    if not isinstance(adversarial, dict):
        _add(errors, "missing_adversarial_audit", "adversarial_audit required")
    else:
        verdict = adversarial.get("verdict")
        if verdict not in core.ALLOWED_ADVERSARIAL_VERDICTS:
            _add(
                errors,
                "adversarial_not_confirmed",
                f"verdict {verdict!r} not in accepted set",
            )
        adv_claim = _check_claim_ref(
            root,
            adversarial.get("claim_ref"),
            policy,
            "adversarial_audit.claim_ref",
            errors,
            state,
        )
        adv_artifact = _check_file_ref(
            root,
            adversarial.get("artifact"),
            policy,
            "adversarial_audit.artifact",
            errors,
            state,
        )
        checks["adversarial"] = {
            "ok": len(errors) == adv_errors_before,
            "verdict": verdict,
            "claim_id": adv_claim["id"] if adv_claim else None,
            "artifact": adv_artifact,
        }

    # Novelty-audit linkage.
    novelty = cert.get("novelty_audit")
    nov_errors_before = len(errors)
    if not isinstance(novelty, dict):
        _add(errors, "missing_novelty_audit", "novelty_audit required")
    else:
        verdict = novelty.get("verdict")
        if verdict not in core.ALLOWED_NOVELTY_VERDICTS:
            _add(
                errors,
                "novelty_not_grounded",
                f"verdict {verdict!r} not in accepted set",
            )
        nov_claim = _check_claim_ref(
            root,
            novelty.get("claim_ref"),
            policy,
            "novelty_audit.claim_ref",
            errors,
            state,
        )
        nov_artifact = _check_file_ref(
            root,
            novelty.get("artifact"),
            policy,
            "novelty_audit.artifact",
            errors,
            state,
        )
        section = novelty.get("section")
        excerpt = novelty.get("excerpt")
        if not isinstance(section, str) or not section.strip():
            _add(errors, "novelty_section_missing", "novelty section missing")
        if not isinstance(excerpt, str) or not excerpt.strip():
            _add(errors, "novelty_excerpt_missing", "novelty excerpt missing")
        elif len(excerpt) > policy.max_excerpt_chars:
            _add(errors, "novelty_excerpt_too_long", f"{len(excerpt)} chars")
        if nov_artifact is not None and isinstance(section, str) and isinstance(excerpt, str):
            try:
                text = core.resolve_project_path(root, nov_artifact).read_text(
                    encoding="utf-8"
                )
            except OSError as exc:
                _add(errors, "novelty_read_error", str(exc))
            else:
                section_text = core.extract_markdown_section(text, section)
                if section_text is None:
                    _add(
                        errors,
                        "novelty_section_missing",
                        f"{nov_artifact} has no section {section!r}",
                    )
                elif excerpt not in section_text:
                    _add(
                        errors,
                        "novelty_excerpt_missing",
                        f"excerpt not found in {nov_artifact} section {section!r}",
                    )
        checks["novelty"] = {
            "ok": len(errors) == nov_errors_before,
            "verdict": verdict,
            "claim_id": nov_claim["id"] if nov_claim else None,
            "section": section,
            "artifact": nov_artifact,
        }

    checks["files_verified"] = state["files_verified"] - start_counts[0]
    checks["claims_checked"] = state["claims_checked"] - start_counts[1]
    checks["theorems_checked"] = state["theorems_checked"] - start_counts[2]
    return {
        "certificate_id": cert_id,
        "target": target,
        "kind": kind,
        "status": status,
        "accepted": len(errors) == 0,
        "errors": errors,
        "checks": checks,
    }


def verify_registry(
    registry: object,
    root: Path = ROOT,
    policy: VerificationPolicy | None = None,
    runner=None,
) -> dict:
    """Verify a complete certificate registry under bounded budgets."""
    policy = policy or VerificationPolicy()
    registry_errors: list[dict] = []
    result = {
        "schema": core.REGISTRY_SCHEMA,
        "accepted": False,
        "registry_errors": registry_errors,
        "summary": {},
        "certificates": [],
    }
    if not isinstance(registry, dict):
        _add(registry_errors, "invalid_registry", "registry must be an object")
        return result
    if registry.get("schema") != core.REGISTRY_SCHEMA:
        _add(
            registry_errors,
            "schema_mismatch",
            f"expected {core.REGISTRY_SCHEMA!r} got {registry.get('schema')!r}",
        )
    certs = registry.get("certificates")
    if not isinstance(certs, list) or not certs:
        _add(registry_errors, "invalid_registry", "certificates must be non-empty list")
        return result
    if len(certs) > policy.max_certificates:
        _add(
            registry_errors,
            "budget_exceeded",
            f"{len(certs)} certificates exceed cap {policy.max_certificates}",
        )
        return result
    ids = [
        cert.get("certificate_id") for cert in certs if isinstance(cert, dict)
    ]
    if len(ids) != len(set(ids)):
        _add(registry_errors, "duplicate_certificate_id", "certificate IDs must be unique")
    total_planned_tests = 0
    for cert in certs:
        if isinstance(cert, dict) and isinstance(cert.get("test_invocations"), list):
            total_planned_tests += len(cert["test_invocations"])
    if total_planned_tests > policy.max_total_test_invocations:
        _add(
            registry_errors,
            "budget_exceeded",
            f"{total_planned_tests} test invocations exceed cap {policy.max_total_test_invocations}",
        )
        return result

    runner = runner or PytestRunner(root, policy)
    state = {
        "files_verified": 0,
        "claims_checked": 0,
        "theorems_checked": 0,
        "tests_passed": 0,
        "ledgers": {},
    }
    cert_results = [
        verify_certificate(cert, root, policy, runner, state) for cert in certs
    ]
    accepted_count = sum(1 for item in cert_results if item["accepted"])
    by_target: dict[str, int] = {}
    by_kind: dict[str, int] = {}
    for item in cert_results:
        if item["accepted"]:
            by_target[item["target"]] = by_target.get(item["target"], 0) + 1
            by_kind[item["kind"]] = by_kind.get(item["kind"], 0) + 1
    tests_run = sum(len(item["checks"]["tests"]) for item in cert_results)
    result["certificates"] = cert_results
    result["accepted"] = not registry_errors and accepted_count == len(cert_results)
    result["summary"] = {
        "certificates": len(cert_results),
        "accepted": accepted_count,
        "rejected": len(cert_results) - accepted_count,
        "accepted_by_target": by_target,
        "accepted_by_kind": by_kind,
        "files_verified": state["files_verified"],
        "claims_checked": state["claims_checked"],
        "theorems_checked": state["theorems_checked"],
        "test_invocations_run": tests_run,
        "tests_passed": state["tests_passed"],
        "policy": asdict(policy),
    }
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registry",
        default=str(Path(__file__).resolve().parent / "registry.json"),
    )
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    registry = json.loads(Path(args.registry).read_text(encoding="utf-8"))
    result = verify_registry(registry, Path(args.root))
    if args.out:
        Path(args.out).write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    summary = result["summary"]
    print(
        f"certcheck: accepted={result['accepted']} "
        f"certificates={summary.get('accepted', 0)}/{summary.get('certificates', 0)} "
        f"tests={summary.get('tests_passed', 0)}/{summary.get('test_invocations_run', 0)}"
    )
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
