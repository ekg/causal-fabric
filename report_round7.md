# Round 7/7B — Clock-free interfaces and compressed spacetime prediction

**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted. Goal contract: `mxyekpyt-hmqc3n`; goal/interrogation ledgers: `GOALS.md`, `GOAL_SPEC.md`, `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`.

## 1. Scope and outcomes

Round 6 showed that a free layer index is a resource. Round 7/7B eliminated that hidden clock by defining an interaction/interface model, and attacked compressed prediction of cellular-automaton spacetime from grammar-compressed initial rows.

Twenty agents ran in two concurrent waves. All completed and were integrated. The resulting theory is deliberately model-indexed:

- **Clock-free interface realization:** the unclocked open-loop interface model collapses to the Round-6 time-invariant Mealy replacement; an explicit fixed-sequence phase clock recovers the free-clock cost \(q=\max_t q_t\) while paying an explicit clock source; arbitrary interactive clocks cannot beat the joint state bound. Exact async protocol, quiescence, feedback, fairness, observation/control and cost relations were characterized.
- **Compressed spacetime prediction:** canonical dyadic additive grammars admit \(O(g+\log N+\log T)\) query algorithms; arbitrary SLP additive prediction remains open (explicit Frobenius support is up to \(T\), not polylog). For nonlinear ECA, 66–74 rules admit proved structural shortcuts (AND/OR/window/eventual-periodic/shift-idempotent/one-sided/monotone/num\-ber-conserving families); a large class remains open, with conditional hardness for universal rules and no hardness inference from failed searches.
- **No universal shortcut or impossibility:** Rule 110 has P-complete prediction with unary \(T\) (explicit row) and conditional EXPTIME-hardness for binary \(T\)/SLP row under H1; Rule 30 remains open. Exact ring/permutivity/nilpotence labels are finite-ring-dependent; adversarial audit corrected several sibling overclaims.

## 2. Clock-free interaction/interface theory

### 2.1 Trace, composition, quiescence and feedback

Lane 1 proved:
- **T1 trace compositionality:** \(\mathrm{Tr}(P_1\otimes\cdots\otimes P_m)=\{w\in E^*:\pi_i(w)\in\mathrm{Tr}(P_i)\ \forall i\}\), associative/commutative and commuting with observation.
- **T2 enabled/blocking/quiescence:** exact enabled-event intersection formula; composition monotone in blocking; quiescence is the empty-enabled-set condition; deadlock and handshake-feedback witnesses.
- **T3 trace congruence/substitutivity:** truncated trace equality is a congruence for bus composition/observation, so local minimization is contextually sound.
- **T4 cost composition:** exact projection-count entry formula and multiplicity-aware upper bound; state-product/subadditive persistent-bit bounds; equality for disjoint alphabets.

### 2.2 Collapse, recovery and clock cost

