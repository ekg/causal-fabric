# Wave-5 T11 — Operationalizing the factorization premium in the deterministic all-shared-action transition/mask class

*Wave-5 theory lane T11 (research-worker). Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `wave5/WAVE5_BRIEF.md`, Wave-4 `SYNTHESIS_WAVE4.md` §7,14, `T8`, `R8`, and the committed Round-34 code/data (`experiments/round26_round32/round33/round34/core.py`, `data/results.json`). Timeboxed pass; one file written; no commit; no other edits.*

**Labels.** **[D]** definition/derivation/proof in this note; **[R34]** inherited from the committed Round-34 lab (`results.json`); **[W4]** inherited from Wave-4 T8/R8; **[O]** unresolved.

---

## 0. Orientation record (AGENTS.md / DIRECTION.md)

1. **Conceptual question.** Whether the static factorization/join-loss premium (T8/R8) survives when the observable is an *operational* deterministic transition/mask table rather than a static relation — i.e. whether the compatibility obstruction is a property of declared local computational structure, not of a chosen static presentation.
2. **Alternatives and assumptions.** (a) The operational premium is unbounded; (b) it is identically `0`; (c) it is finite and bounded but strictly positive somewhere. Assumptions are explicit and minimal: finite residual set `Q`, finite shared action alphabet `A`, deterministic partial residual transitions, componentwise masks, local output labels, **all-shared action support** `parts[a]={0,1} ∀a`, synchronous product of two deterministic local automata, reachable residual graph. No clock, metric, dimension, dynamics or physical claim.
3. **Advance / boundary / failure.** Advance: an exact characterisation of lossless operational realizations (Lemma 2), an exact finiteness bound (Lemma 3: premium `≤ R−√R`, so it can never diverge to `∞` for fixed `R`), a tight-pairing lemma (Lemma 4), and two exact zero-premium classes (Theorems A, B) pinned by closure. Boundary: an unbounded operational family is **not** constructed; the obstruction is located precisely in "lossy compression `n0n1>R` with supports not forced by transition closure". Failure: claiming an unbounded operational premium from the T8/R8 *static* family, or presenting the zero classes as closing the general question.
4. **No proxy progress.** The load is carried by the exact characterisations and the two forced-profile theorems, not by layout counts.
5. **Unresolved.** Whether an unbounded operational family exists (route in §5), and the exact Pareto set in the general class.

---

## 1. Declared class (reconstruction of the Round-34 operational model)

**Spec [D, matching R34 code].** A *deterministic all-shared-action transition/mask spec* is `S = (Q, A, q0, m, o, step)` with `Q` finite residuals, `A` finite actions, `q0 ∈ Q`, `m : Q → 2^A` the availability mask, `o : Q → O0 × O1` local outputs, and `step : {(q,a) : a ∈ m(q)} → Q` deterministic. Define `M_a := {q : a ∈ m(q)}` and `R := |Q|`. Assume every residual is reachable from `q0`.

**Realization [D].** A realization of profile `(n0,n1)` is two finite deterministic partial automata `M_i = (S_i, δ_i, out_i)` (`i=0,1`, `|S_i| = n_i`), a set `R_ρ ⊆ S0 × S1` of reachable pairs, and a **functional chart map** `ρ : R_ρ → Q` with:

- **(r-support)** `ρ(s,t) ∈ X_s ∩ Y_t`, where `X_s := {q : ∃t (ρ(s,t)=q)}` and `Y_t := {q : ∃s (ρ(s,t)=q)}` (exact supports);
- **(r-readiness)** `δ_i(s,a)` is defined iff `a ∈ ⋃_{q∈X_s} m(q) =: R_s` (resp. `R_t = ⋃_{q∈Y_t} m(q)`); write `σ_a(X) := {step(q,a) : q ∈ X ∩ M_a}`;
- **(r-guard)** for every reachable `(s,t)` with `ρ(s,t)=q`: `R_s ∩ R_t = m(q)`;
- **(r-refinement)** if `(s,t)` is at `q` and `a ∈ m(q)` then `δ_0(s,a), δ_1(t,a)` are both defined, `(δ_0(s,a), δ_1(t,a)) ∈ R_ρ` and `ρ(δ_0(s,a),δ_1(t,a)) = step(q,a)`;
- **(r-init)** some `(s0,t0) ∈ R_ρ` at `q0`;
- **(r-exact)** each `X_s` equals the set of residuals actually realized by pairs using `s`.

