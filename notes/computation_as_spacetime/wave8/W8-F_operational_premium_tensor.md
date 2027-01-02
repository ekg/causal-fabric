# Wave-8 W8-F — Operational factorization premium: common-stutter tensor semantics, one-action orbit-short lemma, minimal R=3 peak premium, block orientation cancellation, k≥3 unrestricted optima, cost coefficients

*Wave-8 lane W8-F (research-worker). Read `DIRECTION.md` in full, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/orientation.md`, `WAVE8_BRIEF.md`, W7-D note and lab (`W7-D_operational_premium_asymptotics.md`, `W7_D_operational_premium/`), W6-A, Wave-5 T11 and R12, and the frozen W7-D core. Wrote only this note and `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/`; copied the frozen W7-D core into the new lab as `_w7d_core.py` without modifying any prior file; no commit; no staged files. Finalized under an explicit parent timebox (~10 min at the final consolidation point); bounded explorations not completed are recorded as such.*

**Evidence labels.** **[D]** proof/derivation in this note; **[C]** exact finite computation in the W8-F lab (`experiment.py` → `results.json`; canonical results hash and file SHA-256 in §8; `independent_check.py`, 57 checks, 0 failures; 5 pytest); **[W6A]/[W7D]** preserved baselines; **[B]** bounded diagnostic only; **[O]** open.

---

## 0. Orientation record (`AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Which global compatibility/factorization structure is *forced* in admissible realizations of a local operational behavior, and which resource comparisons are artifacts of a cost presentation? W7-D/R retracted unconditional tensor submultiplicativity and left open: exact tensor multiplicativity/submultiplicativity under synchronized/common-stutter realizations, whether the `(3/14)R`/`(3/7)R` asymptotic ratio can be beaten, and `k≥3`/proper-subset non-inert/cost-model cases. This lane tests these boundaries under the preserved **strict functional-chart semantics** (W7-D/T11 §1/W6-A).
2. **Alternatives and assumptions held open.** Competing explanations: (a) the premium is a genuine factorization obstruction surviving synchronization; (b) it is an artifact of synchronization/realization representation and can fail under common stutter; (c) small residual counts already realize it, or conversely minimal residual count and the `(3/14)R` ratio can be improved; (d) extra (`k≥3`) components or extra action cost terms change the optimum. Assumptions are only the declared finite deterministic class with strict functional-chart semantics; no clock, geometry, metric, dimension, dynamics, quantum or physical claim is installed.
3. **Advance / boundary / failure.** Advance: an exact lexical tensor criterion (`L_S(q)∩L_T(q')≠∅`), a proof that **local-identity common-stutter realizations** are exactly synchronized and give strict/lossless product profiles (multiplicativity of profiles and submultiplicativity of peak/total metrics), a counterexample showing **spec-level common stutter does not force realization-level local stutter** and that the naive product witness then fails, a strict failure of exact multiplicativity even with local stutter (`C₂(2)+e`: `2<4`, `4<9`), an **A=1 orbit-short lossless lemma** (the stronger all-`R` zero-premium claim is **not** established here), an exact **R=3, A=2** spec with positive peak premium (`P_u=2,T_u=4,P_l=3,T_l=4`, `Δ_peak=1, Δ_total=0`) and exhaustive proof that its lossless `(2,2)` profile has zero strict realizations, an exact **orientation-cancellation** theorem for its block composite (`Δ_peak/R→0`, `Δ_total=0`), exact **k≥3 all-shared unrestricted optima** for the R34 block family, and exact per-block cost coefficients `(Δn_total,Δtransitions,Δsupport-incidence)=(3,14,−1)` on certified witnesses. Boundary: **the `(3/14)R`/`(3/7)R` asymptotic ratios are not improved**; several bounded R=4/A=2 searches did not complete or found no candidate before the timebox; global optimality under transition-incidence costs and proper-subset non-inert optima remain `[O]`. Failure would be claiming an improved asymptotic ratio without matching lower/upper bounds, claiming spec-level stutter suffices for tensor synchronization, or treating filter-level profiles as strict realizations.
4. **Avoiding proxy progress.** Counts of checks/tests are audit evidence only. The load is carried by exact quantifiers (the orbit-short A=1 lemma; exact profiles for the R=3 spec and its composite; exact all-`k` unrestricted bounds) and by explicit counterexamples/obstructions.
5. **Unresolved / redirection.** Exact optimal asymptotic peak/total ratio remains open; the R=3 example shows a peak premium at minimal residual count whose block repetition is orientation-cancelled, so unbounded ratio needs either an orientation-breaking block or a larger minimal block (a bounded R=4, A=2 prefilter found none in the sample). Proper-subset non-inert and realization-cost global optima remain `[O]`.

