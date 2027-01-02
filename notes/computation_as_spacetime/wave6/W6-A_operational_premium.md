# Wave-6 W6-A — Operational factorization premium at large R

*Wave-6 independent lane W6-A. Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, Wave-5 `WAVE5_BRIEF.md`, T11, R12, Wave-4 T8/R8, and the committed Round-34 `core.py`/`counterexample.py`/certificate data. Wrote only this note and `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/`; no prior file modified, no commit. Timeboxed; parent steering stopped new scripts after the completed runs.*

**Evidence labels.** **[D]** definition/derivation/proof in this note; **[C]** exact finite computation in the W6-A lab (`results.json`, rechecked by `independent_check.py`, 184 checks after the Wave-6 robustness additions; the pre-fix verifier had 174 checks); **[R34]** preserved Round-34 data re-verified here; **[O]** unresolved/open.

---

## 0. Orientation record (AGENTS.md / DIRECTION.md)

1. **Conceptual question.** `DIRECTION.md` asks which global compatibility structure is forced in admissible realizations of a behavior or family of behaviors, and what resource tradeoffs arise when a structure is removed. Wave-5 T11/R12 left open whether the *operational* deterministic all-shared-action transition/mask class has a positive or unbounded minimal-resource lossless premium, and whether `R` is the only obstruction. W6-A decides this at growing residual count `R`.
2. **Alternatives / assumptions held open.** (a) The operational premium is identically zero; (b) it is bounded by a constant; (c) it grows unboundedly with `R`; (d) it is unbounded only in special static/incidence classes and not operationally. Assumptions are the declared finite two-component all-shared-action deterministic spec class (T11 §1 / Round-34): finite `Q`, shared action alphabet `A`, output-constant supports, deterministic partial local transitions, reachable state pairs, functional chart map `rho : R_rho -> Q`. No clock, metric, geometry, dimension, dynamics or physical claim is made.
3. **Advance / boundary / failure.** Advance: an exact unbounded operational family `S_m` with **matching lower and upper bounds** on both peak and total premium (Theorem 3), an exact R34 block enumeration, and sharp route counterexamples. Boundary: the family is built from `m` connector-linked R34 blocks; the premium grows linearly in `R` with ratio `3/14` (peak) and `3/7` (total), so linear growth is possible; the exact optimal asymptotic ratio over all specs is left open. Failure would be confusing the static star-of-corners premium with an operational one, or using R12's permissive verifier.
4. **Avoiding proxy progress.** The load is carried by the exact parametric theorem, the block restriction lemma, the exact R34 enumeration, and explicit independent witness checks—not by counts of searched profiles or checked specs (which certify bounded exhaustiveness only).
5. **Unresolved / redirection.** Exact optimal asymptotic premium ratio; tensor-power lower bounds/multiplicativity; behavior for `k >= 3` components or proper-subset action participation; whether the operational class admits an even simpler single-block family. These do not overturn the main theorem but redirect the next optimization question.

---

## 1. Declared class, strict semantics, and a correction to R12

**Spec [D].** `S = (Q, A, m, step, o, q0)` with `Q = {0,...,R-1}`, all actions shared by components 0 and 1, `m(q) subset A`, `step(q,a) in Q` for `a in m(q)` (disabled actions stutter), `o(q) = (o_0(q), o_1(q))`. Define `M_a := {q : a in m(q)}` and `sigma_a(X) := {step(q,a) : q in X cap M_a}`.

**Realization [D, matching T11 §1 and Round-34 `core.py`].** Local supports `X_s, Y_t subset Q` are distinct, nonempty, output-constant, cover `Q`, contain `q0` in the initial supports. Local transition tables `delta_i` are defined **iff** the action is in the ready set `R_s := union_{q in X_s} m(q)`. A set `R_rho subset S_0 x S_1` of reachable state pairs, generated from the initial pair by the product transitions, carries a **functional chart map** `rho : R_rho -> Q` with:
- (support) `rho(s,t) in X_s cap Y_t`;
- (guard) `R_s cap R_t = m(rho(s,t))`;
- (refinement) if `a in m(q)` and `rho(s,t)=q`, then `(delta_0(s,a), delta_1(t,a)) in R_rho` and maps to `step(q,a)`;
- (init) the initial pair maps to `q0`;
- (exact) `X_s` is exactly the set of residuals realised by reachable pairs using `s`; likewise `Y_t`.