Since actions are all-shared, **the same map `σ_a` governs the successor support on both sides**; the support families `F_0 = {X_s}`, `F_1 = {Y_t}` are therefore `σ`-closed (`σ_a(X_s) ∈ F_i ∪ {∅}`) and `R_s = ⋃_{q∈X_s} m(q)`.

**Fibers, join loss, lossless [D, W4].** `E_q := ρ^{-1}(q)`, `A_q := π_1 E_q`, `B_q := π_2 E_q`; the **operational join loss** is
`L(ρ) := Σ_{q∈Q} (|A_q||B_q| − |E_q|) = Σ_{x ∈ U}(mult(x)−1) + |U \ R_ρ|`, `U := ⋃_q A_q×B_q`,
the finite identity of T8 Theorem 1 verbatim, with `R_ρ` in place of the static relation. `ρ` is **lossless** iff `E_q = A_q×B_q` for every `q`. Write `(n0,n1) ⊨ S` for a realization, `P_u(S)`/`P_l(S)` for minimal peak `max(n0,n1)` over all / over lossless realizations, and **operational peak premium** `Δ(S) := P_l(S) − P_u(S)`, total premium `T(S) := T_l(S) − T_u(S)`.

---

## 2. Structural lemmas

**Lemma 1 (σ-closure; [D]).** In every realization, `X_{δ_i(s,a)} = σ_a(X_s)` and `Y_{δ_i(t,a)} = σ_a(Y_t)` whenever `a ∈ R_s` (else undefined). Hence `F_0, F_1` are closed under `X ↦ X ∩ M_a` composed with `step(·,a)`, and `R_s = ⋃_{q∈X_s} m(q)` is forced, not chosen.

*Proof.* (r-exact) + (r-readiness) + (r-refinement): the residuals realized by `δ_i(s,a)` are exactly `{step(q,a) : q ∈ X_s, a ∈ m(q)} = σ_a(X_s)`. ∎

**Lemma 2 (lossless characterisation; [D]).** A realization is lossless iff:
(L1) `|X_s ∩ Y_t| ≤ 1` for all `s ∈ S0, t ∈ S1`;
(L2) every pair with `X_s ∩ Y_t = {q}` is in `R_ρ` with `ρ(s,t) = q`;
(L3) `σ`-closure (Lemma 1);
(L4) guard correlation on *all* compatible pairs: `R_s ∩ R_t = m(q)` for all `(s,t)` at `q`.
Conversely any support system `(F_0,F_1)` on `Q` satisfying (L1), (L3), (L4) and covering `Q`, with `R_ρ := {(s,t) : X_s ∩ Y_t ≠ ∅}` and `ρ(s,t)` the unique intersection point, and local transitions induced by `σ_a`, is a lossless realization.

*Proof.* (⇒) `E_q = A_q×B_q` gives `|X_s∩Y_t| ≥ 2 ⇒ (s,t)` would lie in two fibers: contradiction with `ρ` functional; `A_q×B_q ⊆ R_ρ` by box equality, giving (L2); (L3),(L4) by Lemma 1 and (r-guard). (⇐) each fiber `E_q = {(s,t) : q ∈ X_s∩Y_t} = A_q×B_q` by (L1) and the definition of `A_q,B_q`. ∎

**Lemma 3 (finiteness bound; [D]).** For every spec with `R` residuals all reachable, the *canonical per-residual realization* — `S_i = Q`, `X_q = {q}`, `δ_i(q,a) = step(q,a)` for `a ∈ m(q)`, `out_i(q) = o_i(q)` — is **lossless** with profile `(R,R)`. Consequently `P_l(S) ≤ R`, `T_l(S) ≤ 2R`. Since every residual needs a pair and `ρ` is functional, `n0 n1 ≥ R`, so `P_u ≥ ⌈√R⌉`, `T_u ≥ 2⌈√R⌉`. Hence
`0`-ok bounds: `Δ(S) ≤ R − ⌈√R⌉`, `T(S) ≤ 2R − 2⌈√R⌉`. **The operational premium can never equal `+∞` for finite `R`; it is unbounded only if a family drives `R→∞`.**