- **Theorem A (collapse):** the unclocked open-loop interface model is exactly isomorphic to Round-6 time-invariant Mealy replacement: minimum states \(N_T\), bits \(b_{\mathrm{stat}}\), entries \(N_T|A|\).
- **Theorem B (recovery):** an explicit fixed-sequence phase-clock region has minimum states \(q=\max_t q_t\), bits \(b_{\mathrm{free}}\), entries \(\sum_{t<T}q_t|A|\). The clock source costs \(T+1\) states, \(\lceil\log_2(T+1)\rceil\) bits, \(T\) entries and \(T\) events under the acyclic/quiescent convention (a cyclic clock has \(T\) states/\(\lceil\log_2 T\rceil\) bits; the convention differs at \(T=1,2,4,8\)).
- **Bare-tick lemma:** a phase-free tick carries no phase information and cannot reduce region cost below \(N_T\); it only adds constant cost.
- Exact cost relations: \(q\le N_T\le S\le Tq\), \(b_{\mathrm{free}}\le b_{\mathrm{stat}}\le b_{\mathrm{free}}+\lceil\log_2 T\rceil\), joint phase states \(S+1\ge N_T\), and strict crossover formulas. Minimal witnesses: toggle 0→1 bit, branch/single-input 1→2 bits, `chain_family(T)` tight \(\lceil\log_2 T\rceil\), `split_residual` equal states/bits but 3 vs 8 entries, `bit_equal` equal bits but \(N_T=4>q=3\).
- Lane 2 recovered phase clocks on all 15 Round-6 catalog witnesses, 7 CA blocks and 1,203 open-CA gap rows: \(q\) states, \(\lceil\log_2 q\rceil\) state bits, \(\sum q_t|A|\) entries, clock stream \(T\lceil\log_2 T\rceil\) bits. CA Rule 255 width 2, \(T=3\), word \((0,1,1)\): 2 states/12 entries/36 program bits/3 stream bits vs 48 program bits for both layered and time-invariant baselines. Rule 255/231/249 give further cost separations; 12,800 open-CA declarations gave 1,203 gaps (max 1 bit/2 states), 5,120 ring declarations gave 0 gaps.
- **Periodic-clock theory (Round 7B):** \(\max(q,\lceil N_T/P\rceil)\le N_T^{(P)}\le\min(N_T,q\lceil T/P\rceil)\), \(N_T^{(1)}=N_T\), \(N_T^{(P)}=q\) for \(P\ge T\); bit conservation \(b_{\mathrm{stat}}-\lceil\log_2 P\rceil\le b_{\mathrm{clock}}(P)\le b_{\mathrm{stat}}\). Chain \(N_T^{(P)}=\lceil T/P\rceil\); product \(q\lceil T/P\rceil\). Shared synchronized clocks save \((m-1)\lceil\log_2 P\rceil\) interface bits but state+port never beats phase-in-state when both are charged. 6,840 declarations, 0 violations.

### 2.3 Lean core

`proofs/lean/Round7.lean` (40 theorems, core Lean no Mathlib) formalizes:
- `ceilLog2` calculus and monotonicity/additivity bound;
- `LayeredSchedule`, `unfoldMachine`, `phaseMachine`: phase-tagged time-invariant machine with `T*Q` states recovers layered behavior;
- `clockPortMachine`: explicit clock input alphabet `Fin T × I`, Q states, declared port cost \(\lceil\log_2 T\rceil\);
- chain lower bound: every time-invariant realization of \(0^{T-1}1\) needs at least T states; exact cost \(\lceil\log_2 T\rceil\), separation 0 vs 1 at T=2.

### 2.4 Asynchronous protocols, observation/control and adversarial corrections

`round7b_async` formalized event structures (configurations/linear extensions), conflict-free maximal configurations, quotient identification/feedback well-definedness, matching-composition trace correspondence, backpressure buffers, handshake 2-phase vs 4-phase costs, strong/weak fairness (minimal 2-state weak-not-strong witness), local-diamond termination, and an under-specification map (scheduler, blocking, silence/deadlock, feedback token/delay, handshake encoding, fairness, port ownership). 25 tests pass.

`round7b_observe` recast sensors/actuators as clock-free interface events:
- Rule 51 fixed channels 2 vs timed schedule max 1 simultaneous port (union 2 channels, phase cost 2 bits/3 states).
- Rule 20 hidden END adaptive 2 READs vs nonadaptive individual 3; clairvoyant plan feasible with 1 actuator (64/64) but online impossible (min 2).
- Rule 1 layered 1 actuator vs time-invariant \(K=1\) needing 2; \(K=2\) recovers with 1 persistent bit.
- Rule 6 ring feedback needs 0 actuators vs free-boundary \(K=1\) needing 2; Rule 27 sensor 1 vs 2.
- Rule 15 width 4, \(T=1\): layered classes `[8,4]` (3 bits) vs time-invariant 16 classes (4 bits); explicit port/internal phase recover exactly.
- Rule 20 hidden 3 sensors → visible 1 sensor.