Lossless means every fiber `E_q := {(s,t) in R_rho : rho(s,t)=q}` equals the box `A_q x B_q`, where `A_q := {s : q in X_s}`, `B_q := {t : q in Y_t}`. Join loss is `L = sum_q |(A_q x B_q) \ E_q|`. Define `P_u^peak`, `T_u`, `P_l^peak`, `T_l` as min peak / total over all / lossless realizations, and `Delta_peak = P_l^peak - P_u^peak`, `Delta_total = T_l - T_u`.

**Universal bounds [D].** For every realizable spec with `R` residuals: each residual needs at least one realised pair and functional `rho` assigns distinct residuals to distinct pairs, so `n_0 n_1 >= R`; hence `max(n_0,n_1) >= ceil(sqrt R)` and `P_u^peak >= ceil(sqrt R)`. Singleton supports `{q}` give a lossless `(R,R)` realization (guard `m(q) cap m(q)=m(q)`, boxes singletons), so `P_l^peak <= R`, `T_l <= 2R`; also `n_0+n_1 >= ceil(2 sqrt R)` (for a fixed integer sum `s` the largest product is `floor(s^2/4)`, so the least feasible sum is `ceil(2 sqrt R)`; at `R=2` this is 3, whereas the naive doubled-ceiling expression gives 4), so `T_u >= ceil(2 sqrt R)`. Therefore `Delta_peak <= R - ceil(sqrt R)` and `Delta_total <= 2R - ceil(2 sqrt R)`. **Unbounded premium requires `R -> infinity`.**

**Correction 1 (R12 verifier functionality gap) [C].** Wave-5 R12 `experiment.py` `verify` does **not** check that a state pair `(s,t)` receives a single residual: it stores triples `(q,s,t)` and allows the same pair at several `q`. T11 §1 and Round-34 `core.py` (`qmap` check) require `rho` functional on pairs, and the bound `n_0 n_1 >= R` uses it. Concretely, for `R=2, A=1`, full mask, swap step, constant outputs, R12's permissive loop accepts `(1,1)` with pair `(0,0)` at residuals 0 and 1, while the strict verifier rejects it; strict optimum is lossless `(1,2)`. Re-running R12's two exhaustive boxes under the strict verifier reproduces their reported premium-zero results exactly (`R=3,A=1`: 576 specs, 72 feasible, premium 0; `R=4` grid: 256 specs, 24 feasible, premium 0), but R12's general profile claims are not inherited here. All lab witnesses use the strict functional-chart semantics.

**Correction 2 (T11 Lemma 1 false) [C].** T11 Lemma 1 asserts `X_{delta_i(s,a)} = sigma_a(X_s)`. Only `sigma_a(X_s) subseteq X_{delta_i(s,a)}` holds. In the R34 unrestricted `(3,3)` witness, support `{0,3,4}` under action 3 has `sigma_3 = {3,4}`, strictly contained in the target support `{0,3,4}`; in the lossless `(6,3)` witness, support `{2,5}` under action 3 has `sigma_3 = {5}` strictly inside `{2,5}`. Thus local transitions are not determined by supports, and support-family closure is containment closure only.

**Correction 3 (T11 Theorem A) [C].** With trivial step `step(q,a)=q` and full mask, `R>1` is **infeasible**: from `q0` only `q0` is residually reachable, while exact support projection forces every residual reachable. So the claimed optimum `min{p+q : pq >= R}` does not apply (and it is a total, not peak, expression). The intended large zero-premium class is instead the **constant-map class** (Theorem 4 below).

---

## 2. Exact Round-34 block data [R34 + C]

Recomputed from scratch (no import of prior solver) in the lab:

