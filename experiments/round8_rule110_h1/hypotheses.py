"""Formal models, hypotheses, theorems and obstruction records for lane B1.

The records in this module are the machine-readable counterpart of
``notes.md``.  Status labels use only the project conventions:

* ``proved`` — a local proof is given in notes.md (possibly an implication
  theorem whose premise is an explicitly named hypothesis);
* ``independently reproduced`` — checked against an independent implementation
  or source (not used as the main status here);
* ``numerically supported`` — not used; all checks are exact;
* ``conjectural`` — unverified premise about Rule 110;
* ``refuted`` — a precisely stated naive variant is false/insufficient.
"""

from __future__ import annotations

from typing import Any, Dict, List


MODEL_IDS = ["M1", "M2", "M3", "M4", "M5", "M6"]

MODEL_DEFINITIONS: Dict[str, Dict[str, Any]] = {
    "M1": {
        "name": "explicit row, unary T",
        "row": "explicit N-bit word",
        "time_T": "unary",
        "length_N": "explicit in input",
        "rule": "fixed binary radius-one r (or q-ary table)",
        "input_size": "N + T + log i",
        "upper_bound": "P (direct simulation / cone)",
        "fixed_binary_110_hardness": "P-complete (cited Neary-Woods Thm 1 for explicit row unary T)",
        "qary_fixed_universal_hardness": "P-complete (local CVP->TM->CA reduction)",
    },
    "M2": {
        "name": "SLP row, unary T",
        "row": "binary-concatenation SLP with g reachable nodes",
        "time_T": "unary",
        "length_N": "binary (inferred from SLP length header)",
        "rule": "fixed binary radius-one r (or q-ary table)",
        "input_size": "g + log N + T + log i",
        "upper_bound": "P (cone evaluation + SLP point queries)",
        "fixed_binary_110_hardness": "P-complete (Neary-Woods + local explicit->SLP wrapper)",
        "qary_fixed_universal_hardness": "P-complete (wrapper)",
    },
    "M3": {
        "name": "explicit row, binary T",
        "row": "explicit polynomial-length N-bit word",
        "time_T": "binary",
        "length_N": "binary or explicit; N polynomial in input size",
        "rule": "fixed binary radius-one r (or q-ary rule)",
        "input_size": "N + log i + log T",
        "upper_bound": "PSPACE (N ring symbols + log T counter)",
        "fixed_binary_110_hardness": "P-hard; PSPACE-complete if H1_smallring(110) holds (sufficient)",
        "qary_fixed_universal_hardness": "PSPACE-complete (Round-7B Thm 4 / TM->CA compiler)",
    },
    "M4": {
        "name": "SLP row, binary T",
        "row": "binary-concatenation SLP with g reachable nodes",
        "time_T": "binary",
        "length_N": "binary; N <= 2^(g-1)",
        "rule": "fixed binary radius-one r (or q-ary rule)",
        "input_size": "g + log N + log i + log T",
        "upper_bound": "EXPTIME (causal cone width <= min(N, 2T+1) <= 2^O(m))",
        "fixed_binary_110_hardness": "P-hard; EXPTIME-complete if H1_block(110) holds (sufficient)",
        "qary_fixed_universal_hardness": "EXPTIME-complete (Round-7B Thm 5, seed+padding SLP)",
    },
    "M5": {
        "name": "pure fixed-period row, binary T",
        "row": "u^(N/p) with fixed constant period p and explicit block u",
        "time_T": "binary",
        "length_N": "binary",
        "rule": "fixed binary radius-one r",
        "input_size": "p + log N + log i + log T",
        "upper_bound": "P for fixed p (2^p-state functional graph on the p-ring)",
        "fixed_binary_110_hardness": "in P; not EXPTIME-hard unless P=EXPTIME",
        "qary_fixed_universal_hardness": "in P for fixed p",
    },
    "M6": {
        "name": "rule as input",
        "row": "as in M1-M5",
        "time_T": "as in M1-M5",
        "length_N": "as in M1-M5",
        "rule": "8-bit binary rule number (256 tables), or q-ary table in input",
        "input_size": "as M1-M5 + rule encoding",
        "upper_bound": "same as maximum over fixed rules for binary 8-bit rule",
        "fixed_binary_110_hardness": "Rule 110 hardness transfers to 8-bit binary rule-in-input; no growing rule table",
        "qary_fixed_universal_hardness": "q-ary table size q^3 grows with circuit size; PSPACE/EXPTIME hardness unconditional",
    },
}

