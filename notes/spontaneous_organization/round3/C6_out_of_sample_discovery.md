# C6 — Out-of-sample evaluation of Round 2 discovery hypotheses (Round 3, Program C)

*research-worker, 2027-01-01 (Round 3). Governing vision: [`DIRECTION.md`](../../../DIRECTION.md); Round-3 orientation: [`orientation.md`](orientation.md). All numbers below are exact finite counts from `experiments/spontaneous_organization/round3/c_discovery/data/c6_results.json`; floats are labelled diagnostics.*

## Report (≤200 words)

C6 evaluated Round-2 discovery targets out-of-sample with exact finite enumerations at n=7 (8 topologies; 371 distinct kernels; 5,936 worlds) and n=8 (5 topologies; H360 360 kernels; 23 named rules), including 8 new q=1/4 pair kernels, new topologies and 25 measurement definitions. C4 primary DYN remained a minority target (n=7 H360 320/5,760=5.56%; G36 56/576=9.72%; held-out named 16/224=7.14%; C4 query 23/216=10.65%); ACTIVE remained broad. Only `q_split_stay` reproduced DYN (8/16; 2/16 matched-profile kernels ≥ it; H360 32/360 ≥); seven other new kernels produced no DYN. Topology rates split by odd-cycle presence (44 vs 36 DYN/720 per n=7 topology). `CORE=FROZEN` held exactly everywhere; `P_DYNAMIC_CORE=0/5,936`. Definitions disagreed strongly (e.g., DYN vs ACTIVE 4,848/5,936; `C2_PERSISTENT` vs `C2_GENERATIVE` 656). Canonical horizon-2 observation left 10 ambiguous groups (max 14) but zero opposite-label groups for all 25 targets; horizon-1 left 6 opposite-DYN groups. The observed C4 ambiguity pattern (L1>0, L2=0) and H3 null pattern replicated. All exact; single-worker; no physical claim.

## Orientation record (AGENTS.md)

1. **Conceptual question (`DIRECTION.md`).** What must a causal fabric support for sustained generative organization? Round-3 orientation asks for the unfinished blinded-discovery lane to be completed and for falsifiable, interoperable operational definitions. C6 asks whether Round-2 discovery *targets, null behaviour, ambiguity and measurement boundaries* survive out-of-sample on larger n, new held-out rule/topology families and alternative measurement definitions.
2. **Alternatives and assumptions.** Round-2 discovery claims may be explained by finite-n artifacts, supplied topology/initial condition, rule-class sampling, target-definition choice, horizon truncation, static/noisy controls, or observation collisions. C6 keeps supplied finite graphs, uniform edge selection, swap-equivariant pair kernels, binary sites and exact rational arithmetic; it declares all classes, nulls, targets and corpus bounds before computation (`PREREGISTRATION.md`). It does not assume a global clock, metric, lattice, dimension, physical substrate, agency or selection.
3. **Advance / boundary / failure.** Advance is an exact out-of-sample map of which Round-2 operational targets and null statements transfer, with resource-matched null ranks, exact ambiguity groups and measurement-flip counts. Boundary results include odd-cycle topology split, exact `CORE=FROZEN` / `P_DYNAMIC_CORE=0`, label-compatible horizon-2 collisions, and initial-condition/horizon flips. Failure would be claiming novelty, significance from finite class ranks, universal emergence from a finite corpus, or an observer result not computed; none is claimed. Negative or non-transferring outcomes are retained.
4. **Avoiding count/checklist progress.** Kernel, world, test and check counts are reproducibility scaffolding; the scientific content is the exact transfer/boundary map, the matched-null comparison and the quantified measurement ambiguity/sensitivity. No theorem or check count is treated as conceptual progress.
5. **Unresolved and redirection.** C4's depth-2 CART observer was not re-trained/re-scored at n=7 (lookup ceilings only); C1 orbit-quotient statistics and C2's deterministic count-rule class were not re-implemented; independent-team/human replication, generated connectivity, repair/accumulation, larger alphabets and asymptotic scaling remain open.

## Design fixed before computation