- Candidate output-constant supports: **22** per component.
- Valid target-closed covers (`family_valid`: cover `Q`, contain `q0`, every `sigma_a(X)` contained in a support) by size `n=1..7`: **`[0,0,2,32,240,1089,3287]`** for each component.
- Lossless-filter compatible family pairs (L1 cross-intersections `<=1` and all-pair old guard `R_X cap R_Y = m(q)` on the unique intersection), over sizes `1..7`: **37184** pairs, nonzero profile counts exactly for `(n_0 >= 6 and n_1 >= 3)` or `(n_0 >= 3 and n_1 >= 6)`; **no pair with both sizes <=5**; minimum peak 6; minimum total 9.
- Witnesses re-verified strictly: unrestricted `(3,3)` has 9 pairs, join loss 1; lossless `(6,3)` and `(3,6)` have 8 pairs, join loss 0.

Consequently (exact, from the enumeration + witnesses):
`P_u^peak = 3`, `T_u = 6`, `P_l^peak = 6`, `T_l = 9`, `Delta_peak = Delta_total = 3`.
Block facts used below: **(B1)** every realization of R34 has `n_0 >= 3` and `n_1 >= 3` (no valid target-closed cover of size `<=2`); **(B2)** every lossless realization of R34 has `n_0 >= 6` or `n_1 >= 6` (no lossless-filter pair with both `<=5`).

---

## 3. Main theorem: unbounded operational premium (connector composition) [D, C]