---

## 1. Preserved semantics and notation

All results use exactly the strict functional-chart class of W7-D §1 [W7D] (generalized `k` components, `parts[a]`, supports `X^{(i)}_s`, ready sets `R^{(i)}_s`, guard, refinement, init, exact projection, fibre boxes `E_q=∏_i A^{(i)}_q`, `P_u^peak,T_u,P_l^peak,T_l`). Recall the universal bounds for a realizable `R`-residual spec: `n_0 n_1 ≥ R` (`k=2`), `T_u ≥ ⌈2√R⌉`, `P_u^peak ≥ ⌈√R⌉`, singleton lossless `(R,R)`, and Lemma 4 (tight product `n_0n_1=R` forces losslessness). The W8-F lab reuses a verbatim copy of the frozen W7-D core (`_w7d_core.py`); new code is in `w8f_lib.py`, `experiment.py`, `independent_check.py`, `tests/test_w8f.py`.

---

## 2. Tensor products: exact reachability criterion, common-stutter theorem, counterexamples [D, C]

### 2.1 Exact residual reachability in a tensor spec

Let `S⊗T` be the W7-D product spec on `Q_S×Q_T` with product actions `A_S×A_T`, product masks/steps/outputs. For `q∈Q_S` define the **length set** `L_S(q)={|w| : w∈A_S^* sends q0_S to q}`. Then:

**Theorem T1 (residual reachability criterion) [D].** A residual `(q,q')` is reachable from `(q0_S,q0_T)` in `S⊗T` iff `L_S(q) ∩ L_T(q') ≠ ∅`. Consequently, under strict semantics (every residual must be realised), `S⊗T` is realizable only if the intersection is nonempty for every `(q,q')`; if `S,T` are realizable and all intersections are nonempty, singleton supports give a lossless `(R_SR_T,R_SR_T)` realization.

*Proof.* A product word `w=((a_1,b_1),…,(a_m,b_m))` projects to words of the same length `m`, and the product transition is componentwise deterministic; conversely any two equal-length words `(a_1,…,a_m)`, `(b_1,…,b_m)` are the projections of the product word `(a_1,b_1),…`. Thus reachability of `(q,q')` is exactly equal-length simultaneous reachability; the strict exact-projection axiom then forces every residual to be reachable (singletons otherwise). ∎

*Reading.* The W7-D `S⊗S` empty-fiber counterexample is exactly the failure of `L_S(0)∩L_S(1)`: in that `S`, `L(0)={0,1,…}`? Actually `S` has no identity action and `0` reaches `1` in one step while `1` cannot return to `0`, giving `L(0)={0}`, `L(1)={1,2,…}`; product residual `(0,1)` is unreachable. The length-set criterion gives the clean obstruction and shows tensor is a **partial** operation on strict specs.

### 2.2 Common-stutter realizations and exact synchronization

**Definition [D].** A pair `(W_S,W_T)` of strict realizations of `k=2` all-shared specs is **exactly synchronized** if `R_{S⊗T}=R_S×R_T` (every pair of individually reachable tuples is jointly reachable by a common-length word). It is **locally stuttered** if both specs contain an always-enabled identity action `e` (`e∈m(q)`, `step(q,e)=q` for all `q`) and `δ_i(s,e)=s` on every local state of both realizations (same or independent `e` names; product action `(e_S,e_T)` is an identity).

**Theorem T2 (common-stutter synchronization and profile multiplicativity) [D, C].** Let `W_S,W_T` be strict realizations of realizable `k=2` all-shared specs `S,T` with profiles `(n_0,n_1)`, `(m_0,m_1)`.
1. If `W_S,W_T` are locally stuttered, then `(W_S,W_T)` is exactly synchronized.
2. If `(W_S,W_T)` is exactly synchronized, the product support/transition witness `W_{S⊗T}` is a strict realization of `S⊗T` with **exactly** profile `(n_0m_0,n_1m_1)`; it is lossless iff both factors are lossless, and its fibre loss is
   `L(W_{S⊗T}) = (Σ_q |A^{(0)}_q||A^{(1)}_q|)(Σ_{q'}|A'^{(0)}_{q'}||A'^{(1)}_{q'}|) − (Σ_q|E_q|)(Σ_{q'}|E'_{q'}|)`
   (so lossless iff both factors are lossless).
