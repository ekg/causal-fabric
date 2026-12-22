"""Deterministic builder for the X5 certificate registry.

Candidate specs name human-readable paths and ledger IDs; the builder pins
every referenced artifact, claim statement, Lean theorem declaration, test
file and audit excerpt by exact SHA-256 and validates the wiring before the
registry is written.
"""

from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path

from . import core

ROOT = Path(__file__).resolve().parents[2]


def _file_ref(root: Path, rel: str) -> dict[str, str]:
    path = core.resolve_project_path(root, rel)
    if not path.is_file():
        raise ValueError(f"missing artifact: {rel}")
    return {"path": rel, "sha256": core.sha256_file(path)}


def _claim_ref(root: Path, spec: dict) -> dict[str, str]:
    ledger_rel = spec["ledger"]
    ledger_path = core.resolve_project_path(root, ledger_rel)
    if not ledger_path.is_file():
        raise ValueError(f"missing claim ledger: {ledger_rel}")
    ledger_sha = core.sha256_file(ledger_path)
    rows = core.load_claim_ledger(ledger_path)
    claim_id = spec["id"]
    row = rows.get(claim_id)
    if row is None:
        raise ValueError(f"claim {claim_id} not found in {ledger_rel}")
    expected_status = spec.get("status")
    if expected_status is not None and expected_status != row["status"]:
        raise ValueError(
            f"claim {claim_id} status {row['status']!r} != declared {expected_status!r}"
        )
    if row["status"] not in core.ALLOWED_STATUS_LABELS:
        raise ValueError(f"claim {claim_id} has unknown status {row['status']!r}")
    return {
        "ledger": ledger_rel,
        "ledger_sha256": ledger_sha,
        "id": claim_id,
        "statement_sha256": core.sha256_text(row["claim"]),
        "status": row["status"],
    }


def _theorem_ref(
    root: Path, spec: dict, proof_sha_by_path: dict[str, str]
) -> dict[str, str]:
    name = spec["name"]
    rel = spec["file"]
    if rel not in proof_sha_by_path or not rel.endswith(".lean"):
        raise ValueError(f"theorem file {rel} is not a listed .lean proof file")
    path = core.resolve_project_path(root, rel)
    text = path.read_text(encoding="utf-8")
    declaration = core.extract_lean_declaration(text, name)
    if declaration is None:
        raise ValueError(f"Lean declaration {name} not found in {rel}")
    kind, statement = declaration
    return {
        "name": name,
        "file": rel,
        "declaration_kind": kind,
        "statement_sha256": core.sha256_text(statement),
    }


def _test_ref(root: Path, spec: dict) -> dict[str, str]:
    node = spec["node"]
    parts = core.split_test_node(node)
    if parts is None:
        raise ValueError(f"invalid test node: {node!r}")
    rel, func = parts
    path = core.resolve_project_path(root, rel)
    if not path.is_file():
        raise ValueError(f"missing test file: {rel}")
    source = path.read_text(encoding="utf-8")
    if func not in core.test_function_names(source):
        raise ValueError(f"test function {func} not found in {rel}")
    expected = spec.get("expected", "pass")
    if expected != "pass":
        raise ValueError(f"only 'pass' test expectations are registrable: {node}")
    return {
        "node": node,
        "test_file_sha256": core.sha256_file(path),
        "expected": expected,
    }


def _validate_counterexample(counterexample: object, claim_ids: set[str]) -> None:
    if not isinstance(counterexample, dict):
        raise ValueError("counterexample must be an object")
    required = (
        "refuted_claim_id",
        "summary",
        "instance",
        "claimed_outcome",
        "observed_outcome",
    )
    for key in required:
        if key not in counterexample:
            raise ValueError(f"counterexample missing {key}")
    if counterexample["refuted_claim_id"] not in claim_ids:
        raise ValueError("counterexample refuted_claim_id must be a certificate claim_ref")
    if not isinstance(counterexample["instance"], dict) or not counterexample["instance"]:
        raise ValueError("counterexample instance must be a non-empty object")
    for key in ("summary", "claimed_outcome", "observed_outcome"):
        if not isinstance(counterexample[key], str) or not counterexample[key].strip():
            raise ValueError(f"counterexample {key} must be a non-empty string")
    if counterexample["claimed_outcome"] == counterexample["observed_outcome"]:
        raise ValueError("counterexample claimed and observed outcomes must differ")


def _audit_claim_ref(root: Path, spec: dict, label: str) -> dict[str, str]:
    if not isinstance(spec, dict):
        raise ValueError(f"{label} claim_ref must be an object")
    try:
        return _claim_ref(root, spec)
    except KeyError as exc:
        raise ValueError(f"{label} claim_ref missing field {exc}") from exc


