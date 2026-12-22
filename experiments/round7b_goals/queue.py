"""Deterministic goal candidate generation and prioritisation for lane 10.

The queue is derived from :mod:`experiments.round7b_goals.extract` findings
using fixed category bases, subtype adjustments, recency, goal alignment,
evidence-existence and cross-source keyword bonuses.  No randomness, model
call or wall-clock input is used; ties break lexicographically by category
order and goal id, so repeated runs on the same corpus are byte-identical.

Acceptance targets use the declared future-workspace convention
``experiments/goal_<slug>/`` and ``tests/test_goal_<slug>.py``.  These are
proposals for the next wave, not assertions that the files exist now.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .extract import (
    CLAIMS_PATH,
    REPORT_PATHS,
    ROOT,
    Extraction,
    Finding,
    extract_all,
)

DEFAULT_MAX_GOALS = 24
DEFAULT_STALE_AFTER_EVALUATIONS = 2
DEFAULT_STALE_AFTER_SECONDS = 7 * 24 * 3600
EVIDENCE_STATUSES = ("proved", "independently reproduced", "numerically supported")
TERMINAL_STATUSES = ("proved", "refuted", "independently reproduced")

CATEGORY_ORDER = {
    "goal_objective": 0,
    "next_experiment": 1,
    "open_question": 2,
    "unresolved_tension": 3,
    "redirect_from_refutation": 4,
    "source_verification": 5,
    "meta_ledger_ambiguity": 6,
}

CATEGORY_BASE = {
    "goal_objective": 100,
    "next_experiment": 70,
    "open_question": 52,
    "unresolved_tension": 48,
    "redirect_from_refutation": 44,
    "source_verification": 30,
    "meta_ledger_ambiguity": 58,
}

SUBTYPE_ADJ = {
    "goals_md": 0,
    "report_next_experiment": 0,
    "open_question": 14,
    "prior_art_gap": 0,
    "report_open_question": 8,
    "unverified_source": 0,
    "explicit_unresolved": 12,
    "unaudited_support": 2,
    "refuted_open_boundary": 4,
    "ledger_status_ambiguity": -5,
}

# Keyword sets used only for deterministic alignment to GOALS.md open targets.
GOAL_TERMS = {
    "G1": (
        "clock-free",
        "clock",
        "time-invariant",
        "time invariant",
        "layer-specific",
        "phase",
        "interaction",
        "protocol",
        "handshake",
        "event structure",
        "event-driven",
        "asynchronous",
        "quiescence",
        "interface",
        "interfaces",
        "sensor",
        "actuator",
        "partial observation",
        "don't care",
        "feedback",
        "wake",
    ),
    "G2": (
        "compressed",
        "compression",
        "grammar",
        "slp",
        "nonlinear",
        "predict",
        "prediction",
        "predictor",
        "query",
        "queries",
        "spacetime",
        "hardness",
        "reduction",
        "circuit",
        "tiling",
        "permutive",
        "monotone",
        "nilpotent",
        "affine",
        "additive",
        "memoization",
        "cone",
        "initial row",
        "block ca",
    ),
}

STOPWORDS = frozenset(
    """a an the and or in on for with by as is are be that this it its from at not no
    than then which whose can may has have into over under per via using use used when
    where while all any each both more most less least only also some such same other
    new two three one first second we our their there these those of to as if but so
    does do did can could would should will would about across after before between
    within without claim claims status proved refuted conjectural supported evidence
    source assumptions objection strongest round lane report goal target""".split()
)

TOKEN_RE = re.compile(r"[a-z0-9]+")


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def significant_tokens(text: str) -> frozenset[str]:
    return frozenset(
        token for token in TOKEN_RE.findall(text.lower()) if len(token) >= 3 and token not in STOPWORDS
    )


def align_to_goal(finding: Finding) -> str | None:
    """Return ``G1``/``G2`` by keyword-term presence in the finding text."""
    if finding.kind == "goal_objective" and finding.id.startswith("GOALS:"):
        return finding.id.split(":", 1)[1]
    text = " ".join(
        (
            finding.title,
            finding.detail,
            finding.objective,
            finding.acceptance_prose,
            finding.assumptions,
            " ".join(finding.signals),
        )
    ).lower()
    counts = {}
    for gid, terms in GOAL_TERMS.items():
        counts[gid] = sum(1 for term in terms if re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", text))
    if counts["G1"] == 0 and counts["G2"] == 0:
        return None
    if counts["G1"] > counts["G2"]:
        return "G1"
    if counts["G2"] > counts["G1"]:
        return "G2"
    return None


def category_for(finding: Finding) -> str | None:
    if finding.kind == "goal_objective":
        return "goal_objective"
    if finding.kind == "next_experiment":
        return "next_experiment"
    if finding.kind == "open_conjecture":
        if finding.subtype == "conjectural_statement":
            return None
        if finding.subtype == "unverified_source":
            return "source_verification"
        return "open_question"
    if finding.kind == "unresolved_contradiction":
        if finding.subtype == "refuted_open_boundary":
            return "redirect_from_refutation"
        if finding.subtype == "ledger_status_ambiguity":
            return "meta_ledger_ambiguity"
        return "unresolved_tension"
    if finding.kind == "refuted_hypothesis":
        return None
    return None


def slugify(text: str, limit: int = 56) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    if len(slug) > limit:
        slug = slug[:limit].rstrip("_")
    return slug or "goal"


def split_sentences(text: str) -> list[str]:
    chunks = [c.strip() for c in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", text).strip()) if c.strip()]
    return chunks


def candidate_id(finding: Finding, category: str) -> str:
    if category == "goal_objective":
        return finding.id  # GOALS:G1, GOALS:G2
    suffix = finding.claim_id or finding.id.split(":", 1)[-1]
    prefix = {
        "next_experiment": "NEXT",
        "open_question": "OPEN",
        "unresolved_tension": "TENSION",
        "redirect_from_refutation": "REDIRECT",
        "source_verification": "VERIFY",
        "meta_ledger_ambiguity": "META",
    }[category]
    if finding.id.startswith("OPEN:REPORT:"):
        return finding.id
    if category == "meta_ledger_ambiguity":
        return "META:LEDGER_REFUTED_FORMS"
    return f"{prefix}:{suffix}"


def _acceptance_slug(finding: Finding, category: str) -> str:
    if category == "goal_objective":
        if finding.id == "GOALS:G1":
            return "g1_clock_free_interaction"
        if finding.id == "GOALS:G2":
            return "g2_compressed_nonlinear_prediction"
    return slugify(finding.claim_id or finding.id.replace(":REPORT:", "_").replace(":", "_"))


def build_acceptance(finding: Finding, category: str) -> dict:
    slug = _acceptance_slug(finding, category)
    target_dir = f"experiments/goal_{slug}"
    target_test = f"tests/test_goal_{slug}.py"
    files = [f"{target_dir}/notes.md"]
    tests = [target_test]
    claims = [
        {
            "source": f"{target_dir}/claims.tsv",
            "evidence_contains": f"{target_dir}/",
            "status_in": list(EVIDENCE_STATUSES),
        }
    ]
    if (
        finding.kind == "open_conjecture"
        and finding.status == "conjectural"
        and finding.claim_id
    ):
        claims.append(
            {
                "source": CLAIMS_PATH,
                "claim_id": finding.claim_id,
                "status_in": list(TERMINAL_STATUSES),
            }
        )
    criteria: list[str] = []
    if category == "goal_objective":
        criteria.extend(split_sentences(finding.acceptance_prose))
        criteria.append(
            f"Deliver a machine-readable certificate and test node under {target_dir}/ and {target_test}; "
            "record lane claims with evidence containing that directory."
        )
    elif category == "source_verification":
        criteria.append(
            f"Check the primary source behind {finding.claim_id or finding.id} in a bounded lookup; "
            "record exact quotation/page or record that access failed and keep status unverified."
        )
        criteria.append(
            "Do not promote the source claim to a premise without an independent extraction; "
            f"write evidence under {target_dir}/ and record a lane claim."
        )
    elif category == "unresolved_tension":
        criteria.append(
            f"Discharge or scope-pin the unresolved clause from {finding.claim_id or finding.id} "
            "with a new claim plus test/checker; preserve the original caveat."
        )
        criteria.append(
            f"Target artifacts: {target_dir}/notes.md, {target_test}, {target_dir}/claims.tsv."
        )
    elif category == "redirect_from_refutation":
        criteria.append(
            f"Test the residual boundary of refuted claim {finding.claim_id} under a bounded cap; "
            "either refute the boundary with a witness/test or state a precise conditional scope."
        )
        criteria.append(
            "Never re-assert the refuted hypothesis; record the new boundary claim with evidence."
        )
    elif category == "meta_ledger_ambiguity":
        criteria.append(
            "Document one refuted-row convention and add a deterministic extraction regression test "
            "covering both hypothesis-form and result-form rows."
        )
        criteria.append(
            "Do not silently rewrite historical rows; record any migration as a separate claim."
        )
    else:  # next_experiment / open_question
        criteria.append(
            f"Address the objective with a bounded certificate: {finding.objective or finding.detail}"
        )
        criteria.append(
            f"Provide notes, an executable test/checker at {target_test}, and a lane claim under "
            f"{target_dir}/claims.tsv referencing {target_dir}/."
        )
    if finding.claim_id:
        criteria.append(
            f"Cite {finding.claim_id} and its strongest objection verbatim in the new evidence note."
        )
    return {
        "workspace": target_dir,
        "files": files,
        "tests": tests,
        "claims": claims,
        "criteria": criteria,
    }


def _candidate_evidence(finding: Finding, root: Path) -> list[str]:
    paths: list[str] = []

    def add(path: str) -> None:
        if path and path not in paths:
            paths.append(path)

    add(finding.source_path)
    for path in finding.evidence_paths:
        add(path)
    return paths


def _base_score(finding: Finding, category: str, aligned: str | None, root: Path) -> tuple[int, dict]:
    base = CATEGORY_BASE[category]
    subtype_adj = SUBTYPE_ADJ.get(finding.subtype, 0)
    round_adj = 3 * (finding.round or 0) if category != "goal_objective" else 0
    goal_align_bonus = 6 if aligned else 0
    existing_evidence = [p for p in finding.evidence_paths if (root / p).exists()]
    evidence_bonus = min(4, len(existing_evidence))
    claim_id = finding.claim_id or ""
    owner_low = str(finding.extra.get("owner", "")).lower()
    source_audit_penalty = (
        -20
        if "SOURCE" in claim_id or "source" in owner_low or "audit" in owner_low
        else 0
    )
    score = base + subtype_adj + round_adj + goal_align_bonus + evidence_bonus + source_audit_penalty
    return score, {
        "category_base": base,
        "subtype_adjustment": subtype_adj,
        "round_adjustment": round_adj,
        "goal_alignment_bonus": goal_align_bonus,
        "evidence_bonus": evidence_bonus,
        "existing_evidence_count": len(existing_evidence),
        "source_audit_penalty": source_audit_penalty,
    }


def build_candidates(extraction: Extraction, root: Path = ROOT) -> list[dict]:
    """Return the full scored candidate pool (not truncated by max_goals)."""
    all_tokens: dict[str, frozenset[str]] = {}
    for finding in extraction.findings:
        all_tokens[finding.id] = significant_tokens(
            f"{finding.title} {finding.detail} {finding.objective} {finding.assumptions}"
        )

    by_source: dict[str, Finding] = {}
    for finding in extraction.findings:
        category = category_for(finding)
        if category is None:
            continue
        source_key = finding.claim_id or finding.id
        prior = by_source.get(source_key)
        if prior is None:
            by_source[source_key] = finding
            continue
        prior_cat = category_for(prior)
        prior_rank = CATEGORY_ORDER[prior_cat] if prior_cat else 99
        if CATEGORY_ORDER[category] < prior_rank:
            by_source[source_key] = finding

    candidates: list[dict] = []
    for finding in by_source.values():
        category = category_for(finding)
        if category is None:
            continue
        aligned = align_to_goal(finding)
        score, factors = _base_score(finding, category, aligned, root)
        tokens = all_tokens.get(finding.id, frozenset())
        related: list[str] = []
        for other in extraction.findings:
            if other.id == finding.id:
                continue
            other_tokens = all_tokens.get(other.id, frozenset())
            if not tokens or not other_tokens:
                continue
            inter = tokens & other_tokens
            if len(inter) >= 3 and len(inter) / min(len(tokens), len(other_tokens)) >= 0.25:
                related.append(other.id)
        related.sort()
        cross_bonus = min(6, len(related))
        score += cross_bonus
        factors["cross_source_bonus"] = cross_bonus
        factors["related_finding_count"] = len(related)
        factors["related_finding_ids"] = related[:8]
        goal_id = candidate_id(finding, category)
        candidates.append(
            {
                "id": goal_id,
                "source_finding_id": finding.id,
                "category": category,
                "subtype": finding.subtype,
                "score": score,
                "priority_factors": factors,
                "aligned_goal": f"GOALS:{aligned}" if aligned else None,
                "finding": finding,
            }
        )
    candidates.sort(
        key=lambda c: (-c["score"], CATEGORY_ORDER[c["category"]], c["id"])
    )
    return candidates


def _dedupe_paths(paths: list[str], limit: int = 24) -> list[str]:
    out: list[str] = []
    for path in paths:
        if path and path not in out:
            out.append(path)
        if len(out) >= limit:
            break
    return out


def _would_cycle(adjacency: dict[str, list[str]], start: str, target: str) -> bool:
    """Return True if adding edge start -> target would form a cycle."""
    if start == target:
        return True
    stack = [target]
    seen: set[str] = set()
    while stack:
        node = stack.pop()
        if node == start:
            return True
        if node in seen:
            continue
        seen.add(node)
        stack.extend(adjacency.get(node, ()))
    return False


def _finalize_dependencies(goals: list[dict]) -> list[dict]:
    ids = {goal["id"] for goal in goals}
    claim_to_goal: dict[str, str] = {}
    for goal in goals:
        claim_id = goal.get("source_claim_id")
        if claim_id and goal["category"] != "goal_objective":
            claim_to_goal[claim_id] = goal["id"]

    adjacency: dict[str, list[str]] = {goal["id"]: [] for goal in goals}
    # Leaves first: explicit claim-ID references discovered in extracted text.
    for goal in goals:
        if goal["category"] == "goal_objective":
            continue
        refs = goal.pop("_references", ())
        deps: list[str] = []
        for ref in refs:
            target = claim_to_goal.get(ref)
            if target and target != goal["id"] and target not in deps:
                if not _would_cycle(adjacency, goal["id"], target):
                    deps.append(target)
                    adjacency[goal["id"]].append(target)
                else:
                    goal.setdefault("dropped_cycle_edges", []).append(f"{goal['id']}->{target}")
        goal["depends_on"] = sorted(deps)
    # Umbrella GOALS objectives decompose into aligned selected subgoals.
    for goal in goals:
        if goal["category"] != "goal_objective":
            continue
        aligned_deps = sorted(
            other["id"]
            for other in goals
            if other["id"] != goal["id"]
            and other["category"] != "goal_objective"
            and other.get("aligned_goal") == goal["id"]
        )
        goal["depends_on"] = aligned_deps
        for dep in aligned_deps:
            adjacency[goal["id"]].append(dep)
    # Clean fields and check no dangling ids.
    for goal in goals:
        goal["depends_on"] = sorted(dep for dep in goal.get("depends_on", []) if dep in ids)
        goal.pop("_references", None)
    return goals


def build_queue(
    root: Path = ROOT,
    max_goals: int = DEFAULT_MAX_GOALS,
    extraction: Extraction | None = None,
) -> dict:
    if extraction is None:
        extraction = extract_all(root)
    candidates = build_candidates(extraction, root)
    selected = candidates[: max(0, int(max_goals))]

    # Enrich umbrella-objective evidence with the evidence of aligned findings.
    aligned_evidence: dict[str, list[str]] = {}
    for candidate in candidates:
        target = candidate["aligned_goal"]
        if not target:
            continue
        aligned_evidence.setdefault(target, [])
        finding: Finding = candidate["finding"]
        aligned_evidence[target].extend([finding.source_path, *finding.evidence_paths])

    goals: list[dict] = []
    for rank, candidate in enumerate(selected, start=1):
        finding: Finding = candidate["finding"]
        category = candidate["category"]
        goal_id = candidate["id"]
        evidence = _candidate_evidence(finding, root)
        if category == "goal_objective":
            evidence.extend(aligned_evidence.get(goal_id, []))
            evidence.extend(["report_round6.md", CLAIMS_PATH])
        evidence = _dedupe_paths(evidence)
        evidence = [path for path in evidence if (root / path).exists()]
        acceptance = build_acceptance(finding, category)
        round_value = finding.round if finding.round is not None else 0
        goal = {
            "id": goal_id,
            "priority": rank,
            "priority_score": int(candidate["score"]),
            "priority_factors": candidate["priority_factors"],
            "category": category,
            "subtype": finding.subtype,
            "title": finding.title,
            "objective": finding.objective or finding.detail,
            "model_assumptions": finding.assumptions
            or "No extra assumptions beyond the cited source; see evidence_paths and source_locator.",
            "aligned_goal": candidate["aligned_goal"],
            "source_refs": [
                {
                    "path": finding.source_path,
                    "locator": finding.source_locator,
                    "claim_id": finding.claim_id,
                    "status": finding.status,
                    "round": finding.round,
                }
            ],
            "evidence_paths": evidence,
            "acceptance": acceptance,
            "stop_redirect": finding.stop_redirect
            or (
                "Stop after two evaluation cycles with unchanged progress signature; "
                "record the obstruction and redirect to a narrower question."
            ),
            "depends_on": [],
            "stale_after_evaluations": DEFAULT_STALE_AFTER_EVALUATIONS,
            "stale_after_seconds": DEFAULT_STALE_AFTER_SECONDS,
            "requires_external_scheduler": True,
            "source_claim_id": finding.claim_id,
            "round": finding.round,
            "evidence_status": finding.status,
            "_references": finding.references,
        }
        if category == "meta_ledger_ambiguity":
            goal["extra"] = dict(finding.extra)
        goals.append(goal)

    goals = _finalize_dependencies(goals)
    for goal in goals:
        goal.pop("source_claim_id", None)
    goals.sort(key=lambda g: g["priority"])

    source_files = [CLAIMS_PATH, "GOALS.md", *[r for r in REPORT_PATHS if (root / r).exists()]]
    source_hashes = {path: sha256_file(root / path) for path in source_files}
    omitted = [c["id"] for c in candidates[len(selected) :]]
    queue = {
        "schema": "round7b_mission_queue_v1",
        "generated_by": "experiments/round7b_goals/queue.py",
        "policy": {
            "extraction": "rule-based parse of claims.tsv, GOALS.md and report*.md; see extract.py",
            "scoring": "category base + subtype adjustment + 3*round + alignment bonus (6) + existing-evidence bonus (<=4) + cross-source bonus (<=6)",
            "tie_break": "(-score, category_order, goal_id)",
            "acceptance_targets": "proposed future workspace experiments/goal_<slug>/ and tests/test_goal_<slug>.py; evaluator checks existence only",
            "determinism": "no clock, randomness or network input; same corpus produces identical JSON",
        },
        "source_files": source_files,
        "source_sha256": source_hashes,
        "extraction_summary": extraction.summary(),
        "max_goals": int(max_goals),
        "candidate_pool_size": len(candidates),
        "selected_goal_count": len(goals),
        "omitted_candidate_ids": omitted,
        "goals": goals,
        "external_requirements": {
            "evaluator_is_passive": True,
            "no_daemon_or_polling_in_package": True,
            "scheduler_wake_source_required": [
                "A cron/CI/systemd timer or parent orchestrator must invoke the evaluator; this package has no background loop, thread or daemon.",
                "A launcher must create the worktree, choose model/budget and spawn a worker for a proposed goal id; the evaluator only returns an ordered id list.",
                "The caller must supply now_epoch and persist updated_state to a file to enable time-based staleness; without caller state, staleness only counts unchanged evaluations supplied by that caller.",
                "Semantic acceptance remains external: the evaluator checks declared files/tests/claims exist, not that proofs are correct, tests pass, or claims are sound.",
                "A human/integrator must merge a completed lane claim into claims.tsv and update source claim statuses; the evaluator never edits ledgers.",
                "A scheduler or owner must act on stale/redirect flags (retire, extend cap, or redirect); the evaluator does not make product decisions.",
            ],
            "not_implemented": [
                "background daemon or automatic wake",
                "automatic agent execution",
                "proof/certificate semantic verification",
                "automatic git/worktree operations",
                "automatic ledger mutation",
            ],
        },
    }
    return queue
