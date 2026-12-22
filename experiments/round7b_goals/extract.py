"""Deterministic extraction of research-state findings for Round 7B lane 10.

Inputs are read-only repository artifacts:

* ``claims.tsv`` -- the integrated claim ledger (id, claim, status, evidence,
  source, assumptions, strongest_objection, owner, round);
* ``GOALS.md`` -- living goals with objective/problem, success certificate and
  stop/redirect fields;
* ``report*.md`` -- round synthesis reports containing explicit
  "Next experiment most likely to change the answer" paragraphs and explicit
  open/unresolved statements.

The extractor is rule-based text/TSV parsing only.  It has no language model,
no network access, no randomness and no unbounded search.  Every finding keeps
the exact source path, line/row locator and the names of the rules that fired,
so every downstream goal can be audited against its source text.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[2]

CLAIMS_PATH = "claims.tsv"
GOALS_PATH = "GOALS.md"
REPORT_PATHS = (
    "report.md",
    "report_round3.md",
    "report_round4.md",
    "report_round5.md",
    "report_round6.md",
)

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

# Report file -> nominal round used for recency scoring.
REPORT_ROUND = {
    "report.md": 2,
    "report_round3.md": 3,
    "report_round4.md": 4,
    "report_round5.md": 5,
    "report_round6.md": 6,
}

STATUSES = (
    "proved",
    "independently reproduced",
    "numerically supported",
    "conjectural",
    "refuted",
)

# ---------------------------------------------------------------------------
# Rule tables (exported for tests and audit)
# ---------------------------------------------------------------------------

OPEN_QUESTION_RE = re.compile(
    r"(?i)(?:"
    r"\bwhether\b[^.]*\b(?:is|are|remains?)\s+open\b"
    r"|\bis\s+open\b"
    r"|\bare\s+open\b"
    r"|\bremains?\s+open\b"
    r"|\bstill\s+open\b"
    r"|\bleft\s+open\b"
    r"|\bopen\s+(?:question|problem|item|target)\b"
    r"|\buntested\b"
    r"|\bnot\s+established\b"
    r"|\bnot\s+proved\b"
    r"|\bno\s+closed-form\b"
    r"|\bgap\s+remains\b"
    r"|\bnot\s+solved\b"
    r"|\bunresolved\b"
    r")"
)

PRIOR_ART_GAP_RE = re.compile(
    r"(?i)(?:"
    r"\bno\s+(?:prior\s+)?source\b[^.]{0,60}\bfound\b"
    r"|\bno\s+prior\s+(?:formal|theorem|cost|model|source|reasoning)\b"
    r"|\bno\s+source\s+found\b"
    r"|\bsearch-based\b"
    r")"
)

UNVERIFIED_SOURCE_RE = re.compile(
    r"(?i)(?:"
    r"\bpreprint\b"
    r"|\bnot\s+independently\b"
    r"|\bunverified\b"
    r"|\bnot\s+verified\b"
    r"|\bnot\s+read\b"
    r"|\bnot\s+retrieved\b"
    r"|\bsnippet\b"
    r"|\breported\b"
    r"|\bnot\s+audited\b"
    r"|\bneeds\s+primary\s+verification\b"
    r"|\bnot\s+re-?read\b"
    r"|\bnot\s+fully\s+re-?executed\b"
    r")"
)

# A refuted row is in "hypothesis form" when its text states the refuted
# hypothesis (and the status labels it false), and in "result form" when the
# text itself states the refuting result/negative finding.
NEGATED_RESULT_RE = re.compile(
    r"(?i)(?:"
    r"\brefut"
    r"|\bfalse\b"
    r"|\bincorrect\b"
    r"|\bwrong\b"
    r"|\bfails?\b"
    r"|\bfails?\s+to\b"
    r"|\bnot\b"
    r"|\bno\b"
    r"|\bcannot\b"
    r"|\bnever\b"
    r"|\bspurious\b"
    r"|\bkills\b"
    r"|\bviolat"
    r"|\bincorrectly\b"
    r")"
)

EXPLICIT_TENSION_RE = re.compile(
    r"(?i)(?:"
    r"\bunresolved\b"
    r"|\bnot\s+resolved\b"
    r"|\bopen\s+item\b"
    r"|\bremains?\s+open\b"
    r"|\bstill\s+open\b"
    r"|\bleft\s+open\b"
    r"|\bcontradiction\b"
    r"|\bconflict\b"
    r")"
)

TENSION_EXCLUSION_RE = re.compile(
    r"(?i)(?:"
    r"\bno\s+unresolved\b"
    r"|\bno\s+(?:\w+\s+){0,2}(?:contradiction|conflict)\b"
    r"|\bnot\s+a\s+contradiction\b"
    r"|proof\s+by\s+contradiction"
    r"|\blower_bound\s+conflict\b"
    r"|\bconflict\s+keys\b"
    r"|\bconflicts?\s+(?:resolved|after\s+fixes)\b"
    r")"
)

UNAUDITED_SUPPORT_RE = re.compile(
    r"(?i)(?:"
    r"\bnot\s+audited\b"
    r"|\bnot\s+independently\b"
    r"|\bnot\s+verified\b"
    r"|\bunverified\b"
    r"|\bnot\s+re-?verified\b"
    r"|\bnot\s+re-?run\b"
    r"|\buntested\b"
    r"|\bnot\s+checked\b"
    r"|\bcoverage\s+gap\b"
    r"|\bresidual\s+(?:audit\s+)?risk\b"
    r"|\bnot\s+re-?enumerated\b"
    r"|\bnot\s+fully\b"
    r"|\bnot\s+settled\b"
    r")"
)

REFUTED_BOUNDARY_RE = re.compile(
    r"(?i)(?:"
    r"\bopen\b"
    r"|\bnot\s+tested\b"
    r"|\buntested\b"
    r"|\bnot\s+covered\b"
    r"|\bnot\s+ruled\s+out\b"
    r"|\bconditional\b"
    r"|\bonly\s+for\s+the\s+stated\b"
    r"|\btested\s+only\b"
    r"|\bbounded\s+search\s+does\s+not\s+prove\b"
    r"|\bcannot\s+be\s+claimed\b"
    r"|\bno\s+claim\b"
    r"|\bconjectural\b"
    r"|\bdoes\s+not\s+rule\s+out\b"
    r"|\bnot\s+settled\b"
    r")"
)

REPORT_OPEN_RE = re.compile(
    r"(?i)\b(?:unresolved|remains?\s+open|still\s+open|open\s+(?:question|problem|item|target))\b"
)

PATH_TOKEN_RE = re.compile(
    r"(?P<path>(?:[A-Za-z0-9_.-]+/)*[A-Za-z0-9_.-]+\.(?:py|json|tsv|md|lean))"
    r"(?P<node>::[A-Za-z0-9_:*./-]+)?"
)
LANE_PREFIX_RE = re.compile(r"\b(experiments/[A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)?)/")


# ---------------------------------------------------------------------------
# Data records
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Claim:
    id: str
    claim: str
    status: str
    evidence: str
    source: str
    assumptions: str
    strongest_objection: str
    owner: str
    round_raw: str
    row_number: int
    round: int | None = None


@dataclass(frozen=True)
class GoalSpec:
    id: str
    title: str
    why: str
    problem: str
    objective: str
    success_certificate: str
    stop_redirect: str
    line: int
    source_path: str = GOALS_PATH

    @property
    def objective_text(self) -> str:
        return self.objective or self.problem


@dataclass(frozen=True)
class Finding:
    id: str
    kind: str
    subtype: str
    title: str
    detail: str
    source_path: str
    source_locator: str
    claim_id: str | None = None
    status: str | None = None
    round: int | None = None
    evidence_paths: tuple[str, ...] = ()
    signals: tuple[str, ...] = ()
    assumptions: str = ""
    objective: str = ""
    acceptance_prose: str = ""
    stop_redirect: str = ""
    references: tuple[str, ...] = ()
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "kind": self.kind,
            "subtype": self.subtype,
            "title": self.title,
            "detail": self.detail,
            "source_path": self.source_path,
            "source_locator": self.source_locator,
            "claim_id": self.claim_id,
            "status": self.status,
            "round": self.round,
            "evidence_paths": list(self.evidence_paths),
            "signals": list(self.signals),
            "assumptions": self.assumptions,
            "objective": self.objective,
            "acceptance_prose": self.acceptance_prose,
            "stop_redirect": self.stop_redirect,
            "references": list(self.references),
            "extra": dict(self.extra),
        }


@dataclass(frozen=True)
class Extraction:
    claims: tuple[Claim, ...]
    goals: tuple[GoalSpec, ...]
    findings: tuple[Finding, ...]
    protocol_text: str
    counts: dict
    source_files: tuple[str, ...]

    def findings_by_kind(self, kind: str) -> list[Finding]:
        return [f for f in self.findings if f.kind == kind]

    def summary(self) -> dict:
        return {
            "claims_total": len(self.claims),
            "goals_total": len(self.goals),
            "findings_total": len(self.findings),
            "counts": dict(self.counts),
            "source_files": list(self.source_files),
        }


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def parse_round(raw: str | None) -> int | None:
    """Parse the leading integer of the ledger ``round`` field (e.g. 5B -> 5)."""
    if not raw:
        return None
    match = re.match(r"\s*(\d+)", raw)
    return int(match.group(1)) if match else None


def short_title(text: str, limit: int = 150) -> str:
    flat = re.sub(r"\s+", " ", text.replace("**", "")).strip()
    if len(flat) <= limit:
        return flat
    cut = flat[: limit - 3]
    if " " in cut:
        cut = cut.rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:") + "..."


def extract_evidence_paths(text: str, root: Path = ROOT) -> tuple[str, ...]:
    """Extract repository-relative paths mentioned in an evidence string.

    Bare filenames such as ``notes.md`` or ``results.json`` are prefixed with
    the unique ``experiments/<lane>/`` prefix found in the same string when
    that resolves to an existing path; otherwise bare filenames are resolved
    relative to the repository root.  ``path::node`` suffixes are stripped.
    Returns deduplicated paths in first-occurrence order.
    """
    if not text:
        return ()
    lanes = []
    for match in LANE_PREFIX_RE.finditer(text):
        lane = match.group(1).rstrip("/")
        if lane not in lanes:
            lanes.append(lane)
    out: list[str] = []
    for match in PATH_TOKEN_RE.finditer(text):
        path = match.group("path")
        if path.startswith(("http", ".")):
            continue
        candidate = path
        if "/" not in path and lanes:
            resolved = [f"{lane}/{path}" for lane in lanes if (root / lane / path).exists()]
            if resolved:
                candidate = resolved[0]
            elif len(lanes) == 1:
                candidate = f"{lanes[0]}/{path}"
        if candidate not in out:
            out.append(candidate)
    return tuple(out)


def _path_exists(root: Path, rel: str) -> bool:
    p = root / rel
    return p.exists()


@lru_cache(maxsize=8)
def _compiled_id_pattern(ids_tuple: tuple[str, ...]) -> re.Pattern:
    ordered = sorted(ids_tuple, key=lambda s: (-len(s), s))
    return re.compile(
        r"(?<![A-Za-z0-9_-])(" + "|".join(re.escape(cid) for cid in ordered) + r")(?![A-Za-z0-9_-])"
    )


def _reference_ids(text: str, all_ids: Iterable[str], self_id: str | None = None) -> tuple[str, ...]:
    """Find explicit claim-ID mentions in text, deterministic by first position."""
    if not text:
        return ()
    ids_tuple = tuple(sorted(all_ids))
    if not ids_tuple:
        return ()
    pattern = _compiled_id_pattern(ids_tuple)
    found: list[tuple[int, str]] = []
    seen: set[str] = set()
    for match in pattern.finditer(text):
        cid = match.group(1)
        if cid == self_id:
            continue
        if cid not in seen:
            seen.add(cid)
            found.append((match.start(), cid))
    found.sort()
    return tuple(cid for _, cid in found)


# ---------------------------------------------------------------------------
# Parsers
# ---------------------------------------------------------------------------


def parse_claims(root: Path = ROOT) -> tuple[Claim, ...]:
    path = root / CLAIMS_PATH
    rows: list[Claim] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if tuple(reader.fieldnames or ()) != CLAIM_COLUMNS:
            raise ValueError(f"unexpected claims.tsv header: {reader.fieldnames!r}")
        for row_number, row in enumerate(reader, start=2):
            status = (row.get("status") or "").strip()
            if status not in STATUSES:
                raise ValueError(f"unknown claim status {status!r} at row {row_number}")
            cid = (row.get("id") or "").strip()
            if not cid:
                raise ValueError(f"empty claim id at row {row_number}")
            rows.append(
                Claim(
                    id=cid,
                    claim=(row.get("claim") or "").strip(),
                    status=status,
                    evidence=(row.get("evidence") or "").strip(),
                    source=(row.get("source") or "").strip(),
                    assumptions=(row.get("assumptions") or "").strip(),
                    strongest_objection=(row.get("strongest_objection") or "").strip(),
                    owner=(row.get("owner") or "").strip(),
                    round_raw=(row.get("round") or "").strip(),
                    row_number=row_number,
                    round=parse_round(row.get("round")),
                )
            )
    return tuple(rows)


def _parse_goal_fields(body: list[tuple[int, str]]) -> tuple[dict[str, str], int]:
    fields: dict[str, str] = {}
    current: str | None = None
    current_lines: list[str] = []
    start_line = body[0][0] if body else 0
    field_re = re.compile(
        r"^\*\*(Why|Problem|Objective|Success certificate|Stop/redirect):\*\*\s*(.*)$"
    )

    def flush() -> None:
        nonlocal current, current_lines
        if current is not None:
            fields[current] = " ".join(line.strip() for line in current_lines).strip()
        current = None
        current_lines = []

    for line_no, raw_line in body:
        line = raw_line.strip()
        match = field_re.match(line)
        if match:
            flush()
            current = match.group(1).lower().replace(" ", "_").replace("/", "_")
            current_lines = [match.group(2).strip()]
            start_line = line_no
        elif current is not None and line:
            current_lines.append(line)
    flush()
    return fields, start_line


def parse_goals(root: Path = ROOT) -> tuple[tuple[GoalSpec, ...], str]:
    text = (root / GOALS_PATH).read_text(encoding="utf-8")
    lines = text.splitlines()
    sections: list[dict] = []
    current: dict | None = None
    for line_no, line in enumerate(lines, start=1):
        if line.startswith("## "):
            if current is not None:
                sections.append(current)
            current = {"heading": line[3:].strip(), "line": line_no, "body": []}
        elif current is not None:
            current["body"].append((line_no, line))
    if current is not None:
        sections.append(current)

    goals: list[GoalSpec] = []
    protocol_text = ""
    for section in sections:
        heading = section["heading"]
        goal_match = re.match(r"^(G\d+)\s+[—–-]\s+(.+)$", heading)
        if not goal_match:
            if heading.lower().startswith("goal-definition protocol"):
                protocol_text = " ".join(line.strip() for _, line in section["body"] if line.strip())
            continue
        gid, title = goal_match.group(1), goal_match.group(2).strip()
        fields, _start_line = _parse_goal_fields(section["body"])
        goals.append(
            GoalSpec(
                id=gid,
                title=title,
                why=fields.get("why", ""),
                problem=fields.get("problem", ""),
                objective=fields.get("objective", ""),
                success_certificate=fields.get("success_certificate", ""),
                stop_redirect=fields.get("stop_redirect", ""),
                line=section["line"],
                source_path=GOALS_PATH,
            )
        )
    return tuple(goals), protocol_text


def _extract_next_experiments(report_name: str, lines: list[str], round_no: int | None) -> list[Finding]:
    findings: list[Finding] = []
    label = "**Next experiment most likely to change the answer:**"
    ordinal = 0
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if label in line:
            ordinal += 1
            start_line = idx + 1
            after = line.split(label, 1)[1].strip()
            parts = [after] if after else []
            j = idx + 1
            while j < len(lines):
                nxt = lines[j].strip()
                if not nxt or nxt.startswith("**") or nxt.startswith("#"):
                    break
                parts.append(nxt)
                j += 1
            detail = re.sub(r"\s+", " ", " ".join(parts).replace("**", "")).strip()
            findings.append(
                Finding(
                    id=f"NEXT:{Path(report_name).stem}:{ordinal}",
                    kind="next_experiment",
                    subtype="report_next_experiment",
                    title=f"Next experiment in {report_name}: {short_title(detail, 140)}",
                    detail=detail,
                    source_path=report_name,
                    source_locator=f"line {start_line}",
                    round=round_no,
                    evidence_paths=(report_name,),
                    signals=("next_experiment_label",),
                    objective=detail,
                    stop_redirect=(
                        "Stop after one bounded evaluation wave with no new proved/refuted claim "
                        "or executable test; record the obstruction and redirect. Follow GOALS.md: "
                        "do not repeat alternatives after two rounds without a new invariant."
                    ),
                )
            )
            idx = j
        else:
            idx += 1
    return findings


def _extract_report_open_statements(report_name: str, lines: list[str], round_no: int | None) -> list[Finding]:
    findings: list[Finding] = []
    ordinal = 0
    for line_no, line in enumerate(lines, start=1):
        if "unresolved" in line.lower() and "no unresolved" in line.lower():
            continue
        for match in REPORT_OPEN_RE.finditer(line):
            before = line[max(0, match.start() - 12) : match.start()].lower()
            if before.rstrip().endswith("no "):
                continue
            ordinal += 1
            detail = re.sub(r"\s+", " ", line.replace("**", "")).strip()
            findings.append(
                Finding(
                    id=f"OPEN:REPORT:{Path(report_name).stem}:{ordinal}",
                    kind="open_conjecture",
                    subtype="report_open_question",
                    title=f"Open statement in {report_name}: {short_title(detail, 140)}",
                    detail=detail,
                    source_path=report_name,
                    source_locator=f"line {line_no}",
                    round=round_no,
                    evidence_paths=(report_name,),
                    signals=("report_open_marker", match.group(0).lower()),
                    objective=detail,
                    stop_redirect=(
                        "Stop after a bounded search or proof attempt with no new claim or "
                        "declared scope reduction; record the obstruction and redirect. "
                        "Do not infer impossibility from a failed search."
                    ),
                )
            )
            break  # one finding per report line
    return findings


# ---------------------------------------------------------------------------
# Claim classification
# ---------------------------------------------------------------------------


def classify_conjecture(claim: Claim) -> tuple[str, tuple[str, ...]]:
    blob = f"{claim.claim} || {claim.strongest_objection}"
    if OPEN_QUESTION_RE.search(blob):
        return "open_question", ("open_question_pattern",)
    if PRIOR_ART_GAP_RE.search(blob):
        return "prior_art_gap", ("prior_art_gap_pattern",)
    if UNVERIFIED_SOURCE_RE.search(blob):
        return "unverified_source", ("unverified_source_pattern",)
    return "conjectural_statement", ("fallback_conjectural",)


def classify_refuted(claim: Claim) -> tuple[str, tuple[str, ...]]:
    text = claim.claim.strip()
    if text.lower().startswith("hypothesis:"):
        return "hypothesis_form", ("hypothesis_prefix",)
    if NEGATED_RESULT_RE.search(text):
        return "result_form", ("negated_result_marker",)
    return "hypothesis_form", ("unnegated_hypothesis",)


def explicit_tension_signals(text: str) -> tuple[str, ...]:
    signals: list[str] = []
    for match in EXPLICIT_TENSION_RE.finditer(text):
        phrase = match.group(0).lower()
        context = text[max(0, match.start() - 80) : min(len(text), match.end() + 140)].lower()
        if TENSION_EXCLUSION_RE.search(context):
            continue
        if phrase in ("conflict", "contradiction"):
            # A local "conflict" with no negation/resolution marker is ambiguous;
            # this corpus uses conflict mostly inside proof/feature-key reports.
            # Only keep explicit contradiction/conflict when the clause says it
            # is unresolved/open, or when "conflict" is not a resolved note.
            window = text[max(0, match.start() - 40) : min(len(text), match.end() + 40)].lower()
            if "resolved" in window:
                continue
            if phrase == "conflict" and "unresolved" not in context and "open" not in context:
                continue
        if phrase not in signals:
            signals.append(phrase)
    return tuple(signals)


# ---------------------------------------------------------------------------
# Main extraction
# ---------------------------------------------------------------------------


def extract_all(root: Path = ROOT) -> Extraction:
    claims = parse_claims(root)
    goals, protocol_text = parse_goals(root)
    all_claim_ids = [c.id for c in claims]
    findings: list[Finding] = []
    source_files = [CLAIMS_PATH, GOALS_PATH]
    for report in REPORT_PATHS:
        if (root / report).exists():
            source_files.append(report)

    # GOALS.md objectives.
    for goal in goals:
        objective = goal.objective_text
        acceptance = goal.success_certificate
        findings.append(
            Finding(
                id=f"GOALS:{goal.id}",
                kind="goal_objective",
                subtype="goals_md",
                title=f"{goal.id} — {goal.title}",
                detail=" ".join(part for part in (goal.why, goal.problem, goal.objective) if part),
                source_path=GOALS_PATH,
                source_locator=f"line {goal.line}",
                evidence_paths=(GOALS_PATH,),
                signals=("goals_md_section",),
                assumptions="Declared in GOALS.md; see objective, certificate and stop/redirect fields.",
                objective=objective,
                acceptance_prose=acceptance,
                stop_redirect=goal.stop_redirect,
            )
        )

    # Reports: next experiments and explicit open statements.
    for report in REPORT_PATHS:
        path = root / report
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        round_no = REPORT_ROUND.get(report)
        findings.extend(_extract_next_experiments(report, lines, round_no))
        findings.extend(_extract_report_open_statements(report, lines, round_no))

    # Claims: conjectures, refutations and unresolved tensions.
    refuted_hypothesis_form: list[str] = []
    refuted_result_form: list[str] = []
    for claim in claims:
        evidence_paths = extract_evidence_paths(claim.evidence, root)
        refs = _reference_ids(
            f"{claim.claim} {claim.assumptions} {claim.strongest_objection}",
            all_claim_ids,
            self_id=claim.id,
        )
        if claim.status == "conjectural":
            subtype, signals = classify_conjecture(claim)
            findings.append(
                Finding(
                    id=f"CLAIM:{claim.id}",
                    kind="open_conjecture",
                    subtype=subtype,
                    title=f"{claim.id}: {short_title(claim.claim, 140)}",
                    detail=claim.claim,
                    source_path=CLAIMS_PATH,
                    source_locator=f"row {claim.row_number} (id {claim.id})",
                    claim_id=claim.id,
                    status=claim.status,
                    round=claim.round,
                    evidence_paths=evidence_paths,
                    signals=signals,
                    assumptions=claim.assumptions,
                    objective=claim.claim,
                    acceptance_prose=(
                        f"Resolve {claim.id} with new evidence under declared assumptions "
                        f"({claim.assumptions or 'see claim row'}) and record a terminal status "
                        f"with a test or checker; preserve the strongest objection."
                    ),
                    stop_redirect=(
                        "Stop after one bounded search/proof attempt with no new claim, "
                        "failed counterexample or scope reduction; record obstruction and "
                        "redirect. Do not promote an unverified source to a premise."
                    ),
                    references=refs,
                    extra={"owner": claim.owner, "evidence": claim.evidence, "source": claim.source,
                           "strongest_objection": claim.strongest_objection},
                )
            )
            continue

        if claim.status == "refuted":
            form, form_signals = classify_refuted(claim)
            if form == "hypothesis_form":
                refuted_hypothesis_form.append(claim.id)
            else:
                refuted_result_form.append(claim.id)
            findings.append(
                Finding(
                    id=f"CLAIM:{claim.id}",
                    kind="refuted_hypothesis",
                    subtype=form,
                    title=f"{claim.id} (refuted, {form}): {short_title(claim.claim, 120)}",
                    detail=claim.claim,
                    source_path=CLAIMS_PATH,
                    source_locator=f"row {claim.row_number} (id {claim.id})",
                    claim_id=claim.id,
                    status=claim.status,
                    round=claim.round,
                    evidence_paths=evidence_paths,
                    signals=form_signals,
                    assumptions=claim.assumptions,
                    objective=claim.claim,
                    stop_redirect=(
                        "Do not re-assert the refuted hypothesis without new evidence; "
                        "scope any redirect to the residual boundary stated in the objection."
                    ),
                    references=refs,
                    extra={"owner": claim.owner, "evidence": claim.evidence, "source": claim.source,
                           "strongest_objection": claim.strongest_objection},
                )
            )
            boundary = REFUTED_BOUNDARY_RE.search(claim.strongest_objection or "")
            tension = explicit_tension_signals(claim.claim + " " + claim.strongest_objection)
            if tension:
                findings.append(
                    Finding(
                        id=f"TENSION:{claim.id}",
                        kind="unresolved_contradiction",
                        subtype="explicit_unresolved",
                        title=f"Unresolved tension in {claim.id}: {short_title(claim.strongest_objection, 140)}",
                        detail=f"Refuted claim: {claim.claim} || Residual objection: {claim.strongest_objection}",
                        source_path=CLAIMS_PATH,
                        source_locator=f"row {claim.row_number} (id {claim.id})",
                        claim_id=claim.id,
                        status=claim.status,
                        round=claim.round,
                        evidence_paths=evidence_paths,
                        signals=tension,
                        assumptions=claim.assumptions,
                        objective=(
                            f"Resolve or scope-pin the open part of refuted claim {claim.id}: "
                            f"{claim.strongest_objection}"
                        ),
                        acceptance_prose=(
                            "Discharge the open/unresolved clause with a proved/refuted/independently "
                            "reproduced claim or an explicit scope condition plus a test."
                        ),
                        stop_redirect=(
                            "Stop after two evaluation cycles with unchanged progress signature; "
                            "record the obstruction and redirect to a narrower question. Keep the "
                            "refuted status and its residual scope caveat."
                        ),
                        references=refs,
                        extra={"owner": claim.owner, "evidence": claim.evidence, "source": claim.source,
                               "strongest_objection": claim.strongest_objection},
                    )
                )
            elif boundary:
                findings.append(
                    Finding(
                        id=f"TENSION:{claim.id}",
                        kind="unresolved_contradiction",
                        subtype="refuted_open_boundary",
                        title=f"Refuted boundary {claim.id}: {short_title(claim.strongest_objection, 140)}",
                        detail=(
                            f"Refuted claim: {claim.claim} || Residual boundary: "
                            f"{claim.strongest_objection}"
                        ),
                        source_path=CLAIMS_PATH,
                        source_locator=f"row {claim.row_number} (id {claim.id})",
                        claim_id=claim.id,
                        status=claim.status,
                        round=claim.round,
                        evidence_paths=evidence_paths,
                        signals=("refuted_boundary_pattern", boundary.group(0).lower()),
                        assumptions=claim.assumptions,
                        objective=(
                            f"Test the residual boundary of refuted claim {claim.id} without "
                            f"re-asserting it: {claim.strongest_objection}"
                        ),
                        acceptance_prose=(
                            f"Either refute the boundary with a bounded witness/test or replace "
                            f"it by a scoped conditional claim; cite evidence under {CLAIMS_PATH}."
                        ),
                        stop_redirect=(
                            "Stop after a bounded witness/search or proof of the residual boundary; "
                            "if no certificate is found, keep the refutation scoped and redirect; "
                            "do not claim impossibility from a failed search."
                        ),
                        references=refs,
                        extra={"owner": claim.owner, "evidence": claim.evidence, "source": claim.source,
                               "strongest_objection": claim.strongest_objection},
                    )
                )
            continue

        # Non-refuted, non-conjectural claim: extract explicit or unaudited tensions.
        tension = explicit_tension_signals(f"{claim.claim} || {claim.strongest_objection}")
        if tension:
            findings.append(
                Finding(
                    id=f"TENSION:{claim.id}",
                    kind="unresolved_contradiction",
                    subtype="explicit_unresolved",
                    title=f"Unresolved tension in {claim.id}: {short_title(claim.strongest_objection, 140)}",
                    detail=f"Claim: {claim.claim} || Strongest objection: {claim.strongest_objection}",
                    source_path=CLAIMS_PATH,
                    source_locator=f"row {claim.row_number} (id {claim.id})",
                    claim_id=claim.id,
                    status=claim.status,
                    round=claim.round,
                    evidence_paths=evidence_paths,
                    signals=tension,
                    assumptions=claim.assumptions,
                    objective=(
                        f"Resolve or scope-pin the open part of claim {claim.id}: "
                        f"{claim.strongest_objection}"
                    ),
                    acceptance_prose=(
                        "Discharge the open/unresolved clause with a proved/refuted/independently "
                        "reproduced claim or an explicit scope condition plus a test."
                    ),
                    stop_redirect=(
                        "Stop after two evaluation cycles with unchanged progress signature; "
                        "record the obstruction and redirect to a narrower question. Keep the "
                        "original claim's scope caveat in the ledger."
                    ),
                    references=refs,
                    extra={"owner": claim.owner, "evidence": claim.evidence, "source": claim.source,
                           "strongest_objection": claim.strongest_objection},
                )
            )
        else:
            unaudited = UNAUDITED_SUPPORT_RE.search(claim.strongest_objection or "")
            if claim.status in ("proved", "independently reproduced", "numerically supported") and unaudited:
                findings.append(
                    Finding(
                        id=f"TENSION:{claim.id}",
                        kind="unresolved_contradiction",
                        subtype="unaudited_support",
                        title=f"Unaudited support caveat in {claim.id}: {short_title(claim.strongest_objection, 130)}",
                        detail=f"Claim: {claim.claim} || Caveat: {claim.strongest_objection}",
                        source_path=CLAIMS_PATH,
                        source_locator=f"row {claim.row_number} (id {claim.id})",
                        claim_id=claim.id,
                        status=claim.status,
                        round=claim.round,
                        evidence_paths=evidence_paths,
                        signals=("unaudited_support_pattern", unaudited.group(0).lower()),
                        assumptions=claim.assumptions,
                        objective=(
                            f"Audit or bound the unaudited support caveat in {claim.id}: "
                            f"{claim.strongest_objection}"
                        ),
                        acceptance_prose=(
                            "Add an independent checker/test or clearly scope the caveat in the "
                            "claim; record the bounded audit result."
                        ),
                        stop_redirect=(
                            "Stop after a bounded audit with no new evidence or scope change; "
                            "do not upgrade to 'proved' without a checker; redirect to a "
                            "self-contained finite witness."
                        ),
                        references=refs,
                        extra={"owner": claim.owner, "evidence": claim.evidence, "source": claim.source,
                               "strongest_objection": claim.strongest_objection},
                    )
                )

    # Ledger-level status-form ambiguity.
    if refuted_hypothesis_form or refuted_result_form:
        findings.append(
            Finding(
                id="LEDGER:REFUTED_STATUS_FORMS",
                kind="unresolved_contradiction",
                subtype="ledger_status_ambiguity",
                title="claims.tsv refuted rows mix hypothesis form and refutation-result form",
                detail=(
                    f"{len(refuted_hypothesis_form)} refuted rows state the refuted hypothesis "
                    f"(e.g. {', '.join(refuted_hypothesis_form[:4]) or 'none'}), while "
                    f"{len(refuted_result_form)} refuted rows state the refuting result "
                    f"(e.g. {', '.join(refuted_result_form[:4]) or 'none'}). A consumer cannot "
                    "infer the truth value of row text from status='refuted' alone."
                ),
                source_path=CLAIMS_PATH,
                source_locator="rows with status='refuted'",
                status="refuted",
                round=max((c.round or 0 for c in claims if c.status == "refuted"), default=None),
                evidence_paths=(CLAIMS_PATH,),
                signals=("refuted_form_ambiguity",),
                assumptions="Ledger parsing convention observed on the current claims.tsv.",
                objective=(
                    "Disambiguate claims.tsv refuted-string convention: choose one row geometry "
                    "(hypothesis form with refutation evidence, or result form) and keep goal "
                    "extraction deterministic across both conventions."
                ),
                acceptance_prose=(
                    "Add a convention check in extraction tests and a documented normalization "
                    "rule for both refuted-row forms; existing rows remain untouched unless "
                    "separately migrated."
                ),
                stop_redirect=(
                    "If ledger-wide migration is out of scope, retain both forms with explicit "
                    "form tags and stop; do not silently rewrite old claims."
                ),
                extra={
                    "hypothesis_form_ids": sorted(refuted_hypothesis_form),
                    "result_form_ids": sorted(refuted_result_form),
                    "hypothesis_form_count": len(refuted_hypothesis_form),
                    "result_form_count": len(refuted_result_form),
                },
            )
        )

    counts: dict[str, object] = {}
    for finding in findings:
        key = finding.kind
        counts[key] = int(counts.get(key, 0)) + 1
    subtype_counts: dict[str, int] = {}
    for finding in findings:
        key = f"{finding.kind}/{finding.subtype}"
        subtype_counts[key] = subtype_counts.get(key, 0) + 1
    counts["by_subtype"] = subtype_counts
    return Extraction(
        claims=claims,
        goals=goals,
        findings=tuple(findings),
        protocol_text=protocol_text,
        counts=counts,
        source_files=tuple(source_files),
    )