3. Therefore under exact synchronization the peak and total metrics satisfy
   `max(n_0m_0,n_1m_1) ≤ max(n_0,n_1)max(m_0,m_1)`, `n_0m_0+n_1m_1 ≤ (n_0+n_1)(m_0+m_1)`; if `S,T` admit exactly synchronized optimal witnesses, the corresponding optimal `u_peak,l_peak,T_u,T_l` are submultiplicative (`metric(S⊗T) ≤ metric(S)metric(T)`).

*Proof.* (1) Let `t∈R_S`, `t'∈R_T` be reached by words `u` (length `r`) and `v` (length `s`). Pad `u` with `e_S^{s}` and `v` with `e_T^{r}` (prepend or append); local identity on `e` leaves both tuples unchanged, and the padded words have common length `r+s`; their pairwise product word reaches `(t,t')`. Hence `R_S×R_T⊆R_{S⊗T}`; the reverse inclusion is projection, giving equality. (2) Supports `X⊗Y` are nonempty, distinct, output-constant, cover and contain the initial residual; ready sets factor as `R_i^S(s)×R_i^T(t)` and the product guard factors exactly; refinement is componentwise and the product chart is functional because both factor charts are; exact projection holds by exact synchronization; losslessness and the displayed loss identity follow by factorising `E_{(q,q')}=E_q×E'_{q'}` and `A^{(i)}_{(q,q')}=A^{(i),S}_q×A^{(i),T}_{q'}`. (3) Elementary inequalities. ∎

*Exact checks [C].* The lab checks the `S⊗S` R34 tensor-square witnesses `(9,9)`, `(18,18)`, `(36,9)` from W7-D only through the W7-D regression plus new counterexample checks; for the new counterexamples below it checks exact product pair counts.

### 2.3 Spec-level stutter does not force local stutter — explicit counterexample [D, C]

Let `S` have `Q={0,1}`, actions `a,e` (both full-mask), constant outputs, `q0=0`, `step_a: 0↦1, 1↦1`, `step_e=id`. This spec has an always-enabled identity action `e` at spec level.

- **Bad realization `W_bad` (lossless strict, profile `(2,2)`):** comp0 supports `X_0={0}`, `X_1={0,1}`; comp1 supports `Y_0={0}`, `Y_1={1}`; transitions `δ_0(a): X_0↦X_1, X_1↦X_1`, `δ_0(e): X_0↦X_1` (**not** local identity), `X_1↦X_1`; `δ_1(a):Y_0↦Y_1,Y_1↦Y_1`, `δ_1(e)=id`. This is a valid strict lossless realization (lab: `ok=True`, 3 reachable tuples, join loss 0); `e` is not an identity on comp0 because containment closure only requires `X_0⊆X_1`.
- **Good realization `W_good`:** singleton supports `{0},{1}` in both components, `a:0↦1,1↦1`, `e=id`. Strict lossless profile `(2,2)`, 2 reachable tuples.

The naive product witness `W_bad⊗W_bad` is **rejected** by the strict verifier: product spec `S⊗S` has `R=4`; the product has only 5 reachable pairs instead of `3·3=9`, exact synchronization fails, and exact projection fails (`exact_projection_fail_0_1`, etc.). By contrast `W_good⊗W_good` has 4 pairs `=2·2`, verifies strictly, is lossless and exactly synchronized [C]. Thus the common-stutter hypothesis in Theorem T2 must be on the **chosen realizations** (local identity), not merely on the specs; this closes the remaining ambiguity in W7-D Prop. 3's "spec-level stutter alone does not force local-state identity" remark.

### 2.4 Exact multiplicativity fails even with local stutter [D, C]