MODEL_AXES: List[str] = [
    "fixed rule vs rule-in-input (8-bit binary number vs growing q^3 q-ary table vs fixed universal q-ary rule)",
    "unary vs binary horizon T",
    "explicit row vs SLP row vs pure periodic row",
    "ring vs zero-padded infinite line vs finite window",
    "N encoded in binary vs unary (SLP row models require binary N)",
    "uniform poly(|M|+|x|+log t) vs poly(t) vs nonuniform description",
    "fixed ring width polynomial vs exponential window width 2T+1",
]

# ---------------------------------------------------------------------------
# Upper bounds (proved for every fixed rule; repeated with exact convention)
# ---------------------------------------------------------------------------

UPPER_BOUNDS: List[Dict[str, str]] = [
    {
        "id": "U1",
        "statement": "M1 and M2 are in P for every fixed binary radius-one rule r: the causal cone has at most (2T+1) initial cells and T^2 local rule evaluations, and T is unary, so T <= input size.",
        "status": "proved",
        "evidence": "notes.md Lemma U1; exact cone counts checked for small N,T; Round-7 production.",
    },
    {
        "id": "U2",
        "statement": "M3 is in PSPACE for every fixed rule r: store the N ring bits and a ceil_log2(T+1)-bit counter; space O(N + log T).",
        "status": "proved",
        "evidence": "notes.md Lemma U2; direct simulation loop.",
    },
    {
        "id": "U3",
        "statement": "M4 is in EXPTIME for every fixed rule r: with input size m, g <= m and T < 2^m, the cone width is <= min(2^(g-1), 2T+1) < 2^(m+1); space and time are 2^O(m).",
        "status": "proved",
        "evidence": "notes.md Lemma U3; standard causal-cone evaluation.",
    },
    {
        "id": "U4",
        "statement": "M5 is in P for every fixed constant period p: translation invariance collapses the N-ring to the p-ring and the orbit of the 2^p-state map answers arbitrary binary T by cycle detection.",
        "status": "proved",
        "evidence": "notes.md Lemma P1; periodic collapse checked exactly for small blocks and Rule 110 ether cycle (0,7).",
    },
]

# ---------------------------------------------------------------------------
# Core lemmas (proved)
# ---------------------------------------------------------------------------

CORE_LEMMAS: List[Dict[str, str]] = [
    {
        "id": "L1-window",
        "statement": "Window normal form: for every rule r, row w of length N, index i and horizon T with N >= 2T+1, the radius-T cone of (i,T) on the N-ring is isomorphic to the cone on the 2T+1-ring formed by the cyclic window [i-T, i+T]. In particular at i=T the ring prediction equals the infinite-line prediction on the window exactly, with no exterior condition. If additionally T <= i <= N-1-T, ring prediction equals zero-padded open-line prediction.",
        "status": "proved",
        "evidence": "notes.md Lemma 1; exhaustive small-instance checks for all 256 rules and random-access window constructions.",
    },
    {
        "id": "L2-periodic-block-slp",
        "statement": "An O(1)-segment periodic-block row B_1^{k_1} ... B_q^{k_q} S C_1^{m_1} ... C_s^{m_s} with explicit words of total length L and binary counts has an SLP with O(L + sum log k_j) nodes, depth O(max block length + sum log k_j), declared description O(g log g) bits, and O(depth) point queries.",
        "status": "proved",
        "evidence": "notes.md Lemma 2; exact SLP construction and query checks up to counts 2^40 in checks.periodic_block_slp.",
    },
    {
        "id": "L3-periodic-collapse",
        "statement": "A purely periodic row u^{N/p} evolves as the p-ring evolution repeated N/p times. Prediction reduces to the orbit of a p-bit state; fixed p is in P, arbitrary p is in PSPACE (p bits + log T counter).",
        "status": "proved",
        "evidence": "notes.md Lemma 3; exhaustive small block/repetition/step checks; Rule 110 ether (0,7), Rule 30 ether (51,1428).",
    },
    {
        "id": "L4-single-pad-obstruction",
        "statement": "Two-sided structure obstruction: a literal seed+single-symbol-pad row S b^m (or seed+single-block-pad S P^m with m >= 2) cannot represent a window 0^L S 1^R with L > |S'|, provided R is at least the pad period (concretely R >= L + |S|). Thus the Round-7B phrase 'SLP seed+padding row' cannot be read as literal single-pad form for Rule 110; the correct class is O(1) periodic blocks + seed.",
        "status": "proved",
        "evidence": "notes.md Lemma 4; exact representation search on bounded rows in checks.single_pad_obstruction.",
    },
    {
        "id": "L5-block-dilation",
        "statement": "Block-dilation lower bound: if a q-ary radius-one step is encoded with binary block size b, output block at positions [0,b-1], input symbols in [-b,-1],[0,b-1],[b,2b-1], and each output bit is a function of all 3b input bits (e.g. parity of all 3b bits), then the binary radius-one CA needs at least 2b-1 steps per simulated q-ary step. The union of all b output cones covers the 3b inputs at radius b, but an extreme output bit is distance 2b-1 from one extreme input.",
        "status": "proved",
        "evidence": "notes.md Lemma 5; exact distance table for b=1..8 in checks.block_dilation.",
    },
    {
        "id": "L6-uniformity",
        "statement": "Uniformity obstruction: if the reduction is allowed time poly(t) instead of poly(|M|+|x|+log t), where t is written in binary, then for t=2^poly(n) the reduction can directly simulate the EXPTIME decider and output a constant-size instance; such a reduction does not establish hardness. A nonuniform family of block descriptions (existing but not computable in poly(log t)) yields no many-one reduction. Hence H1's poly(log t) condition is essential.",
        "status": "proved",
        "evidence": "notes.md Lemma 6; exact time/bit arithmetic in checks.lifting_arithmetic.",
    },
]

