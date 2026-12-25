## Review

### Verified genuine

- **Baseline / vacuity correction**
  - `Round25/CausalTimeVarying.lean` still contains the original finite-state `PhasedCausalEncoder` with `phase : State → Nat`, `phase_init`, and `phase_step` (`Round25/CausalTimeVarying.lean:30-35`). The Round-26 checker and reconcile lane enforce byte equality against `d025a7b` (`tools/check_round26_lean.py:73-80`, `tools/check_round26_all.py:47-56`, `experiments/round26_reconcile/core.py:31-46`), and stored results record preservation.
  - `phasedCausalEncoder_impossible` (`Round26/CausalTimeVaryingRemediation.lean:32`) is a sound finite max-phase contradiction; it correctly requires `0 < q` because for `q = 0` the input type is empty and the structure is inhabitant. `historical_phased_memory_lower_bound_vacuous` (`:53`) records the retraction.
  - `Round25.CausalTimeVarying.phased_memory_lower_bound`, `phase_slice_le_total`, and `Round25.CausalNetworkTradeoff.phased_resource_tradeoff` are indeed vacuous, and the listed three are accurate.
  - Baseline diff allowlists are additive Round-26 material plus the disclosed `tools/run_tests_parallel.py` change (`experiments/round26_reconcile/core.py:10-15`, `experiments/round26_adversarial_audit/core.py:35-43`).

- **Nonvacuity / replacement model**
  - `ReachableSliceEncoder` (`Round26/CausalTimeVaryingRemediation.lean:61-71`) removes global finiteness while requiring per-phase `Fintype` slices.
  - `trivialSliceEncoder_inhabited` (`:75`), `unitSaturatedEncoder_saturated` (`:375,:396`, binary D=0), `phaseLift` / `phaseLift_saturated`, `binaryD1ProjectiveSlice` (`:471`), and `binaryD1ProjectiveSlice_memory_bound` (`:483`) provide genuine inhabited/saturated witnesses and an exact D=1 instance.
  - I checked the induction in `rs_hist_injection_aux` and `reachableSlice_memory_lower_bound` (`:319`): the `k = D - n` tail extension, exact-one prefix/suffix decomposition, and output-surjectivity contradiction at `sf` are sound. `RSSaturatedD` is nonvacuous (D=0 and D=1 witnesses; D≥2 obtainable from the projective lift). No hidden contradiction found.

- **Rigidity / recoding**
  - `CausalRigidity.allState_hist_bijection` (`Round26/CausalRigidity.lean:20`), `pathCard_eq_one` (`:47`), `pathCard_succ`, `transitionMatrix_pow_eq_pathCard`, `transitionMatrix_pow_eq_one` (`:177`), and `transitionMatrix_row_sum` (`:202`) are logically sound; the hypotheses include `Decodes`, stream count, and exact `q^(2D)` state cardinality, and are satisfiable by the Round-25 projective encoder.
  - `CausalRecoding.cumulative_not_fixed_input_conjugate` (`Round26/CausalRecoding.lean:39`) correctly proves the impossibility: fixing input `zeroPair` forces `φ s = zeroPair` for every `s`, contradicting `φ` injective and `onePair ≠ zeroPair`.
  - The lab’s cumulative D=1,2 checks (`experiments/round26_lab/core.py:169-245`) genuinely enumerate fixed-state pair decoders, `A^D=J`, all 24 state permutations, and synchronization; stored D=1/D=2 counts (`60/960`, `1056/67584`) are consistent.

- **Prefix, transition classification, resource, sources**
  - `prefix_law_check` (`experiments/round26_lab/core.py:307-350`) matches the Round-25 projective `outVal` formula and uses both nonzero-difference sweeps and exhaustive small-grid prefix pairs; the measured `q^(D+1-r)` counts are genuine.
  - The binary `A^2=J_N` enumeration (`:353-378`) is exhaustive for N=2,3,4; the stored N=4 representative is indeed isomorphic to the binary order-2 de Bruijn graph.
  - The resource frontier and `S=2, M=5` refutation (`:380-410`; `25 > 18`) are exact under the declared projective-subfamily profile formula.
  - Source validation (`experiments/round26_sources/core.py:17-31`) is a genuine SHA/size/quote/title check over 29 records, including the three new Round-26 PDFs. Novelty verdicts are conservatively scoped with no priority claim.

### Concrete bugs / risks (file/line)

- **P1 — missing claimed deliverable/evidence.** `notes/independent_round26_audit.md` does not exist at commit `5d1ce62`, yet it is cited as evidence by `claims_round26.tsv:27` (R26REQ-09) and is claimed recorded in `report_round26.md:46-47`, `notes/coordinator_round26.md:23,26`, and `experiments/round26_adversarial_audit/notes.md:9`. Smallest fix: add the independent audit note to the delivered tree or remove/downgrade the references and claims.

