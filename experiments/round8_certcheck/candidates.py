"""Registry specifications for existing Round-7 candidates on tracks A/B/C.

These specs are the source of truth for ``registry.json``; the builder pins
all paths, claims, Lean theorem statements, tests and audit excerpts by hash.
Round-7B claims without an independent adversarial audit are deliberately not
registered here.
"""

from __future__ import annotations

ADV_LEDGER = "experiments/round7_adversarial/claims.tsv"
ADV_RESULTS = "experiments/round7_adversarial/results.json"
FINDINGS = "sources/round7_findings.md"
SRC_LEDGER = "sources/round7_claims.tsv"
SLP_LEDGER = "experiments/round7_slp_algorithms/claims.tsv"
HARD_LEDGER = "experiments/round7_hardness/claims.tsv"
NLSCREEN_LEDGER = "experiments/round7_nonlinear_screen/claims.tsv"
CLOCK_LEDGER = "experiments/round7_clockfree_theory/claims.tsv"
LEAN_LEDGER = "proofs/lean/round7/round7_claims.tsv"


def _claim(ledger: str, claim_id: str, status: str) -> dict[str, str]:
    return {"ledger": ledger, "id": claim_id, "status": status}


def _theorem(name: str) -> dict[str, str]:
    return {"name": name, "file": "proofs/lean/Round7.lean"}


def _test(node: str) -> dict[str, str]:
    return {"node": node, "expected": "pass"}