*Proof.* (L1)–(L4) hold for singletons: `|{q}∩{q'}| ≤ 1`, `R_q = m(q)`, `σ_a({q}) = {step(q,a)}`. ∎

**Lemma 4 (tight pairing is lossless; [D]).** If an unrestricted realization attains `n0 n1 = R`, it is lossless (`L(ρ) = 0`). Hence `Δ(S) > 0` requires every unrestricted optimum to satisfy `n0 n1 ≥ R+1`, i.e. at least one residual realized by `≥ 2` pairs or one redundant pair.

*Proof.* `n0 n1 = R` with `R` nonempty fibers forces `R_ρ = S0 × S1` and `ρ` bijective; then `X_s ∩ Y_t = {ρ(s,t)}` = singleton, so (L1) holds, and `E_q = {ρ^{-1}(q)} = A_q×B_q`. ∎

---

## 3. Two exact zero-premium classes (sharp boundaries)

**Theorem A (trivial-transition / full-mask class: `Δ(S) ≡ 0`). [D]** If `m(q) = A` for all `q` and `step(q,a) = q` for all `q,a`, then every realization is automatically guard-correct, `σ`-closure is vacuous (`σ_a(X) = X`), the reachable pairs form a grid `/` any surjection `ρ : P ↠ Q` on a reachable pair set `P ⊆ S0×S1` extends to a realization, and
`P_u(S) = P_l(S) = min{p+q : pq ≥ R} = 2⌈√R⌉`; `T_u(S) = T_l(S) = min{p+q: pq ≥ R}` as well, so `Δ(S) = T(S) = 0` for **every** spec in this class.

*Proof.* Full masks make `R_s = A` for every `s` with `X_s ≠ ∅`, so (r-guard) reads `A = A`; `step = id` makes every transition table the identity, so `σ_a = id`. A lossless realization is obtained by taking `p×q = R` cells (or `≥ R` cells) with a singleton rectangular partition, giving `P_l ≤ min{p+q: pq ≥ R}` and Lemma 3's bound `n0n1 ≥ R` gives equality. ∎

**Counterexample reading.** Theorem A refutes any claim that the operational premium is positive because of "factorization" alone: the entire premium in the static T8/R8 sense disappears once the observable is a trivial all-shared transition/mask table (the reachable relation may be *chosen* by the realization: no residual fixes its incidence).

**Theorem B (closure-forced nested-collapse family `C_m`: forced singleton profile, `Δ = 0`). [D]** For `m ≥ 1` let `Q = {0,1,…,m}`, `A = {a_1,…,a_m}`, `m(0) = A`, `m(i) = {a_i}` (`i ≥ 1`), `o` constant, `q0 = 0`, and `step(0,a_i) = step(i,a_i) = i` (all other actions disabled). Then **every** realization (lossy or not) has
`n0 ≥ m+1` and `n1 ≥ m+1`; the canonical realization is lossless at `(m+1,m+1)`; hence `P_u(C_m) = P_l(C_m) = m+1`, `T_u = T_l = 2m+2`, and `Δ(C_m) = T(C_m) = 0` for all `m`. Moreover `L(ρ) = 0` at every realization attaining the forced profile.

*Proof.* Let `(s,t)` be the pair at residual `0` (residual `0` is `q0` and reachable). By Theorem-1 rigidity (`r-guard` at `0`): `R_s ∩ R_t = m(0) = A`, so both `s` and `t` are ready for every `a_i`. By Lemma 1, `X_{δ_0(s,a_i)} = σ_{a_i}(X_s) = {i}` because `0 ∈ X_s ∩ M_{a_i}` and `step(0,a_i) = step(i,a_i) = i`; thus `{i} ∈ F_0` for every `i = 1..m`. These are `m` distinct supports, and `X_s ∋ 0` is a further distinct state (no `{i}` contains `0`), so `n0 ≥ m+1`; symmetrically `n1 ≥ m+1`. The canonical realization (`S_i = Q`, `X_q = {q}`) satisfies (L1)–(L4): `R_{s_q} = m(q)`, `σ_{a_i}({i}) = {i}`, `σ_{a_i}({0}) = {i}`, so it is lossless at `(m+1,m+1)`; and every realization with these counts has all supports singletons by the same argument, hence (L1). ∎