# ---------------------------------------------------------------------------
# Hypotheses about Rule 110 / fixed binary radius-one rules
# ---------------------------------------------------------------------------

HYPOTHESES: Dict[str, Dict[str, Any]] = {
    "H1_block(r)": {
        "short_name": "periodic-block window lift",
        "status": "conjectural (for r=110); unverified locally",
        "quantifies": "every deterministic single-tape machine M, input x, and binary time bound t",
        "construction_time": "poly(|M| + |x| + log t) bit operations",
        "output": [
            "binary integers T and N = 2T+1 with log T <= poly(|M|, |x|, log t) and T >= simulation horizon of M",
            "a description of a length-N row W as O(1) segments, each an explicit binary word of length <= poly(|M|,|x|) or a repetition B^k of such a word with k <= 2^poly(|M|,|x|,log t) given in binary",
            "target index i = T (the center of the window)",
        ],
        "correctness": "Pred_r^ring(W, T, T) = 1 iff M(x) accepts within t steps (absorbing halt and designated output convention)",
        "equivalent_form": "the infinite initial configuration of the cited simulation restricted to the target light cone [i(t)-T(t), i(t)+T(t)] has the stated periodic-block+seed form, and the ring instance is that exact window",
        "why_it_suffices": "window normal form L1 removes any exterior/padding condition; periodic-block SLP lemma L2 compresses the window to poly(|M|,|x|,log t) nodes; the lifting theorem T6 turns it into EXPTIME-hardness",
        "unverified_parts_for_110": [
            "Cook/Neary-Woods glider-level correctness for all M,x,t (cited structural description only)",
            "exact block words, phases and repetition-count/offset formulas in terms of binary t",
            "target cell index and simulation horizon closed forms computable in poly(log t) bit operations",
            "polynomial simulation time T_CA(t) (cited overheads are polynomial)",
            "whether the periodic left ossifier/right program blocks have O(1) distinct words of poly length and only polynomial-bounded repetition counts",
        ],
        "relation_to_round7_H1": "same substance as Round-7 H1 (SLP-liftable Neary-Woods/Cook reduction); expressed in normal-form window terms and with SLP size bound made explicit",
    },
    "H1_smallring(r)": {
        "short_name": "small-ring long-horizon lift",
        "status": "conjectural (for r=110); unverified locally; strictly additional to H1_block",
        "quantifies": "every deterministic space-S machine M with halting answer convention, input x, and binary time bound T",
        "construction_time": "poly(|M| + |x| + log T) bit operations",
        "output": [
            "explicit binary row W of polynomial length N = poly(|M|, |x|, log T)",
            "target index i in [0, N)",
            "binary horizon T (exponential in the simulated space bound); N may be smaller than 2T+1",
        ],
        "correctness": "Pred_r^ring(W, i, T) = accept(M, x)",
        "why_it_differs": "N = poly(n) << 2T+1 for exponential T, so the window normal form does not apply. The ring can wrap many times; the construction must implement valid boundary/end-marker behavior and preserve the computation for exponential time on a polynomial-width cyclic tape.",
        "round7b_clause": "clause (i) of Round-7B H110-ring ('polynomial-space TM on a finite ring of width polynomial in its tape space, with binary horizon T exponential')",
    },
    "H110_ring_round7b": {
        "short_name": "Round-7B H110-ring",
        "status": "conjectural; bundled two distinct clauses",
        "clause_i": "H1_smallring(110)",
        "clause_ii_literal": "exponential-space/time TM using a seed in a periodic background with an SLP seed+padding row",
        "correction": "clause (ii) must be read as O(1) periodic blocks + seed (H1_block), not as literal seed || constant-pad^k (see obstruction L4); a literal single-pad SLP cannot represent the two-sided Rule-110 window while keeping the seed polynomial. Also clause (i) is not implied by clause (ii)/H1_block.",
        "transfer": "Under both clauses, M3 and M4 for fixed binary Rule 110 are PSPACE- and EXPTIME-complete respectively; under H1_block alone only the M4 statement follows.",
    },
    "H1_literal_seed_padding_only": {
        "short_name": "literal single-pad lift",
        "status": "refuted",
        "statement": "The lift would follow from a seed || pad^k SLP row (single constant pad symbol or single repeated block) with polynomial seed and binary/exponential width.",
        "refutation": "L4 obstruction: a two-sided periodic background around an interior target needs blank/background blocks on both sides; literal seed+single-pad cannot represent a window 0^L S 1^R with L larger than the seed and a long 1-run at the end. The q-ary Round-7B Theorem 5 needs only a uniform blank background and an off-center target; Rule 110 has distinct left ossifier/right program backgrounds and needs the multi-block form.",
    },
    "H1_pure_periodic_only": {
        "short_name": "pure periodic lift",
        "status": "refuted",
        "statement": "Pure periodic rows (no input-bearing seed/defect) with binary T would yield EXPTIME hardness.",
        "refutation": "L3 periodic collapse: pure periodic rows reduce to a p-ring orbit; fixed p is P and arbitrary p is PSPACE. A pure periodic row cannot be EXPTIME-hard unless PSPACE=EXPTIME. An input-bearing non-periodic seed is necessary.",
    },
}