Adversarial audit (`round7_adversarial`) independently confirmed trace/interface/composition and SLP checks (21,675 interface checks, 53,040 periodic-additive, 225,918 closed-form, 21,504 cone counts, 0 mismatches) and recorded corrections:
- explicit-clock cost is convention-dependent (acyclic \(T+1\)-state vs cyclic T-state convention); separate phase/state bit encoding can cost one extra bit; partial vs total quiescence differ;
- naive Frobenius offset truncation fails for fixed-zero open boundaries (Rule 90 \(N=2,T=2,x=1\): 4,602 mismatches); infinite zero-background is a third boundary model;
- explicit support is exponential in \(\mathrm{popcount}(T)\) (\(T=2^L-1\) gives \(T+1\)); only the canonical-dyadic grammar path gets polynomial query cost;
- finite-ring permutivity does not imply bijectivity; Rule 90 width-8 minimal nilpotence exponent is 4, not 8; Rule 128 is an AND-cone, not nilpotent; “six spatial-constancy rules” fails on small rings;
- Rule 110 EXPTIME-hardness remains conditional on H1; varying-rule/time/uniformity reduction pitfalls documented.

## 3. Compressed nonlinear spacetime prediction

### 3.1 Model and general bounds

Lane 4 formalized: fixed radius-one CA R, initial row \(w_0\in\{0,1\}^N\) generated by an SLP of size g, binary \(T\), query cell i, output bit vs whole field; zero-padded line vs periodic ring. Exact causal cone has \((T+1)^2\) cells and \(T^2\) rule evaluations; generic cone cost \(E(N,T)=m^2+(T-m)N\) with \(m=\min(T,\lfloor N/2\rfloor)\) ( \(E=T^2\) when \(N\ge2T+1\)). \(N\le2^{g-1}\), point query visits \(\le g\). R-fixed vs R-uniform collapse for the 256 ECA.

Complete 256-rule structural classification: 8 GF(2)-linear, 16 affine, 240 nonlinear; ANF degree distribution `{0:2,1:14,2:112,3:128}`; 16 left-/16 right-permutive, 4 bipermutive; 20 monotone, 104 unate; local decision-tree depth `{0:2,1:6,2:54,3:194}`. Exact poly\((g,\log N,\log T)\) algorithms proven for 8 constant/literal rules, 8 nonlinear associative AND/OR rules via \(O(g)\) range summaries, 6 nilpotent-by-two rules. Affine digit-DP computes coefficients in \(O(\log T)\); Frobenius factorizes \(p(S)^T=\prod_{k:T_k=1}p(S^{2^k})\); Rule 150 support \((4\cdot2^k-(-1)^k)/3\). 283,065 checks, 0 failures.

### 3.2 Additive/affine SLP algorithms and limits

Canonical dyadic grammars (ring \(N=2^H\) or zero-padded infinite line): exact GF(2) matrix-contraction query in \(O(g+\log N+\log T)\) row operations with declared memory; e.g. \(H=128\), Rule 170, 127-bit T: 257 grammar nodes, 5,244 program bits vs \(2^{128}\) explicit bits; 257 fast node evals/510 matrix multiplications/8,224 declared memory bits vs \(2^{128}\)-scale expansion. 251,647 checks, 0 failures.

For **arbitrary SLP**, only exact Frobenius term enumeration with worst-case \(O(g|D|^{\mathrm{popcount}(T)})\) support is proved; no poly\((g,\log N,\log T)\) algorithm or impossibility is established. Non-dyadic ring widths, open absorbing boundaries, and periodic formulas (known-period only) have separate exact fallbacks. Adversarial audit confirms support worst case is \(T\), not polylog.

### 3.3 Nonlinear structural families and benchmark

