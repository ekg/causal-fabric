"""Pass/refute matrix: frontier claim, verdict, strongest objection, minimal witness.

Verdict values:
  pass            bounded certificate or independently reproduced statement holds
  refute          concrete counterexample or internal contradiction falsifies the claim
  conditional     holds only under an explicitly named unverified hypothesis
  model-dependent changes with a declared convention/scope clause
  unverified      neither resolved nor refuted by current certificate
"""

from __future__ import annotations

from typing import Any

VERDICTS = {"pass", "refute", "conditional", "model-dependent", "unverified"}


def build_matrix(results: dict[str, Any]) -> list[dict[str, Any]]:
    A = results["target_a"]
    B = results["target_b"]
    C = results["target_c"]
    F = results["followup_audit"]
    rows: list[dict[str, Any]] = []

    def add(
        row_id: str,
        target: str,
        claim: str,
        verdict: str,
        ledger_status: str,
        strongest_objection: str,
        minimal_witness: str,
        evidence: str,
        source_ref: str,
    ) -> None:
        rows.append(
            {
                "id": row_id,
                "target": target,
                "claim": claim,
                "verdict": verdict,
                "ledger_status": ledger_status,
                "strongest_objection": strongest_objection,
                "minimal_witness": minimal_witness,
                "evidence": evidence,
                "source_ref": source_ref,
            }
        )

    # ------------------------------------------------------------------ cross
    add(
        "X1-R0",
        "cross",
        "The merged Round-8 evidence resolves at least one frontier target unconditionally.",
        "refute",
        "refuted",
        "Target A is resolved only conditionally on P!=oplusP and only for Rules 60/90/102 (Rule 150/105 open); Target B's BlockCA theorem is conditional on H-UTM and lacks a concrete fixed universal rule/nonlinearity check, and Rule 110 remains untouched; Target C is a scoped context-relative precursor theorem, not universal substitutivity.",
        "A3 conditional reduction (X1-A11), B3 explicit checks with varying q (X1-B12/B13), C1/C4 scope tensions (X1-C15)",
        "matrix rows X1-A10/A11/A12, X1-B11/B12/B13, X1-C10..C15; followup_audit results",
        "merged main artifacts; ROUND8_BRIEF.md",
    )

    # ------------------------------------------------------------------ Track A
    ring = A["additive_baseline"]["ring_formula"]
    add(
        "X1-A1",
        "A",
        "For all 8 GF(2)-linear rules the Frobenius ring formula matches direct evolution for widths 1..6 and T=0..8.",
        "pass",
        "independently reproduced",
        "Finite exact check only; the general proof is Frobenius in GF(2)[z]/(z^N-1), not a query lower bound.",
        "Ring collision N=8,T=8 gives zero maps for rules {0,60,90,102} and identity for {150,170,204,240}, so wide-ring formulas cannot be reused blindly.",
        f"{ring['checks']} exact checks, {len(ring['mismatches'])} mismatches; Rule-150 offset support 3,5,11,21,43,85,171,341 has cancellations; Rule-90 minimal nilpotence exponents N=1,2,4,8,16 are 1,1,2,4,8.",
        "context.md calibration; Round-6/Track-A baseline",
    )
    add(
        "X1-A2",
        "A",
        "Explicit two-tap Frobenius term expansion has support 2^popcount(T), attaining T+1 at T=2^L-1 (Rule 90).",
        "pass",
        "independently reproduced",
        "Rule 150 (three taps) has collisions and its support can exceed T+1 (85 at T=63 and 341 at T=255), so 'Theta(T)' is not uniform over all additive rules; moreover support size is an enumeration cost, not a query lower bound.",
        "Rule 90 T=1023 (10 binary bits) has 1024 support positions; Rule 150 T=255 has 341 support positions while T=255.",
        "rule90_blowup L=1..10 (support=2^L=T+1 all true); rule150_support L=1..8; wide support grid rules 60/90/102 T=0..12 all 2^popcount.",
        "experiments/round7_adversarial/slp_audit.py; Martin-Odlyzko-Wolfram",
    )
    sq = A["support_vs_query"]
    qw = sq["periodic_slp_witness"]
    cw = sq["constant_row_witness"]
    add(
        "X1-A3",
        "A",
        "Support blow-up (Theta(T)) implies a poly(g,logN,logT) query algorithm is impossible for arbitrary SLP rows.",
        "refute",
        "refuted",
        "This is a non sequitur: support blow-up rules out only explicit term enumeration. A periodic-row SLP with huge wide-ring support has a constant-time cycle-reduced query.",
        f"Block 101 repeated 2^6 times: SLP g={qw['g']}, N={qw['N']} (program bits {qw['program_bits']['program_bits']}), T={qw['T']} (6 binary bits), Rule-90 wide support {qw['queries'][0]['wide_support']}, yet every query matches the 3-ring period-1 reduction.",
        f"Periodic collapse {sq['periodic_collapse']['checks']} checks, {sq['periodic_collapse']['mismatch_count']} mismatches; constant-row SLP g={cw['g']}, N={cw['N']}, T={cw['T']} has support {cw['wide_support_rule90']} and output all-zero; all periodic SLP queries match.",
        "explicit periodic-block SLP and constant-row witnesses",
    )
    dy = A["dyadic_scope"]
    add(
        "X1-A4",
        "A",
        "The O(g+logN+logT) dyadic contraction applies to arbitrary SLP shapes or simply to N=2^H.",
        "refute",
        "refuted",
        "The fast path needs recursive equal-length halves (canonical dyadic) plus declared handling of the ring; N a power of two alone does not make an SLP dyadic, and non-dyadic shapes are outside the proof.",
        f"Smallest non-dyadic SLP has g={dy['smallest_nondyadic']['nodes']}, N={dy['smallest_nondyadic']['length']} and root split 2+1; unbalanced N=4 power-of-two SLP has g={dy['unbalanced_power_of_two_length']['nodes']} and root split 3+1 (prediction checks still match direct expansion).",
        f"Balanced builder: {dy['balanced_builder_scope']['dyadic_true_count']}/276 power-of-two words pass dyadic predicate, {dy['balanced_builder_scope']['dyadic_false_nonpow2_count']}/232 non-power lengths fail it.",
        "round7_slp_algorithms; scope audit",
    )
    bt = dy["program_bits_rows"]
    add(
        "X1-A5",
        "A",
        "SLP accounting bounds N<=2^(g-1) and O(g) bit cost are convention-free.",
        "model-dependent",
        "refuted",
        "Terminals-free conventions shift the max length to 2^g; unused symbols break tightness; declared bit serialization exceeds g for every g>=1 under the stated 2-bit-opcode encoding, so 'O(g) bit operations' needs a word-RAM caveat.",
        f"Doubling-chain g=8 gives N=2^7=128 and {bt[7]['program_bits']} declared program bits (>8); free-terminal convention gives 2^8=256; SLP with total g=8 and reachable 3 has length 2, not 64.",
        f"g=1..10 program bits {[row['program_bits'] for row in bt]}; access visits equal g on doubling chain (g=20, N=2^19, 20 visits, expansion refused).",
        "Round-7 encoding audit; context.md required definitions",
    )
    bd = A["boundary_encoding"]
    add(
        "X1-A6",
        "A",
        "Frobenius/closed-form ring results transfer to open zero-boundary or infinite zero-background models.",
        "refute",
        "refuted",
        "Finite boundary shifts do not commute: (L+R)^2 != L^2+R^2 at an edge, and affine rules with a constant term do not preserve finite support; ring, fixed-zero open, and infinite zero-background are three distinct models.",
        f"Rule 90 N=2,T=2,row 10: open output 10 vs naive truncated Frobenius 00; Rule 15 N=1,T=2: open 1 vs infinite-line 0; ring gives 00 vs open 10 at the Rule-90 witness.",
        f"Naive-truncation mismatches {bd['open_boundary_naive_truncation']['full_cap_mismatch_count']}/{bd['open_boundary_naive_truncation']['checks']} at N<=8,T<=6; first counterexample R90 N=2,T=2 want [1,0] got [0,0].",
        "Round-7 boundary audit; Track-A required declaration clause",
    )
    te = bd["binary_time_encoding"]
    ri = bd["rule_as_input_toy"]
    add(
        "X1-A7",
        "A",
        "Unary and binary T, and fixed-rule versus rule-as-input encodings, are interchangeable in complexity statements.",
        "refute",
        "refuted",
        "T=2^20 has 21 binary bits but 1,048,576 unary symbols and numeric steps; rule input is an 8-bit/256-value finite lookup; a reduction that picks rule 0 vs 255 per instance cannot certify fixed-rule hardness.",
        f"T=2^20: binary bits {te['T_binary_bits']} vs unary length {te['unary_T_length']}; rules 0 and 255 are constant for T>=1; Rule 90 width-4 at T=2^20 is zero, Rule 150 identity.",
        f"Rule table {ri['rule_table_values']} values, {ri['rule_table_bits']} bits; binary exponentiation steps {te['binary_exponentiation_bit_steps']}; constant-rule rows both true.",
        "Round-7 hardness model matrix; source audit B3/B4",
    )
    add(
        "X1-A8",
        "A",
        "The full additive/affine arbitrary-SLP prediction class is resolved by A3 for every additive/affine rule.",
        "refute",
        "refuted",
        "A3 resolves fixed Rules 60/90/102 (and affine complements 195/165/153) conditionally on P!=oplusP, but Rule 150 and its complement 105 remain open (AB-15); monomial/trivial rules 0/170/204/240 are easy. An all-rules claim is false.",
        "Rule 150: in oplusP, no poly algorithm and no hardness reduction; AB-15 bounded subcube scan is negative evidence only.",
        "A3 AB-12/AB-15; followup A3 audit; Rule 150 support/Model-S separation in main A3 notes.",
        "experiments/round8_additive_bounds/claims.tsv AB-12, AB-15",
    )
    add(
        "X1-A9",
        "A",
        "Whole-field output or non-GF(2) alphabets are covered by a polylog query claim.",
        "model-dependent",
        "refuted",
        "A whole row has N<=2^(g-1) bits to output, so output size is exponential in g; the additive/XOR analysis requires GF(2) or a declared field; a single-cell query is essential.",
        "g=7 realises N=64 cells; a point query is 1 bit while whole-field output is 64 bits (and up to 2^(g-1) generally).",
        "All Track-A checks use single-cell outputs and GF(2) coefficients; binary T only affects the coefficient polynomial.",
        "context.md; GOAL_SPEC g2-c5",
    )

    # ------------------------------------------------------------------ Track B
    rb = B["rule110_basics"]
    add(
        "X1-B1",
        "B",
        "Rule 110 local structure, orbit {110,124,137,193} and ether facts are correctly stated.",
        "pass",
        "independently reproduced",
        "Exact finite facts do not imply hardness; the orbit transfer is only for reflection/complement conjugacies (not general block conjugacy).",
        f"Truth table {rb['truth_table']}; ANF degree {rb['degree']}; not left/right/center permutive; ether preperiod/period {rb['ether']['rule110_preperiod']}/{rb['ether']['rule110_period']} with one-step rotation {rb['ether']['rule110_shift_one_step']}; Rule 30 ether {rb['ether']['rule30_preperiod']}/{rb['ether']['rule30_period']}.",
        f"{rb['conjugacy']['checks']} ring conjugacy checks, {rb['conjugacy']['mismatch_count']} mismatches; orbit computed as {rb['orbit_110']} and disjoint from Rule 30 {rb['orbit_30']}.",
        "report_round7 section 3.4; R7H-04",
    )
    add(
        "X1-B2",
        "B",
        "Unconditional Rule-110 EXPTIME-hardness (M4: SLP row, binary T) is established.",
        "refute",
        "refuted",
        "Only the implication H1 => EXPTIME-complete is proved (Theorem L); H1's glider-level phase/uniformity/block construction is explicitly unverified, and pure periodic rows collapse to small-ring behavior.",
        "H1 parts 1-3 all unverified; if the explicit seed is removed or only fixed-period blocks remain, M5 is in P (14-cell ether has period 7; T=2^40+12345 predicted by cycle reduction).",
        "R7H-09 labels H1 conjectural; our periodic collapse 2,160 checks/0 mismatches; H1 scaling arithmetic alone is polynomial.",
        "ROUND8_BRIEF.md target B; experiments/round7_hardness/claims.tsv R7H-08/R7H-09",
    )
    add(
        "X1-B3",
        "B",
        "Given H1, the lift to EXPTIME-hardness/completeness is valid.",
        "conditional",
        "conjectural",
        "The implication is valid arithmetic and logic, but H1 is a strong construction property: O(1) explicitly given periodic blocks plus a poly-size seed, binary repetition counts, poly(log t)-computable targets, and exact output convention. Any block of length growing with t or non-identical repetition breaks it.",
        "Pure p-periodic block compression (period 1 or 2) has state space 2^p and collapses to P; H1 must retain an input-dependent poly-size seed and exponentially growing ring window.",
        f"H1 scaling arithmetic n=1..5 polynomial; block+seed SLP example g={B['periodic_collapse']['block_seed_slp_witness']['g']}, N={B['periodic_collapse']['block_seed_slp_witness']['N']}, program bits {B['periodic_collapse']['block_seed_slp_witness']['program_bits']['program_bits']}; H1 parts all unverified.",
        "R7H-08 proof; R7H-09 citations",
    )
    pc = B["periodic_collapse"]
    add(
        "X1-B4",
        "B",
        "Exponentially long periodic-block SLPs from small g establish hardness by themselves.",
        "refute",
        "refuted",
        "Any p-periodic row on a ring N=k*p evolves exactly as the p-ring, so its state space is 2^p; for fixed or small p it is in P even with binary T. Only a block period exponential in input size or an input-dependent seed can carry hard computation.",
        f"Rule-110 block 10 repeated 2^10: g={pc['periodic_slp_witness']['g']}, N={pc['periodic_slp_witness']['N']}, preperiod/period {pc['periodic_slp_witness']['preperiod']}/{pc['periodic_slp_witness']['period']}, T=2^20 prediction {pc['periodic_slp_witness']['predicted_index1_bit']} matches cycle reduction.",
        f"Periodic collapse {pc['periodic_collapse']['checks']} checks/0 mismatches; all p<=6 patterns stay within preperiod+period<=2^p; ether huge T matches cycle; small-period cycle table.",
        "R7H-05/R7H-06; M5 model",
    )
    bw = B["boundary_wrap"]
    add(
        "X1-B5",
        "B",
        "A ring-simulation lift is valid without a no-wrap guard or declared boundary model.",
        "refute",
        "refuted",
        "Ring wrap-around changes Rule-110 predictions whenever the light cone crosses the cut; ring/open/infinite-zero are different boundary models, and an explicit window condition N>=2T+1 is needed.",
        "Rule 110 N=1,T=1,row 1: ring 0 vs open/infinite 1 (minimal wrap witness).",
        f"Window no-wrap lemma {bw['window_lemma_no_wrap']['checks']} checks/0 mismatches; ring-vs-line difference counts rise with T (e.g., N=3,T=2: 6/8 rows).",
        "Round-7 window lemma R3; H110-ring lift question",
    )
    add(
        "X1-B6",
        "B",
        "Unary-T P-completeness of Rule-110 prediction lifts to binary T.",
        "refute",
        "refuted",
        "Shorter binary T changes the input size; M1/M2 are in P, M3 is in PSPACE (so not EXPTIME-hard if PSPACE!=EXPTIME), and M4 needs both succinct input and binary T. No poly-time simulation converts unary-T instances into binary-T hardness.",
        "T=2^20 binary 21 bits vs unary 1,048,576 symbols; M3 explicit-row binary-T exact class is open in R7H-07 (PSPACE-hardness requires H_space).",
        "Model table arithmetic g/b rows; cone formula 56 checks/0 mismatches; R7H-07 status.",
        "Neary-Woods Thm 1 (unary t); R7H-07",
    )
    add(
        "X1-B7",
        "B",
        "Rule-as-input (M6) supplies hardness beyond the fixed-rule problems or a rule-choice reduction proves fixed-rule hardness.",
        "refute",
        "refuted",
        "The 256-rule table is constant-size (8 bits), so M6 is a finite lookup over fixed-rule languages; choosing rule 0 vs 255 based on the answer tests trivial constant rules and is not evidence that any fixed rule is hard.",
        "Rules 0 and 255 are constant for all T>=1 on all checked rows; rule choice can encode an answer bit while both fixed-rule subproblems are trivial.",
        "Rule table 256 values/8 bits; constant-rule checks all true.",
        "R7H-11; Round-7 uniform/rule-input audit",
    )
    doc = B["hardness_model"]["documentation_conflicts"]
    add(
        "X1-B8",
        "B",
        "Explicit-row binary-T Rule-110 prediction is PSPACE-complete as stated in the synthesis documents.",
        "refute",
        "refuted",
        "The synthesis documents (report_round7, GOAL_SPEC, COUNTEREXAMPLES) assert PSPACE-completeness while the owning lane R7H-07 says PSPACE-hardness is open and requires H_space, and the source audit B4 found no primary theorem for binary-T fixed-rule prediction.",
        "CONTRADICTION: report_round7 section 3.4 / GOAL_SPEC g2 / COUNTEREXAMPLES.md vs R7H-07 / sources/round7_findings.md B4.",
        f"{len(doc)} documentation conflicts recorded; the M3 class is PSPACE upper, P-hard, exact class open.",
        "sources/round7_findings.md B4; experiments/round7_hardness/claims.tsv R7H-07",
    )
    add(
        "X1-B9",
        "B",
        "Novelty claims for SLP-compressed CA prediction, binary-T Rule-110 hardness and H1 are established beyond a search-based absence.",
        "unverified",
        "conjectural",
        "Source audit B9 is search-based with medium confidence and found no prior theorem; closest components (Markey-Schnoebelen, Lohrey, Chen-Verbin-Yu, Martin-Odlyzko-Wolfram, Neary-Woods) are standard and must be cited; this lane has no independent bibliographic verification.",
        "No published prior theorem found is not a novelty proof; binary-T classification remains unverified in B4.",
        "source audit summary B1-B10 and contradictions 1-10; no external re-check performed in X1.",
        "sources/round7_findings.md A6/B9/B10",
    )
    hm = B["hardness_model"]
    add(
        "X1-B10",
        "B",
        "Upper-bound model arithmetic (cone counts, uniformity, H1 scaling) is internally consistent.",
        "pass",
        "independently reproduced",
        "These are upper bounds and arithmetic; none supplies hardness or verifies the glider compiler. A per-horizon advice/layered machine can encode sequences no single 1-state machine can.",
        f"Layered horizon-2 trace [0,1] is impossible for a 1-state time-invariant machine (possible traces [0,0]/[1,1]); cone formula E<=T^2; g=10,b=20 max N*T={hm['model_arithmetic_rows'][-1]['direct_sim_ops']}.",
        f"Cone checks {hm['cone_formula']['checks']}/0 mismatches; uniformity toy matches={hm['uniformity_toy']['one_state_matches_layered']}; H1 scaling all polynomial.",
        "R7H-01; Round-7 hardness notes",
    )

    # ------------------------------------------------------------------ Track C
    ca = C["clock_accounting"]
    add(
        "X1-C1",
        "C",
        "Finite-horizon delay-chain state/bit costs and horizon loopholes are exactly as claimed.",
        "pass",
        "independently reproduced",
        "Horizon-bounded minima are not intrinsic region costs; initial modes and post-horizon behavior must be fixed and charged.",
        "Fixed 3-state chain: horizon T=1..4 min states [1,1,3,3], bits [0,0,2,2]; a one-state replacement valid at T=2 fails at T=3; initial-mode witness jumps from 1 state at horizon 1 to a 3-state clique at horizon 2.",
        f"Exact residual clique-cover profiles; initial-mode profiles {[p['min_states'] for p in ca['initial_mode_profiles']]}; cost rows T=1..8.",
        "Round-7 Theorem A/B; L9R7-C10",
    )
    bc = ca["bit_ceiling"]
    add(
        "X1-C2",
        "C",
        "The explicit clock cost is exactly T+1 states / ceil(log2(T+1)) bits and separate vs joint encodings agree.",
        "model-dependent",
        "refuted",
        "Acyclic prefix language with quiescent endpoint needs T+1 states, but cyclic or holding-last sources realize the required traces up to T with T states; bit discrepancy occurs at T=1,2,4,8. Separate clock/region bits can cost one extra bit over joint ceil(log2(qT)).",
        f"Bit ceiling first discrepancy q={bc['first_discrepancy']['q']},T={bc['first_discrepancy']['T']}: joint {bc['first_discrepancy']['joint_bits']} vs separate {bc['first_discrepancy']['separate_bits']} bits; {bc['discrepancy_pairs_count']} discrepancy pairs, max overhead {bc['max_overhead']}.",
        f"Clock source rows T=1..8 all trace languages exact up to T; acyclic endpoint quiescent; product split minimum product T for all T<=8.",
        "L1R7-C7; L9R7-C4; product split audit",
    )
    fb = C["feedback_ambiguity"]
    add(
        "X1-C3",
        "C",
        "Visible-output trace equivalence of regions is a congruence under feedback contexts.",
        "refute",
        "refuted",
        "If feedback taps an output hidden from the external observer, or supplies an input outside the open-loop allowed input set, two regions identical on visible open-loop behavior can yield different closed-loop visible behavior.",
        "1-state hidden-output pair M1/M2 (visible output always 0; hidden y=x vs 0) gives closed-loop z=[1,1,1,1] vs [0,0,0,0]; 1-state input-restriction pair gives [0,0,0,0] vs [0,1,1,1].",
        "Feedback witnesses in results; all words length<=3 open-loop visible traces identical.",
        "Target C definition gap; Round-4 C4P-013 scope",
    )
    add(
        "X1-C4",
        "C",
        "Any total replacement compatible with an open-loop partial-observation (free-DC) spec is sound under feedback.",
        "refute",
        "refuted",
        "Compatibility with a free-DC spec is a refinement relation, not equality of observed traces: on a DC entry a replacement may emit a visible label where the original emitted none, and a feedback context can react to that label and change future inputs.",
        "1-state R (a->raw2 unobserved, b->raw0) vs compatible R' (a->raw1 observed, b->raw0): closed-loop observed traces [None,0,0,0] vs [1,1,1,1]. S3b cover replacement likewise gives DC,DC,DC,DC vs 0,1,0,1 from initial state 0.",
        "R' passes open-loop spec compatibility for all words length<=3; contrast causal exact-equivalence congruence below.",
        "Round-4 free-DC semantics; S3 2-input extension",
    )
    add(
        "X1-C5",
        "C",
        "Instantaneous/deterministic feedback is always well-defined and unique.",
        "refute",
        "refuted",
        "Feedback equations can have zero or multiple solutions; a handshake has two Boolean fixed points (0,0) and (1,1), and an asynchronous product can deadlock with no enabled shared event.",
        f"1-state Boolean pairs: histogram 0 solutions: {fb['one_state_boolean_feedback']['histogram']['0']}, 1 solution: {fb['one_state_boolean_feedback']['histogram']['1']}, 2 solutions: {fb['one_state_boolean_feedback']['histogram']['2']} (id/not has none); 2-state pairs: {fb['two_state_boolean_feedback']['well_defined_all_state_pairs']}/{fb['two_state_boolean_feedback']['pair_count']} well-defined at all state pairs, reachable-from-initial {fb['two_state_boolean_feedback']['well_defined_from_initial_reachable']}.",
        "Handshake fixed points [[0,0],[1,1]], async enabled from silence [] (deadlock); reachable zero/ambiguous counts 12672/12640 of 65536.",
        "Round-7 feedback audit L9R7-C8; 2-state extension",
    )
    rc = C["replacement_classes"]
    add(
        "X1-C6",
        "C",
        "The open-loop S3 hierarchy C_arb < C_part <= C_quotR extends unchanged to feedback and yields a unique scalar cost.",
        "refute",
        "refuted",
        "S3's 2-state closed cover beats 3-state partition/full quotient open-loop, but open-loop scope is one-state contexts; under feedback a DC-cover replacement can differ observably (X1-C4). Cost is a vector: the same observed behavior has 0 vs 2 entries under partial vs total quiescence, and clock/free/stationary representations trade states, bits and entries.",
        f"S3: C_arb={rc['s3']['min_closed_cover_size']}, C_part={rc['s3']['min_partition_quotient_size']}, C_quotR={rc['s3']['min_full_interface_quotient_size']}; unique cover {rc['s3']['min_closed_covers'][0]}; S3b open-loop cover fails to preserve observed feedback traces.",
        f"S3 replacement valid {rc['s3']['replacement']['valid']} over {rc['s3']['replacement']['checks']} checks; quiescence 0 vs 2 entries with equal observed traces; chain cost vectors T=1..8.",
        "C4P-005/C4P-013; X1 DC feedback witness",
    )
    po = C["partial_observation_quotients"]
    add(
        "X1-C7",
        "C",
        "Under exact observed-trace equivalence over all feedback-visible ports and causal unit-delay feedback, the Myhill-Nerode quotient is sound.",
        "pass",
        "independently reproduced",
        "Bounded 1/2-state enumeration only; assumes exact observed equality (not free-DC refinement) and unit-delay causal contexts; not a general theorem and not the DC semantics of Round-4 partial contexts.",
        f"Identity observation: 148 classes; 112 two-state machines reduce to 1-state behavior; constant observation: 1 class, all 256 two-state machines reduce to 1 state.",
        f"260 machines, observed-trace classes and {po['causal_feedback_congruence']['runs']} closed-loop runs across 260/18 contexts with {po['causal_feedback_congruence']['mismatch_count']} mismatches.",
        "partial-observation quotient enumeration",
    )
    add(
        "X1-C8",
        "C",
        "Clock/scheduler phase information can be hidden for free in the environment or omitted from region cost.",
        "refute",
        "refuted",
        "If the environment is uncharged, its phase information is excluded only by declaration; in a closed deterministic product, T distinct phase residuals require r*e>=T states and at least ceil(log2 T) total bits.",
        "For T<=8, splits with r*e<T are impossible; minimum product states is exactly T and one-sided (1,T) or (T,1) attains minimum separate bits ceil(log2 T).",
        f"Product split rows T=1..8; e.g., T=8 has {ca['product_split_rows'][-1]['splits_product_below_T']}/{ca['product_split_rows'][-1]['splits_total']} splits below product 8, min product {ca['product_split_rows'][-1]['min_product_ge_T']}.",
        "L9R7-C5; clock accounting",
    )
    add(
        "X1-C9",
        "C",
        "An unqualified universal partial-observation/feedback substitutivity theorem exists in the current repo.",
        "refute",
        "refuted",
        "C1 exists but is a fixed-context profile/stacked realization theory; C4 refutes the naive universal substitutes: observed-language equality is not a congruence, static observation cannot emulate time-indexed DC, union-language validity and state observed-language quotients fail, and phase q is observation-relative.",
        "C4-02/03 RP1/RP2 global-horizon counterexample; C4-04 observed-language quotient; C4-06 time-indexed DC; C4-09 joint vs marginal; C4-13 phase q 2->1.",
        "followup C1/C4 audit: W2/W3 and C4 witnesses independently reproduced; 6 scope tensions recorded; no fatal contradiction under C1's declared Mealy/profile domain.",
        "experiments/round8_partial_feedback/claims.tsv; experiments/round8_partial_adv/claims.tsv",
    )

    # ------------------------------------------------------------------ cross
    add(
        "X1-X1",
        "cross",
        "Novelty of the clock-free interface model and compressed-CA claims is proved against prior literature.",
        "unverified",
        "conjectural",
        "Source audit is search-based (medium confidence for absence); standard components are Myhill-Nerode/Mealy minimization, Q->T×Q time augmentation, Martin-Odlyzko-Wolfram Frobenius on periodic rings, Neary-Woods unary Rule-110 P-completeness, Markey-Schnoebelen/Lohrey/Chen-Verbin-Yu compressed-word bounds. Only exact accounting/witnesses can claim novelty, not the core identities.",
        "No independent bibliographic verification in this lane; source_check batches returned unclear confidence 0.30 per source audit.",
        "sources/round7_findings.md A5/A6/B1/B2/B5/B9; A9/B10 formalization scope.",
        "sources/round7_findings.md",
    )
    fr = B["finite_ring_extrapolation"]
    add(
        "X1-X2",
        "cross",
        "Bounded finite-ring/local structural labels extrapolate to infinite-line or all-ring claims.",
        "refute",
        "refuted",
        "Small rings wrap the light cone and change structural labels; local 5-cell T=2 constants are exactly six rules, but ring N=4 adds {90,128,165,254}, N=5 adds {128,254}, N=3 has 64 rules; Rule-110 ring vs line already differ at N=1,T=1.",
        f"N=4 extras {fr['ring_T2_rows'][2]['extras_over_local_six']}, N=5 extras {fr['ring_T2_rows'][3]['extras_over_local_six']}, N=3 count {fr['ring_T2_rows'][1]['rules_count']}; N>=6 matches six; Rule-110 N=1,T=1 ring 0 vs line 1.",
        f"Local T=2 six rules {fr['local_cone_T2_constant_rules']}; finite-ring rows N=2..8; boundary wrap counts.",
        "Round-7 adversarial spatial-constancy correction; X1 recomputation",
    )
    add(
        "X1-X3",
        "cross",
        "The integrated claim ledger, synthesis report and source audit agree on the three frontier targets after merging A3/B3/C1/C4.",
        "refute",
        "refuted",
        "Additional merged conflicts: A5-C13 says arbitrary-SLP poly prediction and matching unrestricted lower bound remain unestablished while A3 AB-12 proves conditional oplusP-completeness for Rules 60/90/102; B3-06 claims fixed BlockCA hardness while its explicit checks use varying q/block widths (14,30,30,64,66 / 4,5,5,6,7) and no fixed F_U; synthesis still asserts Rule-110 explicit-row binary-T PSPACE-completeness while R7H-07/B4 leave it open; C1/C4 require scope qualifiers.",
        "A5-C13 vs A3 AB-12; B3-06/B3-07/H-UTM bundle; report_round7/GOAL_SPEC/COUNTEREXAMPLES vs R7H-07/B4; C1-003/C1-009 vs C4-02/C4-13.",
        "followup audit contradictions list; A3/B3/C1/C4 claims.tsv; R7H-07/R7H-09/L9R7-C4.",
        "merged main artifacts documentation conflict audit",
    )
    add(
        "X1-X4",
        "cross",
        "The three targets can be compared without fixing model clauses.",
        "refute",
        "refuted",
        "Each target is indexed by encoding/model choices that change truth values: boundary (ring/open/infinite), T encoding (unary/binary), SLP size convention, fixed-rule vs rule-input, point vs field output, field, observation/feedback visibility, feedback well-definedness, DC vs abort, cost unit/vector, horizon and initial modes, and uniformity.",
        "Same functions change class/exact value under declared changes (M1-M6 table; 0/2 feedback solutions; T+1 vs T clock; ring/open N=1 witness).",
        "All Track-A/B/C scope rows; GOAL_SPEC clause lists g1/g2.",
        "GOAL_SPEC.md; ROUND8_BRIEF.md Required standards",
    )

    # ------------------------------------------------------------------ follow-up (merged sibling artifacts)
    a3 = F["a3_bounds_audit"]
    a3_named = a3["named_cnf_end_to_end"]
    a3_gap = a3["canonical_dyadic_gap_witness"]
    add(
        "X1-A10",
        "A",
        "A3's CNF->SubsetSum->subset-sum-SLP->Rule 60/90/102 reduction chain, rule identities, SLP size and boundary cone claims survive independent reimplementation.",
        "pass",
        "independently reproduced",
        "Bounded checks support the written proof; oplus3SAT-parsimonious SubsetSum and P!=oplusP remain external standard facts; node counts are polynomial, not canonical dyadic.",
        f"Our independent 4-var/3-clause CNF gives N=2^37, g={a3_named['slp_nodes']}, support {a3_named['predictions']['60']['support']}, T bits {a3_named['T_binary_bits']}, trailing ones {a3_named['T_trailing_ones']}; parity-1 CNF also outputs 1 for all three rules; weights [1,2,4,8]: g={a3_gap['general_slp_nodes']}, {a3_gap['distinct_B_blocks']} distinct B blocks, {a3_gap['aligned_blocks_total_distinct']} aligned blocks total.",
        f"Rule identities {a3['rule_identity']['checks']} checks/0 mismatches; CNF gadget {a3['cnf_gadget']['checks']} cases/0 mismatches; all SLP queries and three-boundary small checks 0 mismatches; guess-verify {a3['guess_verify_upper_bound']['checks']}/0; affine complements {a3['affine_complements']['checks']}/0.",
        "experiments/round8_additive_bounds/notes.md Sections 3-6; followup_audit.audit_a3_reduction",
    )
    add(
        "X1-A11",
        "A",
        "Leading target-A certificate (A1+A3): for each fixed R in {60,90,102}, arbitrary-SLP binary-T single-cell prediction is oplusP-complete on dyadic rings, the zero-padded line and open absorbing blocks (interior cone), conditional on P!=oplusP.",
        "conditional",
        "proved",
        "Conditional on P!=oplusP (no unconditional lower bound); only Rules 60/90/102 and affine complements 195/165/153; Rule 150/105 open; requires arbitrary non-dyadic SLP (canonical dyadic remains poly); upper bound in oplusP guesses one tap per set bit of T, parity of accepting guesses.",
        "A1 independent NOT chain: g=68, N=252294, T bits=19, parity1 matches; AND/XOR g=195/197, N=34213372632/34213372757 match; A3 named CNF N=2^37 g=177 support=16384 trailing-ones0 matches both parity0/1; [1,2,4,8] g=14 vs 16 B-blocks/50 aligned blocks.",
        "Followup A1 audit (submask686/0, residue2212/0, mask168/0, gadget0 mismatches, circuit/subset0, e2e0, shift-span14/0) + A3 audit (rule1290/0, gadget7/0, SLP/boundary0, guess3/0, affine1176/0); both proofs agree on shared Rule-102 line claim, conditional conclusions.",
        "experiments/round8_additive_theory/claims.tsv A1-C3; experiments/round8_additive_bounds/claims.tsv AB-12; followup_audit",
    )
    add(
        "X1-A12",
        "A",
        "A5-C13 ('arbitrary-SLP poly prediction and matching unrestricted lower bound remain unestablished') and A3 AB-12 are mutually consistent as written.",
        "refute",
        "refuted",
        "A5-C13 is stale/ambiguous after A3: A3 gives a matching conditional reduction (oplusP-hardness) for Rules 60/90/102; only an unconditional lower bound or Rule 150/105 remains unestablished. Reword A5-C13 to specify 'unconditional' and 'Rule 150/105'.",
        "CONTRADICTION: experiments/round8_additive_adv/claims.tsv A5-C13 vs experiments/round8_additive_bounds/claims.tsv AB-12/AB-15.",
        "Both merged files read; A5 C13 also says 'no new algorithm or impossibility claim' while A3 proves conditional impossibility for 60/90/102.",
        "main merged A5 and A3 claims.tsv",
    )
    b3 = F["b3_blockca_audit"]
    add(
        "X1-B11",
        "B",
        "B3 Theorem 1 q-ary->BlockCA(b) encoding, Theorem 2 symbolwise one-step no-go, q-ary/ECA rule-count separation and Rule-30 finite facts are correct.",
        "pass",
        "independently reproduced",
        "These are exact finite/model statements; no-go applies only to zero-overhead symbolwise one-step binary radius-one simulation, not auxiliary-cell/time-dilation gadgets.",
        f"Exhaustive q=3,4 L=2: {b3['no_go']['pairs']} (phi,g) pairs, all fail left/right collision; Rule 30 ring image counts {[r['image_count'] for r in b3['rule30']['image_counts']]} for N=1..6.",
        f"Block encoding {b3['block_encoding']['checks']} checks/0 mismatches; no-go {b3['no_go']['mismatch_count']} mismatches; table sizes {b3['table_sizes']['checks']}/0; q3 rules 3^27, BlockCA(2)=2^128, BlockCA(3)=2^1536.",
        "experiments/round8_nonlinear_hardness/notes.md Theorems 1-3,7; followup_audit.audit_b3_blockca",
    )
    add(
        "X1-B12",
        "B",
        "B3-06 fixed binary BlockCA(b>=2) with fixed block rule F_U is P/PSPACE/EXPTIME-complete under H-UTM (no rule-in-input, no Rule-110 lift).",
        "conditional",
        "proved under H-UTM",
        "Conditional on the H-UTM bundle: fixed universal TM existence + fixed-rule TM->CA compiler correctness for arbitrary UTM + polynomial space-bounded cyclic/boundary-marker encoding + uniform answer/absorbing halt. No concrete UTM table, fixed block rule F_U, or nonlinearity proof for F_U is materialized; explicit checks use varying q/block widths, not fixed F_U. Not Rule-110 and not single-cell binary radius-one.",
        f"B3 explicit circuits use q={b3['claim_gap_audit']['explicit_circuit_q_values']}, block widths {b3['claim_gap_audit']['explicit_block_widths']}; fixed_rules_are_fixed={b3['claim_gap_audit']['explicit_rules_are_fixed']}; concrete_fixed_utm_rule_materialized={b3['claim_gap_audit']['concrete_fixed_utm_rule_materialized']}.",
        "Block encoding/no-go pass independently; theorem itself rests on H-UTM as cited in B3-06/B3-11 and Round7B Lemmas 3/Theorem4-5; B3-09 Rule30 open.",
        "experiments/round8_nonlinear_hardness/claims.tsv B3-06/B3-07/B3-11",
    )
    add(
        "X1-B13",
        "B",
        "B3 resolves target B by proving a concrete fixed nonlinear CA hardness theorem unconditionally (or resolves Rule 110).",
        "refute",
        "refuted",
        "No concrete fixed block rule F_U or nonlinearity proof is supplied; explicit reductions use instance-dependent q (not fixed rule); H-UTM is cited as an unremoved hypothesis; Rule 110 / fixed single-cell binary radius-one binary-T hardness remains open (X4-C11, R7H-09).",
        "B3-06 status 'proved under H-UTM' vs B3-11 open item 'concrete UTM/universal rule to remove H-UTM'; explicit q list [14,30,30,64,66].",
        "followup B11/B12; B3 notes Section 8-9; X4-C11 H1 unverified; main M3 Rule110 PSPACE claim remains a documentation conflict.",
        "main merged B3 claims/notes; X4-C11",
    )
    c1c4 = F["c1_c4_audit"]
    add(
        "X1-C10",
        "C",
        "C1 W2 raw-reading feedback breaks partial-observation congruence; observation-respecting feedback restores it.",
        "pass",
        "independently reproduced",
        "Uses exact input-output behavior-tree equality; observed-language set equality (C4-02/03) is weaker and not a congruence.",
        f"Word (0,0): R1 raw/open/obs-respecting all HIDDEN,HIDDEN; R2 raw-feedback HIDDEN,0 vs obs-respecting HIDDEN,HIDDEN; matches_expected={c1c4['w2_raw_feedback']['matches_expected']}.",
        "Independent W2 trace table reproduced; C4 observed-language counterexample separately reproduced (RP1/RP2 equal h2, products differ on PV/VP).",
        "experiments/round8_partial_feedback/claims.tsv R8-C1-003; round8_partial_adv C4-02/03",
    )
    add(
        "X1-C11",
        "C",
        "C1 W3 shows a genuine all-states-reachable partial-observation/feedback strict quotient gap C_arb=2 < C_quot=3.",
        "pass",
        "independently reproduced",
        "Gap is between arbitrary intrinsic realization and raw-interface source quotient; C4-04's refuted quotient is observed-language quotient, not a raw Mealy homomorphism.",
        f"All {c1c4['w3_quotient_gap']['one_state_tried']} one-state candidates fail open-loop profile ({c1c4['w3_quotient_gap']['one_state_hits']} hits); explicit M2 matches; raw quotient classes={c1c4['w3_quotient_gap']['full_raw_quotient_classes']} -> 2 states/1 bit vs 3 states/2 bits.",
        "W3 independent enumeration; C1-006/C1-007; C4-04 observed-language quotient failure consistent.",
        "experiments/round8_partial_feedback/claims.tsv R8-C1-006; round8_partial_adv C4-04",
    )
    add(
        "X1-C12",
        "C",
        "C4 counterexamples (observed-language noncongruence, observation-relative phase q, horizon cycle reuse) are exact.",
        "pass",
        "independently reproduced",
        "These refute unqualified substitute claims, not C1's declared Mealy/profile theorems.",
        f"RP1/RP2 Obs_h2 both {c1c4['c4_observed_language_counterexample']['rp1_obs_h2']}; products differ (PV/VP only in RP2); phase residuals full {c1c4['c4_phase_observation_dependence']['full_observation_layered_residual_counts']} vs constant {c1c4['c4_phase_observation_dependence']['constant_observation_layered_residual_counts']}; chain h2 loop matches but h3 fails.",
        "Independent event-process language enumeration and residual counts; C4-02/03/07/13 reproduced.",
        "experiments/round8_partial_adv/claims.tsv C4-02/C4-03/C4-07/C4-13",
    )
    add(
        "X1-C13",
        "C",
        "C1 and C4 are mutually contradictory on their declared domains.",
        "refute",
        "refuted",
        "No formal contradiction after scope: C1-003 needs behavior-tree/input-output equality (not observed-language set equality); C1-004 is fixed-context profile invariance (not universal substitutivity); C1-009/C1-012 q is full-observation-chain-specific; C1-002 uses deterministic state-solution semantics; C1-006 uses raw quotient; C1-005 'output-word marginal' is full trace law vs C4 per-step marginals.",
        f"{len(c1c4['c1_c4_contradictions'])} scope tensions documented with explicit C1/C4 quotes and statuses.",
        "Independent W2/W3/C4 witnesses reproduce both; all tensions resolvable by explicit clauses; no numeric conflict in overlapping fb_raw_coarse 132 groups/45,570 pairs.",
        "main C1 and C4 claims/notes comparison",
    )
    add(
        "X1-C14",
        "C",
        "The explicit phase-clock lower bound q=max_t q_t is observation-independent.",
        "refute",
        "refuted",
        "C4-13 refutes it: full-observation layered residuals [1,2,1] (q=2) become [1,1,1] (q_obs=1) under constant observation; C1-009's chain witness is full-observation specific.",
        f"Independent layered residual counts full={c1c4['c4_phase_observation_dependence']['full_observation_layered_residual_counts']} vs constant={c1c4['c4_phase_observation_dependence']['constant_observation_layered_residual_counts']}.",
        "C1-009 table for T=1..4 reproduced; qualification needed in any general/merged statement of Round-7 Theorem B recovery.",
        "experiments/round8_partial_adv/claims.tsv C4-13; round8_partial_feedback R8-C1-009/012",
    )
    add(
        "X1-C15",
        "C",
        "C1's scoped exact partial-observation/feedback realization theorem survives C4 (context-relative collapse, observation-respecting congruence boundary, raw quotient gap, cost vector/clock accounting).",
        "model-dependent",
        "proved (scoped)",
        "C1-004 is near-tautological feasible-set invariance relative to a declared context profile, not universal substitutivity; requires exact declared profile, per-initial map, static observation (not time-indexed DC), solution-set feedback semantics, cost vector, and observation-relative q. C4 refutes naive substitutes.",
        "Six scope tensions X1-C13; C4-02/03/04/06/09/11/13; C1 W2/W3 positive witnesses and C1-009 table.",
        "Independent W2/W3/clock reproductions; C1 theorem/proof text; C4 independent counterexamples; no universal claim.",
        "experiments/round8_partial_feedback/claims.tsv R8-C1-001..012; round8_partial_adv C4-15",
    )
    a1 = F["a1_theory_audit"]
    a1_e2e = {r["name"]: r for r in a1["end_to_end_reduction"]["rows"]}
    add(
        "X1-A13",
        "A",
        "A1's independent circuit->0/1 linear system->subset sum->superincreasing SLP->Rule102 residue-query reduction is valid (line boundary) and agrees with A3's shared conclusion.",
        "pass",
        "independently reproduced",
        "A1's primary boundary is the zero-padded line only; it leaves ring/open and Rule90/150 explicit reductions open in-lane (A3 supplies ring/open/Rule90); no contradiction. Some Lemma 3.2 gadget parameters are canonical dyadic (see X1-A16), but hard circuit instances are non-canonical.",
        f"NOT chain subset target {a1_e2e['NOT']['subset_target']}, L={a1_e2e['NOT']['L']}, N={a1_e2e['NOT']['N']}, g={a1_e2e['NOT']['g']}, T bits={a1_e2e['NOT']['T_binary_bits']}, parity={a1_e2e['NOT']['query_parity']}; AND g={a1_e2e['AND']['g']} N={a1_e2e['AND']['N']}; XOR parity=0 matches.",
        f"Rule102 submask {a1['rule102_submask_formula']['checks']}/0; residue selection {a1['residue_selection_lemma']['checks']}/0; mask DFA/SLP {a1['mask_representations']['checks']}/0 (max nodes {a1['mask_representations']['max_mask_slp_nodes_H_le_3']}); subset-sum gadget 0 mismatches; circuit system/subset counts NOT/AND/XOR match; e2e {a1['end_to_end_reduction']['mismatch_count']} mismatches; shift-span rank {a1['shift_span_rank']['checks']}/0.",
        "experiments/round8_additive_theory/notes.md Sections 2-4; followup_audit.audit_a1_theory",
    )
    add(
        "X1-A14",
        "A",
        "A1 and A3 contradict each other on the shared fixed Rule-102 arbitrary-SLP binary-T claim.",
        "refute",
        "refuted",
        "No contradiction: both prove conditional oplusP-hardness/complete on the zero-padded line with P!=oplusP; they use different valid source gadgets (A1 circuit/selector-linear-system/base-B vs A3 CNF/base-10), both produce non-canonical SLPs, both exclude canonical dyadic. Scope differs: A1 line/Rule102+Rule60 mirror/affine 153; A3 adds Rule90, ring/open interior, affine 165/153, and explicit Rule60/90/102 audits.",
        "A1-C9 lists ring/open/Rule90/150 as open in-lane; A3 supplies ring/open/Rule90 for 60/90/102; Rule150 remains open in both. Shared fixed Rule102 line conclusion identical.",
        f"comparison_with_a3 contradictions={a1['comparison_with_a3']['contradictions']}; agreement_on_shared_claim={a1['comparison_with_a3']['agreement_on_shared_claim']}; both hard SLP families non-canonical.",
        "followup A1/A3 comparison",
    )
    add(
        "X1-A15",
        "A",
        "A1+A3 inadvertently yield a polynomial algorithm for arbitrary-SLP additive prediction or arbitrary two-SLP inner product.",
        "refute",
        "refuted",
        "A1's O(16H)-node mask SLP represents only the query mask, not the arbitrary input SLP; computing the inner product of arbitrary input SLP with a constant-width mask SLP is exactly the hard query (A1 notes explicitly it does not solve arbitrary two-SLP inner product). A3's Model-S interval/residue shortcuts fail on hard T (trailing-ones 0, support 2^m); hard input SLPs are non-canonical dyadic; both reductions are conditional hardness only.",
        f"A1 NOT hard SLP canonical_dyadic={a1_e2e['NOT']['canonical_dyadic']}, g={a1_e2e['NOT']['g']}, N={a1_e2e['NOT']['N']} (log N {a1_e2e['NOT']['log2_N_upper']}); mask SLP max nodes {a1['mask_representations']['max_mask_slp_nodes_H_le_3']} at H<=3; A3 hard T popcount=m trailing0 and named CNF support16384.",
        f"no_poly_algorithm_check={a1['no_poly_algorithm_check']}; both lanes state conditional only; no algorithm supplied by mask SLP or interval summaries.",
        "followup_audit.audit_a1_theory no_poly_algorithm_check; A1 notes Section 7; A3 AB-07/AB-18",
    )
    add(
        "X1-A16",
        "A",
        "A1's Lemma 3.2 superincreasing gadget is non-canonical dyadic for every weight/k choice, as stated in the notes bullet.",
        "refute",
        "refuted",
        "Writing correction only: weights [1,2], k=2 yields shifts [1,2], pads [0,0], length 4, g=3, a canonical dyadic SLP. Hard circuit instances (NOT/AND/XOR e2e) and A3/A1 all-residues families are non-canonical; conditional hardness is unaffected because the reduction must avoid canonical inputs, and our e2e checks confirm non-canonical hard SLP outputs.",
        f"Counterexample gadget weights [1,2], k=2: L=4, length=4, nodes=3, canonical_dyadic=true; hard e2e NOT/AND/XOR canonical_dyadic=false.",
        f"a1 subset_sum_gadget rows include one canonical case; hard_instances_noncanonical={a1['hard_instances_noncanonical']}; A1 A1-C4/C9 still exclude canonical dyadic from lower bound.",
        "followup_audit.audit_a1_theory; A1 notes Lemma 3.2 bullet",
    )
    add(
        "X1-X5",
        "cross",
        "Which frontier target is actually resolved by merged evidence?",
        "conditional",
        "conditional",
        "Only target A has a complete self-contained conditional resolution (A1+A3 leading certificate: fixed Rules 60/90/102, arbitrary non-dyadic SLP, binary T, P!=oplusP; affine complements inherit; Rule 150/105 open). Target B is not resolved as a concrete fixed/Rule-110 theorem (B3 conditional H-UTM/abstract block rule, explicit checks variable q); target C is resolved only as C1's scoped profile-relative theorem with C4 boundary corrections, not universal substitutivity.",
        "A: X1-A10/A11/A13 (A1 NOT N=252294 g=68; A3 named N=2^37 g=177 support16384; both parity checks match); B: X1-B11/B12/B13 (varying q [14,30,30,64,66]); C: X1-C10..C15 (W2/W3/C4 witnesses, 6 tensions).",
        "Independent A1 and A3 reduction audits pass; no poly algorithm implied; B3 only block-encoding/no-go unconditional; C1/C4 compatibility audit.",
        "followup_audit; merged A3/B3/C1/C4 artifacts",
    )

    assert all(row["verdict"] in VERDICTS for row in rows)
    return rows
