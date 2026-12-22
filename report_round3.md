# Round 3 — Contextual computational complexity \(C(R\mid E)\)

**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted. External theorems and preprint claims are identified in `sources.md` and `sources/round3_*`.

## 1. What was asked

For a region \(R\) embedded in an environment/context \(E\), define the minimum realization of \(R\) preserving its behavior within \(E\),

\[
C(R\mid E),
\]

and determine how it changes with environment, composition, feedback, and observation restriction. Keep **structure**, **cost**, and **operational use** separate; prove any bridge; compare with strong inexpensive baselines; audit novelty.

## 2. The central result: a task-relative collapse, not a new structural invariant

The exact deterministic finite-state contextual quotient is **relative Moore/Myhill–Nerode minimization** under the declared interface, observation, input restrictions, initial sets, and horizon. Lane 9 proved the linear/horizon specialization:

- At layer \(t\), contextual quotient classes are cosets of
  \[
  R_t\cap\ker(W_{\ge t}H_{T-t}),
  \]
  with class count \(2^{r_t}\), where
  \[
  r_t=\operatorname{rank}\!\left(W_{\ge t}H_{T-t}\big|_{R_t}\right),
  \]
  and persistent bits \(\max_t r_t\). This is the contextual Hankel rank; exact deterministic replacements need at least \(2^{r_t}\) states and the linear quotient attains it.
- Under full inputs, injective observation on the observed image, full initial set, and stabilized horizon, this reduces to ordinary observability/Hankel rank.
- For an unrestricted linear replacement \(S\) satisfying \(W S|_U=W T|_U\),
  \[
  \min\operatorname{rank}(S)=\operatorname{rank}(W T|_U).
  \]
  This was proved by lane 3/9, exhaustively checked in 1280 GF(2) cases, and formalized in Lean under explicit factorization hypotheses. Under diagonal/block/local sparsity, or for local/CP tensor preimages, the formula can fail and the problem becomes minrank/matrix completion/partial realization; a W-state has tensor rank 3 versus flattening rank 2, and a Bell-vector local obstruction has flattening rank 1 versus product minimum 4.

**Collapse consequence.** If two regions have identical \(E\)-restricted external behavior over all allowed interactions, they have the same minimal contextual realization cost. Therefore, whenever two cut-identical regions have different \(C(R\mid E)\) under the same \(E\), their **environment-restricted behavior differs**; the full behavior is already a sufficient baseline. \(C(R\mid E)\) is a task-relative cost of the restricted behavior, not a frame-invariant structural property independent of \(E\).

## 3. Where genuine contextual phenomena remain

Context dependence is real once the allowed operations/context are specified, but it is bounded:

- **Arbitrary replacement versus quotient.** Lane 1 separated \(C_{\mathrm{arb}}(R\mid E)\) (any replacement with the same interface) from \(C_{\mathrm{quot}}(R\mid E)\) (a quotient of \(R\)): \(C_{\mathrm{arb}}\le C_{\mathrm{quot}}\). A parity fixture has ordinary minimal machine 4 states/2 bits, \(C_{\mathrm{arb}}=1\) bit, \(C_{\mathrm{quot}}=2\) bits, with an explicit non-quotient 2-state replacement. A toggle fixture has \(C_{\mathrm{arb}}=0\) bits while ordinary minimization, observability rank, quotient, and profile all give 1 bit.
- **Sanity limits:** an empty observation gives one class and 0 persistent bits; a fully distinguishing context recovers the ordinary minimal machine.
- **Don't-cares/partial observation** break unique quotient optimality generally. Source audit: Paull–Unger/Pfleeger/Su–Wonham show minimum closed-cover minimization can be non-unique and NP-hard; partial-transition DFAs are the well-behaved exception (Valmari–Lehtinen). Our exact partial-state solver uses a declared finite-horizon partition DP; this is not a universal quotient theorem.
- **Monotonicity is conditional.** Under nested open-loop/refinement contexts it holds (16,800 checked pairs, 0 failures; lane 1/5 prove restricted versions). It is refuted by non-nested initial sets and feedback environments whose dynamics react to the refined observation (classes 4→3); lane 1 and lane 5 found strict feedback witnesses and counterexamples to additive state-count and trimmed-component cascade bounds.
- **Feedback can hide, raise, or lower cost.** Lane 5: composition hiding makes a cascade cost \((1,0)\) bits although components cost \((2,1)\) each; feedback can raise \(C=(1,0)\to(2,1)\) and lower \(C=(4,2)\to(2,1)\) at equal raw environment size. Parallel bit-additive bound holds; additive state-count bound fails (6>2+3). Full sibling-context cascade bound holds; the trimmed-component version fails (3>2·1).