Lane 6/7B lanes identified exact cheap-query classes:
- **74 nonlinear rules** in Round-7 screen: 64 shift-relation bounded-front rules (minimal \(a+p\le4\), ≤7 SLP cell accesses per query), 10 window AND/OR rules (`[32,128,136,160,192,238,250,251,252,254]`); 166 unresolved. Round-7B algebra lane gives 66 covered in disjoint classes: 28 eventual-periodic, 8 pure range OR/AND, 20 shift-idempotent, 4 shift-square `{3,17,63,119}`, 6 special `{23,168,224,232,234,248}`; 174 outside these classes. Round-7B families lane classifies all 28 one-sided and 20 monotone rules, number-conserving flux (traffic 184/226), antitone reductions (Rule 23 and local-period-2 rules 1/5/19/51/55/95/127), nilpotence `{0,8,64}`; leftover antitone `{7,21,31,87}` open. Block size-2 affine/conjugate-affine is exactly the 16 affine rules; Margolus pair search gives only 51/204.
- Exact minimal AND/OR formula distribution (negated literals free) `{0:8,1:24,2:64,3:30,4:80,5:32,7:16,9:2}`; max 9 at Rules 105/150.
- Benchmark: 1,440 cases, 0 mismatches; 16 affine, 8 direct trivial, 6 monotone fold, 72 finite-relation rules (64 nonlinear), 70/240 nonlinear with certified shortcut within cap; false-positive classes explicitly recorded (affine-offset homogeneous test, small-ring relation false positives, generic-cone threshold).

### 3.4 Hardness and limits

- **Rule 110:** explicit-row unary-T prediction is P-complete (Neary–Woods Thm 1; SLP wrapper checked). With binary T and explicit row, standard finite CA prediction is PSPACE-complete in the usual setup; with SLP-compressed row, lane 7 proves conditional EXPTIME-completeness for a fixed universal q-ary rule under H1/H110-ring; for fixed binary radius-one Rule 110 this remains conditional on the unverified ring-simulation lift. Rule 110 orbit `{110,124,137,193}`, Rule 30 orbit `{30,86,135,149}`; Rule 30 has no hardness reduction.
- Explicit reductions: CVP→TM→q-ary radius-one CA; CVP→Wang tiling; succinct circuits→bounded expansion; deterministic tableau↔Wang tiling; compressed DFA/monoid membership→moving-head sweep CA with T=N binary; description/wrapper checks. 16,941 checks, 0 failures.
- Pure periodic rows collapse to p-ring behavior (P for fixed period; PSPACE upper). Length-1 periodic block compression constructs exponentially long rows with small SLP, but does not establish fixed binary Rule-110 hardness.

## 4. Goal-definition and source/novelty audits

- **Cadence-lean protocol** adopted: `GOAL_SPEC.md`, `ASSUMPTIONS.md`, `COUNTEREXAMPLES.md`, `REFINEMENT.md`, `STATUS.md`; goal and mission queues (`mission_queue.json`, `mission_queue_round7b.json`) plus deterministic evaluator. Round-7B automated goal extractor: 167 findings→79 candidates→24 goals with priority/dependencies/acceptance/staleness; explicit external scheduler remains required for autonomous wake, not faked.
- **Source audit (`sources/round7_findings.md`):**
  - Track A: no prior exact “time-invariant interactive transducer + charged clock/interface” model found; closest are I/O automata, interface automata (associative composition; illegal inputs; no must-inputs/fairness/real time), reactive modules (global round as uncharged semantic primitive), event structures (causal configurations/conflict), tagged-signal model (event/tag orders), and time-varying→time-invariant state augmentation \(Q\mapsto T\times Q\) (Kokar–Baclawski); the \(\lceil\log_2 T\rceil\) bound is a finite-horizon shadow of standard augmentation, novelty is exact interface/cost and tight witnesses.
  - Track B: Martin–Odlyzko–Wolfram give additive CA dipolynomial/Frobenius formalism on periodic rings, but no SLP/binary-time query theorem; Neary–Woods Rule 110 P-completeness is **unary-T only**; reachability/PSPACE and bounded reachability results (Sutner, Dennunzio et al., Buss–Papadimitriou–Tsitsiklis) do not classify fixed binary-T prediction; SLP/grammar-compressed CA prediction was not found prior; compressed-membership lower bounds (Lohrey Cor. 6.7; Markey–Schnoebelen; Chen–Verbin–Yu random access) frame query complexity. No published theorem was found for SLP-compressed CA prediction or a primary classification of fixed-T binary-T CA prediction; Frobenius alone does not solve it.
  - Prior topological-conjugacy classification of ECA (Epperlein 83 classes) and undecidability of conjugacy/factor (Kari–Jalonen) bound structural classification; our structural screens are bounded/declared, not universal conjugacy claims.

