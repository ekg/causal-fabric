# Round 33: Information Lost under Projection of Finite Causal Realizations

Additive continuation from clean Round-32 state `71fc314`; Round 1–32 artifacts, root `claims.tsv`, and the certified Round-32 counterexample remain preserved.

## 1. Three-layer semantics and projection loss

Let a finite causal realization have components indexed by a finite set `I`, local state sets `S_i`, residual set `R`, and reachable local-state tuples at residual `q` forming a fiber `E_q ⊆ ∏_i S_i`. (Equivalently the exact conditioned residual relation is `E = {(q,s): s∈E_q}`.) Define three distinct objects:

1. **Individual local residual support:** `X_i(s_i) = {q : ∃ s∈E_q with s_i = s_i}`; equivalently coordinate projection `π_i(E_q)`.
2. **Marginal support intersection / level-1 closure:** `J_1(E_q) = box(E_q) = {s : ∀ i, ∃ t∈E_q, t_i = s_i} = ∏_i π_i(E_q)`, and `I(s) = ∩_i X_i(s_i)`.
3. **Exact conditioned joint relation:** `E_q` itself.

The projection loss is `L_1(E_q)=J_1(E_q)\E_q`, with exact counts and ratios.

**Theorem 1 (Lean-checked box criterion).** `box(E_q)=E_q` iff each coordinate projection condition suffices: `s∈E_q ↔ ∀ i, ∃ t∈E_q, t_i=s_i`. A family is level-1 lossless iff this holds for every residual q. If not lossless, there is an explicit finite witness: `q`, a missing tuple `s`, and for every coordinate `i` a tuple `t_i∈E_q` matching `s_i` (`≤k` star witnesses). This is the relation-specific join dependency `⋈[Q S_1 ... S_k]`; it is a specialization of classical lossless join/multivalued dependency semantics.

**Theorem 2 (k=2 corner criterion).** For a bipartite fiber `E_q ⊆ S_0×S_1`, `box(E_q)=E_q` iff there is no corner: `(a,b')∈E_q`, `(a',b)∈E_q`, and `(a,b)∉E_q`. Any non-box fiber has a 2-edge minimal witness. Lean proves `k2_box_iff_no_corner`; exhaustive checks over all 592 relations on domains `(2,2)`, `(2,3)`, `(3,3)` give boxes 10/22/50 and 592/592 agreement.

## 2. r-wise projection hierarchy

For `1 ≤ r ≤ k`, define `J_r(E_q) = {s : ∀ I⊆I, |I|=r, s_I ∈ π_I(E_q)}`. Then `E_q ⊆ J_k(E_q)=E_q ⊆ … ⊆ J_2 ⊆ J_1`; increasing `r` only tightens closure. Mid-level loss is `L_r=J_r\E_q`. A fiber is r-decomposable/lossless at level r iff `J_r=E_q`.

**Theorem 3 (Lean-checked hierarchy).** `J_1=box`, `J_{r'}⊆J_r` for `r≤r'` (when `r'≤|I|`), and full `r=k` closure equals `E`. For `k=3`, exhaustive enumeration of all 256 fibers verifies `E⊆J_2⊆J_1` and `J_3=E`. The even-parity relation `E_k={s∈{0,1}^k : Σ s_i ≡ 0 mod 2}` has `|E_k|=2^{k-1}`; every assignment on any `r<k` coordinates extends to even parity by choosing a remaining coordinate, so every proper projection is full and `J_r` is the full cube with loss `2^{k-1}` for all `r<k`; only `r=k` recovers `E_k`. This gives an infinite separating family across `k`, verified exactly for `k=2..6` (losses 2,4,8,16,32 at `r<k`; 0 at `r=k`), with Lean proofs `rClosure_antitone`, `rClosure_full_eq`, `parity_general_not_lossless` and `rClosure_parityEven_eq_univ` proving every r<k closure is the full cube; Python independently verifies k=2..6.

## 3. Certified Round-32 fiber diagnosis and invariants

For the certified Round-32 counterexample (`rho=[[0,3,4],[2,5,5],[1,5,6]]`), fibers other than q=5 are singleton boxes. Fiber q=5 is `E_5={(1,1),(1,2),(2,1)}`, projections `π_0=π_1={1,2}`, box `{1,2}²` adding `(2,2)`; loss=1, ratio `1/4`, minimal star size 2 (committed in certificate). The corner is missing `(2,2)` with edges `(2,1)` and `(1,2)`. At reachable local pair `(2,2)` the marginal intersection `{5,6}` strictly exceeds the actual conditioned residual `{6}`; this is the projection-then-intersection loss. For the certified witness, loss counts, worst-fiber loss, closure sizes and minimal-star sizes are verified identical under local-state permutations `(1,2,0)` and `(2,0,1)`; general invariance follows set-theoretically by bijection, but only these two permutations are machine-checked.