Let `C_2(R)+e` be the full-mask constant-map spec on `R` residuals with actions `a_j:q↦j` for all `j` and one full-mask identity `e`. For `R=2`, `P_l^peak=⌈√2⌉=2` and `T_l=⌈2√2⌉=3` by W7-D Theorem 1 (extra identity does not change the lower bound `n_0n_1≥2` or the grid construction, with `e` implemented as identity). `C_2(2)+e` tensor itself has `R=4`, contains constant maps `(a_j,a_{j'})`, and the product of the `(2,1)` and `(1,2)` stutter-grid witnesses is a lossless exactly synchronized `(2,2)` witness (lab verified: 4 pairs, `ok=True`). Hence `P_l^peak(S⊗S)=2`, while `P_l^peak(S)^2=4`; and `T_l(S⊗S)=4<9=T_l(S)^2`. Exact multiplicativity is **false** even in the common-stutter class; only the conditional submultiplicativity inequality of T2(3) survives. (No unconditional tensor lower bound or tensor-power route to a better asymptotic ratio is claimed.)

---

## 3. One-action case: orbit-short lossless lemma, and what is not proved [D, O]

**Lemma A1 (orbit-short) [D].** Let `|A|=1` and let `W` be a strict realization of a residually reachable spec. If `|R_ρ|≤R`, then `W` is lossless. Indeed `ρ` functional and exact support projection force at least one reachable tuple per residual, so `|R_ρ|≥R`; hence `|R_ρ|=R` and `ρ` is a bijection residuals↔reachable tuples. Each fibre `E_q` is then a singleton `{(s_q,t_q)}`, and exactness gives `A_q={s:q∈X_s}={s_q}`, `B_q={t_q}`, so `E_q=A_q×B_q`. This applies in particular when the unique-action residual orbit from `q0` terminates (disabled at its last residual) after covering `Q`, or whenever the local tuple dynamics has no repeated residual with a distinct tuple.

**What is not proved here [O].** The stronger statement "every strict `A=1` realization is lossless" (and hence an all-`R` all-`A=1` zero-premium theorem) is **not** established. In a residual cycle, component local maps `δ_0(·,a),δ_1(·,a)` can have a tuple orbit longer than the residual cycle, so two distinct tuples can share a residual and the box `A_q×B_q` need not be a singleton; the earlier orbit argument does not exclude this. Preserved finite rechecks (W6-A/R12 strict recheck) show premium zero for all `72` feasible `R=3,A=1` specs and the `R=4` grid box (`24` feasible step functions), and the W7-D `R=4,A=1` scan is filter-level only; none of these is an all-`R` theorem. The general `A=1` zero-premium question remains `[O]` and should not be used as a proved boundary.

## 4. Minimal R=3 positive peak premium, exact profiles, and orientation cancellation [D, C]

### 4.1 The spec and exact optima

Let `S_3` be the `k=2`, all-shared, `R=3`, `A=2`, constant-output spec: `Q={0,1,2}`, `masks=(3,3,3)` (both actions enabled everywhere), `step(a_0)=(1,1,0)`, `step(a_1)=(2,1,1)` in row form (`0↦1/0↦2`, `1↦1/1↦1`, `2↦0/2↦1`), `q_0=0` (W8-F `R3_WIN_*`; the six isomorphic winners of the exhaustive R=3,A=2 search are all constant-output variants).

**Theorem R3 [D, C].** For `S_3` under strict semantics:
`P_u^peak=2`, `T_u=4`, `P_l^peak=3`, `T_l=4`; hence `Δ_peak=1`, `Δ_total=0`. The strict profiles include unrestricted `(2,2)` (lossy, 4 reachable pairs, join loss 2) and `(1,3),(3,1),(2,3),(3,2),(3,3)`; there is **no** strict lossless `(2,2)` realization (`0` strict solutions over all 64 valid `(2,2)` support-family pairs), and small `(1,1),(1,2),(2,1)` profiles are impossible by `n_0n_1≥3`.

*Proof.* `n_0n_1≥3` gives `max(n_0,n_1)≥2` and `n_0+n_1≥⌈2√3⌉=4`; the verified unrestricted `(2,2)` witness attains both, so `P_u=2,T_u=4`. For lossless realizations also `max≥2`, `sum≥4`; the only profile with `max=2` and product≥3 is `(2,2)`, and exhaustive enumeration of the 64 valid `(2,2)` support pairs plus all local transition choices (`find_strict`, all transitions exhaustively searched; `target_options` choices small, well below cap) yields zero strict realizations. Thus `P_l≥3`; the verified lossless `(1,3)` witness attains peak 3 and total 4, while `T_l≥T_u=4` forces `T_l=4`. ∎