- **P2 — affected Round-25 declaration list is incomplete.** `Round25.CausalTimeVarying.phase_applyList` (`Round25/CausalTimeVarying.lean:37`) and `phase_after_ofFn` (`:46`) are also quantified over `e : PhasedCausalEncoder q m` and therefore vacuous, but `experiments/round26_reconcile/core.py:105-108` and `experiments/round26_lab/core.py:546-548` list only three declarations. `experiments/round26_reconcile/notes.md:8-9` says “All Round-25 declarations depending on that empty structure are explicitly listed,” which is inaccurate. Fix: list the two helper lemmas or qualify the list as principal theorem declarations.

- **P2 — causal-interval transfer check is tautological/non-compositional.** In `experiments/round26_lab/core.py:439-442`, for D=2 `H` is defined as `q ** (2 * D)`, then `composition_ok` is `H == q ** (4 * 1 * (D // 2)) or H > 0` and `ok` is `H == q ** (2 * D)` — always true and no transfer composition is performed. For D=1 (`:424-429`) the matrix is hard-coded as all ones and only its trivial square `N·J` is checked. This only weakly supports R26REQ-07/R26LAB-06’s “compose by matrix multiplication” claim. Fix: construct two nontrivial finite interval transfer matrices from explicit boundary histories and multiply, or scope the claim to the trivial D=1 adjacency identity.

- **P2 — geometry profile check is largely hard-coded/tautological.** `interval_volume` (`experiments/round26_lab/core.py:570-572`) ignores `edges` and just returns cut-index gaps; `representation_ambiguous` is hard-coded `True` (`:588`), and residual growth is the literal formula `2**(2*D)` (`:583`). The height computation (`:561-568`) genuinely gives diamond 3 vs refined chain 4, but interval volume and “same boundary interaction” are not derived from shared poset/boundary structure. Fix: compute interval volumes from the poset/edges or narrow the claim to height.

- **P2 — inverse-reconstruction rows contain hard-coded conclusions.** `experiments/round26_lab/core.py:489-500` marks `state_count` and `causal_dependency_order` determined/undefined with `"ok": True`; the causal-dependency row is an untested assertion, and “transition incidence matrix A forced” is only verified for D=1 binary where `A=J_4` (the Lean theorem proves only `A^D=J`, not uniqueness of A for general D). Fix: mark the qualitative row as note-only and state the D=1/scoped uniqueness qualification explicitly.

- **P2 — adversarial recomputation contains tautological checks.** `experiments/round26_adversarial_audit/core.py:61`: `hist_ok = all(len({x for x in states}) == 4 for s in states)` ignores `s` and the history map; `:84` checks `shift(s, cum(s,x)) == cum(s,x)`, trivially true because `shift` ignores its state argument; `:124` hard-codes `25 > 18` instead of recomputing `S`/`M`. Claim R26ADV-02’s “bijective history map” and exact `S=2/M=5` recomputation are therefore not actually supplied by this lane (though supported elsewhere). Fix: compute shift-history images and cardinality, compute the memory profile from the subset, and test the state-dependent relabeling including bijectivity.

- **P2 — unsupported “single-stream memory discontinuity” phrase.** `experiments/round26_lab/claims.tsv:6` / `claims_round26.tsv:9` (R26LAB-05) say the single-stream memory discontinuity “is recorded,” but `resource_counterexample` results contain only frontiers/violation booleans and no discontinuity computation or label. Fix: remove the phrase or record the frontier jump explicitly (e.g., S=2,M=5 → S=4,M=6 requiring doubling memory to add one stream).

- **P2 — manuscript overstates Lean formalization.** `manuscript_round26_rigidity.md:39-41` says zero-one entries, column sums, `P^D=(1/N)J`, and the `(N-1)`-dimensional nilpotent subspace “are formalized in `Round26/CausalRigidity.lean`”; `CausalRigidity` only formalizes the all-state bijection, exact path counts, `A^D=J`, and row sums. The additional properties are true (and checked for canonical projective grids in the lab), but not Lean-formalized there. Fix: soften the sentence or add the Lean theorems.

- **P2 — novelty-matrix links are boilerplate.** Every row of the 8-row matrix receives the same three URLs and the same `support_scope` string (`experiments/round26_sources/core.py:53-54`), including rows on Lean vacuity and causal intervals. The caveats/no-priority language are genuinely conservative, but “prior-art links” are not topic-specific. Fix: attach topic-relevant source URLs/IDs per row or call them generic corpus links.