`PREREGISTRATION.md` declares:
- **n=7 primary**: 8 supplied connected topologies — `cycle`, `complete`, `path`, `star`, new `circulant2` (C7²), new `K2_5`, new `wheel`, new `binary_tree` — with initials `all0`/`all1` (uniform extremes); 371 distinct kernels = H360 (all 360 swap-equivariant pair kernels with weights in {0,1/2,1}) + 11 named kernels outside H360 (R2 `noisy_stay`, `biased_voter`, `noisy_copy1`; 8 `NEW_Q` rules with rational weights 1/4,3/4,1/2,1/16 outside Round 2/H360/G36) × 16 conditions = **5,936 worlds**. 23 named rules = C4's 9 training + 6 held-out (including C4's seeded `random_structural_a/b`) + 8 new rules. One-active sensitivity: 23 × 8 × 7 = **1,288 worlds**.
- **n=8 scale check**: `cycle`, `complete`, `circulant2`, `path`, `star`; H360 360 kernels × 2 initials × 5 topologies = 3,600 worlds; 23 named rules × 10 conditions = 230 worlds.
- **Null ladder**: exact H360 (360), G36 (36), exact per-rule weight-profile class `PROFILE(K)` (all swap-equivariant kernels with identical per-row probability multisets; sizes 16/24/48), negative controls `random_reset` and `identity`. Comparisons are exact rates/counts/upper-tail ranks; no p-values or significance are claimed from finite classes. `PROFILE(K)` is called resource-matched; support-skeleton-only comparisons are labelled.
- **Targets**: C4 seven, C2 three + class, and 15 alternative C6 definitions (25 total; exact Boolean predicates in `c6_core.py`, descriptions in `PREREGISTRATION.md`).
- **Ambiguity**: exact unlabeled canonical public observation at L=1,2 on 168 held-out worlds (R2 held-out 6 + NEW 8 rules × 6 topologies {cycle,complete,path,star,circulant2,K2_5} × 2 initials), L=3 on an 18-world subset; C4 16-feature descriptor groups on 368 named worlds; exact lookup ceiling per target.

## Results (exact)

### E1 — Scale and base-rate transfer `[finite exact]`

At n=7 over the 371-kernel primary corpus, C4 primary targets are: DYN 328/5,936 (5.52%), ACTIVE 5,176/5,936 (87.2%), GEN_UNIFORM 584/5,936 (9.84%), FROZEN 256, PN 584, CORE 256, GEN_INC 2,440. By class: H360 DYN 320/5,760 (5.56%), G36 DYN 56/576 (9.72%), 14-rule n=7 held-out named DYN 16/224 (7.14%) — all in the same minority band as C4's n≤6 query DYN 23/216 (10.65%). ACTIVE remains broad (H360 5,048/5,760; G36 456/576; held-out named 168/224; C4 148/216). GEN_UNIFORM is rare-to-moderate (H360 568/5,760; G36 112/576; held-out named 32/224; C4 14/216) and is exactly equal to PN on the uniform-initial n=7 corpus (disagreement 0/5,936) — a measurement-definition identity under this corpus, not a general identity. C2 class distribution on the primary corpus is extinct 760, active_noncore 4,144, persistent_static 656, persistent_generative 376 (of 5,936); it differs substantially from C2's 132-query distribution (55/12/43/22), so C2 class labels are strongly corpus/rule-class relative. n=8 reduces DYN slightly: H360 per-topology per-initial DYN 14–18/360 (cycle,path,star 14; complete,circulant2 18), still minority.

### E2 — New held-out rule families and null comparison `[finite exact]`/`[boundary]`

The eight `NEW_Q` rules (16 n=7 conditions each) split sharply:
- `q_split_stay` reproduces the Round-2 `split` profile exactly for the C4 targets: DYN 8/16, FROZEN 8/16, PN 16/16, CORE 8/16, ACTIVE 16/16, GEN_INC 8/16, GEN_UNIFORM 16/16, C2_PERSISTENT 8/16, C2_GENERATIVE 4/16.
- `q_noisy_voter` and `q_pair_flip`: DYN 0/16, PN 0/16, ACTIVE 16/16, GEN_INC 8/16 (all0 only; all1 has no extension).
- `q_voter_stay`, `q_copy0_stay`, `q_copy1_stay`, `q_biased_contest`, `q_swap_stay`: DYN 0/16, GEN_INC 0/16, ACTIVE 8/16 (all1 only), C2_PERSISTENT 8/16. Their equal-row stays trap `all0`/`all1`; no generation from uniform extremes occurs.