*Exhaustive check scope [C].* The 64 pairs are all pairs of valid target-closed covers of sizes `(2,2)` for `S_3`; `find_strict` enumerates every transition assignment consistent with containment closure. The lab reports `lossless_22_pairs_checked=64`, `lossless_22_strict_count=0`. This is a finite complete statement for this single spec, not a claim about all R=3,A=2 specs; bounded search found six constant-output specs with this profile and no one-constant/nonconstant-output winner.

*Reading.* Positive peak premium is possible already at `R=3` (W6-A R34 has `R=7`), but **total** premium is zero because both outputs are constant, so the canonical lossless `(1,3)` has total 4 equal to `T_u`. This is a sharp small-instance boundary: peak premium does not require R34's size; total premium does require killing the `(1,R)` lossless channel (which needs nonconstant outputs).

### 4.2 Block composite of `S_3`: exact orientation cancellation [D, C]

**Proposition R3-block [D, C].** Take `m` connector-linked copies of `S_3` (`R=3m`, `A=2m+(m−1)`, block-labelled outputs, connector `c_b` enabled at local 0 and mapping to local 0 of block `b+1`; the W6-A/S_m construction generalized in `build_block_composite`). Then the unrestricted composite has exact `P_u^peak=2m`, `T_u=4m` (attained by `(2,2)` per block; lower bound from per-block block restriction and `n_0^(b)n_1^(b)≥3 ⇒ n_0^(b)+n_1^(b)≥4`), and the lossless composite has exact `T_l=4m` and `P_l^peak=2m+(m mod 2)` (attained by mixing `k=⌈m/2⌉` blocks of `(1,3)` and `m−k` blocks of `(3,1)`; lower bound `T_l≥4m` from the same per-block product bound, and `max(Σn_0,Σn_1)≥⌈(Σn_0+Σn_1)/2⌉=2m` with parity adjustment). Hence
`Δ_peak = m mod 2`, `Δ_total = 0`, so `Δ_peak/R→0` and `Δ_total/R→0` along this family.

*Proof.* Block restriction (the W6-A block-restriction lemma argument, valid verbatim because outputs are block-labelled; every global support is block-local and the connector cancels from the guard except at local 0 where its presence is forced in both ready sets) gives restricted strict realizations of `S_3` in each block. Every realization of `S_3` has `n_0n_1≥3`; summing `n_0+n_1≥4` over blocks gives `T≥4m` for all modes and `max≥2m`. Explicit witnesses attain the stated profiles; `(1,3)` and `(3,1)` are both available because both outputs are constant (support `Q` is output-constant and σ-closed), and orientation mixing is feasible because the connector only needs the unique support containing local 0. The peak formula follows by integer minimisation of `max(3m−2k,m+2k)` over `0≤k≤m`. ∎

*Checks [C].* `experiment.py` verifies both witnesses for `m=1..4` (`u_profile=(2m,2m)`, lossless `(1,3)/(3,1)` mix giving `(1,3),(4,4),(5,7),(8,8)`; all strict, `ok=True`).

*Reading.* A positive single-block peak premium (`Δ_peak=1` at `R=3`) does **not** imply a positive asymptotic ratio: repeating the block lets lossless orientation mixing cancel the peak difference. This explains why the R34 block (`(6,3)/(3,6)` only, no `(1,R)`) gives nonzero asymptotic premium while `S_3` does not, and identifies orientation-breaking (or asymmetric nonconstant outputs) as the structural target for improving `(3/14)R`.

---

## 5. `k≥3` all-shared unrestricted optima for the R34 block family [D, C]

Let `S_m^{(k)}` be the all-shared `k`-component embedding of the W6-A composite family `S_m`: components 0,1 carry R34 blocks, components `2..k−1` have constant outputs and participate in every action (W7-D `embed_add_inert_allshared`).

**Theorem K3 [D, C].** For every `m≥1` and `k≥2` (in particular `k≥3`),
`P_u^peak(S_m^{(k)})=3m`, `T_u(S_m^{(k)})=6m+(k−2)`.