## 4. Contextual CA atlas: exact finite witnesses and their limits

Lane 2 built an exact small-case atlas for open blocks, closed rings, boundary alphabets, observation restrictions, homogeneous/heterogeneous periodic embeddings, feedback environments, and held-out rules/sizes.

**Rule 90 closed vs open.** Closed-ring parity \(P(x)=\operatorname{parity}(x)\) is an exact quotient for \(N=3,\dots,6\) with class counts `[2,1]` (1 persistent bit at \(N=3,h=1\)). Open \(w=3,h=1\) with free boundary and trace+final gives `[8,8]` (3 bits); all 12/12 same-parity pairs are separated (witness \(x=0,y=3,b=0\): trace 0 vs 2, final 0 vs 7). Observation restriction recovers compression (`parity_trace+parity_final` gives `[2,2]`, 1 bit), while fixed zero boundary gives `[8,4]` and terminal-state variants give 3→0 bits under fixed boundary. Interface coarsening/periodic closure can restore compression; the quotient is a property of the declared environment/observation.

**Same individual cuts, different contextual cost (adversarial follow-up).** The independent follow-up verified 468 pairs with some contextual cost difference across the 53 open collision groups (596 pairs) and 2200 across the 15 ring groups (3328 pairs), but **no pair with equal full initial-state-indexed output response distribution / labeled zero-boundary map had a cost difference** (`joint_output_equal_but_cost_diff=[]`, `zero_labeled_map_survivors=[]`, ring survivors `[]`). Under marginal summaries, 30 zero-only and 10 zero+free-summary pairs differed; the 4 symmetric-context survivors (`30/135`, `86/149`, `106/169`, `120/225`) differ only in class count `[3,3]` vs `[4,3]` with the same persistent bits `2`, and **0 symmetric persistent-bit survivors** remain once zero+free summaries match. Remaining marginal persistent-bit pairs (e.g. `57/108`, `18/132`, `123/237`) have different fixed-boundary maps, response supports, or zero/free histograms; ring survivors differ only in class count `7` vs `8` at the same 3 bits. The headline witnesses are explained by conventional output baselines:

- Rules **90 vs 150** at \(w=2,h=1\) have identical exact 7-cut ranks/Gram charpolys, both affine, both \(g=2\), identical free MPO profile `[2,4,8,16,8,4,2]` and time-cut ranks `[4,4]`. Under zero-boundary final-only, Rule 90 has \(C=2\) bits (`[4,4]`) and Rule 150 has \(C=1\) bit (`[2,2]`). However, their zero-boundary output maps already differ: Rule 90 is the swap (image 4, entropy 2 bits), Rule 150 has rank-1 image (image 2, entropy 1 bit). Thus a strong conventional output baseline explains this witness; it confirms that individual cuts are insufficient, not that \(C\) beats output behavior.
- Rule **102 vs 170** on the closed \(N=3\) ring share party cuts `[4,4,4]`, flat charpoly, \(g=0,e=(1,1,1)\), and MPO max bond 4; closed-ring final-full \(C\) is 2 vs 3 bits. Their output images/entropies already differ (4/2 bits vs 8/3 bits), so this is likewise not beyond output behavior.
- Negative result: under the same default trace+final observation at \(w=2,h=1\), no full-7-cut collision pair had a persistent-bit difference; differences appeared only in later-layer class counts or under observation restriction.

**Ordering reversals.** Rules 80 and 95 swap persistent bits under zero vs fixed \(L=0,R=1\) boundary (`alpha_0` 3 vs 2; `alpha_1` 2 vs 3) with default trace+final observation; 24 reversals over 6 environment pairs across all 15 boundary alphabets. The follow-up shows this is exactly the reversal of full fixed-boundary output image size/entropy (b0 image 4 vs 2; b1 image 2 vs 4). Observation restriction reverses 90 vs 170, exactly the output-baseline reversal (zero-boundary image 4 vs 2 under final-only; observed parity-pair support 2 vs 4 under parity trace+final). Lane 4's 1/127 reversal is explained by endpoint image sizes (4 vs 1 fixed0; 1 vs 4 fixed3) and Rule 127 is the bit-complement dual of Rule 1 under boundary complement. Lane 1/5 found minimal 2-state finite-state reversals; lane 5 exhaustively found 2304 strict reversal pairs among 2-state binary Mealy machines. These establish that no universal rule ordering exists across environments, but the audited CA reversals are conventional output-behavior reversals rather than evidence for a new invariant.