Matched-resource null ranks (exact finite, no significance claim; `≥` rank at named count 0 is vacuous):
- `split` DYN 8/16; its 16-kernel `PROFILE(split)` has DYN 24/256 pooled and 2/16 kernels with DYN count ≥8; against H360, 32/360 kernels have DYN count ≥8. `split` GEN_UNIFORM 16/16: `PROFILE` 48/256, 2/16 ≥16; H360 12/360 ≥16.
- `q_split_stay` DYN 8/16; `PROFILE` 24/256, 2/16 ≥8; H360 32/360 ≥8. `q_split_stay` GEN_UNIFORM 16/16; `PROFILE` 56/256, 2/16 ≥16; H360 12/360 ≥16.
- `voter` ACTIVE 8/16; `PROFILE(voter)` 24-kernel class ACTIVE 248/384, 19/24 kernels ≥8; H360 331/360 ≥8. `voter` C2_PERSISTENT 8/16; `PROFILE` 136/384, 12/24 ≥8; H360 86/360 ≥8.
- `q_noisy_voter` GEN_INC 8/16; its 24-kernel `PROFILE` has GEN_INC 192/384 and all 24/24 kernels ≥8; H360 300/360 ≥8.
- Exact H360 skeleton distribution: 18 skeleton classes; 9 classes of 16 kernels (mixed-row support 1) and 9 of 24 kernels (mixed-row support 2); G36 skeleton counts reproduce C3 exactly: (1,1,1):16, (1,2,1):8, (2,1,1):8, (2,2,1):4.

Thus a new held-out rule can reproduce a Round-2 target profile (`q_split_stay` ≈ `split`), but the exact finite null shows the profile is not rare among resource-matched kernels (only 2/16 `PROFILE` kernels reach it; `PROFILE` pooled DYN 24/256), and zero DYN occurs for 7/8 new rules.

### E3 — New held-out topologies `[finite exact]`/`[boundary]`

H360 n=7 pooled over both initials (720 worlds per topology): `cycle`, `circulant2`, `complete`, `wheel` each have DYN 44/720; `path`, `star`, `K2_5`, `binary_tree` each have DYN 36/720. ACTIVE (631/720) and GEN_INC (300/720) are identical across all eight n=7 topologies. The DYN split tracks presence of an odd cycle (all four 44/720 topologies are non-bipartite; all four 36/720 are bipartite/tree), not the declared geometric/low-diameter class: `circulant2` (geometric, 44) vs `path` (geometric, 36), and `wheel` (low-diameter, 44) vs `K2_5` (low-diameter, 36). n=8 H360 is consistent: complete/circulant2 (non-bipartite) DYN 18/360 per initial vs cycle/path/star (bipartite) 14/360. This is a finite structural boundary, not a geometric or dimension claim.

### E4 — Measurement definitions, thresholds, horizon and initial conditions `[finite exact]`/`[boundary]`

- **Definition disagreement** (primary 5,936 worlds): DYN vs ACTIVE differs 4,848; DYN vs PN 256; DYN vs C2_PERSISTENT 1,328; C2_PERSISTENT vs C2_GENERATIVE 656; C2_PERSISTENT vs P_CORE_GE2 only 11; GEN_INC vs C2_GENERATIVE 2,064; `GEN_UNIFORM` vs `PN` 0 (uniform-only corpus); C2_PERSISTENT vs GEN_UNIFORM_CORE 0; ACTIVE vs C2_RECURRENT_ACTIVE 0; `P_DYNAMIC_CORE` 0/5,936 and `CORE`=256/5,936 (their disagreement 256 is entirely the CORE positives).
- **Exact boundary**: `P_DYNAMIC_CORE` (terminal SCC size>1 with core_size>0) is **0/5,936** everywhere, and C4 `CORE` = `FROZEN` = 256/5,936 in every rule class. A short connected-graph argument for swap-equivariant pair kernels suggests any terminal SCC with an all-1 core site is a singleton (a mixed edge must preserve the 1-coordinate, so active count cannot decrease within closure); C6 records the exact finite observation, not a Lean theorem.
- **Core/extension thresholds**: max_core_size ≥1 count 1,032, ≥2 1,021, ≥3 1,016, ≥4 1,004, ≥5 953, ≥6 857, ≥7 784. Extension ≥1 and ≥2 both equal 2,440/5,936 (no +1-only extension in this corpus); ≥3 2,433, ≥4 2,433, ≥5 2,392, ≥6 2,348, ≥7 1,660.
- **Horizon truncation** on the declared 168-world held-out corpus (restrict to states within L; drop edges leaving window; recompute terminal SCCs): worlds with any target flip = 36/168 at L=1, 20/168 at L=2, 16/168 at L=3. DYN flips 12/10/8; FROZEN 24/18/12; C2_PERSISTENT 24/18/12; C2_GENERATIVE 12/9/6; GEN_UNIFORM 12/12/12. Example: `split` on cycle7 all0 is full DYN=true, FROZEN=false, C2_PERSISTENT=false, but at L=1 DYN=false, FROZEN=true, C2_PERSISTENT=true.
- **Initial conditions**: across 371×8 = 2,968 `all0`/`all1` pairs, flips: DYN 160, ACTIVE 296, GEN_INC 2,440, GEN_UNIFORM 240, C2_PERSISTENT 280, C2_GENERATIVE 376. One-active placements on 23 named rules × 8 topologies × 7 sites = 1,288: DYN 214 (16.6%), ACTIVE 1,120 (86.9%), GEN_INC 948 (73.6%), FROZEN 114, C2_PERSISTENT 506, C2_GENERATIVE 446, GEN_UNIFORM 0 (nonuniform by definition). Round-2 one-active/initial-condition sensitivity therefore persists and is large.