- **P2 — bounded synchronization check vs universal wording.** `experiments/round26_lab/core.py:235-236` only exhausts words of length ≤4, while R26LAB-02 states cumulative recoding “is not synchronizing” without a bound (true mathematically because it is a translation, but not proven by the finite sweep). Also `prefix_counts_projective` (`:250-306`) is dead code with a no-op loop; remove or wire it in.

### Contract assessment

- **baseline-vacuity:** substantively met; main declarations and preservation checks are genuine (only declaration list completeness caveat).
- **nonvacuity:** substantively met; inhabited finite-slice model, D=0/D=1 saturated examples, and sound slice lower bound.
- **rigidity-recoding:** substantively met at the Lean/operational level (minor manuscript formalization overclaim).
- **prefix-designs:** substantively met, scoped to projective grids with explicit caveats.
- **transition classification:** substantively met for bounded N=2,3,4 with prior-art caveats; no larger-N overclaim.
- **stability-resource:** partially met; exact projective frontier/counterexample genuine, but “near-optimal stability” and “single-stream memory discontinuity” are not actually evidenced.
- **distributed-geometry:** weakly met; D=2 transfer test is tautological and interval volume is edge-independent; only poset height comparison is genuine.
- **inverse reconstruction:** partially met; Lean first levels and D=1 conjugacy/residual checks are real, but several hierarchy rows are hard-coded assertions.
- **lab/sources/audit:** partially met; most exact lab checks and 29-source validation are genuine, novelty links are generic, and adversarial recomputation has tautological subchecks.
- **deliverables:** mostly present, but the cited independent audit note is missing at this commit.

### Mandatory blockers

- **Yes — one claims/deliverable blocker:** the missing `notes/independent_round26_audit.md` cited by R26REQ-09 and declared recorded in the report/coordinator/audit notes. Add the note (or correct the claims/report) before treating the delivered claim ledger as complete.
- **No Lean/mathematical blockers:** the vacuity impossibility, replacement model, nonvacuity witnesses, memory lower bound, rigidity theorems, and nonconjugacy theorem are sound. The tautological/overstated lab and geometry items are P2 evidence-quality issues rather than mathematical contradictions.

Recommended verification commands (not run here; no shell available): `python3 tools/check_round26_all.py`, `python3 tools/verify_round26_manifests.py`, `python3 tools/check_round26_lean.py`, `python3 -m pytest -q round26_tests`.

**Verdict: BLOCK for claims/deliverables as committed (missing independent audit artifact); mathematical/Lean core is OK with P2 notes.**

## Coordinator remediation after fresh Round-26 audit

The fresh audit found one claims/deliverable blocker (missing audit note; now
added here) and P2 evidence-quality/wording issues; all were addressed:
- Affected Round-25 declaration list expanded to five declarations including
  helper lemmas `phase_applyList` and `phase_afterOfn`.
- Causal-interval check replaced by explicit nontrivial D=2 q=2 16-state
  matrix composition to J_16 plus explicit tensor composition for two
  independent D=1 chains; geometry height/interior sets now computed from
  poset edge closures, removing hard-coded interval-volume/ambiguity flags.
- Inverse reconstruction rows computed/qualified: state count and D=1 binary
  incidence matrix computed, general A^D=J Lean scope stated, causal
  dependency row explicitly note-only; hard-coded `"ok":True` removed where
  evidence is qualitative.
- Adversarial recomputations now compute explicit history images, bijective
  state-dependent input relabeling, and S=2/M=5 profile/inequality from lag
  depths instead of literal constants.
- Single-stream discontinuity wording upgraded to explicit frontier jump
  S=2,M=5 -> S=4,M=6; synchronization claim qualified with verified translation
  action on words up to length 4 (and algebraic translation form) rather than
  treating the bounded sweep as universal proof.
- Manuscript formalization overclaim softened: Lean proves all-state
  bijection, pathCard, A^D=J and row sums; zero-one/column/P^D/nilpotent
  consequences are exact-lab verified and analytical consequences, not claimed
  as separate Lean theorems.
- Novelty matrix links are now per-row topic/corpus/generic-context labels
  rather than identical boilerplate URLs.
- Dead `prefix_counts_projective` code removed.
- Re-ran all Round-26 lane builders, checkers, manifests, source validation and
  tests; results updated under the final verification commit.


## Erratum on causal-cut counts (post-final audit correction)

The audit text above preserved a historical interim result reporting 256 downsets and 25 boundary states; that came from a tautological downset test (`j in C` instead of `i in C`) in `deep.py`.  The predicate is corrected to `all(i in C for j in C ...)`; recomputation on the actual 8-event Cadence DAG gives exactly 19 order-ideal downsets and 19 realizable boundary states, with an explicit non-downset witness rejected and frontier-cover checks.  The manuscript, claims, tests and results were updated accordingly; the old audit report is preserved for provenance but its 256/25 figure is superseded.