# ---------------------------------------------------------------------------
# Theorems / implications
# ---------------------------------------------------------------------------

THEOREMS: List[Dict[str, Any]] = [
    {
        "id": "T1-window-normal-form",
        "statement": "For every fixed binary radius-one rule r and every instance with N >= 2T+1, the N-ring prediction at (i,T) equals the 2T+1-ring prediction on the cyclic window centered at i with target T. For i=T (window center) this equals the infinite-line prediction on that window with no exterior hypothesis. If T <= i <= N-1-T it also equals the zero-padded open-line prediction on the N-row.",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Lemma 1 (induction on remaining time; the depth-T recursion visits exactly the 2T+1 distinct offsets T+d, |d|<=T).",
    },
    {
        "id": "T2-periodic-block-slp",
        "statement": "Every O(1)-segment periodic-block row has an SLP of size O(total block/seed length + sum log repetition counts); point queries visit O(depth) nodes and declared bits are O(g log g).",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Lemma 2; exact hash-consed SLP construction; checks.periodic_block_slp.",
    },
    {
        "id": "T3-pure-periodic-collapse",
        "statement": "Pure periodic rows collapse exactly to the p-cell ring; fixed p is P and arbitrary p is PSPACE for binary T. Therefore a pure periodic row cannot yield EXPTIME hardness unless PSPACE=EXPTIME.",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Lemma 3; translation invariance and orbit bounds.",
    },
    {
        "id": "T4-single-pad-obstruction",
        "statement": "A window 0^L S 1^R with L > |S'| and R >= L + |S| is not representable as S' b^m (constant pad) with m >= 2, nor in general as S' P^m with m >= 2 and |S'| <= L-1. Therefore literal seed+single-pad form is insufficient for the two-sided Rule-110 window; O(1) periodic blocks + seed is the correct normal form.",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Lemma 4; ends-in-1^R periodic suffix contradiction; checks.single_pad_obstruction.",
    },
    {
        "id": "T5-block-dilation",
        "statement": "Simulating arbitrary q-ary radius-one rules by binary block radius-one CA with block size b and fixed block alignment requires at least 2b-1 binary steps per simulated step for rules whose output bits depend on all 3b bits of the three input symbols. Thus q-ary rule-in-input hardness does not transfer to fixed binary radius-one for free; the binary radius-one simulation gadget is a real additional requirement.",
        "status": "proved",
        "hypotheses": ["fixed block alignment and same-position decoding; rule whose output bits depend on all 3b input bits"],
        "proof": "notes.md Lemma 5; causal distance max over output cells = 2b-1; checks.block_dilation.",
    },
    {
        "id": "T6-lift-exptime",
        "statement": "For any fixed binary radius-one rule r, if H1_block(r) holds then M4(r) (SLP row, binary T) is EXPTIME-complete. Composition with upper bound U3 gives completeness; the reduction maps an EXPTIME decider M with time 2^q(n) to an SLP instance of size poly(n) by applying H1_block to binary t=2^q(n), using the periodic-block SLP lemma and the window normal form.",
        "status": "proved",
        "hypotheses": ["H1_block(r)", "U3 (unconditional EXPTIME upper bound)"],
        "proof": "notes.md Theorem A; exact parameter arithmetic in checks.lifting_arithmetic.",
    },
    {
        "id": "T7-lift-pspace",
        "statement": "For any fixed binary radius-one rule r, if H1_smallring(r) holds then M3(r) (explicit polynomial row, binary T) is PSPACE-complete. Composition with upper bound U2 gives completeness.",
        "status": "proved",
        "hypotheses": ["H1_smallring(r)", "U2 (unconditional PSPACE upper bound)"],
        "proof": "notes.md Theorem B; exact arithmetic in checks.lifting_arithmetic.",
    },
    {
        "id": "T8-hypothesis-separation",
        "statement": "H1_block(r) alone does not imply PSPACE-hardness of M3(r) by the window route: its window has length 2T+1, exponential in the reduction input size, so it is not an explicit-row M3 instance. If H1_block(r) implied H1_smallring(r) (as a construction yielding M3 instances), then combining with T6 and U2 would yield EXPTIME = PSPACE under H1_block(r). H1_smallring(r) covers only polynomial-space machines; it does not supply exponential-width SLP rows for exponential-space computations, so it does not by itself give EXPTIME-hardness of M4(r).",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Theorem C; model/width distinction; U2 and U3.",
    },
    {
        "id": "T9-orbit-transfer",
        "statement": "If H1_block(r) or H1_smallring(r) holds for r=110, it holds for every rule in the reflection/complement orbit {110,124,137,193}: reflect/complement the periodic blocks/seed and target index, preserving O(1) segments, poly lengths and O(g) SLP nodes. Hence the conditional completeness statements transfer across the orbit.",
        "status": "proved",
        "hypotheses": ["H1_block(110) or H1_smallring(110)"],
        "proof": "notes.md Theorem D; exact orbit and SLP-transform checks in checks.orbit_transfer.",
    },
    {
        "id": "T10-binary-rule-input",
        "statement": "For binary radius-one models, rule-in-input carries an 8-bit rule number and only 256 tables. Hardness of any fixed binary rule transfers to binary rule-in-input for the same row/T model; all fixed-rule upper bounds apply to rule-in-input. This is not comparable to q-ary rule-in-input whose q^3 table grows with the instance and gives unconditional PSPACE/EXPTIME hardness for the fixed universal q-ary rules.",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Theorem E; exact enumeration of 256 rules / q^3 table sizes in checks.models_and_counts.",
    },
    {
        "id": "T11-uniformity",
        "statement": "The poly(|M|+|x|+log t) condition in H1_block is essential: a poly(t)-time reduction can directly decide any EXPTIME language and output a constant-size YES/NO instance, and a nonuniform family of descriptions gives no many-one reduction.",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Lemma 6; checks.lifting_arithmetic compares poly(n+log t) with poly(t).",
    },
    {
        "id": "T12-slp-arithmetic-necessity",
        "statement": "For H1_block to yield a polynomial-size SLP instance, at least the following are necessary: O(1) segments, block/seed lengths poly(|M|,|x|), binary repetition-count lengths poly(|M|,|x|,log t), log T_CA <= poly(|M|,|x|,log t), window length N=2T+1 encoded in binary, and a uniform poly(log t)-time construction. Any superpolynomial log T_CA or unary N breaks the polynomial reduction.",
        "status": "proved",
        "hypotheses": [],
        "proof": "notes.md Lemma 7; exact scaling samples in checks.lifting_arithmetic (polynomial overhead vs doubly-exponential bad growth; unary vs binary lengths).",
    },
    {
        "id": "T13-rule-specificity",
        "statement": "H1_block(r) cannot hold for any of the eight single-cell/constant rules {0,15,51,85,170,204,240,255} unless P = EXPTIME, because M4(r) is in P for those rules (prediction is a single SLP point query or a constant) while T6 would make M4(r) EXPTIME-hard. H1_block is a rule-specific hypothesis.",
        "status": "proved",
        "hypotheses": ["P != EXPTIME"],
        "proof": "notes.md Theorem F; rule table enumeration and single-query formulas in checks.models_and_counts.",
    },
    {
        "id": "T14-rule110-unary-p",
        "statement": "Fixed binary Rule 110 explicit-row unary-T prediction is P-complete (Neary-Woods Thm 1, external citation), and SLP-row unary-T prediction is P-complete by the local explicit->SLP wrapper and cone upper bound. This is unconditional (modulo the cited source) and does not use H1_block.",
        "status": "proved",
        "hypotheses": ["Neary-Woods P-completeness (external citation, not reproved locally)"],
        "proof": "notes.md Section 4; wrapper proof U1 and round-7 lane evidence; local wrapper checks.",
    },
    {
        "id": "T15-rule110-status",
        "statement": "For fixed binary radius-one Rule 110: M1/M2 are unconditionally P-complete; M4 is EXPTIME-complete conditionally on H1_block(110); M3 is PSPACE-complete conditionally on H1_smallring(110). Neither H1_block(110) nor H1_smallring(110) is verified locally; both remain conjectural. The naive pure-periodic and literal single-pad variants are refuted as lifts.",
        "status": "conjectural",
        "hypotheses": ["H1_block(110)", "H1_smallring(110)"],
        "proof": "Conditional implications T6/T7 are proved in notes.md; the Rule-110 premises are not established here. Bounded-finitary checkers for candidate gadget certificates are provided.",
    },
]

