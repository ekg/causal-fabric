# Round 4 — Closing the contextual-complexity question

**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted. External theorems are audited in `sources.md` and `sources/round4_*`.

## 1. The result in one paragraph

Round 4 resolves the central ambiguity left by Round 3. For a fixed declaration—interface, environment, observation map, initial sets, horizon, cost unit—and any **intrinsic** replacement class (membership independent of the particular source \(R\)), validity depends only on the environment-restricted response profile \(P(R,E)\). Therefore
\[
P(R_1,E)=P(R_2,E)\quad\Longrightarrow\quad C_{\mathrm{arb}}(R_1\mid E)=C_{\mathrm{arb}}(R_2\mid E)
\]
(for exact minimum state count or persistent bits), in both layered finite-horizon and stationary deterministic models. This was proved in lane 1, independently checked in lane 8 (528 small-profile checks, 0 violations), and formalized in Lean (`Context4.lean`). It confirms the logical observation that identical complete restricted behavior cannot have different minimum costs.

What can differ is the **quotient-of-\(R\)** cost \(C_{\mathrm{quot}}(R\mid E)\): it depends on the full interface behavior/presentation of \(R\), including hidden states, unobserved ports, incomplete specification, or don't-care semantics. Partial observation/don't-care turns minimization into a minimum closed cover by compatible state sets rather than an equivalence quotient. The resulting hierarchy is
\[
C_{\mathrm{arb}}\le C_{\mathrm{part}}\le C_{\mathrm{quot}_R}.
\]
There are exact strict witnesses for both inequalities, including a genuine coupled CA witness (Rule 6, \(w=2,h=2,N=4\), final parity only): all block states are reachable, yet a total 2-state-per-layer replacement gives 1 persistent bit while every quotient of the region needs 2.

## 2. Exact collapse and its failure boundaries

Lane 1 (`experiments/context4_collapse/`) proved the response-equality collapse for intrinsic classes and documented exact boundaries:

- **Quotient failure witnesses:** `R_parity2` vs `R_parity4` have equal arbitrary-replacement cost (1 bit) but quotient costs 1 vs 2 bits; unobserved-port and masked-phase pairs have arbitrary cost 0 vs quotient 0/1. Under full/interface-testing contexts, quotient collapse holds (0 violations over 244 full-context groups).
- **Other boundaries:** fixed vs varying initial sets (0 vs 1 bit), hidden environment initial state, finite-horizon vs stationary behavior (equal \(P_2\), stationary 0 vs 2 bits), exact pointwise vs distributional equality (uniform distributions equal while stationary costs differ), and intrinsic vs relative restricted classes/encoder accounting.
- **Exhaustive finite verification:** all 768 two-state region declarations over \(A=B=\{0,1\}\), all nonempty initial sets, three singleton environments, stationary/\(T=1\)/\(T=2\): 0 collapse-cost violations.
- **Lean:** `proofs/lean/Context4.lean` formalizes `minimalCost_unique`, `collapse_minimalCost_of_sameResponse`, `collapse_minimalCost_of_machineResponse`, the response-table identity theorem, and the explicit 2-state quotient-not-optimal witness (`quotient_not_optimal`, `sameResponse_different_minimalQuotientCost`). 35 theorem names check with no `sorryAx`; `lake build` has 13 jobs.

## 3. Partial observation, don't-care and closed covers

Lane 2 (`experiments/context4_partial/`) implemented exact finite semantics separating specified behavior, free don't-care `DC` (wildcard/no successor constraint), and missing/undefined `UNDEF` (observable abort). It implemented exact minimum closed-cover minimization, exact compatible-congruence and full-interface quotient solvers, and independent brute-force replacements.

- **Smallest non-partition witness \(S_3\):** 3 states, 1 input, binary observed outputs. Compatibility is `0~1`, `0~2`, `1≁2` (not transitive). Minimum closed cover is 2 states/1 bit with unique cover `{0,1},{0,2}` and explicit replacement `A --a/0--> B --a/1--> A`. Every partition quotient needs 3 states/2 bits; the full total-region quotient also needs 3/2. Raw brute force confirms no 1-state raw replacement.
- **Smallest raw-region contextual witness:** a 2-total-state region has `C_arb=C_part=1` state (0 bits) versus `C_quotR=2` (1 bit) via hidden-output or input-restriction variants.
- **Exhaustive checks:** 36/81/729/1728 total/free specifications at \(n=2,3\); closed-cover minimum equals independent brute-force minimum in all; at \(n=3\), 6 strict cover-vs-partition gaps, all isomorphic to \(S_3\); at \(n=2\), 0 gaps. A 9-minimum-cover fixture has two explicit non-isomorphic valid 2-state replacements.
- **Hardness:** graph coloring reduces to closed-cover minimization: `M(G)` has \(n+2\) states and `min_closed_cover(M(G)) = χ(G)+2`; verified on all 75 graphs \(n\le4\) plus selected \(n=5,6\). This independently reproduces the classical Paull–Unger/Pfleeger NP-hardness scope.
- **Undefined vs don't-care:** `P2` needs 2 states under abort semantics vs 1 under free `DC`; `S3` with `DC` reinterpreted as abort needs 3 vs 2. Empty/full sanity limits recover 1 state/0 bits and ordinary Mealy minimization respectively.