## 5. Stability, integration and validation

Twenty agents ran in two concurrent 10-lane waves and completed under active supervision. Several exhaustive loops were cancelled/steered (long SLP prototypes, environment enumerations, parity n=16 runs, state-space searches). Final merged repo verifies:

- `bash tools/reproduce.sh --quick`: after fixing a stale expectation in the goal-bench evaluator (planned G1/G2 evidence now exists, G3 pending), **965 tests pass**, all **25 Lean build jobs** pass, `seed.py` passes, and all **36 manifest checks** verify.
- Independent adversarial lane reproduced key interface/SLP/nonlinear/hardness checks with 0 mismatches and recorded convention corrections; source audit resolved central prior-art boundaries.

## 6. Required closing summary

**Strongest defensible one-sentence answer:** Replacing a free layer index by an explicit interaction/interface model eliminates a hidden clock resource and yields exact cost relations—unclocked behavior collapses to time-invariant replacement, while explicit clock ports recover free-clock costs only when clock/interface bits are charged; compressed CA prediction is solvable in poly\((g,\log N,\log T)\) for canonical-dyadic additive rules, 66–74 nonlinear structural families and trivial/bounded-front classes, but arbitrary-SLP additive prediction, universal/nonlinear binary-T prediction and Rule-30 hardness remain open or conditional, with no universal shortcut implied by Frobenius or finite screens.

**Worked example:** A transient chain \(0^{T-1}1\) costs 0 bits with a free layer clock, \(T\) states/\(\lceil\log_2 T\rceil\) bits time-invariantly, and the explicit-clock construction recovers the layered behavior with \(q\) states plus a charged \(T\)-phase clock. For Rule 90 at \(N=2^{30}\), \(T=2^{29}\), closed-form queries are exact where expanded simulation costs \(\sim5.8\times10^{17}\) declared operations; but for arbitrary SLP rows, the Frobenius support reaches \(T+1\) terms.

**Most damaging counterexample:** A free clock hides \(\lceil\log_2 T\rceil\) bits; once charged, the purported advantage moves to the interface/scheduler. Frobenius expansion has \(\Theta(T)\) support at \(T=2^k-1\) and cannot establish polylog queries for arbitrary SLPs. Rule 110 binary-T SLP prediction becomes EXPTIME-hard under H1, while Rule 30 remains unclassified; finite-ring permutivity/nilpotence claims do not extrapolate to infinite CA. Individual structural labels (Rule 128, six-constancy, width-8 Rule-90 nilpotence) were falsified by adversarial replay.

**Precise allowed operations:** Explicit finite/time-invariant interaction transducers with declared event protocols, clock ports and accounting units; bounded exact CA rules with fixed binary SLP encoding, binary/unary T and cyclic/open boundary distinctions; canonical-dyadic grammar algorithms vs arbitrary-SLP fallbacks; explicit reductions under named complexity hypotheses; no physical-energy or unstated runtime exchange rate.

**Next experiment most likely to change the answer:** Resolve the arbitrary-SLP additive/non-monomial query problem (find a poly\((g,\log N,\log T)\) SLP/automatic-kernel DP or prove a query lower bound), and either verify the Rule-110 ring-simulation lift H1 to make EXPTIME-hardness unconditional or find a space-efficient simulation/other hardness; in parallel, extend clock-free interface accounting to partial observation/feedback and combine it with the time-invariant gap.
