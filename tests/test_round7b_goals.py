"""Tests for Round 7B lane 10: deterministic goal extraction, queue and evaluator.

All checks are exact, offline and bounded.  The committed queue is validated
structurally; deterministic generation is checked both on the live corpus and
on small synthetic fixtures.  The evaluator is exercised on temporary repos
covering missing artifacts, partial progress, claim status upgrades, test-node
matching, content-change signatures, evaluation-count staleness, caller-clock
staleness, dependency blocking and next-wave proposal.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.round7b_goals import evaluator, extract, queue, run_all

COMMITTED_QUEUE = ROOT / "mission_queue_round7b.json"
COMMITTED_RESULTS = ROOT / "experiments" / "round7b_goals" / "results.json"
LANE_DIR = ROOT / "experiments" / "round7b_goals"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _goal(
    goal_id: str,
    *,
    files=(),
    tests=(),
    claims=(),
    depends_on=(),
    stale_after_evaluations: int = 2,
    stale_after_seconds: int = 100,
    priority: int = 1,
) -> dict:
    return {
        "id": goal_id,
        "priority": priority,
        "title": f"goal {goal_id}",
        "category": "open_question",
        "acceptance": {
            "files": list(files),
            "tests": list(tests),
            "claims": list(claims),
            "criteria": ["fixture criterion"],
        },
        "depends_on": list(depends_on),
        "stale_after_evaluations": stale_after_evaluations,
        "stale_after_seconds": stale_after_seconds,
    }


def _claims_tsv(rows: list[dict[str, str]]) -> str:
    columns = list(extract.CLAIM_COLUMNS)
    lines = ["\t".join(columns)]
    for row in rows:
        lines.append("\t".join(row.get(col, "") for col in columns))
    return "\n".join(lines) + "\n"


def _mini_corpus(tmp_path: Path) -> Path:
    _write(
        tmp_path / "GOALS.md",
        """# Goals

## G1 — Clock-free interaction-based contextual realization

**Why:** Free clock is an uncharged resource.

**Objective:** Define time-invariant interaction transducer semantics and composition.

**Success certificate:** exact definition + composition theorem + minimal witness.

**Stop/redirect:** if the model collapses, state the exact collapse; do not search after two rounds.

## G2 — Compressed nonlinear spacetime prediction

**Problem:** Predict a cell of a rule from a grammar-compressed initial row.

**Success certificate:** matched upper/lower bounds and finite exact validation.

**Stop/redirect:** hardness must be a reduction; do not claim impossibility from failed searches.

## Goal-definition protocol

mission_queue.json records prioritized frontier tasks, dependencies, success criteria and stop rules.
""",
    )
    _write(
        tmp_path / "claims.tsv",
        _claims_tsv(
            [
                {
                    "id": "FIX-1",
                    "claim": "Whether the compression summary predicts exact cost is open.",
                    "status": "conjectural",
                    "evidence": "notes.md; results.json",
                    "source": "fixture",
                    "assumptions": "finite tables",
                    "strongest_objection": "untested beyond the bounded scan",
                    "owner": "fixture-lane",
                    "round": "6",
                },
                {
                    "id": "FIX-2",
                    "claim": "The naive frozen-clock claim is refuted by a two-state witness.",
                    "status": "refuted",
                    "evidence": "tests/test_fixture.py::test_witness",
                    "source": "fixture",
                    "assumptions": "deterministic model",
                    "strongest_objection": "charged wiring model not tested here",
                    "owner": "fixture-lane",
                    "round": "6",
                },
                {
                    "id": "FIX-3",
                    "claim": "Exact quotient is computed by a finite checker.",
                    "status": "proved",
                    "evidence": "tests/test_fixture.py",
                    "source": "fixture",
                    "assumptions": "exact integers",
                    "strongest_objection": "larger sizes not audited; residual audit risk",
                    "owner": "fixture-lane",
                    "round": "5",
                },
                {
                    "id": "FIX-4",
                    "claim": "Hypothesis: the three static cut ranks determine the memory cost.",
                    "status": "refuted",
                    "evidence": "results.json",
                    "source": "fixture",
                    "assumptions": "static cuts",
                    "strongest_objection": "tested only for the stated small block",
                    "owner": "fixture-lane",
                    "round": "4",
                },
            ]
        ),
    )
    _write(
        tmp_path / "report_round6.md",
        """# Round 6

## 1. Summary

Local separation of the two non-frame candidates is unresolved for the declared family.

## 2. Required closing summary