### E5 — Ambiguity and observation determinacy `[finite exact]`/`[boundary]`

- **Canonical unlabeled public observation (168-world held-out corpus)**: L=1 → 58 groups, 34 non-singleton, max 14, mean compatible-set size 5.74; 6 opposite-DYN groups (18 worlds; lookup balanced accuracy 0.75; 16/25 targets have opposite-label groups). L=2 → 94 groups, 10 non-singleton (max 14, mean 5.17), **0 opposite-label groups for all 25 targets** (DYN lookup balanced 1.0). L=3 on the frozen 18-world subset → 5 groups (max 6), 0 opposite-label groups.
- **C4 16-feature descriptors (368 named worlds)**: L=1 → 60 groups, 50 non-singleton, max 36, mean 13.62; 8 opposite-DYN groups (32 worlds; balanced 0.5; 21/25 targets conflict); L=2 → 114 groups, 58 non-singleton, max 36, mean 12.07, **0 opposite-label groups for all 25 targets** (lookup 1.0); L=3 → 116 groups, 56 non-singleton, 0 conflicts.
- **Round-2 H4 out-of-sample**: C4's preregistered H4 (expecting at least one L=2 opposite-DYN group) was not supported in Round 2; C6 out-of-sample nevertheless replicates the observed C4 ambiguity pattern "L=1 has opposite-DYN collisions, L=2 has none" at n=7 for both canonical observation (6→0) and C4 features (8→0). But L=2 collisions remain label-compatible (e.g., 7 voter-like kernels on all0/all1 share a 7-member observation group because uniform extremes are absorbing); zero opposite-label conflicts is a property of the declared 168/368-world corpus, not a universal identifiability or learner-accuracy claim. C4's depth-2 CART observer was **not** retrained/re-scored; lookup ceilings are oracle upper bounds for a lookup on public data.

### E6 — Strong null comparison and controls `[finite exact]`

- **H360 pooled (5,760 worlds)**: DYN 320, FROZEN 248, PN 568, CORE 248, ACTIVE 5,048, GEN_INC 2,400, GEN_UNIFORM 568, C2_PERSISTENT 976, C2_GENERATIVE 372, P_CORE_GE2 965, P_CORE_OR_DYN 1,280; P_DYNAMIC_CORE 0.
- **G36 pooled (576 worlds)**: DYN 56, FROZEN 56, PN 112, CORE 56, ACTIVE 456, GEN_INC 192, GEN_UNIFORM 112, C2_PERSISTENT 176, C2_GENERATIVE 52.
- **Negative controls (16 conditions)**: `random_reset` ACTIVE 16/16, GEN_INC 8/16, GEN_UNIFORM_UNION 16/16, but DYN/PN/CORE/C2_PERSISTENT/P_DYNAMIC_CORE 0/16; `identity` (`stay`) ACTIVE 8/16 (all1 only), C2_PERSISTENT 8/16, FROZEN/DYN/CORE/GEN_INC 0/16. C4 H3's null pattern (`random_reset` active/heterogeneous-broad but DYN/PN/CORE false) replicates at n=7.
- **Resource-matched `PROFILE(K)`**: e.g., `split`/`q_split_stay` DYN 24/256 pooled with 2/16 kernels ≥ named 8/16; `voter` ACTIVE 248/384 with 19/24 ≥ named 8/16; `biased_voter`/`q_biased_contest` ACTIVE 496/768 with 38/48 ≥ 8/16; `q_noisy_voter` ACTIVE 384/384, GEN_INC 192/384, all 24/24 ≥ named 8/16. `PROFILE(K)` sizes are 16, 24 or 48 (e.g., voter 24; biased_voter 48; q_noisy_voter 24; deterministic kernels, `split`, `q_split_stay` and `q_pair_flip` 16). Exact C3 G36 support-skeleton counts were independently confirmed. No p-values are attached; all comparisons are exact counts/ranks over declared finite classes.