Lane 8 independently reproduced the \(S_3\) witness (6/729 strict-gap specs all isomorphic to \(S_3\); no \(n=2\) gaps) and confirmed all arbitrary-replacement collapse checks.

## 4. Genuine coupled CA witness and accounting

Lane 3 (`experiments/context4_ca_partial/`) found a genuine coupled CA/context separation:

- **Rule 6, \(w=2,h=2\), homogeneous ring \(N=4\), position 0, all initial configurations, trace none, final observed as parity.** All block states are reachable at every layer `[4,4,4]`—this is **not** unreachable-state removal. Exact quotient profile is `[4,3,2]` (2 bits). An explicit total 2-state-per-layer coupled replacement (`initial {0,1,2}->0, 3->1`, constant endpoint interface output, final parity labels) reproduces the declared observation on all 16 initial global configurations. Terminal parity takes both values, so ≥2 terminal states are necessary; thus exact coupled `C_arb=1 bit < C_quot=2 bits`.
- **Why partial observation/coupling matters:** total-input open block with same observation gives quotient and arbitrary `[4,4,2]` (2 bits); complete-observation ring gives both `[4,4,4]` (2 bits); complete-observation all-256 ring scans have 0 gaps. The witness needs both partial observation and coupled history-dependent input availability.
- **Accounting is convention-dependent.** Persistent bits cleanly favor replacement: 1 vs 2. Standalone constant-interface description can beat full-state lookup: the independent audit finds a valid constant-interface replacement with 9 noninitial lifting pairs, `22+9=31 < 32`; generic interface gives `39 > 32`, and the most conservative non-functional per-layer lifting-relation accounting gives `41 > 32` (`33 > 32` even compressed). Lane 3's earlier L3R4-008 compressed-accounting claim was refuted by this valid 31-bit replacement.
- **False candidates killed:** lane 3's prescribed rule-207 candidate fails coupled rollout (requires ≥3 `U0` states); lane 8 killed a prescribed rule-56 feedback cover gap (0 coupled-valid ≤2-state replacements). Prescribed-trajectory gaps are not automatically coupled-valid.

Bounded negative coverage: \(h=1\) equality theorem plus 512 checks each at \(w=2,3\) (0 gaps); selected \(w=2,h=2\) open modes 1536 checks (0 gaps); curated closed-ring \(N=3,h=2\) 56 checks (0 gaps); \(w=3,h=2\) not exhaustively searched.

## 5. \(h\ge2\) response matching and non-frame CA rectangles

Lane 4 (`experiments/context4_scan/`) extended exact scans:

- **Response-matched scans:** \(h=2\) open gives 105 spectrum groups / 220 pairs (198 cost-different, 152 persistent-bit); ring gives 25 groups / 2204 pairs (1760 cost-different). \(h=3\) ring gives 23 groups / 2620 pairs (2192 cost-different); selected \(h=3\) open 26 rules gives 5 groups / 20 pairs. In every case there are **0 response-matched cost differences** and 0 predicted class-count mismatches. Lane-2 \(h=2\) tables were reproduced on 3,328 entries with 0 mismatches.
- **Non-frame CA search:** bounded \((2,2)\) and \((1,3)\) searches found no certified pair surviving all conventional invariants and port batteries. Several time/node-capped candidates were later resolved by lane 8's exhaustive spanning-tree party-local basis-permutation certificates: **all 2,184 candidate pairs are party-local basis-permutation equivalent**. Lane-4 bounded search time-limit verdicts were false negatives; port-battery rank separations are frame-dependent. No non-frame CA-rectangle witness was found; abstract non-CA T1/T2 remains non-CA and 3-tangle-separated.

## 6. Constrained tensor contextual rank

Lane 5 (`experiments/context4_tensor/`) established exact trackable cases and minimal strictness witnesses:

- Unrestricted replacement remains \(\min\operatorname{rank} S=\operatorname{rank}(W T|_U)\).
- Exact tractable cases: aligned direct sums (off-block target nonzero ⇒ infeasible; otherwise sum of block ranks); coordinate projection masks `O×I` (feasibility iff target rows/columns satisfy the mask; then min rank = rank(A)); chain MPS full observation min max bond dimension = max cut flattening rank. Exhaustive checks: 1280 unrestricted contexts, 1024 block-diagonal cases (576 compared, 0 mismatches), 20,480 projection masks (0 mismatches).
- Strict constrained witnesses: diagonal/sparse \(2\times2\) unrestricted 1 vs diagonal 2 (72 strict support gaps, all nullity 0); \(3\times3\) free-entry support rank 1 vs 2; block direct-sum infeasible vs rank 2; local/product Bell \(2\times2\) unrestricted 1 vs product min 4 (all 256 pairs checked); CP tensor W-state flattening rank 2 vs CP rank 3 (27 rank-1/378 pairs over GF(2), slice determinant `-α²` over Q/C); MPS bond-dimension 2 vs CP rank 3; Hankel partial-realization observed row rank 1 vs completion rank 2; nonlinear OR observation linear-replacement rank 1 vs invertible replacement 2.
- Source audit: identity-environment constrained tensor rank is tensor rank (NP-complete finite fields/NP-hard Q, Håstad 1990 Thm 1); low-rank matrix completion and minrank are NP-hard (Peeters; Ganian et al. 2018; Chawin–Haviv 2023 Thm 2); QMF/QMC cut bounds can be strict. There is no general contextual tensor price from a wire picture.

## 7. Composition, feedback and well-definedness

Lane 6 (`experiments/context4_composition/`) proved exact full-interface behavior equality is preserved by parallel/cascade composition, delayed feedback, and unique-solution algebraic feedback under explicit Moore/delay/well-defined hypotheses. Arbitrary-replacement costs are invariant under exact E-restricted equality; conservative quotient cost is invariant under full-interface equality; no quotient obstruction exists under full-interface replacement equality. A minimal 2-state region + 2-state feedback witness gives `C_quot=(2,1)` vs `C_arb=(1,0)` with matching external behavior. Ill-defined/non-unique algebraic feedback and observation-difference counterexamples are explicit. Additive state-count and trimmed-component cascade bounds remain false in general; table-bit results are one declared lookup convention.

Source audit confirms feedback is not automatically well-defined: Tripakis et al. 2011 require Moore interfaces; Preoteasa–Tripakis 2016 give least-fixpoint semantics for total functions and associativity under explicit conditions; Reissig–Weber–Rungger 2017 require Moore + condition (Z); Berry constructive semantics allows zero/multiple classical solutions.

## 8. \(h\ge2\) operational benchmark and total accounting

Lane 10 (`experiments/context4_use/`) ran exact finite \(h=2,3\) benchmarks with a strong **minimal task-machine/response-function baseline**:

- Exact match between `C(R|E)` and the minimal task machine in **8,288/8,288** streaming rows and **1,536/1,536** retained-state panel rows.
- Streaming persistent bits: contextual vs uncontextual **2,335 smaller / 5,953 tied / 0 worse**; transition+output bits 2,989/5,299/0; encoder bits 2,656/5,632/0. All-init ring/free sweeps give 0 persistent gains.
- **Total storage negative:** full-state on-the-fly wins `full_description_bits` in **all 8,288/8,288 streaming rows and all 1,536/1,536 mode-panel rows**. Contextual full description is smaller than free in 2,029, tied in 2,599, and larger in 3,660 due to encoder/interface tables. The non-causal raw response table is cheaper than C full description in 792/8,288 restricted-alphabet rows, otherwise larger in 7,494.
- **Sensors:** contextual minimum-sensor gains in 21/1,040 rows, 1,019 ties, 0 losses; affine linear observability matches exact minimum in 65/65 contextual and 97/97 controllability records. Greedy is suboptimal in 19/17 contextual and 9/21 free records.
- **Actuators:** contextual minimum-actuator gains in 179/1,552 rows, 1,373 ties, 0 losses; below full actuation in 1,416; 3,066 brute-force mask checks, 0 errors. Interface table reverses total plan description in 633 tie cases.
- Retained-state/partition: contextual persistent memory uniquely best in 272 panel rows and tied uncontextual in 354, but **never wins total description**; heterogeneous \(h=3\) placement and homogeneous partition \(h=3\) have 0 total-storage minimum improvements over charged interface/floor baselines.

## 9. Source and novelty audit

`sources/round4_findings.md`, `sources/round4_sources.md`, and `sources/round4_claims.tsv` audit the prior art:

- **Response-equality collapse is classical minimal-realization theory:** Moore 1956 Thms 4–5; Kalman 1963 Thms 7–8 and CIME Thm D; Tether 1970 Props. 2–4. No prior exact interface-indexed statement with explicit horizon/initial/observation/replacement semantics and quotient-vs-arbitrary distinction was found; that scope theorem, witnesses, and Lean formalization are the narrow addition.
- **Environment-relative minimization is prior art:** coherent minimization (Ghica–Al-Zobaidi 2012; non-transitive/order-dependent), context-constrained compositional minimization (Graf–Steffen–Lüttgen 1996 Thms 4.1–4.2), modular minimization (Bustan–Grumberg 2001), supervisor control covers (Su–Wonham 2004). Don't-care minimum covers and NP-hardness: Paull–Unger 1959; Pfleeger 1973; Garey–Johnson AL7; definition/initial-state caveats in Reusch–Merzenich 1986 and Abel–Reineke 2015. Partial-transition DFA uniqueness (Valmari–Lehtinen 2008 Lemma 2.3) is a different, well-behaved model.
- **Finite-horizon realization is minimal partial realization** (Tether 1970 Thm 1; uniqueness requires rank stabilization; Kalman 1971 reported).
- **Constrained tensor rank/minrank/matrix completion** is NP-hard (Håstad 1990; Peeters; Ganian et al. 2018; Chawin–Haviv 2023); W-state rank 3 vs flattening 2 is formalized in CSLib.
- **Operational baselines/MDL:** streaming memory lower bound `ceil(log2 k)`, sensor-placement hardness (Dey et al. 2021; Cheng et al. 2024; Zhang et al. 2023/2025 abstracts), two-part MDL `L(M)+L(D|M)` (Rissanen 1978; Grünwald). No prior CA contextual atlas with interface-table accounting found; the Round-3/4 negative total-storage result is a narrow empirical contribution.
- **Terminology collision:** \(C(R\mid E)\) / “contextual computational complexity” are not established terms; “contextual/coherent equivalence” mean different things. Novelty must be claimed only for the exact scope theorem and finite witnesses.

## 10. Required closing summary

**Strongest defensible one-sentence answer:** For any intrinsic behavior-defined replacement class, contextual complexity \(C(R\mid E)\) collapses exactly to classical minimum realization of the environment-restricted response (Moore/Nerode/Hankel/rank), while quotient-of-source complexity can differ only through hidden/partial/don't-care presentation and becomes a minimum-cover/hard problem; genuine context dependence and order reversals exist, but no operational or total-storage advantage survives full interface accounting, and the remaining frontier is amortized shared programs, temporally correlated boundary processes, and hierarchical composition rather than a new scalar invariant.

**Worked example:** A 2-state source can have a 1-state exact replacement for the declared restricted behavior while every quotient of the source has 2 states (Lean `quotient_not_optimal`); the smallest non-partition don't-care witness \(S_3\) has a 2-state closed-cover replacement versus 3-state partitions; a coupled Rule-6 ring block with all states reachable has a 1-bit 2-state replacement versus a 2-bit `[4,3,2]` quotient, with total-storage advantage depending on whether interface lifting/correction tables are charged.

**Most damaging counterexample:** The response-equality collapse itself is the main negative result: identical complete restricted behavior forces identical minimum realization cost. Among finite CA tests, no response-matched cost difference was found at any horizon tested (open/ring \(h=1,2,3\)), every \((2,2)/(1,3)\) non-frame candidate was party-local basis-permutation equivalent, and full-state storage won all 8,288/8,288 streaming rows and 1,536/1,536 retained-state panels once tables were counted. Cut spectra and ordering reversals are explained by conventional output behavior.

**Precise allowed operations:** Explicit finite-state/CA/language model, interface, environment trace language/process, initial sets, horizon, observation map, allowed replacement class (arbitrary, closed cover, quotient-of-source, linear unrestricted vs sparse/local/CP/MPS), and cost unit (persistent bits, transition/output/encoder/interface tables, programs, sensors/actuators). Feedback requires explicit causal/Moore/delay/unique-fixpoint semantics. No static tensor price is identified with causal memory without a proved bridge.

**Next experiment most likely to change the answer:** Evaluate the three remaining economic/structural questions: (1) **amortized realization** \(M_{\mathrm{total}}(n)=M_{\mathrm{program}}+nM_{\mathrm{state}}\) for thousands of shared identical/minimized regions, compiled Boolean circuits and compressed transition tables; (2) **temporally correlated boundary processes** vs per-time alphabet abstractions, measuring how environmental predictability substitutes for internal memory; (3) **hierarchical/grammar-compressed spacetime transducers** supporting evaluation/composition without full expansion, with proofs of size bounds and exact small witnesses. These change the cost model rather than searching for another cut-matched pair.
