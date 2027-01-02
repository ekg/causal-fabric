# Wave-7 W7-D — Operational factorization premium beyond fixed `R`: k-component constant-map class, inert components, conditional tensor bounds, cost models

*Wave-7 lane W7-D (research-worker), revised after the Wave-7 adversarial review (F1/F2). Read `DIRECTION.md` in full, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `WAVE7_BRIEF.md`, Wave-6 `SYNTHESIS_WAVE6.md`/`STATUS_WAVE6.md`/`FINAL_VERIFICATION_WAVE6.md`, W6-A, Wave-5 T11/R12, and Round-34 `core.py`/`counterexample.py`. Wrote only this note and files under `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/`; no prior file modified; no commit; no staged files. Timeboxed. Brute-force search was stopped per parent steering; the one bounded `R=4,A=1` filter scan is recorded as a bounded diagnostic only (§6).*

**Evidence labels.** **[D]** definition/derivation/proof in this note; **[C]** exact finite computation in the W7-D lab (`experiment.py` → `results.json`, SHA-256 recorded in §8, and independent `independent_check.py`, checks recorded in §8, 0 failures); **[W6A]** preserved W6-A/T11/R34 baseline; **[O]** open. No external primary source was read for this lane (see §7): the only external check was a search-result-level prior-art scan, not used for any theorem.

---

## 0. Orientation record (`AGENTS.md` / `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** `DIRECTION.md` asks which global compatibility structure is *forced* in admissible realizations of a behavior/family and what resource tradeoffs arise when a structure is removed. W6-A proved an unbounded strict operational premium in a declared two-component all-shared deterministic class but left exact asymptotics, tensor powers, `k≥3`, proper-subset action participation, and action/output cost models open. This lane tests whether the premium is an artefact of `k=2`/all-shared/state-only accounting or survives generalization, and what exact boundaries each generalization creates.
2. **Alternatives and assumptions held open.** Competing explanations of the W6-A premium: (a) it is intrinsic to two-component factorization and *reduces* or vanishes for `k≥3`; (b) `k≥3` lets unrestricted realizations compress more while lossless expands, raising the ratio; (c) it is invariant under adding causally inert components and under proper-subset participation; (d) it is an artefact of counting only local states and reverses under other costs. Assumptions are only the declared finite deterministic class with strict functional-chart semantics (generalized in §1); no clock, geometry, metric, dimension, dynamics or physical claim is installed.
3. **Advance / boundary / failure.** Advance: an exact `k`-component constant-map zero-premium theorem (all `R`, all `k`, matching lower/upper bounds), an exact proper-subset inert-component localization theorem, **conditional** tensor submultiplicativity for exactly synchronized product witnesses (with a strict failure of exact multiplicativity and an explicit counterexample showing the unrestricted tensor claim is false), and an exact cost-model sign reversal. Boundary: exact optima of `S^{⊗2}` and the optimal asymptotic peak/total ratio remain open; the W6-A ratio lower bounds `3/14` (peak), `3/7` (total) are not improved here. Failure would be claiming an all-parameter premium law from the bounded `R=4` scan, confusing the filter-level lossless relaxation with full realization existence, silently dropping strict functionality, or asserting general tensor submultiplicativity without the synchronization hypothesis.
4. **Avoiding proxy progress.** Counts of verified witnesses/checks are audit evidence only. The load is carried by exact quantifiers in §3 (all `R`, all `k`; all `m`) with matching constructions and lower bounds.
5. **Unresolved / redirection.** Exact optimal asymptotics, tensor-power optima/lower bounds, whether proper-subset *non-inert* (partially shared) actions can change the premium, and the exact-projection construction behind a possible `T_l ≤ R + c_min` bound remain `[O]` (§6).

---

## 1. Declared class and preserved W6-A semantics

**Spec (generalized) [D].** `S = (Q, A, k, parts, m, step, o, q0)` with `Q={0,…,R-1}`, finite action set `A`, `k≥2` components, nonempty `parts[a] ⊆ {0,…,k-1}` (components participating in action `a`), availability mask `m(q) ⊆ A`, deterministic `step(q,a) ∈ Q` for `a ∈ m(q)` (disabled actions stutter), local outputs `o(q) = (o_0(q),…,o_{k-1}(q))`. `k=2` and `parts[a]={0,1}` for all `a` is exactly the W6-A/T11 class.

