# Wave-5 R12 — Operational transition/mask families and the minimal-profile factorization premium

*Research-worker note. Strict 20-minute timebox (extended slightly for validation). Read `DIRECTION.md`, `COMPUTATION_AS_SPACETIME_PROGRAM.md`, `notes/computation_as_spacetime/wave5/WAVE5_BRIEF.md`, Wave-4 T8 and R8 notes plus R8 code/results, and Round-34 operational definitions. Built only `experiments/computation_as_spacetime/wave5/R12_operational_factorization/` and this note; no other edits; no commit.*

**Evidence labels.** **[D]** definition/derivation/proof of this note; **[C]** exact finite computation in R12 `results.json` and rechecked by `independent_check.py`; **[W4]** preserved Wave-4/Round-34 artifact read here; **[OPEN]** unresolved.

---

## 0. Orientation record

1. **Conceptual question.** `DIRECTION.md` asks which global structures are compatible with given local operational relationships. Wave-4 T8/R8 proved an unbounded lossless premium only in a *static charted-incidence* class and left open whether the *operational all-shared-action transition/mask* class (Round-34 semantics) has positive or unbounded minimal-profile premium. R12 executes that operational test.
2. **Alternatives / assumptions.** Alternatives: (i) operational premium is identically zero (every realizable spec has a lossless realization at its unrestricted profile); (ii) positive but bounded at fixed residual count `R`; (iii) unbounded in `R` or in action count. Assumptions: finite two-component all-shared deterministic specs; distinct output-constant local supports; standard Round-34 support/guard/refinement/projection semantics. No clock, metric, geometry or dynamics assumed.
3. **Advance / boundary / failure.** Advance: exact operational solver and independent verifier; an exact fixed-`R` upper bound (T1); two exact zero-premium conditions (T2, T3); exhaustive zero-premium boxes over all masks/steps for `R=3,A=1` and over all step functions for an `R=4` grid; and an independent replay of the preserved Round-34 positive-premium witness showing join loss 1 and premium 3 with conflict order 3, prime multiplicity 1 and `H^1=0`. Boundary: no new unbounded operational family was constructed; unboundedness is obstructed at fixed `R`. Failure would be claiming the static T8 family is operational or reading zero-premium boxes as a general operational theorem.
4. **No proxy progress.** Spec counts (576, 256) certify exhaustive boxes only; the load is carried by the exact bound/obstruction statements and the positive-premium replay with its invariant separation.
5. **Unresolved.** Whether operational premium grows unboundedly with `R` (Round-34 gives premium 3 at `R=7`; our boxes give 0 at `R<=4`); exact characterization of which masks/steps force positive premium; lifts to >=3 components.

---

## 1. Declared operational class and semantics [D]

A spec is `(R, A, masks, step, outputs, q0=0)` on residuals `Q={0..R-1}`, all `A` actions shared by components 0,1, with `mask_a(q)∈{0,1}`, `step[q][a]∈Q` and stutter `mask_a(q)=0 => step[q][a]=q`.

