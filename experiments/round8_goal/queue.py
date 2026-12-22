"""Deterministic Round-8 frontier mission queue.

The queue encodes goal ``mxyg3lem-z1tb6w`` (resolve at least one of tracks
A/B/C) and its mandatory gates: a complete proof certificate for the selected
frontier theorem, independent adversarial replication, primary-source novelty
audit, tests/Lean evidence, and an integrated final report.  Acceptance paths
for sibling lanes are declared conventions matching ``LANE_BOARD_ROUND8.md``;
the coordinator may remap them by regenerating this queue.

All content is static data plus SHA-256 hashes of the two committed Round-8
brief documents.  No clock, randomness, network or model call is used, so
repeated builds are byte-identical.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from .certificates import CLAIM_COLUMNS, GOAL_ID, MODEL_COMMON_FIELDS, MODEL_FIELDS_BY_TRACK
from .evaluator import (
    CRITERION_KINDS,
    DEFAULT_STALE_AFTER_EVALUATIONS,
    DEFAULT_STALE_AFTER_SECONDS,
    GOAL_STATUSES,
    QUEUE_SCHEMA,
    REQUIRED_GATES,
    STATUS_LABELS,
    TASK_STATUSES,
)

ROOT = Path(__file__).resolve().parents[2]
QUEUE_PATH = "mission_queue_round8.json"
SOURCE_FILES = ["ROUND8_BRIEF.md", "LANE_BOARD_ROUND8.md"]

TRACK_CERTIFICATES = {
    "A": [
        "experiments/round8_additive_theory/proof_certificate.json",
        "experiments/round8_additive_algos/proof_certificate.json",
        "experiments/round8_additive_bounds/proof_certificate.json",
    ],
    "B": [
        "experiments/round8_rule110_h1/proof_certificate.json",
        "experiments/round8_nonlinear_hardness/proof_certificate.json",
    ],
    "C": [
        "experiments/round8_partial_feedback/proof_certificate.json",
        "experiments/round8_partial_models/proof_certificate.json",
    ],
}
ALL_CERTIFICATE_PATHS = [
    path for track in ("A", "B", "C") for path in TRACK_CERTIFICATES[track]
]

TERMINAL_STATUSES = ["proved", "refuted", "independently reproduced"]
SOURCE_TERMINAL_STATUSES = ["proved", "independently reproduced"]


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _file(cid: str, path: str, description: str, gate: str | None = None) -> dict:
    criterion = {"id": cid, "description": description, "kind": "file_exists", "path": path}
    if gate:
        criterion["gate"] = gate
    return criterion


def _text(
    cid: str, path: str, needle: str, description: str, gate: str | None = None
) -> dict:
    criterion = {
        "id": cid,
        "description": description,
        "kind": "text_contains",
        "path": path,
        "needle": needle,
    }
    if gate:
        criterion["gate"] = gate
    return criterion


def _text_all(
    cid: str, path: str, needles: list[str], description: str, gate: str | None = None
) -> dict:
    criterion = {
        "id": cid,
        "description": description,
        "kind": "text_contains_all",
        "path": path,
        "needles": list(needles),
    }
    if gate:
        criterion["gate"] = gate
    return criterion


def _claim(
    cid: str,
    ledger: str,
    description: str,
    allowed_statuses: list[str],
    gate: str | None = None,
    claim_id: str | None = None,
    evidence_contains: str | None = None,
) -> dict:
    criterion = {
        "id": cid,
        "description": description,
        "kind": "claim_status",
        "ledger": ledger,
        "allowed_statuses": list(allowed_statuses),
    }
    if claim_id is not None:
        criterion["claim_id"] = claim_id
    if evidence_contains is not None:
        criterion["evidence_contains"] = evidence_contains
    if gate:
        criterion["gate"] = gate
    return criterion


def _test(
    cid: str,
    path: str,
    description: str,
    gate: str | None = None,
    test_name: str | None = None,
) -> dict:
    criterion = {"id": cid, "description": description, "kind": "test_node", "path": path}
    if test_name is not None:
        criterion["test_name"] = test_name
    if gate:
        criterion["gate"] = gate
    return criterion


def _certificate(
    cid: str,
    path: str,
    description: str,
    tracks: list[str],
    gate: str | None = None,
) -> dict:
    criterion = {
        "id": cid,
        "description": description,
        "kind": "proof_certificate",
        "path": path,
        "goal_id": GOAL_ID,
        "tracks": list(tracks),
    }
    if gate:
        criterion["gate"] = gate
    return criterion


def _certificate_any(
    cid: str,
    paths: list[str],
    description: str,
    tracks: list[str],
    gate: str | None = None,
) -> dict:
    criterion = {
        "id": cid,
        "description": description,
        "kind": "proof_certificate_any",
        "paths": list(paths),
        "goal_id": GOAL_ID,
        "tracks": list(tracks),
    }
    if gate:
        criterion["gate"] = gate
    return criterion


def _task(
    tid: str,
    priority: int,
    title: str,
    owner_lane: str,
    deliverable: str,
    evidence: list[str],
    criteria: list[dict],
    depends_on: list[str] | None = None,
    status: str = "queued",
) -> dict:
    return {
        "id": tid,
        "priority": priority,
        "title": title,
        "owner_lane": owner_lane,
        "status": status,
        "deliverable": deliverable,
        "evidence": list(evidence),
        "depends_on": list(depends_on or []),
        "acceptance_criteria": criteria,
    }


def _protocol() -> dict:
    return {
        "status_labels": list(STATUS_LABELS),
        "goal_statuses": list(GOAL_STATUSES),
        "task_statuses": list(TASK_STATUSES),
        "report_fields": [
            "objective",
            "model_assumptions",
            "exact_certificate",
            "baselines",
            "measured_or_proved_result",
            "strongest_objection",
            "status_label",
            "tests",
            "lean",
            "branch",
            "commit",
            "open_risks",
        ],
        "required_acceptance_gates": list(REQUIRED_GATES),
        "model_fields_by_track": {
            "common": [*MODEL_COMMON_FIELDS, "hypotheses"],
            "A": list(MODEL_FIELDS_BY_TRACK["A"]),
            "B": list(MODEL_FIELDS_BY_TRACK["B"]),
            "C": list(MODEL_FIELDS_BY_TRACK["C"]),
        },
        "certificate_schema": "round8_proof_certificate_v1",
        "certificate_requirements": [
            "declared model: common summary/cost_unit/hypotheses plus track-specific encoding or interface fields",
            "hash-bound proof artifact, theorem statement, result kind (theorem/counterexample/reduction) and strongest objection",
            "terminal claim row in a TSV ledger whose evidence binds the proof artifact or certificate id",
            "independent adversarial replication with distinct lane, confirmed outcome, artifact and independently-reproduced claim",
            "primary-source novelty audit artifact under sources/ with closest prior work and accepted novelty outcome",
            "exact test nodes with hashes, Lean artifact or explicit waiver with substitute test nodes, hash-bound checker and passed command records",
            "bounded searches and tests are supporting evidence; complete proof certificate and external review are required for acceptance",
        ],
        "stop_after_rounds_without_progress": 2,
        "evaluator": {
            "command": "python3 -m experiments.round8_goal.evaluator",
            "queue_path": QUEUE_PATH,
            "deterministic": True,
            "passive": True,
            "requires_external_scheduler": True,
            "criterion_kinds": list(CRITERION_KINDS),
            "checks": [
                "queue schema, required fields, unique ids, allowed workflow/status labels",
                "goal/task dependencies exist, are acyclic, and respect goal priority order",
                "stop rules have condition and redirect; active stalled goals require obstruction_record",
                "acceptance criteria include every required gate: frontier_theorem, adversarial_replication, source_novelty, tests_lean, final_report",
                "proof_certificate/proof_certificate_any require a complete hash-bound proof certificate, not bare files or test names",
                "unenforced missing artifacts are pending; enforced failures make ok false",
                "progress signatures and stale statuses use only caller state and caller-supplied now_epoch",
            ],
            "staleness": {
                "default_stale_after_evaluations": DEFAULT_STALE_AFTER_EVALUATIONS,
                "default_stale_after_seconds": DEFAULT_STALE_AFTER_SECONDS,
                "satisfied_never_stale": True,
                "state_persisted_by_caller": True,
                "internal_clock": False,
            },
        },
    }


def _external_requirements() -> dict:
    return {
        "evaluator_is_passive": True,
        "no_daemon_or_polling_in_package": True,
        "scheduler_wake_source_required": [
            "A cron/CI/systemd timer or parent orchestrator must invoke the evaluator; this package has no background loop, thread, async task, socket or daemon.",
            "A launcher must create worktrees, choose model/budget and spawn workers for proposed pending task ids; the evaluator only returns an ordered proposal.",
            "The caller must supply now_epoch and persist updated_state to a file to enable time-based staleness; without caller state, staleness only counts unchanged evaluations supplied by that caller.",
            "Semantic acceptance remains external: certificate completeness is structural and hash-bound, but proof correctness, source novelty judgement and test/Lean execution are reviewed by independent lanes and the coordinator.",
            "A human/integrator must merge lane claims into claims.tsv, update the final report and resolve stale/redirect flags; the evaluator never edits ledgers or the queue.",
        ],
        "not_implemented": [
            "background daemon, polling loop or automatic wake",
            "automatic agent execution or worktree creation",
            "semantic proof/certificate verification beyond declared structure and artifact hashes",
            "running pytest, lake build or verification commands",
            "automatic ledger, queue or report mutation",
            "automatic stop/redirect decisions",
        ],
    }


def _queue_checks() -> list[dict]:
    return [
        _file("Q-1", QUEUE_PATH, "Round-8 mission queue file exists"),
        _text("Q-2", QUEUE_PATH, "round8_mission_queue_v1", "Queue declares the Round-8 schema version"),
        _file("Q-3", "experiments/round8_goal/evaluator.py", "Deterministic queue evaluator is present"),
        _file("Q-4", "experiments/round8_goal/certificates.py", "Complete-certificate predicate module is present"),
        _file("Q-5", "experiments/round8_goal/notes.md", "Lane X2 notes are present"),
        _file("Q-6", "experiments/round8_goal/claims.tsv", "Lane X2 claims ledger is present"),
        _file("Q-7", "tests/test_round8_goal.py", "Lane X2 tests are present"),
        _claim(
            "Q-8",
            "experiments/round8_goal/claims.tsv",
            "Complete proof certificate predicate claim is proved in the lane ledger",
            ["proved"],
            claim_id="R8X2-C3",
        ),
        _test(
            "Q-9",
            "tests/test_round8_goal.py",
            "Lane X2 test suite defines executable test nodes",
            test_name="test_committed_queue_structure_and_acceptance_gates",
        ),
    ]


def build_goal() -> dict:
    goal_criteria = [
        _certificate_any(
            "R8-G-AC1",
            ALL_CERTIFICATE_PATHS,
            "At least one selected frontier theorem (track A, B or C) has a complete proof certificate; bare files/tests/claims are insufficient",
            ["A", "B", "C"],
            gate="frontier_theorem",
        ),
        _file(
            "R8-G-AC2",
            "experiments/round8_global_adv/notes.md",
            "Global adversarial audit notes exist",
            gate="adversarial_replication",
        ),
        _test(
            "R8-G-AC3",
            "tests/test_round8_global_adv.py",
            "Global adversarial audit test nodes exist",
            gate="adversarial_replication",
        ),
        _claim(
            "R8-G-AC4",
            "experiments/round8_global_adv/claims.tsv",
            "Global adversarial audit records a terminal claim row",
            TERMINAL_STATUSES,
            gate="adversarial_replication",
        ),
        _file(
            "R8-G-AC5",
            "sources/round8_findings.md",
            "Round-8 primary-source audit findings exist",
            gate="source_novelty",
        ),
        _file(
            "R8-G-AC6",
            "sources/round8_claims.tsv",
            "Round-8 primary-source audit claim ledger exists",
            gate="source_novelty",
        ),
        _claim(
            "R8-G-AC7",
            "sources/round8_claims.tsv",
            "Round-8 source audit records a terminal novelty/prior-art claim",
            SOURCE_TERMINAL_STATUSES,
            gate="source_novelty",
        ),
        _file(
            "R8-G-AC8",
            "proofs/lean/Round8.lean",
            "Round-8 Lean formal core file exists",
            gate="tests_lean",
        ),
        _text(
            "R8-G-AC9",
            "proofs/lean/Round8.lean",
            "theorem",
            "Round-8 Lean file declares at least one theorem",
            gate="tests_lean",
        ),
        _test(
            "R8-G-AC10",
            "tests/test_round8_lean.py",
            "Round-8 Lean build/test harness has test nodes",
            gate="tests_lean",
        ),
        _text_all(
            "R8-G-AC11",
            "report_round8.md",
            [GOAL_ID, "Status labels:"],
            "Final Round-8 report exists and identifies the goal and status labels",
            gate="final_report",
        ),
        _claim(
            "R8-G-AC12",
            "claims.tsv",
            "Integrated claims.tsv contains a terminal claim row for Round-8 evidence",
            TERMINAL_STATUSES,
            gate="final_report",
            evidence_contains="experiments/round8_",
        ),
    ]

    tasks = [
        _task(
            "R8-TA",
            1,
            "Track A: arbitrary-SLP additive/affine theorem or lower bound package",
            "round8-track-a",
            "Exact algorithm or explicit reduction/lower bound for arbitrary-SLP additive/affine prediction with model, boundary/encoding audit, certificate, notes, claims and tests.",
            [
                "experiments/round8_additive_theory/notes.md",
                "experiments/round8_additive_theory/claims.tsv",
                "experiments/round8_additive_theory/proof_certificate.json",
                "experiments/round8_additive_algos/notes.md",
                "experiments/round8_additive_bounds/notes.md",
                "experiments/round8_additive_boundary/notes.md",
                "tests/test_round8_additive_theory.py",
                "tests/test_round8_additive_algos.py",
                "tests/test_round8_additive_bounds.py",
                "tests/test_round8_additive_boundary.py",
            ],
            [
                _file("R8-TA-AC1", "experiments/round8_additive_theory/notes.md", "Track A theory notes exist"),
                _file("R8-TA-AC2", "experiments/round8_additive_algos/notes.md", "Track A algorithm notes exist"),
                _file("R8-TA-AC3", "experiments/round8_additive_bounds/notes.md", "Track A lower-bound notes exist"),
                _file("R8-TA-AC4", "experiments/round8_additive_boundary/notes.md", "Track A boundary/encoding audit notes exist"),
                _certificate_any(
                    "R8-TA-AC5",
                    TRACK_CERTIFICATES["A"],
                    "Track A complete proof certificate (algorithm, counterexample or reduction)",
                    ["A"],
                ),
                _test("R8-TA-AC6", "tests/test_round8_additive_theory.py", "Track A theory tests exist"),
                _test("R8-TA-AC7", "tests/test_round8_additive_algos.py", "Track A algorithm tests exist"),
                _test("R8-TA-AC8", "tests/test_round8_additive_bounds.py", "Track A lower-bound tests exist"),
                _test("R8-TA-AC9", "tests/test_round8_additive_boundary.py", "Track A boundary tests exist"),
            ],
        ),
        _task(
            "R8-TA-ADV",
            2,
            "Track A independent adversarial replication",
            "round8-a5-additive-adv",
            "Independent adversarial replay of Track A algorithm/reduction claims, mutation tests and recorded corrections.",
            [
                "experiments/round8_additive_adv/notes.md",
                "experiments/round8_additive_adv/claims.tsv",
                "tests/test_round8_additive_adv.py",
            ],
            [
                _file("R8-TA-ADV-AC1", "experiments/round8_additive_adv/notes.md", "Track A adversarial notes exist"),
                _claim(
                    "R8-TA-ADV-AC2",
                    "experiments/round8_additive_adv/claims.tsv",
                    "Track A adversarial ledger records a terminal claim",
                    TERMINAL_STATUSES,
                ),
                _test("R8-TA-ADV-AC3", "tests/test_round8_additive_adv.py", "Track A adversarial tests exist"),
            ],
        ),
        _task(
            "R8-TB",
            3,
            "Track B: Rule-110/nonlinear hardness theorem package",
            "round8-track-b",
            "H1/H110-ring lift verification or refutation, explicit gadget/target checks or alternative nonlinear hardness/counterexample with complete certificate and tests.",
            [
                "experiments/round8_rule110_h1/notes.md",
                "experiments/round8_rule110_h1/proof_certificate.json",
                "experiments/round8_rule110_gadgets/notes.md",
                "experiments/round8_nonlinear_hardness/notes.md",
                "experiments/round8_nonlinear_hardness/proof_certificate.json",
                "tests/test_round8_rule110_h1.py",
                "tests/test_round8_rule110_gadgets.py",
                "tests/test_round8_nonlinear_hardness.py",
            ],
            [
                _file("R8-TB-AC1", "experiments/round8_rule110_h1/notes.md", "Track B H1 ring theory notes exist"),
                _file("R8-TB-AC2", "experiments/round8_rule110_gadgets/notes.md", "Track B gadget construction notes exist"),
                _file("R8-TB-AC3", "experiments/round8_nonlinear_hardness/notes.md", "Track B nonlinear hardness notes exist"),
                _certificate_any(
                    "R8-TB-AC4",
                    TRACK_CERTIFICATES["B"],
                    "Track B complete proof certificate (H1 lift verification/refutation or alternative hardness)",
                    ["B"],
                ),
                _test("R8-TB-AC5", "tests/test_round8_rule110_h1.py", "Track B H1 theory tests exist"),
                _test("R8-TB-AC6", "tests/test_round8_rule110_gadgets.py", "Track B gadget tests exist"),
                _test("R8-TB-AC7", "tests/test_round8_nonlinear_hardness.py", "Track B nonlinear hardness tests exist"),
            ],
        ),
        _task(
            "R8-TB-ADV",
            4,
            "Track B independent adversarial replication",
            "round8-b4-rule110-adv",
            "Independent adversarial replay of H1 lift, gadget/target mapping and alternative hardness claims with corrections recorded.",
            [
                "experiments/round8_rule110_adv/notes.md",
                "experiments/round8_rule110_adv/claims.tsv",
                "tests/test_round8_rule110_adv.py",
            ],
            [
                _file("R8-TB-ADV-AC1", "experiments/round8_rule110_adv/notes.md", "Track B adversarial notes exist"),
                _claim(
                    "R8-TB-ADV-AC2",
                    "experiments/round8_rule110_adv/claims.tsv",
                    "Track B adversarial ledger records a terminal claim",
                    TERMINAL_STATUSES,
                ),
                _test("R8-TB-ADV-AC3", "tests/test_round8_rule110_adv.py", "Track B adversarial tests exist"),
            ],
        ),
        _task(
            "R8-TC",
            5,
            "Track C: clock-free partial-observation/feedback realization theorem",
            "round8-track-c",
            "Exact contextual realization definitions, quotient-vs-replacement and feedback theorem or explicit counterexample, finite witnesses and certificate.",
            [
                "experiments/round8_partial_feedback/notes.md",
                "experiments/round8_partial_feedback/proof_certificate.json",
                "experiments/round8_partial_models/notes.md",
                "experiments/round8_partial_models/proof_certificate.json",
                "tests/test_round8_partial_feedback.py",
                "tests/test_round8_partial_models.py",
            ],
            [
                _file("R8-TC-AC1", "experiments/round8_partial_feedback/notes.md", "Track C partial/feedback theory notes exist"),
                _file("R8-TC-AC2", "experiments/round8_partial_models/notes.md", "Track C finite witness/model notes exist"),
                _certificate_any(
                    "R8-TC-AC3",
                    TRACK_CERTIFICATES["C"],
                    "Track C complete proof certificate for the exact realization theorem or counterexample",
                    ["C"],
                ),
                _test("R8-TC-AC4", "tests/test_round8_partial_feedback.py", "Track C theory tests exist"),
                _test("R8-TC-AC5", "tests/test_round8_partial_models.py", "Track C model tests exist"),
            ],
        ),
        _task(
            "R8-TC-ADV",
            6,
            "Track C independent adversarial replication",
            "round8-c4-partial-adv",
            "Independent adversarial audit of partial observation/feedback definitions, witness search and cost accounting.",
            [
                "experiments/round8_partial_adv/notes.md",
                "experiments/round8_partial_adv/claims.tsv",
                "tests/test_round8_partial_adv.py",
            ],
            [
                _file("R8-TC-ADV-AC1", "experiments/round8_partial_adv/notes.md", "Track C adversarial notes exist"),
                _claim(
                    "R8-TC-ADV-AC2",
                    "experiments/round8_partial_adv/claims.tsv",
                    "Track C adversarial ledger records a terminal claim",
                    TERMINAL_STATUSES,
                ),
                _test("R8-TC-ADV-AC3", "tests/test_round8_partial_adv.py", "Track C adversarial tests exist"),
            ],
        ),
        _task(
            "R8-TADV",
            7,
            "Global adversarial audit of all three frontier claims",
            "round8-x1-global-adv",
            "Independent challenge of all three tracks, novelty/assumption gaps and overclaims with tests and claim ledger.",
            [
                "experiments/round8_global_adv/notes.md",
                "experiments/round8_global_adv/claims.tsv",
                "tests/test_round8_global_adv.py",
            ],
            [
                _file("R8-TADV-AC1", "experiments/round8_global_adv/notes.md", "Global adversarial notes exist"),
                _claim(
                    "R8-TADV-AC2",
                    "experiments/round8_global_adv/claims.tsv",
                    "Global adversarial ledger records a terminal claim",
                    TERMINAL_STATUSES,
                ),
                _test("R8-TADV-AC3", "tests/test_round8_global_adv.py", "Global adversarial tests exist"),
            ],
        ),
        _task(
            "R8-TSRC",
            8,
            "Primary-source novelty audit for all three tracks",
            "round8-s1-source-audit",
            "Exact closest-work audit with primary-source checks, novelty determination and claim ledger under sources/round8_*.",
            [
                "sources/round8_findings.md",
                "sources/round8_sources.md",
                "sources/round8_claims.tsv",
            ],
            [
                _file("R8-TSRC-AC1", "sources/round8_findings.md", "Source audit findings exist"),
                _file("R8-TSRC-AC2", "sources/round8_sources.md", "Source audit ledger exists"),
                _file("R8-TSRC-AC3", "sources/round8_claims.tsv", "Source audit claim ledger exists"),
                _claim(
                    "R8-TSRC-AC4",
                    "sources/round8_claims.tsv",
                    "Source audit ledger records a terminal novelty/prior-art claim",
                    SOURCE_TERMINAL_STATUSES,
                ),
            ],
        ),
        _task(
            "R8-TLEAN",
            9,
            "Lean formal core and build/test harness",
            "round8-c3-lean",
            "Narrow Lean core for a Round-8 lemma with notes, claim ledger and executable test harness.",
            [
                "proofs/lean/Round8.lean",
                "proofs/lean/round8/notes.md",
                "tests/test_round8_lean.py",
            ],
            [
                _file("R8-TLEAN-AC1", "proofs/lean/Round8.lean", "Round-8 Lean file exists"),
                _text("R8-TLEAN-AC2", "proofs/lean/Round8.lean", "theorem", "Round-8 Lean file declares a theorem"),
                _file("R8-TLEAN-AC3", "proofs/lean/round8/notes.md", "Lean lane notes exist"),
                _test("R8-TLEAN-AC4", "tests/test_round8_lean.py", "Round-8 Lean test harness exists"),
            ],
        ),
        _task(
            "R8-TCHECK",
            10,
            "Independent proof/certificate checker and registry",
            "round8-x5-certcheck",
            "Independent verifier/registry for Round-8 proof certificates, with notes and tests.",
            [
                "experiments/round8_certcheck/notes.md",
                "tests/test_round8_certcheck.py",
            ],
            [
                _file("R8-TCHECK-AC1", "experiments/round8_certcheck/notes.md", "Certificate checker notes exist"),
                _test("R8-TCHECK-AC2", "tests/test_round8_certcheck.py", "Certificate checker tests exist"),
            ],
        ),
        _task(
            "R8-TBENCH",
            11,
            "Held-out algorithm/query benchmark versus baselines",
            "round8-x3-bench",
            "Held-out benchmark for frontier algorithms/query bounds against explicit baselines, with notes and tests.",
            ["experiments/round8_bench/notes.md", "tests/test_round8_bench.py"],
            [
                _file("R8-TBENCH-AC1", "experiments/round8_bench/notes.md", "Benchmark notes exist"),
                _test("R8-TBENCH-AC2", "tests/test_round8_bench.py", "Benchmark tests exist"),
            ],
        ),
        _task(
            "R8-TBRIDGE",
            12,
            "Model bridge across tracks A/B/C",
            "round8-x4-bridge",
            "Exact comparison of model encodings, reductions and cost units across tracks A, B and C, with notes and tests.",
            ["experiments/round8_bridge/notes.md", "tests/test_round8_bridge.py"],
            [
                _file("R8-TBRIDGE-AC1", "experiments/round8_bridge/notes.md", "Model bridge notes exist"),
                _test("R8-TBRIDGE-AC2", "tests/test_round8_bridge.py", "Model bridge tests exist"),
            ],
        ),
        _task(
            "R8-TCLAIMS",
            13,
            "Deterministic goal queue, complete-certificate evaluator and claims integration",
            "round8-x2-goal",
            "mission_queue_round8.json plus passive evaluator requiring complete proof certificates, pending/stale status recording, notes, claims and mutation tests.",
            [
                QUEUE_PATH,
                "experiments/round8_goal/evaluator.py",
                "experiments/round8_goal/certificates.py",
                "experiments/round8_goal/queue.py",
                "experiments/round8_goal/run_all.py",
                "experiments/round8_goal/notes.md",
                "experiments/round8_goal/claims.tsv",
                "tests/test_round8_goal.py",
            ],
            [
                _file("R8-TCLAIMS-AC1", QUEUE_PATH, "Round-8 mission queue exists"),
                _text("R8-TCLAIMS-AC2", QUEUE_PATH, "round8_mission_queue_v1", "Queue declares the Round-8 schema"),
                _file("R8-TCLAIMS-AC3", "experiments/round8_goal/evaluator.py", "Evaluator module exists"),
                _file("R8-TCLAIMS-AC4", "experiments/round8_goal/certificates.py", "Certificate predicate module exists"),
                _file("R8-TCLAIMS-AC5", "experiments/round8_goal/queue.py", "Queue generator module exists"),
                _file("R8-TCLAIMS-AC6", "experiments/round8_goal/run_all.py", "Queue build/check helper exists"),
                _file("R8-TCLAIMS-AC7", "experiments/round8_goal/notes.md", "Lane X2 notes exist"),
                _file("R8-TCLAIMS-AC8", "experiments/round8_goal/claims.tsv", "Lane X2 claims ledger exists"),
                _test(
                    "R8-TCLAIMS-AC9",
                    "tests/test_round8_goal.py",
                    "Lane X2 mutation tests exist",
                    test_name="test_complete_proof_certificate_predicate_passes",
                ),
                _claim(
                    "R8-TCLAIMS-AC10",
                    "experiments/round8_goal/claims.tsv",
                    "Complete proof certificate predicate claim is proved",
                    ["proved"],
                    claim_id="R8X2-C3",
                ),
            ],
            status="done",
        ),
        _task(
            "R8-TINT",
            14,
            "Coordinator integration, final report and merged claims",
            "round8-parent-integration",
            "Integrated claims.tsv merge, report_round8.md with required fields and explicit open risks, final reproduction and commit record.",
            ["report_round8.md", "claims.tsv", "README.md", "STATUS.md"],
            [
                _text_all(
                    "R8-TINT-AC1",
                    "report_round8.md",
                    [GOAL_ID, "Status labels:"],
                    "Final report identifies the goal and status labels",
                ),
                _claim(
                    "R8-TINT-AC2",
                    "claims.tsv",
                    "Integrated claims.tsv contains a terminal Round-8 claim",
                    TERMINAL_STATUSES,
                    evidence_contains="experiments/round8_",
                ),
            ],
            depends_on=["R8-TADV", "R8-TSRC", "R8-TLEAN"],
        ),
    ]

    return {
        "id": GOAL_ID,
        "title": "Resolve one Round-8 frontier theorem (Track A, B or C)",
        "priority": 1,
        "status": "active",
        "status_label": "conjectural",
        "last_progress_round": 8,
        "objective": (
            "Resolve at least one of: (A) arbitrary-SLP additive/affine radius-one CA prediction "
            "(poly(g,log N,log T) algorithm or matching lower bound/reduction); (B) unconditional "
            "fixed binary Radius-one Rule-110 SLP-row binary-T hardness by verifying the H1/H110-ring "
            "lift, or a comparable nonlinear CA hardness theorem; (C) exact clock-free contextual "
            "realization theorem for time-invariant interaction/interface regions with partial "
            "observation and feedback, quotient vs arbitrary replacement and charged clock/interface cost."
        ),
        "model_assumptions": [
            "Every theorem must declare fixed vs input rule, boundary (ring/open/infinite zero-background), N/T encoding, SLP size convention, uniformity, field, output vs field, query model, allowed replacement class, observation/feedback semantics and cost unit as applicable to its track.",
            "A result counts only as a complete proof/certificate or explicit counterexample/reduction; bounded searches and tests are supporting evidence, not proof.",
            "Independent adversarial replication and a primary-source novelty audit are mandatory for any accepted frontier claim.",
            "Prior negative/collapse results are preserved and all interface/clock/encoder/table costs are charged.",
            "Bounded searches are declared; no unbounded backtracking or heuristic impossibility claim is accepted.",
        ],
        "dependencies": [],
        "success_certificate": (
            "At least one complete proof certificate for track A, B or C satisfying the full "
            "round8_proof_certificate_v1 schema (model/hypotheses, hash-bound proof artifact, "
            "terminal claim row, independent confirmed adversarial replication, sources/ novelty "
            "audit, exact test nodes, Lean artifact or explicit waiver with substitute checker, "
            "checker and passed command records), plus global adversarial, source-novelty, "
            "tests/Lean and final-report gates all passing."
        ),
        "baselines": [
            "Round-7 canonical-dyadic affine query algorithm O(g+log N+log T) and arbitrary-SLP Frobenius support worst case Theta(T).",
            "Round-7 Rule-110 unary-T P-completeness and conditional EXPTIME hardness under unverified H1; Rule-30 open.",
            "Round-7 clock-free total-observation collapse/recovery cost relations b_free <= b_stat <= b_free + ceil(log2 T).",
            "Ordinary expanded CA simulation and generic SLP causal cone E(N,T)=m^2+(T-m)N with m=min(T,floor(N/2)).",
            "Round-7 goal-protocol evaluator checking file/test/claim existence only; Round-8 adds complete-certificate predicate.",
        ],
        "acceptance_criteria": goal_criteria,
        "stop_rules": [
            {
                "condition": "Two rounds pass without a new exact theorem, counterexample or explicit reduction, or the model/encoding remains ambiguous.",
                "redirect": "Record the obstruction with the exact model, caps and negative map; downgrade to conjectural and redirect to the strongest surviving open question instead of adding variants.",
                "max_rounds_without_progress": 2,
            },
            {
                "condition": "A frontier claim lacks independent adversarial replication or a primary-source novelty audit, or the certificate is incomplete.",
                "redirect": "Keep the goal pending/conjectural and do not accept the certificate; require the missing replication/audit or retract the claim.",
                "max_rounds_without_progress": 2,
            },
            {
                "condition": "A bounded search or test is presented as proof, or a cost omits interface/clock/encoder/table charges.",
                "redirect": "Downgrade to numerically supported/supporting evidence, restore the exact model and accounting, and re-run the exact checker on declared bounds.",
                "max_rounds_without_progress": 2,
            },
        ],
        "next_experiment": (
            "Complete at least one track certificate (A: arbitrary-SLP algorithm or lower bound; "
            "B: verify/refute H1 lift or alternative hardness; C: exact partial-observation/feedback "
            "theorem) and pass it through adversarial replication, source-novelty audit, tests/Lean "
            "and evaluator before writing report_round8.md."
        ),
        "stale_after_evaluations": DEFAULT_STALE_AFTER_EVALUATIONS,
        "stale_after_seconds": DEFAULT_STALE_AFTER_SECONDS,
        "requires_external_scheduler": True,
        "tasks": tasks,
    }


def build_queue(root: Path | str = ROOT) -> dict:
    root_path = Path(root)
    goal = build_goal()
    return {
        "schema": QUEUE_SCHEMA,
        "updated_round": 8,
        "current_round": 8,
        "goal_id": GOAL_ID,
        "generated_by": "experiments/round8_goal/queue.py",
        "source_files": list(SOURCE_FILES),
        "source_sha256": {path: sha256_file(root_path / path) for path in SOURCE_FILES},
        "selection": {
            "goal_id": GOAL_ID,
            "required_tracks": ["A", "B", "C"],
            "resolved_if": "at least one complete proof certificate in any required track",
            "acceptance_gates": list(REQUIRED_GATES),
            "candidate_certificates": {
                track: list(paths) for track, paths in TRACK_CERTIFICATES.items()
            },
        },
        "claim_columns": list(CLAIM_COLUMNS),
        "policy": {
            "goal": "resolve at least one frontier theorem, not all three",
            "acceptance": "complete hash-bound proof certificate plus adversarial, source-novelty, tests/Lean and final-report gates",
            "pending": "unenforced missing artifacts or incomplete certificates are recorded pending, not accepted",
            "staleness": "caller-supplied state and optional caller clock only; no daemon",
            "determinism": "static data plus brief hashes; repeated builds are byte-identical",
        },
        "protocol": _protocol(),
        "external_requirements": _external_requirements(),
        "priorities": [GOAL_ID],
        "queue_checks": _queue_checks(),
        "goals": [goal],
    }


def dump_json(value: dict) -> str:
    return json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