**Realization [D, strict functional-chart semantics of T11 §1 / W6-A / Round-34 `core.py`].** Local states `S_i` with `n_i=|S_i|`, distinct nonempty supports `X^{(i)}_s ⊆ Q` output-constant for component `i`, covering `Q`, initial support index `0` containing `q0`. Write `m_i(q)=m(q)∩{a: i∈parts[a]}` and ready sets `R^{(i)}_s = ⋃_{q∈X^{(i)}_s} m_i(q)`. Local transitions `δ_i` are defined exactly on the ready set, and `σ_a(X) = {step(q,a): q∈X, a∈m(q)}` must satisfy `σ_a(X^{(i)}_s) ⊆ X^{(i)}_{δ_i(s,a)}` (containment closure only; T11 Lemma 1 equality is false and is not used). A reachable set `R_ρ ⊆ S_0×⋯×S_{k-1}` of tuples generated from the initial tuple carries a **functional** chart map `ρ : R_ρ → Q` with:

- **(support)** `ρ(t) ∈ ⋂_i X^{(i)}_{t_i}`;
- **(guard)** for every action `a`: `a ∈ m(q)` iff for all `i ∈ parts[a]`, `a ∈ R^{(i)}_{t_i}` (`q=ρ(t)`);
- **(refinement)** for `a ∈ m(q)`: `δ_i(t_i,a)` defined for all `i ∈ parts[a]`; the updated tuple lies in `R_ρ` and maps to `step(q,a)`;
- **(init)** the initial tuple maps to `q0`;
- **(exact)** `X^{(i)}_s` is exactly the set of residuals realised by reachable tuples using state `s`.

Lossless means every residual fibre `E_q := ρ^{-1}(q)` equals the Cartesian box `∏_i A^{(i)}_q`, where `A^{(i)}_q := {s : q ∈ X^{(i)}_s}`; join loss `L = Σ_q (|∏_i A^{(i)}_q| − |E_q|)`. `P_u^peak, T_u, P_l^peak, T_l` are the minimum peak / total over all / lossless realizations; `Δ_peak = P_l^peak − P_u^peak`, `Δ_total = T_l − T_u`.

