# Round 32: Certified counterexample, projection-information loss, and corrected hierarchy/complexity scope

Post-review corrected manuscript. Historical Round-32 text/commit `d33e5d6` is preserved in git; the additive correction and provenance record is `notes/round26_round32_counterexample_errata.md`. The original positive k=2 factorization theorem is **refuted** by a certified counterexample.

## 1. k=2 minimal-profile factorization is false (Theorem 1 corrected/refuted)

**Refuted proposition (old Theorem 1).** It is false that joint realizability at distinct-support marginal minima `(m0,m1)` implies existence of an all-pair guard-correlation (GC) marginal family pair.

**Certified counterexample.** `k=2`, `R=7`, `A=7`, `q0=0`, parts `[{0,1}]*7`, masks `[126,62,62,94,94,30,31]`, outputs `[[1,1],[0,1],[0,1],[1,0],[1,0],[0,0],[0,0]]`, step table and realizing 3x3 network/rho as in `experiments/round26_round32/counterexample.py`. Independently verified results:
- all 9 local-state pairs reachable; `rho` agrees on all 9x7 state/action output, availability-mask and transition checks; network verifier passes;
- marginal minima `(3,3)`, marginal option counts `(2,2)` (4 pairs), option masks `[[25,36,98],[25,98,100]]` and `[[7,40,112],[7,104,112]]`;
- `gc_pairs=0`, `joint=True`, `order_ok=False`, `factorization_ok=False`, reason `joint_feasible_without_gc_family`;
- compatible support pairs 9, reachable pairs 9, unreachable compatible pairs 0, non-singleton support intersections 1. Local pair `(2,2)` has marginal support intersection `{5,6}` while its conditioned residual is uniquely `6`.

Mathematical audit: component 0 requires ≥3 states (residuals 1,2 share local output but action 5 sends them to outputs of 0 and 2; residual 0 has distinct output; symmetric argument for component 1 via action 6); every size-3 family pair contains supports both containing 5,6, and action 0 is enabled at 6 but not 5 while both supports are ready at 6, so all-pair GC fails on residual 5 in all four pairs. Yet the supplied network realizes the spec at `(3,3)`. The proof is formalized from operational definitions in `proofs/lean_mathlib/round26_metadata/Round32/CausalCounterexample.lean` (`complete_separation`, standard axioms only).

**What survives.** Round-31 sufficiency remains valid: an all-pair GC minimal-family pair constructs a realizing product network (`gc_product_realization`); existential GC is sufficient but not necessary for k=2. The exact necessary-and-sufficient decision criterion remains the Round-30 `joint_profile_feasible` reachable support-tuple closure. The structural correction is that projection-then-intersection loses joint information: `supp(s) ∩ supp(t)` can strictly exceed the conditioned joint relation at `(s,t)`.

## 2. k>=3 projection hierarchy

The explicit k=3,R=2,A=2 negative witness (parts `{0,1,2},{1,2}`, masks `[2,1]`, step `[[0,1],[0,1]]`, outputs `[[0,1,1],[0,0,0]]`, profile `(2,2,2)`) has all three pair-GC certificates and fails full joint feasibility; positive `chain_L2_k3` at `(1,1,2)` is verified. The general exact N&S criterion is the full reachable tuple closure (Round-30 solver); pairwise projections are necessary-not-sufficient, with no new closed-form general-k reduction claimed.

## 3. Complexity/cutoff scope corrected

Round-32 cutoff-tightness claims are **retracted**: the R=3 multiset `(8,1)` realization is dominated by the feasible distinct-only `(3,1)` profile (also `(4,1)`, `(5,1)`, `(6,1)`), so it does not establish optimal cutoff tightness or a Pareto frontier exceeding R. The `2^R` cutoff is not tight for minimal profiles: duplicate supports are removable from local families, so the tight upper bound is at most `2^R-1`, attained in candidate count by `all_candidate_spec` R=3/R=4 (7/15). Universal `n_i<=R` is refuted on feasible distinct-only profiles by an R=2 specification with verified profile (2,3) (n=3>R), though dominated by (2,1); no Pareto-frontier >R claim is made. Explicit enumeration lower bound: on `all_candidate_spec(R)` every proper nonempty subset `X` yields a valid size-2 local family `{R,X}`, proving at least `2^R-2` unordered families `{R,X}` and hence `2^R-2` ordered layouts with initial state `R` (solver reports 12/37 ordered distinct-only options including other initial choices at R=3/4) on top of `2^R-1` candidate supports, so worst-case explicit support-family enumeration is `Omega(2^R)` (not a complexity-class hardness claim). Binomial/BFS accounting and `REALIZE(Q)` membership are demoted to qualified prose; Round-31 `dfs_leaf_bound` remains Lean-checked. No hardness/efficiency claim is made.

## 4. Verifier, certificates and worker harness

Standalone verifier `tools/check_round26_round32_counterexample.py` writes `experiments/round26_round32/data/counterexample_certificate.json` (`ok=true`). Diagnostic early-return bug fixed and audited (`notes/round26_round32_diagnostic_audit.md`): joint-feasible/gc=0 now reports `factorization_ok=False`; factorization verifier accepts valid counterexample certificates; 37/37 corrupted fields rejected including every new k=2/k=3/cutoff field. Committed worker harness reproduces exhaustive R=2 counts (6012/3052/2760=2760/0 mismatches/0 violations), 80-case spot check (73=73, 0 mismatches), k=3 and cutoff witnesses.

## 5. Provenance and next objective

Historical Round-1–31 artifacts and root `claims.tsv` preserved; historical Round-32 files retained in git; additive errata, corrected claim ledger, diagnostic audit, standalone counterexample certificate and next-objective note (`notes/round26_round32_next_objective.md`: information lost under projection, lossless marginal criterion, correlation memory, higher-arity relations, constructive/Lean core) are committed. All preserved gates and `REPRO_JOBS=16 bash tools/reproduce.sh --quick` pass on the final clean tree.