**Interface/table accounting matters.** Lane 2: 181/1316 curated entries save persistent bits versus full state, but 902/1316 total quotient description bits including encoder exceed the full-state table. Lane 5: a \(\tilde c=2\) coarse replacement looks cheaper at runtime (19 vs 60 table bits) but after encoder/interface maps becomes 23 or 79 vs 60, flipping the verdict. Lane 4 similarly reports persistent/grouped-sensor/intervention costs separately from interface/preprocessing tables.

## 5. Tensor/linear context and CA-rectangle witness search

Lane 3 proved the unrestricted linear context rank theorem, gave strict diagonal-sparsity and local-tensor counterexamples, and searched actual open CA rectangles:

- The smallest `(1,1)` pair (1,2) has equal all-7 exact spectra and all 31 port cuts but differs under zero environment; an explicit party-local basis permutation maps the isolated tensors, so it is a frame artifact.
- `(1,2)` pair (22,26) has equal all-7 spectra and all 511 port-cut ranks, same weight/image/AGL/slice invariants and equal composite cut profiles, but differs in coupled behavior under all closures and 5 neighbors; however an explicit party-local basis permutation maps the isolated tensors (frame alignment).
- `(1,2)` pair (5,6) has equal 7-cut spectra and different coupled cut profiles under zero environment and neighbors 0/204, but 122/511 port cuts separate them and a local basis permutation maps the isolated tensors.
- `(2,1)` pair (7,11) has equal 7-cut ranks but different exact spectra and is not party-basis-permutation equivalent; local GL/SLOCC separation is unresolved.
- Exhaustive exact-spectrum classes at `(1,1)` (2908 pairs) and `(2,1)` (596 pairs) were all party-local basis-permutation equivalent. **No certified non-frame CA-rectangle pair was found** in the tiny searched domain. The abstract non-CA T1/T2 witness remains the certified SLOCC-separated reference (W vs GHZ; composite AD rank 3 vs 4), but 3-tangle already separates it and the separation depends on the parity neighbor and port choice.

## 6. Operational benchmark (held-out, exact small sizes)

Lane 10 ran 36 exhaustive 256-rule streaming sweeps, 3 sensor-placement sweeps, and 4 retained-state/partition panels, with 9,834 exact quotient builds and full verification:

- **Streaming memory:** contextual quotient is never worse than uncontextual persistent bits; affine rules collapse exactly to contextual linear observability rank in all 576 rule-sweep configurations. Gains appear in subsets (e.g. 86/256 for one ring sweep, 203/256 for another) but are 0/256 for all-init \(w=2,3\) ring sweeps. Extra observation/environment state (`ring1_all`) includes environment bits and is not region-only.
- **Sensor placement:** contextual gains in 18/256, 0/256, 4/256 across three finite sweeps, with 0 losses; greedy fails for 2/256 rules in one sweep; trajectory preprocessing is cheaper than full observation in 256/256 cases.
- **Retained state / partition:** contextual persistent memory can beat uncontextual/full, but **full-state on-the-fly wins total stored bits once tables are counted in all four panels (256/256 each)**. Heterogeneous placement gains (2/80 and 3/80 cases) vanish under 120-bit interface tables; homogeneous strict block-region regret appears in only 2/128 cases (4 bits total), and interface totals favor free/uncontextual.
- **Conservatism:** the exact paired-state quotient is strictly smaller than the conservative robust layer-alphabet quotient in 152/256 final-interior cases; no difference when final interior is omitted. All sizes are finite (`w<=3,h<=3,N<=6`); no asymptotic claim.
- Static cut profiles, \(g\), and MPO are \(E\)-independent and do not determine \(C\) or sensor cost, but the operational gains are sporadic and disappear under full interface/storage accounting.

## 7. Novelty and source audit

`sources/round3_findings.md` and `sources/round3_sources.md` audit the primary literature:

- **Already known/repackaging:** finite-state exact quotient = relative Moore/Myhill–Nerode minimization (Moore 1956 Thms 4–5; Nerode 1958); don't-care minimization as minimum closed cover/NP-hard (Paull–Unger; Pfleeger; Su–Wonham); partial-transition DFA uniqueness (Valmari–Lehtinen); interface automata as environment assumptions (de Alfaro–Henzinger); linear minimal realization/Hankel/partial realization (Kalman; Ho–Kalman; Tether; Kalman 1971) and restricted-input rank; tensor restriction/asymptotic rank and index-coding minrank; CA coarse-graining/intrinsic universality/MPO baseline; causal states minimizing \(H[R]\), not state count (Shalizi–Crutchfield); cybernetic capacity/mapping theorems (Ashby; Conant–Ashby).
- **No standard prior definition of \(C(R\mid E)\) was found**, and the phrase “contextual complexity” collides with unrelated uses. Search-based absence is not proof of novelty.
- **Plausibly new narrow items:** explicit interface/environment theorem distinguishing quotient from arbitrary replacement, composition/feedback inequalities and counterexamples, minimal ordering-reversal witnesses, exact CA context atlas with held-out rules/baselines, and Lean formalization. These are application/formalization contributions, not a new classical resource theory.
- **Lean:** `proofs/lean/Contextual.lean` formalizes finite residual equivalence/quotient realization/lower bound under suffix/transition closure, refinement monotonicity, and linear rank factorization lower/attainment under explicit section/retraction. 60 theorem names check with no `sorryAx`; only core Lean. Scope limits are explicit (class count is state count, not bits; no Gaussian-elimination/SVD equality; split existence not formalized).