**Preserved W6-A baseline and corrections [W6A].** (i) strict pair functionality: all lab witnesses use `ρ` functional on reachable tuples (R12's permissive verifier is not inherited); (ii) containment closure, not `σ`-equality; (iii) total arithmetic `min{p+q:pq≥R}=⌈2√R⌉`; (iv) trivial-step/full-mask Theorem A infeasible for `R>1`; exact zero-premium replacement is the constant-map class (extended below); (v) `R34` exact block facts (B1) `n_0,n_1≥3`, (B2) lossless `max(n_0,n_1)≥6`; (vi) `S_m`: `R=7m`, `A=8m−1`, `P_u^peak=3m`, `T_u=6m`, `P_l^peak=3m+3⌈m/2⌉`, `T_l=9m`, so `Δ_peak/R→3/14`, `Δ_total/R→3/7`; tensor square gives only *valid upper-bound witnesses* `(9,9)`/`(18,18)`/`(36,9)` (81/64 pairs); the star lift is in the constant-map class (`Δ=0`).

---

## 2. Exact `k`-component constant-map zero-premium theorem [D, C]

**Define `C_k(R)`:** `Q={0,…,R-1}`, `A={a_0,…,a_{R-1}}`, all actions shared (`parts[a]=all`), full masks `m(q)=A`, constant outputs, and `step(q,a_j)=j` (every action is the constant map `q↦j`). `C_2(R)` is W6-A's constant-map class (`S_m^star` included).

**Theorem 1.** For every `R≥1` and `k≥2`, in the strict semantics:
\[
P_u^{peak}(C_k(R)) = P_l^{peak}(C_k(R)) = \lceil R^{1/k}\rceil,\qquad
T_u(C_k(R)) = T_l(C_k(R)) = \min\Big\{\sum_{i=0}^{k-1} n_i : n_i\in\mathbb{Z}_{\ge1},\ \prod_i n_i\ge R\Big\},
\]
hence `Δ_peak(C_k(R)) = Δ_total(C_k(R)) = 0`. For `k=2`, the total optimum is `⌈2√R⌉`; for `k=3` the AM-GM relaxation `⌈kR^{1/k}⌉` is not exact: at `R=49`, the exact minimum is `12` (`(4,4,4)`) while `⌈3·49^{1/3}⌉=11`.

*Proof.* **Lower bounds.** Let `(S_0,…,S_{k-1},R_ρ,ρ)` be any realization. Every residual `q` is realised by at least one reachable tuple `t(q)` with `ρ(t(q))=q`; tuples for distinct residuals are distinct because `ρ` is functional. Hence `R = |Q| ≤ |R_ρ| ≤ ∏_i n_i`. Thus `max_i n_i ≥ ⌈R^{1/k}⌉` and `Σ_i n_i ≥` the integer minimum. These apply to unrestricted and lossless realizations alike. **Upper bounds.** Let `n_i` be positive integers with `∏_i n_i ≥ R`. Place the `R` residuals injectively into distinct cells of a `k`-dimensional grid `∏_i [n_i]` so that every hyperplane `{coord_i = c}` is nonempty. Such a placement exists with `R` cells: the star cells (origin plus, for each `i`, one cell with `coord_i=c` for `c=1..n_i−1`) number `Σ_i n_i − k + 1 ≤ R` for a minimizing tuple, and remaining cells can be filled because `∏ n_i ≥ R` (the lab constructs this explicitly, §4). Let `X^{(i)}_c` be the set of residuals whose `i`-th coordinate is `c` (`n_i` supports, nonempty, output-constant since outputs are constant, covering `Q`; support `c=0` contains `q0=0`). Define `δ_i(X^{(i)}_c,a_j) = X^{(i)}_{\mathrm{coord}_i(j)}`. Full masks give `R^{(i)}_{X}=A` for every nonempty `X`, so the guard `⋂_i R^{(i)}=A=m(q)` holds. For each residual `q` let `t(q)=(X^{(i)}_{\mathrm{coord}_i(q)})_i`; then `ρ(t(q))=q` is functional and surjective, each fibre is the singleton `{t(q)}` = the box `∏_i {coord_i(q)}`, and every action `a_j` maps `t(q)` to `t(j)` and `q` to `j`; the initial tuple `t(0)` maps to `0`. Supports are exact by construction. Hence the realization is lossless with profile `(n_0,…,n_{k-1})`. Choosing the minimizing `n_i` proves the total optimum; choosing `n_i ≤ ⌈R^{1/k}⌉` with `∏ n_i ≥ R` proves the peak optimum (the lab uses the smallest-sum such tuple). ∎

*Exact checks [C].* Grid witnesses are strict-verified lossless for all `k∈{2,3,4}`, `R∈{1,2,3,5,7,10,12,16}` for both the min-sum profile (table in `results.json`) and the peak-optimal profile `max_i n_i=⌈R^{1/k}⌉`; the `k=3,R=49` witness `(4,4,4)` is strict-verified lossless (49 pairs). `experiment.py` also checks `min_sum` by exact DP and `independent_check.py` recomputes the min-sum by its own brute-force recursion (126 checks).

*Reading.* This closes the `k≥3` constant-map/non-premium class exactly and shows the W6-A zero-premium theorem is not special to two components. It also isolates the difference between the two `k≥3` cost scalars: peak is exactly `⌈R^{1/k}⌉`, while total requires the integer product minimization (strictly above the AM-GM ceil already at `k=3,R=49`).

---

## 3. Proper-subset action participation and inert components [D, C]

**Theorem 2 (inert-component localization).** Let `S` be a `k`-component spec in which every action satisfies `parts[a] ⊆ {0,1}`, and let components `2,…,k−1` have constant output on `Q`. Then every realization of `S` has `n_i=1` for `i≥2` (with support `Q`), and the correspondence `(supports, transitions, chart)` restricted to components `0,1` is a bijection between realizations of `S` and realizations of the two-component restricted spec `S|_{0,1}`. Consequently, for every profile `(n_0,n_1)`:
\[
(n_0,n_1,n_2,\dots,n_{k-1})=(n_0,n_1,1,\dots,1)\ \text{feasible in }S
\iff\ (n_0,n_1)\ \text{feasible in }S|_{0,1},
\]
in both unrestricted and lossless modes. Hence `P^{peak}(S)=\max(P^{peak}(S|_{0,1}),1)`, `T(S)=T(S|_{0,1})+(k-2)`, and `Δ_peak(S)=Δ_peak(S|_{0,1})`, `Δ_total(S)=Δ_total(S|_{0,1})`. If instead any inert component's output is non-constant on `Q`, no realization of `S` exists.

*Proof.* In any realization, components `i≥2` participate in no action, so no transition can change coordinate `i` of a reachable tuple; all reachable tuples have `t_i=t_i^{init}`. Exact projection forces the support of `t_i^{init}` to be all realised residuals `Q`; every other local state of component `i` would have exact support `∅`, contradicting nonemptiness, so `n_i=1`. Support `Q` is output-constant iff `o_i` is constant. The guard for action `a` involves only `i∈parts[a]⊆{0,1}`, so it is the two-component guard; refinement updates only coordinates in `parts[a]`; lossless boxes factor off the singleton coordinate. Conversely, given a two-component realization, add one state per component `i≥2` with support `Q` and self-loop on the actions in `A_i`. Because `parts[a]⊆{0,1}` for every action, an inert component `i≥2` satisfies `A_i={a:i∈parts[a]}=∅`, so its ready set is `R^{(i)}_Q=∅` (no action is ready for it). Under the declared guard, `a∈m(q)` iff `a∈R^{(i)}_{t_i}` for all `i∈parts[a]`; since `parts[a]⊆{0,1}`, inert coordinates do not enter the guard, which is exactly the two-component guard. **The unrestricted `k`-way intersection `⋂_{i<k} R^{(i)}` is not the declared guard** (it would be empty here because `R^{(i)}_Q=∅`). The boxes gain a singleton factor. ∎

**Corollary (embedding into `k≥3` all-shared) [D, C].** Adding constant-output components with support `Q` works verbatim when all actions are all-shared: then `A_i=A`, `R^{(i)}_Q=⋃_q m(q)=A` (the full action set), which contains both component ready sets, so the all-shared `k`-way guard intersection `R^{(0)}_{s_0}∩R^{(1)}_{s_1}∩R^{(i)}_Q = R^{(0)}_{s_0}∩R^{(1)}_{s_1}` equals the two-component guard. Thus W6-A `S_m` embeds into `k` all-shared components with witness profiles `(3m,…,3m,1,…)` unrestricted and `(n_0,n_1,1,…)` lossless, giving `P_u^{peak}(S_m^{(k)})≤P_u^{peak}(S_m)`, `P_l^{peak}(S_m^{(k)})≤P_l^{peak}(S_m)`, and total costs `+ (k−2)`. Conversely, projecting a `k`-component all-shared realization to two components need not preserve the guard (the extra ready-set intersection can hide actions), so *lower* bounds for `S_m^{(k)}` are not inherited and the exact `k≥3` all-shared optima of this embedding are `[O]`.

*Exact checks [C].* For `m=1,2`, 3-component embeddings in both the proper-subset model (`parts[a]={0,1}`) and the all-shared model are strict-verified (`n_2=1`, lossless and unrestricted witnesses).

*Reading.* Merely having `k≥3` components with proper-subset participation does not create or destroy the premium: it localizes exactly to the participating two-component subsystem. The genuine `k≥3` interaction question is all-shared (or otherwise overlapping-parts) coupling; Theorem 1 shows constant-map coupling yields zero premium, and the R34/`S_m` block coupling embeds only as an upper bound.

---

## 4. Tensor powers: counterexample to unrestricted submultiplicativity, conditional bounds, strict non-multiplicativity, upper-bound witnesses [D, C]

**Unrestricted tensor submultiplicativity is false.** The following exact counterexample (from the Wave-7 adversarial review) is recorded and machine-checked in the lab. Let `S` be the `k=2` all-shared spec with `Q={0,1}`, one action `a` (`A=1`), `parts[a]={0,1}`, masks `m(0)=m(1)={a}`, `step(0,a)=1`, `step(1,a)=1`, constant outputs `(0,0)`, `q0=0`. `S` has the strict lossless realization with supports `X_0={0}`, `X_1={1}` in both components, initial tuple `(X_0,X_0)`, and transitions `X_0 --a--> X_1`, `X_1 --a--> X_1` (2 reachable tuples; `join_loss=0`; profiles `(2,2)`; a `(1,2)` lossless profile is also lab-verified). The lower bounds `n_0n_1≥2` give `max(n_i)≥2` and `n_0+n_1≥3`, so `u_peak=l_peak=2` and `T_u=T_l=3`; `S` itself is zero-premium. Now `S⊗S` has `R=4` residuals `(0,0),(0,1),(1,0),(1,1)` (indexed `0..3`), one product action `(a,a)`, all four masks equal `{(a,a)}`, and every product step sends every residual to `(1,1)` (index `3`). From `q0=(0,0)` only residuals `(0,0)` and `(1,1)` are reachable: `(0,1)` and `(1,0)` are unreachable. Under the declared exact-projection semantics, supports cover `Q` and every support is exactly the set of residuals realized by reachable tuples; hence every residual of a realizable spec must be reachable from `q0` (a reachable tuple's chart residual follows a spec walk by the guard/refinement axioms). Therefore `S⊗S` has an **empty realization fiber**: no realization exists. If `u_peak` (etc.) of an empty fiber is taken as `∞` or left undefined, the claimed unrestricted inequality `u_peak(S⊗S)≤u_peak(S)u_peak(S)` is false/ill-posed (`∞≤4`); even if one redefines the tensor residual set by pruning, the naive product-support witness is not automatically exact. The naive product witness built from the `(2,2)` witness has four product supports (`X_i⊗Y_j` for all four pairs) and 2 reachable product tuples; the two cross supports are never realized, and `w7d_lib.verify` rejects it with `exact_projection_fail_*` (and `lossy_fiber_*` in lossless mode) at 2 pairs, not 4. [C]

**Definition (exact synchronization of a realization pair) [D].** For `k=2` all-shared specs `S,T` and strict realizations `W_S,W_T` with reachable tuple sets `R_S,R_T`, let `W_{S⊗T}` be the synchronous-product realization on product supports `X⊗Y` (component `i` state `(s,t)`) and product transitions `δ_i((s,t),(a,b))=(δ_i^S(s,a),δ_i^T(t,b))`, with reachable tuple set `R_{S⊗T}` generated from the initial tuple pair under product actions. Say `(W_S,W_T)` is **exactly synchronized** if
\[
R_{S⊗T}=R_S\times R_T,
\]
i.e. every pair of individually reachable tuples is jointly reachable by a common-length word over `A_S×A_T`. A sufficient condition is that `S` and `T` each have an always-enabled stutter/identity action (`step(q,e)=q`, `e∈m(q)` for all `q`) implemented as the identity on every local state in `W_S,W_T`: any two reachable words can be padded to a common length. (Spec-level stutter alone does not force local-state identity; the hypothesis is on the chosen realizations.)

**Proposition 3 (tensor bounds under exact synchronization) [D, C].** Let `S,T` be realizable `k=2` all-shared specs, with strict realizations `W_S,W_T` of profiles `(n_0,n_1)` and `(m_0,m_1)`. If `(W_S,W_T)` is exactly synchronized, then `W_{S⊗T}` is a strict realization of `S⊗T` with profile `(n_0m_0,n_1m_1)`; if `W_S,W_T` are lossless then `W_{S⊗T}` is lossless; and
\[
\max(n_0m_0,n_1m_1)\le \max(n_0,n_1)\max(m_0,m_1),\quad
n_0m_0+n_1m_1\le (n_0+n_1)(m_0+m_1).
\]
*Proof.* Supports `X⊗Y` are nonempty (both factors are), distinct (Cartesian products of nonempty sets determine both factors), output-constant (product coordinates are constant on each factor), cover `Q_S×Q_T`, and contain the initial residual. Guard: the ready set of product component `i` at `(s,t)` is `R_i^S(s)×R_i^T(t)`, and the product mask is `m_S(q)×m_T(q')`; the two-component guard in `W_S,W_T` therefore factors exactly. Refinement: a product action enabled at `(q,q')` has both component transitions defined and the product transition maps to `(step_S(q,a),step_T(q',b))`. Exact supports use `R_{S⊗T}=R_S×R_T`: for `q∈X_s` and `q'∈Y_t` choose reachable `S`-tuple using `s` and `T`-tuple using `t`; exact synchronization makes their pair reachable, using `(s,t)`, so `(q,q')` is realized by the product support. Lossless: under exact synchronization `E_{(q,q')}=E_q^S×E_{q'}^T` and the box factors as `box_S(q)×box_T(q')`; if both factors are lossless these agree. The peak and sum inequalities are elementary (`a_0b_0≤(max a)(max b)`, etc.). ∎

**Corollary 3.1 (metric-wise submultiplicativity when synchronized optima exist) [D].** If `S` (resp. `T`) admits an exactly synchronized realization attaining `u_peak(S)` (resp. `u_peak(T)`), then `u_peak(S⊗T)≤u_peak(S)u_peak(T)`; the same conditional statement holds for `l_peak` with lossless optimal witnesses, and for `T_u`,`T_l` with optimal-total witnesses. No unconditional version is claimed. [C] the `R34` tensor-square witness pairs below satisfy the exact-synchronization check directly (product pair counts `81=9·9`, `64=8·8`, `64=8·8`), but they are independently strict-verified on their own; the conditional proposition is not used to infer them.

**Proposition 4 (exact multiplicativity fails; constant-map tensor identity).** `C_2(R_1)⊗C_2(R_2) ≅ C_2(R_1R_2)` (as constant-map full-mask specs: action `(a_j,a_{j'})` is the constant map to `(j,j')`). By Theorem 1, `l_peak(C_2(R_1)⊗C_2(R_2))=⌈√(R_1R_2)⌉`, while `l_peak(C_2(R_1))\,l_peak(C_2(R_2))=⌈√R_1⌉⌈√R_2⌉`; already `R_1=R_2=2` gives `2<4` (total: `4<9`), and `(2,3)` gives `3<4`. So equality fails even in the zero-premium class; the conditional upper bounds of Prop. 3 do not restore equality, and the unconditional submultiplicative claim is false (see the counterexample above). No *lower* bound of the form `l(S⊗T) ≥ l(S)l(T)` (or multiplicative premium bound) is proved; it is false in general by this example. [C] `R_1,R_2∈{(2,2),(2,3),(3,3)}` structural identity and strict inequalities checked.

**R34 tensor square upper bounds [W6A+C].** For `S=R34`, `S⊗S` has `R=A=49`; strict-verified product witnesses give:

| witness | profile | pairs | mode |
|---|---|---|---|
| `u(3,3) × u(3,3)` | `(9,9)` | 81 | unrestricted (`L=2`) |
| `(6,3) × (3,6)` | `(18,18)` | 64 | lossless (`L=0`) |
| `(6,3) × (6,3)` | `(36,9)` | 64 | lossless (`L=0`) |

Hence `u_peak(49)≤9`, `l_peak(49)≤18`, `l_total(49)≤36`; the exact optima of `S⊗S` remain `[O]`. These three witnesses are directly strict-verified by the lab and satisfy the exact-synchronization pair-count test, but they do not license any general tensor submultiplicativity or multi-tensoring claim. Relative to `R=49`, these upper bounds already give premium ratio `≤(18−9)/49≈0.184` (peak), below the W6-A `S_m` asymptotic `3/14≈0.214`; no tensor-power route beats the linear block family on present evidence.

---

## 5. Cost models charging actions/outputs: exact sign reversal [D, C]

For a fixed spec, adding spec-level terms (`|A|`, output alphabet sizes) to a realization cost leaves its premium unchanged. Charging them changes only cross-family normalization. For `S_m`: `R=7m`, `A=8m−1`, and there are `2m` distinct output values per component (block label `b` and R34 bit), so total declared spec size is `C_m = R+A+|O_0|+|O_1| = 7m+8m−1+2m+2m = 19m−1`.

- **State-only normalization (W6-A):** `Δ_peak/R=3⌈m/2⌉/(7m)→3/14`, `Δ_total/R=3m/(7m)→3/7`.
- **Spec-size normalization:** `Δ_peak/C_m→3/38`, `Δ_total/C_m→3/19` (exact fractions in `results.json` for `m=1..6`).
- **Support-incidence cost `M_inc = Σ_i Σ_s |X^{(i)}_s|` (counts every declared support membership):** `R34` unrestricted `(3,3)` has `16` incidences (`8+8`), both lossless `(6,3)`/`(3,6)` witnesses have `15` (`7+8` / `8+7`); composite `S_m` has `16m` (unrestricted) versus `15m` (lossless). Thus under `M_inc` the lossless realization is *strictly cheaper* for every `m≥1`: the premium is **−1 per block** (`M_inc(lossless) − M_inc(unrestricted) = −m < 0`), i.e. the sign of the premium reverses relative to state counting.

*Reading.* The "operational factorization premium" is not a single intrinsic scalar of a spec: it is a comparison of minimal realizations under a declared cost. State counting makes losslessness expensive (positive premium); support-incidence counting makes the lossless R34 witness cheaper (negative premium); spec-size normalization shrinks the W6-A ratios to `3/38`/`3/19`. A cost model that charges transition-table entries or action occurrences separately is still `[O]`. [C] exact incidence and spec-size arithmetic checked in `experiment.py`.

---

## 6. Status of the optimal asymptotic ratio and bounded diagnostic

**Exact bounds carried forward [D, W6A].** For every realizable spec on `R` residuals: `n_0n_1≥R` (k=2), so `P_u^peak≥⌈√R⌉`, `T_u≥⌈2√R⌉`; canonical singletons give `P_l^peak≤R`, `T_l≤2R`; hence `Δ_peak≤R−⌈√R⌉` and `Δ_total≤2R−⌈2√R⌉` (exact integer arithmetic rechecked for `R=1..300` in [C]). Combined with `S_m`:
\[
\tfrac{3}{14}\le \sup_{\rm families}\lim\tfrac{\Delta_{peak}}{R}\le 1,\qquad
\tfrac{3}{7}\le \sup_{\rm families}\lim\tfrac{\Delta_{total}}{R}\le 2.
\]
**Closure-number refinement [D].** Let `c_i` be the least cardinality of a `σ`-closed output-constant cover of `Q` containing a support through `q0`. Every realization has `n_i≥c_i` (the support family is such a cover), so `P_u^peak≥max(c_0,c_1)`, `T_u≥c_0+c_1`, and `Δ_peak≤R−max(c_0,c_1)`, `Δ_total≤2R−c_0−c_1`. This can improve the `√R` bounds when `c_i>√R` (e.g. R34: `c_0=c_1=3`, `Δ_peak≤4`, attained value 3; `S_m`: `c_i=3m`, `Δ_peak≤4m`, attained `1.5m`), but is weak when `c_i` is small (constant-map class `c_i=1`, `Δ=0`). Whether a general exact-projection lossless construction yields `T_l≤R+c_min` (which would sharpen the total upper bound) is `[O]`; the naive family `F_1`=all singletons is filter-compatible with any minimal `σ`-closed `F_0` (guard `R_X∩m(q)=m(q)`), but ensuring every `X∈F_0` is realised at all its elements can fail without extra splitting.

**Why the ratio gap is not closed here.** Closing the lower side toward `1` requires a spec with `P_u=o(R)` and every lossless pair having `max(n_0,n_1)=(1−o(1))R`. The `R=4` scan below finds no such small source; the R34 obstruction mechanism (§W6A block lemma) forces lossless inflation only proportional to the unrestricted size, giving the balanced `1.5×` peak overhead. No general bound of the form `P_l ≤ C·P_u` is proved; if true it would force `Δ_peak/R→0` whenever `P_u=O(√R)`, redirecting the optimum toward `P_u=Θ(R)` regimes. This remains the main `[O]` item.

**Bounded `R=4, A=1` diagnostic (filter-level; not a theorem; terminated per steering) [C-diag].** A single-action bounded box was enumerated: `15×15` output-partition pairs × `30` residually reachable partial step maps = `6750` two-component all-shared specs; for each, all `σ`-closed output-constant covers and all cross-compatible family pairs were enumerated under the *necessary* lossless filter (`|X∩Y|≤1` and guard on every compatible pair; no reachability/unrestricted realizability check). Observed histogram of `(min filter peak, min filter total)`: `(3,5):252, (3,6):138, (4,5):714, (4,6):948, (4,7):2154, (4,8):2544`. This is stored in `r4_bounded_summary.json` with `bounded_r4_scan.py`; brute-force search was stopped per parent steering, the scan is filter-level only, and **no all-parameter or even all-`R=4` operational conclusion is drawn**.

---

## 7. Prior-art check (search-result level only; no novelty claim)

One `web_search` pass (3 queries) returned only *search-result-level* leads: rectangle/biclique cover and biclique partition (`rc`, `bp`, fooling-set lower bounds) in communication complexity/matrix factorizations; subdirect-product decomposition of deterministic automata (quotients by congruences); rectangle decompositions of binary relations. No primary source was fetched/read in this lane. The lossless fibre condition `E_q=A_q×B_q` and disjoint boxes are a labelled rectangle partition of the reachable tuple relation, and the unrestricted chart is a functional tuple-to-residual assignment; the operational availability/guard/containment-closure structure is the repository-specific ingredient not located in these leads. No priority or novelty claim is made; external literature should be rechecked at primary-source level before any such claim.

---

## 8. Files, commands, validation, residual risks

**Files written (new only):**
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/w7d_lib.py`
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/experiment.py`
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/independent_check.py`
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/tests/test_w7d.py`
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/README.md`
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/bounded_r4_scan.py`
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/r4_bounded_summary.json`
- `experiments/computation_as_spacetime/wave7/W7_D_operational_premium/results.json`
- `notes/computation_as_spacetime/wave7/W7-D_operational_premium_asymptotics.md` (this note)

**Commands run (repo root, all with explicit `timeout`):**
- `timeout 120 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/experiment.py` → `{"all_checks_ok": true, ... "sha256": "422a76b5de36f9735bc4a4b9ff7077063ca88db2644cffa13734e160ad3e299a"}`.
- `timeout 120 python3 experiments/computation_as_spacetime/wave7/W7_D_operational_premium/independent_check.py` → `{"checks": 126, "failures": [], "ok": true}`.
- `timeout 180 python3 -m pytest -q experiments/computation_as_spacetime/wave7/W7_D_operational_premium/tests/ -p no:cacheprovider` → **7 passed**.
- `git diff --cached --name-only` → empty (no staged files).

**Residual risks / limits.** (1) Theorem 1's upper construction uses the star grid placement; the lab verifies it only for the listed `(k,R)` and `k=3,R=49`, while the proof covers all `R,k`. (2) Theorem 2's "bijection" holds for proper-subset parts; for all-shared `k≥3` the extension is only an upper-bound embedding (projection can fail guard), and exact `k≥3` all-shared optima for `S_m^{(k)}` are open. (3) Tensor square exact optima are not computed; the `R34` witnesses are directly strict-verified, general tensor submultiplicativity is false (explicit `S` counterexample), and only the conditional synchronized statement of Prop. 3 holds. (4) The `R=4,A=1` scan is filter-level, bounded, and terminated per steering; it is not used for any claim. (5) Literature was not primary-read; no novelty claim. (6) The `T_l≤R+c_min` conjecture and optimal asymptotic ratio remain open.