**Definition of `S_m` (the family).** Take `m >= 1` disjoint copies (`blocks`) of the R34 spec. Residuals `Q = {7b + l : b=0..m-1, l=0..6}`. Actions `A = A_int union {c_0,...,c_{m-2}}` with `|A_int| = 7m` (internal actions `7b+j` are the R34 action `j` of block `b`) and `m-1` one-way connectors. Outputs `o_i(7b+l) = (b, o_i^{R34}(l))` for both components, so output-constant supports are **block-local**. Masks: `m(7b+l)` is the shifted R34 mask of `l`, plus connector `c_b` at `l=0` when `b < m-1`. Steps: internal actions follow R34 within the block; `step(7b, c_b) = 7(b+1)`; disabled actions stutter. `q0 = 0`. Then `R = 7m`, `A = 8m - 1`, and every residual is reachable from `q0` (within block 0, connectors `c_b` walk to the next block, internal actions reach the block's residuals). All actions are shared by both components.

**Lemma (block restriction) [D].** Let `(F_0, F_1)` be the supports of any strict realization of `S_m`, and let `F_i^{(b)} := {X in F_i : X subset Q_b}` where `Q_b` is block `b`.
1. Output-constancy forces every support to lie inside a single block; every `q in Q_b` lies in some element of each `F_0^{(b)}, F_1^{(b)}`.
2. For any internal R34 action `a` of block `b` and `X in F_i^{(b)}`, if `a in R_X` then the target support `delta_i(X,a)` contains `sigma_a(X) subset Q_b`, hence lies in `F_i^{(b)}`. Thus `F_i^{(b)}` is a valid target-closed cover of the block (containing local `0`).
3. In the lossless case, for all `X in F_0^{(b)}, Y in F_1^{(b)}` with `X cap Y != empty`, `|X cap Y| <= 1`, and the **old** R34 guard holds: `R_X^{old} cap R_Y^{old} = m^{old}(q)` for the unique intersection `q`. (If both supports contained local `0`, the connector `c_b` is in both ready sets; functional lossless fibers force `X cap Y = {0}`, and removing the shared connector gives the old guard; if at most one contains local `0`, the connector cancels or is absent and the new guard reduces to the old one at `q != 0`.)

*Proof.* (1) `o_i` includes the block label. (2) Refinement on a reachable pair using `X` at an `a`-enabled residual gives `delta_i(X,a) supseteq sigma_a(X)`; the target is output-constant and contains an element of `Q_b`, so it is block-local. (3) In a lossless realization `E_q = A_q x B_q`; every pair of supports with `q in X cap Y` is reachable at `q`, and `rho` functional on pairs gives `|X cap Y| = 1`; the guard at the reachable pair gives the new guard, and `c_b` appears in `m^{new}(q)` exactly at `q = local 0` and in `R_X^{new} cap R_Y^{new}` exactly when both supports contain local `0`. Removing `c_b` yields the old guard. ∎

**Theorem 3 (exact profiles and unbounded premium) [D, C].** For every `m >= 1`,
\[
P_u^{peak}(S_m) = 3m,\qquad T_u(S_m) = 6m,
\]
\[
P_l^{peak}(S_m) = 3m + 3\lceil m/2 \rceil
= \min_{k\in\{0,\ldots,m\}}\max(3m+3k,\,6m-3k),
\qquad T_l(S_m) = 9m,
\]
hence
\[
\Delta_{peak}(S_m) = 3\lceil m/2\rceil \to \infty,\qquad
\Delta_{total}(S_m) = 3m \to \infty,
\]
with `R = 7m` and `A = 8m - 1`. Both are attained by explicit witnesses.

*Proof of lower bounds.* By the lemma, each block family satisfies (B1): `n_0^{(b)} >= 3` and `n_1^{(b)} >= 3`. In the lossless case each block additionally satisfies (B2): `max(n_0^{(b)}, n_1^{(b)}) >= 6`. Summing: `n_0,n_1 >= 3m`, giving `P_u^peak >= 3m`, `T_u >= 6m`; and `T_l >= 9m`. For peak, let `k` be the number of blocks with `n_0^{(b)} >= 6`. For those blocks `n_1^{(b)} >= 3`; for the other `m-k` blocks `n_0^{(b)} >= 3` and `n_1^{(b)} >= 6`. Thus `n_0 >= 6k + 3(m-k) = 3m + 3k` and `n_1 >= 3k + 6(m-k) = 6m - 3k`, so `max(n_0,n_1) >= max(3m+3k, 6m-3k) >= 3m + 3 ceil(m/2)`. ∎

*Proof of upper bounds.* Unrestricted: take the R34 `(3,3)` witness in every block; connector `c_b` maps local state 0 of block `b` to local state 0 of block `b+1` on both components. Outputs are block-local, exact projection is blockwise, and the guard at local 0 gains `c_b` in both ready sets while `c_b` is absent at other residuals, so all guards hold. Profile `(3m,3m)`, 9 pairs per block. Lossless: take `k = floor(m/2)` blocks in orientation `(6,3)` and `m-k` in `(3,6)`, with the same connector rule (local state 0 to local state 0; the local state containing residual 0 is unique in both orientations). Cross intersections are blockwise those of the R34 lossless witnesses; the connector is enabled only at local 0 where both supports intersect exactly in `{0}`. Profile `n_0 = 3m+3k`, `n_1 = 6m-3k`, peak `3m+3 ceil(m/2)` for `k=floor(m/2)`, total `9m`, 8 pairs per block. ∎

**Exact checks [C].** `experiment.py` verifies the strict witnesses for `m = 1..10` (all rows match, including residual reachability `= R`, 9m unrestricted pairs and 8m lossless pairs per run, and the integer IP optimum). For `m=2`, exhaustive enumeration of all `2^14 - 1` nonempty subsets per component confirms exactly 44 output-constant supports per component and that all are block-local, matching the 2 × 22 candidate factorization. `independent_check.py` repeats all of this from scratch and additionally checks the universal integer min-sum identity and constant-map total profiles: **184 checks, 0 failures** (pre-fix verifier: 174 checks).

**Values.** `Delta_peak` and `Delta_total` at `m = 1,2,3,4,5,10`: peak `3,3,6,6,9,15`; total `3,6,9,12,15,30`; `R = 7,14,21,28,35,70`. In terms of `R`: `Delta_peak ≈ (3/14)R`, `Delta_total ≈ (3/7)R`, both linear and unbounded.

---

## 4. Negative / obstructed lifting routes [D, C]

### 4.1 Tensor powers
The synchronized tensor square `S^{otimes 2}` (`Q = Q_1 x Q_2`, `A = 7x7`, product masks/steps/outputs) has `R = 49`, `A = 49`, and all 49 residuals reachable. The naive product of witnesses **does lift** under strict semantics: the product of the R34 unrestricted `(3,3)` witnesses is a valid `(9,9)` unrestricted witness (81 pairs); the mixed lossless product `(6,3) x (3,6)` is a valid lossless `(18,18)` witness (64 pairs); `(6,3) x (6,3)` is a valid lossless `(36,9)` witness (64 pairs). Hence tensor powers give valid *upper bounds*. T11 §5(a)'s doubt remains: no multiplicativity lower bound `P_l(S (x) T) >= P_l(S) P_l(T)` is proved (rectangular partitions of a product can beat products of partitions), so this route is **not** used to claim unboundedness. The exact optima of `S^{otimes 2}` are **[O]**.

### 4.2 Star-of-corners lift (sharp counterexample)
The literal operational lift of T8's star-of-corners is `S_m^{star}`: `Q = A = {0,...,m-1}`, full masks, constant outputs, and every action `a_j` is the constant map `q -> j`. Its reachable relation can represent the star relation `E_m` with supports `{Q}` and all singletons at profile `(m+1,m+1)` — verified strictly for `m=2,3` (pairs `3m+1`, join loss `m-1`) — but the *spec* lies in the constant-map class:

**Theorem 4 (constant-map class) [D, C].** For the full-mask constant-output spec on `R` residuals whose actions contain the constant maps `a_j : q -> j` for every `j in Q` (and for `S_m^star` in particular),
\[
P_u^{peak} = P_l^{peak} = \lceil\sqrt R\rceil,\qquad
T_u = T_l = \lceil 2\sqrt R\rceil,\qquad \Delta_{peak}=\Delta_{total}=0.
\]
*Proof.* Lower: `n_0 n_1 >= R` and `n_0+n_1 >= ceil(2 sqrt R)` as in §1. Upper: let `p := ceil(sqrt R)` and `q := ceil(R/p)` (equivalently the even/odd split of `s := ceil(2 sqrt R)`). Then `p q >= R`, `p = ceil(sqrt R)`, and `p+q = ceil(2 sqrt R)` (the integer minimization above; all `p` rows and `q` columns are nonempty because `(p-1)q < R <= p q` and `R >= q`). Place residuals `0,...,R-1` injectively into the `p x q` grid; take the `p` row supports for component 0 and the `q` column supports for component 1; every cross intersection is a single residual; transitions under `a_j` send every support to the row / column support containing `j`. This is lossless with profile `(p,q)`, peak `p = ceil(sqrt R)`, and total `p+q = ceil(2 sqrt R)`, matching both lower bounds. (The earlier symmetric `p=q=ceil(sqrt R)` grid establishes only the peak optimum and can have total twice the peak; e.g. `R=2` gives `(2,2)`, total 4, while `(2,1)` gives total 3.) ∎

Grid witnesses with the unequal `(p,q)` are verified strictly for `R = 1..10` (and `S_m^star` for `m = 2..6`), checking both peak `ceil(sqrt R)` and total `ceil(2 sqrt R)`; `independent_check.py` also verifies the exact integer identity for `R = 1..500`. **Consequence:** the static T8 star premium does **not** lift to the minimal-resource operational premium: `E_m` has a `(m+1,m+1)` lossy operational representation, but the same spec has lossless optimum `ceil(sqrt m)` (peak) and `ceil(2 sqrt m)` (total), so `Delta=0`.

### 4.3 Compressed sigma-orbits / group actions (partial obstruction)
For full masks with bijective steps, the reachable residual set is a `G`-orbit. Exact facts:
- If a realization is product-tight (`n_0 n_1 = R`), then `R_rho = S_0 x S_1` and `rho` is a bijection; hence `X_s cap Y_t = {rho(s,t)}` is a singleton for every pair and the realization is **automatically lossless** (T11 Lemma 4, re-proved under strict functionality). So any optimal-profile realization with `n_0 n_1 = R` has `Delta=0`.
- The CRT example `Q = Z_6`, all translations, full masks, constant outputs has the explicit lossless `(3,2)` grid witness with `3*2 = 6 = R`; by the previous item and `n_0 n_1 >= R`, `P_u^peak = P_l^peak = 3 = ceil(sqrt 6)` and `Delta=0`.
- Exact strict computations on cyclic full-mask constant-output specs: `C_3` gives `P_u = P_l = (1,3)`, `C_4` gives `P_u = P_l = (1,4)` (profiles are not `ceil(sqrt R)` here because containment closure plus pair functionality obstructs grid partitions; premium is still 0).
- General compressed equivariant non-bijective surjections remain **[O]**; no unbounded family is claimed from this route.

---

## 5. What remains open [O]

1. **Optimal asymptotic ratio.** Our family gives `Delta_peak ~ (3/14) R` with `P_u ~ (3/7) R` and `P_l ~ (9/14) R`. Can a family achieve `P_u = o(R)` (e.g. `Theta(sqrt R)`) while `P_l = Omega(R)`, driving the ratio `Delta/R -> 1`? Is `(3/14)` the exact best linear ratio for block-union constructions? Not settled.
2. **Tensor-power multiplicativity.** Exact optima of `S^{otimes m}`, and any lower bound on `P_l(S (x) T)`, remain open. If a multiplicative lower bound held, tensor powers would give a different (exponential-in-`m`, `(3√2)^m`-type) premium, but this is unproved.
3. **General upper bounds beyond fixed `R`.** The universal `Delta_peak <= R - ceil(sqrt R)` is linear. No sublinear general upper bound or characterized full zero-premium class is proved; the constant-map class (Theorem 4) is one exact characterized zero-premium class only.
4. **Cost model.** The declared class counts only local states; `|A|` and output alphabet are free (our family uses `A = 8m-1`). A cost model charging actions/outputs could change the tradeoff.
5. **Components and action support.** All results are `k=2` and all-shared actions; `k >= 3` or proper-subset action participation is untouched.
6. **R12 inheritance.** R12's two small exhaustive boxes survive the strict-verifier correction, but its general absolute-profile claims (e.g. T3's `(1,1)` witness) do not; any downstream use should be rechecked.