## 8. What follows, what fails, and next target

**Classical/established:** exact finite-state residual minimization; linear Hankel/observability realization and restricted-input rank; unrestricted linear contextual rank \(\operatorname{rank}(W T|_U)\); monotonicity under nested refinement; product bit-additive bounds; runtime/accounting tradeoffs.

**Round-3 finite exact findings:** Rule 90 closed parity vs open trace+final; same-cut witnesses 90/150 and 102/170 (explained by output baselines); ordering reversals 80/95, 90/170, 170/240, 1/127; 2-state minimal reversals; interface-accounting flips; no certified non-frame CA-rectangle pair; operational gains sporadic and erased by table accounting.

**Refuted/limited hypotheses:** individual cut spectra determine \(C(R\mid E)\); closed-ring Rule 90 parity survives open trace+final coupling; GF(2) linear block observability equals contextual bits in all coupled state-dependent contexts (5 mismatches); universal monotonicity under arbitrary feedback/initial sets; additive state-count and trimmed-component cascade bounds; any extensive operational advantage from \(C\) over full-state/observability baselines.

**Next experiment most likely to change the answer:** find a cut-matched pair with identical declared party cuts **and identical full environment-restricted behavior/strong baseline summaries** whose minimal realizations differ (impossible for exact deterministic equivalence, so the target must expose a genuinely coarser replacement/approximation class or a non-quotient/partial-observation cover), or prove a collapse theorem showing all claimed contextual gains are task-relative minimization plus interface cost. In parallel, test larger-party CA rectangles at `(2,2)/(1,3)` for a non-frame SLOCC/GL separation.

## 9. Required closing summary

**Strongest defensible one-sentence answer:** Contextual complexity \(C(R\mid E)\) is real as task-relative state realization, but in the deterministic finite-state, linear, and unrestricted tensor models it collapses to relative minimization/observability/Hankel/rank; genuine context dependence is created by declared observation, input, feedback, or partial-replacement restrictions, where it yields real ordering reversals but no demonstrated operational advantage beyond task-specific minimization once interface and storage costs are counted.

**Worked example:** Rule 90 on a closed 3-ring has a 1-bit parity quotient; open the block with free boundary and trace+final observation and the exact quotient rises to 3 bits (all same-parity states separated); restrict observation to parity trace+final and it drops back to 1 bit. The environment/observation, not the rule alone, determines the cost.

**Most damaging counterexample:** The claimed cut-matched CA witnesses and ordering reversals are already separated by output behavior: Rule 90 vs 150 at \(w=2,h=1\) have identical 7-cut spectra but output image 4 vs 2/entropy 2 vs 1 bits, exactly matching the contextual 2 vs 1 bits; Rule 102 vs 170 likewise have output image 4 vs 8/entropy 2 vs 3; 80/95 is exactly the fixed-boundary output-image reversal (4/2 vs 2/4); lane-4's 1/127 is bit-complement duality plus endpoint-image swap. Across all 596 open cut-collision pairs, no pair with equal full labeled output response survives. The finite-state exact quotient is relative Myhill–Nerode minimization; linear contexts are restricted Hankel/observability rank; and lane 10 found full-state table storage wins in all 256/256 retained-state sweeps. Thus the port/behavior baseline, not a new invariant, explains the separation.

**Precise allowed operations:** declared finite-state transducer/environment coupling with explicit interface, initial sets, horizon, observation map, and allowed replacement class (quotient of \(R\) vs arbitrary machine vs linear/sparse/local tensor preimage); all costs counted in stated units (persistent bits, transitions, encoder/interface tables, grouped traces, interventions). Static tensor rank/price claims are separate and not used as causal bounds.

**Next experiment most likely to change the answer:** a certified non-frame CA-rectangle or partial-observation witness where two blocks have identical declared cuts **and identical complete context-restricted behavior up to the allowed replacement class**, yet their minimal realizations under partial observation/don't-care cover differ in a way not captured by output behavior and not erased by interface tables; alternatively, prove the corresponding collapse/no-go theorem.