### E7 — n=8 scale check `[finite exact]`

H360 per-topology per-initial (360 kernels): DYN 14 (cycle,path,star), 18 (complete,circulant2); ACTIVE all0 300, all1 325–327; GEN_INC all0 300, all1 0. Named rules pooled over 10 conditions: `split` and `q_split_stay` DYN 4/10, ACTIVE 10/10, GEN_INC 5/10, GEN_UNIFORM 10/10; all other 21 named rules DYN 0/10 (`voter`, `biased_voter`, `q_voter_stay`, `q_biased_contest`, etc. remain ACTIVE/C2_PERSISTENT on all1 only or active-noise only). The n=7 patterns (DYN minority, ACTIVE broad, odd-cycle split, no new-rule DYN) persist at n=8.

## Interpretation, scope and residual risks

- **Transferable exact patterns**: DYN remains a minority non-consensus recurrent target; ACTIVE/GEN_INC are broad and matched by controls; `random_reset` is active but DYN/PN/CORE-free; definition choice and initial condition change labels massively; C4's L=1→L=2 ambiguity pattern replicates; C4 `CORE` is redundant with `FROZEN` in this connected pair-event class (`P_DYNAMIC_CORE=0`).
- **Boundaries**: the new topology effect is bipartiteness/odd-cycle presence, not the declared geometric/low-diameter split; `q_split_stay` mimics `split` while seven new kernels fail to generate from uniform extremes; `GEN_UNIFORM` collapses to `PN` under uniform-only initials; horizon truncation creates exact label flips. Round-2 H1's learner failure is not overturned: C6 measures exact lookup ceilings, not C4's tree.
- **Representation/measurement dependence**: 25 targets, 4 initial-condition regimes, 3 horizon truncations, and feature vs canonical observation all produce different exact label counts; classes are declared finite, not a sampling prior; no statistical significance or universal emergence claim.
- **Residual risks**: single-worker implementation (independent verifier uses a separate iterative Kosaraju/observation path but shares kernel/definition tables); canonical ambiguity restricted to declared finite corpora and uses a necessary coarse-invariant bucket to skip singleton canonicalizations (verified independently for all 168/168 and 18/18 corpus worlds, not for arbitrary worlds); n≤8 only; H360/G36/PROFILE are declared finite classes, not probability models; no decay/repair/accumulation/endogenous connectivity; no physical/quantum/gravity/agency/selection claim.
- **Reproduction**: `python3 -B run_c6.py` (45.5 s) → `data/c6_results.json` sha256 `ff70951d…420d`; `python3 -B verify_c6.py` → `data/verification.json` PASS 275 checks, 0 errors, sha256 `7d8e31d4…c189`; `python3 -B -m unittest tests/test_c6.py -v` → 8 tests OK. Source hashes recorded in `data/verification.json`: `c6_core.py f1acfc99…21a4`, `run_c6.py 20e51b86…355c`, `verify_c6.py e55572c8…c6e0`, `PREREGISTRATION.md eb6ae46f…27e`.

## Prior-art check `[literature]`

No novelty claim is made for terminal-SCC attractor definitions, measurement-sensitivity analysis or null models: these are established in Boolean-network/network-science practice (Round-2 C1–C4/C3 sources; BoolForge tutorial "Perturbation and sensitivity analysis of Boolean networks", read online at <https://kadelkalab.github.io/BoolForge/tutorials/tutorial08_network_stability.html>, which defines asynchronous attractors as terminal SCCs; Schober & Bossert arXiv:0704.0197, abstract read, on average sensitivity of random Boolean functions). A CSBJ attractor-enumeration lead returned HTTP 403 and is not relied on. C6's contribution is the exact out-of-sample transfer/boundary register on its declared finite class, not a new method or physical claim.

## Files

- `experiments/spontaneous_organization/round3/c_discovery/PREREGISTRATION.md`
- `experiments/spontaneous_organization/round3/c_discovery/c6_core.py`
- `experiments/spontaneous_organization/round3/c_discovery/run_c6.py`
- `experiments/spontaneous_organization/round3/c_discovery/verify_c6.py`
- `experiments/spontaneous_organization/round3/c_discovery/tests/test_c6.py`
- `experiments/spontaneous_organization/round3/c_discovery/README.md`
- `experiments/spontaneous_organization/round3/c_discovery/data/c6_results.json`
- `experiments/spontaneous_organization/round3/c_discovery/data/verification.json`
- this note