**Next experiment most likely to change the answer:** characterize time-invariant contextual complexity under partial observation and feedback, or prove a nonlinear compressed predictor.
""",
    )
    return tmp_path


# ---------------------------------------------------------------------------
# Extraction from the live corpus
# ---------------------------------------------------------------------------


def test_extract_live_claims_categories_and_special_rows():
    extraction = extract.extract_all(ROOT)
    assert len(extraction.claims) >= 873
    assert len(extraction.goals) == 2
    assert [g.id for g in extraction.goals] == ["G1", "G2"]

    by_id = {f.id: f for f in extraction.findings}
    assert by_id["CLAIM:L4-006"].kind == "open_conjecture"
    assert by_id["CLAIM:L4-006"].subtype == "open_question"
    assert by_id["CLAIM:L2-013"].kind == "refuted_hypothesis"
    assert by_id["CLAIM:L6-12"].kind == "refuted_hypothesis"
    assert by_id["CLAIM:L6-12"].subtype == "hypothesis_form"
    assert by_id["CLAIM:L2-013"].subtype == "result_form"

    # Explicit unresolved caveats on non-conjectural claims.
    assert by_id["TENSION:R6PRED-R6L3-003"].kind == "unresolved_contradiction"
    assert by_id["TENSION:R6PRED-R6L3-003"].subtype == "explicit_unresolved"
    assert by_id["TENSION:R3ADV-L7-C5"].subtype == "explicit_unresolved"
    assert by_id["TENSION:R3TENSOR-L3-C8"].subtype == "explicit_unresolved"

    # Refuted rows with residual boundary are redirect candidates, not assertions
    # that the refuted hypothesis was true.
    assert by_id["TENSION:L5-11"].subtype == "refuted_open_boundary"
    assert by_id["TENSION:ad-17"].subtype == "refuted_open_boundary"

    # Negated/resolved conflict language is not misclassified as unresolved.
    for absent in ("TENSION:L1-011", "TENSION:R5BPRED-R5BL1-016"):
        assert absent not in by_id

    # Ledger status-form ambiguity is recorded with explicit counts.
    ledger = by_id["LEDGER:REFUTED_STATUS_FORMS"]
    assert ledger.kind == "unresolved_contradiction"
    assert ledger.subtype == "ledger_status_ambiguity"
    refuted_total = sum(1 for c in extraction.claims if c.status == "refuted")
    assert ledger.extra["hypothesis_form_count"] + ledger.extra["result_form_count"] == refuted_total
    assert "L6-12" in ledger.extra["hypothesis_form_ids"]
    assert "L2-013" in ledger.extra["result_form_ids"]

    # Next-experiment paragraphs and open report statements.
    next_findings = [f for f in extraction.findings if f.kind == "next_experiment"]
    next_ids = {f.id for f in next_findings}
    assert "NEXT:report_round6:1" in next_ids
    assert "NEXT:report_round5:1" in next_ids
    assert "NEXT:report_round3:1" in next_ids
    assert "NEXT:report_round3:2" in next_ids
    r6 = by_id["NEXT:report_round6:1"]
    assert r6.source_path == "report_round6.md"
    assert "time-invariant" in r6.detail and "predictor" in r6.detail

    report_open = [f for f in extraction.findings if f.subtype == "report_open_question"]
    report_open_ids = {f.id for f in report_open}
    assert "OPEN:REPORT:report_round3:1" in report_open_ids
    assert any(f.source_path == "report.md" for f in report_open)
    # report_round5 line "no unresolved test or import conflicts" must be excluded.
    assert not any(f.source_path == "report_round5.md" for f in report_open)

    assert extraction.counts["goal_objective"] == 2
    assert extraction.counts["refuted_hypothesis"] == refuted_total
    assert extraction.counts["open_conjecture"] >= 98


def test_extract_goals_fields_and_protocol():
    goals, protocol = extract.parse_goals(ROOT)
    assert [g.id for g in goals] == ["G1", "G2"]
    g1, g2 = goals
    assert "time-invariant interactive transducer" in g1.objective
    assert "minimal finite witness" in g1.success_certificate
    assert "collapses" in g1.stop_redirect
    assert "straight-line program" in g2.problem
    assert "hardness must be a reduction" in g2.stop_redirect
    assert "mission_queue.json" in protocol


def test_extract_goals_heading_line_points_at_heading():
    goals, _ = extract.parse_goals(ROOT)
    lines = (ROOT / "GOALS.md").read_text(encoding="utf-8").splitlines()
    for goal in goals:
        assert lines[goal.line - 1].startswith(f"## {goal.id} ")


def test_evidence_path_extraction_resolves_lane_relative_bare_files():
    text = (
        "notes.md Theorem 2; experiments/round6_predictors/bounds.py chain_machine; "
        "results.json::query_lower_bound; tests/test_round6_predictors.py::test_chain"
    )
    paths = extract.extract_evidence_paths(text, ROOT)
    assert "experiments/round6_predictors/notes.md" in paths
    assert "experiments/round6_predictors/bounds.py" in paths
    assert "experiments/round6_predictors/results.json" in paths
    assert "tests/test_round6_predictors.py" in paths
    # Empty evidence yields no phantom paths.
    assert extract.extract_evidence_paths("", ROOT) == ()


# ---------------------------------------------------------------------------
# Extraction and queue rules on synthetic fixtures
# ---------------------------------------------------------------------------


def test_extraction_rules_on_mini_corpus(tmp_path):
    root = _mini_corpus(tmp_path)
    extraction = extract.extract_all(root)
    by_id = {f.id: f for f in extraction.findings}

    assert by_id["CLAIM:FIX-1"].kind == "open_conjecture"
    assert by_id["CLAIM:FIX-1"].subtype == "open_question"
    assert by_id["CLAIM:FIX-2"].kind == "refuted_hypothesis"
    assert by_id["CLAIM:FIX-2"].subtype == "result_form"
    assert by_id["CLAIM:FIX-4"].subtype == "hypothesis_form"
    assert by_id["TENSION:FIX-2"].subtype == "refuted_open_boundary"
    assert by_id["TENSION:FIX-3"].subtype == "unaudited_support"
    # FIX-4 is refuted with a boundary marker; FIX-2 has both result form and boundary.
    assert by_id["TENSION:FIX-4"].subtype == "refuted_open_boundary"
    assert "NEXT:report_round6:1" in by_id
    assert "OPEN:REPORT:report_round6:1" in by_id
    # report.md/etc absent; parser should not invent findings for them.
    assert not any(f.source_path == "report_round5.md" for f in extraction.findings)


def test_build_queue_deterministic_and_dependency_rules(tmp_path):
    root = _mini_corpus(tmp_path)
    q1 = queue.build_queue(root=root, max_goals=10)
    q2 = queue.build_queue(root=root, max_goals=10)
    assert q1 == q2
    assert q1["candidate_pool_size"] >= len(q1["goals"])
    assert 2 <= len(q1["goals"]) <= 10
    assert q1["goals"][0]["id"] == "GOALS:G1"
    assert q1["goals"][1]["id"] == "GOALS:G2"

    ids = [g["id"] for g in q1["goals"]]
    assert len(ids) == len(set(ids))
    assert [g["priority"] for g in q1["goals"]] == list(range(1, len(ids) + 1))
    scores = [g["priority_score"] for g in q1["goals"]]
    assert scores == sorted(scores, reverse=True)

    by_id = {g["id"]: g for g in q1["goals"]}
    # Umbrella goal depends on aligned selected subgoals only.
    for umbrella in ("GOALS:G1", "GOALS:G2"):
        for dep in by_id[umbrella]["depends_on"]:
            assert by_id[dep]["aligned_goal"] == umbrella
    # Dependencies all refer to selected goals and form an acyclic graph.
    for goal in q1["goals"]:
        assert set(goal["depends_on"]) <= set(ids)
        assert goal["acceptance"]["files"]
        assert goal["acceptance"]["tests"]
        assert goal["acceptance"]["claims"]
        assert goal["acceptance"]["criteria"]
        assert goal["stop_redirect"]
        assert goal["requires_external_scheduler"] is True
    adjacency = {g["id"]: g["depends_on"] for g in q1["goals"]}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        assert node not in visiting, f"cycle at {node}"
        if node in visited:
            return
        visiting.add(node)
        for dep in adjacency[node]:
            visit(dep)
        visiting.remove(node)
        visited.add(node)

    for node in adjacency:
        visit(node)


def test_accepted_candidate_limiting_and_omitted_ids(tmp_path):
    root = _mini_corpus(tmp_path)
    q_full = queue.build_queue(root=root, max_goals=100)
    q_small = queue.build_queue(root=root, max_goals=3)
    assert len(q_small["goals"]) == 3
    assert q_full["candidate_pool_size"] == q_small["candidate_pool_size"]
    assert q_small["selected_goal_count"] == 3
    assert len(q_small["omitted_candidate_ids"]) == q_full["candidate_pool_size"] - 3
    selected = {g["id"] for g in q_small["goals"]}
    assert selected.isdisjoint(set(q_small["omitted_candidate_ids"]))


def test_write_all_and_check_on_fixture(tmp_path):
    root = _mini_corpus(tmp_path)
    queue_obj, results_obj = run_all.write_all(root=root, max_goals=8)
    qpath = root / "mission_queue_round7b.json"
    rpath = root / "experiments" / "round7b_goals" / "results.json"
    assert qpath.is_file() and rpath.is_file()
    assert json.loads(qpath.read_text()) == queue_obj
    assert json.loads(rpath.read_text()) == results_obj
    assert run_all.check(root=root, max_goals=8) is True
    # Mutating an output makes check fail.
    qpath.write_text(qpath.read_text() + " ")
    assert run_all.check(root=root, max_goals=8) is False


# ---------------------------------------------------------------------------
# Committed artifacts
# ---------------------------------------------------------------------------


def test_committed_queue_structure_and_acceptance_contract():
    data = json.loads(COMMITTED_QUEUE.read_text(encoding="utf-8"))
    assert data["schema"] == "round7b_mission_queue_v1"
    assert data["generated_by"] == "experiments/round7b_goals/queue.py"
    assert data["max_goals"] == 24
    goals = data["goals"]
    assert len(goals) == data["selected_goal_count"]
    assert 2 <= len(goals) <= data["max_goals"]
    assert data["candidate_pool_size"] >= len(goals)
    assert len(data["omitted_candidate_ids"]) == data["candidate_pool_size"] - len(goals)

    ids = [g["id"] for g in goals]
    assert len(ids) == len(set(ids))
    assert [g["priority"] for g in goals] == list(range(1, len(goals) + 1))
    scores = [g["priority_score"] for g in goals]
    assert scores == sorted(scores, reverse=True)
    assert ids[0] == "GOALS:G1"
    assert ids[1] == "GOALS:G2"
    assert "NEXT:report_round6:1" in ids[:4]

    for goal in goals:
        assert goal["category"] in queue.CATEGORY_BASE
        assert goal["objective"].strip()
        assert goal["model_assumptions"].strip()
        assert goal["stop_redirect"].strip()
        assert goal["source_refs"]
        assert goal["evidence_paths"]
        for path in goal["evidence_paths"]:
            assert (ROOT / path).exists(), (goal["id"], path)
        acceptance = goal["acceptance"]
        assert acceptance["files"] and acceptance["tests"] and acceptance["claims"]
        assert acceptance["criteria"]
        assert acceptance["workspace"].startswith("experiments/goal_")
        for spec in acceptance["files"]:
            assert spec.startswith(acceptance["workspace"] + "/")
        for spec in acceptance["tests"]:
            assert spec.startswith("tests/test_goal_")
        assert goal["requires_external_scheduler"] is True
        assert goal["stale_after_evaluations"] >= 1
        assert goal["stale_after_seconds"] >= 1
        assert set(goal["depends_on"]) <= set(ids)

    by_id = {g["id"]: g for g in goals}
    for umbrella in ("GOALS:G1", "GOALS:G2"):
        deps = by_id[umbrella]["depends_on"]
        assert deps, f"{umbrella} should decompose into aligned selected subgoals"
        assert all(by_id[dep]["aligned_goal"] == umbrella for dep in deps)

    adjacency = {g["id"]: g["depends_on"] for g in goals}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str) -> None:
        assert node not in visiting, f"cycle at {node}"
        if node in visited:
            return
        visiting.add(node)
        for dep in adjacency[node]:
            visit(dep)
        visiting.remove(node)
        visited.add(node)

    for node in adjacency:
        visit(node)

    external = data["external_requirements"]
    assert external["evaluator_is_passive"] is True
    assert external["no_daemon_or_polling_in_package"] is True
    wake = " ".join(external["scheduler_wake_source_required"]).lower()
    assert "cron" in wake and "now_epoch" in wake and "worktree" in wake
    assert "daemon" in " ".join(external["not_implemented"]).lower()


def test_committed_results_consistent_with_committed_queue():
    results = json.loads(COMMITTED_RESULTS.read_text(encoding="utf-8"))
    queue_data = json.loads(COMMITTED_QUEUE.read_text(encoding="utf-8"))
    assert results["schema"] == "round7b_goals_results_v1"
    assert results["extraction"]["goals_total"] == 2
    assert results["extraction"]["claims_total"] >= 873
    assert results["extraction"]["findings_total"] == len(results["extraction"]["findings"])
    assert len(results["candidate_pool"]) == results["queue"]["candidate_pool_size"]
    assert [g["id"] for g in results["queue"]["goals"]] == [g["id"] for g in queue_data["goals"]]
    assert [g["priority_score"] for g in results["queue"]["goals"]] == [
        g["priority_score"] for g in queue_data["goals"]
    ]
    for goal in results["queue"]["goals"]:
        assert goal["depends_on"] == next(g for g in queue_data["goals"] if g["id"] == goal["id"])["depends_on"]
    contract = results["evaluator_contract"]
    assert contract["passive"] is True and contract["no_daemon"] is True
    assert any("stale_after_evaluations" in rule for rule in contract["staleness_rules"])


def test_live_rebuild_is_deterministic_and_structurally_valid():
    extraction = extract.extract_all(ROOT)
    q1 = queue.build_queue(root=ROOT, extraction=extraction)
    q2 = queue.build_queue(root=ROOT, extraction=extraction)
    assert q1 == q2
    candidates = queue.build_candidates(extraction, ROOT)
    assert candidates == queue.build_candidates(extraction, ROOT)
    # Scores are derived transparently from exported factors.
    for candidate in candidates:
        factors = candidate["priority_factors"]
        total = sum(
            factors[key]
            for key in (
                "category_base",
                "subtype_adjustment",
                "round_adjustment",
                "goal_alignment_bonus",
                "evidence_bonus",
                "source_audit_penalty",
                "cross_source_bonus",
            )
        )
        assert candidate["score"] == total
    # Every selected goal in a fresh build has resolvable evidence paths.
    for goal in q1["goals"]:
        for path in goal["evidence_paths"]:
            assert (ROOT / path).exists()


# ---------------------------------------------------------------------------
# Evaluator: file, test, claim checks
# ---------------------------------------------------------------------------


def test_evaluator_missing_partial_and_accepted_progress(tmp_path):
    goal = _goal(
        "G",
        files=["experiments/goal_x/notes.md"],
        tests=["tests/test_goal_x.py::test_certificate"],
        claims=[
            {
                "source": "experiments/goal_x/claims.tsv",
                "evidence_contains": "experiments/goal_x/",
                "status_in": ["proved"],
            }
        ],
    )
    initial = evaluator.evaluate_goal(tmp_path, goal)
    assert initial["acceptance_met"] is False
    assert initial["progress"] == "not_started"
    assert initial["missing_files"] == ["experiments/goal_x/notes.md"]
    assert initial["missing_tests"] == ["tests/test_goal_x.py::test_certificate"]
    assert len(initial["missing_claims"]) == 1
    assert initial["missing_claims"][0]["reason"] == "missing_claim_source"
    assert initial["stale"] is False
    assert initial["stale_reason"] == "first_evaluation"

    _write(tmp_path / "experiments/goal_x/notes.md", "notes")
    partial = evaluator.evaluate_goal(tmp_path, goal)
    assert partial["acceptance_met"] is False
    assert partial["progress"] == "in_progress"
    assert partial["missing_files"] == []
    assert partial["present_artifact_count"] == 1

    _write(
        tmp_path / "tests/test_goal_x.py",
        "def test_certificate():\n    assert True\n",
    )
    _write(
        tmp_path / "experiments/goal_x/claims.tsv",
        "id\tclaim\tstatus\tevidence\nGX-1\tcertificate proved\tproved\texperiments/goal_x/notes.md\n",
    )
    accepted = evaluator.evaluate_goal(tmp_path, goal)
    assert accepted["acceptance_met"] is True
    assert accepted["progress"] == "accepted"
    assert accepted["missing_files"] == []
    assert accepted["missing_tests"] == []
    assert accepted["missing_claims"] == []
    assert accepted["stale"] is False
    assert accepted["stale_reason"] == "acceptance_met"


def test_evaluator_test_node_exact_match_and_plain_file(tmp_path):
    _write(
        tmp_path / "tests/test_sample.py",
        "def test_ok_extra():\n    pass\n",
    )
    exact = _goal("G1", tests=["tests/test_sample.py::test_ok"])
    result = evaluator.evaluate_goal(tmp_path, exact)
    assert result["acceptance_met"] is False
    assert result["missing_tests"] == ["tests/test_sample.py::test_ok"]
    assert result["observations"]["tests"][0]["reason"] == "missing_test_function:test_ok"

    _write(
        tmp_path / "tests/test_sample.py",
        "def test_ok():\n    pass\n\ndef test_ok_extra():\n    pass\n",
    )
    result = evaluator.evaluate_goal(tmp_path, exact)
    assert result["missing_tests"] == []
    assert result["observations"]["tests"][0]["test_present"] is True

    plain = _goal("G2", tests=["tests/test_sample.py"])
    assert evaluator.evaluate_goal(tmp_path, plain)["missing_tests"] == []
    _write(tmp_path / "tests/test_empty.py", "x = 1\n")
    empty = _goal("G3", tests=["tests/test_empty.py"])
    result = evaluator.evaluate_goal(tmp_path, empty)
    assert result["missing_tests"] == ["tests/test_empty.py"]
    assert result["observations"]["tests"][0]["reason"] == "missing_test_function"


def test_evaluator_claim_status_and_evidence_selectors(tmp_path):
    _write(
        tmp_path / "claims.tsv",
        "id\tclaim\tstatus\tevidence\nL-1\tclaim one\tconjectural\texperiments/goal_x/notes.md\n",
    )
    by_id = _goal(
        "G1",
        claims=[
            {
                "source": "claims.tsv",
                "claim_id": "L-1",
                "status_in": ["proved", "refuted"],
            }
        ],
    )
    rejected = evaluator.evaluate_goal(tmp_path, by_id)
    assert rejected["acceptance_met"] is False
    assert rejected["missing_claims"][0]["reason"] == "status_not_allowed:conjectural"

    by_evidence = _goal(
        "G2",
        claims=[
            {
                "source": "claims.tsv",
                "evidence_contains": "experiments/goal_x/",
                "status_in": ["conjectural"],
            }
        ],
    )
    accepted = evaluator.evaluate_goal(tmp_path, by_evidence)
    assert accepted["acceptance_met"] is True
    obs = accepted["observations"]["claims"][0]
    assert obs["selector_kind"] == "evidence_contains"
    assert [m["id"] for m in obs["matched"]] == ["L-1"]
    assert obs["matched"][0]["status"] == "conjectural"

    _write(
        tmp_path / "claims.tsv",
        "id\tclaim\tstatus\tevidence\nL-1\tclaim one\tproved\texperiments/goal_x/notes.md\n",
    )
    upgraded = evaluator.evaluate_goal(tmp_path, by_id)
    assert upgraded["acceptance_met"] is True

    missing = _goal(
        "G3",
        claims=[{"source": "claims.tsv", "claim_id": "L-404", "status_in": ["proved"]}],
    )
    result = evaluator.evaluate_goal(tmp_path, missing)
    assert result["missing_claims"][0]["reason"] == "claim_id_not_found"

    _write(tmp_path / "broken.tsv", "id\tclaim\nX\tY\n")
    broken = _goal("G4", claims=[{"source": "broken.tsv", "claim_id": "X"}])
    result = evaluator.evaluate_goal(tmp_path, broken)
    assert result["missing_claims"][0]["reason"] == "invalid_claim_source_header"


def test_evaluator_progress_signature_changes_on_artifact_or_claim_update(tmp_path):
    goal = _goal(
        "G",
        files=["notes.md"],
        claims=[{"source": "claims.tsv", "claim_id": "L-1", "status_in": ["proved"]}],
    )
    _write(tmp_path / "notes.md", "v1")
    _write(tmp_path / "claims.tsv", "id\tclaim\tstatus\tevidence\nL-1\tc\tproved\te1\n")
    r1 = evaluator.evaluate_goal(tmp_path, goal)
    same = evaluator.evaluate_goal(tmp_path, goal)
    assert r1["progress_signature"] == same["progress_signature"]

    _write(tmp_path / "notes.md", "v2")
    r2 = evaluator.evaluate_goal(tmp_path, goal)
    assert r2["progress_signature"] != r1["progress_signature"]

    # Unrelated claim row changes must not affect a claim_id selector's signature.
    _write(
        tmp_path / "claims.tsv",
        "id\tclaim\tstatus\tevidence\nL-1\tc\tproved\te1\nL-2\tother\tproved\te2\n",
    )
    r3 = evaluator.evaluate_goal(tmp_path, goal)
    assert r3["progress_signature"] == r2["progress_signature"]

    _write(tmp_path / "claims.tsv", "id\tclaim\tstatus\tevidence\nL-1\tc\tproved\te_changed\n")
    r4 = evaluator.evaluate_goal(tmp_path, goal)
    assert r4["progress_signature"] != r3["progress_signature"]


# ---------------------------------------------------------------------------
# Evaluator: staleness
# ---------------------------------------------------------------------------


def test_evaluator_staleness_by_unchanged_evaluations_and_reset(tmp_path):
    goal = _goal(
        "G",
        files=["notes.md"],
        tests=["tests/test_missing.py"],
        stale_after_evaluations=2,
        stale_after_seconds=10**9,
    )
    state = None
    results = []
    for _ in range(3):
        result = evaluator.evaluate_goal(tmp_path, goal, state_entry=state)
        results.append(result)
        state = {
            "progress_signature": result["progress_signature"],
            "unchanged_evaluations": result["unchanged_evaluations"],
            "last_changed_epoch": result["last_changed_epoch"],
            "last_evaluated_epoch": result["last_evaluated_epoch"],
        }
    assert results[0]["unchanged_evaluations"] == 0
    assert results[0]["stale"] is False
    assert results[1]["unchanged_evaluations"] == 1
    assert results[1]["stale"] is False
    assert results[2]["unchanged_evaluations"] == 2
    assert results[2]["stale"] is True
    assert results[2]["stale_reason"] == "no_progress_for_2_evaluations"

    # New artifact changes signature -> reset counter, no longer stale.
    _write(tmp_path / "notes.md", "new evidence")
    changed = evaluator.evaluate_goal(tmp_path, goal, state_entry=state)
    assert changed["progress_signature"] != results[-1]["progress_signature"]
    assert changed["unchanged_evaluations"] == 0
    assert changed["stale"] is False
    assert changed["stale_reason"] == "progress_since_last_evaluation"
    assert changed["progress"] == "in_progress"

    # Acceptance overrides staleness.
    _write(tmp_path / "notes.md", "new evidence")
    goal_no_files = _goal("G_done", files=[], tests=[], claims=[], stale_after_evaluations=1)
    accepted = evaluator.evaluate_goal(tmp_path, goal_no_files, state_entry=state, now_epoch=999999)
    assert accepted["acceptance_met"] is True
    assert accepted["stale"] is False
    assert accepted["stale_reason"] == "acceptance_met"


def test_evaluator_staleness_by_caller_supplied_clock(tmp_path):
    goal = _goal(
        "G",
        files=["missing.md"],
        stale_after_evaluations=10,
        stale_after_seconds=100,
    )
    first = evaluator.evaluate_goal(tmp_path, goal, state_entry=None, now_epoch=1000)
    assert first["last_changed_epoch"] == 1000
    state = {
        "progress_signature": first["progress_signature"],
        "unchanged_evaluations": first["unchanged_evaluations"],
        "last_changed_epoch": first["last_changed_epoch"],
        "last_evaluated_epoch": first["last_evaluated_epoch"],
    }
    before = evaluator.evaluate_goal(tmp_path, goal, state_entry=state, now_epoch=1050)
    assert before["stale"] is False
    assert before["stale_reason"] == "unchanged_below_threshold"
    state["unchanged_evaluations"] = before["unchanged_evaluations"]
    after = evaluator.evaluate_goal(tmp_path, goal, state_entry=state, now_epoch=1101)
    assert after["stale"] is True
    assert after["stale_reason"] == "time_threshold_exceeded"
    assert after["unchanged_evaluations"] == 2

    # Without caller clock no time-based staleness can fire.
    no_clock = evaluator.evaluate_goal(tmp_path, goal, state_entry=None)
    assert no_clock["last_changed_epoch"] is None
    assert no_clock["last_evaluated_epoch"] is None
    state_no_clock = {
        "progress_signature": no_clock["progress_signature"],
        "unchanged_evaluations": 0,
        "last_changed_epoch": None,
        "last_evaluated_epoch": None,
    }
    again = evaluator.evaluate_goal(tmp_path, goal, state_entry=state_no_clock, now_epoch=None)
    assert again["stale"] is False
    # First caller clock after no-clock runs establishes a time baseline.
    clock_start = evaluator.evaluate_goal(tmp_path, goal, state_entry=state_no_clock, now_epoch=2000)
    assert clock_start["last_changed_epoch"] == 2000
    assert clock_start["unchanged_evaluations"] == 1
    state_clock = {
        "progress_signature": clock_start["progress_signature"],
        "unchanged_evaluations": clock_start["unchanged_evaluations"],
        "last_changed_epoch": clock_start["last_changed_epoch"],
        "last_evaluated_epoch": clock_start["last_evaluated_epoch"],
    }
    later = evaluator.evaluate_goal(tmp_path, goal, state_entry=state_clock, now_epoch=2101)
    assert later["stale"] is True
    assert later["stale_reason"] == "time_threshold_exceeded"


# ---------------------------------------------------------------------------
# Evaluator: queue dependencies, proposal and CLI
# ---------------------------------------------------------------------------


def test_evaluate_queue_dependencies_and_next_wave_proposal(tmp_path):
    goal_a = {
        "id": "A",
        "priority": 2,
        "title": "goal A",
        "category": "open_question",
        "acceptance": {"files": ["a.md"], "tests": [], "claims": [], "criteria": ["c"]},
        "depends_on": [],
        "stale_after_evaluations": 2,
        "stale_after_seconds": 100,
    }
    goal_b = {
        "id": "B",
        "priority": 1,
        "title": "goal B",
        "category": "next_experiment",
        "acceptance": {"files": ["b.md"], "tests": [], "claims": [], "criteria": ["c"]},
        "depends_on": ["A"],
        "stale_after_evaluations": 2,
        "stale_after_seconds": 100,
    }
    goal_c = {
        "id": "C",
        "priority": 3,
        "title": "goal C",
        "category": "open_question",
        "acceptance": {"files": ["c.md"], "tests": [], "claims": [], "criteria": ["c"]},
        "depends_on": [],
        "stale_after_evaluations": 1,
        "stale_after_seconds": 100,
    }
    q = {"schema": "fixture_queue", "goals": [goal_b, goal_a, goal_c]}
    ev1 = evaluator.evaluate_queue(q, root=tmp_path, max_next=2)
    assert ev1["goals"]["B"]["blocked_by"] == ["A"]
    assert ev1["goals"]["B"]["ready"] is False
    assert ev1["goals"]["A"]["ready"] is True
    # Priority order is preserved for proposal, but blocked B is skipped.
    assert [item["id"] for item in ev1["next_wave_proposal"]] == ["A", "C"]
    assert "B" in ev1["summary"]["blocked_goal_ids"]
    assert ev1["updated_state"]["schema"] == "round7b_goal_state_v1"

    _write(tmp_path / "a.md", "done A")
    ev2 = evaluator.evaluate_queue(q, root=tmp_path, max_next=3)
    assert ev2["goals"]["A"]["acceptance_met"] is True
    assert ev2["goals"]["B"]["blocked_by"] == []
    assert ev2["goals"]["B"]["ready"] is True
    assert [item["id"] for item in ev2["next_wave_proposal"]] == ["B", "C"]

    # Make C stale using the persisted state and threshold=1.
    state = ev2["updated_state"]
    ev3 = evaluator.evaluate_queue(q, root=tmp_path, state=state, max_next=3)
    assert ev3["goals"]["C"]["unchanged_evaluations"] == 1
    assert ev3["goals"]["C"]["stale"] is True
    assert ev3["goals"]["C"]["action"] == "stop_or_redirect_review"
    assert [item["id"] for item in ev3["next_wave_proposal"]] == ["B"]
    assert ev3["stale_review"] == [{"id": "C", "reason": "no_progress_for_1_evaluations"}]

    # Unknown dependency blocks rather than silently ignoring.
    goal_d = dict(goal_a, id="D", priority=4, depends_on=["MISSING"])
    ev4 = evaluator.evaluate_queue({"schema": "fixture_queue", "goals": [goal_d]}, root=tmp_path)
    assert ev4["goals"]["D"]["blocked_by"] == ["MISSING"]
    assert ev4["next_wave_proposal"] == []


def test_evaluator_cli_requires_and_persists_caller_state(tmp_path, capsys):
    root = _mini_corpus(tmp_path)
    queue_obj = queue.build_queue(root=root, max_goals=3)
    qpath = tmp_path / "queue.json"
    qpath.write_text(json.dumps(queue_obj), encoding="utf-8")
    state_path = tmp_path / "state.json"
    out_path = tmp_path / "out.json"

    rc = evaluator.main(
        [
            "--queue",
            str(qpath),
            "--root",
            str(root),
            "--write-state",
            str(state_path),
            "--output",
            str(out_path),
            "--now-epoch",
            "1000",
            "--max-next",
            "2",
        ]
    )
    assert rc == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["now_epoch"] == 1000
    assert payload["updated_state"]["goals"]
    assert state_path.is_file()
    assert json.loads(out_path.read_text()) == payload
    assert len(payload["next_wave_proposal"]) <= 2

    # Second invocation consumes persisted state and counts unchanged evaluations.
    state_path_before = state_path.read_text()
    rc2 = evaluator.main(
        [
            "--queue",
            str(qpath),
            "--root",
            str(root),
            "--state",
            str(state_path),
            "--write-state",
            str(state_path),
            "--now-epoch",
            "1100",
        ]
    )
    assert rc2 == 0
    payload2 = json.loads(capsys.readouterr().out)
    assert payload2["now_epoch"] == 1100
    assert state_path.read_text() != state_path_before
    any_unchanged = any(
        entry["unchanged_evaluations"] >= 1
        for entry in payload2["updated_state"]["goals"].values()
    )
    assert any_unchanged


def test_evaluator_has_no_internal_clock_or_background_loop():
    source = (LANE_DIR / "evaluator.py").read_text(encoding="utf-8")
    assert "import time" not in source
    assert "import threading" not in source
    assert "while True" not in source
    assert "time.time(" not in source


# ---------------------------------------------------------------------------
# Lane-local deliverables
# ---------------------------------------------------------------------------


def test_lane_claims_and_notes_wellformed():
    claims_path = LANE_DIR / "claims.tsv"
    assert claims_path.is_file()
    with claims_path.open(newline="", encoding="utf-8") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        assert header == list(extract.CLAIM_COLUMNS)
        rows = [line.rstrip("\n").split("\t") for line in handle if line.strip()]
    assert len(rows) >= 4
    ids = [row[0] for row in rows]
    assert len(ids) == len(set(ids))
    for row in rows:
        assert row[2] in extract.STATUSES
        assert row[7] and row[8]  # owner and round
    notes = (LANE_DIR / "notes.md").read_text(encoding="utf-8")
    for phrase in (
        "scheduler",
        "wake",
        "evaluator",
        "acceptance",
        "stale",
        "claims.tsv",
        "GOALS.md",
        "mission_queue_round7b.json",
    ):
        assert phrase in notes
    assert "TODO" not in notes
    assert "placeholder" not in notes.lower()
