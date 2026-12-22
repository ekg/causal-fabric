"""Deterministic completeness predicate for Round-8 proof certificates.

A Round-8 frontier result is accepted only by a complete proof certificate, not
by the bare existence of notes or test files.  This module validates the
machine-readable certificate structure and hash-binds each declared proof,
adversarial-replication and source-audit artifact to the file on disk.  It is a
pure function over the certificate JSON, the repository root and TSV ledgers:
it does not execute commands, run pytest/Lean, modify files or read a clock.

Certificate schema ``round8_proof_certificate_v1`` requires:

* a declared model: common fields plus track-specific encoding/interface
  fields and an explicit hypothesis list;
* a hash-bound proof artifact plus a non-empty theorem statement, result kind,
  author lane and strongest objection;
* at least one terminal claim row whose evidence references the proof artifact
  or certificate id;
* an independent adversarial replication (lane distinct from the author,
  outcome ``confirmed``, terminal ``independently reproduced`` claim row);
* a primary-source novelty audit artifact under ``sources/`` with declared
  closest prior work and accepted novelty outcome;
* verification: exact test nodes with hashes, a Lean artifact or an explicit
  waiver with substitute test nodes, a hash-bound checker and at least one
  declared passed command record.

Tests and Lean/command records are still supporting evidence: semantic review
of the proof remains external.  The predicate only guarantees that a claimed
acceptance has the complete, bound certificate surface and cannot be satisfied
by files and test names alone.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any

CERT_SCHEMA = "round8_proof_certificate_v1"
GOAL_ID = "mxyg3lem-z1tb6w"
TRACKS = ("A", "B", "C")
CERT_STATUSES = ("proved", "refuted")
RESULT_KINDS = ("theorem", "counterexample", "reduction")
ADVERSARIAL_OUTCOMES = ("confirmed", "refuted")
ACCEPTED_NOVELTY_OUTCOMES = ("novel", "partially_novel")
ALL_NOVELTY_OUTCOMES = ("novel", "partially_novel", "prior_art")
CLAIM_COLUMNS = (
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
)
TERMINAL_CLAIM_STATUSES = ("proved", "refuted", "independently reproduced")
PROOF_CLAIM_STATUSES_BY_CERT = {
    "proved": ("proved", "independently reproduced"),
    "refuted": ("refuted", "independently reproduced"),
}
ADVERSARIAL_CLAIM_STATUSES = ("independently reproduced",)
SOURCE_CLAIM_STATUSES = ("proved", "independently reproduced")

MODEL_COMMON_FIELDS = ("summary", "cost_unit")
MODEL_FIELDS_BY_TRACK = {
    "A": (
        "rule_scope",
        "boundary",
        "n_encoding",
        "slp_size_convention",
        "time_encoding",
        "field",
        "output",
        "uniformity",
        "query_model",
    ),
    "B": (
        "rule_scope",
        "boundary",
        "n_encoding",
        "slp_size_convention",
        "time_encoding",
        "field",
        "output",
        "uniformity",
        "query_model",
    ),
    "C": (
        "replacement_class",
        "observation_semantics",
        "feedback_semantics",
        "interface_protocol",
        "clock_accounting",
    ),
}
REQUIRED_CERT_KEYS = (
    "schema",
    "certificate_id",
    "goal_id",
    "track",
    "theorem_id",
    "status",
    "result_kind",
    "statement",
    "author_lane",
    "strongest_objection",
    "model",
    "proof",
    "claims",
    "adversarial_replication",
    "source_novelty",
    "verification",
)


def _nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _nonempty_str_list(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) > 0
        and all(_nonempty_str(item) for item in value)
    )


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def safe_rel_path(root: Path, path: Any) -> tuple[Path | None, str | None]:
    """Resolve a declared relative path strictly inside ``root``."""
    if not _nonempty_str(path):
        return None, "path_missing"
    candidate = Path(path)
    if candidate.is_absolute():
        return None, f"path_not_relative:{path}"
    if any(part == ".." for part in candidate.parts):
        return None, f"path_contains_parent:{path}"
    resolved = (root / candidate).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError:
        return None, f"path_escapes_root:{path}"
    return resolved, None


def load_claim_rows(path: Path) -> tuple[list[dict[str, str]] | None, str | None]:
    if not path.is_file():
        return None, "missing_claim_ledger"
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            fields = set(reader.fieldnames or ())
            if not set(CLAIM_COLUMNS).issubset(fields):
                return None, "invalid_claim_ledger_header"
            rows = []
            for row in reader:
                rows.append(
                    {
                        key: (value or "").strip()
                        for key, value in row.items()
                        if key is not None
                    }
                )
            return rows, None
    except (OSError, csv.Error, UnicodeDecodeError):
        return None, "unreadable_claim_ledger"


def claim_row_fingerprint(row: dict[str, str]) -> str:
    keys = (
        "id",
        "claim",
        "status",
        "evidence",
        "source",
        "assumptions",
        "strongest_objection",
        "owner",
        "round",
    )
    return sha256_text(canonical_json({key: row.get(key, "") for key in keys}))


def file_has_test(path: Path, test_name: str | None = None) -> bool:
    if not path.is_file():
        return False
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    if test_name:
        pattern = r"^[ \t]*def\s+" + re.escape(test_name) + r"\s*\("
    else:
        pattern = r"^[ \t]*def\s+test_[A-Za-z0-9_]*\s*\("
    return bool(re.search(pattern, text, re.MULTILINE))


def _check_hash(
    reasons: list[str],
    root: Path,
    spec: dict,
    path_key: str,
    hash_key: str,
    code_prefix: str,
    resolved: dict[str, str],
) -> Path | None:
    raw_path = spec.get(path_key)
    resolved_path, err = safe_rel_path(root, raw_path)
    if err:
        reasons.append(f"{code_prefix}_path_invalid:{err}")
        return None
    if resolved_path is None or not resolved_path.is_file():
        reasons.append(f"{code_prefix}_missing:{raw_path}")
        return None
    actual = sha256_file(resolved_path)
    declared = spec.get(hash_key)
    if not _nonempty_str(declared):
        reasons.append(f"{code_prefix}_hash_missing")
    elif declared.lower() != actual:
        reasons.append(f"{code_prefix}_sha256_mismatch:{raw_path}")
    resolved[str(raw_path)] = actual or ""
    return resolved_path


def _validate_claim_entries(
    reasons: list[str],
    root: Path,
    entries: list,
    allowed_statuses: tuple[str, ...],
    bind_strings: tuple[str, ...],
    code_prefix: str,
    cache: dict[Path, tuple[list[dict[str, str]] | None, str | None]],
) -> list[dict]:
    if not isinstance(entries, list) or len(entries) == 0:
        reasons.append(f"{code_prefix}_claims_empty")
        return []
    observations: list[dict] = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            reasons.append(f"{code_prefix}_claim_entry_invalid:{index}")
            continue
        ledger_raw = entry.get("ledger")
        claim_id = entry.get("claim_id")
        if not _nonempty_str(ledger_raw) or not _nonempty_str(claim_id):
            reasons.append(f"{code_prefix}_claim_entry_fields_missing:{index}")
            continue
        ledger_path, err = safe_rel_path(root, ledger_raw)
        if err or ledger_path is None:
            reasons.append(f"{code_prefix}_ledger_path_invalid:{err or ledger_raw}")
            continue
        if ledger_path not in cache:
            cache[ledger_path] = load_claim_rows(ledger_path)
        rows, load_err = cache[ledger_path]
        if load_err or rows is None:
            reasons.append(f"{code_prefix}_ledger_invalid:{ledger_raw}:{load_err}")
            continue
        matches = [row for row in rows if row.get("id", "") == claim_id]
        if not matches:
            reasons.append(f"{code_prefix}_claim_not_found:{claim_id}")
            continue
        row = matches[0]
        missing = [col for col in CLAIM_COLUMNS if not row.get(col, "")]
        if missing:
            reasons.append(f"{code_prefix}_claim_missing_fields:{claim_id}:{','.join(missing)}")
            continue
        status = row.get("status", "")
        if status not in allowed_statuses:
            reasons.append(f"{code_prefix}_claim_status_not_allowed:{claim_id}:{status}")
            continue
        evidence = row.get("evidence", "")
        if bind_strings and not any(token and token in evidence for token in bind_strings):
            reasons.append(f"{code_prefix}_claim_evidence_not_bound:{claim_id}")
            continue
        observations.append(
            {
                "claim_id": claim_id,
                "status": status,
                "ledger": str(ledger_raw),
                "fingerprint": claim_row_fingerprint(row),
            }
        )
    return observations


def _validate_test_entries(
    reasons: list[str],
    root: Path,
    entries: Any,
    code_prefix: str,
    resolved: dict[str, str],
) -> list[dict]:
    if not isinstance(entries, list) or len(entries) == 0:
        reasons.append(f"{code_prefix}_tests_empty")
        return []
    observations: list[dict] = []
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            reasons.append(f"{code_prefix}_test_entry_invalid:{index}")
            continue
        raw_path = entry.get("path")
        test_name = entry.get("test_name")
        if not _nonempty_str(raw_path) or not _nonempty_str(test_name):
            reasons.append(f"{code_prefix}_test_entry_fields_missing:{index}")
            continue
        path, err = safe_rel_path(root, raw_path)
        if err or path is None:
            reasons.append(f"{code_prefix}_test_path_invalid:{err or raw_path}")
            continue
        checked = _check_hash(
            reasons,
            root,
            entry,
            "path",
            "sha256",
            f"{code_prefix}_test",
            resolved,
        )
        if checked is None:
            continue
        if not file_has_test(path, test_name):
            reasons.append(f"{code_prefix}_test_function_missing:{raw_path}::{test_name}")
            continue
        observations.append(
            {
                "path": str(raw_path),
                "test_name": test_name,
                "sha256": resolved.get(str(raw_path)),
            }
        )
    return observations


def verify_certificate(
    root: Path | str,
    certificate_path: str,
    expected_goal_id: str | None = None,
    allowed_tracks: tuple[str, ...] | list[str] | None = None,
    allowed_statuses: tuple[str, ...] | list[str] | None = None,
) -> dict:
    """Validate one proof certificate and return a deterministic report.

    ``complete`` is True only when every required component is present, bound
    to the current bytes on disk and internally consistent.  ``reasons`` lists
    stable machine-readable failure codes in check order.
    """
    root_path = Path(root).resolve()
    reasons: list[str] = []
    resolved: dict[str, str] = {}
    report: dict[str, Any] = {
        "schema": CERT_SCHEMA,
        "path": str(certificate_path),
        "exists": False,
        "certificate_sha256": None,
        "certificate_id": None,
        "goal_id": None,
        "track": None,
        "status": None,
        "result_kind": None,
        "author_lane": None,
        "adversarial_lane": None,
        "source_lane": None,
        "adversarial_outcome": None,
        "novelty": None,
        "resolved_hashes": resolved,
        "reasons": reasons,
        "complete": False,
    }
    path, path_err = safe_rel_path(root_path, certificate_path)
    if path_err:
        reasons.append(f"certificate_path_invalid:{path_err}")
        return report
    if path is None or not path.is_file():
        reasons.append("missing_certificate")
        return report
    report["exists"] = True
    try:
        raw_text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        reasons.append(f"certificate_unreadable:{type(exc).__name__}")
        return report
    report["certificate_sha256"] = sha256_text(raw_text)
    try:
        cert = json.loads(raw_text)
    except json.JSONDecodeError:
        reasons.append("certificate_invalid_json")
        return report
    if not isinstance(cert, dict):
        reasons.append("certificate_root_not_object")
        return report

    missing_keys = [key for key in REQUIRED_CERT_KEYS if key not in cert]
    if missing_keys:
        reasons.append("certificate_missing_keys:" + ",".join(missing_keys))
    if cert.get("schema") != CERT_SCHEMA:
        reasons.append(f"certificate_schema_invalid:{cert.get('schema')}")
    if not _nonempty_str(cert.get("certificate_id")):
        reasons.append("certificate_id_missing")
    report["certificate_id"] = cert.get("certificate_id")
    goal_id = cert.get("goal_id")
    report["goal_id"] = goal_id
    if not _nonempty_str(goal_id):
        reasons.append("goal_id_missing")
    elif expected_goal_id is not None and goal_id != expected_goal_id:
        reasons.append(f"goal_id_mismatch:{goal_id}")
    track = cert.get("track")
    report["track"] = track
    if track not in TRACKS:
        reasons.append(f"track_invalid:{track}")
    elif allowed_tracks is not None and track not in set(allowed_tracks):
        reasons.append(f"track_not_allowed:{track}")
    status = cert.get("status")
    report["status"] = status
    if status not in CERT_STATUSES:
        reasons.append(f"status_invalid:{status}")
    elif allowed_statuses is not None and status not in set(allowed_statuses):
        reasons.append(f"status_not_allowed:{status}")
    result_kind = cert.get("result_kind")
    report["result_kind"] = result_kind
    if result_kind not in RESULT_KINDS:
        reasons.append(f"result_kind_invalid:{result_kind}")
    for key in ("theorem_id", "statement", "author_lane", "strongest_objection"):
        if not _nonempty_str(cert.get(key)):
            reasons.append(f"{key}_missing")
    author_lane = cert.get("author_lane")
    report["author_lane"] = author_lane

    # --- declared model -------------------------------------------------
    model = cert.get("model")
    if not isinstance(model, dict):
        reasons.append("model_missing")
    else:
        for key in MODEL_COMMON_FIELDS:
            if not _nonempty_str(model.get(key)):
                reasons.append(f"model_field_missing:{key}")
        hypotheses = model.get("hypotheses")
        if not isinstance(hypotheses, list) or not all(
            _nonempty_str(item) for item in hypotheses
        ):
            reasons.append("model_hypotheses_invalid")
        if track in TRACKS:
            for key in MODEL_FIELDS_BY_TRACK[track]:
                if not _nonempty_str(model.get(key)):
                    reasons.append(f"model_field_missing:{key}")

    # --- proof artifact and claims -------------------------------------
    proof = cert.get("proof")
    if not isinstance(proof, dict):
        reasons.append("proof_missing")
        proof_artifact = None
    else:
        proof_artifact = proof.get("artifact") if _nonempty_str(proof.get("artifact")) else None
        if proof_artifact is None:
            reasons.append("proof_artifact_missing")
        else:
            _check_hash(reasons, root_path, proof, "artifact", "artifact_sha256", "proof", resolved)
        if not _nonempty_str(proof.get("locator")):
            reasons.append("proof_locator_missing")

    claim_cache: dict[Path, tuple[list[dict[str, str]] | None, str | None]] = {}
    cert_id = cert.get("certificate_id") if _nonempty_str(cert.get("certificate_id")) else ""
    bind_tokens = tuple(token for token in (proof_artifact, cert_id) if token)
    claim_allowed = PROOF_CLAIM_STATUSES_BY_CERT.get(status, TERMINAL_CLAIM_STATUSES)
    proof_claim_obs = _validate_claim_entries(
        reasons,
        root_path,
        cert.get("claims"),
        claim_allowed,
        bind_tokens,
        "proof_claim",
        claim_cache,
    )
    report["proof_claims"] = proof_claim_obs

    # --- independent adversarial replication ---------------------------
    adv = cert.get("adversarial_replication")
    adv_artifact = None
    if not isinstance(adv, dict):
        reasons.append("adversarial_replication_missing")
    else:
        adv_lane = adv.get("lane")
        report["adversarial_lane"] = adv_lane
        if not _nonempty_str(adv_lane):
            reasons.append("adversarial_lane_missing")
        elif _nonempty_str(author_lane) and adv_lane == author_lane:
            reasons.append("adversarial_lane_not_independent")
        outcome = adv.get("outcome")
        report["adversarial_outcome"] = outcome
        if outcome not in ADVERSARIAL_OUTCOMES:
            reasons.append(f"adversarial_outcome_invalid:{outcome}")
        elif outcome != "confirmed":
            reasons.append(f"adversarial_outcome_not_confirmed:{outcome}")
        if not _nonempty_str(adv.get("scope")):
            reasons.append("adversarial_scope_missing")
        adv_artifact = adv.get("artifact") if _nonempty_str(adv.get("artifact")) else None
        if adv_artifact is None:
            reasons.append("adversarial_artifact_missing")
        else:
            _check_hash(
                reasons,
                root_path,
                adv,
                "artifact",
                "artifact_sha256",
                "adversarial",
                resolved,
            )
        adv_bind = tuple(token for token in (adv_artifact, cert_id) if token)
        report["adversarial_claims"] = _validate_claim_entries(
            reasons,
            root_path,
            adv.get("claims"),
            ADVERSARIAL_CLAIM_STATUSES,
            adv_bind,
            "adversarial_claim",
            claim_cache,
        )

    # --- primary-source novelty audit ----------------------------------
    novelty = cert.get("source_novelty")
    source_artifact = None
    if not isinstance(novelty, dict):
        reasons.append("source_novelty_missing")
    else:
        source_lane = novelty.get("lane")
        report["source_lane"] = source_lane
        if not _nonempty_str(source_lane):
            reasons.append("source_lane_missing")
        elif _nonempty_str(author_lane) and source_lane == author_lane:
            reasons.append("source_lane_not_independent")
        source_artifact = (
            novelty.get("artifact") if _nonempty_str(novelty.get("artifact")) else None
        )
        if source_artifact is None:
            reasons.append("source_artifact_missing")
        else:
            parts = Path(source_artifact).parts
            if not parts or parts[0] != "sources":
                reasons.append(f"source_artifact_not_under_sources:{source_artifact}")
            _check_hash(
                reasons,
                root_path,
                novelty,
                "artifact",
                "artifact_sha256",
                "source",
                resolved,
            )
        outcome = novelty.get("novelty")
        report["novelty"] = outcome
        if outcome not in ALL_NOVELTY_OUTCOMES:
            reasons.append(f"source_novelty_invalid:{outcome}")
        elif outcome not in ACCEPTED_NOVELTY_OUTCOMES:
            reasons.append(f"source_novelty_not_accepted:{outcome}")
        if not _nonempty_str_list(novelty.get("closest_prior_work")):
            reasons.append("source_closest_prior_work_missing")
        source_bind = tuple(token for token in (source_artifact, cert_id) if token)
        report["source_claims"] = _validate_claim_entries(
            reasons,
            root_path,
            novelty.get("claims"),
            SOURCE_CLAIM_STATUSES,
            source_bind,
            "source_claim",
            claim_cache,
        )

    # --- verification: tests, Lean or waiver, checker, command records --
    verification = cert.get("verification")
    if not isinstance(verification, dict):
        reasons.append("verification_missing")
    else:
        report["verification_tests"] = _validate_test_entries(
            reasons,
            root_path,
            verification.get("tests"),
            "verification",
            resolved,
        )
        lean = verification.get("lean")
        if not isinstance(lean, dict):
            reasons.append("lean_or_waiver_missing")
        elif lean.get("waived") is True:
            if "artifact" in lean:
                reasons.append("lean_waiver_ambiguous")
            if not _nonempty_str(lean.get("reason")):
                reasons.append("lean_waiver_reason_missing")
            _validate_test_entries(
                reasons,
                root_path,
                lean.get("substitute_tests"),
                "lean_waiver_substitute",
                resolved,
            )
        elif "waived" in lean and lean.get("waived") is not True:
            reasons.append("lean_waived_field_invalid")
        else:
            raw_lean = lean.get("artifact")
            if not _nonempty_str(raw_lean):
                reasons.append("lean_or_waiver_missing")
            else:
                if not str(raw_lean).startswith("proofs/lean/"):
                    reasons.append(f"lean_artifact_not_under_proofs_lean:{raw_lean}")
                _check_hash(
                    reasons,
                    root_path,
                    lean,
                    "artifact",
                    "sha256",
                    "lean",
                    resolved,
                )
                if not _nonempty_str(lean.get("declaration")):
                    reasons.append("lean_declaration_missing")
        checker = verification.get("checker")
        if not isinstance(checker, dict):
            reasons.append("checker_missing")
        else:
            _check_hash(
                reasons,
                root_path,
                checker,
                "path",
                "sha256",
                "checker",
                resolved,
            )
        commands = verification.get("commands")
        if not isinstance(commands, list) or len(commands) == 0:
            reasons.append("verification_commands_empty")
        else:
            for index, entry in enumerate(commands):
                if not isinstance(entry, dict):
                    reasons.append(f"verification_command_invalid:{index}")
                    continue
                if not _nonempty_str(entry.get("command")):
                    reasons.append(f"verification_command_missing_command:{index}")
                if not _nonempty_str(entry.get("summary")):
                    reasons.append(f"verification_command_missing_summary:{index}")
                result = entry.get("result")
                if result != "passed":
                    reasons.append(f"verification_command_not_passed:{index}:{result}")

    report["reasons"] = reasons
    report["complete"] = len(reasons) == 0
    return report


def certificate_completeness_summary(report: dict) -> dict:
    """Return a small deterministic projection used in criterion observations."""
    return {
        "path": report.get("path"),
        "exists": report.get("exists"),
        "certificate_sha256": report.get("certificate_sha256"),
        "certificate_id": report.get("certificate_id"),
        "track": report.get("track"),
        "status": report.get("status"),
        "complete": report.get("complete"),
        "reasons": list(report.get("reasons") or []),
        "resolved_hashes": dict(report.get("resolved_hashes") or {}),
    }


def _main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    parser.add_argument("--certificate", required=True)
    parser.add_argument("--goal-id", default=None)
    parser.add_argument("--track", action="append", choices=list(TRACKS), default=None)
    args = parser.parse_args(argv)
    report = verify_certificate(
        Path(args.root),
        args.certificate,
        expected_goal_id=args.goal_id,
        allowed_tracks=tuple(args.track) if args.track else None,
    )
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True))
    return 0 if report["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(_main())