A realization with profile `(n0,n1)` chooses distinct nonempty supports `X_s,Y_t⊆Q` per local state, output-constant (all residuals in a support share that component's output), covering `Q`, with `q0` in some support of each component, and local target closure: for every support `X` and action `a`, `step_X(a)={step[q][a] : q∈X, mask_a(q)=1}` is contained in some support. Local transition tables are deterministic. Reachability from `(q0, 0, 0)` must satisfy:
- support containment: reachable `(q,s,t)` has `q∈X_s∩Y_t`;
- guard equation: `mask_a(q)=ready(X_s,a) & ready(Y_t,a)`, where `ready(X,a)` says `X` intersects the enabled set of `a`;
- functional refinement: enabled action `a` maps to `(step[q][a], n0(s,a), n1(t,a))`;
- exact support projection: at each `q`, reachable local states at `q` are exactly `{s:q∈X_s}` and `{t:q∈Y_t}`;
- output correctness (automatic from output-constant supports).

Lossless means every reachable fiber `E_q` equals the box `A_q×B_q`, where `A_q={s:q∈X_s}`, `B_q={t:q∈Y_t}`. Join loss of a realization is `Σ_q |(A_q×B_q)\E_q|`. Premium peak is `min_lossless max(n0,n1) − min_unrestricted max(n0,n1)`; total premium is the analogue for `n0+n1`.

## 2. Exact results [D, C]

**T1 (residual reachability and singleton upper bound).** Exact support projection forces every `q∈Q` to be reachable by the residual transition graph from `q0` under enabled actions. Conversely, for any residually reachable spec, singleton supports `{q}` for every `q` and transitions `q→step[q][a]` form a valid lossless realization at profile `(R,R)`: guard holds because at `(q,{q},{q})` readiness of both components equals `mask_a(q)`, fibers are singletons, and projection is exact. Hence for every realizable spec
`lossless_min_peak ≤ R`, `lossless_min_total ≤ 2R`, and `premium_peak ≤ R − unrestricted_min_peak ≤ R − 1`.
Thus the operational premium is **bounded at fixed `R`**; an unbounded operational family must have `R→∞` or leave this semantics. Verified on four representative specs in `singleton_upper_bound_checks` [C].

**T2 (injective-output obstruction).** If either component's residual output map `q↦output_i(q)` is injective on `Q`, then every support for that component is a singleton (output-constant). Every fiber `E_q` has singleton projection on that side; exact support projection forces `E_q={s_q}×B_q`, a box. Hence **every realization is lossless** and the premium is 0 whenever the spec is realizable. This generalizes the Round-34 observation that output injectivity removes the need for correlation elimination.

**T3 (constant-output/constant-mask trivialization).** If both components' outputs are constant on `Q` and every action `a` has `mask_a(q)` constant in `q`, then profile `(1,1)` with supports `Q` is a valid lossless realization (local self-loop transitions; guard holds iff `a` is enabled somewhere, which by constancy means everywhere). Premium 0.

**Exhaustive box B3 (`R=3, A=1`).** All 8 masks, all stutter-respecting steps (`Σ_masks 3^{#enabled}=64`), all 9 pairs of two-class output partitions (`{01}|{2}`, `{02}|{1}`, `{12}|{0}` per component): 576 specs, of which exactly 72 are residually reachable (8 per output pair). For all 72: premium peak = premium total = 0; raw join loss of the unrestricted minimal witness = 0; `rho=2`; prime multiplicity all 1; box-nerve `H^1=0`; support-cover `H^1=(0,0)`. The 504 infeasible specs are excluded by residual unreachability (e.g. mask 0), matching T1. [C]

**Exhaustive box B4 (`R=4` grid, `A=1`).** Residuals `2×2` grid, outputs `(row,col)`, full mask, all `4^4=256` step functions. Exactly 24 are residually reachable (the orbit of 0 covers all four residuals): premium peak = total = 0, raw join loss 0, `rho=2`, prime multiplicity 1, `H^1=0`. [C]

**Positive operational premium and invariant separation (preserved Round-34 spec) [W4 + C replay].** The committed Round-34 `(7,7)` spec has unrestricted minimal peak/total 3/6 and lossless minimal peak/total 6/9, so peak and total premium are both 3. Our own from-scratch operational verifier accepts its committed `(3,3)` witness: 9 reachable pairs, raw join loss 1 concentrated at residual 5, exact projection; box-nerve `H^1=0` (edges/triangles 1/0), support-cover `H^1=(0,0)`, conflict order `rho=3`, prime multiplicity all 1. Thus positive operational premium and nonzero join loss coexist with trivial `H^1`, constant prime multiplicity 1, and conflict order 3; conflict order is also 2 in the zero-premium boxes, so it separates those boxes from R34 but is not a general premium measure. The R34 lossless witnesses were taken from the preserved classification (not re-solved here).

## 3. What this does and does not settle

- **Settled exactly:** operational premium is bounded by `R−1` at fixed `R` (T1); injective outputs or constant outputs+masks give premium 0 (T2,T3); the declared small boxes have zero premium (exhaustively); R34 realizes positive operational premium 3 with `H^1=0`, prime multiplicity 1 and `rho=3`.
- **Not settled [OPEN]:** an unbounded operational family. The bound forces any such family to grow `R`; our exhaustive boxes stop at `R=4` (where premium is 0), while R34 shows premium becomes positive by `R=7`. A construction generalizing R34's overlapping output classes and multi-action masks is the next target. This is a genuine obstruction to a naive unbounded claim: the R8/L1 incidence-splitting argument does not transfer to operational transitions, and every small operational spec tested is either infeasible or zero-premium.
- No claim is made that zero premium holds for all `R≤4` or all specs at those `R`; only the two declared boxes were exhausted.

## 4. Validation and residual risks

- `experiment.py` regenerates `results.json`; `independent_check.py` (no import of `experiment.py`) prints `{"ok": true, "checks": 58, "failures": []}`; pytest passes.
- Residual risks: (1) exhaustive boxes are small (`R=3,A=1`; `R=4` grid `A=1`) and use distinct supports only; (2) positive-premium evidence is the preserved Round-34 spec, with our independent replay only of its `(3,3)` witness—the `(6,3)/(3,6)` lossless witnesses and budget classification are trusted from the preserved Round-34 artifacts; (3) no new external literature search was performed in this timebox (no novelty claimed; operational semantics inherited from the repository's Round-30/34 definitions); (4) the conflict-order/prime dictionary is computed on the enabled transition relation `{(q,a,step[q][a])}`, not on a multi-trace event structure.