---

## 6. Files, commands, validation

**Files written (new only):**
- `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/w6a_lib.py`
- `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/experiment.py`
- `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/independent_check.py`
- `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/r12_strict_recheck.py`
- `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/results.json`
- `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/tests/test_w6a_operational_premium.py` (8 pytest tests, **8 passed** on 2027-01-02)
- `experiments/computation_as_spacetime/wave6/W6_A_operational_premium/README.md`
- `notes/computation_as_spacetime/wave6/W6-A_operational_premium.md` (this note)

**Commands run (from repo root):**
- `python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/experiment.py` — passed (2027-01-02 rerun after the bound/grid fixes); wrote `results.json` (26,380 bytes, SHA-256 `098ac7d4e2c9bec56a3c6f319bc55587a5dbb3ffc2efb4f984722cbbc09ed97f`); summary showed `r34_exact` peak/total premium 3/3, `composite_all_match: true`, `tensor_u_ok/tensor_l18_ok: true`, `star_all_grids_ok: true`, corrections all true.
- `python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/independent_check.py` — passed: `{"ok": true, "checks": 184, "failures": []}` (pre-fix run: 174 checks).
- `python3 experiments/computation_as_spacetime/wave6/W6_A_operational_premium/r12_strict_recheck.py` — passed: `matches_R12_committed: true` (R3 576/72, R4 256/24, premium 0).
- `python3 -m pytest -q experiments/computation_as_spacetime/wave6/W6_A_operational_premium/tests/` — **8 passed** in 114.51 s.

No external literature search was performed in this lane; no external novelty claim is made; prior internal records (T7/T8/T9/R8/R12/T11/R34) are the only prior-art basis.

**Residual risks:** (1) `S_m` lower bounds rely on the hand proof of the block restriction lemma plus exact finite R34 enumeration, not on an exhaustive search over all composite realizations for large `m`; (2) the cost model ignores `|A|` and output labels; (3) `r12_strict_recheck.py` depends on the committed R12 module path and monkey-patches at runtime; (4) exact tensor-power optima and the best possible premium ratio remain open; (5) the universal total-premium upper bound `Delta_total <= 2R - ceil(2 sqrt R)` is an upper bound on attainable gap, not a claim that it is attained for all `R`.