def build_certificate(root: Path, spec: dict) -> dict:
    cert = deepcopy(spec)
    for field in ("certificate_id", "title", "model_scope"):
        if not isinstance(cert.get(field), str) or not cert[field].strip():
            raise ValueError(f"certificate field {field} must be non-empty")
    if cert.get("target") not in core.ALLOWED_TARGETS:
        raise ValueError(f"invalid target in {cert['certificate_id']}")
    if cert.get("kind") not in core.ALLOWED_KINDS:
        raise ValueError(f"invalid kind in {cert['certificate_id']}")
    if cert.get("status") not in core.ALLOWED_STATUS_LABELS:
        raise ValueError(f"invalid status in {cert['certificate_id']}")
    if not isinstance(cert.get("assumptions"), list) or not cert["assumptions"]:
        raise ValueError(f"{cert['certificate_id']} needs non-empty assumptions")
    if any(not isinstance(a, str) or not a.strip() for a in cert["assumptions"]):
        raise ValueError(f"{cert['certificate_id']} has empty assumption")

    cert["claim_refs"] = [
        _claim_ref(root, ref) for ref in cert.get("claim_refs", [])
    ]
    if not cert["claim_refs"]:
        raise ValueError(f"{cert['certificate_id']} needs claim_refs")
    if cert["claim_refs"][0]["status"] != cert["status"]:
        raise ValueError(
            f"{cert['certificate_id']} status must equal primary claim status"
        )
    claim_ids = {ref["id"] for ref in cert["claim_refs"]}

    for field in ("proof_files", "implementation_files", "data_files"):
        cert[field] = [_file_ref(root, rel) for rel in cert.get(field, [])]
    proof_sha_by_path = {ref["path"]: ref["sha256"] for ref in cert["proof_files"]}

    cert["theorem_ids"] = [
        _theorem_ref(root, ref, proof_sha_by_path)
        for ref in cert.get("theorem_ids", [])
    ]

    cert["test_invocations"] = [
        _test_ref(root, ref) for ref in cert.get("test_invocations", [])
    ]
    if not cert["test_invocations"]:
        raise ValueError(f"{cert['certificate_id']} needs test_invocations")

    if cert["kind"] == "counterexample":
        _validate_counterexample(cert.get("counterexample"), claim_ids)

    adversarial = cert.get("adversarial_audit")
    if not isinstance(adversarial, dict):
        raise ValueError(f"{cert['certificate_id']} needs adversarial_audit")
    if adversarial.get("verdict") not in core.ALLOWED_ADVERSARIAL_VERDICTS:
        raise ValueError(f"{cert['certificate_id']} has invalid adversarial verdict")
    adversarial["claim_ref"] = _audit_claim_ref(
        root, adversarial.get("claim_ref"), "adversarial_audit"
    )
    adversarial["artifact"] = _file_ref(root, adversarial["artifact"])

    novelty = cert.get("novelty_audit")
    if not isinstance(novelty, dict):
        raise ValueError(f"{cert['certificate_id']} needs novelty_audit")
    if novelty.get("verdict") not in core.ALLOWED_NOVELTY_VERDICTS:
        raise ValueError(f"{cert['certificate_id']} has invalid novelty verdict")
    novelty["claim_ref"] = _audit_claim_ref(
        root, novelty.get("claim_ref"), "novelty_audit"
    )
    novelty["artifact"] = _file_ref(root, novelty["artifact"])
    artifact_path = core.resolve_project_path(root, novelty["artifact"]["path"])
    text = artifact_path.read_text(encoding="utf-8")
    section = novelty.get("section")
    excerpt = novelty.get("excerpt")
    if not isinstance(section, str) or not section.strip():
        raise ValueError(f"{cert['certificate_id']} novelty section missing")
    if not isinstance(excerpt, str) or not excerpt.strip():
        raise ValueError(f"{cert['certificate_id']} novelty excerpt missing")
    section_text = core.extract_markdown_section(text, section)
    if section_text is None:
        raise ValueError(
            f"{cert['certificate_id']} novelty section {section!r} not found"
        )
    if excerpt not in section_text:
        raise ValueError(
            f"{cert['certificate_id']} novelty excerpt not found in section {section!r}"
        )

    return cert


def build_registry(root: Path = ROOT, specs: list[dict] | None = None) -> dict:
    if specs is None:
        from .candidates import CANDIDATE_SPECS as specs
    certificates = [build_certificate(root, spec) for spec in specs]
    ids = [cert["certificate_id"] for cert in certificates]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate certificate_id in registry")
    certificates.sort(key=lambda cert: cert["certificate_id"])
    return {
        "schema": core.REGISTRY_SCHEMA,
        "generated_by": core.GENERATED_BY,
        "certificates": certificates,
    }


def registry_text(registry: dict) -> str:
    return json.dumps(registry, indent=2, sort_keys=True) + "\n"