CANDIDATE_SPECS = [
    {
        "certificate_id": "X5-A-ALG-DYADIC-SLP",
        "target": "A",
        "kind": "algorithm",
        "title": "Canonical-dyadic affine SLP query algorithm with exact finite checks",
        "status": "proved",
        "model_scope": (
            "fixed affine elementary CA rule; canonical dyadic binary SLP of g nodes "
            "with root N=2^H on a ring or zero-padded infinite line; target cell i and "
            "binary T; exact GF(2) 4x4 matrix transition; bounded checks are supporting "
            "evidence only"
        ),
        "assumptions": [
            "rule is one of the 16 affine elementary rules under f_r(l,c,h)=(r>>(4l+2c+h))&1",
            "grammar is canonical dyadic: power-of-two root and equal-size children",
            "model is periodic ring of power-of-two width or zero-padded infinite line, not fixed-zero open boundary",
            "T is binary and all reported checks use exact GF(2)/integer arithmetic",
        ],
        "claim_refs": [
            _claim(SLP_LEDGER, "L7-L5-C4", "proved"),
            _claim(SLP_LEDGER, "L7-L5-C8", "proved"),
        ],
        "proof_files": ["experiments/round7_slp_algorithms/notes.md"],
        "implementation_files": [
            "experiments/round7_slp_algorithms/core.py",
            "experiments/round7_slp_algorithms/checks.py",
        ],
        "data_files": [
            "experiments/round7_slp_algorithms/data/results.json",
            "experiments/round7_slp_algorithms/manifest.json",
        ],
        "test_invocations": [
            _test(
                "tests/test_round7_slp_algorithms.py"
                "::test_large_delta_fast_path_matches_exact_formulas_and_ratios"
            ),
            _test(
                "tests/test_round7_slp_algorithms.py"
                "::test_examples_agreement_and_ratios_shape"
            ),
        ],
        "adversarial_audit": {
            "verdict": "independently_reproduced",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C31", "independently reproduced"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "search_based_novelty_gap",
            "artifact": FINDINGS,
            "section": "B9",
            "excerpt": "This is a search-based absence, not proof of novelty.",
            "claim_ref": _claim(SRC_LEDGER, "R7-C26", "conjectural"),
        },
    },
    {
        "certificate_id": "X5-A-CEX-OPEN-BOUNDARY-TRUNCATION",
        "target": "A",
        "kind": "counterexample",
        "title": "Naive Frobenius offset truncation fails on fixed-zero open blocks",
        "status": "refuted",
        "model_scope": (
            "fixed affinity additive rule on a finite fixed-zero open block [0,N) "
            "versus periodic ring/infinite line Frobenius offset formula; exact bounded "
            "enumeration N<=8, T<=6"
        ),
        "assumptions": [
            "open block cells outside [0,N) are fixed to zero at every time step",
            "periodic-ring formula dropping out-of-range terms does not commute across boundaries",
            "counterexample is an exact finite instance, not an asymptotic claim",
        ],
        "claim_refs": [
            _claim(ADV_LEDGER, "L9R7-C16", "refuted"),
            _claim(SLP_LEDGER, "L7-L5-C7", "proved"),
        ],
        "proof_files": ["experiments/round7_adversarial/notes.md"],
        "implementation_files": ["experiments/round7_adversarial/slp_audit.py"],
        "data_files": [ADV_RESULTS],
        "test_invocations": [
            _test(
                "tests/test_round7_adversarial.py"
                "::test_additive_ring_exhaustive_and_open_boundary_failure"
            )
        ],
        "counterexample": {
            "refuted_claim_id": "L9R7-C16",
            "summary": "Naive Frobenius offset truncation gives 0 instead of 1 on an open block.",
            "instance": {
                "rule": 90,
                "N": 2,
                "T": 2,
                "initial_row": [1, 0],
                "target": 0,
                "model": "open_block_fixed_zero",
            },
            "claimed_outcome": "truncated periodic offset formula predicts 0",
            "observed_outcome": "exact open-boundary evolution gives 1",
        },
        "adversarial_audit": {
            "verdict": "refutation_confirmed",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C16", "refuted"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "prior_art_boundary_recorded",
            "artifact": FINDINGS,
            "section": "B2",
            "excerpt": "the number of terms is not bounded by any polynomial in",
            "claim_ref": _claim(SRC_LEDGER, "R7-C14", "conjectural"),
        },
    },
    {
        "certificate_id": "X5-A-CEX-FROBENIUS-SUPPORT",
        "target": "A",
        "kind": "counterexample",
        "title": "Explicit Frobenius term enumeration has support 2^popcount(T)=T+1",
        "status": "refuted",
        "model_scope": (
            "wide periodic ring with additive Rule 90; explicit Frobenius monomial/"
            "shift-DAG term enumeration at T=2^L-1; exact support counts L=1..12"
        ),
        "assumptions": [
            "additive Rule 90 under f_r(l,c,h)=(r>>(4l+2c+h))&1 on wide periodic ring",
            "ring width is large enough that offsets do not collide (wide-ring model)",
            "claim refutes explicit term enumeration as polylog; it does not prove an arbitrary-SLP lower bound",
        ],
        "claim_refs": [_claim(ADV_LEDGER, "L9R7-C19", "refuted")],
        "proof_files": ["experiments/round7_adversarial/notes.md"],
        "implementation_files": ["experiments/round7_adversarial/slp_audit.py"],
        "data_files": [ADV_RESULTS],
        "test_invocations": [
            _test(
                "tests/test_round7_adversarial.py"
                "::test_frobenius_support_scaling_and_closed_forms"
            )
        ],
        "counterexample": {
            "refuted_claim_id": "L9R7-C19",
            "summary": "Explicit Frobenius support grows exponentially in log T at T=2^L-1.",
            "instance": {
                "rule": 90,
                "wide_ring": True,
                "L": 10,
                "T": 1023,
                "T_binary": "1111111111",
                "support_size": 1024,
            },
            "claimed_outcome": "explicit Frobenius term enumeration is polynomial in log T",
            "observed_outcome": "support size is 2^L = T+1 = 1024 at L=10",
        },
        "adversarial_audit": {
            "verdict": "refutation_confirmed",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C19", "refuted"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "prior_art_boundary_recorded",
            "artifact": FINDINGS,
            "section": "B2",
            "excerpt": "the number of terms is not bounded by any polynomial in",
            "claim_ref": _claim(SRC_LEDGER, "R7-C14", "conjectural"),
        },
    },
    {
        "certificate_id": "X5-B-THM-CONDITIONAL-LIFT",
        "target": "B",
        "kind": "proof",
        "title": "Conditional H1 lifting theorem for EXPTIME-hardness of M4 prediction",
        "status": "proved",
        "model_scope": (
            "fixed radius-one CA rule; M4 = SLP-row initial configuration with binary T; "
            "reduction from arbitrary EXPTIME machines under hypothesis H1; conditional "
            "implication only, H1 for Rule 110 remains unverified"
        ),
        "assumptions": [
            "H1: fixed rule r has an SLP-liftable polynomial-time TM simulation with O(1) periodic blocks, poly-size seed, poly-bit parameters and polynomial CA time",
            "Rule-110 H1 is supported but not verified in this lane; no unconditional Rule-110 EXPTIME-hardness is claimed",
            "prediction models and boundary encodings are those declared in experiments/round7_hardness/notes.md",
            "R7H-09 is the separate conjectural premise record; finite arithmetic checks are not a proof of H1",
        ],
        "claim_refs": [
            _claim(HARD_LEDGER, "R7H-08", "proved"),
            _claim(HARD_LEDGER, "R7H-09", "conjectural"),
        ],
        "proof_files": ["experiments/round7_hardness/notes.md"],
        "implementation_files": [
            "experiments/round7_hardness/core.py",
            "experiments/round7_hardness/examples.py",
        ],
        "data_files": [
            "experiments/round7_hardness/data/results.json",
            "experiments/round7_hardness/manifest.json",
        ],
        "test_invocations": [
            _test(
                "tests/test_round7_hardness.py"
                "::test_model_matrix_lift_and_citation_boundaries"
            ),
            _test(
                "tests/test_round7_hardness.py"
                "::test_committed_results_and_manifest_reproduce_exactly"
            ),
        ],
        "adversarial_audit": {
            "verdict": "independently_reproduced",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C29", "independently reproduced"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "search_based_novelty_gap",
            "artifact": FINDINGS,
            "section": "B4",
            "excerpt": "No primary theorem classifying fixed-",
            "claim_ref": _claim(SRC_LEDGER, "R7-C17", "conjectural"),
        },
    },
    {
        "certificate_id": "X5-B-CEX-PERMUTIVE-NOT-BIJECTIVE",
        "target": "B",
        "kind": "counterexample",
        "title": "Permutivity does not imply finite-ring bijectivity",
        "status": "refuted",
        "model_scope": (
            "fixed radius-one ECA rules on periodic rings N=3..8 versus bi-infinite "
            "permutivity/surjectivity; exact truth-table/orbit enumeration"
        ),
        "assumptions": [
            "periodic ring widths N=3..8, exhaustive rule map on all states",
            "permutivity is a local/bi-infinite property; finite-ring bijectivity is separate",
            "bounded width range supports counterexamples but does not classify all widths",
        ],
        "claim_refs": [_claim(ADV_LEDGER, "L9R7-C23", "refuted")],
        "proof_files": ["experiments/round7_adversarial/notes.md"],
        "implementation_files": ["experiments/round7_adversarial/nonlinear_audit.py"],
        "data_files": [ADV_RESULTS],
        "test_invocations": [
            _test(
                "tests/test_round7_adversarial.py"
                "::test_nonlinear_screen_permutivity_degree_and_orbits"
            )
        ],
        "counterexample": {
            "refuted_claim_id": "L9R7-C23",
            "summary": "Left-permutive Rule 30 is bijective on no tested finite ring.",
            "instance": {
                "rule": 30,
                "permutivity": "left-permutive",
                "ring_widths_checked": [3, 4, 5, 6, 7, 8],
                "bijective_widths": [],
                "bijection_counts_N3_to_N8": [36, 8, 16, 6, 16, 8],
            },
            "claimed_outcome": "permutive rules are bijective on finite rings",
            "observed_outcome": "Rule 30 is left-permutive and bijective on none of N=3..8",
        },
        "adversarial_audit": {
            "verdict": "refutation_confirmed",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C23", "refuted"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "prior_art_boundary_recorded",
            "artifact": FINDINGS,
            "section": "B7",
            "excerpt": (
                "bipermutive CAs (including 90, 105, 150) are conjugate to a "
                "one-sided full shift"
            ),
            "claim_ref": _claim(SRC_LEDGER, "R7-C24", "proved"),
        },
    },
    {
        "certificate_id": "X5-B-CEX-RING-NILPOTENCE",
        "target": "B",
        "kind": "counterexample",
        "title": "Nilpotence is ring-size and model dependent",
        "status": "refuted",
        "model_scope": (
            "fixed additive ECA rules Rule 90 and Rule 150 on exact small periodic "
            "rings N=5,6 versus widths 4,8; exhaustive finite state-transition orbits"
        ),
        "assumptions": [
            "periodic ring widths N=5,6 (and comparison N=4,8)",
            "nilpotence means some finite iterate is the constant-zero/one map on all states",
            "bounded small-ring counterexamples do not classify all ring sizes",
        ],
        "claim_refs": [_claim(ADV_LEDGER, "L9R7-C25", "refuted")],
        "proof_files": ["experiments/round7_adversarial/notes.md"],
        "implementation_files": ["experiments/round7_adversarial/nonlinear_audit.py"],
        "data_files": [ADV_RESULTS],
        "test_invocations": [
            _test(
                "tests/test_round7_adversarial.py"
                "::test_additive_ring_gcd_nilpotence_and_ring_dynamics"
            )
        ],
        "counterexample": {
            "refuted_claim_id": "L9R7-C25",
            "summary": "Rule 90 is nilpotent at N=4,8 but not at N=5,6; Rule 150 is not nilpotent at N=5,6.",
            "instance": {
                "rules": [90, 150],
                "rule90_nilpotent_at_N4_N8": True,
                "rule90_nilpotent_at_N5_N6": False,
                "rule150_nilpotent_at_N5_N6": False,
                "ring_sizes_checked": [5, 6],
            },
            "claimed_outcome": "nilpotence is a ring-size-independent property of the additive rule",
            "observed_outcome": "Rule 90 is nilpotent at N=4,8 but not N=5,6; Rule 150 is not nilpotent at N=5,6",
        },
        "adversarial_audit": {
            "verdict": "refutation_confirmed",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C25", "refuted"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "prior_art_boundary_recorded",
            "artifact": FINDINGS,
            "section": "B8",
            "excerpt": (
                "Additive CA have a complete algebraic classification on periodic rings"
            ),
            "claim_ref": _claim(SRC_LEDGER, "R7-C12", "proved"),
        },
    },
    {
        "certificate_id": "X5-B-ALG-SHIFT-RELATION",
        "target": "B",
        "kind": "algorithm",
        "title": "Shift-relation compressed-query algorithm for 64 nonlinear ECA rules",
        "status": "proved",
        "model_scope": (
            "fixed nonlinear ECA rules with exact shift relation F^a = R_{-s} F^{a+p}, "
            "a+p<=4 on infinite-line local maps; SLP initial row of g nodes; periodic "
            "ring or zero-padded evaluation for matched finite windows"
        ),
        "assumptions": [
            "relation search is bounded at a+p<=6 and finds 72 rules, 64 nonlinear, all with a+p<=4",
            "queries use at most 7 SLP cell accesses per target cell",
            "bounded validation covers declared small rings and SLP grammars; no query lower bound is claimed",
        ],
        "claim_refs": [
            _claim(NLSCREEN_LEDGER, "L7-L6-C4", "proved"),
            _claim(NLSCREEN_LEDGER, "L7-L6-C6", "proved"),
        ],
        "proof_files": ["experiments/round7_nonlinear_screen/notes.md"],
        "implementation_files": [
            "experiments/round7_nonlinear_screen/queries.py",
            "experiments/round7_nonlinear_screen/structure.py",
            "experiments/round7_nonlinear_screen/slp.py",
        ],
        "data_files": ["experiments/round7_nonlinear_screen/data/results.json"],
        "test_invocations": [
            _test(
                "tests/test_round7_nonlinear_screen.py"
                "::test_structural_classes_relations_windows_and_cheap_counts"
            ),
            _test(
                "tests/test_round7_nonlinear_screen.py"
                "::test_data_manifest_claims_and_scope"
            ),
        ],
        "adversarial_audit": {
            "verdict": "independently_reproduced",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C31", "independently reproduced"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "search_based_novelty_gap",
            "artifact": FINDINGS,
            "section": "B9",
            "excerpt": "This is a search-based absence, not proof of novelty.",
            "claim_ref": _claim(SRC_LEDGER, "R7-C26", "conjectural"),
        },
    },
    {
        "certificate_id": "X5-C-THM-COLLAPSE-RECOVERY",
        "target": "C",
        "kind": "proof",
        "title": "Clock-free interface collapse and explicit-clock recovery cost theorem",
        "status": "proved",
        "model_scope": (
            "time-invariant deterministic interface/Mealy regions with finite states and "
            "events; open-loop protocol over finite horizon T; exact collapse to Mealy "
            "replacement and explicit phase-clock recovery with charged interface cost; "
            "Lean core plus finite witness checks"
        ),
        "assumptions": [
            "finite deterministic interface processes/Mealy machines with declared alphabet and initial states",
            "open-loop total input/full output protocol; quiescence convention stated per theorem",
            "finite horizon T>=1; acyclic T+1-state and cyclic T-state clock conventions kept separate",
            "cost units are state bits and table entries; no physical energy or real-time claim",
        ],
        "claim_refs": [
            _claim(CLOCK_LEDGER, "L1R7-C5", "proved"),
            _claim(CLOCK_LEDGER, "L1R7-C6", "proved"),
            _claim(CLOCK_LEDGER, "L1R7-C10", "proved"),
            _claim(CLOCK_LEDGER, "L1R7-C13", "proved"),
            _claim(LEAN_LEDGER, "R7LEAN-001", "proved"),
            _claim(LEAN_LEDGER, "R7LEAN-002", "proved"),
            _claim(LEAN_LEDGER, "R7LEAN-003", "proved"),
        ],
        "theorem_ids": [
            _theorem("phaseMachine_realizes"),
            _theorem("phaseCarry_achievable"),
            _theorem("clockPortMachine_realizes"),
            _theorem("freeClockBits_le_phaseCarryBits"),
            _theorem("phaseCarryBits_le_clockPortBits"),
            _theorem("chain_lower_bound"),
            _theorem("chainSchedule_minimalStates"),
            _theorem("chainSchedule_minimalBits"),
            _theorem("chainSchedule_clockCost_separation"),
            _theorem("twoPhase_clockCost_separation"),
        ],
        "proof_files": [
            "proofs/lean/Round7.lean",
            "experiments/round7_clockfree_theory/notes.md",
        ],
        "implementation_files": ["experiments/round7_clockfree_theory/core.py"],
        "data_files": [
            "experiments/round7_clockfree_theory/results.json",
            "experiments/round7_clockfree_theory/manifest.json",
        ],
        "test_invocations": [
            _test(
                "tests/test_round7_clockfree_theory.py"
                "::test_witness_reports_all_relations_and_exact_values"
            ),
            _test(
                "tests/test_round7_adversarial.py"
                "::test_phase_chain_witnesses_and_horizon_loopholes"
            ),
            _test("tests/test_round7_lean.py::test_round7_imports_no_mathlib_or_sorry"),
        ],
        "adversarial_audit": {
            "verdict": "independently_reproduced",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C2", "independently reproduced"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "search_based_novelty_gap",
            "artifact": FINDINGS,
            "section": "A6",
            "excerpt": (
                "No source found defines a time-invariant interactive transducer "
                "whose only time source is interaction events"
            ),
            "claim_ref": _claim(SRC_LEDGER, "R7-C10", "conjectural"),
        },
    },
    {
        "certificate_id": "X5-C-CEX-CLOCK-CONVENTION",
        "target": "C",
        "kind": "counterexample",
        "title": "Explicit-clock state/bit cost is convention-dependent at powers of two",
        "status": "refuted",
        "model_scope": (
            "explicit phase-clock source over horizon T with acyclic-quiescent versus "
            "cyclic/holding/closed-loop conventions; exact state/bit counts and trace "
            "languages up to T; T=4 witness and T<=8 discrepancy grid"
        ),
        "assumptions": [
            "acyclic convention requires exact prefix-prefix trace language with endpoint quiescence",
            "cyclic convention allows post-horizon clock events or closed-loop blocking after T",
            "both models are exact finite implementations; discrepancy is the unqualified cost claim",
        ],
        "claim_refs": [_claim(ADV_LEDGER, "L9R7-C4", "refuted")],
        "proof_files": ["experiments/round7_adversarial/notes.md"],
        "implementation_files": [
            "experiments/round7_adversarial/clockfree_audit.py",
            "experiments/round7_adversarial/external_audit.py",
        ],
        "data_files": [
            ADV_RESULTS,
            "experiments/round7_adversarial/external_spot_checks.json",
        ],
        "test_invocations": [
            _test(
                "tests/test_round7_adversarial.py"
                "::test_clock_source_minimality_convention_split"
            )
        ],
        "counterexample": {
            "refuted_claim_id": "L9R7-C4",
            "summary": "Acyclic-quiescent and cyclic explicit clocks differ in state/bit cost at T=4.",
            "instance": {
                "T": 4,
                "acyclic_quiescent_clock": {"states": 5, "bits": 3},
                "cyclic_closed_loop_clock": {"states": 4, "bits": 2},
                "bit_discrepancy_T_values_up_to_8": [1, 2, 4, 8],
            },
            "claimed_outcome": "explicit clock cost is a convention-independent T+1 states / ceil(log2(T+1)) bits",
            "observed_outcome": "two exact conventions give 5 states/3 bits versus 4 states/2 bits at T=4",
        },
        "adversarial_audit": {
            "verdict": "refutation_confirmed",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C4", "refuted"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "prior_art_boundary_recorded",
            "artifact": FINDINGS,
            "section": "A5",
            "excerpt": (
                "For every time-varying system there is an equivalent time-invariant system"
            ),
            "claim_ref": _claim(SRC_LEDGER, "R7-C11", "conjectural"),
        },
    },
    {
        "certificate_id": "X5-C-CEX-QUIESCENCE",
        "target": "C",
        "kind": "counterexample",
        "title": "Quiescence semantics differ between partial and total interface models",
        "status": "refuted",
        "model_scope": (
            "one-state interface process under partial 'no enabled events' quiescence "
            "versus total absorbing input-insensitive constant-output quiescence; "
            "A=2, C=1, horizon T=2 exact trace comparison"
        ),
        "assumptions": [
            "partial interface semantics treat undefined events as no enabled event/quiescent halt",
            "total interface semantics use absorbing constant-output transitions for every input",
            "cross-lane comparisons must declare which quiescence convention and table entries apply",
        ],
        "claim_refs": [_claim(ADV_LEDGER, "L9R7-C6", "refuted")],
        "proof_files": ["experiments/round7_adversarial/notes.md"],
        "implementation_files": ["experiments/round7_adversarial/clockfree_audit.py"],
        "data_files": [ADV_RESULTS],
        "test_invocations": [
            _test(
                "tests/test_round7_adversarial.py"
                "::test_bus_composition_feedback_blocking_quiescence"
            )
        ],
        "counterexample": {
            "refuted_claim_id": "L9R7-C6",
            "summary": "Same one-state count yields 0 entries/empty trace versus 2 entries/constant output.",
            "instance": {
                "state_count_both": 1,
                "A": 2,
                "C": 1,
                "partial_no_enabled_events_entries": 0,
                "partial_output_trace_T2": [],
                "total_absorbing_constant_output_entries": 2,
                "total_output_trace_T2": [0, 0],
            },
            "claimed_outcome": "quiescence has one unambiguous entry count and output trace",
            "observed_outcome": "partial quiescence has 0 entries/empty trace; total absorbing quiescence has 2 entries/[0,0] at T=2",
        },
        "adversarial_audit": {
            "verdict": "refutation_confirmed",
            "claim_ref": _claim(ADV_LEDGER, "L9R7-C6", "refuted"),
            "artifact": ADV_RESULTS,
        },
        "novelty_audit": {
            "verdict": "search_based_novelty_gap",
            "artifact": FINDINGS,
            "section": "A6",
            "excerpt": "what an idle/quiescent state means when no event arrives",
            "claim_ref": _claim(SRC_LEDGER, "R7-C10", "conjectural"),
        },
    },
]

if not isinstance(CANDIDATE_SPECS, list):
    raise TypeError("CANDIDATE_SPECS must be a list")