## 4. Correlation memory

**Replicated lossless realization (Theorem 4, operational scope).** For any finite availability specification whose every action has the full component set as participants (all-shared-action scope) and disabled actions stutter, take every component's local states to be R; state q outputs component i's output at q, and for participating action a transitions q→step_Q(q,a) when enabled and is locally disabled otherwise. This network realizes Q at profile `(R,...,R)`; its fiber at q is the singleton diagonal `{(q,...,q)}`, hence every projection is `{q}` and the box is the same singleton: it is projection-lossless. Lean proves singleton fibers are lossless (`constant_fiber_lossless`), and the operational network verifier confirms it. Scope caveat: the construction fails for private/proper-subset-participant actions, recorded by a negative test in `memory_examples`; general-spec memory behavior remains open. For the Round-32 counterexample this gives lossless profile `(7,7)` vs correlated `(3,3)`: an upper bound of `R-3=4` extra states per component suffices to eliminate correlation dependence; minimal lossless memory may be smaller and is left open. This is an upper-bound memory accounting statement, not a lower-bound optimality claim.

**Unbounded diagonal loss family.** With `R=1`, one shared action enabled at the sole residual q0 and constant outputs, an m-state-per-component synchronous cycle network has sole fiber `E_0={(i,i):0≤i<m}`; projections are all m states, box is `m²`, loss is `m²−m` (unbounded in m), verified with network realization for m=2..6 (losses 2,6,12,20,30). Scope: `(m,m)` is nonminimal for the constant spec (lossless `(1,1)` exists); this proves unbounded loss for finite causal realizations, not a Pareto-frontier memory lower bound. Lean also proves the arithmetic diagonal loss formula `diag2_loss_count`.

## 5. Algorithms, certificates and cross-domain correspondences

`core.analyze_fiber/analyze_instance` computes exact projections, `J_r` closures, losses, star witnesses, minimal star sizes, k=2 corners, invariants; `verifier.verify_package` independently recomputes them from raw fibers and rejects 13/13 tampered certificate fields. `worker_harness.py` independently reproduces 592 bipartite, 256 k=3, parity k=2..6, memory and diagonal checks.

Cross-domain correspondences (structural, with metadata-verified sources):
- **Relational databases:** fixed-q relation with attributes `Q,S_1,...,S_k`; `J_1` is natural join of projections `π_{Q,S_i}(E)`, level-1 losslessness is the join dependency `⋈[Q S_1 ... S_k]`; `J_r` is relation reconstruction from r-projections (r-decomposability); classical join/MVD theory (Aho-Beeri-Ullman 1979, Fagin 1977, Beeri-Fagin-Howard 1977, Rissanen 1977).
- **Contextuality/sheaf:** for fixed q, allowed local tuples as sections and coordinate projections as local restrictions; non-box excess tuples are gluing/compatibility obstructions; structural analogy to sheaf-theoretic contextuality (Abramsky-Brandenburger 2011), not an equivalence claim.
- **Boolean/nonnegative tensor factorization:** indicator tensor of `E_q` is a Boolean/nonnegative rank-1 rectangle iff `E_q` is a box; non-box fibers have Boolean/nonnegative rank ≥2; r-wise closures measure higher-projection reconstruction (Kolda-Bader 2009, Miettinen 2011, Metzler-Miettinen 2015).
- **Distributed synthesis/automata/causality:** local support projections vs conditioned joint residual relation; correlation memory accounting relates to distributed realization and causal conditioning (Pearl 2009 background). Time remains endogenous; no external clock is introduced.

## 6. Lean and scope

`proofs/lean_mathlib/round26_metadata/Round32/Round33/CausalProjectionLoss.lean` compiles directly (`lake env lean`, rc=0) with no forbidden tokens and standard axioms only: `lossless_box_iff`, `projection_loss_witness_iff`, `boxClosure_idempotent`, `rClosure_one_eq_boxClosure`, `rClosure_antitone`, `rClosure_full_eq`, `constant_fiber_lossless`, `k2_box_iff_no_corner`, `parity3_not_lossless`, `parity_general_not_lossless`, `rClosure_parityEven_eq_univ`, `diag2_loss_count`, plus supporting lemmas. All claims are finite/exact; no entropy/probability, priority, complexity-hardness, or universal causal-inference claims are made.