# ---------------------------------------------------------------------------
# Obstructions (negative / conditioning results)
# ---------------------------------------------------------------------------

OBSTRUCTIONS: List[Dict[str, str]] = [
    {
        "id": "O1-no-seed",
        "name": "pure periodic collapse",
        "statement": "Pure periodic rows collapse to the p-ring; no exponential workspace and no EXPTIME hardness. An input-bearing non-periodic seed/defect is necessary.",
        "status": "proved",
        "evidence": "L3 / T3",
    },
    {
        "id": "O2-single-pad-form",
        "name": "literal seed+single-pad is insufficient",
        "statement": "Rule 110's two-sided periodic backgrounds require O(1) periodic blocks around a seed; literal seed || pad^k (single symbol or single block with m>=2) cannot represent 0^L S 1^R with L greater than the seed length when R is long.",
        "status": "proved",
        "evidence": "L4 / T4; refutes H1_literal_seed_padding_only",
    },
    {
        "id": "O3-window-tightness",
        "name": "N < 2T+1 is not generally window-equivalent",
        "statement": "For Rule 110 and every tested N<2T+1 (N<=7, T<=7), an explicit single-1 row/target has ring prediction != zero-padded open-line prediction; the window condition cannot be dropped. A polynomial-width ring with exponential T is a genuinely different small-ring problem (H1_smallring).",
        "status": "proved",
        "evidence": "L1 / T1 plus bounded exhaustive witnesses in checks.window_normal_form (bounded evidence for tightness beyond the general sufficiency)",
    },
    {
        "id": "O4-uniformity",
        "name": "poly(t) or nonuniform construction is vacuous",
        "statement": "Without poly(|M|+|x|+log t) time and a computable description, an EXPTIME decider can be simulated by the reduction itself or a family of descriptions cannot be produced by a many-one reduction.",
        "status": "proved",
        "evidence": "L6 / T11",
    },
    {
        "id": "O5-block-dilation",
        "name": "q-ary hardness does not transfer to binary radius-one for free",
        "statement": "Binary block encoding of a q-ary rule with block size b needs at least 2b-1 binary steps per q-ary step for rules depending on all 3b input bits under fixed block alignment. q-ary rule-in-input tables q^3 grow with the circuit; fixed binary radius-one has only 256 rules.",
        "status": "proved",
        "evidence": "L5 / T5; model enumeration",
    },
    {
        "id": "O6-growth",
        "name": "superpolynomial simulation horizon breaks SLP compression",
        "statement": "If log T_CA(t) is superpolynomial in |M|+|x|+log t (e.g. T_CA=2^t) or segment lengths grow with t, the SLP size/log repetition counts cease to be polynomial and the lift fails even if a simulation exists.",
        "status": "proved",
        "evidence": "T12; checks.lifting_arithmetic",
    },
    {
        "id": "O7-rule-specific",
        "name": "no universal nonlinear lift",
        "statement": "H1_block(r) fails for the eight trivial rules unless P=EXPTIME, and cannot be presumed for all 240 nonlinear rules from Rule 110 or from q-ary theorems.",
        "status": "proved",
        "evidence": "T13",
    },
    {
        "id": "O8-ring-wrap-risk",
        "name": "small-ring long-horizon wrap risk for Rule 110",
        "statement": "H1_smallring(110) requires Rule 110 to simulate a poly-space machine for exponential time on a polynomial-width ring. Signals/gliders on a ring can wrap around and re-enter the simulated region, unlike the infinite-line construction windowed at 2T+1. No published verification of this finite-ring clause was found; it is logically additional to H1_block.",
        "status": "conjectural (risk; not a refutation)",
        "evidence": "notes.md Theorem C and open risks",
    },
]

