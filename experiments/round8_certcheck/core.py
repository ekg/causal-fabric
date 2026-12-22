"""Pure structural helpers for the independent Round-8 certificate verifier.

This module deliberately uses only the Python standard library and does not
import any sibling experiment lane.  It pins artifacts by SHA-256, resolves
claims from ledger files, extracts exact Lean declaration statements, and
checks that test-node IDs and novelty-audit excerpts are well formed.
"""

from __future__ import annotations

import ast
import csv
import hashlib
import re
from pathlib import Path, PurePosixPath

REGISTRY_SCHEMA = "round8-certcheck-v1"
GENERATED_BY = "experiments.round8_certcheck.builder"

ALLOWED_TARGETS = ("A", "B", "C")
ALLOWED_KINDS = ("proof", "counterexample", "algorithm")
ALLOWED_STATUS_LABELS = (
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
)
ALLOWED_ADVERSARIAL_VERDICTS = (
    "confirmed",
    "independently_reproduced",
    "confirmed_with_correction",
    "refutation_confirmed",
)
ALLOWED_NOVELTY_VERDICTS = (
    "search_based_novelty_gap",
    "prior_art_boundary_recorded",
    "known_prior_component",
)
PROOF_FILE_SUFFIXES = (".lean", ".md", ".py", ".txt")
IMPLEMENTATION_SUFFIXES = (".py", ".lean")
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
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_LEAN_DECL_RE = re.compile(
    r"^\s*(theorem|lemma)\s+([A-Za-z_][A-Za-z0-9_.']*)\b"
)
_MARKDOWN_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


def sha256_file(path: Path) -> str:
    """Return the lowercase SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 16), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_text(text: str) -> str:
    """Return the SHA-256 hex digest of exact UTF-8 text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def is_sha256_hex(value: object) -> bool:
    return isinstance(value, str) and bool(_SHA256_RE.fullmatch(value))


def resolve_project_path(root: Path, rel: str) -> Path:
    """Resolve a relative project path, rejecting escapes outside root."""
    if not isinstance(rel, str) or not rel:
        raise ValueError("empty or non-string path")
    posix = PurePosixPath(rel)
    if posix.is_absolute() or ".." in posix.parts:
        raise ValueError(f"path escapes project root: {rel}")
    root_resolved = root.resolve()
    resolved = (root_resolved / Path(*posix.parts)).resolve()
    try:
        resolved.relative_to(root_resolved)
    except ValueError as exc:
        raise ValueError(f"path resolves outside project root: {rel}") from exc
    return resolved


def load_claim_ledger(path: Path) -> dict[str, dict[str, str]]:
    """Load a tab-separated claims ledger keyed by unique claim ID."""
    with path.open("r", newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames is None:
            raise ValueError(f"empty claim ledger: {path}")
        missing = [col for col in CLAIM_COLUMNS if col not in reader.fieldnames]
        if missing:
            raise ValueError(f"claim ledger {path} missing columns {missing}")
        rows: dict[str, dict[str, str]] = {}
        for line_no, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"{path}:{line_no}: extra tab-separated fields")
            for column in CLAIM_COLUMNS:
                if row.get(column) is None:
                    raise ValueError(f"{path}:{line_no}: missing {column}")
            claim_id = row["id"]
            if not claim_id:
                raise ValueError(f"{path}:{line_no}: empty claim id")
            if claim_id in rows:
                raise ValueError(f"{path}:{line_no}: duplicate claim id {claim_id}")
            rows[claim_id] = row
    return rows


def split_test_node(node: object) -> tuple[str, str] | None:
    """Split ``path::test_function`` into validated relative path and name."""
    if not isinstance(node, str) or node.count("::") != 1:
        return None
    rel, func = node.split("::")
    if not rel.endswith(".py") or not re.fullmatch(r"test_[A-Za-z0-9_]+", func):
        return None
    posix = PurePosixPath(rel)
    if posix.is_absolute() or ".." in posix.parts:
        return None
    return rel, func


def test_function_names(source: str) -> set[str]:
    """Return module-level function names defined in a Python test module."""
    tree = ast.parse(source)
    return {
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def python_has_callable(source: str) -> bool:
    """Return whether a Python module defines at least one callable."""
    tree = ast.parse(source)
    return any(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        for node in tree.body
    )


def extract_lean_declaration(text: str, name: str) -> tuple[str, str] | None:
    """Extract a Lean ``theorem``/``lemma`` statement span ending at ``:=``.

    The span starts at the declaration keyword line and ends on the first line
    containing a top-level ``:=`` outside parentheses/brackets/braces.  The
    exact joined span is the machine-pinned theorem statement.
    """
    lines = text.splitlines()
    for start, line in enumerate(lines):
        match = _LEAN_DECL_RE.match(line)
        if not match or match.group(2) != name:
            continue
        depth = 0
        for end in range(start, min(len(lines), start + 80)):
            current = lines[end]
            index = 0
            while index < len(current):
                char = current[index]
                if char in "([{":
                    depth += 1
                elif char in ")]}":
                    depth = max(0, depth - 1)
                elif (
                    char == ":"
                    and index + 1 < len(current)
                    and current[index + 1] == "="
                    and depth == 0
                ):
                    return match.group(1), "\n".join(lines[start : end + 1])
                index += 1
        return None
    return None


def lean_has_sorry(text: str) -> bool:
    """Detect ``sorry``/``admit`` tokens outside Lean comments."""
    stripped = re.sub(r"/-.*?-/", "", text, flags=re.S)
    stripped = re.sub(r"--[^\n]*", "", stripped)
    return bool(re.search(r"\b(sorry|admit)\b", stripped))


def extract_markdown_section(text: str, label: str) -> str | None:
    """Extract the markdown section whose heading starts with ``label``."""
    lines = text.splitlines()
    heading_level = None
    start = None
    for index, line in enumerate(lines):
        match = _MARKDOWN_HEADING_RE.match(line)
        if not match:
            continue
        title = match.group(2)
        if (
            title == label
            or title.startswith(label + ".")
            or title.startswith(label + " ")
            or title.startswith(label + ":")
        ):
            heading_level = len(match.group(1))
            start = index
            break
    if start is None or heading_level is None:
        return None
    block = [lines[start]]
    for line in lines[start + 1 :]:
        match = _MARKDOWN_HEADING_RE.match(line)
        if match and len(match.group(1)) <= heading_level:
            break
        block.append(line)
    return "\n".join(block)