**Interpretation.** `C_m` has trivial conflict structure but nontrivial masks and `σ`-closure; closure *forces* the support system in both modes, so no lossy compression is available. The premium must therefore come from the third regime: supports whose `σ`-orbits are small but *pairing* is compressible lossily, while (L1)–(L4) forbid the compressed lossless pairing.

**Corollary (necessary conditions for `Δ(S) > 0`; [D]).** A spec with `Δ(S) > 0` must have (i) nontrivial masks/transitions (Theorem A), (ii) `σ`-orbits small enough that `P_u(S) < R` with `n0 n1 ≥ R+1` (Lemma 4), and (iii) the `σ`-closure not forcing `≥ P_l(S)` supports on either side (Theorem B). These three are the exact lift conditions T8 §2.3 left open.

---

## 4. The one certified positive instance (Round-34) in this vocabulary

**[R34]** `R = 7`, `A = 7`, `q0 = 0`, all actions shared. Committed results: unrestricted `min_peak = 3`, `min_total = 6` at `(3,3)`; lossless criterion `(b1≥6,b2≥3) ∨ (b1≥3,b2≥6)`, `min_peak = 6`, `min_total = 9`; exhaustive exclusion of all lossless profiles in `{3,4,5}²` (zero filtered layouts over all profiles `≤(5,5)`); premium peak `3`, total `3` (`correlation_elimination_premium` in `data/results.json`).

**Re-expression [D from `counterexample.py`].** Unrestricted witness at `(3,3)`: supports (bitmasks over `Q`)
`F0 = (25,36,98) = ({0,3,4}, {2,5}, {1,5,6})`, `F1 = (7,40,112) = ({0,1,2}, {3,5}, {4,5,6})`;
chart map `RHO = ((0,3,4),(2,5,5),(1,5,6))`. So 9 reachable pairs into 7 residuals; residual `5` has fiber `{(1,1),(1,2),(2,1)}` with `A_5 = B_5 = {1,2}` — a 3-corner (`L = 1`); every other fiber is a singleton box. (L1) fails exactly at `X_2 ∩ Y_2 = {5,6}` (size 2), matching R8's recorded overlap; all other 8 intersections are singletons. Thus `L(ρ) = 1`, `Δ = T = 3`, consistent with Lemma 3's bound `R − ⌈√R⌉ = 7−3 = 4 ≥ 3`; and `T_u = 6 < 9`, i.e. the compression is strictly lossy with `n0n1 = 9 = R+2 > R` (Lemma 4 permits it).

---

## 5. Unbounded operational family — not constructed; exact obstruction and route [O]

**What is proved.** (i) `Δ(S) ≤ R − √R` always (Lemma 3), so divergence to `∞` is impossible for fixed `R` and an unbounded operational premium requires `R → ∞`; (ii) two large classes have `Δ ≡ 0` (Theorems A, B); (iii) `Δ > 0` needs the three conditions of the Corollary and `n0n1 ≥ R+1`.

**What is *not* proved here.** No infinite family with `Δ(S_m) → ∞` is constructed, and nothing here shows `Δ` is bounded above by an absolute constant; the general Pareto frontier remains open.