# ---------------------------------------------------------------------------
# Naive statements explicitly refuted
# ---------------------------------------------------------------------------

REFUTED_VARIANTS: List[Dict[str, str]] = [
    {
        "id": "R1",
        "variant": "Unary-T P-completeness lifts to EXPTIME-hardness by just changing T to binary.",
        "refutation": "M1/M2 are in P by cone evaluation; a binary T changes the input length, not the fixed-row dynamics definition. A succinct representation and a new window/small-ring simulation are needed.",
    },
    {
        "id": "R2",
        "variant": "Binary T alone gives EXPTIME-hardness.",
        "refutation": "M3 is in PSPACE; M5 is in P for fixed period; explicit ring simulation uses N bits + log T bits.",
    },
    {
        "id": "R3",
        "variant": "SLP compression alone gives EXPTIME-hardness.",
        "refutation": "M2 has unary T and is in P; SLP row with T polynomial has cone width O(T).",
    },
    {
        "id": "R4",
        "variant": "H1_pure_periodic_only: purely periodic SLP rows suffice for the lift.",
        "refutation": "L3 pure periodic collapse; fixed p P, arbitrary p PSPACE; cannot be EXPTIME-hard unless PSPACE=EXPTIME.",
    },
    {
        "id": "R5",
        "variant": "H1_literal_seed_padding_only: a literal seed || constant-pad^k SLP row suffices for the Rule-110 lift.",
        "refutation": "L4 two-sided obstruction; Rule 110 needs O(1) periodic blocks + seed, not literal single-pad form.",
    },
    {
        "id": "R6",
        "variant": "Rule-in-input binary radius-one is more expressive than the fixed binary rule chosen.",
        "refutation": "Only 256 binary rules; 8-bit lookup; fixed-rule hardness transfers to rule-in-input but not conversely beyond the finite maximum; q-ary rule tables are the growing-input case.",
    },
    {
        "id": "R7",
        "variant": "A polynomial-time construction in t (or a nonuniform existence proof) suffices for EXPTIME-hardness.",
        "refutation": "Uniformity obstruction L6/T11; a poly(t)=EXP reduction can simulate the decider itself.",
    },
    {
        "id": "R8",
        "variant": "Q-ary rule-in-input completeness transfers directly to fixed binary radius-one Rule 110.",
        "refutation": "Block dilation L5/T5 and 256-rule enumeration; a binary simulation gadget (Rule 110 universality lift) is a separate unverified requirement.",
    },
]

