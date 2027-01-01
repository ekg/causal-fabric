# Dispositions — C4 blinded homogeneous discovery (Round 2, Program C)

All dispositions below are based on frozen preregistration `C4-R2-1.0`,
`data/results.json`, `data/trajectories.json`, `data/ambiguity_groups.json` and
`evidence_record.md`. No audit loop was run; no post-hoc re-scoring.

## Carried Program-C requirements

| Requirement (round2 orientation / protocol) | Disposition | Evidence / qualification |
|---|---|---|
| Preregistered discovery run before reveal | **Resolved-scoped** | `prereg.json` + `PREREGISTRATION.md` fixed before generation; mtimes and hashes in evidence §1. Scope limit: original root copy collided with another worker and was rewritten identically in isolated `C4/` before generation; single agent procedural blinding only. |
| Permutation-equivariant simple uniform local rules, no roots/shapes/privileged sites/roles | **Resolved-scoped** | One swap-equivariant pair kernel K per world applied uniformly; all kernels validated exactly; public site and action labels permuted per world; no rule uses index/degree/role/target. Scope: supplied topology E; binary states; pair events only. |
| Heldout rule families | **Resolved** | Axis A rule-shift (voter, split, biased_voter, noisy_copy1, two seeded random structural G36 kernels) on training topologies; 72 worlds. Exact per-family outcomes in results. |
| Heldout topology families | **Resolved** | Axis B topology-shift (path, star, grid2x3, K33) with training rules (96 worlds); Axis C both-shift (48 worlds). |
| Strong null models | **Resolved-scoped** | Matched random_reset (216) and static_identity (216) controls; majority, depth-1 stump, 20 label-shuffled learner nulls. Random_reset all ACTIVE/GEN_INC yet 0 DYN/PN/CORE/FROZEN; static_identity frozen 108. Some null accuracies are trivial/definitional and not evidence of discovery. |
| Matched resource controls | **Resolved** | 432/432 matched pairs verified identical in n, action_count, edges and initial_state (results matched_controls.resource_verification). |
| Prediction-before-reveal | **Resolved-scoped** | Observer predictions + commitment hashes for L1/L2/L3 written at 08:14:48 UTC; reveal at 08:14:59 UTC; evaluator verifies commitment and public hashes. Scope: same agent wrote all roles; no independent team. |
| Out-of-sample predictions | **Resolved** | Observer trained on 108 public train worlds, predicts 216 heldout queries; exact scores reported. Primary H1 FAIL (constant negative tree at L2). |
| Negative results retained | **Resolved** | H1 fail, H2 fail, H4 fail; GEN_UNIFORM 0 recall at all horizons; L3 FP 13; scalar traps; no selective reporting. |
| Ambiguity | **Resolved** | Exact canonical site+action grouping: L1 4 opposite-DYN groups, L2/L3 0 opposite-label groups; metadata collisions persist (L2 14 groups, max 12, mean compatible set 1.333). Full lists in `data/ambiguity_groups.json`. |
| Measurement sensitivity | **Resolved** | 7 targets x 3 horizons; broad ACTIVE/GEN_INC vs DYN divergence; horizon changes DYN balanced 0.5 (L1/L2) -> 0.858 (L3); target sets non-identical; single-class balanced-accuracy convention flagged. |
| Trajectories + visualization | **Resolved** | 648 worlds retained with all reachable terminal SCC witnesses + illustrative continuation; 4 accessible SVGs; metadata/raw hash check PASS. |
| Literature/prior art | **Resolved-scoped** | `LITERATURE.md`: Aldous & Fill read online, Yamashita & Kameda PDF read, Angluin et al. arXiv abstract read, Siepe et al. ADEMP repo read, Clifford & Sudbury metadata/abstract only (OUP 403). No novelty claim. |
| No audit loop | **Resolved** | One validation pass (pytest 9 passed, check-vis PASS, leakage scan, hashes); no adversarial audit iterations. |

## Scientific interpretation disposed

1. **Does a blind depth-2 public-feature tree discover dynamic non-consensus
   organization (DYN) out of sample?** **No at primary L=2** (H1 fail: constant
   negative leaf, accuracy equals 89.35% majority, balanced 0.5). **Partially at
   L=3** (balanced 0.858; 18/23 recall; 13 FP) but accuracy margin +0.023 still
   fails H1. Discovery is horizon- and target-definition-dependent, not
   established by this run.
2. **Does it learn broad organization targets?** Yes for broad/low-level
   definitions: ACTIVE 1.0, GEN_INC 0.949 L2, FROZEN/CORE 0.935 L2, PN 0.861
   L2. But ACTIVE and GEN_INC mark 216/216 random-reset nulls true, so these
   successes are largely target-definition/feature artifacts, not evidence of
   non-consensus organization discovery. GEN_UNIFORM cannot be learned (0/108
   train positives; 14/14 heldout missed).
3. **Nulls/controls attribution.** Random-reset nulls destroy DYN/PN/CORE while
   satisfying ACTIVE/GEN_INC; static nulls create FROZEN/CORE/PN on one-active
   initials (108) and not on allzero. This separates broad activity from
   non-consensus recurrent structure in this finite family, but does not show
   that the observer discovered DYN at L2.
4. **Ambiguity/horizon.** L1 public observations are insufficient to separate
   split from random structural kernels (and hence DYN) on complete/cycle5
   allzero; L2 resolves all opposite-label DYN collisions on this corpus.
   Metadata ambiguity remains at L2 without target ambiguity (14 collisions,
   max 12). L2 canonical identifiability does not imply depth-2 feature-tree
   learnability from 108 training worlds.
5. **H2 design flaw.** Combined-shift query set had zero DYN positives, so its
   accuracy 1.0 is vacuous and the preregistered `C <= min(A,B)` cannot hold;
   retained as a boundary/design error, not patched.
6. **H1 threshold design.** A +0.10 accuracy margin over an 89.35% majority
   requires >99.35% accuracy; even L3's balanced improvement cannot satisfy it.
   Future rounds should use balanced accuracy or precision/recall gates fixed
   before data, and ensure both classes in each shift axis.

## Unresolved / redirect for next round

- Independent-team replication (not single-agent procedural blinding) and
  isolation of working directories before any run.
- Larger n, ternary/other local alphabets, richer rule families, alternative
  event measures (non-uniform edge/site rates, damage/decay, generated
  connectivity, asynchronous blocked events).
- Operational targets closer to the central question: self-maintenance under
  perturbation, repair, accumulation, causal enablement; this run only tested
  typical recurrent organization with no decay/damage.
- Why L2 features fail on DYN but L3 succeeds: is it a sample-size/tree-depth
  artifact, a mixed-fraction threshold phenomenon, or a genuine minimal
  horizon for separating dynamic from frozen order? Requires preregistered
  follow-up with more training worlds/families, not post-hoc change here.
- Whether the two random_structural kernels were an unlucky/ambiguous sample
  (they dominate L1 collisions and L3 FP on random_structural_a); future runs
  should sample more structural kernels and report per-kernel outcomes.
- No physical/quantum/gravity/agency/selection claim is made or implied.