**Route examined and rejected in the timebox [O].** (a) *Tensor powers of the Round-34 spec*: `Q^{⊗m}` with product all-shared actions `a = (a_1,…,a_m)`, `m_{q⃗} = ∏ m(q_i)`, `step(q⃗,a) = (step(q_i,a_i))`. The product of the `(3,3)` witnesses gives `P_u ≤ 3^m` (vs `R^m = 7^m`), and a lossless product could at best give `6^m`-type growth, which would yield an exponential premium if a **multiplicativity lower bound** `P_l(S_1⊗S_2) ≥ P_l(S_1)·P_l(S_2)` held. That multiplicativity is *not* proved and is doubtful: rectangular partitions of a product grid can beat products of partitions (cf. the failure of `bp` multiplicativity, and the intervention of `σ`-equivariant quotients). (b) *Orbit-compression by group actions*: with full masks and bijective `step_a` the class reduces to `G`-equivariant surjections `S0 × S1 ↠ Q` for a finite `G`-set `Q`. Every compressed optimum I checked in this class was a bijection `S0×S1 ≅ Q` (e.g. `Q = Z_{pq}`, `S0 = Z_p`, `S1 = Z_q` via CRT, `ρ(x,y) = x + p y`, `step_a(t) = t + a(1+p)`), which by Lemma 4 is automatically lossless (`Δ = 0`). Getting `Δ > 0` there requires a non-bijective `G`-equivariant surjection whose every small pair of `G`-sets fails (L1) *and* whose larger ones cannot be split — a finite-group design problem not settled here.

**Falsifiable statement left for the next pass.** Either exhibit a `σ`-closed support pair `(F_0,F_1)` with `n0,n1 = O(√R)` realizing a spec at `n0n1 ≥ R+1` with (L1) failing, and prove every (L1)-respecting `σ`-closed pair covering `Q` needs `≥ ω(√R)` states per side, or prove a general bound `P_l(S) ≤ c·√R` (or `≤ P_u(S) + c`) in this class.

---

## 6. Relation to join loss, conflict order, prime multiplicity, component-cover H¹

- **Join loss.** `L(ρ) = Σ_q(|A_q||B_q| − |E_q|) = Σ_{x∈U}(mult(x)−1) + |U\R_ρ|` (T8 Thm 1) applies verbatim per realization; the operational content is that `R_ρ` is no longer fixed by the observable, so `L` is minimized over *all* realizations of the spec. The certified Round-34 premium is a fibre-box defect at one residual (`L = 1`), i.e. exactly one 3-corner; the `Δ = 3` arises because the lossy `(3,3)` layout cannot be box-refined without raising peak to `6`.
- **Conflict order `ρ_c`, prime multiplicity `p`.** For any two-component relation `R_ρ ⊆ S0×S1`, the literal configuration family `K(R_ρ)` has `ord = 2` whenever `R_ρ` is not a full product (minimal non-faces are pairs `{(s),(t)}` with `(s,t)∉R_ρ`), and `p(e) = 1` for every occurring literal (each is a singleton face). The Round-34 relation is non-product, so `ord = 2`, `p ≡ 1`, independent of `Δ = 3`. Unchanged from T8 §1.4.
- **Component-cover `H¹`.** The two-component cover `{{0},{1}}` has no overlaps, so its Čech `C¹ = 0` and `H¹ = 0` identically (T7 Prop. 3); the box-nerve of the fibers is contractible on the disjoint-fiber case and carries no cycle data here. `H¹ = 0` coexists with `L = 1` and `Δ = 3`.
- **Conclusion.** All three invariants are blind to the operational premium. The correct operational invariant is the support-intersection defect `|X_s ∩ Y_t|` together with the `σ`-orbit structure of the support families; the premium itself is a *minimum-of-profiles* quantity, not a cohomological or conflict-order quantity.

---

## 7. Verification and residual risks

- **Verified in this pass [D]:** Lemma 1–4, Theorems A–B and the Corollary are proved here (short arguments, no computation needed). The Round-34 numbers and the witness supports/chart map are read from the committed `data/results.json` and `counterexample.py` (not re-derived here).
- **Not recomputed:** no new search was run in this timebox; the `C_m` forced-profile claim is by hand, and the `(6,3)` lossless minimality of Round-34 is inherited [R34].
- **Residual risks.** (1) Lemma 2's converse is stated for a *support-system* presentation; the coding-level equivalence to (r-*) conditions is argued informally and should be checked against `necessary_lossless_filter` in a later pass. (2) The choice of `Q` and outputs is not constrained across specs; a family construction may need to grow the output alphabet or `|A|` without bound — the model allows this and no cost is counted for `A` or `|O_i|`, which a different cost model could change. (3) All results are for `k=2` components and all-shared actions; proper-subset actions or `k ≥ 3` can change every profile (Round-33 negative test retained). (4) No unbounded operational family is claimed; §5 is a route map, not a theorem.