# ---------------------------------------------------------------------------
# Required conditions extracted from the lift proof
# ---------------------------------------------------------------------------

REQUIRED_CONDITIONS: List[Dict[str, str]] = [
    {
        "id": "C1",
        "condition": "Row window must have N = 2T+1 (or target >=T from both cuts) for ring=infinite-line.",
        "reason": "window normal form L1; otherwise wrap changes the cone (O3).",
    },
    {
        "id": "C2",
        "condition": "O(1) periodic blocks + polynomial explicit seed; not pure periodic and not literal single-pad.",
        "reason": "L3/L4 obstructions; two-sided Rule-110 background needs multiple blocks.",
    },
    {
        "id": "C3",
        "condition": "Block/seed lengths poly(|M|,|x|), binary repetition counts with bit length poly(|M|,|x|,log t), log T_CA poly(...).",
        "reason": "SLP size bound L2/T12.",
    },
    {
        "id": "C4",
        "condition": "Uniform construction in poly(|M|+|x|+log t) bit operations.",
        "reason": "many-one reduction definition; poly(t) or nonuniform is vacuous (L6).",
    },
    {
        "id": "C5",
        "condition": "N, i, T encoded in binary; input size excludes unary expansion of N or T.",
        "reason": "otherwise SLP compression is defeated by the input encoding itself.",
    },
    {
        "id": "C6",
        "condition": "Target i=T at the window center and output convention 1 iff accept.",
        "reason": "matches window normal form and interpretation of ring prediction.",
    },
    {
        "id": "C7",
        "condition": "For M3/PSPACE lift: separate small-ring simulation H1_smallring, not implied by H1_block.",
        "reason": "exponential window width vs polynomial explicit ring; would imply PSPACE=EXPTIME otherwise.",
    },
    {
        "id": "C8",
        "condition": "For fixed binary radius-one: explicit Rule-110 gadget correctness; q-ary theorems do not substitute.",
        "reason": "block dilation L5 and rule-specificity.",
    },
]