*Proof.* For components 0 and 1, block-local outputs and containment closure force the restricted support family in each block to be a valid target-closed cover of R34; W6-A fact B1 (exhaustive over valid covers) gives `n_0≥3m` and `n_1≥3m` in any unrestricted realization, exactly as in the two-component proof (the guard involving extra components does not enter containment closure). Each extra component has at least one local state, so `n_i≥1` for `i≥2`. Hence `P_u^peak≥max(3m,1)=3m` and `T_u≥6m+(k−2)`. Conversely, extend a strict two-component `S_m` unrestricted witness with one support `Q` per extra component and self-loops on every action (W7-D `extend_witness_with_inert`); because `S_m^{(k)}` is all-shared, the extra support ready set is the full action set `A`, so the `k`-way guard intersection equals the two-component guard at reachable tuples; the supports are constant-output, exact projection is unaffected and boxes gain singleton factors. Profiles `(3m,3m,1,…,1)` attain both bounds. ∎

*Checks [C].* `experiment.py` builds and strictly verifies the extended witnesses for `k=3,4`, `m=1,2`; profiles `[3m,3m,1,…]`, `ok=True`. (Lossless `k≥3` all-shared optima are **not** settled here: B2's guard part can be weakened by extra ready-set intersections, so the two-component lossless lower bound does not automatically project; this remains `[O]`.)

---

## 6. Cost-model coefficients on certified witnesses [D, C]

For the standard W6-A/W7-D witness pairs of R34 and its composite `S_m`, the lab computes exact zero-order cost statistics (transition count = defined local transitions = ready incidences under the declared "defined iff ready" semantics; support incidence = `Σ_iΣ_s|X^{(i)}_s|`):
- R34: unrestricted `(3,3)` has `n_total=6`, `transitions=34`, support incidence `16`; lossless `(6,3)` (and `(3,6)`) has `n_total=9`, `transitions=48`, incidence `15`.
- Composite `S_m` witnesses (`m=1..4` exact): per block difference `lossless − unrestricted` is `(Δn_total, Δtransitions, Δsupport-incidence) = (3, 14, −1)`. (Explicitly `U` transitions `36m−2`, `L` `50m−2`; incidences `16m` vs `15m`.)

**Corollary (linear cost comparison on the certified pair) [D, C].** For any additive realization cost `C = α n_total + β·transitions + γ·support_incidence` (fixed spec; spec-level terms cancel), the certified S_m lossless witness is more expensive than the certified unrestricted witness iff `3α + 14β − γ > 0`, and cheaper iff `<0`. State counting (`α>0,β=γ=0`) and transition counting (`β>0`) give positive premium; support-incidence counting (`γ>0`) reverses the sign when `γ>3α+14β`. *This is an exact comparison of the certified witness pair, not a claim about global minima under those costs*; W7-D's M_inc sign reversal is likewise a certified-witness comparison. Global `M_inc`/transition-cost optima over all strict realizations remain `[O]`.

*Reading.* The "operational factorization premium" is a comparison of realizations under a declared cost, not an intrinsic scalar; transition-count costs behave like state costs (positive sign) on the R34/S_m witnesses, while support-incidence costs reverse the sign. This sharpens W7-D §5 with a second positive cost direction and an exact threshold surface.

---

## 7. Literature / prior-art check and limits

**External check (search-result and primary abstract level).** One `web_search` pass (3 queries) and one `fetch_content` read of the arXiv abstract [1] were performed in the final timebox. The biclique-partition/fractional-rank literature is the closest external neighbor to lossless box decompositions: the primary abstract of Karrenbauer and coauthors [1] reports that the **fractional** biclique partition number is not multiplicative under Kronecker product for the Domino graph, while explicitly leaving open whether the ordinary binary rank/biclique partition number is multiplicative under Kronecker product; it also notes the fractional biclique cover number is a lower bound at least as good as the fooling-set bound. Search results (not primary-read) also pointed to standard rectangle-cover tensor upper bounds `rc(M⊗N)≤rc(M)rc(N)` and to tensor-power fooling-set bounds [2]. These external results concern static matrix/rectangle partitions, not our strict functional-chart operational realizations (guard/readiness/deterministic local transitions/exact projection); no novelty or priority claim is made for the repository-specific semantics, and external multiplicativity questions are not imported as theorems. Exact primary-source locators: [1] arXiv:2502.06730 (abstract page fetched; title, abstract, authors/submission history; open question quoted above); [2] arXiv:0708.1174 (search-result-level only, not fetched). No other external claim is used.

**Bounded / incomplete explorations (recorded honestly).**
- Exhaustive `R=3, A=2` scan (all `1632` reachable step maps × `25` output-partition pairs = `40,800` valid specs, `2.5 s`): positive peak premium with `P_u=2< P_l=3` occurs only in six isomorphic constant-output specs; no one-constant-output/nonconstant-output winner (`R=4+` evidence not extrapolated). This scan is **bounded to R=3,A=2**; no all-parameter claim.
- `R=4, A=1`: the W7-D filter histogram is filter-level only; under strict semantics W6-A/R12 finite boxes give premium zero for `R=3,A=1` (72 feasible specs) and the `R=4` grid box (24 feasible maps). No all-`R` `A=1` theorem is proved here (see §3 gap); the W7-D `R=4` scan is not used as a theorem.
- A deterministic `R=4, A=2` random sample (`300` reachable maps × candidate constant/nonconstant partitions) found no candidate satisfying the `cmin_1=3`/no-lossless-`n_1≤3` prefilter; not exhaustive, so this is a bounded diagnostic only.
- An attempt to improve the R34 block by adding a constant-target auxiliary action on a residual subset `E` (to kill lossless profiles while preserving the `(3,3)` unrestricted witness) timed out while enumerating valid-family pairs; not completed, no conclusion. The dominant open target remains an orientation-breaking block or a proven larger lower bound.

**Residual risks.** (1) The R=3 winner's exact optima are proved by exhaustive finite search for that spec only. (2) Theorem K3 is unrestricted-mode only; lossless `k≥3` all-shared optima remain open. (3) Tensor submultiplicativity remains conditional on exact synchronization; tensor exact optima and any tensor-power ratio route are open. (4) Cost coefficients compare certified witnesses, not global cost minima. (5) External literature was primary-read only at abstract level (one arXiv record); no novelty claim. (6) No improvement of the `(3/14)R`/`(3/7)R` asymptotic ratios is achieved; the theoretical upper bounds `Δ_peak≤R−⌈√R⌉`, `Δ_total≤2R−⌈2√R⌉` remain.

---

## 8. Files, commands, validation

**New files (only):**
- `notes/computation_as_spacetime/wave8/W8-F_operational_premium_tensor.md` (this note)
- `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/_w7d_core.py` (verbatim copy of frozen W7-D core; prior file unchanged)
- `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/w8f_lib.py`
- `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/experiment.py`
- `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/independent_check.py`
- `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/tests/test_w8f.py`
- `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/README.md`
- `experiments/computation_as_spacetime/wave8/W8_F_operational_premium/results.json` (generated by `experiment.py`)

**Commands run (repo root, explicit timeouts):**
- `timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_F_operational_premium/experiment.py` → `{"all_checks_ok": true, "sha256": "19cb10e6ef9f659914e004074f0738e06bba185e7023c374b255d934a916fd81", "bytes": 8948}`; the printed `sha256` is the canonical hash excluding the hash field, while the written `results.json` file hash is `8786e417b3b8a101e7b465eb79ac8fc04fc8d47dff246e0b358aab22bb473332` (`8948` bytes).
- `timeout 120 python3 experiments/computation_as_spacetime/wave8/W8_F_operational_premium/independent_check.py` → `{"ok": true, "checks": 57, "failures": []}`.
- `timeout 120 python3 -m pytest -q experiments/computation_as_spacetime/wave8/W8_F_operational_premium/tests/ -p no:cacheprovider` → `5 passed in 0.11s`.
- `git diff --cached --name-only` → empty (no staged files).

**Unresolved items:** exact optimal asymptotic peak/total ratio (currently `[3/14,1]` and `[3/7,2]`); existence of an orientation-breaking positive-premium block or asymptotic improvement; exact lossless `k≥3` all-shared optima; proper-subset non-inert optima and classification; global realization-cost optima under transition/incidence costs; exact tensor optima and unconditional tensor-power lower bounds; full bounded `R=4, A=2` scan. The overall program is not completed.