# ---------------------------------------------------------------------------
# Compact summary table for the notes / tests
# ---------------------------------------------------------------------------


def complexity_table() -> List[Dict[str, str]]:
    """Return the model/encoding summary rows used in notes.md."""
    return [
        {
            "model": "M1 fixed binary r",
            "row": "explicit",
            "T": "unary",
            "upper": "P",
            "hardness": "Rule 110 orbit P-complete (cited)",
        },
        {
            "model": "M2 fixed binary r",
            "row": "SLP",
            "T": "unary",
            "upper": "P",
            "hardness": "Rule 110 orbit P-complete (wrapper)",
        },
        {
            "model": "M3 fixed binary r",
            "row": "explicit poly",
            "T": "binary",
            "upper": "PSPACE",
            "hardness": "P-hard; PSPACE-complete if H1_smallring(r) holds (sufficient)",
        },
        {
            "model": "M4 fixed binary r",
            "row": "SLP",
            "T": "binary",
            "upper": "EXPTIME",
            "hardness": "P-hard; EXPTIME-complete if H1_block(r) holds (sufficient)",
        },
        {
            "model": "M3/M4 fixed q-ary universal R_U",
            "row": "explicit / SLP",
            "T": "binary",
            "upper": "PSPACE / EXPTIME",
            "hardness": "PSPACE/EXPTIME-complete unconditionally (Round-7B)",
        },
        {
            "model": "M3/M4 q-ary rule-in-input",
            "row": "explicit / SLP",
            "T": "binary",
            "upper": "PSPACE / EXPTIME",
            "hardness": "PSPACE/EXPTIME-complete unconditionally via table in input",
        },
        {
            "model": "M5 pure fixed-period",
            "row": "periodic block u",
            "T": "binary",
            "upper": "P for fixed p",
            "hardness": "none",
        },
        {
            "model": "binary rule-in-input (8-bit)",
            "row": "any",
            "T": "any",
            "upper": "finite union of 256 fixed rules",
            "hardness": "transfers from a fixed hard rule; no growing table",
        },
    ]
